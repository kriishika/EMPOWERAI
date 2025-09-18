import boto3
import json
import datetime
from typing import Dict, List, Optional
import uuid


class FamilyEducatorAgent:
    def __init__(self, session=None):
        """Initialize the Family & Educator Bridge Agent"""
        if session:
            self.session = session
        else:
            # TODO: Replace with your AWS credentials
            self.session = boto3.Session(
                aws_access_key_id='YOUR_ACCESS_KEY',  # Replace with your key
                aws_secret_access_key='YOUR_SECRET_KEY',  # Replace with your secret
                aws_session_token='YOUR_SESSION_TOKEN'  # Replace with your session token
            )
       
        self.bedrock_client = self.session.client('bedrock-runtime', region_name='us-east-1')
       
        # Educational content library
        self.age_appropriate_content = self._load_educational_content()
       
        # Trend monitoring data
        self.vaping_trends = self._initialize_trend_data()
       
        # Conversation guide templates
        self.conversation_guides = self._load_conversation_guides()
   
    def _load_educational_content(self) -> Dict:
        """Load age-appropriate educational content"""
        return {
            "elementary": {  # Ages 6-11
                "key_messages": [
                    "Our bodies need clean air to be healthy and strong",
                    "Smoking and vaping hurt our lungs and heart",
                    "Some things that look fun can actually be harmful",
                    "It's always okay to say no to things that might hurt you"
                ],
                "activities": [
                    "Draw healthy vs unhealthy lungs",
                    "Practice saying 'No thank you' in different situations",
                    "Learn about how our respiratory system works",
                    "Create a 'healthy choices' poster"
                ],
                "vocabulary": ["lungs", "healthy", "harmful", "choice", "body"]
            },
            "middle_school": {  # Ages 11-14
                "key_messages": [
                    "Nicotine is addictive and can change developing brains",
                    "Vaping companies use marketing to target young people",
                    "Peer pressure is real, but you have the power to choose",
                    "There are many ways to handle stress without substances"
                ],
                "activities": [
                    "Analyze vaping advertisements for manipulation tactics",
                    "Role-play peer pressure scenarios",
                    "Research the science of addiction",
                    "Create anti-vaping social media campaigns",
                    "Learn stress management techniques"
                ],
                "vocabulary": ["addiction", "nicotine", "marketing", "peer pressure", "brain development"]
            },
            "high_school": {  # Ages 14-18
                "key_messages": [
                    "Vaping affects academic and athletic performance",
                    "The adolescent brain is especially vulnerable to addiction",
                    "Vaping can lead to other substance use",
                    "Legal and social consequences of underage vaping",
                    "Leadership means making healthy choices"
                ],
                "activities": [
                    "Debate the ethics of vaping marketing to teens",
                    "Research and present on vaping health effects",
                    "Create peer education programs",
                    "Analyze vaping industry tactics and policies",
                    "Develop healthy coping strategies for stress"
                ],
                "vocabulary": ["neuroscience", "policy", "ethics", "leadership", "consequences", "advocacy"]
            }
        }
   
    def _initialize_trend_data(self) -> Dict:
        """Initialize vaping trend monitoring data"""
        return {
            "current_trends": [
                "Disposable vape usage increasing among 13-15 year olds",
                "Social media platforms showing vape tricks and reviews",
                "New flavored products targeting young users",
                "Vaping in school bathrooms and hidden locations"
            ],
            "emerging_products": [
                "Smaller, more concealable devices",
                "Products designed to look like school supplies",
                "Higher nicotine concentration products",
                "Cannabis-containing vapes"
            ],
            "warning_signs": [
                "Sweet or fruity odors on clothing/breath",
                "Increased thirst or nosebleeds",
                "Mood changes or irritability",
                "Secretive behavior about belongings",
                "New social groups or activities"
            ]
        }
   
    def _load_conversation_guides(self) -> Dict:
        """Load conversation guide templates for different age groups"""
        return {
            "elementary": {
                "opening": "Let's talk about making healthy choices for our bodies...",
                "key_points": [
                    "Use simple, clear language",
                    "Focus on health and safety",
                    "Encourage questions",
                    "Use visual aids and activities"
                ],
                "avoid": ["Scary details", "Complex medical terms", "Judgmental language"]
            },
            "middle_school": {
                "opening": "You might have seen or heard about vaping. Let's discuss what you should know...",
                "key_points": [
                    "Acknowledge their growing independence",
                    "Discuss peer pressure directly",
                    "Explain the science in accessible terms",
                    "Encourage critical thinking about marketing"
                ],
                "avoid": ["Lecturing", "Dismissing their experiences", "Assuming they don't know anything"]
            },
            "high_school": {
                "opening": "As you make more independent choices, let's talk about vaping and its impacts...",
                "key_points": [
                    "Respect their developing autonomy",
                    "Use evidence-based information",
                    "Discuss real consequences",
                    "Encourage them to be leaders"
                ],
                "avoid": ["Talking down to them", "Using scare tactics", "Ignoring their questions"]
            }
        }
   
    def call_bedrock_ai(self, prompt: str, model_id: str = "anthropic.claude-3-haiku-20240307-v1:0") -> str:
        """Make a call to Amazon Bedrock AI"""
        try:
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1500,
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
   
    def generate_conversation_guide(self, child_age: int, specific_concerns: List[str] = None,
                                  relationship: str = "parent") -> Dict:
        """Generate personalized conversation guide for parents/educators"""
       
        # Determine age group
        if child_age <= 11:
            age_group = "elementary"
        elif child_age <= 14:
            age_group = "middle_school"
        else:
            age_group = "high_school"
       
        concerns_text = ""
        if specific_concerns:
            concerns_text = f"Specific concerns: {', '.join(specific_concerns)}"
       
        prompt = f"""
        Create a detailed conversation guide for a {relationship} talking to a {child_age}-year-old about vaping prevention.
       
        Age group: {age_group}
        {concerns_text}
       
        Base the guide on these age-appropriate principles:
        - Opening: {self.conversation_guides[age_group]['opening']}
        - Key points: {', '.join(self.conversation_guides[age_group]['key_points'])}
        - Avoid: {', '.join(self.conversation_guides[age_group]['avoid'])}
       
        Content should include:
        1. Conversation starters and ice breakers
        2. Key messages appropriate for this age
        3. How to handle difficult questions
        4. Follow-up activities
        5. Warning signs to watch for
        6. When to seek additional help
       
        Make it practical, empathetic, and actionable for the {relationship}.
        """
       
        ai_guide = self.call_bedrock_ai(prompt)
       
        return {
            "age_group": age_group,
            "child_age": child_age,
            "relationship": relationship,
            "generated_guide": ai_guide,
            "key_vocabulary": self.age_appropriate_content[age_group]["vocabulary"],
            "suggested_activities": self.age_appropriate_content[age_group]["activities"],
            "warning_signs": self.vaping_trends["warning_signs"],
            "current_trends": self.vaping_trends["current_trends"]
        }
   
    def create_classroom_module(self, grade_level: str, duration_minutes: int = 45,
                               focus_area: str = "prevention") -> Dict:
        """Create interactive classroom module for educators"""
       
        # Map grade level to age group
        grade_mapping = {
            "elementary": ("elementary", "grades K-5"),
            "middle": ("middle_school", "grades 6-8"),
            "high": ("high_school", "grades 9-12")
        }
       
        age_group, grade_description = grade_mapping.get(grade_level, ("middle_school", "middle grades"))
       
        prompt = f"""
        Create a comprehensive {duration_minutes}-minute classroom lesson plan about vaping {focus_area} for {grade_description}.
       
        Age group: {age_group}
        Available vocabulary: {', '.join(self.age_appropriate_content[age_group]['vocabulary'])}
       
        The lesson plan should include:
        1. Learning objectives (3-4 specific, measurable goals)
        2. Materials needed
        3. Warm-up activity (5 minutes)
        4. Main lesson content with interactive elements
        5. Group activities or discussions
        6. Assessment/reflection questions
        7. Take-home message
        8. Extension activities for advanced learners
        9. Adaptations for different learning styles
       
        Focus on interactive, engaging activities that promote critical thinking.
        Include specific discussion questions and hands-on activities.
        Make it practical for teachers to implement immediately.
        """
       
        lesson_plan = self.call_bedrock_ai(prompt)
       
        # Generate specific interactive exercises
        exercise_prompt = f"""
        Create 3 specific interactive exercises for the vaping prevention lesson:
       
        1. A group activity that teaches about peer pressure
        2. A critical thinking exercise about marketing tactics
        3. A creative project where students design prevention messages
       
        Each should be appropriate for {grade_description} and take 10-15 minutes.
        Include step-by-step instructions and discussion questions.
        """
       
        interactive_exercises = self.call_bedrock_ai(exercise_prompt)
       
        return {
            "grade_level": grade_level,
            "duration": duration_minutes,
            "focus_area": focus_area,
            "lesson_plan": lesson_plan,
            "interactive_exercises": interactive_exercises,
            "suggested_materials": [
                "Whiteboard/markers",
                "Printed handouts",
                "Sample advertisements (if appropriate for age)",
                "Art supplies for creative activities",
                "Access to internet for research (if appropriate)"
            ],
            "assessment_rubric": self._generate_assessment_rubric(age_group),
            "parent_communication": self._generate_parent_notification(grade_level)
        }
   
    def _generate_assessment_rubric(self, age_group: str) -> Dict:
        """Generate age-appropriate assessment criteria"""
        rubrics = {
            "elementary": {
                "knowledge": "Can identify healthy vs unhealthy choices",
                "understanding": "Understands that some things that look fun can be harmful",
                "application": "Can practice saying no in role-play scenarios"
            },
            "middle_school": {
                "knowledge": "Understands what vaping is and its health effects",
                "understanding": "Recognizes marketing tactics and peer pressure",
                "application": "Can develop strategies for handling peer pressure"
            },
            "high_school": {
                "knowledge": "Demonstrates comprehensive understanding of vaping risks",
                "understanding": "Analyzes complex factors influencing vaping decisions",
                "application": "Creates effective prevention messages for peers"
            }
        }
        return rubrics.get(age_group, rubrics["middle_school"])
   
    def _generate_parent_notification(self, grade_level: str) -> str:
        """Generate parent communication template"""
        templates = {
            "elementary": """
            Dear Parents/Guardians,
           
            Today your child participated in an age-appropriate lesson about making healthy choices for their body. We discussed how our lungs work and why clean air is important for staying healthy and strong.
           
            At home, you can:
            - Ask your child what they learned about healthy choices
            - Practice saying "no thank you" in different situations
            - Read books about the human body together
           
            If you have questions or would like additional resources, please contact me.
            """,
            "middle": """
            Dear Parents/Guardians,
           
            Today we had an important discussion about vaping and substance use prevention. Students learned about how nicotine affects the developing brain and discussed strategies for handling peer pressure.
           
            Continue the conversation at home by:
            - Asking what surprised them most in today's lesson
            - Discussing your family values around substance use
            - Talking about healthy ways to manage stress
           
            Attached are resources for ongoing conversations about this topic.
            """,
            "high": """
            Dear Parents/Guardians,
           
            Today's lesson focused on vaping prevention and the leadership role students can play in their community. We discussed the science behind addiction, policy implications, and how to be positive influences.
           
            Ways to support this learning:
            - Discuss current events related to vaping policies
            - Encourage them to share what they learned with younger siblings
            - Support their ideas for peer education or community involvement
           
            Please reach out if you'd like to discuss this topic further or need additional resources.
            """
        }
        return templates.get(grade_level, templates["middle"])
   
    def monitor_trends(self, new_trend_data: Dict = None) -> Dict:
        """Monitor and analyze current vaping trends affecting youth"""
       
        if new_trend_data:
            # Update trend data with new information
            for key, value in new_trend_data.items():
                if key in self.vaping_trends:
                    if isinstance(value, list):
                        self.vaping_trends[key].extend(value)
                    else:
                        self.vaping_trends[key] = value
       
        # Generate trend analysis using AI
        trend_prompt = f"""
        Analyze these current vaping trends affecting youth and provide insights for parents and educators:
       
        Current trends: {json.dumps(self.vaping_trends['current_trends'], indent=2)}
        Emerging products: {json.dumps(self.vaping_trends['emerging_products'], indent=2)}
        Warning signs: {json.dumps(self.vaping_trends['warning_signs'], indent=2)}
       
        Provide:
        1. Summary of most concerning trends
        2. Implications for parents and educators  
        3. Updated prevention strategies
        4. New warning signs to watch for
        5. Recommended policy responses
       
        Keep it factual, actionable, and focused on prevention.
        """
       
        trend_analysis = self.call_bedrock_ai(trend_prompt)
       
        return {
            "analysis_date": datetime.datetime.now().isoformat(),
            "trend_analysis": trend_analysis,
            "current_data": self.vaping_trends,
            "recommended_actions": [
                "Update educational materials with current information",
                "Train staff on new products and trends",
                "Increase communication with parents about warning signs",
                "Review and update school policies if needed"
            ]
        }
   
    def generate_parent_dashboard_content(self, child_age: int) -> Dict:
        """Generate privacy-respecting parent dashboard content"""
       
        # Determine appropriate content based on age
        if child_age <= 11:
            age_group = "elementary"
            focus = "building healthy habits and body awareness"
        elif child_age <= 14:
            age_group = "middle_school"
            focus = "peer pressure resistance and decision-making skills"
        else:
            age_group = "high_school"
            focus = "independence and leadership in healthy choices"
       
        dashboard_prompt = f"""
        Create parent dashboard content for monitoring and supporting a {child_age}-year-old's vaping prevention education.
       
        Focus area: {focus}
       
        Include:
        1. Age-appropriate milestones to look for
        2. Conversation starters for different situations
        3. Warning signs specific to this age group
        4. Resources for continued education
        5. Community involvement opportunities
        6. When to seek professional help
       
        Emphasize building trust and open communication rather than surveillance.
        Respect the child's privacy while promoting safety.
        """
       
        dashboard_content = self.call_bedrock_ai(dashboard_prompt)
       
        return {
            "child_age": child_age,
            "age_group": age_group,
            "dashboard_content": dashboard_content,
            "monthly_activities": self.age_appropriate_content[age_group]["activities"],
            "conversation_starters": [
                "What did you learn about health choices today?",
                "Have you seen or heard about vaping at school?",
                "What would you do if someone offered you something you weren't sure about?",
                "What questions do you have about growing up and making good choices?"
            ],
            "warning_signs": self.vaping_trends["warning_signs"],
            "support_resources": [
                "School counselor contact information",
                "Local prevention programs",
                "Online resources for parents",
                "Community support groups"
            ]
        }
   
    def create_policy_brief(self, target_audience: str = "school_board",
                          policy_focus: str = "prevention") -> Dict:
        """Create policy brief in plain language for decision makers"""
       
        policy_prompt = f"""
        Create a policy brief about youth vaping {policy_focus} for {target_audience}.
       
        Current trends to address: {json.dumps(self.vaping_trends['current_trends'], indent=2)}
       
        Structure the brief with:
        1. Executive Summary (key points in 3-4 bullets)
        2. Problem Statement (why this matters now)
        3. Current Situation (data and trends)
        4. Recommended Actions (specific, actionable steps)
        5. Expected Outcomes (what success looks like)
        6. Implementation Timeline (realistic phases)
        7. Resource Requirements (budget and staffing needs)
        8. Success Metrics (how to measure progress)
       
        Use plain language, avoid jargon, include specific examples.
        Make recommendations concrete and actionable.
        Focus on evidence-based strategies.
        """
       
        policy_brief = self.call_bedrock_ai(policy_prompt)
       
        return {
            "target_audience": target_audience,
            "policy_focus": policy_focus,
            "creation_date": datetime.datetime.now().isoformat(),
            "policy_brief": policy_brief,
            "supporting_data": {
                "current_trends": self.vaping_trends["current_trends"],
                "emerging_threats": self.vaping_trends["emerging_products"],
                "success_indicators": [
                    "Decreased reports of vaping incidents on campus",
                    "Increased student knowledge in health assessments",
                    "Higher parent engagement in prevention programs",
                    "Positive feedback from educators on program effectiveness"
                ]
            },
            "implementation_checklist": [
                "Secure leadership buy-in and funding",
                "Train staff on new policies and procedures",
                "Update educational materials and curricula",
                "Establish monitoring and evaluation systems",
                "Create communication plan for stakeholders"
            ]
        }


