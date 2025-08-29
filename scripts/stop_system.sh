#!/bin/bash

echo "🛑 Stopping SentinelLLM System..."

# Stop all services
docker-compose down

# Optional: Remove volumes (uncomment if you want to reset data)
# docker-compose down -v
# docker volume prune -f

echo "✅ SentinelLLM System Stopped Successfully!"
echo ""
echo "📝 Note: Data volumes are preserved. Use 'docker-compose down -v' to remove all data."
