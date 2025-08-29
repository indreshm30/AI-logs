"""
Microsoft Teams Setup & Testing Utility for SentinelLLM

This is a TESTING utility to verify Teams webhook configuration.
The actual Teams notifications in production are handled by the
TeamsNotifier class inside src/core/log_consumer.py

Use this script to:
1. Test your Teams webhook URL
2. Verify Teams notifications work  
3. Debug Teams configuration issues
4. Set up your Teams incoming webhook

The real Teams integration is built into the main consumer!
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_teams_webhook(webhook_url: str):
    """Test Teams webhook with a sample alert"""
    
    if not webhook_url or webhook_url == "https://yourcompany.webhook.office.com/webhookb2/your-webhook-id":
        print("❌ Please set up Teams webhook first!")
        print("""
📝 How to set up Teams Webhook:
=============================

1. Go to your Teams channel
2. Click on '...' (More options)
3. Select 'Connectors'
4. Find 'Incoming Webhook' and click 'Configure'
5. Give it a name: 'SentinelLLM Alerts'
6. Optionally upload an icon
7. Click 'Create'
8. Copy the webhook URL
9. Update .env file: TEAMS_WEBHOOK_URL=your-webhook-url

Then run this script again to test!
        """)
        return False
    
    # Test payload
    test_payload = {
        "@type": "MessageCard",
        "@context": "http://schema.org/extensions",
        "themeColor": "0078D4",
        "summary": "🚀 SentinelLLM Teams Integration Test",
        "sections": [
            {
                "activityTitle": "🚀 SentinelLLM Teams Integration Test",
                "activitySubtitle": "Testing Teams notification system",
                "activityImage": "https://img.icons8.com/color/48/000000/artificial-intelligence.png",
                "facts": [
                    {"name": "Status", "value": "✅ Connection Test"},
                    {"name": "Timestamp", "value": datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')},
                    {"name": "System", "value": "SentinelLLM AI Log Analysis"},
                    {"name": "Integration", "value": "Microsoft Teams"}
                ],
                "markdown": True
            },
            {
                "activityTitle": "📊 Sample Alert Data",
                "text": """
**Sample Metrics:**
- 🚨 Critical Incidents: 3
- ⚠️ Warnings: 7  
- ℹ️ Normal Logs: 156
- 🤖 AI Suggestions Generated: 10
                """
            },
            {
                "activityTitle": "🤖 Sample AI Suggestion",
                "text": """
```
Issue: Database connection timeout
Recommended Actions:
1. Check database server status: systemctl status postgresql
2. Verify connection pool settings
3. Restart application if needed: systemctl restart app-service
4. Monitor connection metrics for 10 minutes
```
                """
            }
        ],
        "potentialAction": [
            {
                "@type": "OpenUri",
                "name": "🔍 View Grafana Dashboard",
                "targets": [{"os": "default", "uri": "http://localhost:3000"}]
            },
            {
                "@type": "OpenUri",
                "name": "📊 Check Metrics",
                "targets": [{"os": "default", "uri": "http://localhost:8428"}]
            },
            {
                "@type": "ActionCard",
                "name": "💬 Quick Actions",
                "inputs": [
                    {
                        "@type": "TextInput",
                        "id": "comment",
                        "title": "Add a comment",
                        "isMultiline": True
                    }
                ],
                "actions": [
                    {
                        "@type": "HttpPOST",
                        "name": "✅ Acknowledge",
                        "target": webhook_url,
                        "body": "{{comment.value}}"
                    }
                ]
            }
        ]
    }
    
    try:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(webhook_url, data=json.dumps(test_payload), headers=headers, timeout=10)
        
        if response.status_code == 200:
            print("✅ Teams webhook test successful!")
            print("🟦 Check your Teams channel for the test message")
            return True
        else:
            print(f"❌ Teams webhook failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error testing Teams webhook: {e}")
        return False
    except Exception as e:
        print(f"❌ Error testing Teams webhook: {e}")
        return False

def create_sample_incident_alert(webhook_url: str):
    """Create a sample incident alert for Teams"""
    
    incident_payload = {
        "@type": "MessageCard",
        "@context": "http://schema.org/extensions",
        "themeColor": "FF0000",  # Red for critical
        "summary": "🚨 Critical Incident Alert",
        "sections": [
            {
                "activityTitle": "🚨 CRITICAL INCIDENT DETECTED",
                "activitySubtitle": "Immediate attention required!",
                "activityImage": "https://img.icons8.com/emoji/48/000000/warning.png",
                "facts": [
                    {"name": "Alert Type", "value": "🚨 Critical Incident"},
                    {"name": "Timestamp", "value": datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')},
                    {"name": "Service", "value": "payment-service"},
                    {"name": "Log Level", "value": "ERROR"},
                    {"name": "Severity", "value": "HIGH"}
                ],
                "markdown": True
            },
            {
                "activityTitle": "📝 Error Message",
                "text": "```\nDatabase connection failed - unable to process payment transactions\nConnectionError: Could not connect to postgresql://db:5432/payments\n```"
            },
            {
                "activityTitle": "🤖 AI Emergency Response Plan",
                "text": """
