"""Static + headless smoke checks for index.html (run: python tests/smoke.py)."""
import re, sys, pathlib, http.server, threading, functools
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
html = (ROOT / "index.html").read_text(encoding="utf-8")
errors = []

# --- static checks ---
# External links: Telegram demo bots, and the plugin guide and neurodocs web demos.
ALLOWED_LINKS = ("https://t.me/", "https://plugin-guide.onrender.com", "https://neurodocs-5238.onrender.com")
if len(html.encode()) > 150_000:
    errors.append("index.html over 150 KB budget")
for tag in ('<meta charset', 'name="viewport"', '<title>', 'name="description"'):
    if tag not in html:
        errors.append(f"missing {tag}")

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.ids = []; s.hrefs = []; s.ext = []
    def handle_starttag(s, tag, attrs):
        a = dict(attrs)
        if a.get("id"): s.ids.append(a["id"])
        if tag == "a" and a.get("href"): s.hrefs.append(a["href"])
        for k in ("src", "href"):
            v = a.get(k, "")
            if v.startswith(("http://", "https://", "//")) and tag != "a":
                s.ext.append(v)
p = P(); p.feed(html)
dups = {i for i in p.ids if p.ids.count(i) > 1}
if dups: errors.append(f"duplicate ids: {sorted(dups)}")
for h in p.hrefs:
    if h.startswith("#") and len(h) > 1 and h[1:] not in p.ids:
        errors.append(f"broken anchor {h}")
    if h.startswith("http") and not h.startswith(ALLOWED_LINKS):
        errors.append(f"unexpected external link {h}")
    if h.startswith("http://"):
        errors.append(f"insecure link {h}")
if p.ext: errors.append(f"external resources not allowed: {p.ext}")
if re.search(r"<script[^>]+src=", html): errors.append("external script not allowed")

# --- headless checks ---
from playwright.sync_api import sync_playwright
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
H.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/index.html"

with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w, h in ((1280, 800), (800, 900), (360, 740), (320, 640)):
        pg = b.new_page(viewport={"width": w, "height": h})
        logs = []
        pg.on("pageerror", lambda e: logs.append(f"pageerror: {e}"))
        pg.on("console", lambda m: m.type == "error" and logs.append(f"console: {m.text}"))
        pg.on("requestfailed", lambda r: logs.append(f"requestfailed: {r.url}"))
        pg.goto(url); pg.wait_for_timeout(2500)
        for cid in ("faq", "rag", "daily", "support", "guide", "neuro"):
            if pg.locator(f"#{cid}").count() != 1:
                errors.append(f"[{w}] missing #{cid}")
        sw = pg.evaluate("document.documentElement.scrollWidth")
        if sw > w:
            print(f"WARN [{w}] horizontal overflow: scrollWidth {sw}")
            if "--strict-overflow" in sys.argv:
                errors.append(f"[{w}] horizontal overflow {sw}")
        for cid in ("faq", "rag", "daily", "support", "guide", "neuro"):
            pg.click(f'nav.top a[data-t="{cid}"]'); pg.wait_for_timeout(600)
            shown = pg.evaluate("[...document.querySelectorAll('.card')].filter(c=>c.offsetParent).map(c=>c.id)")
            if shown != [cid]:
                errors.append(f"[{w}] #{cid} page shows {shown}")
            sw = pg.evaluate("document.documentElement.scrollWidth")
            if sw > w:
                errors.append(f"[{w}] #{cid} horizontal overflow {sw}")
        errors += [f"[{w}] {l}" for l in logs]
        pg.close()
    b.close()
srv.shutdown()

if errors:
    print("FAIL"); [print(" -", e) for e in errors]; sys.exit(1)
print("OK")
