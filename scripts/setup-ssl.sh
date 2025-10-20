#!/bin/bash

# SSL Certificate setup script
# This script helps you set up SSL certificates for your domain

set -e

DOMAIN=${1:-"your-domain.com"}
EMAIL=${2:-"your-email@example.com"}

echo "🔐 Setting up SSL certificates for $DOMAIN..."

# Create SSL directory if it doesn't exist
mkdir -p nginx/ssl

# Check if certbot is installed
if ! command -v certbot &> /dev/null; then
    echo "❌ Certbot is not installed. Installing..."
    
    # Install certbot based on OS
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y certbot
        elif command -v yum &> /dev/null; then
            sudo yum install -y certbot
        else
            echo "❌ Please install certbot manually for your system"
            exit 1
        fi
    else
        echo "❌ Please install certbot manually for your system"
        exit 1
    fi
fi

# Generate SSL certificate
echo "📜 Generating SSL certificate..."
sudo certbot certonly --standalone -d $DOMAIN -d www.$DOMAIN --email $EMAIL --agree-tos --non-interactive

# Copy certificates to nginx directory
echo "📋 Copying certificates..."
sudo cp /etc/letsencrypt/live/$DOMAIN/fullchain.pem nginx/ssl/cert.pem
sudo cp /etc/letsencrypt/live/$DOMAIN/privkey.pem nginx/ssl/key.pem

# Set proper permissions
sudo chown $USER:$USER nginx/ssl/cert.pem nginx/ssl/key.pem
chmod 644 nginx/ssl/cert.pem
chmod 600 nginx/ssl/key.pem

echo "✅ SSL certificates have been set up successfully!"
echo "📝 Don't forget to update your nginx configuration with the correct domain name."
echo "🔄 To renew certificates: sudo certbot renew"
