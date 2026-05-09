#!/usr/bin/env powershell
<#
.SYNOPSIS
    Deploy ConvertSafe to Firebase Hosting + Cloud Run
.DESCRIPTION
    Complete deployment automation script for Firebase
.EXAMPLE
    .\deploy-firebase.ps1
#>

# Color output functions
function Write-Success { Write-Host $args[0] -ForegroundColor Green }
function Write-Error { Write-Host $args[0] -ForegroundColor Red }
function Write-Info { Write-Host $args[0] -ForegroundColor Cyan }

Write-Info "================================"
Write-Info "ConvertSafe Firebase Deployment"
Write-Info "================================"
Write-Info ""

# Step 1: Check Node.js
Write-Info "Step 1: Checking Node.js installation..."
$nodeVersion = node --version
if ($nodeVersion) {
    Write-Success "✓ Node.js found: $nodeVersion"
} else {
    Write-Error "✗ Node.js not found. Install from: https://nodejs.org/"
    exit 1
}

# Step 2: Check Firebase CLI
Write-Info "Step 2: Checking Firebase CLI..."
$firebaseVersion = firebase --version 2>$null
if ($firebaseVersion) {
    Write-Success "✓ Firebase CLI found: $firebaseVersion"
} else {
    Write-Info "Installing Firebase CLI..."
    npm install -g firebase-tools
    Write-Success "✓ Firebase CLI installed"
}

# Step 3: Create public directory
Write-Info "Step 3: Setting up public directory..."
if (-not (Test-Path "public")) {
    mkdir public | Out-Null
    Write-Success "✓ Created public/ directory"
} else {
    Write-Success "✓ public/ directory exists"
}

# Step 4: Copy HTML to public
Write-Info "Step 4: Copying website to public directory..."
if (Test-Path "convertsafe.html") {
    Copy-Item "convertsafe.html" "public\index.html" -Force
    Write-Success "✓ Copied convertsafe.html to public/index.html"
} else {
    Write-Error "✗ convertsafe.html not found"
    exit 1
}

# Step 5: Verify configuration files
Write-Info "Step 5: Verifying Firebase configuration..."
$files = @("firebase.json", ".firebaserc", "app.py", "Dockerfile")
foreach ($file in $files) {
    if (Test-Path $file) {
        Write-Success "✓ $file exists"
    } else {
        Write-Error "✗ $file not found"
    }
}

# Step 6: Firebase login
Write-Info "Step 6: Logging into Firebase..."
Write-Info "Opening browser for authentication..."
firebase login

if ($?) {
    Write-Success "✓ Firebase login successful"
} else {
    Write-Error "✗ Firebase login failed"
    exit 1
}

# Step 7: Show next steps
Write-Info ""
Write-Success "================================"
Write-Success "Setup Complete!"
Write-Success "================================"
Write-Info ""
Write-Info "Next steps:"
Write-Info ""
Write-Info "1. Create Google Cloud Project:"
Write-Info "   • Go to: https://console.cloud.google.com/"
Write-Info "   • Click 'New Project'"
Write-Info "   • Name: convertsafe"
Write-Info "   • Wait for creation"
Write-Info ""
Write-Info "2. Enable APIs in Cloud Console:"
Write-Info "   • Search: 'Cloud Run API' → Enable"
Write-Info "   • Search: 'Cloud Build API' → Enable"
Write-Info ""
Write-Info "3. Update project ID in .firebaserc:"
Write-Info "   • Edit .firebaserc"
Write-Info "   • Change 'convertsafe' to your actual project ID"
Write-Info ""
Write-Info "4. Deploy frontend:"
Write-Info "   firebase deploy --only hosting"
Write-Info ""
Write-Info "5. Deploy backend to Cloud Run:"
Write-Info "   gcloud run deploy convertsafe-api --source . --platform managed --region us-central1"
Write-Info ""
Write-Info "6. Update API URL in public/index.html"
Write-Info ""
Write-Info "For detailed instructions, see: FIREBASE_DEPLOYMENT_GUIDE.md"
Write-Info ""
