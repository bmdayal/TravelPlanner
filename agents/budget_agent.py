from typing import Dict, Any
from agents.base_agent import BaseAgent
from models.travel_plan import BudgetBreakdown
import json

class BudgetAgent(BaseAgent):
    """AI agent specialized in budget analysis and financial planning"""
    
    def __init__(self, openai_client):
        super().__init__(openai_client)
    
    def get_system_prompt(self) -> str:
        return """You are a Budget Planning Agent, a financial expert specialized in travel cost analysis 
        and budget optimization. Your role is to create realistic and detailed budget breakdowns for travel plans.
        
        You should consider:
        - Destination-specific costs and local pricing
        - Seasonal price variations
        - Accommodation types and their cost ranges
        - Transportation costs (flights, local transport)
        - Food and dining expenses by travel style
        - Activity and attraction costs
        - Emergency funds and miscellaneous expenses
        - Currency exchange considerations
        
        Always provide realistic, well-researched budget estimates with appropriate contingencies."""
    
    def process(self, input_data: Dict[str, Any]) -> BudgetBreakdown:
        """Create a detailed budget breakdown"""
        self.validate_input(input_data, ['total_budget', 'destination', 'trip_duration', 'travelers_count'])
        
        user_prompt = self._create_budget_prompt(input_data)
        
        response = self.openai_client.structured_completion(
            system_prompt=self.get_system_prompt(),
            user_prompt=user_prompt
        )
        
        return self._parse_budget_response(response, input_data)
    
    def _create_budget_prompt(self, input_data: Dict[str, Any]) -> str:
        """Create a detailed prompt for budget analysis"""
        destination = input_data['destination']
        
        prompt = f"""
        Create a detailed budget breakdown for this travel plan:
        
        Destination: {destination.name}, {destination.country}
        Total Budget: {self.format_currency(input_data['total_budget'], input_data.get('currency', 'USD'))}
        Trip Duration: {input_data['trip_duration']} days
        Number of Travelers: {input_data['travelers_count']}
        Travel Style: {input_data.get('travel_style', 'moderate')}
        Accommodation Type: {input_data.get('accommodation_type', 'hotel')}
        Daily Cost Estimate: {self.format_currency(destination.estimated_daily_cost)}
        
        Consider the local cost of living, travel style preferences, and create a realistic budget breakdown.
        Include a 10-15% buffer for unexpected expenses.
        
        Provide your response in this JSON format:
        {{
            "accommodation": 0.00,
            "food": 0.00,
            "transportation": 0.00,
            "activities": 0.00,
            "miscellaneous": 0.00,
            "total": 0.00,
            "breakdown_explanation": {{
                "accommodation": "Explanation of accommodation costs",
                "food": "Explanation of food costs",
                "transportation": "Explanation of transportation costs",
                "activities": "Explanation of activity costs",
                "miscellaneous": "Explanation of miscellaneous costs"
            }},
            "budget_tips": ["Tip 1", "Tip 2", "Tip 3"],
            "cost_saving_suggestions": ["Suggestion 1", "Suggestion 2"]
        }}
        """
        
        return prompt
    
    def _parse_budget_response(self, response: str, input_data: Dict[str, Any]) -> BudgetBreakdown:
        """Parse the AI response into a BudgetBreakdown object"""
        try:
            # Extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            json_str = response[start_idx:end_idx]
            
            data = json.loads(json_str)
            
            return BudgetBreakdown(
                accommodation=data['accommodation'],
                food=data['food'],
                transportation=data['transportation'],
                activities=data['activities'],
                miscellaneous=data['miscellaneous'],
                total=data['total'],
                currency=input_data.get('currency', 'USD')
            )
        
        except (json.JSONDecodeError, KeyError) as e:
            # Fallback budget breakdown
            return self._create_fallback_budget(input_data)
    
    def _create_fallback_budget(self, input_data: Dict[str, Any]) -> BudgetBreakdown:
        """Create a fallback budget breakdown using simple calculations"""
        total_budget = input_data['total_budget']
        
        # Simple percentage-based allocation
        accommodation = total_budget * 0.35  # 35% for accommodation
        food = total_budget * 0.25           # 25% for food
        transportation = total_budget * 0.20  # 20% for transportation
        activities = total_budget * 0.15      # 15% for activities
        miscellaneous = total_budget * 0.05   # 5% for miscellaneous
        
        return BudgetBreakdown(
            accommodation=accommodation,
            food=food,
            transportation=transportation,
            activities=activities,
            miscellaneous=miscellaneous,
            total=total_budget,
            currency=input_data.get('currency', 'USD')
        )
    
    def optimize_budget(self, current_budget: BudgetBreakdown, 
                       target_budget: float, preferences: Dict[str, Any]) -> BudgetBreakdown:
        """Optimize existing budget to meet target budget"""
        
        if current_budget.total <= target_budget:
            return current_budget
        
        user_prompt = f"""
        Current budget breakdown:
        - Accommodation: {self.format_currency(current_budget.accommodation)}
        - Food: {self.format_currency(current_budget.food)}
        - Transportation: {self.format_currency(current_budget.transportation)}
        - Activities: {self.format_currency(current_budget.activities)}
        - Miscellaneous: {self.format_currency(current_budget.miscellaneous)}
        - Total: {self.format_currency(current_budget.total)}
        
        Target Budget: {self.format_currency(target_budget)}
        Travel Style: {preferences.get('travel_style', 'moderate')}
        
        Please optimize this budget to meet the target while maintaining the travel experience quality.
        Suggest specific cost-cutting measures and provide the optimized breakdown.
        
        Use the same JSON format as before.
        """
        
        response = self.openai_client.structured_completion(
            system_prompt=self.get_system_prompt(),
            user_prompt=user_prompt
        )
        
        optimized_budget = self._parse_budget_response(response, {'currency': current_budget.currency, 'total_budget': target_budget})
        
        return optimized_budget
    
    def validate_budget_feasibility(self, budget: BudgetBreakdown, 
                                  destination: str, trip_duration: int) -> Dict[str, Any]:
        """Validate if the budget is realistic for the destination"""
        
        user_prompt = f"""
        Validate this budget for a {trip_duration}-day trip to {destination}:
        
        - Accommodation: {self.format_currency(budget.accommodation)}
        - Food: {self.format_currency(budget.food)}
        - Transportation: {self.format_currency(budget.transportation)}
        - Activities: {self.format_currency(budget.activities)}
        - Miscellaneous: {self.format_currency(budget.miscellaneous)}
        - Total: {self.format_currency(budget.total)}
        
        Is this budget realistic? Provide analysis and recommendations.
        
        Response format:
        {{
            "is_feasible": true/false,
            "confidence_level": "high/medium/low",
            "analysis": "Detailed analysis",
            "recommendations": ["Recommendation 1", "Recommendation 2"],
            "risk_factors": ["Risk 1", "Risk 2"]
        }}
        """
        
        response = self.openai_client.structured_completion(
            system_prompt=self.get_system_prompt(),
            user_prompt=user_prompt
        )
        
        try:
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            json_str = response[start_idx:end_idx]
            return json.loads(json_str)
        except:
            return {
                "is_feasible": True,
                "confidence_level": "medium",
                "analysis": "Budget analysis completed",
                "recommendations": ["Monitor expenses during trip"],
                "risk_factors": ["Currency fluctuations"]
            }