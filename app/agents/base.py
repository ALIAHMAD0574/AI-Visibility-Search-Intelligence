import os
import json
from openai import OpenAI
from google import genai
from google.genai import types
import logging

logger = logging.getLogger(__name__)

class BaseAgent:
    def __init__(self):
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.client_type = None
        
        if self.gemini_api_key and self.gemini_api_key != "AIzaSy...":
            self.gemini_client = genai.Client(api_key=self.gemini_api_key)
            self.client_type = 'gemini'
        elif self.openai_api_key and self.openai_api_key != "sk-...":
            self.openai_client = OpenAI(api_key=self.openai_api_key)
            self.client_type = 'openai'
        else:
            logger.warning("No valid API keys set. Using mocked LLM responses.")
            
    def call_llm_json(self, system_prompt, user_prompt, mock_response=None):
        if not self.client_type:
            return mock_response
            
        try:
            if self.client_type == 'gemini':
                prompt = f"System: {system_prompt}\n\nUser: {user_prompt}"
                response = self.gemini_client.models.generate_content(
                    model=os.getenv('GEMINI_MODEL_NAME', 'gemini-2.5-flash'),
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                    ),
                )
                return json.loads(response.text)

            elif self.client_type == 'openai':
                response = self.openai_client.chat.completions.create(
                    model=os.getenv('OPENAI_MODEL_NAME', 'gpt-4o'),
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ]
                )
                content = response.choices[0].message.content
                return json.loads(content)
                
        except json.JSONDecodeError:
            logger.error(f"Failed to decode JSON from {self.client_type}")
            return mock_response
        except Exception as e:
            logger.error(f"LLM call failed with {self.client_type}: {e}")
            return mock_response
