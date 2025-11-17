# Installation Guide

Complete installation guide for AI Marketing Suite.

## Prerequisites

### Required
- **Docker** (20.10+) and **Docker Compose** (2.0+)
- **16GB+ RAM** (for LLM models)
- **50GB+ disk space** (for models and data)
- **Linux, macOS, or Windows** with WSL2

### Optional
- **NVIDIA GPU** with CUDA support (for faster AI processing)
- **SMTP Email Server** credentials
- **Social Media API** credentials

## Quick Start

### 1. Clone Repository

```bash
git clone <repository-url>
cd AI-AUTOMATED-MARKETING-VIDEO-GENERATION-MASS-PROMOTION-SUITE-100-FREE-LLMs-
```

### 2. Run Installation Script

```bash
chmod +x scripts/setup/install.sh
./scripts/setup/install.sh
```

This will:
- Check Docker installation
- Create `.env` configuration file
- Set up directory structure
- Build Docker containers
- Start all services

### 3. Download LLM Models

```bash
chmod +x scripts/setup/download-models.sh
./scripts/setup/download-models.sh
```

Follow the instructions to download models from HuggingFace.

**Recommended Models:**
- **Mixtral 8x7B** (Best quality, 26GB)
- **Mistral 7B** (Good balance, 4.1GB)
- **LLaMA 2 7B** (Lightweight, 3.8GB)

### 4. Access Services

- **Dashboard**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001

## Manual Installation

### 1. Install Dependencies

#### Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

#### Frontend Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment

Create `.env` file:

```bash
# Database
DATABASE_URL=postgresql://marketing_user:password@localhost:5432/marketing_suite

# Redis
REDIS_URL=redis://localhost:6379/0

# MinIO
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123

# LLM
LLM_MODEL_PATH=./storage/models
LLM_DEFAULT_MODEL=mixtral-8x7b

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Security
SECRET_KEY=your-secret-key-here
```

### 3. Set Up Database

```bash
# Start PostgreSQL
docker run -d \
  --name marketing_postgres \
  -e POSTGRES_DB=marketing_suite \
  -e POSTGRES_USER=marketing_user \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  postgres:15-alpine

# Run migrations
cd backend
alembic upgrade head
```

### 4. Start Services

#### Start Backend

```bash
cd backend
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Start Celery Worker

```bash
cd backend
celery -A backend.workers.celery_app worker --loglevel=info
```

#### Start Celery Beat

```bash
cd backend
celery -A backend.workers.celery_app beat --loglevel=info
```

#### Start Frontend

```bash
cd frontend
npm run dev
```

## LLM Model Setup

### Download with HuggingFace CLI

```bash
pip install huggingface-hub

# Mixtral 8x7B
huggingface-cli download TheBloke/Mixtral-8x7B-Instruct-v0.1-GGUF \
  mixtral-8x7b-instruct-v0.1.Q4_K_M.gguf \
  --local-dir ./storage/models

# Mistral 7B
huggingface-cli download TheBloke/Mistral-7B-Instruct-v0.2-GGUF \
  mistral-7b-instruct-v0.2.Q4_K_M.gguf \
  --local-dir ./storage/models

# LLaMA 2 7B
huggingface-cli download TheBloke/Llama-2-7B-Chat-GGUF \
  llama-2-7b-chat.Q4_K_M.gguf \
  --local-dir ./storage/models
```

### GPU Support (NVIDIA)

For GPU acceleration with CUDA:

```bash
# Install CUDA-enabled llama-cpp-python
CMAKE_ARGS="-DLLAMA_CUBLAS=on" pip install llama-cpp-python

# Update docker-compose.yml to enable GPU
# Already configured in the provided docker-compose.yml
```

## Email Configuration

### Gmail Setup

1. Enable 2-Factor Authentication
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Add to `.env`:

```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

### Other SMTP Providers

- **SendGrid**: smtp.sendgrid.net:587
- **Mailgun**: smtp.mailgun.org:587
- **AWS SES**: email-smtp.{region}.amazonaws.com:587

## Social Media API Setup

### Twitter/X

1. Apply for Developer Account: https://developer.twitter.com
2. Create App and get API keys
3. Add to `.env`:

```bash
TWITTER_API_KEY=your-api-key
TWITTER_API_SECRET=your-api-secret
```

### Facebook/Instagram

1. Create App: https://developers.facebook.com
2. Get Access Token
3. Add to `.env`:

```bash
FACEBOOK_APP_ID=your-app-id
FACEBOOK_APP_SECRET=your-app-secret
```

### LinkedIn

1. Create App: https://www.linkedin.com/developers
2. Get OAuth credentials
3. Add to `.env`:

```bash
LINKEDIN_CLIENT_ID=your-client-id
LINKEDIN_CLIENT_SECRET=your-client-secret
```

## Troubleshooting

### Out of Memory

If LLM models cause out-of-memory errors:

1. Use smaller models (Mistral 7B or LLaMA 2 7B)
2. Reduce `n_ctx` in LLM configuration
3. Increase Docker memory limit

### Port Already in Use

Change ports in `docker-compose.yml`:

```yaml
ports:
  - "8001:8000"  # Backend
  - "3001:3000"  # Frontend
```

### Database Connection Failed

1. Ensure PostgreSQL is running: `docker ps`
2. Check DATABASE_URL in `.env`
3. Test connection: `psql -h localhost -U marketing_user -d marketing_suite`

## Verification

Test the installation:

```bash
# Check backend health
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000

# Test content generation
curl -X POST http://localhost:8000/api/content/generate \
  -H "Content-Type: application/json" \
  -d '{
    "product_info": "Eco-friendly water bottle",
    "content_type": "social_post",
    "tone": "casual"
  }'
```

## Next Steps

1. [LLM Setup Guide](../guides/llm-setup.md)
2. [Email Marketing Guide](../guides/email-marketing.md)
3. [SEO & Backlinks Guide](../guides/seo-guide.md)
4. [API Documentation](../api/README.md)

## Support

For issues:
- Check [Troubleshooting](../guides/troubleshooting.md)
- Open GitHub Issue
- Read [FAQ](../guides/faq.md)
