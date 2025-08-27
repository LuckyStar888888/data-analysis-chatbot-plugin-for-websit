# FastAPI Chatbot with Vertex AI

This is a web-based chatbot application built with FastAPI that integrates with Google Cloud Vertex AI for intelligent responses.

## Features

- **Real-time WebSocket communication** for instant messaging
- **HTTP API fallback** for compatibility
- **Vertex AI integration** for intelligent responses
- **Modern web interface** with typing indicators
- **Session management** for personalized conversations

## Prerequisites

- Python 3.8+
- Google Cloud Project with Vertex AI enabled
- Required environment variables (see Configuration section)

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your environment variables in a `.env` file:
```env
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_CLOUD_STORAGE_BUCKET=your-bucket-name
VERTEX_RESOURCE_ID=your-vertex-agent-resource-id
```

## Running the Application

1. Start the FastAPI server:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

2. Open your browser and navigate to:
```
http://localhost:8000
```

3. Click the chat icon (💬) in the bottom-right corner to start chatting!

## Deployment

### Option 1: Google Cloud Run (Recommended)

1. **Install Google Cloud CLI** and authenticate:
```bash
# Install gcloud CLI
curl https://sdk.cloud.google.com | bash
exec -l $SHELL

# Authenticate with your Google Cloud account
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

2. **Enable required APIs**:
```bash
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

3. **Create a Dockerfile** (create this file in your project root):
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

4. **Deploy to Cloud Run**:
```bash
# Build and deploy
gcloud run deploy chatbot-plugin \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID,GOOGLE_CLOUD_LOCATION=us-central1,GOOGLE_CLOUD_STORAGE_BUCKET=YOUR_BUCKET,VERTEX_RESOURCE_ID=YOUR_VERTEX_RESOURCE_ID"

# Get your deployment URL
gcloud run services describe chatbot-plugin --region us-central1 --format="value(status.url)"
```

### Option 2: Heroku

1. **Install Heroku CLI** and login:
```bash
# Install Heroku CLI
curl https://cli-assets.heroku.com/install.sh | sh

# Login to Heroku
heroku login
```

2. **Create a Procfile** (create this file in your project root):
```
web: uvicorn main:app --host=0.0.0.0 --port=$PORT
```

3. **Create runtime.txt** (create this file in your project root):
```
python-3.9.18
```

4. **Deploy to Heroku**:
```bash
# Create Heroku app
heroku create your-chatbot-app-name

# Set environment variables
heroku config:set GOOGLE_CLOUD_PROJECT=your-project-id
heroku config:set GOOGLE_CLOUD_LOCATION=us-central1
heroku config:set GOOGLE_CLOUD_STORAGE_BUCKET=your-bucket-name
heroku config:set VERTEX_RESOURCE_ID=your-vertex-agent-resource-id

# Deploy
git add .
git commit -m "Deploy to Heroku"
git push heroku main

# Open your app
heroku open
```

### Option 3: DigitalOcean App Platform

1. **Install doctl** (DigitalOcean CLI):
```bash
# Download and install doctl
# Visit: https://docs.digitalocean.com/reference/doctl/how-to/install/

# Authenticate
doctl auth init
```

2. **Create app.yaml** (create this file in your project root):
```yaml
name: chatbot-plugin
services:
- name: web
  source_dir: /
  github:
    repo: your-username/your-repo
    branch: main
  run_command: uvicorn main:app --host 0.0.0.0 --port $PORT
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  envs:
  - key: GOOGLE_CLOUD_PROJECT
    value: your-project-id
  - key: GOOGLE_CLOUD_LOCATION
    value: us-central1
  - key: GOOGLE_CLOUD_STORAGE_BUCKET
    value: your-bucket-name
  - key: VERTEX_RESOURCE_ID
    value: your-vertex-agent-resource-id
```

3. **Deploy**:
```bash
doctl apps create --spec app.yaml
```

### Option 4: AWS Elastic Beanstalk

