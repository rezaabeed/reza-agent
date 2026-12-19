"""Reza Agent: a small, phone-first personal agent prototype.

Design goals:
- memory that survives restarts (SQLite)
- tasks and notes as first-class tools
- approval gate before risky actions
- optional OpenAI-compatible LLM; works in demo mode without any key
"""
from __future__ import annotations
import json, os, sqlite3, urllib.request
from dataclasses import dataclass
from pathlib import Path

DB = Path(os.getenv("REZA_AGENT_DB", Path(__file__).with_name("reza_agent.db")))

def db():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS memories(id INTEGER PRIMARY KEY, text TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)")
    conn.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT, done INTEGER DEFAULT 0, created TEXT DEFAULT CURRENT_TIMESTAMP)")
    return conn

@dataclass
class Reply:
    text: str
    needs_approval: bool = False

RISKY = ("delete", "send", "buy", "publish", "حذف", "بفرست", "بخر", "منتشر")

def remember(text: str) -> str:
    with db() as c: c.execute("INSERT INTO memories(text) VALUES(?)", (text,))
    return f"یادم ماند: {text}"

def add_task(title: str) -> str:
    with db() as c: c.execute("INSERT INTO tasks(title) VALUES(?)", (title,))
    return f"به کارها اضافه شد: {title}"

def list_items(table: str) -> str:
    with db() as c:
        rows = c.execute(f"SELECT id, {'title' if table=='tasks' else 'text'} FROM {table} ORDER BY id DESC LIMIT 20").fetchall()
    if not rows: return "هنوز چیزی ثبت نشده."
    return "\n".join(f"{i}. {t}" for i, t in rows)

def llm(prompt: str) -> str | None:
    key, base, model = os.getenv("LLM_API_KEY"), os.getenv("LLM_BASE_URL"), os.getenv("LLM_MODEL")
    if not (key and base and model): return None
    body = json.dumps({"model": model, "messages": [
        {"role":"system","content":"You are Reza Agent, a helpful personal agent. Reply in the user's language. Ask before risky actions."},
        {"role":"user","content":prompt}]}).encode()
    req = urllib.request.Request(base.rstrip("/")+"/chat/completions", data=body,
        headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["choices"][0]["message"]["content"]

def handle(message: str) -> Reply:
    text = message.strip()
    low = text.lower()
    if any(w in low for w in RISKY):
        return Reply("این کار حساس است. اول دقیق بگو چه چیزی، برای چه کسی و با چه محدودیتی؛ بعد از تأیید تو انجامش می‌دهم.", True)
    for prefix in ("یادت باشد ", "remember "):
        if low.startswith(prefix): return Reply(remember(text[len(prefix):]))
    for prefix in ("کار: ", "task: "):
        if low.startswith(prefix): return Reply(add_task(text[len(prefix):]))
    if low in ("حافظه", "memory"): return Reply(list_items("memories"))
    if low in ("کارها", "tasks"): return Reply(list_items("tasks"))
    # Live, free, key-less data (see sources.py). Focus areas first;
    # anything else falls through to the general-question path below.
    import sources
    try:
        if low in ("بازار", "طلا", "بیت‌کوین", "بیت کوین", "market", "gold", "bitcoin", "btc"):
            return Reply(sources.markets())
        if low in ("فوتبال", "football", "bundesliga", "بوندس‌لیگا"):
            return Reply(sources.football())
        if low in ("اخبار", "خبر", "news"):
            return Reply(sources.news())
        if low in ("گزارش", "briefing", "خلاصه"):
            return Reply(sources.briefing())
    except Exception as e:
        return Reply(f"⚠️ منبع داده الان جواب نداد ({type(e).__name__})؛ کمی بعد دوباره بپرس. عددی حدس نمی‌زنم.")
    answer = llm(text)
    if answer: return Reply(answer)
    return Reply("در حالت نمایشی‌ام و هنوز مدل هوش مصنوعی به من وصل نشده. می‌توانی بگویی «یادت باشد ...»، «کار: ...»، «حافظه» یا «کارها».")