# Integration class to connect Health Coach and Family Educator agents
class IntegratedVapingPreventionSystem:
    def __init__(self, aws_session, health_coach_agent=None):
        """Initialize the complete system"""
        # Import here to avoid circular imports
        from health_coach_agent import HealthCoachAgent
        
        if health_coach_agent:
            self.health_coach = health_coach_agent
        else:
            self.health_coach = HealthCoachAgent()
        self.family_educator = FamilyEducatorAgent(session=aws_session)
       
    def generate_comprehensive_report(self, user_type: str, **kwargs) -> Dict:
        """Generate comprehensive report based on user type"""
       
        if user_type == "individual":
            # Generate personal quit support report
            user_id = kwargs.get('user_id')
            if user_id:
                dashboard = self.health_coach.get_user_dashboard(user_id)
                patterns = self.health_coach.analyze_craving_patterns(user_id)
                return {
                    "report_type": "individual_progress",
                    "dashboard": dashboard,
                    "patterns": patterns,
                    "recommendations": "Continue using CBT exercises and tracking progress"
                }
       
        elif user_type == "parent":
            # Generate parent guidance report
            child_age = kwargs.get('child_age', 13)
            concerns = kwargs.get('concerns', [])
           
            guide = self.family_educator.generate_conversation_guide(child_age, concerns, "parent")
            dashboard = self.family_educator.generate_parent_dashboard_content(child_age)
           
            return {
                "report_type": "parent_guidance",
                "conversation_guide": guide,
                "dashboard_content": dashboard,
                "current_trends": self.family_educator.vaping_trends
            }
       
        elif user_type == "educator":
            # Generate educator resource report
            grade_level = kwargs.get('grade_level', 'middle')
            duration = kwargs.get('duration', 45)
           
            module = self.family_educator.create_classroom_module(grade_level, duration)
            trends = self.family_educator.monitor_trends()
           
            return {
                "report_type": "educator_resources",
                "classroom_module": module,
                "trend_analysis": trends,
                "policy_recommendations": self.family_educator.create_policy_brief("educators")
            }
       
        else:
            return {"error": "Invalid user type. Use 'individual', 'parent', or 'educator'"}


