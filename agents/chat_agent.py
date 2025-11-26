from typing import Dict, Any, List
from agents.base_agent import BaseAgent
import json

class ChatAgent(BaseAgent):
    """AI agent specialized in handling chat interactions about travel plans"""
    
    def __init__(self, openai_client):
        super().__init__(openai_client)
        self.conversation_history = []
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process method required by BaseAgent - delegates to get_response"""
        user_message = input_data.get('message', '')
        travel_plan = input_data.get('travel_plan', {})
        preferences = input_data.get('preferences', {})
        
        response = self.get_response(user_message, travel_plan, preferences)
        return {'response': response, 'status': 'success'}
    
    def get_system_prompt(self) -> str:
        return """You are a Travel Chat Agent, an expert travel assistant that helps users 
        understand, modify, and get information about their travel plans. You have access to 
        the user's complete travel plan and can answer questions, provide recommendations, 
        and suggest modifications.
        
        Your capabilities include:
        - Answering questions about the travel plan
        - Explaining itinerary details
        - Suggesting modifications and alternatives
        - Providing additional travel advice
        - Helping with specific concerns or requests
        - Offering local insights and recommendations
        
        Always be helpful, friendly, and provide accurate, practical information based on 
        the travel plan context."""
    
    def get_response(self, user_message: str, travel_plan: Dict[str, Any], 
                    preferences: Dict[str, Any]) -> str:
        """Get chat response with travel plan context"""
        
        # Add travel plan context to the conversation
        context = self._create_context_prompt(travel_plan, preferences)
        
        # Create messages for OpenAI
        messages = [
            {"role": "system", "content": f"{self.get_system_prompt()}\n\n{context}"},
        ]
        
        # Add conversation history
        for msg in self.conversation_history[-6:]:  # Keep last 6 messages for context
            messages.append(msg)
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        try:
            response = self.openai_client.chat_completion(messages, temperature=0.8)
            
            # Store in conversation history
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": response})
            
            return response
        
        except Exception as e:
            return f"I apologize, but I'm having trouble processing your request right now. Error: {str(e)}"
    
    def _create_context_prompt(self, travel_plan: Dict[str, Any], 
                             preferences: Dict[str, Any]) -> str:
        """Create context prompt with travel plan details"""
        
        destination = travel_plan['destination']
        budget = travel_plan['budget_breakdown']
        
        context = f"""
        CURRENT TRAVEL PLAN CONTEXT:
        
        Destination: {destination['name']}, {destination['country']}
        Trip Duration: {travel_plan['trip_duration']} days
        Dates: {travel_plan['start_date']} to {travel_plan['end_date']}
        Travelers: {travel_plan['travelers_count']} people
        
        Budget Breakdown:
        - Total: {self.format_currency(budget['total'], budget.get('currency', 'USD'))}
        - Accommodation: {self.format_currency(budget['accommodation'], budget.get('currency', 'USD'))}
        - Food: {self.format_currency(budget['food'], budget.get('currency', 'USD'))}
        - Transportation: {self.format_currency(budget['transportation'], budget.get('currency', 'USD'))}
        - Activities: {self.format_currency(budget['activities'], budget.get('currency', 'USD'))}
        - Miscellaneous: {self.format_currency(budget['miscellaneous'], budget.get('currency', 'USD'))}
        
        Itinerary Summary:
        """
        
        # Add itinerary summary
        for day_data in travel_plan['itinerary'][:5]:  # First 5 days to avoid too much context
            activities = [activity['name'] for activity in day_data.get('activities', [])]
            context += f"\nDay {day_data['day']}: {', '.join(activities)} (Cost: {self.format_currency(day_data['estimated_cost'])})"
        
        if len(travel_plan['itinerary']) > 5:
            context += f"\n... and {len(travel_plan['itinerary']) - 5} more days"
        
        # Add user preferences
        context += f"""
        
        User Preferences:
        - Travel Style: {preferences.get('travel_style', 'moderate')}
        - Interests: {', '.join(preferences.get('interests', []))}
        - Accommodation Type: {preferences.get('accommodation_type', 'hotel')}
        """
        
        return context
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_plan_summary(self, travel_plan: Dict[str, Any]) -> str:
        """Generate a conversational summary of the travel plan"""
        
        user_prompt = f"""
        Create a friendly, conversational summary of this travel plan that I can share with the user:
        
        {json.dumps(travel_plan, indent=2)}
        
        Make it engaging and highlight the best parts of the trip. 
        Keep it concise but enthusiastic. Include key details like destination, 
        duration, budget, and main highlights.
        """
        
        response = self.openai_client.structured_completion(
            system_prompt="You are a friendly travel agent summarizing an exciting trip.",
            user_prompt=user_prompt
        )
        
        return response
    
    def suggest_modifications(self, travel_plan: Dict[str, Any], 
                           user_request: str) -> Dict[str, Any]:
        """Suggest specific modifications to the travel plan"""
        
        user_prompt = f"""
        The user wants to modify their travel plan: "{user_request}"
        
        Current plan summary:
        - Destination: {travel_plan['destination']['name']}
        - Duration: {travel_plan['trip_duration']} days
        - Budget: {self.format_currency(travel_plan['budget_breakdown']['total'])}
        
        Analyze the request and suggest specific modifications.
        
        Response format:
        {{
            "feasible": true/false,
            "modifications": ["Specific change 1", "Specific change 2"],
            "budget_impact": "increase/decrease/neutral and amount",
            "alternative_suggestions": ["Alternative 1", "Alternative 2"],
            "explanation": "Detailed explanation of the modifications"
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
                "feasible": True,
                "modifications": ["Review and update plan based on your request"],
                "budget_impact": "neutral",
                "alternative_suggestions": ["Consider discussing specific details"],
                "explanation": "I can help you modify your plan. Please provide more specific details."
            }
    
    def answer_specific_question(self, question: str, travel_plan: Dict[str, Any]) -> str:
        """Answer specific questions about the travel plan"""
        
        question_lower = question.lower()
        
        # Quick answers for common questions
        if any(word in question_lower for word in ['cost', 'budget', 'expensive', 'money']):
            total_cost = travel_plan['budget_breakdown']['total']
            currency = travel_plan['budget_breakdown'].get('currency', 'USD')
            return f"Your total trip budget is {self.format_currency(total_cost, currency)}. This breaks down to approximately {self.format_currency(total_cost / travel_plan['trip_duration'], currency)} per day."
        
        elif any(word in question_lower for word in ['weather', 'climate', 'temperature']):
            destination = travel_plan['destination']
            return f"The best time to visit {destination['name']} is {destination['best_time_to_visit']}. I'd recommend checking the weather forecast closer to your departure date for the most accurate conditions."
        
        elif any(word in question_lower for word in ['activities', 'things to do', 'attractions']):
            activities = []
            for day in travel_plan['itinerary'][:3]:  # Show first 3 days
                for activity in day.get('activities', []):
                    activities.append(activity['name'])
            return f"Your trip includes exciting activities like: {', '.join(activities[:5])}{'...' if len(activities) > 5 else ''}. Each day has been carefully planned with activities that match your interests!"
        
        else:
            # Use AI for more complex questions
            return self.get_response(question, travel_plan, {})