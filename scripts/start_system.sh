#!/bin/bash

echo "🚀 Starting SentinelLLM System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if .env file exists
if [ ! -f "config/.env" ]; then
    echo "❌ Configuration file config/.env not found!"
    echo "📝 Please copy config/.env.example to config/.env and configure your settings."
    exit 1
fi

# Create necessary directories
mkdir -p data/models

# Pull latest images and start services
echo "📦 Building and starting all services..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service status
echo "🔍 Checking service status..."
docker-compose ps

echo ""
echo "✅ SentinelLLM System Started Successfully!"
echo ""
echo "🌐 Access Points:"
echo "   • Grafana Dashboard: http://localhost:3000 (admin/admin)"
echo "   • VictoriaMetrics: http://localhost:8428"
echo ""
echo "📊 Monitor Services:"
echo "   • View all logs: docker-compose logs -f"
echo "   • View consumer logs: docker-compose logs -f log-consumer"
echo "   • View producer logs: docker-compose logs -f log-producer"
echo ""
echo "🛑 To stop the system: docker-compose down"
