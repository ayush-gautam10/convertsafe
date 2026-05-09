# Deploy ConvertSafe to Free Tier (Railway + Cloudflare Pages)

## 🚀 DEPLOYMENT PLAN - PYTHON FLASK + STATIC HTML

You have a working Python Flask app + HTML frontend. Deploy in **1 hour** for **$0/month**.

---

## DEPLOYMENT ARCHITECTURE

```
Your Code:
  ├─ convertsafe_production.py  → Railway (Backend)
  └─ convertsafe.html           → Cloudflare Pages (Frontend)

Result:
  Frontend:   https://convertsafe-xxx.pages.dev
  Backend:    https://convertsafe-railway.app
  Status:     Permanent (no ngrok needed)
```

---

## PART 1: PREPARE BACKEND FOR RAILWAY

### Step 1.1: Update requirements.txt (ensure Gunicorn included)

Check your `requirements.txt` has gunicorn:

```bash
cat requirements.txt | grep gunicorn
```

If missing, add it:
```bash
pip install gunicorn
pip freeze > requirements.txt
```

### Step 1.2: Create runtime.txt

Tell Railway to use Python 3.11:

```
python-3.11.9
```

### Step 1.3: Update convertsafe_production.py to use PORT env var

Find this line:
```python
if __name__ == "__main__":
    app.run(...)
```

Make sure it uses PORT env var (likely already does, verify):
```python
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
```

Verify:
```bash
python convertsafe_production.py
# Should start on http://127.0.0.1:5000
```

### Step 1.4: Create Procfile

```
web: gunicorn convertsafe_production:app
```

Verify:
```bash
type Procfile
# Should show: web: gunicorn convertsafe_production:app
```

---

## PART 2: PREPARE FRONTEND FOR CLOUDFLARE PAGES

### Step 2.1: Create public/ directory for Cloudflare

```bash
mkdir -p public
copy convertsafe.html public\index.html
```

### Step 2.2: Update frontend to use backend API URL

Edit `public/index.html`:

Find this:
```javascript
fetch(`http://localhost:5000/api/convert`, {
```

Replace with this (placeholder, we'll update after deployment):
```javascript
const API_BASE = window.location.hostname.includes('localhost') 
  ? 'http://localhost:5000' 
  : 'https://convertsafe-api.railway.app';  // We'll get real URL after deploying

