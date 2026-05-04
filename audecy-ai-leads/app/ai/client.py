import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from app.config import LLM_MODEL

class GeminiClient:
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        
        if self.api_key and self.api_key != "your_gemini_api_key_here":
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except ImportError:
                print("WARNING: google-genai not installed. Run: pip install google-genai")
        else:
            print("WARNING: GEMINI_API_KEY not set. AI functions will return mocks.")

    def generate(self, prompt: str) -> str:
        if not self.client:
            return "[Mock AI Response] User appears to be building a SaaS platform. Needs fast dev execution based on bio."
        try:
            response = self.client.models.generate_content(
                model=LLM_MODEL, 
                contents=prompt
            )
            return response.text.strip()
        except Exception as e:
            print(f"AI Generation error: {e}")
            return f"[AI Error: {e}]"
