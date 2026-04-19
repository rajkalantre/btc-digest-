import requests
import smtplib
import os
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

# ============================================

# CONFIG — set these as Environment Variables

# ============================================

YOUR_EMAIL = os.environ.get(“YOUR_EMAIL”)
EMAIL_PASSWORD = os.environ.get(“EMAIL_PASSWORD”)
NEWS_BUNDLE_SIZE = int(os.environ.get(“NEWS_BUNDLE_SIZE”, “3”))
CHECK_INTERVAL = int(os.environ.get(“CHECK_INTERVAL”, “3600”))

stored_news = []

# ============================================

# 1. BTC PRICE + 24H DATA

# ============================================

def get_btc_price():
try:
url = “https://api.coingecko.com/api/v3/coins/bitcoin?localization=false&tickers=false&market_data=true&community_data=false&developer_data=false”
r = requests.get(url, timeout=10).json()
md = r[“market_data”]
price = md[“current_price”][“usd”]
change_24h = round(md[“price_change_percentage_24h”], 2)
high_24h = md[“high_24h”][“usd”]
low_24h = md[“low_24h”][“usd”]
volume = md[“total_volume”][“usd”]
market_cap = md[“market_cap”][“usd”]
return {
“price”: price,
“price_fmt”: f”{price:,.0f}”,
“change_24h”: change_24h,
“high_24h”: f”{high_24h:,.0f}”,
“low_24h”: f”{low_24h:,.0f}”,
“volume”: f”{volume/1e9:.2f}B”,
“market_cap”: f”{market_cap/1e12:.2f}T”,
“arrow”: “▲” if change_24h >= 0 else “▼”,
“color”: “#00c853” if change_24h >= 0 else “#ff1744”
}
except Exception as e:
print(f”Price error: {e}”)
return {“price”: 0, “price_fmt”: “N/A”, “change_24h”: 0,
“high_24h”: “N/A”, “low_24h”: “N/A”, “volume”: “N/A”,
“market_cap”: “N/A”, “arrow”: “—”, “color”: “#888”}

# ============================================

# 2. FEAR & GREED INDEX

# ============================================

def get_fear_greed():
try:
r = requests.get(“https://api.alternative.me/fng/?limit=1”, timeout=10).json()
val = int(r[“data”][0][“value”])
label = r[“data”][0][“value_classification”]
if val <= 25:
color = “#ff1744”
emoji = “😱”
elif val <= 45:
color = “#ff6d00”
emoji = “😨”
elif val <= 55:
color = “#ffc400”
emoji = “😐”
elif val <= 75:
color = “#00c853”
emoji = “😊”
else:
color = “#00e676”
emoji = “🤑”
return {“value”: val, “label”: label, “color”: color, “emoji”: emoji}
except Exception as e:
print(f”Fear/Greed error: {e}”)
return {“value”: 50, “label”: “Neutral”, “color”: “#ffc400”, “emoji”: “😐”}

# ============================================

# 3. WHALE ALERT — large on-chain moves

# ============================================

def get_whale_data():
try:
# Using CryptoCompare social/news as whale proxy (free)
url = “https://min-api.cryptocompare.com/data/v2/news/?categories=BTC&excludeCategories=Sponsored&lang=EN”
r = requests.get(url, timeout=10).json()
items = r.get(“Data”, [])[:20]

```
    whale_keywords = [
        "whale", "transfer", "moved", "exchange inflow", "exchange outflow",
        "large transaction", "billion", "million btc", "miner", "selling",
        "dumping", "dump", "accumulation", "accumulating", "etf inflow",
        "etf outflow", "blackrock", "microstrategy", "strategy", "institutional"
    ]

    whale_news = []
    for item in items:
        title_lower = item["title"].lower()
        body_lower = item.get("body", "").lower()[:200]
        if any(kw in title_lower or kw in body_lower for kw in whale_keywords):
            whale_news.append({
                "title": item["title"],
                "url": item["url"],
                "source": item.get("source_info", {}).get("name", "Unknown"),
                "published": datetime.utcfromtimestamp(item["published_on"]).strftime("%Y-%m-%d %H:%M")
            })
    return whale_news[:4]
except Exception as e:
    print(f"Whale data error: {e}")
    return []
```

# ============================================

# 4. BTC NEWS from CryptoPanic

# ============================================

def get_btc_news():
try:
url = “https://cryptopanic.com/api/free/v1/posts/?auth_token=free&currencies=BTC&kind=news&public=true&filter=hot”
r = requests.get(url, timeout=10).json()
results = r.get(“results”, [])[:10]

```
    high_impact_keywords = [
        "sec", "etf", "blackrock", "federal reserve", "fed", "rate",
        "liquidat", "whale", "billion", "million", "hack", "ban",
        "regulate", "trump", "government", "reserve", "war", "ceasefire",
        "dump", "crash", "rally", "breakout", "halving", "miner"
    ]

    high_impact = []
    regular = []
    for item in results:
        title_lower = item["title"].lower()
        if any(kw in title_lower for kw in high_impact_keywords):
            high_impact.append({
                "title": item["title"],
                "url": item["url"],
                "source": item.get("source", {}).get("title", "Unknown"),
                "published": item.get("published_at", "")[:16].replace("T", " "),
                "impact": "HIGH"
            })
        else:
            regular.append({
                "title": item["title"],
                "url": item["url"],
                "source": item.get("source", {}).get("title", "Unknown"),
                "published": item.get("published_at", "")[:16].replace("T", " "),
                "impact": "NORMAL"
            })

    combined = high_impact + regular
    return combined[:5]
except Exception as e:
    print(f"News error: {e}")
    return []
```

# ============================================

# 5. MARKET FLOW ANALYSIS

# ============================================

def get_market_flows():
try:
# BTC dominance + altcoin sentiment from CoinGecko
url = “https://api.coingecko.com/api/v3/global”
r = requests.get(url, timeout=10).json()[“data”]
btc_dom = round(r[“market_cap_percentage”][“btc”], 1)
total_vol = r[“total_volume”][“usd”]
defi_vol = r.get(“defi_volume_24h_usd”, 0)

```
    # Funding rate signal via open interest proxy
    flow_signal = "NEUTRAL"
    flow_color = "#ffc400"
    flow_desc = "Market is consolidating. Watch for breakout direction."

    if btc_dom > 60:
        flow_signal = "BTC DOMINANCE HIGH"
        flow_color = "#f7931a"
        flow_desc = "Capital rotating INTO Bitcoin. Altcoins bleeding. BTC accumulation phase."
    elif btc_dom < 52:
        flow_signal = "ALTSEASON RISK"
        flow_color = "#7c4dff"
        flow_desc = "Capital rotating OUT of Bitcoin into alts. BTC may lose momentum short-term."

    return {
        "btc_dominance": btc_dom,
        "total_volume": f"${total_vol/1e9:.1f}B",
        "flow_signal": flow_signal,
        "flow_color": flow_color,
        "flow_desc": flow_desc
    }
except Exception as e:
    print(f"Market flows error: {e}")
    return {"btc_dominance": "N/A", "total_volume": "N/A",
            "flow_signal": "N/A", "flow_color": "#888",
            "flow_desc": "Data unavailable"}
```

# ============================================

# 6. AI-POWERED POA ANALYSIS

# ============================================

def get_poa_analysis(price_data, fear_greed, flows, whale_news, news_items):
price = price_data[“price”]
fg = fear_greed[“value”]
change = price_data[“change_24h”]

```
# Determine market condition
bullish_signals = 0
bearish_signals = 0
signal_notes = []

# Price action
if change > 3:
    bullish_signals += 2
    signal_notes.append("Strong 24h pump (+{:.1f}%)".format(change))
elif change > 0:
    bullish_signals += 1
    signal_notes.append("Mild positive momentum")
elif change < -3:
    bearish_signals += 2
    signal_notes.append("Heavy selling pressure ({:.1f}%)".format(change))
else:
    bearish_signals += 1
    signal_notes.append("Mild bearish pressure")

# Fear & Greed
if fg <= 25:
    bullish_signals += 1
    signal_notes.append("Extreme Fear = historically good buy zone")
elif fg >= 75:
    bearish_signals += 1
    signal_notes.append("Extreme Greed = consider taking profits")

# BTC dominance
if isinstance(flows["btc_dominance"], (int, float)):
    if flows["btc_dominance"] > 60:
        bullish_signals += 1
        signal_notes.append("High BTC dominance = capital flowing in")
    elif flows["btc_dominance"] < 52:
        bearish_signals += 1
        signal_notes.append("Low BTC dominance = capital rotating out")

# Whale activity scan
whale_selling = any(kw in str(whale_news).lower() for kw in ["sell", "dump", "outflow", "transfer to exchange"])
whale_buying = any(kw in str(whale_news).lower() for kw in ["buy", "accumul", "inflow", "blackrock", "etf inflow"])

if whale_buying:
    bullish_signals += 2
    signal_notes.append("Whale/institutional buying detected")
if whale_selling:
    bearish_signals += 2
    signal_notes.append("⚠️ Large outflows / whale selling detected")

# Price zone
if price >= 76000:
    zone = "RESISTANCE"
    zone_color = "#ff6d00"
    entry = "WAIT — price at major resistance. Don't chase."
    entry_zone = f"${price*0.98:,.0f} – ${price*0.985:,.0f}"
    sl = f"${price*0.965:,.0f}"
    tp1 = f"${price*1.025:,.0f}"
    tp2 = f"${price*1.05:,.0f}"
    bias = "CAUTIOUS LONG / WAIT FOR PULLBACK"
    bias_color = "#ff6d00"
elif price >= 73000:
    zone = "NO MAN'S LAND"
    zone_color = "#ffc400"
    entry = "Risky zone to enter. Wait for either dip to support or confirmed breakout."
    entry_zone = f"${72000:,} – ${73000:,}"
    sl = f"${70500:,}"
    tp1 = f"${76000:,}"
    tp2 = f"${78000:,}"
    bias = "NEUTRAL — WAIT FOR SETUP"
    bias_color = "#ffc400"
elif price >= 70000:
    zone = "SUPPORT ZONE"
    zone_color = "#00c853"
    entry = "Good R:R zone. Look for bounce confirmation candle before entering."
    entry_zone = f"${70000:,} – ${71500:,}"
    sl = f"${68500:,}"
    tp1 = f"${74000:,}"
    tp2 = f"${76000:,}"
    bias = "BULLISH — BUY THE DIP"
    bias_color = "#00c853"
elif price >= 67000:
    zone = "STRONG SUPPORT"
    zone_color = "#00e676"
    entry = "High-conviction buy zone. Historically BTC bounces hard from here."
    entry_zone = f"${67000:,} – ${68500:,}"
    sl = f"${65000:,}"
    tp1 = f"${70000:,}"
    tp2 = f"${74000:,}"
    bias = "STRONG BUY ZONE"
    bias_color = "#00e676"
else:
    zone = "DANGER ZONE"
    zone_color = "#ff1744"
    entry = "Below all key supports. STAY OUT. Risk of cascade to $60K."
    entry_zone = "DO NOT ENTER"
    sl = "N/A"
    tp1 = "Wait for $67K reclaim"
    tp2 = "Then reassess"
    bias = "DO NOT BUY"
    bias_color = "#ff1744"

# Final verdict
net = bullish_signals - bearish_signals
if net >= 3:
    verdict = "🟢 STRONG BUY SIGNAL"
    verdict_color = "#00e676"
    verdict_desc = "Multiple bullish confluences. High probability long setup."
elif net >= 1:
    verdict = "🟡 MILD BUY SIGNAL"
    verdict_color = "#ffc400"
    verdict_desc = "More bullish than bearish. Proceed with caution and tight SL."
elif net == 0:
    verdict = "⚪ NEUTRAL — WAIT"
    verdict_color = "#888"
    verdict_desc = "Mixed signals. No clear edge. Best to wait for confirmation."
elif net >= -2:
    verdict = "🟠 MILD SELL PRESSURE"
    verdict_color = "#ff6d00"
    verdict_desc = "Bearish signals building. Reduce exposure or hold cash."
else:
    verdict = "🔴 STRONG BEARISH SIGNAL"
    verdict_color = "#ff1744"
    verdict_desc = "Multiple bearish confluences. Avoid longs. Consider exit."

return {
    "zone": zone,
    "zone_color": zone_color,
    "entry": entry,
    "entry_zone": entry_zone,
    "sl": sl,
    "tp1": tp1,
    "tp2": tp2,
    "bias": bias,
    "bias_color": bias_color,
    "verdict": verdict,
    "verdict_color": verdict_color,
    "verdict_desc": verdict_desc,
    "signals": signal_notes,
    "bull": bullish_signals,
    "bear": bearish_signals
}
```

# ============================================

# 7. BUILD & SEND EMAIL

# ============================================

def send_digest_email(price_data, fear_greed, flows, whale_news, news_items, poa):
now = datetime.utcnow().strftime(”%B %d, %Y · %H:%M UTC”)
subject = f”₿ BTC Digest — ${price_data[‘price_fmt’]} {price_data[‘arrow’]} {price_data[‘change_24h’]}% · {poa[‘verdict’]}”

```
# Build news rows
news_rows = ""
for n in news_items:
    impact_badge = ""
    if n.get("impact") == "HIGH":
        impact_badge = '<span style="background:#ff1744;color:#fff;font-size:9px;padding:2px 6px;border-radius:4px;margin-left:6px;vertical-align:middle;">HIGH IMPACT</span>'
    news_rows += f"""
    <tr>
      <td style="padding:14px 0;border-bottom:1px solid #2a2a2a;">
        <a href="{n['url']}" style="color:#ffffff;text-decoration:none;font-size:14px;font-weight:500;line-height:1.4;">
          {n['title']}{impact_badge}
        </a>
        <div style="margin-top:5px;">
          <span style="color:#f7931a;font-size:11px;">{n['source']}</span>
          <span style="color:#555;font-size:11px;"> · {n['published']}</span>
        </div>
      </td>
    </tr>"""

# Build whale rows
whale_rows = ""
for w in whale_news[:3]:
    whale_rows += f"""
    <tr>
      <td style="padding:12px 0;border-bottom:1px solid #2a2a2a;">
        <div style="display:flex;align-items:flex-start;">
          <span style="font-size:18px;margin-right:8px;">🐋</span>
          <div>
            <a href="{w['url']}" style="color:#ffffff;text-decoration:none;font-size:13px;font-weight:500;">{w['title']}</a>
            <div style="margin-top:4px;">
              <span style="color:#7c4dff;font-size:11px;">{w['source']}</span>
              <span style="color:#555;font-size:11px;"> · {w['published']}</span>
            </div>
          </div>
        </div>
      </td>
    </tr>"""

if not whale_rows:
    whale_rows = '<tr><td style="padding:12px 0;color:#555;font-size:13px;">No major whale movements detected this cycle.</td></tr>'

# Build signals list
signals_html = ""
for s in poa["signals"]:
    icon = "🟢" if any(w in s.lower() for w in ["bull", "buy", "positive", "good", "inflow", "fear", "dominance"]) else "🔴"
    signals_html += f'<div style="padding:5px 0;font-size:13px;color:#ccc;">{icon} {s}</div>'

# Fear greed bar width
fg_width = fear_greed["value"]

html = f"""<!DOCTYPE html>
```

<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background-color:#0a0a0a;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
<div style="max-width:620px;margin:0 auto;padding:20px;">

  <!-- HEADER -->

  <div style="background:linear-gradient(135deg,#1a1a1a 0%,#0f0f0f 100%);border-radius:16px;padding:28px;margin-bottom:16px;border:1px solid #2a2a2a;text-align:center;">
    <div style="font-size:32px;margin-bottom:4px;">₿</div>
    <h1 style="margin:0;font-size:22px;font-weight:700;color:#f7931a;letter-spacing:1px;">BTC INTELLIGENCE DIGEST</h1>
    <p style="margin:6px 0 0 0;color:#555;font-size:12px;letter-spacing:2px;">{now}</p>
  </div>

  <!-- PRICE CARD -->

  <div style="background:linear-gradient(135deg,#1a1a1a 0%,#111 100%);border-radius:16px;padding:28px;margin-bottom:16px;border:1px solid #2a2a2a;">
    <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;">
      <div>
        <p style="margin:0 0 4px 0;color:#555;font-size:12px;letter-spacing:2px;text-transform:uppercase;">Bitcoin / USD</p>
        <div style="font-size:48px;font-weight:800;color:#ffffff;line-height:1;">${price_data['price_fmt']}</div>
        <div style="margin-top:8px;font-size:22px;font-weight:600;color:{price_data['color']};">
          {price_data['arrow']} {price_data['change_24h']}% <span style="font-size:13px;color:#555;">(24h)</span>
        </div>
      </div>
      <div style="text-align:right;margin-top:8px;">
        <div style="background:#1e1e1e;border-radius:10px;padding:12px 16px;border:1px solid #2a2a2a;">
          <div style="color:#555;font-size:10px;letter-spacing:1px;margin-bottom:8px;">24H RANGE</div>
          <div style="color:#00c853;font-size:13px;font-weight:600;">H: ${price_data['high_24h']}</div>
          <div style="color:#ff1744;font-size:13px;font-weight:600;margin-top:4px;">L: ${price_data['low_24h']}</div>
        </div>
      </div>
    </div>

```
<!-- STATS ROW -->
<div style="display:flex;gap:12px;margin-top:20px;flex-wrap:wrap;">
  <div style="flex:1;min-width:120px;background:#111;border-radius:8px;padding:12px;border:1px solid #222;text-align:center;">
    <div style="color:#555;font-size:10px;letter-spacing:1px;margin-bottom:4px;">VOLUME 24H</div>
    <div style="color:#fff;font-size:15px;font-weight:700;">${price_data['volume']}</div>
  </div>
  <div style="flex:1;min-width:120px;background:#111;border-radius:8px;padding:12px;border:1px solid #222;text-align:center;">
    <div style="color:#555;font-size:10px;letter-spacing:1px;margin-bottom:4px;">MARKET CAP</div>
    <div style="color:#fff;font-size:15px;font-weight:700;">${price_data['market_cap']}</div>
  </div>
  <div style="flex:1;min-width:120px;background:#111;border-radius:8px;padding:12px;border:1px solid #222;text-align:center;">
    <div style="color:#555;font-size:10px;letter-spacing:1px;margin-bottom:4px;">BTC DOMINANCE</div>
    <div style="color:#f7931a;font-size:15px;font-weight:700;">{flows['btc_dominance']}%</div>
  </div>
</div>
```

  </div>

  <!-- FEAR & GREED -->

  <div style="background:#1a1a1a;border-radius:16px;padding:24px;margin-bottom:16px;border:1px solid #2a2a2a;">
    <p style="margin:0 0 12px 0;color:#555;font-size:11px;letter-spacing:2px;text-transform:uppercase;">Fear & Greed Index</p>
    <div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
      <div style="font-size:40px;">{fear_greed['emoji']}</div>
      <div style="flex:1;">
        <div style="background:#111;border-radius:100px;height:10px;overflow:hidden;margin-bottom:8px;">
          <div style="width:{fg_width}%;height:100%;background:linear-gradient(90deg,#ff1744,#ff6d00,#ffc400,#00c853,#00e676);border-radius:100px;"></div>
        </div>
        <div style="display:flex;justify-content:space-between;">
          <span style="font-size:11px;color:#555;">Extreme Fear</span>
          <span style="font-size:16px;font-weight:700;color:{fear_greed['color']};">{fear_greed['value']} — {fear_greed['label']}</span>
          <span style="font-size:11px;color:#555;">Extreme Greed</span>
        </div>
      </div>
    </div>
  </div>

  <!-- MARKET FLOW -->

  <div style="background:#1a1a1a;border-radius:16px;padding:24px;margin-bottom:16px;border:1px solid #2a2a2a;">
    <p style="margin:0 0 12px 0;color:#555;font-size:11px;letter-spacing:2px;text-transform:uppercase;">Market Flow Signal</p>
    <div style="background:#111;border-left:4px solid {flows['flow_color']};border-radius:0 8px 8px 0;padding:14px 16px;">
      <div style="font-size:14px;font-weight:700;color:{flows['flow_color']};margin-bottom:6px;">{flows['flow_signal']}</div>
      <div style="font-size:13px;color:#aaa;">{flows['flow_desc']}</div>
      <div style="margin-top:8px;font-size:12px;color:#555;">Total Market Volume: {flows['total_volume']}</div>
    </div>
  </div>

  <!-- WHALE ACTIVITY -->

  <div style="background:#1a1a1a;border-radius:16px;padding:24px;margin-bottom:16px;border:1px solid #2a2a2a;">
    <p style="margin:0 0 4px 0;color:#555;font-size:11px;letter-spacing:2px;text-transform:uppercase;">🐋 Whale & Institutional Activity</p>
    <p style="margin:0 0 16px 0;color:#444;font-size:11px;">Large inflows/outflows that can move price</p>
    <table style="width:100%;border-collapse:collapse;">
      {whale_rows}
    </table>
  </div>

  <!-- MARKET NEWS -->

  <div style="background:#1a1a1a;border-radius:16px;padding:24px;margin-bottom:16px;border:1px solid #2a2a2a;">
    <p style="margin:0 0 4px 0;color:#555;font-size:11px;letter-spacing:2px;text-transform:uppercase;">📰 Market Moving News</p>
    <p style="margin:0 0 16px 0;color:#444;font-size:11px;">Filtered for price-action relevance</p>
    <table style="width:100%;border-collapse:collapse;">
      {news_rows}
    </table>
  </div>

  <!-- POA ANALYSIS -->

  <div style="background:linear-gradient(135deg,#1a1a1a 0%,#0f0f0f 100%);border-radius:16px;padding:24px;margin-bottom:16px;border:1px solid {poa['verdict_color']}44;">

```
<p style="margin:0 0 16px 0;color:#555;font-size:11px;letter-spacing:2px;text-transform:uppercase;">📊 AI Entry / Exit Analysis</p>

<!-- VERDICT BADGE -->
<div style="background:{poa['verdict_color']}15;border:1px solid {poa['verdict_color']}44;border-radius:10px;padding:16px;margin-bottom:20px;text-align:center;">
  <div style="font-size:20px;font-weight:800;color:{poa['verdict_color']};">{poa['verdict']}</div>
  <div style="font-size:13px;color:#aaa;margin-top:6px;">{poa['verdict_desc']}</div>
</div>

<!-- SIGNAL BREAKDOWN -->
<div style="margin-bottom:20px;">
  <div style="display:flex;gap:12px;margin-bottom:12px;flex-wrap:wrap;">
    <div style="flex:1;min-width:100px;background:#0d2818;border:1px solid #00c85344;border-radius:8px;padding:12px;text-align:center;">
      <div style="font-size:24px;font-weight:800;color:#00c853;">{poa['bull']}</div>
      <div style="font-size:11px;color:#00c853;">Bullish Signals</div>
    </div>
    <div style="flex:1;min-width:100px;background:#1a0d0d;border:1px solid #ff174444;border-radius:8px;padding:12px;text-align:center;">
      <div style="font-size:24px;font-weight:800;color:#ff1744;">{poa['bear']}</div>
      <div style="font-size:11px;color:#ff1744;">Bearish Signals</div>
    </div>
  </div>
  {signals_html}
</div>

<!-- ZONE -->
<div style="background:#111;border-radius:10px;padding:16px;margin-bottom:16px;border:1px solid #222;">
  <div style="font-size:11px;color:#555;letter-spacing:1px;margin-bottom:6px;">CURRENT ZONE</div>
  <div style="font-size:16px;font-weight:700;color:{poa['zone_color']};">{poa['zone']}</div>
  <div style="font-size:13px;color:#aaa;margin-top:6px;">{poa['entry']}</div>
</div>

<!-- ENTRY / EXIT TABLE -->
<table style="width:100%;border-collapse:collapse;">
  <tr>
    <td style="padding:10px;background:#0d1a0d;border-radius:8px 0 0 8px;border:1px solid #00c85322;text-align:center;width:33%;">
      <div style="font-size:10px;color:#555;letter-spacing:1px;margin-bottom:4px;">ENTRY ZONE</div>
      <div style="font-size:13px;font-weight:700;color:#00c853;">{poa['entry_zone']}</div>
    </td>
    <td style="padding:2px;"></td>
    <td style="padding:10px;background:#1a1a0d;border-radius:0;border:1px solid #ffc40022;text-align:center;width:33%;">
      <div style="font-size:10px;color:#555;letter-spacing:1px;margin-bottom:4px;">TARGET 1 / 2</div>
      <div style="font-size:12px;font-weight:700;color:#ffc400;">{poa['tp1']}</div>
      <div style="font-size:11px;color:#888;margin-top:2px;">{poa['tp2']}</div>
    </td>
    <td style="padding:2px;"></td>
    <td style="padding:10px;background:#1a0d0d;border-radius:0 8px 8px 0;border:1px solid #ff174422;text-align:center;width:33%;">
      <div style="font-size:10px;color:#555;letter-spacing:1px;margin-bottom:4px;">STOP LOSS</div>
      <div style="font-size:13px;font-weight:700;color:#ff1744;">{poa['sl']}</div>
    </td>
  </tr>
</table>

<!-- BIAS -->
<div style="margin-top:16px;background:{poa['bias_color']}15;border-radius:8px;padding:12px;text-align:center;">
  <span style="font-size:13px;font-weight:700;color:{poa['bias_color']};letter-spacing:1px;">OVERALL BIAS: {poa['bias']}</span>
</div>
```

  </div>

  <!-- FOOTER -->

  <div style="text-align:center;padding:16px;">
    <p style="color:#333;font-size:11px;margin:0;">Auto-digest by BTC Intelligence Bot</p>
    <p style="color:#333;font-size:10px;margin:4px 0 0 0;">Not financial advice · Do your own research</p>
  </div>

</div>
</body>
</html>"""

```
msg = MIMEMultipart("alternative")
msg["Subject"] = subject
msg["From"] = YOUR_EMAIL
msg["To"] = YOUR_EMAIL
msg.attach(MIMEText("Open in HTML viewer for best experience.", "plain"))
msg.attach(MIMEText(html, "html"))

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(YOUR_EMAIL, EMAIL_PASSWORD)
    server.sendmail(YOUR_EMAIL, YOUR_EMAIL, msg.as_string())
print(f"✅ Email sent: {subject}")
```

# ============================================

# MAIN LOOP

# ============================================

def run():
global stored_news
print(“🚀 BTC Intelligence Digest running…”)
print(f”📧 Sending to: {YOUR_EMAIL}”)
print(f”⏱  Check interval: {CHECK_INTERVAL}s | Bundle size: {NEWS_BUNDLE_SIZE}”)

```
while True:
    try:
        print(f"\n[{datetime.utcnow().strftime('%H:%M:%S')}] Fetching data...")

        price_data = get_btc_price()
        fear_greed = get_fear_greed()
        flows = get_market_flows()
        whale_news = get_whale_data()
        news = get_btc_news()

        print(f"BTC: ${price_data['price_fmt']} {price_data['arrow']} {price_data['change_24h']}%")
        print(f"Fear/Greed: {fear_greed['value']} ({fear_greed['label']})")
        print(f"News fetched: {len(news)} | Whale signals: {len(whale_news)}")

        # Bundle new unique headlines
        for item in news:
            if not any(s["title"] == item["title"] for s in stored_news):
                stored_news.append(item)

        print(f"Stored news buffer: {len(stored_news)}/{NEWS_BUNDLE_SIZE}")

        if len(stored_news) >= NEWS_BUNDLE_SIZE:
            poa = get_poa_analysis(price_data, fear_greed, flows, whale_news, stored_news)
            send_digest_email(price_data, fear_greed, flows, whale_news, stored_news[:NEWS_BUNDLE_SIZE], poa)
            stored_news = stored_news[NEWS_BUNDLE_SIZE:]
        else:
            print(f"Waiting for {NEWS_BUNDLE_SIZE - len(stored_news)} more news items...")

    except Exception as e:
        print(f"❌ Error in main loop: {e}")

    print(f"Sleeping {CHECK_INTERVAL}s...")
    time.sleep(CHECK_INTERVAL)
```

if **name** == “**main**”:
run()