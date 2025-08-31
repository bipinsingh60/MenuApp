# app/schemas/restaurant.py
from pydantic import BaseModel
from typing import List
from .dish import Dish

class RestaurantBase(BaseModel):
    name: str
    address: str | None = None
    phone_number: str | None = None

class RestaurantCreate(RestaurantBase):
    pass

class Restaurant(RestaurantBase):
    id: int
    dishes: List[Dish] = []

    class Config:
        orm_mode = True

# This is a new schema for our API response
class MenuResponse(BaseModel):
    restaurant_name: str
    dishes: List[Dish]
