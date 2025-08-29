"""
Gmail SMTP Setup & Testing Utility for SentinelLLM

This is a TESTING utility to verify Gmail SMTP configuration.
The actual email notifications in production are handled by the
EmailNotifier class inside src/core/log_consumer.py

Use this script to:
1. Test your Gmail SMTP credentials
2. Verify email delivery works
3. Debug email configuration issues

The real email integration is built into the main consumer!
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GmailSMTP:
    def __init__(self, sender_email: str, app_password: str):
        self.sender_email = sender_email
        self.app_password = app_password
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        
    def send_test_email(self, recipient_email: str):
        """Send a test email to verify SMTP setup"""
        
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = "🚀 SentinelLLM SMTP Test - Email Alert System"
        message["From"] = self.sender_email
        message["To"] = recipient_email
        
        # HTML content
        html_content = f"""
        <html>
        <body>
            <h2>🔥 SentinelLLM Alert System Test</h2>
            <p><strong>Test Status:</strong> ✅ SUCCESS</p>
            <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>From:</strong> {self.sender_email}</p>
            <p><strong>To:</strong> {recipient_email}</p>
            
            <hr>
            <h3>📊 Sample Alert Data:</h3>
            <ul>
                <li><span style="color: red;">🚨 Critical Incidents:</span> 12</li>
                <li><span style="color: orange;">⚠️ Warnings:</span> 8</li>
                <li><span style="color: green;">ℹ️ Normal Logs:</span> 156</li>
            </ul>
            
            <h3>🤖 AI Suggestion Sample:</h3>
            <blockquote style="background: #f0f0f0; padding: 10px; border-left: 4px solid #007ACC;">
                <strong>Issue:</strong> Database connection failed<br>
                <strong>Recommended Action:</strong> 
                <ol>
                    <li>Check database server status</li>
                    <li>Verify connection string</li>
                    <li>Restart database service if needed</li>
                </ol>
            </blockquote>
            
            <hr>
            <p><em>This is a test email from SentinelLLM Alert System</em></p>
            <p><strong>System Status:</strong> 🟢 All systems operational</p>
        </body>
        </html>
        """
        
        # Plain text version
        text_content = f"""
        SentinelLLM Alert System Test
        =============================
        
        Test Status: SUCCESS
        Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        From: {self.sender_email}
        To: {recipient_email}
        
        Sample Alert Data:
        - Critical Incidents: 12
        - Warnings: 8  
        - Normal Logs: 156
        
        AI Suggestion Sample:
        Issue: Database connection failed
        Recommended Action:
        1. Check database server status
        2. Verify connection string  
        3. Restart database service if needed
        
        This is a test email from SentinelLLM Alert System
        System Status: All systems operational
        """
        
        # Attach parts
        text_part = MIMEText(text_content, "plain")
        html_part = MIMEText(html_content, "html")
        message.attach(text_part)
        message.attach(html_part)
        
        try:
            # Create secure connection and send
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.sender_email, self.app_password)
                server.sendmail(self.sender_email, recipient_email, message.as_string())
                
            print(f"✅ Test email sent successfully!")
            print(f"📧 From: {self.sender_email}")
            print(f"📧 To: {recipient_email}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False

    def send_incident_alert(self, incident_data: dict, recipient_email: str):
        """Send real incident alert"""
        
        severity_emojis = {
            'normal': 'ℹ️',
            'preventive_action': '⚠️',
            'incident': '🚨'
        }
        
        severity = incident_data.get('classification', 'normal')
        emoji = severity_emojis.get(severity, '📝')
        
        message = MIMEMultipart("alternative")
        message["Subject"] = f"{emoji} SentinelLLM Alert: {severity.upper()}"
        message["From"] = self.sender_email
        message["To"] = recipient_email
        
        html_content = f"""
        <html>
        <body>
            <h2>{emoji} SentinelLLM Alert</h2>
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <tr><td><strong>Severity:</strong></td><td>{severity.upper()}</td></tr>
                <tr><td><strong>Timestamp:</strong></td><td>{incident_data.get('timestamp', 'N/A')}</td></tr>
                <tr><td><strong>Service:</strong></td><td>{incident_data.get('service', 'N/A')}</td></tr>
                <tr><td><strong>Log Level:</strong></td><td>{incident_data.get('level', 'N/A')}</td></tr>
            </table>
            
            <h3>📝 Log Message:</h3>
            <p style="background: #f8f8f8; padding: 10px; border-radius: 5px;">
                {incident_data.get('message', 'N/A')}
            </p>
            
            {f'''
            <h3>🤖 AI Recommendation:</h3>
            <div style="background: #e7f3ff; padding: 15px; border-left: 4px solid #007ACC;">
                {incident_data.get('ai_suggestion', 'No AI suggestion available').replace(chr(10), '<br>')}
            </div>
            ''' if incident_data.get('ai_suggestion') else ''}
            
            <hr>
            <p><em>Automated alert from SentinelLLM System</em></p>
        </body>
        </html>
        """
        
        text_content = f"""
        SentinelLLM Alert: {severity.upper()}
        ====================================
        
        Severity: {severity.upper()}
        Timestamp: {incident_data.get('timestamp', 'N/A')}
        Service: {incident_data.get('service', 'N/A')}
        Log Level: {incident_data.get('level', 'N/A')}
        
        Log Message:
        {incident_data.get('message', 'N/A')}
        
        {f"AI Recommendation:\\n{incident_data.get('ai_suggestion', 'No AI suggestion available')}" if incident_data.get('ai_suggestion') else ''}
        
        ---
        Automated alert from SentinelLLM System
        """
        
        text_part = MIMEText(text_content, "plain")
        html_part = MIMEText(html_content, "html")
        message.attach(text_part) 
        message.attach(html_part)
        
        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.sender_email, self.app_password)
                server.sendmail(self.sender_email, recipient_email, message.as_string())
                
            print(f"✅ Alert sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send alert: {e}")
            return False

# Test the SMTP setup
if __name__ == "__main__":
    print("🔧 Gmail SMTP Setup Test")
    print("=" * 50)
    
    # Load credentials from .env file
    sender_email = os.getenv("SMTP_USERNAME", "e49indresh@gmail.com")
    app_password = os.getenv("SMTP_PASSWORD", "")
    recipient_email = os.getenv("EMAIL_RECIPIENTS", "meenals250@gmail.com").split(",")[0]
    
    print(f"📧 Sender: {sender_email}")
    print(f"� Recipient: {recipient_email}")
    
    if not app_password or app_password == "your-gmail-app-password-here":
        print("❌ Please set your Gmail App Password in .env file!")
        print("📝 Update SMTP_PASSWORD in .env with your 16-character app password")
        exit(1)
    
    # Initialize SMTP client
    gmail = GmailSMTP(sender_email, app_password)
    
    # Send test email
    print(f"📤 Sending test email from {sender_email} to {recipient_email}...")
    success = gmail.send_test_email(recipient_email)
    
    if success:
        print("\n✅ SMTP Setup Complete!")
        print("🎉 Check your inbox at meenals250@gmail.com")
        
        # Test incident alert
        print("\n🚨 Testing incident alert...")
        sample_incident = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'level': 'ERROR',
            'message': 'Database connection failed - unable to process user requests',
            'service': 'payment-service',
            'classification': 'incident',
            'ai_suggestion': '''IMMEDIATE ACTIONS:
1. Check database server status: systemctl status postgresql
2. Verify network connectivity: ping database-server
3. Check connection pool: show processlist in database
4. Restart service if needed: systemctl restart payment-service

ESCALATION:
- If issue persists > 5 minutes, notify on-call engineer
- If affects > 100 users, escalate to management'''
        }
        
        gmail.send_incident_alert(sample_incident, recipient_email)
        
    else:
        print("\n❌ SMTP Setup Failed!")
        print("🔍 Check your app password and network connection")
