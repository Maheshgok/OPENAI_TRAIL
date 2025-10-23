# 🧾 Invoice Analyzer - Cloud Run Services

A collection of Cloud Run services for invoice processing with OpenAI integration and web application support.

## 🚀 Services Overview

This repository contains three different implementations of an invoice analysis service:

### 1. **Original Service** (`app.py` - Direct Response)
- **Purpose**: Basic invoice analysis with immediate response
- **Method**: Synchronous processing
- **CORS**: Not enabled
- **Use Case**: Terminal testing, direct API calls

### 2. **CORS-Enabled Service** (`js/` folder + `index.html`)
- **Purpose**: Web browser compatibility
- **Method**: Synchronous with CORS headers
- **CORS**: Fully enabled for web applications
- **Use Case**: Frontend web applications, browser testing

### 3. **Async Processing Service** (`async-app.py`)
- **Purpose**: Production-ready async processing
- **Method**: Asynchronous with Firestore status tracking
- **Integration**: Designed for traditional async architectures
- **Use Case**: Replace broken invoice processing services

## 📋 API Endpoints

### Sync Services (app.py)
- `POST /analyze-image` - Upload and analyze invoice
- `GET /health` - Health check
- `GET /` - Service information

### Async Service (async-app.py)
- `POST /process-invoice` - Start async processing
- `GET /status/{job_id}` - Check processing status

## 🛠 Deployment

### Quick Deploy to Cloud Run

**CORS-Enabled Version:**
```bash
gcloud run deploy image-analyzer-cors \
    --source . \
    --platform managed \
    --region asia-south1 \
    --allow-unauthenticated \
    --set-env-vars OPENAI_API_KEY=your_key,GCS_BUCKET_NAME=your_bucket
```

**Async Processing Version:**
```bash
gcloud run deploy invoice-processor-async \
    --source . \
    --platform managed \
    --region asia-south1 \
    --allow-unauthenticated \
    --set-env-vars OPENAI_API_KEY=your_key,GCS_BUCKET_NAME=your_bucket,FIRESTORE_COLLECTION=invoice_results
```

### Using Deployment Scripts

**PowerShell:**
```powershell
.\deploy.ps1
```

**Bash:**
```bash
chmod +x deploy.sh
./deploy.sh
```

## 🌐 Web Integration

### JavaScript Example
```javascript
// Using the CORS-enabled service
const response = await fetch('https://your-service-url/analyze-image', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        image: base64ImageData,
        filename: 'invoice.jpg'
    })
});
```

### Async Integration Pattern
```javascript
// 1. Start processing
await fetch('https://async-service-url/process-invoice', {
    method: 'POST',
    body: JSON.stringify({ job_id: jobId, bucket_path: bucketPath })
});

// 2. Poll for results
const status = await fetch(`https://async-service-url/status/${jobId}`);
```

## 🧪 Testing

### Web Interface
Open `index.html` in your browser or serve locally:
```bash
python -m http.server 8000
# Visit: http://localhost:8000
```

### curl Testing
```bash
# Health check
curl https://your-service-url/health

# Analyze image
curl -X POST https://your-service-url/analyze-image \
  -F "image=@invoice.jpg"
```

## 📋 API Endpoints

### POST /analyze-image
**Purpose**: Analyze invoice images with CORS support
**Content-Types Supported**:
- `application/json` (base64 image)
- `multipart/form-data` (file upload)

**JSON Request Format**:
```json
{
    "image": "base64_encoded_image_data",
    "filename": "invoice.jpg"
}
```

**Response Format**:
```json
{
    "request_id": "uuid",
    "timestamp": "2024-01-15T10:30:00Z",
    "filename": "invoice.jpg",
    "image_size_bytes": 123456,
    "openai_response": {
        "success": true,
        "content": "extracted_json_data",
        "model": "gpt-4o-mini",
        "usage": {...}
    },
    "gcs_upload": {
        "success": true,
        "filename": "image-analysis/2024-01-15/uuid.json",
        "bucket": "ocr-invoice-raw-files-bucket"
    }
}
```

### GET /health
**Purpose**: Health check with CORS headers
**Response**:
```json
{
    "status": "healthy",
    "timestamp": "2024-01-15T10:30:00Z"
}
```

### GET /
**Purpose**: Service information with CORS support
**Response**: Service metadata and usage instructions

## 🔧 Environment Variables

Required environment variables (set automatically by deployment script):
- `OPENAI_API_KEY`: Your OpenAI API key
- `GCS_BUCKET_NAME`: Google Cloud Storage bucket name
- `PORT`: Port number (default: 8080)

## 🧪 Testing

### 1. Local Testing:
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export OPENAI_API_KEY="your_key_here"
export GCS_BUCKET_NAME="your_bucket_name"

# Run locally
python app.py
```

### 2. Web Interface Testing:
1. Deploy the service to Cloud Run
2. Open `test-webapp.html` in your browser
3. Update the service URL field
4. Upload an invoice image
5. Click "Analyze Invoice"

### 3. JavaScript Testing:
```javascript
// Test CORS with fetch
fetch('YOUR_SERVICE_URL/health')
    .then(response => response.json())
    .then(data => console.log('CORS working:', data))
    .catch(error => console.error('CORS issue:', error));
```

## 📁 File Structure

```
cors-webapp-version/
├── app.py                 # Flask app with CORS support
├── requirements.txt       # Python dependencies (includes flask-cors)
├── Dockerfile            # Container configuration
├── deploy.ps1            # PowerShell deployment script
├── deploy.sh             # Bash deployment script
├── test-webapp.html      # Complete web test interface
└── README.md             # This file
```

## 🔒 Security Considerations

### Current CORS Configuration:
- **Allow Origin**: `*` (all domains) - suitable for development
- **Allow Methods**: `GET, POST, OPTIONS`
- **Allow Headers**: `Content-Type, Origin`

### Production Recommendations:
1. **Restrict Origins**: Replace `CORS(app)` with specific domains:
   ```python
   CORS(app, origins=['https://yourdomain.com', 'https://app.yourdomain.com'])
   ```

2. **Add Authentication**: Implement API keys or OAuth for production use

3. **Rate Limiting**: Add request rate limiting to prevent abuse

## 🆚 Differences from Original

| Feature | Original Version | CORS Version |
|---------|------------------|--------------|
| CORS Support | ❌ None | ✅ Full flask-cors |
| Web Browser Calls | ❌ Blocked | ✅ Allowed |
| OPTIONS Requests | ❌ Not handled | ✅ Proper preflight |
| Base64 JSON Input | ✅ Supported | ✅ Enhanced |
| File Upload | ✅ Supported | ✅ Maintained |
| Test Interface | ❌ Terminal only | ✅ Web interface |

## 🚦 Deployment Status

After deployment, your service will be available at:
`https://image-analyzer-cors-[PROJECT_NUMBER].asia-south1.run.app`

The deployment script will output the exact URL for easy copying.

## ❗ Important Notes

1. **Preserve Original**: This CORS version is separate from your working original service
2. **Different Service Name**: Deploys as `image-analyzer-cors` to avoid conflicts
3. **Same Functionality**: All original features preserved with CORS added
4. **Production Ready**: Includes proper error handling and logging
5. **Web Optimized**: Enhanced for browser-based applications