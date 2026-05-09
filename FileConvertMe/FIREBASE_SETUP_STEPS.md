# Firebase + Cloud Run Deployment - Step by Step

## COMPLETE SETUP (30-40 minutes total)

### Phase 1: Local Preparation (5 minutes)

```powershell
# 1. Install Firebase CLI
npm install -g firebase-tools

# 2. Verify installation
firebase --version

# 3. Create public directory if missing
mkdir public

# 4. Copy HTML to public
copy convertsafe.html public\index.html
```

**Result:** ✓ Firebase CLI installed, public/ folder ready

---

### Phase 2: Google Cloud Project Setup (10 minutes)

**Do this in browser:**

1. Go to https://console.cloud.google.com/
2. Click "Select a Project" → "New Project"
3. Project name: `convertsafe`
4. Click "Create" (wait 1-2 minutes)
5. Go to APIs & Services → Library
6. Search for and enable:
   - "Cloud Run API" → Enable
   - "Cloud Build API" → Enable
   - "Artifact Registry API" → Enable
7. Go to IAM & Admin → Service Accounts
8. Create service account:
   - Name: `firebase-deployer`
   - Grant roles: Editor
   - Create key: JSON (download and save)

**Result:** ✓ Google Cloud project created, APIs enabled

---

### Phase 3: Firebase Login (5 minutes)

```powershell
cd d:\FileConvertMe

# 1. Login to Firebase
firebase login

# 2. Opens browser - sign in with Google account
# 3. Click "Allow"

# 4. Verify login
firebase projects:list
```

**Expected output:**
```
convertsafe
```

**Result:** ✓ Firebase authenticated

---

### Phase 4: Initialize Firebase Project (5 minutes)

```powershell
# This should already be done, but if not:
firebase init hosting

# When prompted:
# - Existing project? → Yes → convertsafe
# - Public directory? → public
# - Single-page app? → Yes
# - Rewrite? → Yes
# - Overwrite public/index.html? → No
```

**Result:** ✓ firebase.json and .firebaserc created

---

### Phase 5: Setup Public Directory (2 minutes)

**Make sure these files exist in public/:**
```
public/
├── index.html           (your convertsafe.html)
├── style.css           (if you have it)
├── script.js           (if you have it)
└── assets/             (if you have it)
```

---

### Phase 6: Update API Endpoint (5 minutes)

**Edit public/index.html:**

Find this line:
```javascript
fetch(`http://localhost:5000/api/convert`, {
```

Replace with Cloud Run URL (you'll get this after deploying backend):
```javascript
fetch(`https://convertsafe-api-abc123.run.app/api/convert`, {
```

**Keep updating this as:**
- `http://localhost:5000` → Development
- `https://convertsafe-api-xxx.run.app` → Production Cloud Run

---

### Phase 7: Deploy Frontend (3 minutes)

```powershell
cd d:\FileConvertMe

firebase deploy --only hosting
```

**Wait for completion. You should see:**
```
✓ Deploy complete!
Hosting URL: https://convertsafe-projectid.web.app
```

**Save this URL!** This is your live website.

**Result:** ✓ Frontend live at Firebase Hosting

---

### Phase 8: Deploy Backend to Cloud Run (15 minutes)

**Option A: Using Google Cloud Console (EASIEST)**

1. Go to: https://console.cloud.google.com/run
2. Click "Create Service"
3. Choose "Deploy from Git Repository"
4. Click "Set up with Cloud Build"
5. Connect GitHub (or upload ZIP):
   - Repository: Select your repo
   - Branch: main (or your branch)
   - Build type: Dockerfile
6. Click "Create"
7. Wait 5-10 minutes for build & deployment

After deployment, copy the service URL:
```
https://convertsafe-api-abc123.run.app
```

**Option B: Using gcloud CLI**

```powershell
# 1. Install Google Cloud SDK
# Download from: https://cloud.google.com/sdk/docs/install-sdk

# 2. Initialize
gcloud init
# Follow prompts, select your convertsafe project

# 3. Deploy
gcloud run deploy convertsafe-api `
  --source . `
  --platform managed `
  --region us-central1 `
  --allow-unauthenticated `
  --set-env-vars PORT=8080

# Copy the service URL from output
```

**Result:** ✓ Backend deployed to Cloud Run

---

### Phase 9: Update Frontend with Backend URL (2 minutes)

```powershell
# Edit public/index.html
# Replace the API URL with your Cloud Run URL

# Find:
fetch(`https://convertsafe-api-abc123.run.app/api/convert`, {

# Should match your actual Cloud Run URL from Phase 8
```

---

### Phase 10: Redeploy Frontend with Updated URL (3 minutes)

```powershell
firebase deploy --only hosting
```

**Result:** ✓ Frontend updated with live backend URL

---

### Phase 11: Test Everything (5 minutes)

1. Open: https://convertsafe-projectid.web.app
2. Upload a test file
3. Select conversion format
4. Click "Convert"
5. Check if conversion works
6. Download result

**If it fails:**
```powershell
# Check logs
firebase deploy --debug
gcloud run logs read convertsafe-api

# Check backend health
curl https://convertsafe-api-abc123.run.app/api/health
```

---

## ✅ SUCCESS CHECKLIST

- [ ] Node.js installed
- [ ] Firebase CLI installed
- [ ] Google Cloud project created
- [ ] APIs enabled (Cloud Run, Cloud Build)
- [ ] Firebase project initialized
- [ ] public/index.html exists
- [ ] Frontend deployed to Firebase Hosting
- [ ] Backend deployed to Cloud Run
- [ ] API URL updated in HTML
- [ ] Redployed frontend
- [ ] Website loads: https://convertsafe-projectid.web.app
- [ ] File upload works
- [ ] Conversion succeeds
- [ ] Download works

**All checked? 🎉 You're live!**

---

## QUICK REFERENCE COMMANDS

```powershell
# Installation
npm install -g firebase-tools

# Authentication
firebase login
firebase logout

# Deployment
firebase deploy                      # Deploy everything
firebase deploy --only hosting       # Frontend only
firebase deploy --only functions     # Backend only (if using)

# Testing
firebase emulators:start             # Local testing
firebase serve                       # Local preview

# Debugging
firebase deploy --debug
firebase functions:log
firebase open hosting:site           # Open live site

# Project management
firebase projects:list               # List projects
firebase use <project-id>           # Switch project
firebase projects:addfirebase <project-id>  # Add to project
```

---

## COST

✅ **Free Tier (Generous):**
- Firebase Hosting: 10GB/month free
- Cloud Run: 2 million requests/month free
- Cloud Build: 120 build-minutes/day free
- Cloud Storage: 5GB/month free

**No credit card charged.**

---

## TROUBLESHOOTING

### "firebase: command not found"
```powershell
npm install -g firebase-tools
```

### "Project not found"
```powershell
firebase projects:list
firebase use <your-project-id>
```

### "API not responding"
Check:
1. Cloud Run service is running: https://console.cloud.google.com/run
2. API URL in HTML matches Cloud Run URL
3. CORS enabled in convertsafe_production.py

### "Build failed"
Check:
1. requirements.txt has all dependencies
2. app.py exists and exports Flask app
3. Dockerfile syntax correct
4. Port 8080 used (not 5000)

### "Deploy stuck"
```powershell
firebase deploy --debug
# Shows detailed error messages
```

---

**Your app is now deployed and scalable!** 🚀
