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
        dialog = page.locator("#drawer")

        def keyboard_drawer(trigger, expected_text):
            button = page.locator(trigger)
            button.focus()
            expect(button).to_be_focused()
            page.keyboard.press("Enter")
            expect(dialog).to_be_visible()
            expect(page.locator("#drawerContent")).to_contain_text(expected_text)
            expect(page.locator("#close")).to_be_focused()
            page.keyboard.press("Escape")
            expect(dialog).not_to_be_visible()
            expect(button).to_be_focused()

        def active_motion_names(target_page):
            return target_page.locator('.carousel-stage[data-moving="1"]').evaluate_all(
                """stages => stages.flatMap(stage =>
                    [...stage.querySelectorAll('.scene, .turntable')].map(
                        node => getComputedStyle(node).animationName
                    )
                )"""
            )
        def capture(name):
            if screenshots:
                page.screenshot(path=str(Path(screenshots) / f"{viewport['width']}-{name}.png"), full_page=False, animations="disabled")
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
        nav = page.locator("#phone-stage-nav")
        primary, other = page.locator("#stage-0"), page.locator("#stage-1")
        if viewport["width"] <= 650:
            expect(nav).to_be_visible()
            expect(primary).to_be_visible()
            expect(other).not_to_be_visible()
            right = nav.get_by_role("button", name="Patuxet / Plymouth region")
            right.focus()
            page.keyboard.press("Enter")
            expect(right).to_be_focused()
            expect(right).to_have_attribute("aria-pressed", "true")
            expect(primary).not_to_be_visible()
            expect(other).to_contain_text("No authenticated scene included")
            page.locator("#next").click()
            expect(page.locator("#phone-year")).to_have_text("1500")
            expect(right).to_have_attribute("aria-pressed", "true")
            expect(other).to_be_visible()
            page.locator("#prev").click()
            nav.get_by_role("button", name="Both", exact=True).click()
            expect(primary).to_be_visible()
            expect(other).to_be_visible()
            assert primary.bounding_box()["width"] > viewport["width"] * .85
            assert other.bounding_box()["y"] > primary.bounding_box()["y"]
            nav.get_by_role("button", name="London", exact=True).click()
        else:
            expect(nav).not_to_be_visible()
            expect(primary).to_be_visible()
            expect(other).to_be_visible()
            assert primary.bounding_box()["x"] < other.bounding_box()["x"]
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
            keyboard_drawer('[data-chapter="0"]', label)
            keyboard_drawer('[data-visual="0"]', "not archival evidence")
            keyboard_drawer('.tile[data-detail="0:nominal"]', "1457")
        page.locator("#next").click()
        expect(page.locator("#year")).to_have_text("1500")
        assert page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches')
        reduced_names = active_motion_names(page)
        assert len(reduced_names) == 4 and set(reduced_names) == {"none"}, reduced_names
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

        animated = browser.new_page(viewport=viewport, reduced_motion="no-preference")
        animated.goto(url, wait_until="domcontentloaded")
        animated.locator('[data-wave="0"]').click()
        animated.locator("#next").click()
        expect(animated.locator("#year")).to_have_text("1500")
        normal_names = active_motion_names(animated)
        assert len(normal_names) == 4 and set(normal_names) == {
            "stage-click", "platform-click"
        }, normal_names
        animated.close()

        blocked = browser.new_page(viewport=viewport, reduced_motion="reduce")
        blocked.route("**/G01-1475-lower-scene.svg", lambda route: route.abort("failed"))
        blocked.goto(url, wait_until="domcontentloaded")
        blocked.locator('[data-wave="0"]').click()
        blocked.locator('[data-class="0:0"]').click()
        expect(blocked.locator("#pair .sceneinfo p").first).to_contain_text("Image unavailable")
        blocked.locator('[data-visual="0"]').focus()
        blocked.keyboard.press("Enter")
        expect(blocked.locator("#drawerContent")).to_contain_text("Visual provenance")
        blocked.keyboard.press("Escape")
        expect(blocked.locator('[data-visual="0"]')).to_be_focused()
        blocked.close()

        browser.close()
        print("PASS: local Chromium, American landing/epilogue, city bounds, all three stages, "
              "nine keyboard/focus drawer checks, normal and reduced motion, blocked image fallback.")
finally:
    server.shutdown()
    server.server_close()
