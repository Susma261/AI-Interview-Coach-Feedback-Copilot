# services/mistral_client.py
import os
import requests
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

class MistralClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY is missing. Please check your .env file.")
        self.api_url = "https://api.mistral.ai/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
        


    def call_llm(self, prompt, model="open-mistral-7b"):
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a helpful and concise interview analysis assistant."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }

        response = requests.post(self.api_url, headers=self.headers, json=payload)

        if response.status_code == 200:
            try:
                return response.json()["choices"][0]["message"]["content"]
            except Exception as e:
                raise RuntimeError(f"Invalid response format: {e}")
        else:
            raise ConnectionError(f"Mistral API call failed: {response.status_code} - {response.text}")
