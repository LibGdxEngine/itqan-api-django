#!/bin/bash

# Production deployment script for Itqan API
# Usage: ./deploy.sh [environment]

set -e

ENVIRONMENT=${1:-production}
PROJECT_NAME="itqan-api"

echo "🚀 Deploying Itqan API to $ENVIRONMENT environment..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please copy env.example to .env and configure your environment variables."
    exit 1
fi

# Load environment variables
source .env

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p nginx/ssl
mkdir -p staticfiles
mkdir -p media

# Stop existing containers
echo "🛑 Stopping existing containers..."
docker-compose -f docker-compose.prod.yml down || true

# Build and start services
echo "🔨 Building and starting services..."
docker-compose -f docker-compose.prod.yml up --build -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Run database migrations
echo "🗄️ Running database migrations..."
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Collect static files
echo "📦 Collecting static files..."
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput

# Create superuser (optional - uncomment if needed)
# echo "👤 Creating superuser..."
# docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser

# Show running containers
echo "✅ Deployment completed!"
echo "📊 Running containers:"
docker-compose -f docker-compose.prod.yml ps

echo ""
echo "🌐 Your application should be available at:"
echo "   - HTTP: http://your-domain.com"
echo "   - HTTPS: https://your-domain.com (if SSL is configured)"
echo ""
echo "📝 To view logs: docker-compose -f docker-compose.prod.yml logs -f"
echo "🛑 To stop: docker-compose -f docker-compose.prod.yml down"
