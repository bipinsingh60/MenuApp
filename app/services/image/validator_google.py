import os
import unicodedata
from google.cloud import vision
from google.api_core.exceptions import GoogleAPICallError

class GoogleVisionImageValidator:
    """
    Validates if an image is a suitable food picture using Google Cloud Vision API.
    """

    def __init__(self):
        self.client = vision.ImageAnnotatorClient()

    @staticmethod
    def _normalize_text(text: str) -> str:
        """Removes accents and other diacritics from text for better matching."""
        # NFD form separates base characters from their accents
        # We then filter out the non-spacing marks (the accents)
        return "".join(
            c for c in unicodedata.normalize('NFD', text)
            if unicodedata.category(c) != 'Mn'
        )

    def is_food_image(self, image_url: str, query: str) -> bool:
        """
        Performs a balanced check to ensure the image is a relevant food picture.
        """
        if not image_url or not query:
            return False

        try:
            image = vision.Image()
            image.source.image_uri = image_url

            response = self.client.annotate_image({
                'image': image,
                'features': [
                    {'type_': vision.Feature.Type.LABEL_DETECTION, 'max_results': 15},
                    {'type_': vision.Feature.Type.WEB_DETECTION, 'max_results': 10},
                ],
            })

            if response.error.message:
                print(f"Vision API notice for {image_url}: {response.error.message}")
                return False

            # --- Label Analysis ---
            labels = {label.description.lower() for label in response.label_annotations}
            required_labels = {
                'food', 'dish', 'plated food', 'cuisine', 'meal', 'dessert', 'gelato', 
                'cake', 'pastry', 'baked goods', 'soup', 'stew', 'salad'
            }
            forbidden_labels = {'person', 'cartoon', 'drawing', 'illustration', 'text', 'screenshot', 'menu'}
            
            if not required_labels.intersection(labels):
                print(f"Validation failed for '{query}': No required food labels found. Labels: {labels}")
                return False

            if forbidden_labels.intersection(labels):
                print(f"Validation failed for '{query}': Forbidden label found. Labels: {labels}")
                return False

            # --- Web Entity Analysis for Relevance (with normalization) ---
            normalized_query = self._normalize_text(query.lower())
            web_entities = {self._normalize_text(entity.description.lower()) for entity in response.web_detection.web_entities}
            query_words = set(q for q in normalized_query.split() if len(q) > 2)
            
            match_score = 0
            for word in query_words:
                if any(word in entity for entity in web_entities):
                    match_score += 1
            
            required_score = 1
            is_relevant = match_score >= required_score

            if not is_relevant:
                print(f"Validation failed for '{query}': Image not relevant. Score: {match_score}/{required_score}. Entities: {web_entities}")
                return False

            print(f"Validation SUCCESS for '{query}': Image appears to be a relevant food picture.")
            return True

        except GoogleAPICallError as e:
            print(f"Google API call error during image validation: {e}")
            return False
        except Exception as e:
            print(f"An unexpected error occurred during image validation: {e}")
            return False
