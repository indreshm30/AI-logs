#!/bin/bash

echo "🧪 Testing SentinelLLM Configuration..."

# Check if Docker is available
echo "1️⃣ Checking Docker..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi
echo "✅ Docker is available"

# Check if Docker Compose is available
echo "2️⃣ Checking Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose first."
    exit 1
fi
echo "✅ Docker Compose is available"

# Check for configuration file
echo "3️⃣ Checking configuration..."
if [ ! -f "config/.env" ]; then
    echo "⚠️  Configuration file not found. Please copy config/.env.example to config/.env"
    echo "   cp config/.env.example config/.env"
else
    echo "✅ Configuration file exists"
fi

# Check for model files
echo "4️⃣ Checking model files..."
if [ ! -d "data/models" ]; then
    echo "⚠️  Models directory not found. Creating data/models directory..."
    mkdir -p data/models
fi

model_files=("xgboost_model.pkl" "vectorizer.pkl" "label_encoder.pkl")
missing_models=()

for model in "${model_files[@]}"; do
    if [ ! -f "data/models/$model" ]; then
        missing_models+=("$model")
    fi
done

if [ ${#missing_models[@]} -eq 0 ]; then
    echo "✅ All ML model files found"
else
    echo "⚠️  Missing model files: ${missing_models[*]}"
    echo "   Please run the model training script:"
    echo "   cd src/models && python train_model.py"
fi

# Test email configuration (if configured)
echo "5️⃣ Testing integrations..."
if [ -f "config/.env" ] && grep -q "EMAIL_USER=" config/.env; then
    echo "📧 Email configuration detected - you can test with:"
    echo "   cd src/integrations && python email_integration.py"
fi

if [ -f "config/.env" ] && grep -q "TEAMS_WEBHOOK_URL=" config/.env; then
    echo "👥 Teams configuration detected - you can test with:"
    echo "   cd src/integrations && python teams_integration.py"
fi

echo ""
echo "🎯 System Check Complete!"
echo ""
echo "🚀 To start the system: ./scripts/start_system.sh"
echo "🛑 To stop the system: ./scripts/stop_system.sh"