1. **Install AWS CLI** and configure:
```bash
# Install AWS CLI
pip install awscli

# Configure AWS credentials
aws configure
```

2. **Create requirements.txt** (ensure it includes):
```
fastapi
uvicorn[standard]
google-cloud-aiplatform
python-dotenv
```

3. **Create .ebextensions/python.config** (create this directory and file):
```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: main:app
  aws:elasticbeanstalk:application:environment:
    GOOGLE_CLOUD_PROJECT: your-project-id
    GOOGLE_CLOUD_LOCATION: us-central1
    GOOGLE_CLOUD_STORAGE_BUCKET: your-bucket-name
    VERTEX_RESOURCE_ID: your-vertex-agent-resource-id
```

4. **Deploy**:
```bash
# Install EB CLI
pip install awsebcli

# Initialize EB application
eb init -p python-3.9 chatbot-plugin

# Create environment
eb create chatbot-plugin-env

# Deploy
eb deploy
```

### Option 5: Vercel (Serverless)

1. **Install Vercel CLI**:
```bash
npm i -g vercel
```

2. **Create vercel.json** (create this file in your project root):
```json
{
  "version": 2,
  "builds": [
    {
      "src": "main.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "main.py"
    }
  ],
  "env": {
    "GOOGLE_CLOUD_PROJECT": "your-project-id",
    "GOOGLE_CLOUD_LOCATION": "us-central1",
    "GOOGLE_CLOUD_STORAGE_BUCKET": "your-bucket-name",
    "VERTEX_RESOURCE_ID": "your-vertex-agent-resource-id"
  }
}
```

3. **Deploy**:
```bash
vercel --prod
```

## Environment Variables for Production

Make sure to set these environment variables in your cloud deployment:

- `GOOGLE_CLOUD_PROJECT`: Your Google Cloud Project ID
- `GOOGLE_CLOUD_LOCATION`: Google Cloud region (e.g., us-central1)
- `GOOGLE_CLOUD_STORAGE_BUCKET`: Your Google Cloud Storage bucket name
- `VERTEX_RESOURCE_ID`: Your Vertex AI agent resource ID

## Security Considerations

1. **Environment Variables**: Never commit sensitive information to version control
2. **HTTPS**: Use HTTPS in production (most cloud platforms provide this automatically)
3. **Authentication**: Consider adding authentication middleware for production use
4. **Rate Limiting**: Implement rate limiting for production deployments
5. **CORS**: Configure CORS properly for your production domain

## Monitoring and Logs

- **Google Cloud Run**: Use Cloud Logging and Cloud Monitoring
- **Heroku**: Use `heroku logs --tail` for real-time logs
- **DigitalOcean**: Monitor through the App Platform dashboard
- **AWS**: Use CloudWatch for logs and monitoring
- **Vercel**: Monitor through the Vercel dashboard

## Scaling

- **Google Cloud Run**: Automatically scales based on traffic
- **Heroku**: Upgrade dyno size or enable auto-scaling
- **DigitalOcean**: Increase instance count and size
- **AWS**: Configure auto-scaling groups
- **Vercel**: Automatically scales with serverless functions

## API Endpoints

- `GET /` - Serves the chat interface
- `POST /chat` - HTTP endpoint for sending messages
- `WebSocket /ws/{user_id}` - Real-time WebSocket connection
- `GET /health` - Health check endpoint

## Architecture

The application uses:
- **FastAPI** for the web framework
- **WebSockets** for real-time communication
- **Vertex AI** for intelligent responses
- **Static file serving** for the frontend

## Development

The application includes:
- Hot reloading for development
- CORS middleware for cross-origin requests
- Error handling and logging
- Graceful WebSocket reconnection

## Troubleshooting

1. **WebSocket connection issues**: The app will automatically fall back to HTTP POST requests
2. **Vertex AI errors**: Check your environment variables and Vertex AI configuration
3. **Port conflicts**: Change the port in `main.py` if 8000 is already in use 