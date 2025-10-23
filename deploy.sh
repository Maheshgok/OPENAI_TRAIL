#!/bin/bash

# Configuration
PROJECT_ID="ocrinvoice-466611"
SERVICE_NAME="image-analyzer-cors"
REGION="asia-south1"
SERVICE_ACCOUNT="processor@ocrinvoice-466611.iam.gserviceaccount.com"
IMAGE_NAME="gcr.io/$PROJECT_ID/$SERVICE_NAME"

# Environment variables for the service
OPENAI_API_KEY="${OPENAI_API_KEY}"
GCS_BUCKET_NAME="ocr-invoice-raw-files-bucket"

if [ -z "$OPENAI_API_KEY" ]; then
    echo "Error: OPENAI_API_KEY environment variable not set"
    echo "Please set it with: export OPENAI_API_KEY='your-api-key-here'"
    exit 1
fi

echo "Starting deployment of CORS-enabled image analyzer service..."

# Build and push the Docker image
echo "Building Docker image..."
docker build -t $IMAGE_NAME .

echo "Pushing to Google Container Registry..."
docker push $IMAGE_NAME

# Deploy to Cloud Run
echo "Deploying to Cloud Run..."
gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --service-account $SERVICE_ACCOUNT \
    --set-env-vars OPENAI_API_KEY="$OPENAI_API_KEY",GCS_BUCKET_NAME="$GCS_BUCKET_NAME" \
    --memory 1Gi \
    --cpu 1 \
    --timeout 300 \
    --concurrency 80 \
    --max-instances 10 \
    --project $PROJECT_ID

echo "Deployment completed!"

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --platform=managed --region=$REGION --format="value(status.url)")
echo "Service URL: $SERVICE_URL"

echo ""
echo "Test your CORS-enabled service with:"
echo "curl -X POST $SERVICE_URL/analyze-image \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -H \"Origin: https://yourdomain.com\" \\"
echo "  -d '{\"image\": \"your_base64_image_here\", \"filename\": \"test.jpg\"}'"