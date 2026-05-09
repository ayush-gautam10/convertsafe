# Deploy ConvertSafe to Firebase + Cloud Run

## Architecture
```
Your Frontend (convertsafe.html)
         ↓
   Firebase Hosting
         ↓
  Cloud Run Backend (Flask)
         ↓
   convertsafe_production.py
```

---

## ✅ PREREQUISITES

- Google account (free)
- Node.js installed (for Firebase CLI)
- Git installed
- Your code in d:\FileConvertMe\

---

## STEP 1: Install Firebase CLI

### On Windows (PowerShell as Admin)
```powershell
npm install -g firebase-tools
firebase --version  # Verify installation
```

### Verify Installation
```bash
firebase --version
# Should output: Firebase CLI version x.x.x
```

---

## STEP 2: Create Google Cloud Project

1. Go to https://console.cloud.google.com/
2. Click "Select a Project" → "New Project"
3. Enter project name: `convertsafe`
4. Click "Create"
5. Wait for project to be created

### Enable Required APIs
In Cloud Console, search for and enable:
- Cloud Run API
- Cloud Build API
- Artifact Registry API

(Should enable automatically when you first deploy)

---

## STEP 3: Setup Project Structure

Create this folder structure:
```
d:\FileConvertMe\
├── firebase.json          (NEW)
├── .firebaserc            (NEW)
├── public/                (NEW folder)
│   ├── index.html        (copy from convertsafe.html)
│   ├── css/
│   ├── js/
│   └── assets/
├── functions/             (NEW folder for backend)
│   ├── index.js          (Node.js wrapper for Flask)
│   ├── package.json
│   └── requirements.txt
├── convertsafe_production.py
└── manage.py
```

### Create Directories
```powershell
mkdir public
mkdir functions
```

---

## STEP 4: Copy Frontend to Public Directory

```bash
# Copy HTML file
copy convertsafe.html public\index.html

# Create subdirectories if using CSS/JS
mkdir public\css
mkdir public\js
mkdir public\assets
```

Edit `public/index.html` and update API endpoint:

**Find this line:**
```javascript
fetch(`http://localhost:5000/api/convert`, {
```

**Change to:**
```javascript
fetch(`https://your-project-id-convert-api.cloudfun.run/api/convert`, {
```

(We'll get the actual URL after deploying backend)

---

## STEP 5: Prepare Backend for Cloud Run

### Create requirements-cloud.txt
```bash
cd d:\FileConvertMe
```

Copy `requirements.txt` but remove dev dependencies:
```
Flask==3.0.3
Flask-CORS==4.0.0
Flask-Limiter==4.1.1
PyPDF2==4.1.1
Pillow==11.1.0
gunicorn==23.0.0
python-dotenv==1.0.0
tabulate==0.10.0
```

### Create app.py for Cloud Run
```python
# app.py
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from convertsafe_production import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
```

### Create Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 app:app
```

---

## STEP 6: Initialize Firebase Project

```powershell
cd d:\FileConvertMe
firebase login
# This opens browser - sign in with your Google account
```

### Initialize Project
```powershell
firebase init
```

When prompted:
- ✅ **Hosting**: Yes (Space to select, Enter to confirm)
- ✅ **Firestore**: No
- ✅ **Functions**: No (we'll use Cloud Run instead)
- ✅ **Choose existing project**: Select your `convertsafe` project
- ✅ **Public directory**: `public`
- ✅ **Single-page app**: Yes
- ✅ **Overwrite index.html**: No

### Result:
- `firebase.json` created ✅
- `.firebaserc` created ✅

---

## STEP 7: Configure firebase.json

Edit `firebase.json`:

```json
{
  "hosting": {
    "public": "public",
    "ignore": [
      "firebase.json",
      "**/.*",
      "**/node_modules/**"
    ],
    "rewrites": [
      {
        "source": "/api/**",
        "function": "convertapi"
      },
      {
        "source": "**",
        "destination": "/index.html"
      }
    ]
  }
}
```

---

## STEP 8: Deploy Backend to Cloud Run

### Option A: Using Cloud Console (EASIEST)

1. Go to: https://console.cloud.google.com/run
2. Click "Create Service"
3. Choose "Deploy from git repository"
4. Connect your GitHub repo (or upload ZIP)
5. Set build settings:
   - **Runtime**: Python 3.11
   - **Entry point**: `app:app`
   - **Port**: 8080
6. Click "Deploy"

### Option B: Using gcloud CLI

```powershell
# Install Google Cloud SDK from: https://cloud.google.com/sdk/docs/install

gcloud init
# Choose your project

# Deploy
gcloud run deploy convertsafe-api `
  --source . `
  --platform managed `
  --region us-central1 `
  --allow-unauthenticated `
  --memory 512Mi

# Copy the service URL, e.g.:
# https://convertsafe-api-abc123.run.app
```

---

## STEP 9: Update Frontend with Backend URL

Edit `public/index.html`:

**Find:**
```javascript
fetch(`https://your-project-id-convert-api.cloudfun.run/api/convert`, {
```

**Replace with your Cloud Run URL:**
```javascript
fetch(`https://convertsafe-api-abc123.run.app/api/convert`, {
```

---

## STEP 10: Deploy Frontend to Firebase Hosting

```powershell
cd d:\FileConvertMe

firebase deploy --only hosting
```

Wait for deployment to complete.

**Result:** Your site is live at:
```
https://convertsafe-projectid.web.app
```

---

## STEP 11: Test Everything

1. Open: https://convertsafe-projectid.web.app
2. Upload a file
3. Select format
4. Convert
5. Download result

If it fails:
```bash
firebase deploy --only hosting --debug
gcloud run logs read convertsafe-api
```

---

## FINAL CHECKLIST

- [ ] Firebase project created
- [ ] `firebase.json` configured
- [ ] `public/` folder has index.html
- [ ] Backend deployed to Cloud Run
- [ ] Frontend deployed to Firebase Hosting
- [ ] API URL updated in HTML
- [ ] Website loads at https://convertsafe-projectid.web.app
- [ ] File upload works
- [ ] Conversion succeeds
- [ ] Download works

---

## COST

✅ **Completely Free Tier:**
- Firebase Hosting: 10GB/month free
- Cloud Run: 2 million requests/month free
- No credit card charged

---

## TROUBLESHOOTING

### "API not responding"
- Check Cloud Run service is running: https://console.cloud.google.com/run
- Verify URL in HTML matches Cloud Run URL
- Check CORS in convertsafe_production.py (should have CORS enabled)

### "Build failed"
- Make sure `requirements.txt` has all dependencies
- Check `app.py` exports Flask app correctly
- Verify Dockerfile syntax

### "Deployment stuck"
```bash
firebase deploy --debug
# Shows detailed logs
```

---

## NEXT STEPS (After Deployment)

1. **Add payment integration** - See PRODUCTION_MONETIZATION.md
2. **Setup custom domain** - Firebase Hosting → Custom Domains
3. **Enable HTTPS** - Automatic (Firebase provides SSL cert)
4. **Monitor usage** - Cloud Console → Cloud Run dashboard

---

## COMMANDS QUICK REFERENCE

```bash
# Login to Firebase
firebase login

# Deploy everything
firebase deploy

# Deploy only frontend
firebase deploy --only hosting

# Deploy only backend (gcloud)
gcloud run deploy convertsafe-api --source .

# Check logs
firebase deploy --debug
gcloud run logs read convertsafe-api

# View live site
firebase open hosting:site

# Emulate locally (optional)
firebase emulators:start
```

---

**Your app is now live and free!** 🎉
