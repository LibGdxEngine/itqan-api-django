#!/bin/bash

# Health check script for production monitoring
# Usage: ./scripts/health-check.sh

set -e

echo "🔍 Running production health checks..."

# Check if containers are running
echo "📊 Checking container status..."
docker-compose -f docker-compose.prod.yml ps

# Check database connection
echo "🗄️ Testing database connection..."
docker-compose -f docker-compose.prod.yml exec web python manage.py check --database default

# Check Redis connection
echo "🔴 Testing Redis connection..."
docker-compose -f docker-compose.prod.yml exec web python -c "
import redis
r = redis.from_url('redis://redis:6379/1')
r.ping()
print('Redis connection successful')
"

# Check static files
echo "📁 Checking static files..."
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --dry-run --noinput

# Check SSL certificate (if exists)
if [ -f "nginx/ssl/cert.pem" ]; then
    echo "🔐 Checking SSL certificate..."
    openssl x509 -in nginx/ssl/cert.pem -text -noout | grep "Not After"
else
    echo "⚠️ SSL certificate not found - HTTPS will not work"
fi

# Check disk space
echo "💾 Checking disk space..."
df -h

# Check memory usage
echo "🧠 Checking memory usage..."
free -h

# Check logs for errors
echo "📝 Checking recent errors..."
docker-compose -f docker-compose.prod.yml logs --tail=50 web | grep -i error || echo "No recent errors found"

echo "✅ Health check completed!"
