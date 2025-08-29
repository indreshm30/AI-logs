import os
import json
import time
import pickle
import requests
import traceback
import smtplib
import ssl
from kafka import KafkaConsumer, KafkaProducer
from kafka.errors import NoBrokersAvailable
from dotenv import load_dotenv
import xgboost as xgb
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Try to import LLM dependencies
try:
    from langchain_community.llms import LlamaCpp
    LLM_AVAILABLE = True
    print("🤖 LLM dependencies available - Qwen suggestions enabled!")
except ImportError:
    LLM_AVAILABLE = False
    print("⚠️  LLM dependencies not available - using basic suggestions")

# Load environment variables from config directory
load_dotenv(dotenv_path='../../config/.env')

# Model paths
MODEL_DIR = '../../data/models'
VECTORIZER_PATH = os.path.join(MODEL_DIR, 'vectorizer.pkl')
LABEL_ENCODER_PATH = os.path.join(MODEL_DIR, 'label_encoder.pkl')
XGBOOST_MODEL_PATH = os.path.join(MODEL_DIR, 'xgboost_model.pkl')
QWEN_MODEL_PATH = os.path.join(MODEL_DIR, 'qwen-model.gguf')

# Configuration
KAFKA_BROKER = 'localhost:9092'  # Force localhost connection
KAFKA_TOPIC = 'logs'
KAFKA_RAW_LOGS_TOPIC = 'raw-logs'
KAFKA_CLASSIFIED_LOGS_TOPIC = 'classified-logs'
VICTORIAMETRICS_URL = 'http://localhost:8428/api/v1/import/prometheus'

print(f"🔧 Using Kafka broker: {KAFKA_BROKER}")
print(f"🔧 Using VictoriaMetrics URL: {VICTORIAMETRICS_URL}")

# Email Configuration
EMAIL_ENABLED = bool(os.getenv("SMTP_USERNAME") and os.getenv("SMTP_PASSWORD"))
if EMAIL_ENABLED:
    print("📧 Email alerts enabled!")
else:
    print("📧 Email alerts disabled (configure SMTP in .env)")

# Teams Configuration  
TEAMS_ENABLED = bool(os.getenv("TEAMS_WEBHOOK_URL"))
if TEAMS_ENABLED:
    print("🟦 Teams notifications enabled!")
else:
    print("🟦 Teams notifications disabled (configure TEAMS_WEBHOOK_URL in .env)")

