from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.travel_plan import DayItinerary, Activity, Accommodation
from datetime import datetime, timedelta
import json

class ItineraryAgent(BaseAgent):
    """AI agent specialized in creating detailed day-by-day itineraries"""
    
    def __init__(self, openai_client):
        super().__init__(openai_client)
    
    def get_system_prompt(self) -> str:
        return """You are an Itinerary Planning Agent, an expert travel consultant specialized in creating 
        detailed, practical, and engaging day-by-day travel itineraries. Your role is to optimize travel 
        experiences by carefully planning activities, timing, and logistics.
        
        You should consider:
        - Logical flow and proximity of activities
        - Opening hours and seasonal availability
        - Transportation time between locations
        - Energy levels and pacing throughout the day
        - Weather considerations and backup plans
        - Local customs and cultural sensitivity
        - Budget constraints for each activity
        - Traveler interests and preferences
        
        Create realistic, enjoyable itineraries that maximize the travel experience while remaining practical."""
    
    def process(self, input_data: Dict[str, Any]) -> List[DayItinerary]:
        """Create a complete day-by-day itinerary"""
        required_fields = ['destination', 'trip_duration', 'start_date', 'budget_breakdown', 'preferences']
        self.validate_input(input_data, required_fields)
        
        itinerary = []
        start_date = datetime.strptime(input_data['start_date'], '%Y-%m-%d')
        
        for day in range(1, input_data['trip_duration'] + 1):
            current_date = start_date + timedelta(days=day - 1)
            day_itinerary = self._create_day_itinerary(day, current_date, input_data)
            itinerary.append(day_itinerary)
        
        return itinerary
    
    def _create_day_itinerary(self, day_number: int, date: datetime, 
                            input_data: Dict[str, Any]) -> DayItinerary:
        """Create itinerary for a specific day"""
        
        user_prompt = self._create_itinerary_prompt(day_number, date, input_data)
        
        response = self.openai_client.structured_completion(
            system_prompt=self.get_system_prompt(),
            user_prompt=user_prompt
        )
        
        return self._parse_day_itinerary(response, day_number, date, input_data)
    
    def _create_itinerary_prompt(self, day_number: int, date: datetime, 
                               input_data: Dict[str, Any]) -> str:
        """Create detailed prompt for day itinerary"""
        destination = input_data['destination']
        preferences = input_data['preferences']
        budget = input_data['budget_breakdown']
        
        daily_activity_budget = budget.activities / input_data['trip_duration']
        daily_food_budget = budget.food / input_data['trip_duration']
        
        interests_str = ", ".join(preferences.get('interests', []))
        
        prompt = f"""
        Plan a detailed itinerary for Day {day_number} of a trip to {destination.name}, {destination.country}.
        
        Trip Details:
        - Date: {date.strftime('%Y-%m-%d')} ({date.strftime('%A')})
        - Day {day_number} of {input_data['trip_duration']} days
        - Number of travelers: {preferences['travelers_count']}
        - Travel style: {preferences.get('travel_style', 'moderate')}
        - Interests: {interests_str}
        
        Budget for this day:
        - Activities budget: {self.format_currency(daily_activity_budget)}
        - Food budget: {self.format_currency(daily_food_budget)}
        
        Available attractions: {', '.join(destination.attractions[:5])}
        
        Plan considerations:
        - {'Arrival day - include airport transfer and lighter activities' if day_number == 1 else ''}
        - {'Departure day - plan around checkout/travel times' if day_number == input_data['trip_duration'] else ''}
        - Include 3-5 activities with realistic timing
        - Include meal recommendations (breakfast, lunch, dinner)
        - Consider transportation between locations
        - Account for rest periods and flexibility
        
        Provide response in this JSON format:
        {{
            "activities": [
                {{
                    "name": "Activity Name",
                    "description": "Detailed description",
                    "duration": "2 hours",
                    "cost": 25.00,
                    "category": "sightseeing/adventure/cultural/food",
                    "location": "Specific location/address",
                    "best_time": "Morning/Afternoon/Evening"
                }}
            ],
            "accommodation": {{
                "name": "Hotel/Accommodation Name",
                "type": "{preferences.get('accommodation_type', 'hotel')}",
                "location": "Area/District",
                "price_per_night": 100.00,
                "rating": 4.2,
                "amenities": ["WiFi", "Breakfast", "Pool"]
            }},
            "meals": [
                {{
                    "type": "breakfast/lunch/dinner",
                    "restaurant": "Restaurant Name",
                    "cuisine": "Local/International",
                    "estimated_cost": 15.00,
                    "location": "Area"
                }}
            ],
            "transportation": [
                {{
                    "type": "taxi/bus/metro/walking",
                    "route": "From A to B",
                    "cost": 5.00,
                    "duration": "15 minutes"
                }}
            ],
            "estimated_cost": 150.00,
            "daily_tips": ["Tip for this specific day"]
        }}
        """
        
        return prompt
    
    def _parse_day_itinerary(self, response: str, day_number: int, 
                           date: datetime, input_data: Dict[str, Any]) -> DayItinerary:
        """Parse AI response into DayItinerary object"""
        try:
            # Extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            json_str = response[start_idx:end_idx]
            
            data = json.loads(json_str)
            
            # Parse activities
            activities = []
            for activity_data in data.get('activities', []):
                activity = Activity(
                    name=activity_data['name'],
                    description=activity_data['description'],
                    duration=activity_data['duration'],
                    cost=activity_data['cost'],
                    category=activity_data['category'],
                    location=activity_data['location'],
                    best_time=activity_data.get('best_time')
                )
                activities.append(activity)
            
            # Parse accommodation
            accommodation = None
            if 'accommodation' in data and data['accommodation']:
                accommodation = Accommodation(
                    name=data['accommodation']['name'],
                    type=data['accommodation']['type'],
                    location=data['accommodation']['location'],
                    price_per_night=data['accommodation']['price_per_night'],
                    rating=data['accommodation']['rating'],
                    amenities=data['accommodation']['amenities']
                )
            
            return DayItinerary(
                day=day_number,
                date=date.strftime('%Y-%m-%d'),
                location=input_data['destination'].name,
                activities=activities,
                accommodation=accommodation,
                meals=data.get('meals', []),
                transportation=data.get('transportation', []),
                estimated_cost=data.get('estimated_cost', 0.0)
            )
        
        except (json.JSONDecodeError, KeyError) as e:
            # Create fallback itinerary
            return self._create_fallback_day_itinerary(day_number, date, input_data)
    
    def _create_fallback_day_itinerary(self, day_number: int, date: datetime, 
                                     input_data: Dict[str, Any]) -> DayItinerary:
        """Create a simple fallback itinerary"""
        destination = input_data['destination']
        
        # Create basic activities from destination attractions
        activities = []
        for i, attraction in enumerate(destination.attractions[:3]):
            activity = Activity(
                name=attraction,
                description=f"Visit {attraction}",
                duration="2-3 hours",
                cost=25.0,
                category="sightseeing",
                location=destination.name,
                best_time="Morning" if i == 0 else "Afternoon"
            )
            activities.append(activity)
        
        # Basic accommodation
        accommodation = Accommodation(
            name=f"Hotel in {destination.name}",
            type="hotel",
            location=destination.name,
            price_per_night=destination.estimated_daily_cost * 0.4,
            rating=4.0,
            amenities=["WiFi", "Breakfast"]
        )
        
        # Basic meals
        meals = [
            {"type": "breakfast", "restaurant": "Local Cafe", "cuisine": "Local", "estimated_cost": 15.0},
            {"type": "lunch", "restaurant": "Restaurant", "cuisine": "Local", "estimated_cost": 25.0},
            {"type": "dinner", "restaurant": "Local Restaurant", "cuisine": "Traditional", "estimated_cost": 35.0}
        ]
        
        return DayItinerary(
            day=day_number,
            date=date.strftime('%Y-%m-%d'),
            location=destination.name,
            activities=activities,
            accommodation=accommodation if day_number == 1 else None,
            meals=meals,
            transportation=[],
            estimated_cost=destination.estimated_daily_cost
        )
    
    def optimize_itinerary(self, itinerary: List[DayItinerary], 
                         optimization_request: str) -> List[DayItinerary]:
        """Optimize existing itinerary based on specific request"""
        
        user_prompt = f"""
        Current itinerary summary:
        {self._summarize_itinerary(itinerary)}
        
        Optimization request: {optimization_request}
        
        Please suggest optimizations and provide the improved itinerary.
        Consider factors like timing, budget, logistics, and traveler experience.
        """
        
        response = self.openai_client.structured_completion(
            system_prompt=self.get_system_prompt(),
            user_prompt=user_prompt
        )
        
        # For now, return original itinerary with modifications
        # In a full implementation, this would parse the optimization response
        return itinerary
    
    def _summarize_itinerary(self, itinerary: List[DayItinerary]) -> str:
        """Create a summary of the current itinerary"""
        summary = []
        for day in itinerary:
            activities_str = ", ".join([activity.name for activity in day.activities])
            summary.append(f"Day {day.day}: {activities_str} (Cost: {self.format_currency(day.estimated_cost)})")
        
        return "\n".join(summary)