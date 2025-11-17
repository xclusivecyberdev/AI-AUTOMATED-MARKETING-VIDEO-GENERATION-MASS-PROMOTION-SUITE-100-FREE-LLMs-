#!/bin/bash

# AI Marketing Suite Installation Script

set -e

echo "🚀 AI Marketing Suite - Installation Script"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cat > .env << EOL
# Database
DATABASE_URL=postgresql://marketing_user:marketing_pass_change_in_production@postgres:5432/marketing_suite

# Redis
REDIS_URL=redis://redis:6379/0

# MinIO
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123

# LLM Models
LLM_MODEL_PATH=/models
LLM_DEFAULT_MODEL=mixtral-8x7b

# Email (configure with your SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com

# Security
SECRET_KEY=$(openssl rand -hex 32)

# Environment
ENVIRONMENT=production
DEBUG=False
EOL
    echo "✅ .env file created"
    echo "⚠️  Please edit .env file with your configuration"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "📦 Creating necessary directories..."
mkdir -p storage/models
mkdir -p storage/videos
mkdir -p storage/images
mkdir -p storage/templates
echo "✅ Directories created"

echo ""
echo "🐳 Building Docker containers..."
docker-compose build

echo ""
echo "🎯 Starting services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

echo ""
echo "✅ Installation complete!"
echo ""
echo "📊 Access the dashboard at: http://localhost:3000"
echo "🔌 API documentation at: http://localhost:8000/docs"
echo ""
echo "🔧 Next steps:"
echo "1. Download LLM models (see docs/guides/llm-setup.md)"
echo "2. Configure SMTP settings in .env"
echo "3. Set up social media API credentials"
echo ""
echo "📚 Full documentation: docs/installation/README.md"
echo ""
echo "To stop services: docker-compose down"
echo "To view logs: docker-compose logs -f"
echo ""
