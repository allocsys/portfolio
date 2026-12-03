# Portfolio

Single-page showcase of three freelance Telegram bot projects.

**Live:** https://allocsys.github.io/portfolio/

## Projects shown

| Project | Stack | Demo bot |
| --- | --- | --- |
| FAQ Chatbot | JavaScript, Node.js, Telegram Bot API | [@Telegfaqbot](https://t.me/Telegfaqbot) |
| RAG Knowledge Bot | Python, LangChain, vector search | [@Docsragbot](https://t.me/Docsragbot) |
| Daily Update Bot | JavaScript, cron, Google Sheets, Postgres | none |

## Page features

- Animated mock demo for each bot:
  - FAQ: question typing, document scan, match score, fallback for unanswered questions
  - RAG: search across pages, highlighted passages, "I don't know" when nothing matches
  - Daily: clock reaching the scheduled time, sheet row dispatch, message with banner, dispatch log
- Feature list and tech tags on each project card
- Sticky section navigation with scroll highlight, plus demo bot links
- Scroll progress bar
- Responsive layout, light and dark themes following the system setting

## Notes

- Static `index.html`, plain CSS/JS animations, no external dependencies
- Animations always play (no reduced-motion mode or play button), by design
- Mock text only: no client source code, names or data

## CI/CD

- **CI** (`.github/workflows/ci.yml`): runs on every PR, push to `main` and manual dispatch. `tests/smoke.py` checks:
  - static: meta tags, size budget, duplicate ids, broken anchors, no external resources, only `t.me` links
  - headless Chromium at 1280, 800, 360 and 320 px: page loads, three cards present, no console or page errors
  - horizontal overflow fails the run (`--strict-overflow`; without the flag it only warns)
- **CD**: GitHub Pages deploys from `main` / root (Settings → Pages → Deploy from branch). Merge a green PR to publish.

Run locally: `pip install playwright && playwright install chromium && python tests/smoke.py --strict-overflow`
