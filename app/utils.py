import re
import json
import time
from typing import List, Dict, Any, Optional, Tuple
from collections import Counter
from groq import Groq
from app.config import settings

class TextProcessor:
    @staticmethod
    def tokenize(text: str) -> List[str]:
        text = re.sub(r'[^\w\s]', ' ', text)
        return [w for w in text.split() if len(w) > 2]
    
    @staticmethod
    def count_words(text: str) -> int:
        text = re.sub(r'#+ ', '', text)
        text = re.sub(r'\*\*', '', text)
        text = re.sub(r'[^\w\s]', ' ', text)
        return len([w for w in text.split() if w.strip()])
    
    @staticmethod
    def clean_text(text: str) -> str:
        if not text:
            return ""
        text = " ".join(text.split())
        entities = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot': '"', '&#39;': "'", '&nbsp;': ' '}
        for entity, replacement in entities.items():
            text = text.replace(entity, replacement)
        return text.strip()
    
    @staticmethod
    def is_meaningful_word(word: str) -> bool:
        stop_words = {'the', 'and', 'for', 'that', 'this', 'with', 'from', 'you', 'are', 'can', 'has', 'have', 'was', 'were', 'been', 'will', 'your', 'our', 'their', 'what', 'when', 'where', 'who', 'why', 'how', 'all', 'more', 'most', 'some', 'but', 'not', 'its'}
        return word not in stop_words and len(word) > 3
    
    @staticmethod
    def is_meaningful_phrase(phrase: str) -> bool:
        meaningless = ['in the', 'of the', 'to the', 'for the', 'on the', 'you can', 'you need', 'this is', 'that are']
        return phrase not in meaningless and not phrase.startswith('the ')

class LLMService:
    def __init__(self):
        self.client = Groq(api_key=settings.groq_api_key)
        self.model = settings.groq_model
        self.temperature = settings.groq_temperature
        self.max_tokens = settings.groq_max_tokens
    
    def generate(self, prompt: str, system: Optional[str] = None, temp: Optional[float] = None, max_tok: Optional[int] = None, json_mode: bool = False) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        for attempt in range(settings.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temp or self.temperature,
                    max_tokens=max_tok or self.max_tokens,
                    response_format={"type": "json_object"} if json_mode else {"type": "text"}
                )
                content = response.choices[0].message.content
                if not content or len(content.strip()) < 10:
                    raise Exception(f"LLM returned empty or very short content: {len(content) if content else 0} chars")
                return content
            except Exception as e:
                error_msg = f"LLM attempt {attempt + 1}/{settings.max_retries} failed: {e}"
                print(f"    {error_msg}")
                if attempt < settings.max_retries - 1:
                    wait_time = settings.retry_delay * (2 ** attempt)
                    print(f"    Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise Exception(f"LLM failed after {settings.max_retries} attempts: {e}")
    
    def generate_json(self, prompt: str, system: Optional[str] = None, temp: Optional[float] = None) -> Dict[str, Any]:
        response = self.generate(prompt, system, temp, json_mode=True)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
                return json.loads(json_str)
            raise Exception(f"Failed to parse JSON: {response}")

llm = LLMService()
text_processor = TextProcessor()

