
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class OpenAIImageValidator:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables.")
        self.client = OpenAI(api_key=self.api_key)

    def is_food_image(self, image_url: str) -> bool:
        """
        Uses GPT-4o to determine if an image at a given URL is primarily a photo of food.
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Does this image primarily contain a plated dish of food? Please answer with only the word 'yes' or 'no'."},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": image_url,
                                },
                            },
                        ],
                    }
                ],
                max_tokens=3,
            )

            answer = response.choices[0].message.content.strip().lower()
            print(f"Image validation for {image_url}: AI answered '{answer}'")
            return "yes" in answer

        except Exception as e:
            print(f"Error validating image '{image_url}': {e}")
            # Default to false if validation fails to be safe
            return False
