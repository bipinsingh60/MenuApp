
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class OpenAIDescriptionGenerator:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables.")
        self.client = OpenAI(api_key=self.api_key)

    def generate_description(self, dish_name: str) -> str:
        """
        Generates a short, appealing menu description for a given dish name.
        """
        system_prompt = "You are a creative food writer. Your task is to write a short, appealing menu description for the given dish name. The description should be a single sentence and no more than 15 words. Do not include the dish name in your response. If the dish name seems like placeholder text (e.g., 'Lorem Ipsum'), respond with an empty string."

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": dish_name}
                ],
                max_tokens=50,
                temperature=0.7,
            )

            description = response.choices[0].message.content.strip()
            return description

        except Exception as e:
            print(f"Error generating description for '{dish_name}': {e}")
            return f"A classic and delicious version of {dish_name}." # Fallback description
