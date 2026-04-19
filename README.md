# btc-digest-
# ₿ BTC Intelligence Digest Bot

Auto-emails you a smart BTC digest whenever 3 new market-moving headlines drop.
Includes price data, whale activity, Fear & Greed, market flows, and AI entry/exit POA.

-----

## WHAT YOU GET IN EVERY EMAIL

- Live BTC price + 24h high/low/volume
- Fear & Greed Index with visual bar
- BTC Dominance + Market Flow signal
- 🐋 Whale & institutional activity (ETF flows, large transfers, dumps/accumulation)
- 📰 News filtered for HIGH IMPACT only
- 📊 AI Entry / Exit Analysis with:
  - Bullish vs Bearish signal count
  - Entry zone, TP1, TP2, Stop Loss
  - Overall bias verdict

-----

## DEPLOYMENT ON RENDER (FREE)

### STEP 1 — Create GitHub Repo

1. Go to https://github.com and sign in (or create free account)
1. Click “New Repository”
1. Name it: btc-digest
1. Set to Public
1. Click “Create repository”
1. Click “uploading an existing file”
1. Upload both files: app.py and requirements.txt
1. Click “Commit changes”

-----

### STEP 2 — Deploy on Render

1. Go to https://render.com and sign in (free account)
1. Click “New +” → select “Background Worker”
1. Connect GitHub → select your btc-digest repo
1. Fill in settings:
- Name: btc-digest
- Environment: Python 3
- Build Command: pip install -r requirements.txt
- Start Command: python app.py
1. Click “Create Background Worker”

-----

### STEP 3 — Set Environment Variables

In your Render service dashboard → click “Environment” tab → Add these:

|Key             |Value                  |
|----------------|-----------------------|
|YOUR_EMAIL      |yourname@gmail.com     |
|EMAIL_PASSWORD  |your-gmail-app-password|
|NEWS_BUNDLE_SIZE|3                      |
|CHECK_INTERVAL  |3600                   |

CHECK_INTERVAL is in seconds. 3600 = 1 hour. 1800 = 30 mins.

-----

### STEP 4 — Get Gmail App Password

1. Go to https://myaccount.google.com
1. Click “Security” in left menu
1. Under “How you sign in to Google” → click “2-Step Verification” (enable if not on)
1. Scroll to bottom → click “App passwords”
1. Select “Mail” + “Other (custom name)” → type “BTC Bot”
1. Click Generate → copy the 16-character password
1. Paste that as EMAIL_PASSWORD in Render

-----

### STEP 5 — Verify It’s Running

1. In Render dashboard → click “Logs” tab
1. You should see:
   🚀 BTC Intelligence Digest running…
   📧 Sending to: your@email.com
   [HH:MM:SS] Fetching data…
   BTC: $XX,XXX ▲ X.XX%
1. After 3 news items bundle → email fires to your inbox

-----

## CUSTOMIZATION

Edit these at top of app.py or as Render env vars:

- NEWS_BUNDLE_SIZE = 3   → change to 5 for less frequent emails
- CHECK_INTERVAL = 3600  → change to 1800 for every 30 mins

-----

## DATA SOURCES (all free, no API key needed)

- CoinGecko — BTC price, volume, market cap
- Alternative.me — Fear & Greed Index
- CryptoCompare — Whale/institutional news
- CryptoPanic — Hot BTC news filtered by impact
- CoinGecko Global — BTC dominance, market flows

-----

## TROUBLESHOOTING

Email not arriving?

- Check Gmail spam folder
- Verify App Password is correct (not your regular Gmail password)
- Check Render logs for errors

Render service stopped?

- Free tier may sleep after inactivity
- Upgrade to Render Starter ($7/mo) for always-on

Getting 429 errors?

- CoinGecko free tier has rate limits
- Increase CHECK_INTERVAL to 7200 (2 hours)