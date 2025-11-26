# Travel Planner AI

An intelligent international travel planning application powered by AI multi-agents using OpenAI and Flask.

## Features

🤖 **Multi-Agent AI System**
- **Destination Agent**: Analyzes preferences and recommends optimal destinations
- **Budget Agent**: Creates detailed budget breakdowns and optimizations
- **Itinerary Agent**: Generates day-by-day detailed travel plans
- **Chat Agent**: Interactive assistant for plan modifications and queries

🌍 **Comprehensive Travel Planning**
- Smart destination recommendations based on budget, interests, and preferences
- Detailed budget analysis with cost breakdowns
- Day-by-day itineraries with activities, meals, and accommodations
- Real-time chat interface for plan modifications
- Travel tips and packing lists

🎯 **Key Capabilities**
- Budget optimization and feasibility analysis
- Seasonal travel recommendations
- Cultural insights and local tips
- Multi-traveler planning support
- Export functionality for travel plans

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/TravelPlanner.git
   cd TravelPlanner
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment setup**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   SECRET_KEY=your-secret-key-for-sessions
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

The application will be available at `http://localhost:5000`

## Usage

### Creating a Travel Plan

1. **Navigate to Plan Trip**: Click "Plan Trip" or visit `/plan`
2. **Fill in Preferences**:
   - Destination preference (country, region, or city)
   - Total budget and currency
   - Trip duration (1-30 days)
   - Number of travelers
   - Travel style (budget, moderate, luxury, etc.)
   - Accommodation preferences
   - Departure date (optional)
   - Interests and activities

3. **AI Processing**: The multi-agent system will:
   - Analyze your preferences and recommend destinations
   - Create a realistic budget breakdown
   - Generate detailed day-by-day itineraries
   - Provide travel tips and packing lists

4. **Review Your Plan**: Get a comprehensive travel plan including:
   - Destination overview and description
   - Complete budget breakdown by category
   - Daily itineraries with activities, meals, and accommodations
   - Travel tips and cultural insights
   - Packing checklist

### Using the Chat Interface

1. **Access Chat**: Click "Chat About This Plan" or visit `/chat`
2. **Ask Questions**: Query about any aspect of your plan:
   - "What's the weather like during my travel dates?"
   - "Can you suggest local restaurants?"
   - "What should I pack for this trip?"

3. **Request Modifications**:
   - "Add more cultural activities to day 3"
   - "Reduce my budget and suggest cheaper alternatives"
   - "Change my accommodation to hostels"

4. **Get Instant Help**: The chat agent provides contextual responses based on your specific travel plan

## Architecture

### Multi-Agent System

```
Travel Coordinator (Master Agent)
├── Destination Agent - Destination research and recommendations
├── Budget Agent - Financial planning and optimization  
├── Itinerary Agent - Day-by-day planning and scheduling
└── Chat Agent - Interactive assistance and modifications
```

### Technology Stack

- **Backend**: Flask (Python web framework)
- **AI/ML**: OpenAI GPT-4 for intelligent agents
- **Frontend**: Bootstrap 5, HTML5, JavaScript
- **Session Management**: Flask-Session
- **Environment**: Python-dotenv for configuration

### Project Structure

```
TravelPlanner/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── agents/               # AI agent modules
│   ├── base_agent.py     # Base agent class
│   ├── destination_agent.py
│   ├── budget_agent.py
│   ├── itinerary_agent.py
│   ├── chat_agent.py
│   └── travel_coordinator.py
├── models/               # Data models
│   └── travel_plan.py    # Travel plan data structures
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── plan_form.html
│   ├── plan_result.html
│   ├── chat.html
│   └── error.html
├── static/               # Static assets
│   ├── css/
│   └── js/
└── utils/                # Utility modules
    └── openai_client.py  # OpenAI API wrapper
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | - |
| `SECRET_KEY` | Flask secret key for sessions | - |
| `FLASK_ENV` | Flask environment | `development` |
| `MAX_TRAVELERS` | Maximum number of travelers | `20` |
| `DEFAULT_CURRENCY` | Default currency code | `USD` |

### OpenAI Configuration

The application uses GPT-4 for intelligent responses. Ensure you have:
- A valid OpenAI API key
- Sufficient API credits/quota
- Access to GPT-4 model

## API Endpoints

| Endpoint | Method | Description |
|----------|---------|-------------|
| `/` | GET | Home page |
| `/plan` | GET/POST | Travel planning form and processing |
| `/chat` | GET/POST | Chat interface |
| `/api/modify_plan` | POST | Modify existing plan |
| `/api/export_plan` | GET | Export plan as JSON |

## Customization

### Adding New Agent Capabilities

1. **Extend Base Agent**: Create new agent inheriting from `BaseAgent`
2. **Implement Process Method**: Define the agent's core functionality
3. **Integrate with Coordinator**: Add the agent to `TravelCoordinator`

### Modifying Travel Preferences

Edit the form in `templates/plan_form.html` to add new preference fields and update the corresponding agent logic.

### Styling Customization

Modify `static/css/custom.css` for custom styling or update Bootstrap classes in templates.

## Troubleshooting

### Common Issues

1. **OpenAI API Errors**
   - Verify API key is correct and has credits
   - Check if you have access to GPT-4
   - Monitor rate limits

2. **Session Issues**
   - Ensure `SECRET_KEY` is set in environment
   - Check Flask-Session configuration

3. **Template Errors**
   - Verify all template files are present
   - Check for missing template variables

### Debug Mode

Run with debug mode enabled:
```bash
export FLASK_ENV=development  # On macOS/Linux
set FLASK_ENV=development     # On Windows
python app.py
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- OpenAI for providing the GPT-4 API
- Flask community for the excellent web framework
- Bootstrap for the responsive UI components

---

**Created with ❤️ using AI Multi-Agent Architecture**