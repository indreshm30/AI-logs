"""
Test Email Alert System
Send a test log to trigger email alerts
"""

import json
import time
from kafka import KafkaProducer

# Test producer to trigger alerts
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

# Test warning log that should trigger email
warning_log = {
    "timestamp": time.time(),
    "level": "WARNING",
    "message": "High CPU usage detected - system running at 95% capacity",
    "service": "web-server"
}

# Test critical incident log  
incident_log = {
    "timestamp": time.time(),
    "level": "ERROR", 
    "message": "Database connection failed - unable to process user requests",
    "service": "payment-service"
}

print("🧪 Sending test logs to trigger email alerts...")

# Send warning
producer.send('logs', warning_log)
print("⚠️  Sent WARNING log (should trigger preventive action email)")

time.sleep(2)

# Send incident  
producer.send('logs', incident_log)
print("🚨 Sent ERROR log (should trigger incident email)")

producer.flush()
producer.close()

print("""
✅ Test logs sent!

If the consumer is running, you should receive:
1. 📧 Email for WARNING with AI prevention suggestions  
2. 📧 Email for ERROR with emergency response plan

Check meenals250@gmail.com inbox!
""")
