#!/usr/bin/env python3
"""Linux CI: exercise the generated app and capture the actual recall footer."""
from functools import partial
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright
from app_page import built_page

ROOT = Path(__file__).resolve().parents[1]


def main():
    web = ROOT / 'build/web'
    assert 'NK_FSRS_RECALL_DOCK_V2' in built_page(web), 'New dock CSS missing from generated app'
    output = ROOT / 'build/ui-checks'
    output.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(web)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width in (320, 390, 768):
                context = browser.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=1, reduced_motion='reduce', service_workers='block')
                page = context.new_page()
                # No real account or cloud requests are needed for this UI check.
                page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
                page.goto(origin + '/#dashboard', wait_until='domcontentloaded')
                page.wait_for_function('window.QB && window.QB.getState')
                page.evaluate("window.QB.practiceOne('1-1')")
                assert page.locator('.nk-fsrs-rating').count() == 0, 'Dock appeared before answering'
                page.evaluate("window.QB.selectPractice('1-1',2)")
                dock = page.locator('.nk-session-footer .nk-fsrs-rating.is-ladder')
                dock.wait_for(state='visible')
                guess_btn = dock.get_by_role('button', name='Guess?', exact=True)
                assert guess_btn.get_attribute('aria-pressed') == 'false'
                assert 'Solid' in dock.inner_text() and 'Done' in dock.inner_text()
                box = dock.bounding_box()
                nav = page.locator('.nk-session-footer .fixed-actions-inner').bounding_box()
                assert box and nav and box['y'] + box['height'] <= nav['y'], 'Dock must sit above Previous/Next'
                assert box['x'] >= 0 and box['x'] + box['width'] <= width + 1, 'Dock overflows viewport'
                assert nav['y'] + nav['height'] <= 844, 'Navigation is below the viewport'
                bounds = guess_btn.bounding_box()
                assert bounds['width'] >= 44 and bounds['height'] >= 44, 'Guess toggle target too small'
                page.locator('.nk-session-footer').screenshot(path=str(output / f'recall-dock-ladder-{width}.png'))
                top = box['y']
                page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                assert abs(dock.bounding_box()['y'] - top) < 1, 'Dock moved with content'
                guess_btn.click()
                assert page.evaluate("window.QB.getState().attempts['1-1'].at(-1).rating") == 2
                guessed_btn = dock.get_by_role('button', name='Guessed', exact=True)
                assert guessed_btn.get_attribute('aria-pressed') == 'true'
                assert 'Back in 7d' in dock.inner_text()
                guessed_btn.click()
                assert page.evaluate("window.QB.getState().attempts['1-1'].length") == 1
                assert dock.get_by_role('button', name='Guess?', exact=True).get_attribute('aria-pressed') == 'false'
                assert 'Done' in dock.inner_text()

                # Switch to Classic FSRS and verify Hard/Good/Easy dock still works unchanged.
                page.evaluate("""()=>{
                  const s=window.QB.getState();
                  delete s.attempts['1-1'];delete s.reviews['1-1'];delete s.fsrsRatingRevisions['1-1'];
                  s.activeSession=null;s.fsrsPreferences={...(s.fsrsPreferences||{}),reviewMode:'fsrs'};
                  window.QB.saveState();window.QB.practiceOne('1-1');window.QB.selectPractice('1-1',2);
                }""")
                dock = page.locator('.nk-session-footer .nk-fsrs-rating:not(.is-ladder)')
                dock.wait_for(state='visible')
                buttons = dock.locator('button')
                assert [b.split(chr(10))[0] for b in buttons.evaluate_all("els=>els.map(e=>e.firstChild.textContent+'\\n'+(e.querySelector('.nk-fsrs-ivl')?.textContent||''))")] == ['Hard', 'Good', 'Easy']
                assert all(t for t in buttons.evaluate_all("els=>els.map(e=>e.querySelector('.nk-fsrs-ivl')?.textContent||'')")), 'Each rating shows its next interval'
                assert dock.locator('svg').count() == 1
                assert dock.get_by_role('button', name=re.compile(r'^Good\b')).get_attribute('aria-pressed') == 'true'
                for button in buttons.all():
                    bounds = button.bounding_box()
                    assert bounds['width'] >= 40 and bounds['height'] >= 44, 'Rating target too small'
                page.locator('.nk-session-footer').screenshot(path=str(output / f'recall-dock-{width}.png'))
                dock.get_by_role('button', name=re.compile(r'^Hard\b')).click()
                assert page.locator('.nk-fsrs-rating').count() == 1
                assert page.evaluate("window.QB.getState().attempts['1-1'].at(-1).rating") == 2
                assert dock.get_by_role('button', name=re.compile(r'^Hard\b')).get_attribute('aria-pressed') == 'true'
                dock.get_by_role('button', name=re.compile(r'^Good\b')).click()
                assert dock.get_by_role('button', name=re.compile(r'^Good\b')).get_attribute('aria-pressed') == 'true'
                assert page.evaluate("window.QB.getState().reviews['1-1'].repetitions") == 1
                assert page.evaluate("window.QB.getState().attempts['1-1'].length") == 1
                context.close()
            browser.close()
    finally:
        server.shutdown()
    print('RECALL_DOCK_BROWSER_OK widths=320,390,768 ladder-guess-toggle fsrs-classic-preserved pre-answer-hidden fixed-placement')


if __name__ == '__main__':
    main()
