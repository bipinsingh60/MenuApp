# tasks.py

from app.celery_worker import celery_app
from app.db.session import SessionLocal
from app.crud.dish import create_dish
from app.schemas.dish import DishCreate
from app.services.ai.menu_parser import OpenAIMenuParser
from app.services.ai.description_generator import OpenAIDescriptionGenerator
from app.services.image.retriever import ImageRetriever
from app.services.image.validator_google import GoogleVisionImageValidator
from app.services.ai.openai import OpenAIImageService
from sqlalchemy.orm import Session

def is_name_ambiguous(name: str) -> bool:
    """Heuristically checks if a dish name is ambiguous."""
    name_lower = name.lower()
    ambiguous_keywords = ['special', 'delight', 'surprise', 'house', 'chef\'s', 'plate', 'platter']
    if any(keyword in name_lower for keyword in ambiguous_keywords):
        return True
    if "man" in name_lower or "lady" in name_lower or "cigar" in name_lower:
        return True
    if len(name.split()) <= 1 and len(name) < 6:
        return True
    return False

@celery_app.task(name="process_menu_for_display")
def process_menu_for_display(ocr_text: str, restaurant_id: int):
    """
    Orchestrates the entire menu processing pipeline with Google Search, a validation
    retry loop, and a final fallback to OpenAI image generation.
    """
    db: Session = SessionLocal()
    try:
        parser = OpenAIMenuParser()
        description_generator = OpenAIDescriptionGenerator()
        image_retriever = ImageRetriever()
        image_validator = GoogleVisionImageValidator()
        openai_image_service = OpenAIImageService()

        parsed_dishes = parser.parse_menu_text(ocr_text)
        if not parsed_dishes:
            return {"status": "complete", "dishes": []}

        final_dishes = []
        for dish_candidate in parsed_dishes:
            dish_name = dish_candidate.get('name')
            if not dish_name:
                continue

            description = dish_candidate.get('description')
            if not description:
                print(f"Generating description for '{dish_name}'...")
                description = description_generator.generate_description(dish_name)

            image_url = None

            # NEW: Handle ambiguous names with no description
            if is_name_ambiguous(dish_name) and not description:
                print(f"Ambiguous dish '{dish_name}' with no description. Skipping image search.")
                image_url = f"https://placehold.co/512x512/ccc/FFFFFF?text={dish_name.replace(' ', '+')}+-+Details+Needed"
            else:
                # This is the main logic path for all other dishes
                search_query = f"plated food photo {dish_name} {description if description else ''}".strip()
                if is_name_ambiguous(dish_name) and description:
                    print(f"Ambiguous name '{dish_name}' detected. Prioritizing description.")
                    search_query = f"plated food photo {description}"

                # 1. Try to find a validated image from Google Search first
                image_candidates = image_retriever.get_image_candidates(search_query)
                if image_candidates:
                    print(f"Found {len(image_candidates)} Google candidates for '{dish_name}'. Validating...")
                    for candidate_url in image_candidates:
                        if image_validator.is_food_image(candidate_url, search_query):
                            print(f"Validation SUCCESS for '{dish_name}' with Google URL: {candidate_url}")
                            image_url = candidate_url
                            break
                        else:
                            print(f"Validation FAILED for Google candidate: {candidate_url}")
                
                # 2. If Google fails, fall back to OpenAI generation
                if not image_url:
                    print(f"All Google candidates failed for '{dish_name}'. Falling back to OpenAI generation.")
                    openai_prompt = f"A high-quality, photorealistic image of a plated dish: {description if description else dish_name}"
                    generated_url = openai_image_service.generate_image(dish_name, openai_prompt)
                    if generated_url:
                        print(f"Validating OpenAI-generated image for '{dish_name}'...")
                        if image_validator.is_food_image(generated_url, search_query):
                            print(f"Validation SUCCESS for OpenAI image: {generated_url}")
                            image_url = generated_url
                        else:
                            print("OpenAI image also failed validation.")

            # 3. If all else fails, use a generic placeholder
            if not image_url:
                print(f"No valid image found for '{dish_name}' after all attempts. Using placeholder.")
                image_url = f"https://placehold.co/512x512/ccc/FFFFFF?text={dish_name.replace(' ', '+')}"

            dish_data = DishCreate(name=dish_name, description=description, image_url=image_url)
            db_dish = create_dish(db=db, dish=dish_data, restaurant_id=restaurant_id)
            print(f"Successfully saved dish: {dish_name}, ID: {db_dish.id}")

            final_dishes.append({
                "name": db_dish.name,
                "description": db_dish.description,
                "image_url": db_dish.image_url
            })

        return {"status": "complete", "dishes": final_dishes}

    except Exception as e:
        print(f"An error occurred in the main processing task: {e}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()
        print("Closed database session for menu processing.")