```
IMMEDIATE ACTIONS:
1. Check database server status: systemctl status postgresql
2. Verify network connectivity: ping database-server
3. Check connection pool: SELECT * FROM pg_stat_activity;
4. Restart payment service: systemctl restart payment-service

ESCALATION:
- If issue persists > 5 minutes, notify oncall engineer
- If affects > 100 transactions, escalate to management
- Document actions taken in incident response channel

MONITORING:
- Watch error rate: payment_errors_total
- Monitor database connections: db_connections_active  
- Track transaction success rate: payment_success_rate
```
                """
            }
        ],
        "potentialAction": [
            {
                "@type": "OpenUri",
                "name": "🚨 Open Incident Dashboard", 
                "targets": [{"os": "default", "uri": "http://localhost:3000/dashboard/incidents"}]
            },
            {
                "@type": "ActionCard",
                "name": "🎯 Incident Response",
                "inputs": [
                    {
                        "@type": "MultichoiceInput",
                        "id": "status",
                        "title": "Update Status",
                        "choices": [
                            {"display": "🔍 Investigating", "value": "investigating"},
                            {"display": "🔧 Fixing", "value": "fixing"},
                            {"display": "✅ Resolved", "value": "resolved"}
                        ]
                    },
                    {
                        "@type": "TextInput", 
                        "id": "update",
                        "title": "Status Update",
                        "isMultiline": True
                    }
                ],
                "actions": [
                    {
                        "@type": "HttpPOST",
                        "name": "📝 Update Incident",
                        "target": webhook_url
                    }
                ]
            }
        ]
    }
    
    try:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(webhook_url, data=json.dumps(incident_payload), headers=headers, timeout=10)
        
        if response.status_code == 200:
            print("🚨 Sample incident alert sent to Teams!")
            return True
        else:
            print(f"❌ Failed to send incident alert: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error sending incident alert: {e}")
        return False

if __name__ == "__main__":
    print("🟦 Microsoft Teams Integration Test")
    print("=" * 50)
    
    # Load from environment or use placeholder
    webhook_url = os.getenv("TEAMS_WEBHOOK_URL", "https://yourcompany.webhook.office.com/webhookb2/your-webhook-id")
    
    if webhook_url and webhook_url != "https://yourcompany.webhook.office.com/webhookb2/your-webhook-id":
        print(f"🔗 Testing webhook: {webhook_url[:50]}...")
        
        # Test basic connectivity
        if test_teams_webhook(webhook_url):
            print("\n🚨 Testing incident alert...")
            create_sample_incident_alert(webhook_url)
            
            print(f"""
✅ Teams Integration Setup Complete!

Your SentinelLLM system will now send alerts to Teams for:
- ⚠️ Warning alerts (preventive actions needed)  
- 🚨 Critical incidents (immediate response required)

Each alert includes:
- 📊 Detailed log information
- 🤖 AI-powered suggestions
- 🎯 Quick action buttons
- 📈 Links to dashboards

Monitor your Teams channel for real-time alerts!
            """)
        else:
            print("\n❌ Teams webhook test failed!")
            print("Please check your webhook URL and try again.")
    else:
        test_teams_webhook(webhook_url)
