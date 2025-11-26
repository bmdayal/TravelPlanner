from flask import Flask, render_template, request, jsonify, session
from flask_session import Session
import os
from dotenv import load_dotenv
from agents.travel_coordinator import TravelCoordinator
from agents.budget_agent import BudgetAgent
from agents.destination_agent import DestinationAgent
from agents.itinerary_agent import ItineraryAgent
from agents.chat_agent import ChatAgent
from models.travel_plan import TravelPlan
from utils.openai_client import OpenAIClient

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-here')
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

# Initialize OpenAI client
openai_client = OpenAIClient()

# Initialize AI agents
travel_coordinator = TravelCoordinator(openai_client)
budget_agent = BudgetAgent(openai_client)
destination_agent = DestinationAgent(openai_client)
itinerary_agent = ItineraryAgent(openai_client)
chat_agent = ChatAgent(openai_client)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/plan', methods=['GET', 'POST'])
def plan_travel():
    if request.method == 'POST':
        # Get user preferences
        preferences = {
            'budget': float(request.form.get('budget', 0)),
            'currency': request.form.get('currency', 'USD'),
            'preferred_location': request.form.get('preferred_location', ''),
            'trip_duration': int(request.form.get('trip_duration', 7)),
            'travelers_count': int(request.form.get('travelers_count', 1)),
            'travel_style': request.form.get('travel_style', 'moderate'),
            'interests': request.form.getlist('interests'),
            'departure_date': request.form.get('departure_date', ''),
            'accommodation_type': request.form.get('accommodation_type', 'hotel')
        }
        
        try:
            # Create travel plan using multi-agent system
            travel_plan = travel_coordinator.create_travel_plan(preferences)
            
            # Store in session for chat context
            session['current_plan'] = travel_plan.to_dict()
            session['preferences'] = preferences
            
            return render_template('plan_result.html', 
                                 plan=travel_plan, 
                                 preferences=preferences)
        
        except Exception as e:
            return render_template('error.html', error=str(e))
    
    return render_template('plan_form.html')

@app.route('/chat', methods=['GET', 'POST'])
def chat():
    if request.method == 'POST':
        user_message = request.json.get('message', '')
        
        # Get current plan context from session
        current_plan = session.get('current_plan')
        preferences = session.get('preferences')
        
        if not current_plan:
            return jsonify({
                'error': 'No travel plan found. Please create a plan first.'
            })
        
        try:
            # Get chat response with context
            response = chat_agent.get_response(
                user_message, 
                current_plan, 
                preferences
            )
            
            return jsonify({
                'response': response,
                'status': 'success'
            })
        
        except Exception as e:
            return jsonify({
                'error': str(e),
                'status': 'error'
            })
    
    # Get current plan for chat display
    current_plan = session.get('current_plan')
    return render_template('chat.html', plan=current_plan)

@app.route('/api/modify_plan', methods=['POST'])
def modify_plan():
    """API endpoint to modify existing travel plan"""
    try:
        modification_request = request.json.get('modification', '')
        current_plan = session.get('current_plan')
        preferences = session.get('preferences')
        
        if not current_plan:
            return jsonify({'error': 'No plan to modify'})
        
        # Use travel coordinator to modify plan
        modified_plan = travel_coordinator.modify_plan(
            current_plan, 
            modification_request, 
            preferences
        )
        
        # Update session
        session['current_plan'] = modified_plan.to_dict()
        
        return jsonify({
            'plan': modified_plan.to_dict(),
            'status': 'success'
        })
    
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'})

@app.route('/api/export_plan')
def export_plan():
    """Export travel plan as JSON"""
    current_plan = session.get('current_plan')
    if not current_plan:
        return jsonify({'error': 'No plan to export'})
    
    return jsonify(current_plan)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)