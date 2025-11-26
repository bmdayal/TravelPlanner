"""
Demo script for Travel Planner AI
This script demonstrates the core functionality without requiring OpenAI API
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.travel_plan import Destination, BudgetBreakdown, TravelPlan, DayItinerary, Activity, Accommodation
from datetime import datetime, timedelta

def create_sample_travel_plan():
    """Create a sample travel plan for demonstration"""
    
    # Create sample destination
    destination = Destination(
        name="Tokyo",
        country="Japan",
        description="Tokyo is a vibrant metropolis that seamlessly blends traditional culture with cutting-edge modernity. From ancient temples to futuristic skyscrapers, world-class cuisine to unique pop culture, Tokyo offers an unforgettable experience for every traveler.",
        best_time_to_visit="March-May (Spring) and September-November (Autumn)",
        attractions=[
            "Sensoji Temple",
            "Tokyo Tower", 
            "Shibuya Crossing",
            "Tsukiji Outer Market",
            "Meiji Shrine",
            "Imperial Palace",
            "Harajuku District",
            "Ginza Shopping District"
        ],
        estimated_daily_cost=120.0,
        currency="USD"
    )
    
    # Create budget breakdown
    budget_breakdown = BudgetBreakdown(
        accommodation=840.0,  # $120/night for 7 nights
        food=420.0,          # $60/day for 7 days  
        transportation=280.0, # Flights + local transport
        activities=350.0,     # $50/day for activities
        miscellaneous=210.0,  # 10% buffer
        total=2100.0,
        currency="USD"
    )
    
    # Create sample activities
    activities_day1 = [
        Activity(
            name="Arrival and Check-in",
            description="Arrive at Narita Airport, take train to hotel, check-in and rest",
            duration="4 hours",
            cost=45.0,
            category="transportation",
            location="Narita Airport to Shibuya",
            best_time="Afternoon"
        ),
        Activity(
            name="Shibuya Crossing Experience",
            description="Experience the famous Shibuya crossing and explore the area",
            duration="2 hours", 
            cost=0.0,
            category="sightseeing",
            location="Shibuya",
            best_time="Evening"
        )
    ]
    
    activities_day2 = [
        Activity(
            name="Sensoji Temple Visit",
            description="Explore Tokyo's oldest temple in historic Asakusa district",
            duration="3 hours",
            cost=5.0,
            category="cultural",
            location="Asakusa",
            best_time="Morning"
        ),
        Activity(
            name="Tokyo Tower Observatory",
            description="Panoramic views of Tokyo from the iconic tower",
            duration="2 hours",
            cost=25.0,
            category="sightseeing", 
            location="Minato",
            best_time="Afternoon"
        )
    ]
    
    # Create accommodations
    hotel = Accommodation(
        name="Shibuya Sky Hotel",
        type="hotel",
        location="Shibuya",
        price_per_night=120.0,
        rating=4.3,
        amenities=["WiFi", "Breakfast", "Air Conditioning", "24/7 Reception"]
    )
    
    # Create day itineraries
    start_date = datetime.now() + timedelta(days=30)
    
    day1 = DayItinerary(
        day=1,
        date=start_date.strftime('%Y-%m-%d'),
        location="Tokyo", 
        activities=activities_day1,
        accommodation=hotel,
        meals=[
            {"type": "dinner", "restaurant": "Ichiran Ramen", "cuisine": "Japanese", "estimated_cost": 15.0, "location": "Shibuya"}
        ],
        transportation=[
            {"type": "train", "route": "Narita Airport to Shibuya", "cost": 45.0, "duration": "1 hour"}
        ],
        estimated_cost=185.0
    )
    
    day2 = DayItinerary(
        day=2,
        date=(start_date + timedelta(days=1)).strftime('%Y-%m-%d'),
        location="Tokyo",
        activities=activities_day2,
        accommodation=None,
        meals=[
            {"type": "breakfast", "restaurant": "Hotel Restaurant", "cuisine": "Continental", "estimated_cost": 20.0, "location": "Hotel"},
            {"type": "lunch", "restaurant": "Tempura Daikokuya", "cuisine": "Japanese", "estimated_cost": 35.0, "location": "Asakusa"},
            {"type": "dinner", "restaurant": "Sukiyabashi Jiro", "cuisine": "Sushi", "estimated_cost": 45.0, "location": "Ginza"}
        ],
        transportation=[
            {"type": "metro", "route": "Hotel to Asakusa", "cost": 3.0, "duration": "30 minutes"},
            {"type": "metro", "route": "Asakusa to Tokyo Tower", "cost": 3.0, "duration": "25 minutes"}
        ],
        estimated_cost=131.0
    )
    
    # Create travel plan
    travel_plan = TravelPlan(
        destination=destination,
        trip_duration=7,
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=(start_date + timedelta(days=6)).strftime('%Y-%m-%d'),
        travelers_count=2,
        budget_breakdown=budget_breakdown,
        itinerary=[day1, day2],  # Only showing 2 days for demo
        travel_tips=[
            "Learn basic Japanese phrases like 'arigatou gozaimasu' (thank you)",
            "Always carry cash as many places don't accept cards",
            "Bow slightly when greeting people as a sign of respect",
            "Remove shoes when entering temples, homes, and some restaurants",
            "Don't eat or drink while walking on the street",
            "Be quiet on public transportation",
            "Tipping is not customary and can be considered rude",
            "Get a JR Pass for unlimited train travel"
        ],
        packing_list=[
            "Comfortable walking shoes",
            "Weather-appropriate clothing", 
            "Portable charger",
            "Universal power adapter",
            "Hand sanitizer",
            "Face masks",
            "Pocket WiFi or SIM card",
            "Cash and credit cards",
            "Passport and visa documents",
            "Travel insurance documents",
            "Guidebook or offline maps app",
            "Camera",
            "Umbrella (for rainy season)",
            "Light jacket or sweater"
        ]
    )
    
    return travel_plan

def print_travel_plan_summary(plan):
    """Print a formatted summary of the travel plan"""
    print("🌍 TRAVEL PLANNER AI - SAMPLE PLAN")
    print("=" * 50)
    print(f"📍 Destination: {plan.destination.name}, {plan.destination.country}")
    print(f"📅 Duration: {plan.trip_duration} days ({plan.start_date} to {plan.end_date})")
    print(f"👥 Travelers: {plan.travelers_count}")
    print(f"💰 Total Budget: ${plan.budget_breakdown.total:,.2f}")
    print()
    
    print("💡 DESTINATION HIGHLIGHTS")
    print("-" * 30)
    print(f"📖 Description: {plan.destination.description[:100]}...")
    print(f"🌟 Best Time: {plan.destination.best_time_to_visit}")
    print(f"💵 Daily Cost: ${plan.destination.estimated_daily_cost}")
    print()
    
    print("💰 BUDGET BREAKDOWN")
    print("-" * 30)
    print(f"🏨 Accommodation: ${plan.budget_breakdown.accommodation:,.2f}")
    print(f"🍽️ Food & Dining: ${plan.budget_breakdown.food:,.2f}")
    print(f"🚗 Transportation: ${plan.budget_breakdown.transportation:,.2f}")
    print(f"🎯 Activities: ${plan.budget_breakdown.activities:,.2f}")
    print(f"🎒 Miscellaneous: ${plan.budget_breakdown.miscellaneous:,.2f}")
    print(f"📊 TOTAL: ${plan.budget_breakdown.total:,.2f}")
    print()
    
    print("📅 SAMPLE ITINERARY (First 2 Days)")
    print("-" * 30)
    for day in plan.itinerary[:2]:
        print(f"\n🗓️ Day {day.day} - {day.date}")
        print(f"   📍 Location: {day.location}")
        print(f"   💰 Estimated Cost: ${day.estimated_cost:.2f}")
        
        print("   🎯 Activities:")
        for activity in day.activities:
            print(f"      • {activity.name} ({activity.duration}) - ${activity.cost}")
        
        print("   🍽️ Meals:")
        for meal in day.meals:
            print(f"      • {meal['type'].title()}: {meal['restaurant']} - ${meal['estimated_cost']}")
    
    print(f"\n... and {plan.trip_duration - 2} more days of detailed planning!")
    print()
    
    print("💡 TOP TRAVEL TIPS")
    print("-" * 30)
    for i, tip in enumerate(plan.travel_tips[:5], 1):
        print(f"{i}. {tip}")
    print(f"... and {len(plan.travel_tips) - 5} more tips!")
    print()
    
    print("🎒 PACKING ESSENTIALS")
    print("-" * 30)
    essentials = plan.packing_list[:8]
    for item in essentials:
        print(f"✓ {item}")
    print(f"... and {len(plan.packing_list) - 8} more items!")

def main():
    """Main demo function"""
    print("🤖 TRAVEL PLANNER AI - DEMO MODE")
    print("This is a sample of what the AI system generates")
    print("(Real version uses OpenAI GPT-4 for dynamic planning)")
    print()
    
    # Create and display sample plan
    sample_plan = create_sample_travel_plan()
    print_travel_plan_summary(sample_plan)
    
    print()
    print("🚀 HOW IT WORKS:")
    print("1. 🌍 Destination Agent analyzes your preferences")
    print("2. 💰 Budget Agent creates realistic cost breakdowns")  
    print("3. 📅 Itinerary Agent plans day-by-day activities")
    print("4. 💬 Chat Agent answers questions and modifications")
    print()
    print("To use the full application:")
    print("1. Add your OpenAI API key to .env file")
    print("2. Run: python app.py")
    print("3. Visit: http://localhost:5000")

if __name__ == "__main__":
    main()