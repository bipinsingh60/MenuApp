import os
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from dotenv import load_dotenv

from app.services.ai.image_service import AIImageService

load_dotenv()

class GoogleImageSearchService:
    """A dedicated service to interact with the Google Custom Search API."""
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.cse_id = os.getenv("GOOGLE_CSE_ID")
        if not self.api_key or not self.cse_id:
            raise ValueError("GOOGLE_API_KEY and GOOGLE_CSE_ID must be set in .env")
        self.service = build("customsearch", "v1", developerKey=self.api_key)

    def get_image_urls(self, query: str) -> list[str]:
        """Searches Google for images and returns a list of URL candidates."""
        try:
            res = self.service.cse().list(
                q=query,
                cx=self.cse_id,
                searchType='image',
                num=5,  # Get top 5 images
                imgSize='LARGE',
                safe='high',
                fileType='jpg,png'
            ).execute()

            if 'items' in res and len(res['items']) > 0:
                return [item['link'] for item in res['items']]
            else:
                return []
        except HttpError as e:
            # Log specific HTTP errors, especially quota errors (429)
            print(f"Google Search HTTP Error: {e.resp.status} {e.reason}")
            return []
        except Exception as e:
            print(f"An unexpected error occurred in GoogleImageSearchService: {e}")
            return []

class ImageRetriever:
    """A simple retriever class that currently only uses Google Search."""
    def __init__(self):
        self.google_search_service = GoogleImageSearchService()

    def get_image_candidates(self, query: str) -> list[str]:
        """
        Fetches a list of image candidates from Google Search.
        The fallback logic is now handled by the calling task.
        """
        print(f"Finding image candidates with Google Search for query: '{query}'...")
        return self.google_search_service.get_image_urls(query)
