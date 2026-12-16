"""Real Chromium acceptance checks. Run from repository root with existing Playwright.
python research/london1475-browser-qa.py
No package installation or hosted CI is performed by this script.
"""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from shutil import which
import os
from threading import Thread
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(root)))
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/carousel.html"
try:
    with sync_playwright() as p:
        executable = os.environ.get("MOUNTAIN_TOP_CHROMIUM") or which("chromium") or which("chromium-browser")
        browser = p.chromium.launch(**({"executable_path": executable} if executable else {}))
        viewport = {"width": int(os.environ.get("MOUNTAIN_TOP_QA_WIDTH", "1440")), "height": int(os.environ.get("MOUNTAIN_TOP_QA_HEIGHT", "900"))}
        screenshots = os.environ.get("MOUNTAIN_TOP_QA_SCREENSHOTS")
        if screenshots:
            Path(screenshots).mkdir(parents=True, exist_ok=True)
        page = browser.new_page(viewport=viewport, reduced_motion="reduce")
        def capture(name):
            if screenshots:
                page.screenshot(path=str(Path(screenshots) / f"{viewport['width']}-{name}.png"), full_page=True)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), f"Horizontal overflow: {name}"
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(url, wait_until="domcontentloaded")
        expect(page.locator("#mode")).to_have_attribute("aria-pressed", "false")
        expect(page.locator("#time")).to_have_attribute("min", "0")
        expect(page.locator("#time")).to_have_attribute("max", "26")
        capture("american-landing")
        page.locator('[data-wave="0"]').click()
        expect(page.locator("#year")).to_have_text("1475")
        expect(page.locator("#prev")).to_be_disabled()
        expect(page.locator("#time")).to_have_attribute("min", "3")
        expect(page.locator("#time")).to_have_attribute("max", "25")
        for i, (tier, label) in enumerate([("lower", "Manual worker"), ("middle", "Craft shop household"), ("upper", "Merchant household")]):
            page.locator(f'[data-class="0:{i}"]').click()
            image = page.locator(f'#pair img[src="assets/G01-1475-{tier}-scene.svg"]')
            expect(image).to_be_visible()
            expect(image).to_have_js_property("complete", True)
            assert image.evaluate("(img) => img.naturalWidth > 0")
            capture(f"london-{tier}")
            page.locator('[data-chapter="0"]').click()
            expect(page.locator("#drawer")).to_be_visible()
            expect(page.locator("#drawerContent")).to_contain_text(label)
            expect(page.locator("#drawerContent")).to_contain_text("0/17 verified")
            capture(f"london-{tier}-brief")
            page.locator("#close").click()
            page.locator('[data-visual="0"]').click()
            expect(page.locator("#drawerContent")).to_contain_text("Visual provenance")
            expect(page.locator("#drawerContent")).to_contain_text("not archival evidence")
            page.locator("#close").click()
            page.locator('[data-detail="0:nominal"]').click()
            expect(page.locator("#drawer")).to_be_visible()
            page.locator("#close").click()
        page.locator("#next").click()
        expect(page.locator("#year")).to_have_text("1500")
        page.locator("#prev").click()
        expect(page.locator("#year")).to_have_text("1475")
        page.locator("#time").fill("25")
        expect(page.locator("#year")).to_have_text("2025")
        expect(page.locator("#next")).to_be_disabled()
        page.locator("#mode").click()
        expect(page.locator("#time")).to_have_attribute("max", "26")
        page.locator("#next").click()
        expect(page.locator("#year")).to_have_text("2026")
        assert not errors, errors
        browser.close()
        print("PASS: local Chromium, American landing, city bounds, three household images and drawers, nominal wage drawer, American epilogue.")
finally:
    server.shutdown()
    server.server_close()
