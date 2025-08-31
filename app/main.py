from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.api.routes import router as api_router
from app.db.session import engine, get_db
# FIX: Import the models from the new consolidated models file
from app.models import Dish, Restaurant, Base
from app.crud import restaurant as restaurant_crud
import os

os.makedirs("media", exist_ok=True)

# FIX: Create all tables based on the new consolidated Base
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Menu Image Generator")

app.mount("/media", StaticFiles(directory="media"), name="media")
templates = Jinja2Templates(directory="templates")
app.include_router(api_router, prefix="/api")

@app.get("/", response_class=HTMLResponse)
def upload_page(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})

@app.get("/gallery", response_class=HTMLResponse)
def view_gallery(request: Request, db: Session = Depends(get_db)):
    """
    Renders the HTML gallery page, now grouped by restaurant.
    """
    restaurants = restaurant_crud.get_restaurants(db=db)
    return templates.TemplateResponse("gallery.html", {"request": request, "restaurants": restaurants})
