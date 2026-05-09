# ngrok Setup & Usage Guide

## ✅ Installation Complete

ngrok is installed at: `C:\Users\admin\ngrok\ngrok.exe`

---

## 🚀 QUICK START (2 minutes)

### Step 1: Make sure your Flask server is running

```powershell
python convertsafe_production.py
# Server should be running at http://localhost:5000
```

### Step 2: Open a new PowerShell window and expose localhost

```powershell
# Use the full path to ngrok
& "$env:USERPROFILE\ngrok\ngrok.exe" http 5000

# Or add ngrok to PATH (easier):
$env:Path += ";$env:USERPROFILE\ngrok"
ngrok http 5000
```

### Step 3: Get your public URL

You'll see output like:
```
ngrok                                                                                    (Ctrl+C to quit)

Session Status                online
Account                       xxxxxx
Version                        3.39.1
Region                         United States (us)
Latency                        34ms
Web Interface                  http://127.0.0.1:4040

Forwarding                     https://abcd-1234-5678.ngrok.io -> http://localhost:5000
Forwarding                     http://abcd-1234-5678.ngrok.io -> http://localhost:5000

Connections                    ttl     opn     dl      in      out
                               0       0       0       0B      0B
```

**Copy this URL:** `https://abcd-1234-5678.ngrok.io`

---

## 🌐 USE YOUR PUBLIC URL

### Access Your Site From Anywhere
```
https://abcd-1234-5678.ngrok.io
```

This URL:
- ✅ Works from any device (phone, tablet, other computer)
- ✅ Works from anywhere (office, home, other networks)
- ✅ Shows real-time connections in terminal
- ⚠️ Changes every time you restart ngrok (free tier)

---

## 📊 NGROK WEB DASHBOARD

While ngrok is running, view requests:

```
http://127.0.0.1:4040
```

Shows:
- All HTTP/HTTPS requests
- Request/response headers
- Request body
- Response status
- Latency
- Request inspector

---

## 💡 COMMON COMMANDS

### Expose port 5000
```powershell
ngrok http 5000
```

### Expose with custom subdomain (Pro feature)
```powershell
ngrok http -subdomain=convertsafe 5000
# URL: https://convertsafe.ngrok.io
```

### Expose on specific hostname
```powershell
ngrok http localhost:5000
```

### Show ngrok version
```powershell
ngrok --version
```

### View ngrok help
```powershell
ngrok http --help
```

### Run in background with log file
```powershell
ngrok http 5000 --log=ngrok.log
```

---

## 🔧 SETUP PERMANENT ACCESS (Add to PATH)

### Option 1: Add to User PATH (Recommended)

```powershell
# Run this once
[Environment]::SetEnvironmentVariable("Path", $env:Path + ";$env:USERPROFILE\ngrok", [EnvironmentVariableTarget]::User)

# Close and reopen PowerShell, then:
ngrok http 5000
```

### Option 2: Create Alias in PowerShell Profile

Edit your PowerShell profile:
```powershell
notepad $PROFILE
```

Add this line:
```powershell
Set-Alias ngrok "$env:USERPROFILE\ngrok\ngrok.exe"
```

Save and reload PowerShell:
```powershell
& $PROFILE
```

Now you can use:
```powershell
ngrok http 5000
```

---

## 📋 REAL-WORLD EXAMPLES

### Example 1: Share your site with a friend

**Your terminal:**
```powershell
ngrok http 5000
```

**Output:**
```
Forwarding: https://abcd-1234-5678.ngrok.io -> http://localhost:5000
```

**Send to friend:**
```
Check out my file converter: https://abcd-1234-5678.ngrok.io
```

Friend opens link → sees your live app! ✅

---

### Example 2: Test on mobile device

**Your computer running:**
```powershell
ngrok http 5000
```

**On your phone:**
1. Connect to WiFi (same network or any network)
2. Open browser
3. Go to: `https://abcd-1234-5678.ngrok.io`
4. Upload file
5. Test conversions on mobile

---

### Example 3: Test payment webhooks locally

**Terminal 1 (Flask server):**
```powershell
python convertsafe_production.py
```

**Terminal 2 (ngrok tunnel):**
```powershell
ngrok http 5000
```

**Webhook URL for Razorpay/Stripe:**
```
https://abcd-1234-5678.ngrok.io/api/payment/webhook
```

Payments now hit your local server! ✅

---

## ⚙️ AUTHENTICATION (Optional but Recommended)

### Create ngrok account for stability

1. Go to: https://dashboard.ngrok.com/
2. Sign up (free)
3. Copy your auth token
4. Add to ngrok:

```powershell
ngrok config add-authtoken YOUR_AUTH_TOKEN_HERE
```

**Benefits:**
- URLs last longer
- 60 connections/minute (vs 20 for free)
- Custom subdomains
- Better reliability

---

## 🔒 SECURITY CONSIDERATIONS

### ngrok exposes localhost publicly!

