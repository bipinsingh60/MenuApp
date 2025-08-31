from sqlalchemy.orm import Session
from sqlalchemy import not_
from app.models import Dish
from app.schemas.dish import DishCreate

def get_dish(db: Session, dish_id: int):
    return db.query(Dish).filter(Dish.id == dish_id).first()

def get_dishes(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Dish).offset(skip).limit(limit).all()

def get_successful_dishes(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Dish).filter(not_(Dish.image_url.like('%placehold.co%'))).offset(skip).limit(limit).all()

def create_dish(db: Session, dish: DishCreate, restaurant_id: int):
    db_dish = Dish(**dish.dict(), restaurant_id=restaurant_id)
    db.add(db_dish)
    db.commit()
    db.refresh(db_dish)
    return db_dish
