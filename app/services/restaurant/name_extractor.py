
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class RestaurantInfoExtractor:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables.")
        self.client = OpenAI(api_key=self.api_key)

    def extract_info(self, raw_text: str) -> dict:
        """
        Analyzes raw menu text to find the restaurant's name, address, and phone number.
        """
        system_prompt = """
        You are an expert at reading menus. Your task is to find the restaurant's name, address, and phone number from the provided text.
        Return a JSON object with three keys: "name", "address", and "phone_number".
        - The name is usually the most prominent text at the top.
        - If any piece of information is not found, its value should be null.
        - Return only the JSON object. If you cannot determine a name, use 'My Restaurant'.
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Here is the menu text:\n\n{raw_text}"}
                ]
            )

            info = json.loads(response.choices[0].message.content)
            return {
                "name": info.get("name", "My Restaurant"),
                "address": info.get("address"),
                "phone_number": info.get("phone_number")
            }

        except Exception as e:
            print(f"Error extracting restaurant info: {e}")
            return {"name": "My Restaurant", "address": None, "phone_number": None}