class TeamsNotifier:
    def __init__(self):
        self.enabled = TEAMS_ENABLED
        if self.enabled:
            self.webhook_url = os.getenv("TEAMS_WEBHOOK_URL")
    
    def send_teams_alert(self, log_data: dict, classification: str, ai_suggestion: str = None):
        """Send alert to Microsoft Teams channel"""
        if not self.enabled:
            return False
            
        # Only send for incidents and warnings
        if classification == "normal":
            return False
            
        try:
            severity_info = {
                'preventive_action': {
                    'color': 'warning', 
                    'emoji': '⚠️', 
                    'title': 'Warning Alert'
                },
                'incident': {
                    'color': 'attention', 
                    'emoji': '🚨', 
                    'title': 'Critical Incident'
                }
            }
            
            severity = severity_info.get(classification, {
                'color': 'good', 
                'emoji': '📝', 
                'title': 'Alert'
            })
            
            # Create Teams adaptive card
            teams_payload = {
                "@type": "MessageCard",
                "@context": "http://schema.org/extensions",
                "themeColor": "FF6D00" if classification == 'incident' else "FFA500",
                "summary": f"{severity['emoji']} SentinelLLM Alert",
                "sections": [
                    {
                        "activityTitle": f"{severity['emoji']} {severity['title']}",
                        "activitySubtitle": f"Service: {log_data.get('service', 'Unknown')}",
                        "activityImage": "https://img.icons8.com/color/48/000000/artificial-intelligence.png",
                        "facts": [
                            {"name": "Alert Type", "value": severity['title']},
                            {"name": "Timestamp", "value": datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')},
                            {"name": "Service", "value": log_data.get('service', 'Unknown')},
                            {"name": "Log Level", "value": log_data.get('level', 'Unknown')},
                        ],
                        "markdown": True
                    },
                    {
                        "activityTitle": "📝 Log Message",
                        "text": f"```\n{log_data.get('message', 'No message available')}\n```"
                    }
                ]
            }
            
            # Add AI suggestion section if available
            if ai_suggestion:
                teams_payload["sections"].append({
                    "activityTitle": "🤖 AI-Powered Solution",
                    "text": f"```\n{ai_suggestion}\n```"
                })
            
            # Add action buttons
            teams_payload["potentialAction"] = [
                {
                    "@type": "OpenUri",
                    "name": "🔍 View in Grafana",
                    "targets": [{"os": "default", "uri": "http://localhost:3000"}]
                },
                {
                    "@type": "OpenUri", 
                    "name": "📊 Check Metrics",
                    "targets": [{"os": "default", "uri": "http://localhost:8428"}]
                }
            ]
            
            # Send to Teams
            headers = {'Content-Type': 'application/json'}
            response = requests.post(
                self.webhook_url, 
                data=json.dumps(teams_payload), 
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"🟦 Teams alert sent successfully!")
                return True
            else:
                print(f"❌ Teams alert failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Failed to send Teams alert: {e}")
            return False

class EmailNotifier:
    def __init__(self):
        self.enabled = EMAIL_ENABLED
        if self.enabled:
            self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
            self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
            self.username = os.getenv("SMTP_USERNAME")
            self.password = os.getenv("SMTP_PASSWORD")
            self.from_email = os.getenv("EMAIL_FROM", self.username)
            self.recipients = os.getenv("EMAIL_RECIPIENTS", "").split(",")
            self.send_preventive = os.getenv("SEND_PREVENTIVE_EMAILS", "false").lower() == "true"
    
    def send_alert(self, log_data: dict, classification: str, ai_suggestion: str = None):
        """Send email alert for incidents and warnings"""
        if not self.enabled:
            return False
            
        # Only send emails for incidents or warnings (if enabled)
        if classification == "normal":
            return False
        elif classification == "preventive_action" and not self.send_preventive:
            return False
            
        try:
            severity_info = {
                'preventive_action': {'emoji': '⚠️', 'label': 'WARNING'},
                'incident': {'emoji': '🚨', 'label': 'CRITICAL INCIDENT'}
            }
            
            severity = severity_info.get(classification, {'emoji': '📝', 'label': 'ALERT'})
            
            # Create email
            message = MIMEMultipart("alternative")
            message["Subject"] = f"{severity['emoji']} SentinelLLM Alert: {severity['label']}"
            message["From"] = self.from_email
            message["To"] = ", ".join(self.recipients)
            
            # HTML content
            html_content = f"""
            <html>
            <body>
                <h2>{severity['emoji']} SentinelLLM Real-Time Alert</h2>
                <table border="1" style="border-collapse: collapse; width: 100%; margin-bottom: 20px;">
                    <tr style="background-color: #f2f2f2;">
                        <td><strong>Alert Type:</strong></td>
                        <td style="color: {'red' if classification == 'incident' else 'orange'};">
                            {severity['label']}
                        </td>
                    </tr>
                    <tr><td><strong>Timestamp:</strong></td><td>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</td></tr>
                    <tr><td><strong>Service:</strong></td><td>{log_data.get('service', 'Unknown')}</td></tr>
                    <tr><td><strong>Log Level:</strong></td><td>{log_data.get('level', 'Unknown')}</td></tr>
                </table>
                
                <h3>📝 Log Message:</h3>
                <p style="background: #f8f8f8; padding: 15px; border-radius: 5px; font-family: monospace;">
                    {log_data.get('message', 'No message available')}
                </p>
                
                {f'''
                <h3>🤖 AI-Powered Solution:</h3>
                <div style="background: {'#ffe6e6' if classification == 'incident' else '#fff3cd'}; 
                           padding: 15px; border-left: 4px solid {'red' if classification == 'incident' else 'orange'}; 
                           border-radius: 5px;">
                    <pre style="white-space: pre-wrap; font-family: Arial;">{ai_suggestion}</pre>
                </div>
                ''' if ai_suggestion else ''}
                
                <hr>
                <p style="color: #666; font-size: 12px;">
                    <em>🤖 Automated alert from SentinelLLM AI Log Analysis System</em><br>
                    Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC
                </p>
            </body>
            </html>
            """
            
            # Plain text version
            text_content = f"""
            SentinelLLM Alert: {severity['label']}
            {'='*50}
            
            Alert Type: {severity['label']}
            Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            Service: {log_data.get('service', 'Unknown')}
            Log Level: {log_data.get('level', 'Unknown')}
            
            Log Message:
            {log_data.get('message', 'No message available')}
            
            {f'''
            AI-Powered Solution:
            {'-'*30}
            {ai_suggestion}
            ''' if ai_suggestion else ''}
            
            ---
            Automated alert from SentinelLLM AI Log Analysis System
            Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC
            """
            
            # Attach both versions
            text_part = MIMEText(text_content, "plain")
            html_part = MIMEText(html_content, "html")
            message.attach(text_part)
            message.attach(html_part)
            
            # Send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.username, self.password)
                server.sendmail(self.from_email, self.recipients, message.as_string())
                
            print(f"📧 Alert email sent to: {', '.join(self.recipients)}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email alert: {e}")
            return False

# Initialize notifiers
email_notifier = EmailNotifier()
teams_notifier = TeamsNotifier()

MAX_RETRIES = 10
RETRY_DELAY_SEC = 5

print("Loading XGBoost model...")

# Load XGBoost Model
try:
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    models_dir = os.path.join(base_dir, 'data', 'models')
    
    with open(os.path.join(models_dir, 'vectorizer.pkl'), 'rb') as f:
        vectorizer = pickle.load(f)
    with open(os.path.join(models_dir, 'label_encoder.pkl'), 'rb') as f:
        label_encoder = pickle.load(f)
    with open(os.path.join(models_dir, 'xgboost_model.pkl'), 'rb') as f:
        xgb_model = pickle.load(f)
    print("✓ XGBoost model, vectorizer, and label encoder loaded successfully.")
except FileNotFoundError as e:
    print(f"✗ Error: {e}. Make sure model files exist in data/models/.")
    exit(1)

# Initialize Qwen LLM if available
llm_model = None
if LLM_AVAILABLE:
    model_path = os.path.join(models_dir, "qwen-model.gguf")
    try:
        llm_model = LlamaCpp(
            model_path=model_path,
            n_ctx=2048,
            n_gpu_layers=0,
            n_batch=512,
            verbose=False,
        )
        print(f"✓ Qwen LLM model '{model_path}' initialized successfully!")
    except Exception as e:
        print(f"⚠️  Error initializing Qwen model '{model_path}': {e}")
        print("⚠️  Continuing with basic suggestions...")
        llm_model = None

print("Connecting to Kafka...")

# Kafka Connection
consumer = None
producer = None

for i in range(MAX_RETRIES):
    try:
        consumer = KafkaConsumer(
            KAFKA_TOPIC,
            KAFKA_RAW_LOGS_TOPIC,
            bootstrap_servers=[KAFKA_BROKER],
            auto_offset_reset='earliest',
            enable_auto_commit=True,
            group_id='log-classifier-group',
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            api_version=(0, 10, 1),
            request_timeout_ms=30000,
            session_timeout_ms=10000
        )
        
        producer = KafkaProducer(
            bootstrap_servers=[KAFKA_BROKER],
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            api_version=(0, 10, 1),
            request_timeout_ms=30000
        )
        
        print(f"✓ Successfully connected to Kafka after {i+1} attempts.")
        break
    except NoBrokersAvailable:
        print(f"⚠ Kafka brokers not available. Retrying in {RETRY_DELAY_SEC} seconds... (Attempt {i+1}/{MAX_RETRIES})")
        time.sleep(RETRY_DELAY_SEC)
    except Exception as e:
        print(f"✗ An unexpected error occurred during Kafka connection: {e}")
        break

if consumer is None or producer is None:
    print("✗ Failed to connect to Kafka after multiple retries. Exiting.")
    exit(1)

# Metrics counters
incident_total = 0
warning_total = 0
normal_total = 0

def push_metrics_to_victoria_metrics():
    global incident_total, warning_total, normal_total

    metrics = [
        f'log_incident_total{{source="simple_consumer"}} {incident_total}',
        f'log_warning_total{{source="simple_consumer"}} {warning_total}',
        f'log_normal_total{{source="simple_consumer"}} {normal_total}'
    ]
    payload = "\n".join(metrics)
    headers = {'Content-Type': 'text/plain'}

    try:
        response = requests.post(VICTORIAMETRICS_URL, data=payload, headers=headers)
        response.raise_for_status()
        print(f"✓ Pushed metrics to VictoriaMetrics. Status: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"⚠ Error pushing metrics to VictoriaMetrics: {e}")

def get_warning_suggestions(log_message):
    """Get AI-powered suggestions for warning/preventive action logs"""
    if not llm_model:
        return f"Review and address: {log_message[:100]}..."
    
    if not log_message:
        return None
    
    try:
        prompt = f"""<|im_start|>system
You are an expert DevOps engineer and system administrator. Analyze log messages and provide detailed, actionable solutions to fix issues. Your responses should include:
1. Root cause analysis
2. Immediate fix steps
3. Prevention measures
4. Commands/scripts when applicable
<|im_end|>
<|im_start|>user
Analyze this warning log and provide detailed steps to fix it:

Log: "{log_message}"

Please provide:
1. What the issue is
2. Immediate fix steps with specific commands
3. Long-term prevention measures
4. Monitoring recommendations
<|im_end|>
<|im_start|>assistant
"""
        
        generated_text = llm_model.invoke(prompt).strip()
        return generated_text
    
    except Exception as e:
        print(f"⚠️  Error getting suggestions from Qwen: {e}")
        return f"Basic suggestion: Review and address: {log_message[:100]}..."

def get_incident_solutions(log_message):
    """Get AI-powered emergency solutions for incident logs"""
    if not llm_model:
        return f"URGENT: Investigate immediately: {log_message[:100]}..."
    
    if not log_message:
        return None
    
    try:
        prompt = f"""<|im_start|>system
You are an expert incident response engineer. Analyze critical system failures and provide IMMEDIATE emergency response steps. Focus on:
1. Emergency containment actions
2. Quick diagnostic commands
3. Immediate recovery steps
4. Escalation procedures
<|im_end|>
<|im_start|>user
CRITICAL INCIDENT - Provide immediate emergency response for:

Log: "{log_message}"

Provide urgent steps:
1. IMMEDIATE actions to contain the issue
2. Diagnostic commands to run NOW
3. Quick recovery procedures
4. When to escalate
<|im_end|>
<|im_start|>assistant
"""
        
        generated_text = llm_model.invoke(prompt).strip()
        return generated_text
    
    except Exception as e:
        print(f"⚠️  Error getting incident solutions from Qwen: {e}")
        return f"URGENT: Investigate immediately: {log_message[:100]}..."

if __name__ == "__main__":
    print(f"🚀 Starting simple log consumer for topics: {KAFKA_TOPIC}, {KAFKA_RAW_LOGS_TOPIC}")
    print("=" * 60)
    
    try:
        for message in consumer:
            log_entry = message.value
            log_message = log_entry.get("message", "")
            
            # Classify the log using XGBoost
            vectorized_log = vectorizer.transform([log_message])
            prediction_encoded = xgb_model.predict(vectorized_log)[0]
            prediction = label_encoder.inverse_transform([prediction_encoded])[0]
            
            classified_log = {
                **log_entry,
                'classification': prediction,
                'classified_timestamp': time.time(),
                'source_topic': message.topic
            }
            
            # Get AI-powered solutions based on classification
            ai_suggestion = None
            if prediction == 'preventive_action':
                print(f"🧠 Getting AI suggestions for: {log_message[:50]}...")
                suggestions = get_warning_suggestions(log_message)
                if suggestions:
                    classified_log['suggestions'] = suggestions
                    ai_suggestion = suggestions
                    print(f"💡 AI DETAILED SOLUTION:")
                    print("=" * 80)
                    print(suggestions)
                    print("=" * 80)
                    
                    # Send email alert for warnings
                    email_notifier.send_alert(log_entry, prediction, ai_suggestion)
                    
                    # Send Teams notification for warnings
                    teams_notifier.send_teams_alert(log_entry, prediction, ai_suggestion)
                    
            elif prediction == 'incident':
                print(f"🚨 Getting EMERGENCY response for: {log_message[:50]}...")
                solutions = get_incident_solutions(log_message)
                if solutions:
                    classified_log['emergency_response'] = solutions
                    ai_suggestion = solutions
                    print(f"🚑 EMERGENCY RESPONSE PLAN:")
                    print("🔥" * 40)
                    print(solutions)
                    print("🔥" * 40)
                    
                    # Send email alert for incidents
                    email_notifier.send_alert(log_entry, prediction, ai_suggestion)
                    
                    # Send Teams notification for incidents
                    teams_notifier.send_teams_alert(log_entry, prediction, ai_suggestion)
            
            # Send to classified logs topic
            producer.send(KAFKA_CLASSIFIED_LOGS_TOPIC, classified_log)
            
            # Update counters
            if prediction == "incident":
                incident_total += 1
                print(f"🚨 INCIDENT: {log_message[:80]}...")
            elif prediction == "preventive_action":
                warning_total += 1
                print(f"⚠️  WARNING: {log_message[:80]}...")
            else:
                normal_total += 1
                print(f"ℹ️  NORMAL: {log_message[:80]}...")
                
            print(f"   → Classified as: {prediction}")
            print("-" * 60)
            
            # Push metrics every 10 messages
            if (incident_total + warning_total + normal_total) % 10 == 0:
                push_metrics_to_victoria_metrics()
                
    except KeyboardInterrupt:
        print("\n🛑 Consumer stopped by user.")
    except Exception as e:
        print(f"✗ An unexpected error occurred: {e}")
    finally:
        if consumer:
            consumer.close()
        if producer:
            producer.flush()
            producer.close()
        push_metrics_to_victoria_metrics()
        print("✓ Simple log consumer shut down.")
