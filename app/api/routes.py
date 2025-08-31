from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import List
import logging
from celery.result import AsyncResult

from app.celery_worker import celery_app
from app.schemas.dish import Dish
from app.db.session import get_db
from app.crud.dish import get_dishes, get_dish
from app.crud.restaurant import get_or_create_restaurant, get_restaurant_by_name

# Import services
from app.services.ocr.vision import GoogleVisionOCRService
from app.services.ocr.tesseract import TesseractOCRService
from app.services.restaurant.info_extractor import RestaurantInfoExtractor

# Import the new Celery task
from app.tasks import process_menu_for_display

router = APIRouter()

@router.post("/upload", status_code=202)
async def upload_menu(
        file: UploadFile = File(...),
        ocr_provider: str = "google_vision",
        db: Session = Depends(get_db)
):
    """
    Accepts a menu image, launches a background task to process it, and returns a task ID.
    """
    contents = await file.read()

    # 1. Perform OCR
    ocr = GoogleVisionOCRService() if ocr_provider == "google_vision" else TesseractOCRService()
    text = ocr.extract_text(contents)
    if not text:
        raise HTTPException(status_code=400, detail="OCR failed to extract any text from the image.")

    # 2. Extract Restaurant Info
    info_extractor = RestaurantInfoExtractor()
    restaurant_info = info_extractor.extract_info(text)
    restaurant_db = get_or_create_restaurant(
        db,
        name=restaurant_info.get('name', 'My Restaurant'),
        address=restaurant_info.get('address'),
        phone_number=restaurant_info.get('phone_number')
    )

    # 3. Launch the background task
    task = process_menu_for_display.delay(ocr_text=text, restaurant_id=restaurant_db.id)

    # 4. Return the task ID to the client
    return {"task_id": task.id}

@router.get("/result/{task_id}")
def get_task_result(task_id: str):
    """
    Fetches the result of a background task. The frontend will poll this endpoint.
    """
    task_result = AsyncResult(task_id, app=celery_app)

    if task_result.ready():
        if task_result.successful():
            result = task_result.get()
            return {"status": "complete", "data": result}
        else:
            # Log the detailed error on the server for debugging
            logging.error(f"Task {task_id} failed: {task_result.info}")
            # Return a generic error message to the client
            return {"status": "error", "message": "An error occurred while processing the menu."}
    else:
        return {"status": "pending"}

@router.get("/dishes", response_model=List[Dish])
def read_dishes(skip: int = 0, limit: int = 100, restaurant_name: str = None, db: Session = Depends(get_db)):
    """
    Get all dishes, optionally filtered by restaurant name.
    """
    if restaurant_name:
        restaurant = get_restaurant_by_name(db, name=restaurant_name)
        if not restaurant:
            return []
        return restaurant.dishes
    else:
        return get_dishes(db, skip=skip, limit=limit)

@router.get("/dishes/{dish_id}", response_model=Dish)
def read_dish(dish_id: int, db: Session = Depends(get_db)):
    db_dish = get_dish(db, dish_id=dish_id)
    if db_dish is None:
        raise HTTPException(status_code=404, detail="Dish not found")
    return db_dish
