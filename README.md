# Projects

Showcase of four freelance Telegram bot projects: a home screen with one page per bot.

**Live:** https://allocsys.github.io/projects/

## Projects shown

| Project | Stack | Demo bot |
| --- | --- | --- |
| FAQ Chatbot | JavaScript, Node.js, Telegram Bot API | [@Telegfaqbot](https://t.me/Telegfaqbot) |
| RAG Knowledge Bot | Python, LangChain, vector search | [@Docsragbot](https://t.me/Docsragbot) |
| Daily Update Bot | JavaScript, cron, Google Sheets, Postgres | [@TgDailyupdatebot](https://t.me/TgDailyupdatebot) |
| Support Assistant | Python, LangChain, Telegram | [@SuportAssistantbot](https://t.me/SuportAssistantbot) |

## Page features

- Home screen with one tile per bot ("Open demo" and a Telegram link); each bot has its own page
- One tabbed demo per bot: **Chat**, **How it works** and **Features**
  - Chat: scripted Telegram simulator (header, bubbles, ticks, timestamps, inline keyboards, typing dots)
  - FAQ: question typing, document scan, match score, fallback for unanswered questions
  - RAG: search across pages, highlighted passages, "I don't know" when nothing matches
  - Daily: clock reaching the scheduled time, sheet row dispatch, message with banner, dispatch log
  - Support: document answers, order lookup, live agent handoff with transcript, admin log
- Short info column on each page: tech tags and a collapsible feature list
- Sticky navigation (All bots, FAQ, RAG, Daily, Support) and scroll progress bar
- Responsive layout, light and dark themes following the system setting

## Notes

- Static `index.html`, plain CSS/JS animations, no external dependencies
- Animations always play (no reduced-motion mode or play button), by design
- Mock text only: no client source code, names or data

## CI/CD

- **CI** (`.github/workflows/ci.yml`): runs on every PR, push to `main` and manual dispatch. `tests/smoke.py` checks:
  - static: meta tags, size budget, duplicate ids, broken anchors, no external resources, only `t.me` links
  - headless Chromium at 1280, 800, 360 and 320 px: page loads, bot cards present, no console or page errors
  - each nav button (FAQ, RAG, Daily, Support) shows only its own bot page, with no horizontal overflow
  - overflow on the home screen fails the run with `--strict-overflow` (without the flag it only warns)
- **CD**: GitHub Pages deploys from `main` / root (Settings → Pages → Deploy from branch). Merge a green PR to publish.

Run locally: `pip install playwright && playwright install chromium && python tests/smoke.py --strict-overflow`
