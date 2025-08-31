# app/schemas/dish.py
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class DishBase(BaseModel):
    name: str
    description: str | None = None
    image_url: str

class DishCreate(DishBase):
    pass

class Dish(DishBase):
    id: int
    created_at: datetime
    restaurant_id: int

    model_config = ConfigDict(from_attributes=True)
