from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from agents.destination_agent import DestinationAgent
from agents.budget_agent import BudgetAgent
from agents.itinerary_agent import ItineraryAgent
from models.travel_plan import TravelPlan
from datetime import datetime, timedelta

class TravelCoordinator(BaseAgent):
    """Master coordinator that orchestrates all travel planning agents"""
    
    def __init__(self, openai_client):
        super().__init__(openai_client)
        self.destination_agent = DestinationAgent(openai_client)
        self.budget_agent = BudgetAgent(openai_client)
        self.itinerary_agent = ItineraryAgent(openai_client)
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process method required by BaseAgent - delegates to create_travel_plan"""
        travel_plan = self.create_travel_plan(input_data)
        return travel_plan.to_dict()
    
    def get_system_prompt(self) -> str:
        return """You are the Travel Coordinator, a master travel planning agent that orchestrates 
        multiple specialized agents to create comprehensive travel plans. Your role is to ensure 
        all components work together harmoniously and the final plan is cohesive, realistic, and 
        meets the traveler's requirements.
        
        You coordinate between:
        - Destination research and selection
        - Budget analysis and optimization
        - Detailed itinerary creation
        - Quality assurance and validation
        
        Always ensure the final travel plan is practical, well-balanced, and provides excellent value."""
    
    def create_travel_plan(self, preferences: Dict[str, Any]) -> TravelPlan:
        """Create a complete travel plan using all agents"""
        try:
            # Step 1: Get destination recommendation
            print("🌍 Analyzing destination options...")
            destination = self.destination_agent.process(preferences)
            
            # Step 2: Create budget breakdown
            print("💰 Creating budget breakdown...")
            budget_input = {
                'total_budget': preferences['budget'],
                'destination': destination,
                'trip_duration': preferences['trip_duration'],
                'travelers_count': preferences['travelers_count'],
                'travel_style': preferences.get('travel_style', 'moderate'),
                'accommodation_type': preferences.get('accommodation_type', 'hotel'),
                'currency': preferences.get('currency', 'USD')
            }
            budget_breakdown = self.budget_agent.process(budget_input)
            
            # Step 3: Validate budget feasibility
            budget_validation = self.budget_agent.validate_budget_feasibility(
                budget_breakdown, destination.name, preferences['trip_duration']
            )
            
            # Optimize budget if not feasible
            if not budget_validation.get('is_feasible', True):
                print("⚖️ Optimizing budget...")
                budget_breakdown = self.budget_agent.optimize_budget(
                    budget_breakdown, preferences['budget'], preferences
                )
            
            # Step 4: Create detailed itinerary
            print("📅 Creating detailed itinerary...")
            start_date = preferences.get('departure_date', 
                                       (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'))
            end_date = (datetime.strptime(start_date, '%Y-%m-%d') + 
                       timedelta(days=preferences['trip_duration'] - 1)).strftime('%Y-%m-%d')
            
            itinerary_input = {
                'destination': destination,
                'trip_duration': preferences['trip_duration'],
                'start_date': start_date,
                'budget_breakdown': budget_breakdown,
                'preferences': preferences
            }
            itinerary = self.itinerary_agent.process(itinerary_input)
            
            # Step 5: Generate travel tips and packing list
            print("✈️ Generating travel tips...")
            travel_tips = self._generate_travel_tips(destination, preferences)
            packing_list = self._generate_packing_list(destination, preferences)
            
            # Step 6: Create final travel plan
            travel_plan = TravelPlan(
                destination=destination,
                trip_duration=preferences['trip_duration'],
                start_date=start_date,
                end_date=end_date,
                travelers_count=preferences['travelers_count'],
                budget_breakdown=budget_breakdown,
                itinerary=itinerary,
                travel_tips=travel_tips,
                packing_list=packing_list
            )
            
            print("✅ Travel plan created successfully!")
            return travel_plan
        
        except Exception as e:
            raise Exception(f"Error creating travel plan: {str(e)}")
    
    def modify_plan(self, current_plan: Dict[str, Any], 
                   modification_request: str, preferences: Dict[str, Any]) -> TravelPlan:
        """Modify an existing travel plan based on user request"""
        
        user_prompt = f"""
        Current travel plan summary:
        Destination: {current_plan['destination']['name']}, {current_plan['destination']['country']}
        Duration: {current_plan['trip_duration']} days
        Budget: {self.format_currency(current_plan['budget_breakdown']['total'])}
        
        Modification request: {modification_request}
        
        Please analyze this request and determine what changes need to be made.
        Consider impact on budget, itinerary, and overall feasibility.
        
        Response should include:
        1. What needs to be changed
        2. Impact on budget
        3. Recommended adjustments
        """
        
        analysis = self.openai_client.structured_completion(
            system_prompt=self.get_system_prompt(),
            user_prompt=user_prompt
        )
        
        # Recreate travel plan with modifications
        # For now, return the original plan - in full implementation, 
        # this would intelligently modify based on the analysis
        return TravelPlan.from_dict(current_plan)
    
    def _generate_travel_tips(self, destination, preferences: Dict[str, Any]) -> List[str]:
        """Generate travel tips using AI"""
        
        user_prompt = f"""
        Generate 8-10 practical travel tips for a trip to {destination.name}, {destination.country}.
        
        Consider:
        - Trip duration: {preferences['trip_duration']} days
        - Travel style: {preferences.get('travel_style', 'moderate')}
        - Traveler count: {preferences['travelers_count']}
        - Season/timing: {destination.best_time_to_visit}
        
        Focus on practical, actionable advice about:
        - Local customs and etiquette
        - Money and payments
        - Transportation tips
        - Safety considerations
        - Cultural experiences
        - Food and dining
        - Communication
        - Packing essentials
        
        Format as a simple list, one tip per line.
        """
        
        response = self.openai_client.structured_completion(
            system_prompt="You are a travel expert providing practical, actionable travel tips.",
            user_prompt=user_prompt
        )
        
        # Parse tips from response
        tips = [line.strip() for line in response.split('\n') if line.strip()]
        # Remove numbering if present
        tips = [tip.split('. ', 1)[-1] if '. ' in tip else tip for tip in tips]
        
        return tips[:10]  # Limit to 10 tips
    
    def _generate_packing_list(self, destination, preferences: Dict[str, Any]) -> List[str]:
        """Generate packing list using AI"""
        
        user_prompt = f"""
        Generate a comprehensive packing list for a {preferences['trip_duration']}-day trip 
        to {destination.name}, {destination.country}.
        
        Consider:
        - Destination climate and weather
        - Trip duration: {preferences['trip_duration']} days
        - Travel style: {preferences.get('travel_style', 'moderate')}
        - Activities: {', '.join(destination.attractions[:3])}
        - Season: {destination.best_time_to_visit}
        
        Include categories:
        - Clothing (weather-appropriate)
        - Electronics and gadgets
        - Health and hygiene
        - Travel documents
        - Activities-specific items
        - Comfort items
        
        Format as a simple list, one item per line.
        Keep items practical and essential.
        """
        
        response = self.openai_client.structured_completion(
            system_prompt="You are a travel expert creating practical packing lists.",
            user_prompt=user_prompt
        )
        
        # Parse packing items from response
        items = [line.strip() for line in response.split('\n') if line.strip()]
        # Remove numbering if present
        items = [item.split('. ', 1)[-1] if '. ' in item else item for item in items]
        
        return items[:25]  # Limit to 25 items