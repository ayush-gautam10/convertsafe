# ConvertSafe Backend - Deployment Guide

## Overview
ConvertSafe is a file format converter backend built with Flask that supports 200+ file format conversions. All processing happens server-side with support for images, documents, and data formats.

## Supported Formats

### Image Formats
- PNG, JPG/JPEG, GIF, BMP, WebP

### Document Formats
- PDF, DOCX, TXT

### Data Formats
- JSON, CSV, XLSX, XML, HTML

## Quick Start

### Local Development

1. **Clone or download the project**
   ```bash
   cd FileConvertMe
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Flask application**
   ```bash
   python convertsafe.py
   ```

   The server will start at `http://localhost:5000`

5. **Test the API**
   ```bash
   # Health check
   curl http://localhost:5000/api/health
   
   # Get supported formats
   curl http://localhost:5000/api/formats
   ```

## Docker Deployment

### Option 1: Using Docker Compose (Recommended)

1. **Build and run the container**
   ```bash
   docker-compose up -d
   ```

2. **View logs**
   ```bash
   docker-compose logs -f convertsafe
   ```

3. **Stop the container**
   ```bash
   docker-compose down
   ```

### Option 2: Using Docker CLI

1. **Build the image**
   ```bash
   docker build -t convertsafe:latest .
   ```

2. **Run the container**
   ```bash
   docker run -d \
     --name convertsafe \
     -p 5000:5000 \
     -v $(pwd)/uploads:/app/uploads \
     convertsafe:latest
   ```

3. **View logs**
   ```bash
   docker logs -f convertsafe
   ```

4. **Stop the container**
   ```bash
   docker stop convertsafe
   docker rm convertsafe
   ```

## Cloud Deployment

### Heroku Deployment

1. **Install Heroku CLI**
   ```bash
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Create Procfile** (already included)
   ```
   web: gunicorn convertsafe:app
   ```

3. **Login to Heroku**
   ```bash
   heroku login
   ```

4. **Create app and deploy**
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

### AWS Elastic Beanstalk Deployment

1. **Install EB CLI**
   ```bash
   pip install awsebcli
   ```

2. **Initialize and deploy**
   ```bash
   eb init -p python-3.11 convertsafe
   eb create convertsafe-env
   eb deploy
   ```

### Google Cloud Run Deployment

1. **Build image for Cloud Run**
   ```bash
   docker build -t convertsafe:latest .
   ```

2. **Tag and push to Container Registry**
   ```bash
   docker tag convertsafe gcr.io/PROJECT_ID/convertsafe
   docker push gcr.io/PROJECT_ID/convertsafe
   ```

3. **Deploy to Cloud Run**
   ```bash
   gcloud run deploy convertsafe \
     --image gcr.io/PROJECT_ID/convertsafe \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

### Azure App Service Deployment

1. **Create resource group**
   ```bash
   az group create --name convertsafe-rg --location eastus
   ```

2. **Create App Service Plan**
   ```bash
   az appservice plan create \
     --name convertsafe-plan \
     --resource-group convertsafe-rg \
     --sku B1 --is-linux
   ```

3. **Deploy Docker image**
   ```bash
   az webapp create \
     --resource-group convertsafe-rg \
     --plan convertsafe-plan \
     --name convertsafe \
     --deployment-container-image-name convertsafe:latest
   ```

## API Endpoints

### POST /api/convert
Convert a file from one format to another.

**Request:**
```
Content-Type: multipart/form-data
- file: (binary file)
- format: (target format string, e.g., 'json', 'csv', 'html')
```

**Response:**
```json
{
  "status": "success",
  "filename": "converted_file.json",
  "original": "document.pdf",
  "targetFormat": "json"
}
```

**Example using cURL:**
```bash
curl -X POST http://localhost:5000/api/convert \
  -F "file=@document.pdf" \
  -F "format=json" \
  --output result.json
```

