import boto3
from health_coach_agent import HealthCoachAgent
from family_educator_agent import FamilyEducatorAgent, IntegratedVapingPreventionSystem

# Set up AWS session with your credentials
session = boto3.Session(
    aws_access_key_id='ASIA2GDNJOFGMIAHUNQO',
    aws_secret_access_key='T6sjqn0Uo5ONCZ/Z2h0oqkAx5j1CgSIcGyvM5htf',
    aws_session_token='IQoJb3JpZ2luX2VjEE8aDmFwLXNvdXRoZWFzdC0xIkcwRQIhAM8xerA8HYd2gJ0YEQoQchK1ciqAMbngZ3StXRjOEaGRAiA0rXF4gJog3jbyrNqCDT9GvdA2aaUDy7QxSlpEENCAKiqWAwi4'
)

def main():
    print("🏥 Starting Vaping Prevention System...")
    
    # Initialize the integrated system
    system = IntegratedVapingPreventionSystem(session)
    
    # Demo the health coach functionality
    print("\n=== HEALTH COACH DEMO ===")
    
    # Create a demo user
    coach = HealthCoachAgent()
    demo_profile = {
        "daily_vaping_frequency": "10-15 times",
        "years_vaping": "2",
        "triggers": "stress, social situations",
        "previous_attempts": "1 failed attempt",
        "motivation_level": "high",
        "age": 22,
        "cost_per_day": 12
    }
    
    user_id = "demo_user_123"
    profile = coach.create_user_profile(user_id, demo_profile)
    print(f"✅ Created user profile for {user_id}")
    
    # Log a sample craving
    craving = coach.log_craving(user_id, intensity=6, trigger="work stress", mood="anxious")
    print(f"✅ Logged craving: {craving['ai_response'][:100]}...")
    
    # Get dashboard
    dashboard = coach.get_user_dashboard(user_id)
    print(f"✅ Dashboard ready - {dashboard['total_cravings_logged']} cravings logged")
    
    # Demo the family/educator functionality
    print("\n=== FAMILY & EDUCATOR DEMO ===")
    
    educator = FamilyEducatorAgent(session)
    
    # Generate conversation guide for parent
    guide = educator.generate_conversation_guide(
        child_age=14, 
        specific_concerns=["peer pressure"], 
        relationship="parent"
    )
    print(f"✅ Generated conversation guide for 14-year-old")
    
    # Create classroom module
    module = educator.create_classroom_module("middle", 45, "prevention")
    print(f"✅ Created classroom module for middle school")
    
    # Generate comprehensive report
    report = system.generate_comprehensive_report(
        "parent", 
        child_age=15, 
        concerns=["social media influence"]
    )
    print(f"✅ Generated comprehensive parent report")
    
    print("\n🎯 System fully operational!")
    print("\nNext steps:")
    print("1. Open web_interface.html in your browser")
    print("2. Try the interactive features")
    print("3. Customize the content for your specific needs")

if __name__ == "__main__":
    main()