
import os
from googleapiclient.discovery import build
from dotenv import load_dotenv
from app.services.ai.image_service import AIImageService

load_dotenv()

# Simple in-memory cache
image_cache = {}

class GoogleImageSearchService(AIImageService):
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.cse_id = os.getenv("GOOGLE_CSE_ID")
        if not self.api_key or not self.cse_id:
            raise ValueError("GOOGLE_API_KEY and GOOGLE_CSE_ID must be set in .env")
        self.service = build("customsearch", "v1", developerKey=self.api_key)

    def _search_google(self, dish_name: str, description: str) -> str:
        query = f"photograph of plated '{dish_name}' food"

        if query in image_cache:
            print(f"Cache hit for '{dish_name}'. Using cached image.")
            return image_cache[query]

        # This part can now raise an HttpError
        res = self.service.cse().list(
            q=query,
            cx=self.cse_id,
            searchType='image',
            num=1,
            imgSize='LARGE',
            safe='high',
            fileType='jpg,png'
        ).execute()

        if 'items' in res and len(res['items']) > 0:
            image_url = res['items'][0]['link']
            image_cache[query] = image_url
            return image_url
        else:
            return "https://placehold.co/512x512/ccc/FFFFFF?text=No+Image+Found"

    def generate_image(self, dish_name: str, description: str) -> str:
        try:
            return self._search_google(dish_name, description)
        except Exception as e:
            print(f"Error searching for image with Google: {e}")
            return "https://placehold.co/512x512/ccc/FFFFFF?text=Search+Failed"
