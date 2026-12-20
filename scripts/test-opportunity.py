"""Run locally with Playwright and system Chromium. No external navigation."""
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import threading,shutil
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kw):
        super().__init__(*args,directory=str(Path(__file__).resolve().parents[1]),**kw)
    def log_message(self,*args): pass
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    for width,height in [(390,844),(1440,900),(1920,1080)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.set_default_timeout(3000)
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('response',lambda r: errors.append(r.url) if r.status>=400 else None)
        page.goto(f'http://127.0.0.1:{server.server_port}/opportunities.html',wait_until='networkidle')
        assert page.locator('#a option').count()==50
        for scenario in ['family','start','school']:
            page.select_option('#scenario',scenario)
        page.select_option('#a',label='Michigan')
        for i in range(50):
            page.select_option('#b',index=i)
            assert page.locator('#a').input_value()!=page.locator('#b').input_value()
            btn=page.locator('button').filter(has_text='resources and evidence').nth(1)
            btn.click()
            assert page.locator('#details').is_visible()
            selected=page.locator("#b option:checked").inner_text()
            assert selected in page.locator("#detail-title").inner_text()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.keyboard.press('Escape')
            page.wait_for_function('document.activeElement.textContent.includes("resources and evidence") && document.activeElement.tagName==="BUTTON"')
            assert btn.evaluate("e=>e===document.activeElement")
        assert not errors,errors
        print(width,'50 dialogs passed')
        page.close()
    browser.close()
    server.shutdown()
