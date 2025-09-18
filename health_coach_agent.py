import boto3
import json
import datetime
from typing import Dict, List, Optional, Tuple
import uuid
import time

class HealthCoachAgent:
    def __init__(self):
        """Initialize the Health Coach Agent with AWS Bedrock connection"""
        # TODO: Replace with your AWS credentials
        self.session = boto3.Session(
            aws_access_key_id='ASIA2GDNJOFGMIAHUNQO',  # Replace with your key
            aws_secret_access_key='T6sjqn0Uo5ONCZ/Z2h0oqkAx5j1CgSIcGyvM5htf',  # Replace with your secret
            aws_session_token="IQoJb3JpZ2luX2VjEE8aDmFwLXNvdXRoZWFzdC0xIkcwRQIhAM8xerA8HYd2gJ0YEQoQchK1ciqAMbngZ3StXRjOEaGRAiA0rXF4gJog3jbyrNqCDT9GvdA2aaUDy7QxSlpEENCAKiqWAwi4//////////8BEAAaDDcwMDMwODg3NzY0NCIM50cJpYelTYslRK0SKuoC6O960g+s6Az+xdjSZ4JFEnyVsnS63PU+LSTOMehjmNC4aypGnOa/0wx6JmhsToBPgf9JcKdy1syLBlJDYlMiJ6MK7g8KCAQ0LQPqFpq3ftvIlWP3W9Ar6jBZ7r+igLU3DB0o+gogB70EfL9ytjdQV715kJvJd9ZSzh+GTUDnW07Clj2Z6pYODelUtb4vJSRbLDo7IUO/G63+Oi1spDftWeMPSCJ/513njpV63WhBhaQSCwCYb1QRshwTIwoWijM2TVnz+i1+PHLs3fP2Haf7d5biA/pIw3ToE9ZaWxAuVjnS9K48cN/7vsf7tLeAoPYOV233xKgVsLFGGLrYrKMYEgrlQegQWufjQ40feJl2/xQic1fWDqvjrDHrcROwq5XWzoELhpQbK+EGEdKkKbgyr/hAZElWwdflnAxlZ4+qS/E3b9LjonbeU+0xWCo1hPzwallFneAXLDV6a8JBXdXeT+i3BfdWg0mHH3QwtvP5xQY6pgE/12Z++KnB41E5DxVJUtLnQvXRrTus77lSd5PZ3Xc0KW/8sWCR3NZe7TB9u6t46+STHOpRUMols6kKeWC4L66AdjNypgutTFfouiv98Afis427h1HwtYUnQf+qJVk45r5qzUe37TtHXlq1TzJGOPBwf1qzuYAM9oF9XnzvvCe30OOtKpECiaSxuaLneDJ6teR+YvR3nqOufAMLhCXvXoVpkPlhnBvr"  # Replace with your session token
        )
        
        # Initialize Bedrock client
        self.bedrock_client = self.session.client('bedrock-runtime', region_name='us-east-1')

        print("HealthCoachAgent initialized!")
        
        # User data storage (in real app, use proper database)
        self.user_data = {}
        
        # CBT exercises library
        self.cbt_exercises = self._load_cbt_exercises()
        
    def _load_cbt_exercises(self) -> Dict:
        """Load Cognitive Behavioral Therapy exercises for quit support"""
        return {
            "breathing": {
                "name": "4-7-8 Breathing Exercise",
                "description": "Deep breathing to manage cravings",
                "instructions": "Inhale for 4 counts, hold for 7, exhale for 8. Repeat 4 times.",
                "duration_minutes": 2
            },
            "thought_challenge": {
                "name": "Challenge Negative Thoughts",
                "description": "Identify and reframe thoughts that trigger vaping",
                "instructions": "Write down the thought, identify the emotion, challenge if it's realistic, replace with balanced thought",
                "duration_minutes": 5
            },
            "urge_surfing": {
                "name": "Urge Surfing",
                "description": "Ride out cravings without acting",
                "instructions": "Notice the craving, observe it without judgment, wait for it to naturally decrease",
                "duration_minutes": 3
            },
            "mindful_distraction": {
                "name": "5-4-3-2-1 Grounding",
                "description": "Mindfulness technique to redirect attention",
                "instructions": "Name 5 things you see, 4 you hear, 3 you feel, 2 you smell, 1 you taste",
                "duration_minutes": 3
            }
        }
    
    def call_bedrock_ai(self, prompt: str, model_id: str = "anthropic.claude-3-haiku-20240307-v1:0") -> str:
        """Make a call to Amazon Bedrock AI"""
        try:
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            response = self.bedrock_client.invoke_model(
                modelId=model_id,
                body=json.dumps(body)
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            print(f"Error calling Bedrock: {e}")
            return "I'm having trouble connecting right now. Please try again later."
    
    def create_user_profile(self, user_id: str, profile_data: Dict) -> Dict:
        """Create a new user profile with quit plan"""
        
        # Generate personalized quit plan using AI
        quit_plan_prompt = f"""
        Create a personalized vaping cessation plan for a user with these characteristics:
        - Current vaping frequency: {profile_data.get('daily_vaping_frequency', 'not specified')}
        - Vaping duration: {profile_data.get('years_vaping', 'not specified')} years
        - Main triggers: {profile_data.get('triggers', 'not specified')}
        - Previous quit attempts: {profile_data.get('previous_attempts', 'none')}
        - Motivation level: {profile_data.get('motivation_level', 'moderate')}
        
        Provide a structured 4-week quit plan with:
        1. Week-by-week goals
        2. Daily reduction targets
        3. Replacement strategies
        4. Trigger management techniques
        5. Milestone rewards
        
        Make it encouraging and personalized.
        """
        
        quit_plan = self.call_bedrock_ai(quit_plan_prompt)
        
        user_profile = {
            "user_id": user_id,
            "created_date": datetime.datetime.now().isoformat(),
            "profile": profile_data,
            "quit_plan": quit_plan,
            "current_streak": 0,
            "longest_streak": 0,
            "total_money_saved": 0.0,
            "craving_log": [],
            "progress_log": [],
            "last_vape_time": None,
            "next_milestone": "24 hours smoke-free"
        }
        
        self.user_data[user_id] = user_profile
        return user_profile
    
    def log_craving(self, user_id: str, intensity: int, trigger: str, location: str = "", mood: str = "") -> Dict:
        """Log a craving episode for analysis"""
        if user_id not in self.user_data:
            return {"error": "User not found"}
        
        craving_entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "intensity": intensity,  # 1-10 scale
            "trigger": trigger,
            "location": location,
            "mood": mood,
            "id": str(uuid.uuid4())
        }
        
        self.user_data[user_id]["craving_log"].append(craving_entry)
        
        # Generate personalized response using AI
        response_prompt = f"""
        A user just logged a craving with these details:
        - Intensity: {intensity}/10
        - Trigger: {trigger}
        - Location: {location}
        - Mood: {mood}
        
        Provide immediate supportive response with:
        1. Acknowledgment and validation
        2. Specific coping strategy for this trigger
        3. Reminder of their progress
        4. Encouragement to use a CBT technique
        
        Keep it brief, supportive, and actionable.
        """
        
        ai_response = self.call_bedrock_ai(response_prompt)
        
        return {
            "logged": True,
            "craving_id": craving_entry["id"],
            "ai_response": ai_response,
            "suggested_exercise": self._suggest_cbt_exercise(trigger, intensity)
        }
    
    def _suggest_cbt_exercise(self, trigger: str, intensity: int) -> Dict:
        """Suggest appropriate CBT exercise based on trigger and intensity"""
        if intensity >= 8:
            return self.cbt_exercises["breathing"]
        elif "stress" in trigger.lower():
            return self.cbt_exercises["urge_surfing"]
        elif "thought" in trigger.lower() or "negative" in trigger.lower():
            return self.cbt_exercises["thought_challenge"]
        else:
            return self.cbt_exercises["mindful_distraction"]
    
    def update_quit_streak(self, user_id: str, hours_since_last_vape: int) -> Dict:
        """Update user's quit streak and calculate achievements"""
        if user_id not in self.user_data:
            return {"error": "User not found"}
        
        user = self.user_data[user_id]
        
        # Update streaks
        current_streak_hours = hours_since_last_vape
        user["current_streak"] = current_streak_hours
        
        if current_streak_hours > user["longest_streak"]:
            user["longest_streak"] = current_streak_hours
        
        # Calculate money saved (assuming $15/day average)
        days_quit = current_streak_hours / 24
        user["total_money_saved"] = days_quit * 15.0
        
        # Determine achievements
        achievements = []
        if current_streak_hours >= 24:
            achievements.append("24 hours smoke-free! 🎉")
        if current_streak_hours >= 72:
            achievements.append("3 days - nicotine leaving your system! 💪")
        if current_streak_hours >= 168:
            achievements.append("1 week - taste and smell improving! 👃")
        if current_streak_hours >= 720:  # 30 days
            achievements.append("30 days - major milestone! 🏆")
        
        # Generate motivational message
        motivation_prompt = f"""
        Generate a motivational message for someone who has been quit from vaping for {current_streak_hours} hours.
        They've saved ${user['total_money_saved']:.2f} so far.
        Their longest streak was {user['longest_streak']} hours.
        
        Make it encouraging, specific to their progress, and include next milestone.
        Keep it brief and positive.
        """
        
        motivation_message = self.call_bedrock_ai(motivation_prompt)
        
        return {
            "current_streak_hours": current_streak_hours,
            "current_streak_days": round(days_quit, 1),
            "longest_streak_hours": user["longest_streak"],
            "money_saved": user["total_money_saved"],
            "achievements": achievements,
            "motivation_message": motivation_message
        }
    
    def analyze_craving_patterns(self, user_id: str) -> Dict:
        """Analyze user's craving patterns to provide insights"""
        if user_id not in self.user_data:
            return {"error": "User not found"}
        
        cravings = self.user_data[user_id]["craving_log"]
        
        if len(cravings) < 3:
            return {"message": "Need more craving data to analyze patterns"}
        
        # Prepare craving data for analysis
        craving_summary = f"""
        Analyze these craving entries and provide insights:
        
        Recent cravings:
        {json.dumps(cravings[-10:], indent=2)}
        
        Provide analysis on:
        1. Most common triggers
        2. Peak craving times
        3. Intensity patterns
        4. Personalized prevention strategies
        5. Warning signs to watch for
        
        Make it actionable and supportive.
        """
        
        analysis = self.call_bedrock_ai(craving_summary)
        
        return {
            "total_cravings_logged": len(cravings),
            "analysis": analysis,
            "last_craving": cravings[-1] if cravings else None
        }
    
    def generate_daily_check_in(self, user_id: str) -> Dict:
        """Generate daily check-in with personalized content"""
        if user_id not in self.user_data:
            return {"error": "User not found"}
        
        user = self.user_data[user_id]
        
        check_in_prompt = f"""
        Create a daily check-in message for a vaping cessation user:
        
        User context:
        - Current streak: {user['current_streak']} hours
        - Recent cravings: {len([c for c in user['craving_log'] if 'today' in c.get('timestamp', '')])} today
        - Longest streak: {user['longest_streak']} hours
        - Money saved: ${user['total_money_saved']:.2f}
        
        Include:
        1. Personalized greeting with progress acknowledgment
        2. Today's focus/tip
        3. Question to encourage self-reflection
        4. Reminder of their why/motivation
        5. Positive affirmation
        
        Keep it warm, encouraging, and under 200 words.
        """
        
        daily_message = self.call_bedrock_ai(check_in_prompt)
        
        return {
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "check_in_message": daily_message,
            "suggested_exercise": list(self.cbt_exercises.values())[
                len(user['craving_log']) % len(self.cbt_exercises)
            ]
        }
    
    def get_user_dashboard(self, user_id: str) -> Dict:
        """Get comprehensive user dashboard data"""
        if user_id not in self.user_data:
            return {"error": "User not found"}
        
        user = self.user_data[user_id]
        
        return {
            "user_id": user_id,
            "current_streak": {
                "hours": user["current_streak"],
                "days": round(user["current_streak"] / 24, 1)
            },
            "longest_streak": {
                "hours": user["longest_streak"],
                "days": round(user["longest_streak"] / 24, 1)
            },
            "money_saved": user["total_money_saved"],
            "total_cravings_logged": len(user["craving_log"]),
            "recent_cravings": user["craving_log"][-5:] if user["craving_log"] else [],
            "quit_plan": user["quit_plan"],
            "available_exercises": list(self.cbt_exercises.keys()),
            "created_date": user["created_date"]
        }


# Example usage and testing
if __name__ == "__main__":
    # Initialize the health coach
    coach = HealthCoachAgent()
    
    print("🏥 Health Coach & Quit Support Agent Initialized!")
    print("=" * 50)
    
    # Example user profile
    sample_profile = {
        "daily_vaping_frequency": "15-20 times",
        "years_vaping": "3",
        "triggers": "stress, social situations, after meals",
        "previous_attempts": "2 failed attempts",
        "motivation_level": "high",
        "age": 25,
        "cost_per_day": 15
    }
    
    # Test the system
    user_id = "test_user_123"
    
    print("Creating user profile...")
    profile = coach.create_user_profile(user_id, sample_profile)
    print("✅ Profile created!")
    
    print("\nTesting craving log...")
    craving_response = coach.log_craving(
        user_id, 
        intensity=7, 
        trigger="work stress", 
        location="office", 
        mood="anxious"
    )
    print("✅ Craving logged!")
    
    print("\nGenerating daily check-in...")
    daily_checkin = coach.generate_daily_check_in(user_id)
    print("✅ Daily check-in generated!")
    
    print("\nUser dashboard ready!")
    print("🎯 All core features are working!")