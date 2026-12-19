# 🤖 Reza Agent

**Live demo:** https://rezaabeed.github.io/reza-agent/

A phone-first personal agent dashboard built by Reza — live market prices,
football results and important news in one page, free to use.

## What it does

- 📈 **Markets** — live gold (XAU/USD) and Bitcoin prices with 24h change
- ⚽ **Football** — results and fixtures from Europe's top five leagues:
  Bundesliga, Premier League, La Liga, Serie A and Ligue 1
- 📰 **News** — important headlines, Germany and Iran first, then the world
- 🧠 **Memory & tasks** — notes and a task list, stored in your own browser
- 💬 **Ask** — general questions answered from Wikipedia (fa/de/en) in the
  web version; market, football and news questions route to the live data

Every number names its source and time. If a source is down, the page says
so instead of inventing values.

## Use it

Open the live link on your phone — no install, no account, no cost:
https://rezaabeed.github.io/reza-agent/

Tip: use "Add to Home screen" in your browser to keep it like an app.
Your memory notes and tasks stay in your own browser; nobody else sees them.

## Run it locally

```bash
python app.py
# open http://localhost:8000
```

Try: `بازار` · `فوتبال` · `اخبار` · `گزارش` · `حافظه` · `کارها`

## How it is built

- `index.html` — the web dashboard (GitHub Pages), plain HTML/CSS/JavaScript
- `agent.py` / `app.py` / `sources.py` — Python version with the same
  commands, persistent memory/tasks (SQLite) and an approval gate before
  risky actions (send / buy / delete / publish)
- Free public data sources only: gold-api.com, CoinGecko/Coinbase,
  TheSportsDB, tagesschau and BBC Persian RSS, Wikipedia

## Connect a model (optional, Python version)

```bash
export LLM_BASE_URL="https://api.example.com/v1"
export LLM_API_KEY="your-key"
export LLM_MODEL="your-model"
python app.py
```

Never commit your API key to GitHub. The public web version intentionally
contains no key and no real AI model — it uses live data sources and
Wikipedia search instead.

## Roadmap

- [ ] Morning briefing (markets + football + news in one report)
- [ ] Calendar and reminders
- [ ] Automated tests with GitHub Actions
- [ ] Secure backend for a real AI model in the web version
- [ ] Voice in/out

## Safety

The agent must ask before sending messages, spending money, deleting data,
or publishing anything.
