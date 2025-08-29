#!/bin/bash

# Start SentinelLLM Consumer Service
echo "🚀 Starting SentinelLLM Consumer Service..."

# Set script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run: python3 -m venv venv"
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if required files exist
if [ ! -f "simple_consumer.py" ]; then
    echo "❌ simple_consumer.py not found!"
    exit 1
fi

if [ ! -f "xgboost_model.pkl" ] || [ ! -f "vectorizer.pkl" ] || [ ! -f "label_encoder.pkl" ]; then
    echo "❌ Required model files not found! Please ensure all .pkl files are present."
    exit 1
fi

# Check if Docker services are running
echo "🔍 Checking Docker services..."
if ! docker ps | grep -q "llmlogs_kafka_1"; then
    echo "⚠️  Kafka service not running. Starting Docker services..."
    docker-compose up -d zookeeper kafka victoria-metrics grafana
    echo "⏳ Waiting for services to be ready..."
    sleep 15
fi

# Start the consumer with error logging
echo "🚀 Starting AI-powered log consumer..."
python simple_consumer.py 2>&1 | tee consumer.log
