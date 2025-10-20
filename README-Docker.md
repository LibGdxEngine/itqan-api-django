# Itqan API - Docker Deployment Guide

This guide will help you deploy the Itqan API using Docker and nginx for production on a VPS.

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed on your VPS
- Domain name pointing to your VPS
- Basic knowledge of Linux commands

### 1. Clone and Setup

```bash
# Clone your repository
git clone <your-repo-url>
cd itqan-api

# Copy environment file
cp env.example .env

# Edit environment variables
nano .env
```

### 2. Configure Environment Variables

Edit the `.env` file with your production settings:

```bash
# Django Settings
DJANGO_SECRET_KEY=your-very-secure-secret-key-here
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# Database Settings
POSTGRES_DB=itqan_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-very-secure-password-here
```

### 3. Setup SSL Certificates (Optional but Recommended)

```bash
# Make the script executable
chmod +x scripts/setup-ssl.sh

# Run SSL setup (replace with your domain and email)
./scripts/setup-ssl.sh your-domain.com your-email@example.com
```

### 4. Deploy to Production

```bash
# Make deploy script executable
chmod +x deploy.sh

# Deploy to production
./deploy.sh production
```

## 🔧 Configuration

### Nginx Configuration

The nginx configuration supports multiple sites. To add a new site:

1. Copy `nginx/conf.d/itqan-api.conf` to a new file (e.g., `nginx/conf.d/another-site.conf`)
2. Update the server name and SSL certificate paths
3. Restart nginx: `docker-compose -f docker-compose.prod.yml restart nginx`

### SSL Certificates

For production, you should use SSL certificates. The setup script uses Let's Encrypt:

```bash
# Setup SSL for your domain
./scripts/setup-ssl.sh your-domain.com your-email@example.com
```

### Database Backups

Set up automated backups:

```bash
# Create a backup
./scripts/backup.sh

# Add to crontab for automated backups (daily at 2 AM)
echo "0 2 * * * /path/to/your/project/scripts/backup.sh" | crontab -
```

## 🐳 Docker Commands

### Development

```bash
# Start development environment
docker-compose up --build

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser
```

### Production

```bash
# Start production environment
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Stop services
docker-compose -f docker-compose.prod.yml down

# Update and restart
docker-compose -f docker-compose.prod.yml up --build -d
```

## 📊 Monitoring

### View Logs

```bash
# All services
docker-compose -f docker-compose.prod.yml logs -f

# Specific service
docker-compose -f docker-compose.prod.yml logs -f web
docker-compose -f docker-compose.prod.yml logs -f nginx
```

### Health Checks

```bash
# Check if services are running
docker-compose -f docker-compose.prod.yml ps

# Test API endpoint
curl http://your-domain.com/api/
```

## 🔒 Security Considerations

1. **Change default passwords** in the `.env` file
2. **Use strong secret keys** for Django
3. **Enable SSL** for production
4. **Regular backups** of your database
5. **Keep Docker images updated**
6. **Monitor logs** for suspicious activity

## 🛠️ Troubleshooting

### Common Issues

1. **Port already in use**: Check if port 80/443 is already used by another service
2. **Database connection issues**: Verify database credentials in `.env`
3. **SSL certificate issues**: Ensure domain points to your VPS and ports 80/443 are open
4. **Permission issues**: Check file permissions for SSL certificates

### Useful Commands

```bash
# Check container status
docker ps

# View container logs
docker logs <container-name>

# Access container shell
docker-compose -f docker-compose.prod.yml exec web bash

# Restart specific service
docker-compose -f docker-compose.prod.yml restart web
```

## 📈 Scaling

For high-traffic scenarios, consider:

1. **Load balancing** with multiple web containers
2. **Database optimization** with read replicas
3. **Caching** with Redis
4. **CDN** for static files
5. **Monitoring** with tools like Prometheus/Grafana

## 🔄 Updates

To update your application:

```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose -f docker-compose.prod.yml up --build -d

# Run migrations if needed
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate
```

## 📞 Support

If you encounter issues:

1. Check the logs: `docker-compose -f docker-compose.prod.yml logs`
2. Verify your `.env` configuration
3. Ensure all required ports are open
4. Check domain DNS settings

For additional help, refer to the Django and Docker documentation.
