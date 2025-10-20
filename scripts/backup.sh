#!/bin/bash

# Database backup script
# Usage: ./scripts/backup.sh

set -e

BACKUP_DIR="./backups"
DATE=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="itqan_backup_$DATE.sql"

echo "💾 Creating database backup..."

# Create backup directory
mkdir -p $BACKUP_DIR

# Load environment variables
if [ -f .env ]; then
    source .env
fi

# Create database backup
echo "📦 Backing up database..."
docker-compose -f docker-compose.prod.yml exec -T db pg_dump -U $POSTGRES_USER -d $POSTGRES_DB > $BACKUP_DIR/$BACKUP_FILE

# Compress backup
echo "🗜️ Compressing backup..."
gzip $BACKUP_DIR/$BACKUP_FILE

echo "✅ Backup completed: $BACKUP_DIR/$BACKUP_FILE.gz"

# Optional: Upload to cloud storage (uncomment and configure as needed)
# echo "☁️ Uploading to cloud storage..."
# aws s3 cp $BACKUP_DIR/$BACKUP_FILE.gz s3://your-bucket/backups/

# Clean old backups (keep last 7 days)
echo "🧹 Cleaning old backups..."
find $BACKUP_DIR -name "itqan_backup_*.sql.gz" -mtime +7 -delete

echo "✅ Backup process completed!"
