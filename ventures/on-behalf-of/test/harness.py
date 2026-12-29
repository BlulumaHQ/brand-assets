"""Serves app.html as a full page at http://test.local/app (no other requests)."""
from pathlib import Path
APP = Path(__file__).resolve().parent.parent / 'app.html'
def page_for(browser, **kw):
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True, **kw)
    html = '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + APP.read_text() + '</body></html>'
    ctx.route('**/*', lambda r: r.fulfill(body=html, content_type='text/html') if r.request.url.startswith('http://test.local/app') else r.abort())
    p = ctx.new_page()
    p.errors = []
    p.on('pageerror', lambda e: p.errors.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and p.errors.append(m.text))
    p.goto('http://test.local/app')
    return ctx, p
