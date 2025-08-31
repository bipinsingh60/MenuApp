
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class OpenAIMenuParser:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables.")
        self.client = OpenAI(api_key=self.api_key)

    def parse_menu_text(self, raw_text: str) -> list[dict]:
        # A more robust system prompt
        system_prompt = """
        You are an expert menu parser. Your task is to analyze raw text from a restaurant menu and return a structured JSON object.
        The JSON object must have a single key, "dishes", which contains an array of dish objects.
        
        - Each object in the "dishes" array must have "name" and "description" keys.
        - The "name" should be the official name of the dish.
        - The "description" should contain the ingredients or explanation.
        - CRITICAL: Exclude all non-dish items like category headers (e.g., "APPETIZERS"), prices, dietary markers, and section titles.
        - If a line is clearly a description for the item on the previous line, combine them.
        - If the text is garbled or contains no discernible dishes, return an empty "dishes" array.
        - Return ONLY the JSON object and nothing else.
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

            response_content = response.choices[0].message.content

            # --- DEBUGGING ---
            print("----------- OpenAI Raw JSON Response -----------")
            print(response_content)
            print("------------------------------------------------")

            result_data = json.loads(response_content)

            # Check for a dict with a 'dishes' key, which should be a list
            if isinstance(result_data, dict) and 'dishes' in result_data and isinstance(result_data['dishes'], list):
                return result_data['dishes']
            else:
                print("Warning: OpenAI returned JSON in an unexpected format.")
                return []

        except Exception as e:
            print(f"Error parsing menu with OpenAI: {e}")
            return []