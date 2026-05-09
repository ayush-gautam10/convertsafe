# ngrok + Payment Webhook Testing Guide

## Test Your Payment System Locally with ngrok

This guide shows how to test Razorpay/Stripe webhooks on your local machine using ngrok.

---

## SETUP (10 minutes)

### Step 1: Start Flask server

```powershell
python convertsafe_production.py
```

### Step 2: Start ngrok tunnel (new terminal)

```powershell
ngrok http 5000
```

You'll see:
```
Forwarding: https://abcd-1234-5678.ngrok.io -> http://localhost:5000
```

### Step 3: Copy your webhook URL

**Your webhook URL:**
```
https://abcd-1234-5678.ngrok.io/api/payment/webhook
```

---

## RAZORPAY WEBHOOK TESTING

### Setup Razorpay Account

1. Go to: https://razorpay.com (India-based, ₹0 to start)
2. Sign up
3. Go to Settings → Webhooks
4. Add webhook:
   - Event: `payment.authorized` and `payment.failed`
   - URL: `https://abcd-1234-5678.ngrok.io/api/payment/webhook`
   - Secret: Copy and save

### Add Secret to Your Backend

Edit `convertsafe_production.py`:

Find the `@app.post('/api/payment/webhook')` route and add:

```python
RAZORPAY_WEBHOOK_SECRET = "your_webhook_secret_from_razorpay"

@app.post('/api/payment/webhook')
def payment_webhook():
    webhook_signature = request.headers.get('X-Razorpay-Signature')
    webhook_body = request.get_data()
    
    # Verify signature
    import hmac
    import hashlib
    
    expected_signature = hmac.new(
        RAZORPAY_WEBHOOK_SECRET.encode(),
        webhook_body,
        hashlib.sha256
    ).hexdigest()
    
    if webhook_signature != expected_signature:
        return {'error': 'Invalid signature'}, 400
    
    # Process payment
    event_data = request.json
    if event_data.get('event') == 'payment.authorized':
        payment_id = event_data['payload']['payment']['entity']['id']
        # Update user to pro tier
        
    return {'status': 'ok'}, 200
```

### Test Webhook

1. Open Razorpay Dashboard
2. Go to Test Mode → Create Order
3. Make test payment
4. Check ngrok dashboard: `http://127.0.0.1:4040`

You should see:
```
POST /api/payment/webhook 200 OK
```

---

## STRIPE WEBHOOK TESTING

### Setup Stripe Account

1. Go to: https://stripe.com (Global, instant setup)
2. Sign up
3. Go to Developers → Webhooks
4. Add endpoint:
   - URL: `https://abcd-1234-5678.ngrok.io/api/payment/webhook`
   - Events: `charge.succeeded`, `charge.failed`
5. Copy signing secret

### Add Secret to Your Backend

```python
STRIPE_WEBHOOK_SECRET = "whsec_xxx..."

@app.post('/api/payment/webhook')
def payment_webhook():
    payload = request.get_data()
    sig_header = request.headers.get('Stripe-Signature')
    
    try:
        import stripe
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return {'error': 'Invalid payload'}, 400
    except stripe.error.SignatureVerificationError:
        return {'error': 'Invalid signature'}, 400
    
    if event['type'] == 'charge.succeeded':
        # Update user to pro tier
        pass
    
    return {'status': 'ok'}, 200
```

### Test Webhook

1. Open Stripe Dashboard (Test Mode)
2. Go to Testing → Use test cards
3. Use card: `4242 4242 4242 4242`
4. Make test charge
5. Check ngrok dashboard: `http://127.0.0.1:4040`

---

## REAL-TIME DEBUGGING

### View Request Details

