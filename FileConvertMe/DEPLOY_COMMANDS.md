# Railway + Cloudflare Pages Deployment - Copy-Paste Commands

## Local Verification Commands

```bash
# 1. Check Procfile
type Procfile
# Expected: web: gunicorn --workers 2 --worker-class sync --timeout 120 --bind 0.0.0.0:$PORT convertsafe_production:app

# 2. Check runtime.txt
type runtime.txt
# Expected: python-3.11.9

# 3. Verify gunicorn in requirements
findstr gunicorn requirements.txt

# 4. Check public directory
dir public
# Should have: index.html, _redirects

# 5. Test Flask locally
python convertsafe_production.py
# Should see: Running on http://127.0.0.1:5000

# 6. Test health endpoint (in another terminal)
curl http://localhost:5000/api/health
# Expected: JSON response
```

## Git Preparation

```bash
# 1. Stage all changes
git add .

# 2. Commit
git commit -m "Prepare for Railway + Cloudflare Pages deployment"

# 3. Push to GitHub
git push origin main
```

## Post-Deployment Verification

```bash
# After Railway deploys (replace URL with your Railway URL):
curl https://YOUR-RAILWAY-URL/api/health

# After Cloudflare deploys (replace URL with your Cloudflare URL):
curl https://YOUR-CLOUDFLARE-URL/

# Check routing is working (from Cloudflare):
curl -X POST https://YOUR-CLOUDFLARE-URL/api/convert
# Should get 400 (missing file) not 404 (not found)
```

## Critical Files to Verify Before Deploying

```bash
# These files MUST exist:
type Procfile
type runtime.txt
type requirements.txt
type public\index.html
type public\_redirects

# These files MUST have correct content:
findstr "convertsafe_production" Procfile
findstr "3.11" runtime.txt
findstr "gunicorn" requirements.txt
findstr "API_BASE" public\index.html
findstr "railway.app" public\_redirects
```

## Environment Setup for Railway

When setting up in Railway Dashboard, ensure:

```
PORT = 5000 (or let Railway set it)
FLASK_ENV = production
FLASK_DEBUG = False
```

## Cloudflare Pages Build Settings

When configuring in Cloudflare:

```
Framework preset:        None
Build command:           (empty - leave blank)
Build output directory:  public
```

## Rollback Commands (If something goes wrong)

```bash
# Stop Flask locally
# Ctrl+C in Flask terminal

# Restart Flask
python convertsafe_production.py

# Check Git status
git status

# View recent commits
git log --oneline -5
```

## Monitoring Commands

```bash
# Watch Railway logs (visit dashboard and look at Logs tab):
# https://railway.app/project/YOUR-PROJECT-ID/logs

# Watch Cloudflare analytics:
# https://dash.cloudflare.com → Pages → Your Project

# Test API from different locations:
curl -v https://YOUR-RAILWAY-URL/api/health

# Check response headers:
curl -I https://YOUR-CLOUDFLARE-URL/
```

## Quick Troubleshooting

```bash
# If backend returns 502:
# 1. Check Railway logs
# 2. Verify Python version in runtime.txt
# 3. Verify requirements.txt is complete
# 4. Redeploy from Railway dashboard

# If frontend doesn't load:
# 1. Check file exists: curl https://YOUR-CLOUDFLARE-URL/index.html
# 2. Check build output: ls public/
# 3. Verify _redirects syntax
# 4. Clear Cloudflare cache: Dashboard → Caching → Purge Cache

# If CORS errors:
# 1. Check public/_redirects has API routing
# 2. Verify backend CORS is enabled (it is by default)
# 3. Check exact URL in _redirects matches Railway URL

# If file upload fails:
# 1. Test: curl -X POST https://YOUR-RAILWAY-URL/api/convert
# 2. Should get 400 (missing file), not 500 or 502
```

## Full Deployment Flow (Copy-Paste Order)

```bash
# 1. Verify locally
python convertsafe_production.py
# Check it starts without errors

# 2. Test health endpoint in new terminal
curl http://localhost:5000/api/health

# 3. Commit changes
git add .
git commit -m "Prepare for Railway + Cloudflare Pages deployment"
git push origin main

# 4. In Railway dashboard:
#    - New Project → Deploy from GitHub
#    - Select convertsafe repo
#    - Wait for deployment

# 5. Get your Railway URL from deployment page

# 6. Update public/_redirects with your Railway URL

# 7. Commit and push updated _redirects
git add public/_redirects
git commit -m "Update Railway URL in redirects"
git push origin main

# 8. In Cloudflare Pages dashboard:
#    - Create project → Connect Git
#    - Select convertsafe repo
#    - Build directory: public
#    - Wait for deployment

# 9. Verify everything works
curl https://YOUR-CLOUDFLARE-URL/
curl https://YOUR-RAILWAY-URL/api/health

# 10. Stop ngrok (you don't need it anymore!)
# Ctrl+C in ngrok terminal
```

## URLs You'll Need

Save these after deployment:

```
GitHub:       https://github.com/YOUR_USERNAME/convertsafe
Railway:      https://railway.app/project/YOUR-PROJECT-ID
Cloudflare:   https://dash.cloudflare.com/YOUR-ACCOUNT-ID/pages

Frontend URL: https://YOURNAME.pages.dev
Backend URL:  https://YOURNAME-api.railway.app
```

## Final Checklist Before Going Live

```bash
[ ] Flask runs locally without errors
[ ] Health endpoint works locally
[ ] All files committed to GitHub
[ ] Procfile is correct
[ ] runtime.txt exists
[ ] requirements.txt includes gunicorn
[ ] public/index.html exists with API_BASE logic
[ ] public/_redirects has correct Railway URL
[ ] Railway project deployed and responding
[ ] Cloudflare Pages deployed and loading
[ ] End-to-end file conversion works
[ ] No errors in browser console
[ ] Tested on mobile device
[ ] ngrok closed and not needed
```

Done! Your app is now live without ngrok! 🎉
