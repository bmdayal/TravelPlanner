from abc import ABC, abstractmethod
from typing import Dict, Any, List
from utils.openai_client import OpenAIClient

class BaseAgent(ABC):
    """Base class for all AI agents"""
    
    def __init__(self, openai_client: OpenAIClient):
        self.openai_client = openai_client
        self.agent_name = self.__class__.__name__
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data and return results"""
        pass
    
    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent"""
        return f"You are {self.agent_name}, an expert AI assistant specialized in travel planning."
    
    def validate_input(self, input_data: Dict[str, Any], required_fields: List[str]) -> bool:
        """Validate that required fields are present in input data"""
        for field in required_fields:
            if field not in input_data or not input_data[field]:
                raise ValueError(f"Missing required field: {field}")
        return True
    
    def format_currency(self, amount: float, currency: str = "USD") -> str:
        """Format currency amount"""
        if currency == "USD":
            return f"${amount:,.2f}"
        elif currency == "EUR":
            return f"€{amount:,.2f}"
        elif currency == "GBP":
            return f"£{amount:,.2f}"
        else:
            return f"{amount:,.2f} {currency}"