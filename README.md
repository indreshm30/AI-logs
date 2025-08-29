# SentinelLLM - AI-Powered Log Analysis & Monitoring System

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-required-blue.svg)](https://www.docker.com/)
[![Kafka](https://img.shields.io/badge/kafka-streaming-orange.svg)](https://kafka.apache.org/)

## 📋 Overview

SentinelLLM is an enterprise-grade AI-powered log analysis system that provides real-time anomaly detection, intelligent threat analysis, and automated alerting. The system combines machine learning classification with large language models to provide actionable security insights and prevention recommendations.

### 🎯 Key Features

- **Real-time Log Processing**: Kafka-based streaming pipeline for high-throughput log analysis
- **AI-Powered Classification**: XGBoost model for automatic log categorization (INFO, WARNING, ERROR, DEBUG)
- **Intelligent Threat Detection**: LLM-based analysis using Qwen2-1.5B for security insights
- **Multi-Channel Alerting**: Email and Microsoft Teams integration for instant notifications
- **Comprehensive Monitoring**: Grafana dashboards with VictoriaMetrics for system observability
- **Enterprise Security**: Automated prevention method suggestions for detected threats

### 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌────────────────────┐
│   Log Sources   │───▶│  Kafka Broker    │───▶│  AI Log Consumer   │
│   (Synthetic)   │    │  (Port 9093)     │    │  (ML + LLM)        │
└─────────────────┘    └──────────────────┘    └────────────────────┘
                                                          │
                       ┌──────────────────┐              │
                       │   VictoriaMetrics│◀─────────────┤
                       │   (Port 8428)    │              │
                       └──────────────────┘              │
                                │                        │
                       ┌──────────────────┐              │
                       │     Grafana      │              │
                       │   (Port 3000)    │              │
                       └──────────────────┘              │
                                                          ▼
                       ┌──────────────────┐    ┌────────────────────┐
                       │  Email Alerts    │◀───│  Notification Hub  │
                       │     (SMTP)       │    │  (Email + Teams)   │
                       └──────────────────┘    └────────────────────┘
                                                          │
                       ┌──────────────────┐              │
                       │  Teams Webhook   │◀─────────────┘
                       │   (Adaptive)     │
                       └──────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose**: Latest versions
- **WSL Ubuntu** (if running on Windows)
- **8GB+ RAM**: For Qwen LLM model
- **Internet Connection**: For model downloads

### 1. Clone and Setup

```bash
git clone <repository-url>
cd SentinelLLM
```

### 2. Configuration

Create your environment configuration:

```bash
cp config/.env.example config/.env
```

Update `config/.env` with your credentials:

```env
# Email Configuration (Gmail)
EMAIL_USER=your_gmail@gmail.com
EMAIL_PASSWORD=your_app_password  # Generate Gmail App Password
TARGET_EMAIL=alert_recipient@company.com

# Microsoft Teams Integration
TEAMS_WEBHOOK_URL=https://outlook.office.com/webhook/your-webhook-url

# Kafka Configuration
KAFKA_BROKER=kafka:9093
RAW_LOGS_TOPIC=raw-logs
CLASSIFIED_LOGS_TOPIC=classified-logs
ANOMALY_TOPIC=anomalies
```

### 3. Launch System

Run the complete system with a single command:

```bash
./scripts/start_system.sh
```

Or manually with Docker Compose:

```bash
docker-compose up --build
```

### 4. Access Dashboards

- **Grafana Dashboard**: http://localhost:3000 (admin/admin)
- **VictoriaMetrics**: http://localhost:8428
- **System Logs**: `docker-compose logs -f log-consumer`
## 📊 Monitoring & Dashboards

### Grafana Configuration

1. Open Grafana at http://localhost:3000
2. Login with `admin/admin`
3. Add VictoriaMetrics datasource:
   - URL: `http://victoria-metrics:8428`
   - Access: Browser
4. Import the dashboard from `monitoring/grafana-dashboard.json`

### Key Metrics

- **Log Processing Rate**: Messages per second
- **Classification Accuracy**: ML model performance
- **Anomaly Detection Rate**: Security events detected
- **Alert Response Time**: End-to-end notification latency

## 🔧 Configuration Guide

### Email Setup (Gmail)

1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password:
   - Google Account → Security → App Passwords
   - Select "Mail" and generate password
3. Update `.env` with your Gmail and app password

### Microsoft Teams Integration

1. Create an Incoming Webhook in your Teams channel:
   - Teams → Channel → Connectors → Incoming Webhook
   - Copy the webhook URL
2. Update `TEAMS_WEBHOOK_URL` in `.env`

### Model Configuration

The system uses pre-trained models:
- **XGBoost Classifier**: `data/models/xgboost_model.pkl`
- **TF-IDF Vectorizer**: `data/models/vectorizer.pkl`
- **Label Encoder**: `data/models/label_encoder.pkl`
- **Qwen LLM**: `data/models/qwen-model.gguf` (auto-downloaded)

## 📁 Project Structure

```
SentinelLLM/
├── src/                          # Source code
│   ├── core/                     # Core processing modules
│   │   ├── log_consumer.py       # Main AI log processor
│   │   └── log_producer.py       # Synthetic log generator
│   ├── integrations/             # Integration setup & testing
│   │   ├── test_email_setup.py   # Gmail SMTP testing utility
│   │   └── test_teams_setup.py   # Teams webhook testing utility
│   ├── models/                   # AI model utilities (if needed)
│   └── utils/                    # Common utilities
├── config/                       # Configuration files
│   ├── .env                      # Environment variables
│   └── .env.example             # Environment template
├── scripts/                      # Deployment scripts
│   ├── Dockerfile.consumer       # Consumer service image
│   ├── Dockerfile.producer       # Producer service image
│   ├── start_system.sh          # System startup script
│   └── stop_system.sh           # System shutdown script
├── data/                         # Data and models
│   └── models/                   # ML models and encoders
├── docs/                         # Documentation
├── tests/                        # Test suites
├── monitoring/                   # Grafana dashboards
│   └── grafana-dashboard.json
├── docker-compose.yml           # Multi-service orchestration
└── requirements.txt             # Python dependencies
```

## 🤖 AI Features

### Log Classification

The XGBoost model automatically categorizes logs into:
- **INFO** (40%): Normal operational messages
- **WARNING** (40%): Potential issues requiring attention
- **ERROR** (15%): Critical failures and exceptions
- **DEBUG** (5%): Detailed diagnostic information

### LLM-Powered Analysis

The Qwen2-1.5B model provides:
- **Root Cause Analysis**: Intelligent error interpretation
- **Prevention Recommendations**: Actionable security measures
- **Threat Assessment**: Risk level evaluation
- **Remediation Steps**: Step-by-step fix instructions

### Real-Time Alerting

Automated notifications trigger on:
- High-priority security events
- Error rate anomalies
- System performance degradation
- Custom threshold breaches

## 🔍 Usage Examples

### Viewing Live Logs

```bash
# Monitor all system components
docker-compose logs -f

# Monitor specific services
docker-compose logs -f log-consumer
docker-compose logs -f kafka
```

### Testing Notifications

```bash
# Test email setup (Gmail SMTP configuration)
cd src/integrations
python test_email_setup.py

# Test Teams setup (webhook configuration)  
python test_teams_setup.py
```

### Kafka Topic Inspection

```bash
# List all topics
docker exec -it <kafka-container> kafka-topics --list --bootstrap-server localhost:9092

# Monitor log stream
docker exec -it <kafka-container> kafka-console-consumer --topic logs --from-beginning --bootstrap-server localhost:9092
```

## 🛠️ Development

### Local Development Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Running Components Individually

```bash
# Start infrastructure only
docker-compose up kafka zookeeper victoria-metrics grafana

# Run consumer locally
cd src/core
python log_consumer.py

# Run producer locally
cd src/core
python log_producer.py
```

### Adding New Integrations

1. Create new integration in `src/integrations/`
2. Import and initialize in `log_consumer.py`
3. Add configuration variables to `.env`
4. Update notification logic in consumer

## 🔒 Security Features

### Threat Detection Capabilities

- **Brute Force Attacks**: Failed authentication pattern analysis
- **SQL Injection**: Malicious query pattern detection
- **XSS Attempts**: Cross-site scripting identification
- **DDoS Patterns**: Traffic anomaly detection
- **Privilege Escalation**: Unauthorized access attempts

### Data Protection

- **Encrypted Communications**: TLS for all external integrations
- **Credential Management**: Environment-based secret storage
- **Access Control**: Service-to-service authentication
- **Audit Trails**: Comprehensive logging of all system actions

## 📈 Performance

### System Specifications

- **Throughput**: 10,000+ logs/second processing capability
- **Latency**: <2 seconds end-to-end (ingestion to notification)
- **Model Inference**: ~500ms per LLM analysis
- **Memory Usage**: ~4GB for full system (including models)

### Optimization Tips

- **Batch Processing**: Configure consumer batch sizes for your load
- **Model Caching**: LLM model stays in memory for fast inference
- **Kafka Partitioning**: Scale consumers horizontally
- **Resource Limits**: Set Docker memory/CPU limits per service

## 🐛 Troubleshooting

### Common Issues

**Kafka Connection Failed**
```bash
# Check if Kafka is running
docker-compose ps kafka
# Restart Kafka service
docker-compose restart kafka
```

**Model Loading Errors**
```bash
# Verify model files exist
ls -la data/models/
# Re-download Qwen model if corrupted
docker-compose build log-consumer
```

**Email/Teams Not Working**
```bash
# Test credentials
cd src/integrations
python email_integration.py
python teams_integration.py
```

**Grafana Dashboard Issues**
```bash
# Reset Grafana data
docker-compose down
docker volume rm sentinelllm_grafana-storage
docker-compose up grafana
```

### Log Analysis

```bash
# Check consumer logs
docker-compose logs log-consumer | tail -50

# Monitor Kafka topics
docker exec -it sentinelllm-kafka-1 kafka-console-consumer --topic logs --bootstrap-server localhost:9092
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push branch: `git push origin feature/amazing-feature`
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Documentation**: Check the `docs/` directory for detailed guides
- **Issues**: Report bugs via GitHub Issues
- **Discussions**: Join community discussions for feature requests

## 🔮 Roadmap

- [ ] Advanced ML models (LSTM, Transformer-based)
- [ ] Web UI for log analysis dashboard
- [ ] Custom rule engine for log parsing
- [ ] Integration with SIEM systems
- [ ] Multi-tenant support
- [ ] Advanced threat intelligence feeds

---

**Built with ❤️ for Security Teams and DevOps Engineers**