⚠️ **Important:**
- Anyone with the URL can access your server
- URLs are somewhat random (hard to guess)
- Only share URL with people you trust
- ngrok is temporary (URLs change on restart)

### Production Use
- Use **Firebase Hosting + Cloud Run** instead (see FIREBASE_DEPLOYMENT_GUIDE.md)
- ngrok is for **testing & development only**

---

## 🐛 TROUBLESHOOTING

### "ngrok.exe not found"

Check installation:
```powershell
Test-Path "$env:USERPROFILE\ngrok\ngrok.exe"
```

If false, reinstall:
```powershell
$ngrokDir = "$env:USERPROFILE\ngrok"
New-Item -ItemType Directory -Path $ngrokDir -Force | Out-Null
Invoke-WebRequest -Uri "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip" -OutFile "$env:TEMP\ngrok.zip"
Expand-Archive "$env:TEMP\ngrok.zip" -DestinationPath $ngrokDir -Force
& "$env:USERPROFILE\ngrok\ngrok.exe" --version
```

### "Address already in use"

Flask server crashed but port still locked:
```powershell
netstat -ano | findstr :5000
taskkill /PID <PID> /F
python convertsafe_production.py
```

### "Connection refused"

Make sure Flask server is running:
```powershell
curl http://localhost:5000/api/health
# Should return JSON
```

### "Too many connections"

You hit rate limit (20 requests/minute free tier):
- Wait a minute, OR
- Sign up for ngrok account (higher limits)

### URL changes every restart

This is normal for free tier!
- Sign up for ngrok account to get persistent URLs
- Or use custom subdomains (Pro feature)

---

## 🎯 COMMON WORKFLOWS

### Workflow 1: Testing Locally Before Deploy

```powershell
# Terminal 1
python convertsafe_production.py

# Terminal 2
ngrok http 5000

# Share public URL with testers
# Get feedback
# Fix issues
# Deploy to Firebase when ready
```

### Workflow 2: Testing Webhooks

```powershell
# Terminal 1
python convertsafe_production.py

# Terminal 2
ngrok http 5000

# In Razorpay/Stripe settings:
# Webhook URL = https://abcd-1234-5678.ngrok.io/api/payment/webhook

# Make test payment in dashboard
# See request in ngrok dashboard (http://127.0.0.1:4040)
# Debug webhook handler
```

### Workflow 3: Mobile Testing

```powershell
# Terminal 1
python convertsafe_production.py

# Terminal 2
ngrok http 5000

# On phone:
# Open: https://abcd-1234-5678.ngrok.io
# Test file conversions
# Test responsiveness
```

---

## 📈 NGROK DASHBOARD

View all activity:
```
http://127.0.0.1:4040
```

Shows:
- **HTTP Requests** - See every request/response
- **Inspector** - Debug headers, body, response
- **Replay** - Resend requests
- **Real-time stats** - Connections, latency
- **Tunnels** - All active tunnels

Perfect for debugging API issues!

---

## 🆚 ngrok vs Firebase Hosting

| Feature | ngrok | Firebase |
|---------|-------|----------|
| **Setup time** | 2 minutes | 30 minutes |
| **Duration** | Temporary | Permanent |
| **Cost** | Free | Free |
| **URL** | Changes on restart | Permanent |
| **Use case** | Testing, development | Production |
| **Stability** | Good for testing | Production-grade |
| **Custom domain** | Pro feature | Easy setup |

**Recommendation:**
- **Testing & development:** Use ngrok (this guide)
- **Production:** Use Firebase Hosting + Cloud Run (see FIREBASE_DEPLOYMENT_GUIDE.md)

---

## ✨ NEXT STEPS

### Today
1. Keep Flask server running
2. Start ngrok tunnel
3. Share public URL with testers
4. Get feedback

### This Week
1. Fix any issues from testing
2. Add payment integration
3. Test webhooks with ngrok

### For Production
1. Follow FIREBASE_DEPLOYMENT_GUIDE.md
2. Deploy to Firebase + Cloud Run
3. Setup custom domain
4. Remove ngrok dependency

---

## 📚 QUICK REFERENCE

```powershell
# View this guide
type NGROK_SETUP.md

# Check installation
ngrok --version

# Start tunnel to port 5000
ngrok http 5000

# Start with auth token
ngrok config add-authtoken YOUR_TOKEN

# View dashboard
# Open: http://127.0.0.1:4040

# View ngrok help
ngrok --help
ngrok http --help

# Stop tunnel
# Press Ctrl+C in terminal
```

---

## 🎉 YOU'RE READY!

Your app is now publicly accessible via ngrok.

**Next:**
1. Keep both terminals running (Flask + ngrok)
2. Share the ngrok URL with testers
3. Monitor requests in ngrok dashboard (127.0.0.1:4040)
4. Fix bugs as needed
5. When ready for production, deploy to Firebase

---

**Happy testing!** 🚀
