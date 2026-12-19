import os, tempfile
os.environ["REZA_AGENT_DB"] = tempfile.mktemp(suffix=".db")
from agent import handle
def test_memory_and_tasks():
    assert "یادم ماند" in handle("یادت باشد میلو هودی قرمز دارد").text
    assert "میلو" in handle("حافظه").text
    assert "اضافه شد" in handle("کار: ساخت صحنه ۶").text
    assert handle("این را منتشر کن").needs_approval

def test_live_sources_wired(monkeypatch=None):
    # Offline: stub the network layer, verify routing + formatting.
    import sources, json as _json
    payloads = {
        "binance": _json.dumps({"lastPrice":"100000","priceChangePercent":"1.5","highPrice":"101000","lowPrice":"99000"}).encode(),
        "gold-api": _json.dumps({"price":2600.5,"updatedAt":"2026-12-19T00:00:00Z"}).encode(),
        "openligadb": _json.dumps([{"leagueName":"1. Bundesliga","team1":{"teamName":"A"},"team2":{"teamName":"B"},
            "matchDateTime":"2026-12-19T18:30:00","matchIsFinished":True,
            "matchResults":[{"resultTypeID":2,"pointsTeam1":2,"pointsTeam2":1}]}]).encode(),
        "tagesschau": b"<rss><channel><item><title>Test</title><link>https://example.com</link></item></channel></rss>",
    }
    orig = sources._get
    sources._get = lambda url, timeout=15: next(v for k, v in payloads.items() if k in url)
    try:
        assert "بیت‌کوین" in handle("بازار").text and "طلا" in handle("بازار").text
        assert "2–1" in handle("فوتبال").text
        assert "Test" in handle("اخبار").text
        assert "بازار" not in handle("گزارش").text or "بیت‌کوین" in handle("گزارش").text
    finally:
        sources._get = orig