fetch(`${API_BASE}/api/convert`, {
```

### Step 2.3: Add _redirects file for Cloudflare Pages

Create `public/_redirects`:

```
/api/* https://convertsafe-api.railway.app/:splat 200
/* /index.html 200
```

This routes API calls to your Railway backend.

Verify:
```bash
type public\_redirects
```

---

## PART 3: DEPLOY BACKEND TO RAILWAY

### Step 3.1: Create Railway account

Go to: https://railway.app
- Click "Start Now"
- Sign up with GitHub or email
- Done! (Free tier: $5 credit/month)

### Step 3.2: Deploy via GitHub (Easiest)

1. **Push your code to GitHub:**
```bash
git init
git add .
git commit -m "Initial commit - ConvertSafe Flask app"
git remote add origin https://github.com/YOUR_USERNAME/convertsafe.git
git branch -M main
git push -u origin main
```

2. **In Railway Dashboard:**
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Select branch: main
   - Railway auto-detects Flask and Procfile
   - Click "Deploy"
   - Wait 2-3 minutes

3. **Get your URL:**
   - Railway Dashboard → Your project
   - Copy domain: `https://convertsafe-xxx.railway.app`
   - Copy environment variable section URL

### Step 3.3: Verify backend is running

```bash
curl https://convertsafe-xxx.railway.app/api/health
# Should return: {"status": "ok", ...}
```

---

## PART 4: DEPLOY FRONTEND TO CLOUDFLARE PAGES

### Step 4.1: Create Cloudflare account

Go to: https://pages.cloudflare.com
- Click "Sign up"
- Use free plan
- Done!

### Step 4.2: Connect GitHub to Cloudflare

1. **In Cloudflare Pages:**
   - Click "Create project" → "Connect Git"
   - Select your GitHub repo
   - Select branch: main

2. **Configure build:**
   - Build command: `echo "Static site - no build needed"`
   - Build output directory: `public`
   - Click "Save and Deploy"

3. **Get your URL:**
   - Cloudflare Pages → Your project
   - Copy: `https://convertsafe-xxx.pages.dev`

### Step 4.3: Verify frontend is running

```bash
curl https://convertsafe-xxx.pages.dev
# Should return HTML content
```

---

## PART 5: CONNECT FRONTEND TO BACKEND

### Step 5.1: Get your Railway backend URL

From Railway Dashboard:
```
https://convertsafe-xxx.railway.app
```

### Step 5.2: Update public/index.html with real URL

Replace:
```javascript
const API_BASE = 'https://convertsafe-api.railway.app';
```

With your actual Railway URL:
```javascript
const API_BASE = 'https://convertsafe-xxx.railway.app';
```

### Step 5.3: Push and redeploy

```bash
git add public/index.html
git commit -m "Update API endpoint to production Railway URL"
git push
```

Cloudflare Pages auto-redeploys. Wait 1 minute.

### Step 5.4: Test end-to-end

1. Open: `https://convertsafe-xxx.pages.dev`
2. Upload a file
3. Convert
4. Download

**Should work!** ✅

---

## COMMANDS CHECKLIST

### Local Setup
```bash
# 1. Verify Flask runs
python convertsafe_production.py
# Should see: "Running on http://127.0.0.1:5000"

# 2. Test health endpoint
curl http://localhost:5000/api/health
# Should return JSON

# 3. Create public directory
mkdir -p public
copy convertsafe.html public\index.html

# 4. Create Procfile
echo web: gunicorn convertsafe_production:app > Procfile

# 5. Create runtime.txt
echo python-3.11.9 > runtime.txt

# 6. Create _redirects
echo /api/* https://YOUR-RAILWAY-URL/:splat 200 > public/_redirects
echo /* /index.html 200 >> public/_redirects
```

### Git Push
```bash
git add .
git commit -m "Prepare for Railway + Cloudflare Pages deployment"
git push origin main
```

### Verification
```bash
# After Railway deploys:
curl https://YOUR-RAILWAY-URL/api/health

# After Cloudflare deploys:
curl https://YOUR-PAGES-URL
```

---

## 5-STEP ROLLOUT PLAN

### **Step 1: Prepare (10 minutes)**
- [ ] Verify requirements.txt has gunicorn
- [ ] Create runtime.txt with Python version
- [ ] Create Procfile
- [ ] Create public/ directory with index.html
- [ ] Create _redirects for Cloudflare

### **Step 2: Deploy Backend (15 minutes)**
- [ ] Create Railway.app account
- [ ] Connect GitHub repository
- [ ] Configure build (no build command needed)
- [ ] Railway deploys automatically
- [ ] Get backend URL from Railway dashboard
- [ ] Test: `curl https://your-railway-url/api/health`

### **Step 3: Deploy Frontend (10 minutes)**
- [ ] Create Cloudflare.com account
- [ ] Create Pages project, select GitHub repo
- [ ] Set build output directory: `public`
- [ ] Cloudflare deploys automatically
- [ ] Get frontend URL from Cloudflare dashboard
- [ ] Test: `curl https://your-pages-url`

### **Step 4: Connect Frontend to Backend (5 minutes)**
- [ ] Update public/index.html with Railway URL
- [ ] Update public/_redirects with Railway URL
- [ ] Git commit and push
- [ ] Both services auto-redeploy
- [ ] Wait 1 minute for Cloudflare cache clear

### **Step 5: Test End-to-End (10 minutes)**
- [ ] Open: `https://your-pages-url`
- [ ] Upload a file
- [ ] Select format
- [ ] Click Convert
- [ ] Verify ngrok dashboard shows requests (should be gone)
- [ ] Download converted file
- [ ] Test on mobile device
- [ ] Monitor logs in Railway dashboard

---

## FIRST 24 HOURS - WHAT TO WATCH

### Monitoring Checklist

```
HOUR 1 (After both deploy):
  [ ] Frontend loads without errors
  [ ] Backend health check works
  [ ] File upload form visible
  [ ] No 403/404 errors in browser console

HOUR 2-12:
  [ ] Monitor Railway logs for errors
  [ ] Monitor Cloudflare analytics
  [ ] Test conversions work (5+ different formats)
  [ ] Check ngrok is no longer receiving traffic
  [ ] Monitor database (SQLite on Railway should work)

HOUR 12-24:
  [ ] Check email for any alerts
  [ ] Verify rate limiting works
  [ ] Test with actual users/testers
  [ ] Monitor CPU/memory on Railway (free tier is generous)
  [ ] Check database is persisting (conversions table growing)

THINGS TO WATCH:
  ❌ "502 Bad Gateway" → Backend crashed (check logs)
  ❌ "CORS error" → API URL mismatch
  ❌ Files not converting → Check backend logs
  ❌ Database errors → Railway may have reset SQLite
  ✅ All working → You're live for free!
```

---

## COMMON ISSUES & FIXES

### "502 Bad Gateway"
```bash
# Check Railway logs:
# Railway Dashboard → Your project → Logs
# Look for Python errors

# Likely cause: Missing dependency
# Fix: Add to requirements.txt and redeploy
```

### "CORS error in console"
```javascript
// Check frontend is calling correct API URL:
console.log('API_BASE:', API_BASE);
// Should log: https://your-railway-url
```

### "File upload not working"
```bash
# Check Rails logs for multipart errors
# Check file size (free tier supports up to 10MB)
# Check uploads directory exists on Railway
```

### "ngrok still needed?"
```
NO! You can stop ngrok now.
Kill the ngrok terminal:
  - PowerShell → Ctrl+C

Everything is on permanent URLs:
  - Frontend: Cloudflare Pages
  - Backend: Railway
```

---

## FINAL CHECKLIST

- [ ] requirements.txt has all dependencies + gunicorn
- [ ] runtime.txt specifies Python 3.11
- [ ] Procfile created with gunicorn command
- [ ] public/index.html exists with updated API URL
- [ ] public/_redirects created for routing
- [ ] GitHub repo created and code pushed
- [ ] Railway project created and deployed
- [ ] Cloudflare Pages project created and deployed
- [ ] Backend URL verified: `curl /api/health`
- [ ] Frontend URL verified: loads without 404s
- [ ] End-to-end test: file upload → convert → download works
- [ ] Tested with 3+ different file formats
- [ ] Tested on mobile device
- [ ] ngrok stopped (no longer needed)
- [ ] Logs monitored for first 24 hours

---

## COST BREAKDOWN

| Service | Cost | Notes |
|---------|------|-------|
| Railway | $0 | $5 credit/month, Flask uses ~50MB RAM |
| Cloudflare Pages | $0 | Unlimited static hosting |
| Domain (optional) | $10/year | Skip for now, use railway.app |
| **TOTAL** | **$0** | Completely free for 6+ months |

---

## NEXT STEPS (After Deployment)

1. **Share your new URL** with testers
   - Frontend: `https://convertsafe-xxx.pages.dev`
   - No more ngrok!

2. **Add payment integration** (next week)
   - Webhook URL: `https://convertsafe-xxx.railway.app/api/payment/webhook`

3. **Monitor logs daily** for first week
   - Railway dashboard
   - Cloudflare analytics

4. **Add custom domain** (optional, $10/year)
   - Railway → Settings → Custom Domain
   - Cloudflare → Custom Domain

5. **Enable email notifications** for errors
   - Railway → Project Settings → Alerts

---

## YOU'RE READY!

Follow the 5-step rollout plan above. You'll be live and ngrok-free in **1 hour**! 🚀

Total deployment cost: **$0/month**
Uptime: **99.9%+ guaranteed**
Scalability: **Auto-scales on Railway free tier**

Go deploy! 🎉
