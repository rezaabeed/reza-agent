"""Free, key-less live data sources for Reza Agent.

Every source here was chosen because it needs no account, no API key,
no card and no payment (checked 2026-12-19):
- Bitcoin: Binance public market data (data-api.binance.vision)
- Gold:    Gold-API.com live spot price (api.gold-api.com/price/XAU)
- Football: OpenLigaDB (api.openligadb.de), community open data, ODbL
- News:    tagesschau.de public RSS feed (Germany first)

Each function returns plain text with the source and time, and fails
softly: a dead source says so instead of inventing a number.
"""
from __future__ import annotations
import json, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

UA = {"User-Agent": "RezaAgent/0.2 (personal, non-commercial)"}

def _get(url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def bitcoin() -> str:
    data = json.loads(_get("https://data-api.binance.vision/api/v3/ticker/24hr?symbol=BTCUSDT"))
    price = float(data["lastPrice"]); change = float(data["priceChangePercent"])
    high = float(data["highPrice"]); low = float(data["lowPrice"])
    arrow = "▲" if change >= 0 else "▼"
    return (f"₿ بیت‌کوین: ${price:,.0f}  {arrow} {change:+.2f}٪ در ۲۴ ساعت\n"
            f"بیشینه ۲۴س: ${high:,.0f} · کمینه: ${low:,.0f}\n"
            f"منبع: Binance (عمومی، بدون کلید) · {_now()}")

def gold() -> str:
    data = json.loads(_get("https://api.gold-api.com/price/XAU"))
    price = float(data["price"]); updated = data.get("updatedAt", "")
    return (f"🥇 طلا (XAU/USD): ${price:,.2f} به ازای هر اونس تروی\n"
            f"منبع: Gold-API.com (رایگان، بدون کلید) · به‌روزرسانی منبع: {updated}")

def markets() -> str:
    parts = []
    for fn in (gold, bitcoin):
        try: parts.append(fn())
        except Exception as e: parts.append(f"⚠️ منبع بازار در دسترس نبود ({type(e).__name__})؛ عددی حدس نمی‌زنم.")
    return "\n\n".join(parts)

def football(league: str = "bl1") -> str:
    """Current matchday from OpenLigaDB (default: Bundesliga)."""
    matches = json.loads(_get(f"https://api.openligadb.de/getmatchdata/{league}"))
    if not matches:
        return "⚽ فعلاً بازی‌ای در این لیگ ثبت نشده."
    lines = [f"⚽ {matches[0].get('leagueName','فوتبال')} — هفتهٔ جاری (OpenLigaDB)"]
    for m in matches[:12]:
        home = m["team1"]["teamName"]; away = m["team2"]["teamName"]
        when = (m.get("matchDateTime") or "")[:16].replace("T", " ")
        results = m.get("matchResults") or []
        final = next((r for r in results if r.get("resultTypeID") == 2), None)
        if m.get("matchIsFinished") and final:
            lines.append(f"• {home} {final['pointsTeam1']}–{final['pointsTeam2']} {away} (تمام‌شده)")
        else:
            lines.append(f"• {home} – {away} · {when}")
    lines.append("دادهٔ باز جامعه‌محور است؛ نتیجهٔ زنده ممکن است کمی دیر برسد.")
    return "\n".join(lines)

NEWS_FEEDS = [
    ("tagesschau", "https://www.tagesschau.de/infoservices/alle-meldungen-100~rss2.xml"),
    ("Deutsche Welle", "https://rss.dw.com/xml/rss-de-all"),
    ("Deutsche Welle (EN)", "https://rss.dw.com/xml/rss-en-all"),
]

def _feed_items(raw: bytes, limit: int):
    root = ET.fromstring(raw)
    out = []
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] != "item":
            continue
        fields = {c.tag.rsplit("}", 1)[-1]: (c.text or "").strip() for c in el}
        if fields.get("title"):
            out.append((fields["title"], fields.get("link", "")))
        if len(out) >= limit:
            break
    return out

def news(limit: int = 6) -> str:
    """Germany-first headlines; public RSS, no key. Falls back across feeds."""
    errors = []
    for name, url in NEWS_FEEDS:
        try:
            items = _feed_items(_get(url), limit)
        except Exception as e:
            errors.append(f"{name}: {type(e).__name__}")
            continue
        if items:
            lines = [f"📰 مهم‌ترین خبرهای آلمان و جهان ({name})"]
            lines += [f"• {t}\n  {l}" for t, l in items]
            lines.append("خبر ایران و آمریکا/اروپا در مرحلهٔ بعد به فیدهای جدا وصل می‌شود.")
            return "\n".join(lines)
    return "📰 هیچ فید خبری الان جواب نداد (" + "؛ ".join(errors) + "). خبری حدس نمی‌زنم."

def briefing() -> str:
    sections = []
    for title, fn in (("📈 بازار", markets), ("⚽ فوتبال", football), ("📰 اخبار", news)):
        try: sections.append(fn())
        except Exception as e: sections.append(f"{title}: ⚠️ در دسترس نبود ({type(e).__name__})")
    return "\n\n".join(sections)
