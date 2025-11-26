from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.travel_plan import Destination
import json

class DestinationAgent(BaseAgent):
    """AI agent specialized in destination research and recommendations"""
    
    def __init__(self, openai_client):
        super().__init__(openai_client)
    
    def get_system_prompt(self) -> str:
        return """You are a Destination Research Agent, an expert travel consultant with extensive knowledge 
        of global destinations. Your role is to analyze user preferences and recommend the best destinations 
        that match their criteria including budget, interests, travel style, and duration.
        
        You should consider factors like:
        - Seasonal weather and best times to visit
        - Local culture and customs
        - Safety and travel requirements
        - Cost of living and tourist expenses
        - Available activities and attractions
        - Transportation accessibility
        
        Always provide detailed, accurate information and practical recommendations."""
    
    def process(self, preferences: Dict[str, Any]) -> Destination:
        """Analyze preferences and recommend a destination"""
        self.validate_input(preferences, ['budget', 'preferred_location', 'trip_duration', 'travel_style'])
        
        user_prompt = self._create_destination_prompt(preferences)
        
        response = self.openai_client.structured_completion(
            system_prompt=self.get_system_prompt(),
            user_prompt=user_prompt
        )
        
        return self._parse_destination_response(response, preferences)
    
    def _create_destination_prompt(self, preferences: Dict[str, Any]) -> str:
        """Create a detailed prompt for destination recommendation"""
        interests_str = ", ".join(preferences.get('interests', []))
        
        prompt = f"""
        Analyze these travel preferences and recommend the best destination:
        
        Budget: {self.format_currency(preferences['budget'], preferences.get('currency', 'USD'))}
        Preferred Location/Region: {preferences['preferred_location']}
        Trip Duration: {preferences['trip_duration']} days
        Number of Travelers: {preferences['travelers_count']}
        Travel Style: {preferences['travel_style']}
        Interests: {interests_str}
        Accommodation Type: {preferences.get('accommodation_type', 'hotel')}
        Departure Date: {preferences.get('departure_date', 'Flexible')}
        
        Please recommend a specific destination that best matches these criteria. Consider:
        1. Whether the budget is realistic for the chosen destination
        2. The best time to visit vs the departure date
        3. Available activities matching their interests
        4. Overall travel experience for their style and duration
        
        Provide your response in the following JSON format:
        {{
            "name": "City/Destination Name",
            "country": "Country Name",
            "description": "Detailed description of why this destination is perfect for them",
            "best_time_to_visit": "Best months/seasons to visit",
            "attractions": ["List", "of", "main", "attractions", "and", "activities"],
            "estimated_daily_cost": 150.00,
            "reasons": ["Reason 1", "Reason 2", "Reason 3"],
            "travel_tips": ["Tip 1", "Tip 2", "Tip 3"]
        }}
        """
        
        return prompt
    
    def _parse_destination_response(self, response: str, preferences: Dict[str, Any]) -> Destination:
        """Parse the AI response into a Destination object"""
        try:
            # Extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            json_str = response[start_idx:end_idx]
            
            data = json.loads(json_str)
            
            return Destination(
                name=data['name'],
                country=data['country'],
                description=data['description'],
                best_time_to_visit=data['best_time_to_visit'],
                attractions=data['attractions'],
                estimated_daily_cost=data['estimated_daily_cost'],
                currency=preferences.get('currency', 'USD')
            )
        
        except (json.JSONDecodeError, KeyError) as e:
            # Fallback parsing if JSON parsing fails
            return self._fallback_parse_destination(response, preferences)
    
    def _fallback_parse_destination(self, response: str, preferences: Dict[str, Any]) -> Destination:
        """Fallback method to parse destination from text response"""
        # Simple fallback - create destination from preferred location
        preferred_location = preferences['preferred_location']
        
        return Destination(
            name=preferred_location,
            country="Unknown",
            description=f"Recommended destination based on your preferences: {response[:200]}...",
            best_time_to_visit="Year-round",
            attractions=["Local attractions", "Cultural sites", "Natural landmarks"],
            estimated_daily_cost=preferences['budget'] / preferences['trip_duration'],
            currency=preferences.get('currency', 'USD')
        )
    
    def get_alternative_destinations(self, preferences: Dict[str, Any], 
                                  exclude_destinations: List[str] = None) -> List[Destination]:
        """Get alternative destination recommendations"""
        exclude_str = f"Exclude these destinations: {', '.join(exclude_destinations)}" if exclude_destinations else ""
        
        user_prompt = f"""
        {self._create_destination_prompt(preferences)}
        
        {exclude_str}
        
        Please provide 3 alternative destinations that also match the criteria.
        Format each as a separate JSON object.
        """
        
        response = self.openai_client.structured_completion(
            system_prompt=self.get_system_prompt(),
            user_prompt=user_prompt
        )
        
        # Parse multiple destinations from response
        destinations = []
        try:
            # Split response by JSON objects and parse each
            json_objects = response.split('}\n{')
            for i, json_str in enumerate(json_objects):
                if i == 0:
                    json_str = json_str + '}'
                elif i == len(json_objects) - 1:
                    json_str = '{' + json_str
                else:
                    json_str = '{' + json_str + '}'
                
                destinations.append(self._parse_destination_response(json_str, preferences))
        
        except Exception:
            # Return single destination as fallback
            destinations = [self.process(preferences)]
        
        return destinations[:3]