**Example using Python:**
```python
import requests

files = {'file': open('document.pdf', 'rb')}
data = {'format': 'json'}

response = requests.post('http://localhost:5000/api/convert', 
                        files=files, 
                        data=data)

with open('result.json', 'wb') as f:
    f.write(response.content)
```

### GET /api/health
Health check endpoint.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2024-01-15T10:30:45.123456",
  "supported_formats": ["pdf", "docx", "txt", "json", "csv", "xml", "html", "xlsx", "png", "jpg", "jpeg", "gif", "bmp", "webp"]
}
```

### GET /api/formats
Get all supported file formats grouped by category.

**Response:**
```json
{
  "image": ["png", "jpg", "jpeg", "gif", "bmp", "webp"],
  "document": ["pdf", "docx", "txt"],
  "data": ["json", "csv", "xlsx", "xml", "html"]
}
```

## Integration with Frontend

### JavaScript Example

```javascript
async function convertFile(file, targetFormat) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('format', targetFormat);

  try {
    const response = await fetch('http://localhost:5000/api/convert', {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error);
    }

    // Get filename from response headers
    const contentDisposition = response.headers.get('content-disposition');
    const filename = contentDisposition.split('filename=')[1].replace(/"/g, '');

    // Download file
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
  } catch (error) {
    console.error('Conversion failed:', error);
  }
}
```

## Environment Configuration

Copy `.env.example` to `.env` and configure:

```env
FLASK_ENV=production
DEBUG=False
HOST=0.0.0.0
PORT=5000
MAX_FILE_SIZE_MB=50
CORS_ORIGINS=*
```

## Performance Optimization

1. **Increase Gunicorn Workers**
   Edit `docker-compose.yml` or Dockerfile:
   ```
   gunicorn --workers 8 --worker-class sync convertsafe:app
   ```

2. **Enable Compression**
   Add to `convertsafe.py`:
   ```python
   from flask_compress import Compress
   Compress(app)
   ```

3. **Add Caching**
   ```python
   from flask_caching import Cache
   cache = Cache(app, config={'CACHE_TYPE': 'simple'})
   ```

4. **Database Logging** (Optional)
   Set up PostgreSQL to store conversion logs

## Security Considerations

1. **File Validation**
   - ✓ File type checking
   - ✓ Size limits (50MB)
   - ✓ Filename sanitization

2. **CORS Protection**
   - Configure CORS_ORIGINS in .env
   - Use specific domain instead of '*' in production

3. **Rate Limiting** (Recommended)
   ```python
   from flask_limiter import Limiter
   limiter = Limiter(app, key_func=lambda: request.remote_addr)
   
   @app.route('/api/convert', methods=['POST'])
   @limiter.limit("10 per minute")
   def convert_file():
       # ...
   ```

4. **File Cleanup**
   ```bash
   # Add cron job to clean old uploads
   0 0 * * * find /app/uploads -type f -mtime +1 -delete
   ```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 5000
lsof -i :5000

# Kill process
kill -9 <PID>
```

### Large File Uploads Failing
Increase file size limit in `convertsafe.py`:
```python
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB
```

### Conversion Errors
Check logs:
```bash
docker-compose logs convertsafe
# or
python convertsafe.py  # for local dev
```

### Memory Issues
- Reduce worker count
- Increase container memory limit
- Implement file streaming for large files

## Monitoring & Logging

### View Application Logs
```bash
# Docker
docker-compose logs -f convertsafe

# Local
python convertsafe.py
```

### Add Datadog/New Relic Monitoring
```python
# In convertsafe.py
import logging
from pythonjsonlogger import jsonlogger

logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)
```

## Scaling Considerations

For production:
1. Use load balancer (AWS ELB, GCP Load Balancer)
2. Run multiple container instances
3. Use S3/Cloud Storage for uploads
4. Implement message queue (Redis, RabbitMQ) for async processing
5. Cache conversion results
6. Use CDN for static files

## Support

For issues or questions:
1. Check logs with `docker-compose logs`
2. Test API endpoints with cURL
3. Verify file format compatibility
4. Check file size limits

## License

MIT License - See LICENSE file for details
