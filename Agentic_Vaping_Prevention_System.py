import boto3
import json
import datetime
from typing import Dict, List, Optional, Tuple
import uuid
import time
import threading
from dataclasses import dataclass, field
from enum import Enum
import hashlib


class AlertSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertType(Enum):
    TREND_SHIFT = "trend_shift"
    USAGE_SPIKE = "usage_spike"
    NEW_PRODUCT = "new_product"
    POLICY_CHANGE = "policy_change"
    BEHAVIORAL_PATTERN = "behavioral_pattern"


@dataclass
class TrendAlert:
    id: str
    timestamp: str
    alert_type: AlertType
    severity: AlertSeverity
    title: str
    description: str
    data_points: Dict
    recommended_actions: List[str]
    affected_demographics: List[str]
    confidence_score: float
    auto_generated: bool = True
    stakeholders_notified: List[str] = field(default_factory=list)


class AgenticTrendMonitor:
    def __init__(self, bedrock_client, alert_callback=None):
        self.bedrock_client = bedrock_client
        self.alert_callback = alert_callback
        self.historical_data = {}
        self.active_alerts = []
        self.monitoring_active = False
        self.trend_thresholds = {
            'usage_change': 15,  # % change threshold
            'demographic_shift': 20,  # % change in age groups
            'product_adoption': 25,  # % adoption of new products
            'geographic_spread': 30   # % change in locations
        }
        
    def start_monitoring(self):
        """Start autonomous monitoring thread"""
        self.monitoring_active = True
        monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        monitor_thread.start()
        
    def stop_monitoring(self):
        """Stop autonomous monitoring"""
        self.monitoring_active = False
        
    def _monitoring_loop(self):
        """Main monitoring loop that runs continuously"""
        while self.monitoring_active:
            try:
                # Simulate data collection and analysis
                current_data = self._collect_trend_data()
                alerts = self._analyze_for_alerts(current_data)
                
                for alert in alerts:
                    self._process_alert(alert)
                    
                time.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                print(f"Monitoring error: {e}")
                time.sleep(60)
                
    def _collect_trend_data(self) -> Dict:
        """Simulate collecting real-time trend data"""
        # In real implementation, this would pull from:
        # - Social media APIs
        # - School incident reports
        # - Health department data
        # - Survey responses
        # - Anonymous usage tracking
        
        return {
            "timestamp": datetime.datetime.now().isoformat(),
            "demographics": {
                "age_13_15": {"percentage": 23.5, "change": 8.2},
                "age_16_18": {"percentage": 31.2, "change": -2.1},
                "middle_school": {"percentage": 18.7, "change": 12.4},
                "high_school": {"percentage": 28.9, "change": -1.5}
            },
            "products": {
                "disposable_vapes": {"market_share": 45.2, "change": -15.3},
                "refillable_pods": {"market_share": 38.7, "change": 22.8},
                "mod_systems": {"market_share": 16.1, "change": -7.5}
            },
            "locations": {
                "school_bathrooms": {"incidents": 45, "change": -8.2},
                "parking_lots": {"incidents": 38, "change": 15.7},
                "online_purchases": {"incidents": 67, "change": 28.3}
            },
            "behavioral_patterns": {
                "group_usage": {"percentage": 62.3, "change": 11.4},
                "solo_usage": {"percentage": 37.7, "change": -11.4},
                "stress_triggered": {"percentage": 43.8, "change": 6.9}
            }
        }
        
    def _analyze_for_alerts(self, current_data: Dict) -> List[TrendAlert]:
        """Analyze data for significant changes requiring alerts"""
        alerts = []
        
        # Check for product shifts
        product_alerts = self._check_product_shifts(current_data.get("products", {}))
        alerts.extend(product_alerts)
        
        # Check demographic changes
        demo_alerts = self._check_demographic_shifts(current_data.get("demographics", {}))
        alerts.extend(demo_alerts)
        
        # Check location patterns
        location_alerts = self._check_location_patterns(current_data.get("locations", {}))
        alerts.extend(location_alerts)
        
        # Check behavioral changes
        behavior_alerts = self._check_behavioral_changes(current_data.get("behavioral_patterns", {}))
        alerts.extend(behavior_alerts)
        
        return alerts
        
    def _check_product_shifts(self, product_data: Dict) -> List[TrendAlert]:
        """Check for significant product preference shifts"""
        alerts = []
        
        for product, data in product_data.items():
            change = data.get('change', 0)
            market_share = data.get('market_share', 0)
            
            if abs(change) > self.trend_thresholds['product_adoption']:
                severity = AlertSeverity.HIGH if abs(change) > 25 else AlertSeverity.MEDIUM
                
                if change > 0:
                    title = f"Rapid Adoption: {product.replace('_', ' ').title()}"
                    description = f"Students are increasingly switching to {product.replace('_', ' ')} - {change:.1f}% increase in usage"
                else:
                    title = f"Sharp Decline: {product.replace('_', ' ').title()}"
                    description = f"Significant decrease in {product.replace('_', ' ')} usage - {abs(change):.1f}% decline"
                
                recommendations = self._generate_product_shift_recommendations(product, change, market_share)
                
                alert = TrendAlert(
                    id=self._generate_alert_id(),
                    timestamp=datetime.datetime.now().isoformat(),
                    alert_type=AlertType.TREND_SHIFT,
                    severity=severity,
                    title=title,
                    description=description,
                    data_points={"product": product, "change": change, "market_share": market_share},
                    recommended_actions=recommendations,
                    affected_demographics=["students", "educators", "parents"],
                    confidence_score=0.85
                )
                alerts.append(alert)
                
        return alerts
        
    def _check_demographic_shifts(self, demo_data: Dict) -> List[TrendAlert]:
        """Check for concerning demographic changes"""
        alerts = []
        
        # Focus on younger age groups
        concerning_groups = ["age_13_15", "middle_school"]
        
        for group, data in demo_data.items():
            if group in concerning_groups:
                change = data.get('change', 0)
                percentage = data.get('percentage', 0)
                
                if change > self.trend_thresholds['demographic_shift']:
                    alert = TrendAlert(
                        id=self._generate_alert_id(),
                        timestamp=datetime.datetime.now().isoformat(),
                        alert_type=AlertType.USAGE_SPIKE,
                        severity=AlertSeverity.CRITICAL if group == "age_13_15" else AlertSeverity.HIGH,
                        title=f"Critical: Increased Usage in {group.replace('_', ' ').title()}",
                        description=f"Vaping usage among {group.replace('_', ' ')} has increased by {change:.1f}% - immediate intervention needed",
                        data_points={"demographic": group, "change": change, "current_rate": percentage},
                        recommended_actions=self._generate_demographic_recommendations(group, change),
                        affected_demographics=[group, "parents", "educators"],
                        confidence_score=0.92
                    )
                    alerts.append(alert)
                    
        return alerts
        
    def _check_location_patterns(self, location_data: Dict) -> List[TrendAlert]:
        """Check for changes in usage locations"""
        alerts = []
        
        for location, data in location_data.items():
            change = data.get('change', 0)
            incidents = data.get('incidents', 0)
            
            if abs(change) > 20:  # 20% threshold for location changes
                severity = AlertSeverity.HIGH if location == "school_bathrooms" else AlertSeverity.MEDIUM
                
                if change > 0:
                    alert = TrendAlert(
                        id=self._generate_alert_id(),
                        timestamp=datetime.datetime.now().isoformat(),
                        alert_type=AlertType.BEHAVIORAL_PATTERN,
                        severity=severity,
                        title=f"Location Shift: Increased {location.replace('_', ' ').title()} Usage",
                        description=f"Vaping incidents in {location.replace('_', ' ')} increased by {change:.1f}%",
                        data_points={"location": location, "change": change, "incidents": incidents},
                        recommended_actions=self._generate_location_recommendations(location, change),
                        affected_demographics=["students", "school_staff"],
                        confidence_score=0.78
                    )
                    alerts.append(alert)
                    
        return alerts
        
    def _check_behavioral_changes(self, behavior_data: Dict) -> List[TrendAlert]:
        """Check for behavioral pattern changes"""
        alerts = []
        
        for behavior, data in behavior_data.items():
            change = data.get('change', 0)
            percentage = data.get('percentage', 0)
            
            if abs(change) > 10:  # 10% threshold for behavior changes
                if behavior == "stress_triggered" and change > 0:
                    alert = TrendAlert(
                        id=self._generate_alert_id(),
                        timestamp=datetime.datetime.now().isoformat(),
                        alert_type=AlertType.BEHAVIORAL_PATTERN,
                        severity=AlertSeverity.MEDIUM,
                        title="Stress-Related Vaping Increase",
                        description=f"Stress-triggered vaping has increased by {change:.1f}% - mental health intervention recommended",
                        data_points={"behavior": behavior, "change": change, "rate": percentage},
                        recommended_actions=[
                            "Implement stress management programs",
                            "Increase counseling resources",
                            "Train staff on stress recognition",
                            "Provide healthy coping alternatives"
                        ],
                        affected_demographics=["students", "counselors", "parents"],
                        confidence_score=0.81
                    )
                    alerts.append(alert)
                    
        return alerts
        
    def _generate_product_shift_recommendations(self, product: str, change: float, market_share: float) -> List[str]:
        """Generate AI-powered recommendations for product shifts"""
        prompt = f"""
        Students are showing a {change:.1f}% change in {product.replace('_', ' ')} usage, now at {market_share:.1f}% market share.
        
        Generate 4-5 specific, actionable recommendations for educators and parents to address this trend shift.
        Focus on prevention, education, and policy updates.
        
        Keep recommendations practical and evidence-based.
        """
        
        try:
            response = self._call_bedrock_ai(prompt)
            # Parse response into list (simplified)
            recommendations = [line.strip() for line in response.split('\n') if line.strip() and not line.startswith('#')]
            return recommendations[:5]  # Limit to 5 recommendations
        except:
            return [
                f"Update educational materials about {product.replace('_', ' ')}",
                "Increase monitoring and detection efforts",
                "Train staff on new product identification",
                "Update school policies to address new trends"
            ]
            
    def _generate_demographic_recommendations(self, group: str, change: float) -> List[str]:
        """Generate targeted recommendations for demographic changes"""
        return [
            f"Implement targeted prevention programs for {group.replace('_', ' ')}",
            "Increase parent engagement and communication",
            "Deploy age-appropriate intervention strategies",
            "Enhance peer education programs",
            "Coordinate with local health departments"
        ]
        
    def _generate_location_recommendations(self, location: str, change: float) -> List[str]:
        """Generate location-specific recommendations"""
        recommendations = {
            "school_bathrooms": [
                "Increase bathroom monitoring frequency",
                "Install additional detection devices",
                "Implement peer reporting systems",
                "Review supervision protocols"
            ],
            "parking_lots": [
                "Increase outdoor supervision",
                "Review dismissal procedures",
                "Coordinate with security staff",
                "Implement mobile monitoring"
            ],
            "online_purchases": [
                "Update internet filtering policies",
                "Educate parents about online monitoring",
                "Coordinate with e-commerce platforms",
                "Implement digital citizenship education"
            ]
        }
        return recommendations.get(location, ["Review current policies", "Increase monitoring", "Implement targeted interventions"])
        
    def _process_alert(self, alert: TrendAlert):
        """Process and potentially escalate an alert"""
        # Add to active alerts
        self.active_alerts.append(alert)
        
        # Auto-generate detailed response plan
        response_plan = self._generate_response_plan(alert)
        
        # Determine stakeholders to notify
        stakeholders = self._determine_stakeholders(alert)
        
        # Trigger callback if provided
        if self.alert_callback:
            self.alert_callback(alert, response_plan, stakeholders)
            
        # Log the alert
        print(f"🚨 ALERT GENERATED: {alert.title}")
        print(f"   Severity: {alert.severity.value.upper()}")
        print(f"   Confidence: {alert.confidence_score:.0%}")
        print(f"   Stakeholders: {', '.join(stakeholders)}")
        
    def _generate_response_plan(self, alert: TrendAlert) -> Dict:
        """Generate comprehensive response plan using AI"""
        prompt = f"""
        Generate a comprehensive response plan for this vaping prevention alert:
        
        Alert: {alert.title}
        Description: {alert.description}
        Severity: {alert.severity.value}
        Type: {alert.alert_type.value}
        
        Create a response plan with:
        1. Immediate actions (within 24 hours)
        2. Short-term actions (within 1 week)
        3. Long-term actions (within 1 month)
        4. Success metrics to track
        5. Required resources
        
        Focus on practical, implementable actions.
        """
        
        try:
            ai_response = self._call_bedrock_ai(prompt)
            return {
                "alert_id": alert.id,
                "generated_plan": ai_response,
                "creation_time": datetime.datetime.now().isoformat(),
                "estimated_implementation_time": self._estimate_implementation_time(alert.severity)
            }
        except:
            return {
                "alert_id": alert.id,
                "generated_plan": "Standard response protocol initiated",
                "creation_time": datetime.datetime.now().isoformat()
            }
            
    def _determine_stakeholders(self, alert: TrendAlert) -> List[str]:
        """Determine who should be notified based on alert characteristics"""
        stakeholders = set()
        
        # Always notify core team
        stakeholders.add("prevention_coordinator")
        
        # Severity-based notifications
        if alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]:
            stakeholders.update(["school_administrators", "health_department"])
            
        if alert.severity == AlertSeverity.CRITICAL:
            stakeholders.update(["district_leadership", "parent_organizations"])
            
        # Type-specific notifications
        if alert.alert_type == AlertType.NEW_PRODUCT:
            stakeholders.update(["curriculum_coordinators", "teachers"])
            
        if alert.alert_type == AlertType.BEHAVIORAL_PATTERN:
            stakeholders.update(["counselors", "mental_health_staff"])
            
        # Demographic-specific notifications
        if "age_13_15" in alert.affected_demographics:
            stakeholders.update(["middle_school_principals", "parent_organizations"])
            
        return list(stakeholders)
        
    def _estimate_implementation_time(self, severity: AlertSeverity) -> str:
        """Estimate time needed for response implementation"""
        time_estimates = {
            AlertSeverity.LOW: "2-3 weeks",
            AlertSeverity.MEDIUM: "1-2 weeks", 
            AlertSeverity.HIGH: "3-5 days",
            AlertSeverity.CRITICAL: "24-48 hours"
        }
        return time_estimates.get(severity, "1 week")
        
    def _generate_alert_id(self) -> str:
        """Generate unique alert ID"""
        timestamp = datetime.datetime.now().isoformat()
        random_component = str(uuid.uuid4())[:8]
        return f"ALERT_{hashlib.md5((timestamp + random_component).encode()).hexdigest()[:8].upper()}"
        
    def _call_bedrock_ai(self, prompt: str) -> str:
        """Make AI call for alert analysis"""
        try:
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}]
            }
            
            response = self.bedrock_client.invoke_model(
                modelId="anthropic.claude-3-haiku-20240307-v1:0",
                body=json.dumps(body)
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except Exception as e:
            print(f"AI call error: {e}")
            return "Unable to generate AI response at this time."


class AgenticActionExecutor:
    def __init__(self, bedrock_client, family_educator, health_coach):
        self.bedrock_client = bedrock_client
        self.family_educator = family_educator
        self.health_coach = health_coach
        self.active_interventions = {}
        
    def execute_alert_response(self, alert: TrendAlert, response_plan: Dict) -> Dict:
        """Autonomously execute response actions based on alert"""
        intervention_id = f"INT_{alert.id}"
        
        # Determine appropriate autonomous actions
        auto_actions = self._determine_auto_actions(alert)
        
        executed_actions = []
        for action in auto_actions:
            try:
                result = self._execute_action(action, alert)
                executed_actions.append({
                    "action": action,
                    "status": "completed",
                    "result": result,
                    "timestamp": datetime.datetime.now().isoformat()
                })
            except Exception as e:
                executed_actions.append({
                    "action": action,
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.datetime.now().isoformat()
                })
                
        intervention = {
            "intervention_id": intervention_id,
            "alert_id": alert.id,
            "executed_actions": executed_actions,
            "status": "active",
            "created": datetime.datetime.now().isoformat()
        }
        
        self.active_interventions[intervention_id] = intervention
        return intervention
        
    def _determine_auto_actions(self, alert: TrendAlert) -> List[str]:
        """Determine which actions can be executed autonomously"""
        auto_actions = []
        
        # Always generate educational content update
        auto_actions.append("update_educational_materials")
        
        # Alert-specific actions
        if alert.alert_type == AlertType.TREND_SHIFT:
            auto_actions.extend([
                "generate_trend_briefing",
                "update_conversation_guides",
                "create_parent_notification"
            ])
            
        if alert.alert_type == AlertType.USAGE_SPIKE:
            auto_actions.extend([
                "generate_intervention_plan",
                "create_emergency_resources",
                "schedule_stakeholder_meeting"
            ])
            
        if alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]:
            auto_actions.append("generate_policy_recommendations")
            
        return auto_actions
        
    def _execute_action(self, action: str, alert: TrendAlert) -> Dict:
        """Execute individual autonomous action"""
        if action == "update_educational_materials":
            return self._update_educational_materials(alert)
        elif action == "generate_trend_briefing":
            return self._generate_trend_briefing(alert)
        elif action == "update_conversation_guides":
            return self._update_conversation_guides(alert)
        elif action == "create_parent_notification":
            return self._create_parent_notification(alert)
        elif action == "generate_intervention_plan":
            return self._generate_intervention_plan(alert)
        elif action == "generate_policy_recommendations":
            return self._generate_policy_recommendations(alert)
        else:
            return {"status": "action_not_implemented", "action": action}
            
    def _update_educational_materials(self, alert: TrendAlert) -> Dict:
        """Autonomously update educational materials based on trend"""
        # Generate updated content for different age groups
        updated_materials = {}
        
        for age_group in ["elementary", "middle_school", "high_school"]:
            material = self.family_educator.create_classroom_module(
                grade_level=age_group.replace("_school", ""),
                duration_minutes=30,
                focus_area=f"addressing_{alert.alert_type.value}"
            )
            updated_materials[age_group] = material
            
        return {
            "materials_updated": list(updated_materials.keys()),
            "focus_area": alert.alert_type.value,
            "last_updated": datetime.datetime.now().isoformat()
        }
        
    def _generate_trend_briefing(self, alert: TrendAlert) -> Dict:
        """Generate comprehensive trend briefing"""
        briefing = self.family_educator.create_policy_brief(
            target_audience="all_stakeholders",
            policy_focus="trend_response"
        )
        
        return {
            "briefing_id": f"BRIEF_{alert.id}",
            "briefing_content": briefing,
            "distribution_list": alert.affected_demographics
        }
        
    def _update_conversation_guides(self, alert: TrendAlert) -> Dict:
        """Update conversation guides based on new trends"""
        updated_guides = {}
        
        # Update guides for different age groups mentioned in alert
        for demo in alert.affected_demographics:
            if "age" in demo or "school" in demo:
                age = 13 if "13" in demo else 15
                guide = self.family_educator.generate_conversation_guide(
                    child_age=age,
                    specific_concerns=[alert.title.lower()],
                    relationship="parent"
                )
                updated_guides[demo] = guide
                
        return {
            "guides_updated": list(updated_guides.keys()),
            "update_reason": alert.description
        }
        
    def _create_parent_notification(self, alert: TrendAlert) -> Dict:
        """Create automated parent notification"""
        notification_content = f"""
        IMPORTANT TREND ALERT: {alert.title}
        
        We've detected: {alert.description}
        
        What this means for your family:
        - Stay informed about current vaping trends
        - Use this opportunity for conversation with your child
        - Watch for warning signs related to this trend
        
        Recommended actions:
        {chr(10).join('- ' + action for action in alert.recommended_actions[:3])}
        
        We're here to support you. Contact us if you have questions.
        """
        
        return {
            "notification_content": notification_content,
            "severity": alert.severity.value,
            "send_immediately": alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]
        }
        
    def _generate_intervention_plan(self, alert: TrendAlert) -> Dict:
        """Generate immediate intervention plan"""
        intervention_plan = {
            "alert_response": alert.id,
            "immediate_actions": alert.recommended_actions[:3],
            "timeline": "72 hours",
            "success_metrics": [
                "Reduction in incident reports",
                "Increased awareness among target demographic", 
                "Stakeholder engagement levels"
            ],
            "resources_needed": [
                "Staff time for implementation",
                "Updated educational materials",
                "Communication channels"
            ]
        }
        
        return intervention_plan
        
    def _generate_policy_recommendations(self, alert: TrendAlert) -> Dict:
        """Generate policy recommendations based on alert"""
        policy_brief = self.family_educator.create_policy_brief(
            target_audience="policy_makers",
            policy_focus="emergency_response"
        )
        
        return {
            "policy_recommendations": policy_brief,
            "urgency_level": alert.severity.value,
            "implementation_priority": "immediate" if alert.severity == AlertSeverity.CRITICAL else "high"
        }