**In ngrok dashboard (http://127.0.0.1:4040):**

1. Click on request
2. See:
   - Headers (X-Razorpay-Signature, Stripe-Signature, etc.)
   - Body (full payment data)
   - Response (your webhook response)

### Replay Webhooks

If your webhook failed:

1. Find request in ngrok dashboard
2. Click "Replay"
3. Fix code
4. Replay again
5. See results immediately

### Check Server Logs

```powershell
# Terminal running Flask
# See logs in real-time as requests come in
```

---

## COMMON WEBHOOK ISSUES & FIXES

### "Invalid signature"

**Problem:** Signature verification fails
**Solution:**
1. Check webhook secret is correct
2. Ensure you're using the right signing key
3. Verify request body is raw (not parsed)
4. Check ngrok is passing body correctly (it does)

### "404 Not Found"

**Problem:** Webhook URL doesn't exist
**Solution:**
1. Make sure route is defined: `@app.post('/api/payment/webhook')`
2. Check Flask is running
3. Test URL manually: `curl https://your-ngrok-url/api/payment/webhook`

### "Timeout"

**Problem:** Webhook is slow
**Solution:**
1. Process webhook asynchronously (don't wait for database)
2. Return 200 immediately
3. Do heavy processing in background

### "Silent failure"

**Problem:** Webhook runs but nothing happens
**Solution:**
1. Add logging: `app.logger.info(f'Webhook received: {event_data}')`
2. Check ngrok dashboard for requests
3. Verify database updates work
4. Add status route: `@app.get('/api/payment/status')` to check

---

## WORKFLOW: Payment Integration Testing

```
1. Start Flask
   python convertsafe_production.py

2. Start ngrok
   ngrok http 5000

3. Setup payment provider webhook
   URL: https://abcd-1234-5678.ngrok.io/api/payment/webhook

4. Add webhook handler to Flask
   Route: @app.post('/api/payment/webhook')

5. Make test payment
   Payment provider → Test mode → Create order

6. Monitor ngrok dashboard
   http://127.0.0.1:4040
   See request in real-time

7. Check Flask logs
   See webhook data and processing

8. Verify database
   Check users table updated (tier upgraded)

9. Test on website
   Verify "Upgrade to Pro" button works
   Verify payment confirmation appears

10. Fix any issues
    Use ngrok replay to test again

11. Deploy to production
    See: FIREBASE_DEPLOYMENT_GUIDE.md
```

---

## WEBHOOK BEST PRACTICES

### Do's
- ✅ Return 200 immediately (don't wait for heavy processing)
- ✅ Verify signature (Razorpay/Stripe signing key)
- ✅ Handle duplicate webhooks (they can be sent twice)
- ✅ Log all webhooks (for debugging)
- ✅ Use ngrok dashboard to inspect
- ✅ Process async if needed (background jobs)

### Don'ts
- ❌ Don't trust webhook data without verification
- ❌ Don't do heavy processing in webhook (will timeout)
- ❌ Don't log sensitive data (payment tokens)
- ❌ Don't use ngrok URLs in production
- ❌ Don't ignore error responses from payment provider

---

## PRODUCTION CHECKLIST

Before deploying payment integration:

- [ ] Webhook signature verified correctly
- [ ] All events handled (success, failure, refund)
- [ ] Database updates tested with ngrok
- [ ] Error handling works
- [ ] Duplicate webhooks handled
- [ ] Timeout handling working
- [ ] Logging enabled
- [ ] Test mode payments work
- [ ] Live mode ready (in payment provider settings)

---

## EXAMPLE: Complete Payment Webhook

```python
from flask import request, jsonify
import hmac
import hashlib
from datetime import datetime, timedelta

RAZORPAY_WEBHOOK_SECRET = "your_secret_here"

@app.post('/api/payment/webhook')
def payment_webhook():
    """Handle Razorpay webhook"""
    
    # 1. Verify signature
    webhook_signature = request.headers.get('X-Razorpay-Signature')
    webhook_body = request.get_data()
    
    expected_signature = hmac.new(
        RAZORPAY_WEBHOOK_SECRET.encode(),
        webhook_body,
        hashlib.sha256
    ).hexdigest()
    
    if webhook_signature != expected_signature:
        app.logger.error(f'Invalid signature: {webhook_signature}')
        return {'error': 'Invalid signature'}, 400
    
    # 2. Parse event
    event_data = request.json
    app.logger.info(f'Webhook event: {event_data["event"]}')
    
    # 3. Handle payment success
    if event_data['event'] == 'payment.authorized':
        payment = event_data['payload']['payment']['entity']
        payment_id = payment['id']
        api_key = payment.get('notes', {}).get('api_key')
        tier = payment.get('notes', {}).get('tier')
        
        # Update user in database
        db.execute('''
            UPDATE users 
            SET tier = ?, paid_until = ?
            WHERE api_key = ?
        ''', (
            tier,
            (datetime.now() + timedelta(days=30)).isoformat(),
            api_key
        ))
        db.commit()
        
        app.logger.info(f'User {api_key} upgraded to {tier}')
        
    # 4. Handle payment failure
    elif event_data['event'] == 'payment.failed':
        app.logger.warning(f'Payment failed: {event_data}')
    
    # 5. Return 200 to acknowledge receipt
    return {'status': 'ok'}, 200
```

---

## 📊 MONITORING

### During Testing
- ngrok dashboard: `http://127.0.0.1:4040`
- Flask logs: Terminal running Flask
- Database: Check users table

### Before Production
- Test with multiple payment providers
- Test error scenarios (failed payments, refunds)
- Test high volume (webhook rate limiting)
- Verify HTTPS works (no mixed content)

---

## ✨ NEXT STEPS

1. **Test locally** (this guide)
2. **Deploy to Firebase** (FIREBASE_DEPLOYMENT_GUIDE.md)
3. **Setup live payments** (payment provider → live mode)
4. **Enable HTTPS** (automatic with Firebase)
5. **Monitor webhooks** (Cloud Console)

---

Your payment system is now testable locally with ngrok! 🚀
