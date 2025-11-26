from openai import OpenAI
import os
from typing import List, Dict, Any
import json

class OpenAIClient:
    """OpenAI client wrapper for the travel planner application"""
    
    def __init__(self):
        self.client = OpenAI(
            api_key=os.environ.get('OPENAI_API_KEY')
        )
        self.model = "gpt-4"
        self.temperature = 0.7
    
    def chat_completion(self, messages: List[Dict[str, str]], 
                       temperature: float = None, 
                       max_tokens: int = 2000) -> str:
        """Get chat completion from OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def structured_completion(self, system_prompt: str, user_prompt: str, 
                            response_format: Dict[str, Any] = None) -> str:
        """Get structured completion with system and user prompts"""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return self.chat_completion(messages)
    
    def function_call_completion(self, messages: List[Dict[str, str]], 
                               functions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get completion with function calling"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                functions=functions,
                function_call="auto",
                temperature=self.temperature
            )
            
            choice = response.choices[0]
            if choice.message.function_call:
                return {
                    'type': 'function_call',
                    'function_name': choice.message.function_call.name,
                    'arguments': json.loads(choice.message.function_call.arguments),
                    'message': choice.message.content
                }
            else:
                return {
                    'type': 'message',
                    'content': choice.message.content
                }
        except Exception as e:
            raise Exception(f"OpenAI function call error: {str(e)}")
    
    def embedding(self, text: str) -> List[float]:
        """Get text embedding"""
        try:
            response = self.client.embeddings.create(
                model="text-embedding-ada-002",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            raise Exception(f"OpenAI embedding error: {str(e)}")
    
    def moderate_content(self, text: str) -> bool:
        """Check if content is appropriate"""
        try:
            response = self.client.moderations.create(input=text)
            return not response.results[0].flagged
        except Exception as e:
            # If moderation fails, err on the side of caution
            return True