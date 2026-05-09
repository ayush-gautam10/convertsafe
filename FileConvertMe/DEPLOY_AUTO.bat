@echo off
REM ConvertSafe - Automated Deployment Script
REM This script handles everything for Railway + Cloudflare deployment

setlocal enabledelayedexpansion

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo                      CONVERTSAFE DEPLOYMENT AUTOMATION
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo Your code is ready to deploy. This script will:
echo   1. Push code to GitHub
echo   2. Deploy backend to Railway
echo   3. Deploy frontend to Cloudflare Pages
echo.

REM Step 1: Get GitHub info
echo STEP 1: GitHub Setup
echo ───────────────────────────────────────────────────────────────────────────────
echo.
set /p GITHUB_USERNAME="Enter your GitHub username: "
set /p GITHUB_REPO="Enter repository name (e.g., convertsafe): "
set GITHUB_URL=https://github.com/%GITHUB_USERNAME%/%GITHUB_REPO%.git

echo.
echo Adding GitHub remote: %GITHUB_URL%
git remote add origin %GITHUB_URL%

if errorlevel 1 (
    echo.
    echo ERROR: Could not add GitHub remote
    echo Make sure you created the repository at: https://github.com/new
    echo Then try again
    pause
    exit /b 1
)

echo.
echo ✓ Pushing code to GitHub...
git push -u origin master

if errorlevel 1 (
    echo.
    echo ERROR: Could not push to GitHub
    echo Make sure your credentials are set up
    pause
    exit /b 1
)

echo.
echo ✓ Code pushed successfully!
echo.

REM Step 2: Railway
echo.
echo STEP 2: Railway Backend Deployment
echo ───────────────────────────────────────────────────────────────────────────────
echo.
echo 1. Go to: https://railway.app
echo 2. Sign up with GitHub
echo 3. Create new project → Deploy from GitHub
echo 4. Select: %GITHUB_USERNAME%/%GITHUB_REPO%
echo 5. Wait for deployment (green checkmark)
echo 6. Click on "Deployments" tab
echo 7. Copy the URL (something like: https://xxxx.railway.app)
echo 8. Save it!
echo.
set /p RAILWAY_URL="Paste your Railway backend URL: "

REM Step 3: Cloudflare
echo.
echo STEP 3: Cloudflare Pages Frontend Deployment
echo ───────────────────────────────────────────────────────────────────────────────
echo.
echo 1. Go to: https://pages.cloudflare.com
echo 2. Sign up with GitHub
echo 3. Create project → Connect Git
echo 4. Select: %GITHUB_USERNAME%/%GITHUB_REPO%
echo 5. Build output directory: public
echo 6. Deploy
echo 7. Copy your Pages URL (something like: https://xxxx.pages.dev)
echo 8. Save it!
echo.
set /p CLOUDFLARE_URL="Paste your Cloudflare Pages URL: "

REM Step 4: Update _redirects
echo.
echo STEP 4: Updating routing file...
echo ───────────────────────────────────────────────────────────────────────────────
echo.
echo Updating public/_redirects with your Railway URL...

cd /d d:\FileConvertMe

REM Read the current _redirects
for /f "tokens=*" %%A in (public\_redirects) do set "FIRST_LINE=%%A"

REM Create new _redirects with actual Railway URL
(
    echo /api/* %RAILWAY_URL%/:splat 200
    echo /* /index.html 200
) > public\_redirects.tmp

move /y public\_redirects.tmp public\_redirects

echo ✓ Updated!
echo.

REM Step 5: Final push
echo STEP 5: Final Deployment
echo ───────────────────────────────────────────────────────────────────────────────
echo.
echo Pushing updated routing to both services...
git add public/_redirects
git commit -m "Update Railway backend URL in routing"
git push origin master

echo.
echo ✓ Deployed!
echo.

REM Final summary
echo ═══════════════════════════════════════════════════════════════════════════════
echo                              DEPLOYMENT COMPLETE! 🎉
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo Your ConvertSafe app is now live!
echo.
echo Frontend:  %CLOUDFLARE_URL%
echo Backend:   %RAILWAY_URL%
echo Cost:      $0/month
echo.
echo Next steps:
echo   1. Open %CLOUDFLARE_URL% in your browser
echo   2. Upload a file
echo   3. Click Convert
echo   4. Download
echo   5. It should work!
echo.
echo If something doesn't work:
echo   - Check Railway logs: https://railway.app (select project → Logs)
echo   - Check Cloudflare: https://pages.cloudflare.com (select project)
echo   - Verify Railway URL in public/_redirects is correct
echo.
echo Congratulations! You're live! 🚀
echo.
pause
