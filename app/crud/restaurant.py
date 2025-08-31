from sqlalchemy.orm import Session, joinedload
# FIX: Import Restaurant from the new consolidated models file
from app.models import Restaurant
from app.schemas.restaurant import RestaurantCreate

def get_restaurant_by_name(db: Session, name: str):
    return db.query(Restaurant).filter(Restaurant.name == name).first()

def create_restaurant(db: Session, restaurant: RestaurantCreate):
    db_restaurant = Restaurant(name=restaurant.name, address=restaurant.address, phone_number=restaurant.phone_number)
    db.add(db_restaurant)
    db.commit()
    db.refresh(db_restaurant)
    return db_restaurant

def get_or_create_restaurant(db: Session, name: str, address: str | None, phone_number: str | None):
    restaurant = get_restaurant_by_name(db, name=name)
    if not restaurant:
        restaurant_data = RestaurantCreate(name=name, address=address, phone_number=phone_number)
        restaurant = create_restaurant(db, restaurant=restaurant_data)
    return restaurant

def get_restaurants(db: Session, skip: int = 0, limit: int = 100):
    """
    Fetches all restaurants, pre-loading their associated dishes to avoid extra queries.
    """
    return db.query(Restaurant).options(joinedload(Restaurant.dishes)).offset(skip).limit(limit).all()
