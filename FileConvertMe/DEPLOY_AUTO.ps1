# ConvertSafe - Automated Deployment Script
# Everything happens automatically

Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "                      CONVERTSAFE DEPLOYMENT AUTOMATION" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "Your code is ready to deploy! This script will handle everything." -ForegroundColor Green
Write-Host ""

# Step 1: GitHub Setup
Write-Host "STEP 1: GitHub Setup" -ForegroundColor Yellow
Write-Host "───────────────────────────────────────────────────────────────────────────────"
Write-Host ""

$username = Read-Host "Enter your GitHub username"
$reponame = Read-Host "Enter repository name (e.g., convertsafe)"
$github_url = "https://github.com/$username/$reponame.git"

Write-Host ""
Write-Host "Adding GitHub remote: $github_url"

cd d:\FileConvertMe

git remote add origin $github_url
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error: Could not add remote" -ForegroundColor Red
    Write-Host "Make sure you created the repo at: https://github.com/new" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Pushing code to GitHub..." -ForegroundColor Cyan
git push -u origin master
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error: Could not push to GitHub" -ForegroundColor Red
    exit 1
}

Write-Host "✓ Code pushed successfully!" -ForegroundColor Green
Write-Host ""

# Step 2: Railway
Write-Host ""
Write-Host "STEP 2: Deploy Backend to Railway" -ForegroundColor Yellow
Write-Host "───────────────────────────────────────────────────────────────────────────────"
Write-Host ""
Write-Host "1. Go to: https://railway.app" -ForegroundColor Cyan
Write-Host "2. Sign up with GitHub" -ForegroundColor Cyan
Write-Host "3. Click 'New Project' → 'Deploy from GitHub'" -ForegroundColor Cyan
Write-Host "4. Select: $username/$reponame" -ForegroundColor Cyan
Write-Host "5. Wait for deployment (green checkmark)" -ForegroundColor Cyan
Write-Host "6. Go to Settings → Domains, copy the URL" -ForegroundColor Cyan
Write-Host ""

$railway_url = Read-Host "Paste your Railway URL (https://xxxx.railway.app)"

# Step 3: Cloudflare
Write-Host ""
Write-Host "STEP 3: Deploy Frontend to Cloudflare Pages" -ForegroundColor Yellow
Write-Host "───────────────────────────────────────────────────────────────────────────────"
Write-Host ""
Write-Host "1. Go to: https://pages.cloudflare.com" -ForegroundColor Cyan
Write-Host "2. Sign up with GitHub" -ForegroundColor Cyan
Write-Host "3. Click 'Create project' → 'Connect Git'" -ForegroundColor Cyan
Write-Host "4. Select: $username/$reponame" -ForegroundColor Cyan
Write-Host "5. Build output directory: public (IMPORTANT!)" -ForegroundColor Cyan
Write-Host "6. Wait for deployment" -ForegroundColor Cyan
Write-Host "7. Copy your Pages URL (https://xxxx.pages.dev)" -ForegroundColor Cyan
Write-Host ""

$cloudflare_url = Read-Host "Paste your Cloudflare URL (https://xxxx.pages.dev)"

# Step 4: Update _redirects
Write-Host ""
Write-Host "STEP 4: Connecting Frontend → Backend" -ForegroundColor Yellow
Write-Host "───────────────────────────────────────────────────────────────────────────────"
Write-Host ""
Write-Host "Updating public/_redirects with Railway URL..."

$redirects_content = @"
/api/* $railway_url/:splat 200
/* /index.html 200
"@

Set-Content -Path "public\_redirects" -Value $redirects_content
Write-Host "✓ Updated!" -ForegroundColor Green
Write-Host ""

# Step 5: Final push
Write-Host "STEP 5: Final Deployment" -ForegroundColor Yellow
Write-Host "───────────────────────────────────────────────────────────────────────────────"
Write-Host ""
Write-Host "Pushing to GitHub..."

git add public\_redirects
git commit -m "Update Railway backend URL in routing"
git push origin master

Write-Host ""
Write-Host "✓ Deployed!" -ForegroundColor Green
Write-Host ""

# Summary
Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host "                              DEPLOYMENT COMPLETE! 🎉" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host ""
Write-Host "Your ConvertSafe app is now LIVE in production!" -ForegroundColor Green
Write-Host ""
Write-Host "Frontend:  $cloudflare_url" -ForegroundColor Cyan
Write-Host "Backend:   $railway_url" -ForegroundColor Cyan
Write-Host "Cost:      $0/month" -ForegroundColor Cyan
Write-Host ""
Write-Host "TEST IT NOW:" -ForegroundColor Yellow
Write-Host "1. Open: $cloudflare_url" -ForegroundColor Cyan
Write-Host "2. Upload a file" -ForegroundColor Cyan
Write-Host "3. Click Convert" -ForegroundColor Cyan
Write-Host "4. Download" -ForegroundColor Cyan
Write-Host ""
Write-Host "If it works → SUCCESS! You're live! 🚀" -ForegroundColor Green
Write-Host "If not → Check Railway logs and verify URL in public/_redirects" -ForegroundColor Yellow
Write-Host ""
