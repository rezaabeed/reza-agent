# 🤖 Reza Agent

A phone-first personal AI agent prototype — inspired by the idea of an agent that
remembers, tracks work, uses tools, and asks before risky actions.

## What works today
- Persian/English commands, mobile-friendly web UI
- Persistent memory and task list (SQLite)
- Approval gate for risky actions (send / buy / delete / publish)
- Optional OpenAI-compatible LLM via environment variables
- Demo mode with **no API key and no cost**

## Run it
```bash
python app.py
# open http://localhost:8000
```
Try: `یادت باشد ویدیوی بعدی میلو در غرب وحشی است` · `کار: صحنه‌های ۶ تا ۱۰` · `حافظه` · `کارها`

## Connect a model (optional)
```bash
export LLM_BASE_URL="https://api.example.com/v1"
export LLM_API_KEY="your-key"
export LLM_MODEL="your-model"
python app.py
```
Never commit your API key to GitHub.

## Roadmap
- [ ] Web search + browser tool with approval
- [ ] Calendar, reminders and daily briefing
- [ ] File creation (documents, subtitles, prompt packs)
- [ ] Telegram/WhatsApp interface
- [ ] Voice in/out
- [ ] Plugin system for new tools

## Safety
The agent must ask before sending messages, spending money, deleting data,
or publishing anything.

## Reza's focus areas
- Markets: gold, Bitcoin, economic news and market-moving events
- Football: fixtures, results, tables and statistics (football only)
- News: Germany and Iran first, then major US/Europe/world news
- Priority: important, decision-relevant updates over noise
- General questions are also supported; the focus areas above remain the priority.

## Live data (free, no key, no card)
Commands: `بازار` (gold + Bitcoin) · `فوتبال` (Bundesliga matchday) ·
`اخبار` (Germany-first headlines) · `گزارش` (all three).
Sources in `sources.py`: Binance public market data, Gold-API.com spot
gold, OpenLigaDB (ODbL), tagesschau/DW public RSS. Each answer names its
source and time; a dead source says so instead of inventing a number.
General questions still go to the optional LLM path.
