# Quick Start Guide

## What's Been Created

Your ConvertSafe file converter now has a complete backend! Here's what was built:

### Backend Files
- **convertsafe.py** - Flask application with full conversion API
- **requirements.txt** - All Python dependencies
- **Dockerfile** - Docker configuration
- **docker-compose.yml** - Docker Compose setup for easy local/remote deployment
- **Procfile** - Heroku deployment configuration

### Configuration Files
- **.env.example** - Environment variables template
- **.gitignore** - Git ignore rules
- **README.md** - Project overview
- **DEPLOYMENT.md** - Comprehensive deployment guide

### Updated Frontend
- **convertsafe.html** - Updated to call the backend API instead of fake demo

## Supported Formats

✅ **Documents**: PDF, DOCX, TXT
✅ **Data**: JSON, CSV, XLSX, XML, HTML
✅ **Images**: PNG, JPG, GIF, BMP, WebP

## API Endpoints

```
POST   /api/convert       - Convert file (multipart form data)
GET    /api/health        - Health check
GET    /api/formats       - Get supported formats
```

## Quick Start Options

### Option 1: Local Development (Fastest)

```bash
# 1. Install Python 3.11+ if needed

# 2. Navigate to project folder
cd d:\FileConvertMe

# 3. Create virtual environment
python -m venv venv

# 4. Activate virtual environment
venv\Scripts\activate

# 5. Install dependencies
pip install -r requirements.txt

# 6. Run the server
python convertsafe.py
```

Access at: http://localhost:5000

### Option 2: Docker (Recommended for Production)

```bash
# 1. Navigate to project folder
cd d:\FileConvertMe

# 2. Build and run with Docker Compose
docker-compose up -d

# 3. Access at http://localhost:5000

# 4. View logs
docker-compose logs -f convertsafe

# 5. Stop when done
docker-compose down
```

### Option 3: Cloud Deployment

See DEPLOYMENT.md for detailed instructions for:
- Heroku
- AWS Elastic Beanstalk
- Google Cloud Run
- Azure App Service
- DigitalOcean

## Testing the API

### Using cURL

```bash
# Convert PDF to JSON
curl -X POST http://localhost:5000/api/convert \
  -F "file=@document.pdf" \
  -F "format=json" \
  --output result.json

# Check health
curl http://localhost:5000/api/health

# Get formats
curl http://localhost:5000/api/formats
```

### Using Python

```python
import requests

# Convert file
files = {'file': open('document.pdf', 'rb')}
data = {'format': 'json'}

response = requests.post('http://localhost:5000/api/convert', 
                        files=files, 
                        data=data)

# Save result
with open('result.json', 'wb') as f:
    f.write(response.content)
```

### Using JavaScript (Frontend)

The HTML file is already configured to call the API:

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('format', 'json');

const response = await fetch('/api/convert', {
  method: 'POST',
  body: formData
});

const blob = await response.blob();
// Download or process the blob
```

## File Conversions Supported

| From | To |
|------|-----|
| Text, CSV, JSON, XML | JSON, CSV, XML, HTML, DOCX, TXT |
| DOCX | TXT, JSON, CSV, XML, HTML |
| XLSX | CSV, JSON, XML, HTML |
| Images (PNG, JPG, etc.) | Any other image format |

## Configuration

Copy `.env.example` to `.env` and customize:

```env
FLASK_ENV=production
DEBUG=False
HOST=0.0.0.0
PORT=5000
MAX_FILE_SIZE_MB=50
CORS_ORIGINS=*
```

## Troubleshooting

### Port 5000 already in use
```bash
# Find and kill process
lsof -i :5000
kill -9 <PID>

# Or use different port
python convertsafe.py  # Edit PORT in code
```

### Module not found errors
```bash
pip install --upgrade -r requirements.txt
```

### Docker issues
```bash
docker-compose down -v
docker-compose up --build
```

### Large file conversion fails
Update MAX_FILE_SIZE_MB in .env or convertsafe.py

## Performance Tips

1. **For Local Development**: Run with `python convertsafe.py`
2. **For Testing**: Use Docker Compose `docker-compose up`
3. **For Production**: Use gunicorn with 4+ workers
4. **For Scaling**: Use load balancer + multiple containers

## Next Steps

1. ✅ Run locally and test conversions
2. ✅ Deploy using Docker Compose
3. ✅ Scale to cloud when ready (see DEPLOYMENT.md)
4. ✅ Add authentication if needed
5. ✅ Set up monitoring and logging

## Support & Documentation

- **README.md** - Overview and features
- **DEPLOYMENT.md** - Complete deployment guide
- **convertsafe.py** - Source code with documentation
- **API Endpoints** - All endpoints are documented in code

## Example File Structure After Running

```
FileConvertMe/
├── convertsafe.py              # Backend
├── convertsafe.html            # Frontend
├── requirements.txt            # Dependencies
├── Dockerfile                  # Docker image
├── docker-compose.yml          # Docker Compose
├── Procfile                    # Heroku config
├── .env.example                # Environment template
├── .gitignore                  # Git ignore
├── README.md                   # Project readme
├── DEPLOYMENT.md               # Deployment guide
├── QUICKSTART.md               # This file
├── uploads/                    # File uploads (created at runtime)
└── venv/                       # Virtual env (if using local dev)
```

## Commands Reference

```bash
# Local Development
python convertsafe.py                    # Run server
pip install -r requirements.txt          # Install dependencies

# Docker
docker-compose up -d                     # Start containers
docker-compose down                      # Stop containers
docker-compose logs -f convertsafe       # View logs
docker-compose restart convertsafe       # Restart service

# Testing
curl http://localhost:5000/api/health    # Health check
curl http://localhost:5000/api/formats   # Get formats
```

---

**You're all set!** Start with Option 1 or 2 above based on your preference. 🚀
