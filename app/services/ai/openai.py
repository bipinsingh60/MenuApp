
from openai import OpenAI
import os
from dotenv import load_dotenv
from app.services.ai.image_service import AIImageService

load_dotenv()

class OpenAIImageService(AIImageService):
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables.")
        # Initialize the client with the API key
        self.client = OpenAI(api_key=self.api_key)

    def generate_image(self, dish_name: str, description: str) -> str:
        prompt = f"A photorealistic image of {dish_name}, described as '{description}'. Food photography, high detail, studio lighting."
        try:
            # This is the new syntax for openai v1.0.0+
            response = self.client.images.generate(
                model="dall-e-2", # Or "dall-e-3" if you have access
                prompt=prompt,
                n=1,
                size="512x512",
                response_format="url"
            )
            # The URL is accessed differently in the new version
            return response.data[0].url
        except Exception as e:
            # This will print the specific error from OpenAI to your terminal
            print(f"Error generating image with OpenAI: {e}")
            return "https://placehold.co/512x512/ccc/FFFFFF?text=Image+Failed"
