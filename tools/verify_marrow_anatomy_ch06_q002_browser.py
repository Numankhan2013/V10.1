#!/usr/bin/env python3
"""Stable-ID browser regression for the approved Anatomy Ch6 Q2 explanation."""
from __future__ import annotations

import http.server
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "build" / "web"
OUT = ROOT / "build" / "marrow-ui-checks"
STABLE_ID = "marrow__ANAT_CH06_Q002"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main() -> None:
    index = WEB / "index.html"
    if not index.exists():
        raise SystemExit("Generated PWA is missing; build_web_dist must run first")
    # Question data ships beside index.html in data/*.js (see build_web_dist.externalize_data).
    generated = index.read_text(encoding="utf-8") + "".join(p.read_text(encoding="utf-8") for p in sorted((index.parent / "data").glob("*.js")))
    if STABLE_ID not in generated:
        raise SystemExit(f"Stable ID {STABLE_ID} missing from generated PWA")

    OUT.mkdir(parents=True, exist_ok=True)
    handler = lambda *a, **k: Quiet(*a, directory=str(WEB), **k)
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as server:
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 390, "height": 844})
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
            page.wait_for_function("() => typeof window.QB?.nkOpenSubjectLibrary === 'function'", polling=200, timeout=30000)

            page.evaluate("window.QB.nkOpenSubjectLibrary('Anatomy')")
            page.wait_for_function("() => document.querySelectorAll('button.nk-bank-card').length===2", timeout=5000)
            marrow = page.locator("button.nk-bank-card").filter(has_text="Marrow")
            if marrow.count() != 1:
                raise SystemExit("Anatomy Marrow bank card missing")
            marrow.click(timeout=5000)
            page.wait_for_function("() => document.querySelectorAll('button.nk-topic-row').length===63", timeout=5000)

            topic = page.locator("button.nk-topic-row").filter(has_text="Cardiovascular and Respiratory Systems")
            if topic.count() != 1:
                raise SystemExit(f"Anatomy Ch6 topic count={topic.count()}")
            topic.click()
            page.wait_for_function("() => document.querySelectorAll('button.nk-library-row').length>=2", timeout=5000)
            page.locator("button.nk-library-row").nth(1).click()
            page.wait_for_function("() => document.querySelectorAll('.option-list button').length===4", timeout=5000)

            table = page.locator('.question-text table.nk-match-table')
            if table.count() != 1 or not table.is_visible():
                raise SystemExit(f'{STABLE_ID} reconstructed numbered table missing')
            labels = table.locator('tbody td > b').all_inner_texts()
            values = table.locator('tbody td > span').all_inner_texts()
            if labels != ['1', '2', '3', '4'] or values != [
                    'Bulbus cordis', 'Sinus venosus', 'Primitive atrium', 'Primitive ventricle']:
                raise SystemExit(f'{STABLE_ID} reconstructed table cells changed: {labels!r} {values!r}')

            page.locator(".option-list button").nth(3).click()
            # The explanation downloads on demand; read it once it has arrived.
            page.wait_for_function("() => !document.querySelector('[data-nk-details-pending]')", timeout=30000)
            support = page.locator(".nk-study-support").inner_text()
            support_lc = support.lower()
            for marker in (
                "key takeaway",
                "bulbus cordis",
                "primitive ventricle",
                "primitive atrium",
                "sinus venosus",
                "the order is therefore 1-4-3-2",
                "was rebuilt from its answer",
            ):
                if marker not in support_lc:
                    raise SystemExit(f"{STABLE_ID} learner explanation missing {marker!r}")
            if page.locator(".nk-gold-wrong-row").count() != 3:
                raise SystemExit(f"{STABLE_ID} must render exactly three distractor rationales")
            if not page.locator(".nk-fsrs-rating").is_visible():
                raise SystemExit(f"{STABLE_ID} lost the shared FSRS recall dock")
            if errors:
                raise SystemExit(f"Browser errors while rendering {STABLE_ID}: {errors}")
            page.screenshot(path=str(OUT / "anatomy-ch06-q002-stable-id.png"), full_page=True)
            browser.close()
        server.shutdown()

    print(f"MARROW_ANATOMY_CH06_Q002_BROWSER_OK stable_id={STABLE_ID} rationales=3 reconstruction=contextual_source_reviewed")


if __name__ == "__main__":
    main()