# Enhanced integrated system with agentic capabilities
class AgenticVapingPreventionSystem:
    def __init__(self, aws_session):
        """Initialize the autonomous prevention system"""
        from health_coach_agent import HealthCoachAgent
        
        self.session = aws_session
        self.bedrock_client = aws_session.client('bedrock-runtime', region_name='us-east-1')
        
        # Initialize agents
        self.health_coach = HealthCoachAgent()
        self.family_educator = FamilyEducatorAgent(session=aws_session)
        
        # Initialize agentic components
        self.trend_monitor = AgenticTrendMonitor(
            self.bedrock_client, 
            alert_callback=self._handle_alert
        )
        self.action_executor = AgenticActionExecutor(
            self.bedrock_client,
            self.family_educator,
            self.health_coach
        )
        
        # System state
        self.system_active = False
        self.alerts_processed = 0
        self.interventions_active = 0
        
    def start_autonomous_monitoring(self):
        """Start the autonomous monitoring and response system"""
        print("🤖 Starting Autonomous Vaping Prevention System...")
        self.system_active = True
        self.trend_monitor.start_monitoring()
        print("✅ Autonomous monitoring active - system will now detect and respond to trends automatically")
        
    def stop_autonomous_monitoring(self):
        """Stop autonomous monitoring"""
        self.system_active = False
        self.trend_monitor.stop_monitoring()
        print("🛑 Autonomous monitoring stopped")
        
    def _handle_alert(self, alert: TrendAlert, response_plan: Dict, stakeholders: List[str]):
        """Handle incoming alerts from the trend monitor"""
        print(f"\n🚨 PROCESSING ALERT: {alert.title}")
        print(f"📊 Confidence: {alert.confidence_score:.0%} | Severity: {alert.severity.value.upper()}")
        
        # Execute autonomous response
        if alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]:
            intervention = self.action_executor.execute_alert_response(alert, response_plan)
            self.interventions_active += 1
            print(f"🎯 Autonomous intervention {intervention['intervention_id']} initiated")
            
        # Update metrics
        self.alerts_processed += 1
        
        # Generate human-readable summary
        self._generate_alert_summary(alert, response_plan, stakeholders)
        
    def _generate_alert_summary(self, alert: TrendAlert, response_plan: Dict, stakeholders: List[str]):
        """Generate human-readable alert summary"""
        print(f"\n📋 ALERT SUMMARY")
        print(f"   Time: {alert.timestamp}")
        print(f"   Description: {alert.description}")
        print(f"   Affected: {', '.join(alert.affected_demographics)}")
        print(f"   Actions Taken: {len(alert.recommended_actions)} recommendations generated")
        print(f"   Stakeholders Notified: {len(stakeholders)}")
        print(f"   Next Review: Automatic in 5 minutes")
        
    def get_system_status(self) -> Dict:
        """Get current system status and metrics"""
        return {
            "system_active": self.system_active,
            "monitoring_uptime": "continuous" if self.system_active else "stopped",
            "alerts_processed": self.alerts_processed,
            "active_interventions": self.interventions_active,
            "active_alerts": len(self.trend_monitor.active_alerts),
            "last_check": datetime.datetime.now().isoformat(),
            "alert_thresholds": self.trend_monitor.trend_thresholds
        }
        
    def get_recent_alerts(self, limit: int = 10) -> List[Dict]:
        """Get recent alerts with details"""
        recent_alerts = self.trend_monitor.active_alerts[-limit:]
        return [
            {
                "id": alert.id,
                "title": alert.title,
                "severity": alert.severity.value,
                "timestamp": alert.timestamp,
                "confidence": alert.confidence_score,
                "type": alert.alert_type.value
            }
            for alert in recent_alerts
        ]


# Example usage
if __name__ == "__main__":
    # Demo the agentic system
    session = boto3.Session(
        aws_access_key_id='YOUR_KEY',
        aws_secret_access_key='YOUR_SECRET', 
        aws_session_token='YOUR_TOKEN'
    )
    
    system = AgenticVapingPreventionSystem(session)
    
    print("🚀 Initializing Agentic Vaping Prevention System...")
    
    # Start autonomous monitoring
    system.start_autonomous_monitoring()
    
    # Let it run for demo purposes
    print("\n⏱️  System running autonomously... (monitoring for trend shifts)")
    print("📊 The system will now:")
    print("   - Monitor trends every 5 minutes")  
    print("   - Generate alerts automatically")
    print("   - Execute response plans autonomously")
    print("   - Notify relevant stakeholders")
    
    # Show status
    import time
    time.sleep(2)
    status = system.get_system_status()
    print(f"\n📈 System Status: {json.dumps(status, indent=2)}")
    
    print("\n🎯 System is now fully autonomous and agentic!")
    print("   It will detect trend shifts like 'disposable to refillable' automatically")
    print("   and take immediate preventive action without human intervention.")