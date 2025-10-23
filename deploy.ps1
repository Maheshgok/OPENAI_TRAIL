# Configuration
$PROJECT_ID = "ocrinvoice-466611"
$SERVICE_NAME = "image-analyzer-cors"
$REGION = "asia-south1"
$SERVICE_ACCOUNT = "processor@ocrinvoice-466611.iam.gserviceaccount.com"
$IMAGE_NAME = "gcr.io/$PROJECT_ID/$SERVICE_NAME"

# Environment variables for the service
$OPENAI_API_KEY = $env:OPENAI_API_KEY
$GCS_BUCKET_NAME = "ocr-invoice-raw-files-bucket"

if (-not $OPENAI_API_KEY) {
    Write-Host "Error: OPENAI_API_KEY environment variable not set" -ForegroundColor Red
    Write-Host "Please set it with: `$env:OPENAI_API_KEY='your-api-key-here'" -ForegroundColor Yellow
    exit 1
}

Write-Host "Starting deployment of CORS-enabled image analyzer service..." -ForegroundColor Green

# Build and push the Docker image
Write-Host "Building Docker image..." -ForegroundColor Yellow
docker build -t $IMAGE_NAME .

Write-Host "Pushing to Google Container Registry..." -ForegroundColor Yellow
docker push $IMAGE_NAME

# Deploy to Cloud Run
Write-Host "Deploying to Cloud Run..." -ForegroundColor Yellow
gcloud run deploy $SERVICE_NAME `
    --image $IMAGE_NAME `
    --platform managed `
    --region $REGION `
    --allow-unauthenticated `
    --service-account $SERVICE_ACCOUNT `
    --set-env-vars "OPENAI_API_KEY=$OPENAI_API_KEY,GCS_BUCKET_NAME=$GCS_BUCKET_NAME" `
    --memory 1Gi `
    --cpu 1 `
    --timeout 300 `
    --concurrency 80 `
    --max-instances 10 `
    --project $PROJECT_ID

Write-Host "Deployment completed!" -ForegroundColor Green

# Get the service URL
$SERVICE_URL = gcloud run services describe $SERVICE_NAME --platform=managed --region=$REGION --format="value(status.url)"
Write-Host "Service URL: $SERVICE_URL" -ForegroundColor Cyan

Write-Host ""
Write-Host "Test your CORS-enabled service with:" -ForegroundColor Magenta
Write-Host "curl -X POST $SERVICE_URL/analyze-image \\" -ForegroundColor White
Write-Host "  -H `"Content-Type: application/json`" \\" -ForegroundColor White
Write-Host "  -H `"Origin: https://yourdomain.com`" \\" -ForegroundColor White
Write-Host "  -d '{`"image`": `"your_base64_image_here`", `"filename`": `"test.jpg`"}'" -ForegroundColor White