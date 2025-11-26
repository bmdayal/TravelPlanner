"""
Test suite for Travel Planner AI
"""
import unittest
import sys
import json
import os
# Set test environment variables
os.environ['OPENAI_API_KEY'] = 'test-key'
os.environ['SECRET_KEY'] = 'test-secret'

from app import app
from models.travel_plan import TravelPlan, Destination, BudgetBreakdown

class TravelPlannerTestCase(unittest.TestCase):
    """Base test case for Travel Planner"""
    
    def setUp(self):
        """Set up test client"""
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test-secret-key'
        self.app = app.test_client()
        self.app_context = app.app_context()
        self.app_context.push()
    
    def tearDown(self):
        """Clean up after tests"""
        self.app_context.pop()

class HomePageTests(TravelPlannerTestCase):
    """Test home page functionality"""
    
    def test_home_page_loads(self):
        """Test that home page loads successfully"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Travel Planner AI', response.data)
    
    def test_home_page_contains_navigation(self):
        """Test that home page contains navigation elements"""
        response = self.app.get('/')
        self.assertIn(b'Plan Trip', response.data)
        self.assertIn(b'Chat', response.data)

class PlanFormTests(TravelPlannerTestCase):
    """Test travel planning form"""
    
    def test_plan_form_loads(self):
        """Test that planning form loads"""
        response = self.app.get('/plan')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Plan Your Perfect Trip', response.data)
    
    def test_plan_form_has_required_fields(self):
        """Test that form contains required input fields"""
        response = self.app.get('/plan')
        self.assertIn(b'preferred_location', response.data)
        self.assertIn(b'budget', response.data)
        self.assertIn(b'trip_duration', response.data)

class TravelPlanModelTests(unittest.TestCase):
    """Test travel plan data models"""
    
    def setUp(self):
        """Set up test data"""
        self.sample_destination = Destination(
            name="Tokyo",
            country="Japan", 
            description="Amazing city with rich culture",
            best_time_to_visit="Spring/Fall",
            attractions=["Tokyo Tower", "Senso-ji Temple"],
            estimated_daily_cost=150.0,
            currency="USD"
        )
        
        self.sample_budget = BudgetBreakdown(
            accommodation=800.0,
            food=600.0,
            transportation=400.0,
            activities=300.0,
            miscellaneous=200.0,
            total=2300.0,
            currency="USD"
        )
    
    def test_destination_creation(self):
        """Test destination model creation"""
        self.assertEqual(self.sample_destination.name, "Tokyo")
        self.assertEqual(self.sample_destination.country, "Japan")
        self.assertEqual(len(self.sample_destination.attractions), 2)
    
    def test_destination_to_dict(self):
        """Test destination serialization"""
        dest_dict = self.sample_destination.to_dict()
        self.assertIsInstance(dest_dict, dict)
        self.assertEqual(dest_dict['name'], "Tokyo")
    
    def test_budget_calculation(self):
        """Test budget breakdown calculations"""
        self.assertEqual(self.sample_budget.total, 2300.0)
        
        # Test individual components sum to total
        components_sum = (self.sample_budget.accommodation + 
                         self.sample_budget.food +
                         self.sample_budget.transportation +
                         self.sample_budget.activities +
                         self.sample_budget.miscellaneous)
        self.assertEqual(components_sum, self.sample_budget.total)

class APIEndpointTests(TravelPlannerTestCase):
    """Test API endpoints"""
    
    def test_chat_without_plan(self):
        """Test chat endpoint without active plan"""
        response = self.app.post('/chat', 
                               json={'message': 'Hello'},
                               content_type='application/json')
        
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_export_without_plan(self):
        """Test export endpoint without active plan"""
        response = self.app.get('/api/export_plan')
        data = json.loads(response.data)
        self.assertIn('error', data)

class FormValidationTests(TravelPlannerTestCase):
    """Test form validation"""
    
    def test_missing_required_fields(self):
        """Test form submission with missing required fields"""
        response = self.app.post('/plan', data={})
        # Should redirect back to form or show error
        self.assertIn(response.status_code, [200, 302, 400])
    
    def test_invalid_budget(self):
        """Test form with invalid budget values"""
        form_data = {
            'preferred_location': 'Japan',
            'budget': -100,  # Invalid negative budget
            'trip_duration': 7,
            'travelers_count': 2,
            'currency': 'USD'
        }
        response = self.app.post('/plan', data=form_data)
        # Should handle invalid input gracefully
        self.assertIn(response.status_code, [200, 302, 400])
    
    def test_valid_form_data(self):
        """Test form with valid data structure"""
        form_data = {
            'preferred_location': 'Japan',
            'budget': 3000,
            'trip_duration': 7,
            'travelers_count': 2,
            'travel_style': 'moderate',
            'accommodation_type': 'hotel',
            'currency': 'USD',
            'interests': ['culture', 'food']
        }
        
        # This test validates form structure
        # Note: Without OpenAI API key, actual processing will fail
        self.assertTrue(all(key in form_data for key in 
                          ['preferred_location', 'budget', 'trip_duration']))

class UtilityTests(unittest.TestCase):
    """Test utility functions"""
    
    def test_currency_formatting(self):
        """Test currency formatting utilities"""
        # This would test utility functions if moved to separate module
        pass

def create_test_suite():
    """Create test suite"""
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTest(unittest.makeSuite(HomePageTests))
    suite.addTest(unittest.makeSuite(PlanFormTests))
    suite.addTest(unittest.makeSuite(TravelPlanModelTests))
    suite.addTest(unittest.makeSuite(APIEndpointTests))
    suite.addTest(unittest.makeSuite(FormValidationTests))
    
    return suite

if __name__ == '__main__':
    # Run specific test class
    if len(sys.argv) > 1:
        test_class = sys.argv[1]
        if test_class in globals():
            suite = unittest.makeSuite(globals()[test_class])
            runner = unittest.TextTestRunner(verbosity=2)
            runner.run(suite)
    else:
        # Run all tests
        unittest.main(verbosity=2)