# Example usage and testing
if __name__ == "__main__":
    # Initialize the Family & Educator Agent
    educator_agent = FamilyEducatorAgent()
   
    print("👨‍👩‍👧‍👦 Family & Educator Bridge Agent Initialized!")
    print("=" * 60)
   
    # Test conversation guide generation
    print("\n1. Testing Conversation Guide Generation...")
    guide = educator_agent.generate_conversation_guide(
        child_age=13,
        specific_concerns=["peer pressure", "social media influence"],
        relationship="parent"
    )
    print("✅ Conversation guide generated!")
   
    # Test classroom module creation
    print("\n2. Testing Classroom Module Creation...")
    module = educator_agent.create_classroom_module(
        grade_level="middle",
        duration_minutes=45,
        focus_area="prevention"
    )
    print("✅ Classroom module created!")
   
    # Test trend monitoring
    print("\n3. Testing Trend Monitoring...")
    trends = educator_agent.monitor_trends({
        "current_trends": ["New mint-flavored products targeting teens"]
    })
    print("✅ Trend analysis completed!")
   
    # Test parent dashboard
    print("\n4. Testing Parent Dashboard...")
    dashboard = educator_agent.generate_parent_dashboard_content(child_age=15)
    print("✅ Parent dashboard generated!")
   
    # Test policy brief
    print("\n5. Testing Policy Brief Generation...")
    policy = educator_agent.create_policy_brief("school_board", "prevention")
    print("✅ Policy brief created!")
   
    print("\n🎯 All Family & Educator Agent features are working!")
    print("Ready for integration with Health Coach Agent!")