#!/usr/bin/env python3
"""Check source-reviewed final images in the real learner flow on phone/tablet."""
import argparse
import functools
import http.server
import json
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from marrow_images import ROOT, DATA, questions

WEB = ROOT / 'build/web'
OUT = ROOT / 'build/marrow-ui-checks'


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


APP_READY = "() => typeof window.QB?.practiceOne === 'function' && document.readyState !== 'loading'"


def healthy_open(browser, port):
    """Nothing is asked for twice, and no warning appears, when every file loads."""
    context = browser.new_context(viewport={'width': 390, 'height': 844}, service_workers='block')
    page = context.new_page()
    asked = []
    page.on('request', lambda request: asked.append(request.url.split('?')[0]) if request.resource_type == 'script' else None)
    page.goto(f'http://127.0.0.1:{port}/index.html', wait_until='load')
    page.wait_for_timeout(9000)
    twice = sorted({url for url in asked if asked.count(url) > 1})
    assert not twice, f'fetched twice on a healthy open: {twice}'
    assert not page.locator('.nk-picture-retry').count(), 'picture warning on a healthy open'
    context.close()
    print('HEALTHY_OPEN_OK', len(asked), flush=True)


def broken_file(browser, port, qid='marrow__ANAT_CH26_Q011'):
    """An interface or picture file that hangs or fails must be fetched again: the whole screen still arrives."""
    for name in ('marrow_visual_metadata.js', 'marrow_visual_renderer.js', 'nk-feel.js', 'motion-12.23.12.min.js'):
        for fault in ('hangs', 'fails'):
            context = browser.new_context(viewport={'width': 820, 'height': 1180}, service_workers='block')
            page = context.new_page()
            asked, held = [], []

            def answer(route):
                asked.append(route.request.url)
                if len(asked) > 1:
                    route.continue_()
                elif fault == 'fails':
                    route.abort()
                else:
                    held.append(route)

            page.route(f'**/{name}*', answer)
            page.goto(f'http://127.0.0.1:{port}/index.html', wait_until='commit')
            page.wait_for_function(APP_READY, polling=200, timeout=60000)
            page.locator('.nkg-topbar-wordmark').first.wait_for(state='attached', timeout=15000)
            page.evaluate('id => window.QB.practiceOne(id)', qid)
            page.locator('.nkg-q-eyebrow').first.wait_for(state='visible', timeout=10000)
            page.wait_for_function('document.querySelector(".question-card .nk-marrow-figure-button img")?.naturalWidth > 0', timeout=30000)
            assert len(asked) <= 2, f'{name} {fault}: asked {len(asked)} times'
            for route in held:
                route.abort()
            context.close()
            print('FILE_RESCUE_OK', name, fault, flush=True)


def failed_question_file(browser, port):
    """A question file that fails once must not leave the bank short: the page reloads itself, once."""
    context = browser.new_context(viewport={'width': 820, 'height': 1180}, service_workers='block')
    page = context.new_page()
    asked = []
    dead = [False]

    def answer(route):
        asked.append(route.request.url)
        route.abort() if len(asked) == 1 or dead[0] else route.continue_()

    page.route('**/uworld_data/collection-05.js*', answer)
    page.goto(f'http://127.0.0.1:{port}/index.html', wait_until='commit')
    page.wait_for_timeout(8000)
    page.wait_for_function(APP_READY, polling=200, timeout=60000)
    assert len(asked) == 2, f'reloaded {len(asked) - 1} times after one failure'
    dead[0] = True
    page.reload(wait_until='commit')
    page.wait_for_timeout(9000)
    assert len(asked) == 4, f'a file that stays broken must reload the page once, asked {len(asked) - 2}'
    context.close()
    print('QUESTION_FILE_RELOAD_OK', flush=True)


def dead_picture_file(browser, port, qid='marrow__ANAT_CH26_Q011'):
    """When every try fails the learner is told, and one tap brings the pictures back."""
    context = browser.new_context(viewport={'width': 390, 'height': 844}, service_workers='block')
    page = context.new_page()
    broken = [True]
    page.route('**/marrow_visual_metadata.js*', lambda route: route.abort() if broken[0] else route.continue_())
    page.goto(f'http://127.0.0.1:{port}/index.html', wait_until='commit')
    page.wait_for_function("() => typeof window.QB?.practiceOne === 'function'", polling=200, timeout=60000)
    page.wait_for_function('document.readyState !== "loading"', timeout=60000)
    page.evaluate('id => window.QB.practiceOne(id)', qid)
    retry = page.locator('.nk-picture-retry')
    retry.wait_for(state='visible', timeout=60000)
    page.screenshot(path=str(OUT / 'picture-retry.png'))
    broken[0] = False
    retry.click()
    page.wait_for_function('document.querySelector(".question-card .nk-marrow-figure-button img")?.naturalWidth > 0', timeout=30000)
    context.close()
    print('PICTURE_RETRY_BUTTON_OK', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size', choices=['phone', 'tablet'], help='One screen only, so CI can split the work')
    only = parser.parse_args().size
    qmap = questions()
    request = json.loads((DATA / 'images/review_requests/FINAL_PHYS_SOURCE_REVIEW_20260930.json').read_text())
    owners = sorted({entry['questionId'] for entry in request['entries']})
    completeness = json.loads((ROOT / 'data/question_completeness_reviews_v1.json').read_text())
    blocked = {entry['id'] for entry in completeness['entries'] if entry['display'].get('blocked')}
    metadata = json.loads((WEB / 'marrow_visual_metadata.js').read_text().split('=', 1)[1].rstrip(';\n'))
    OUT.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(Quiet, directory=str(WEB))
    with socketserver.TCPServer(('127.0.0.1', 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            results = []
            for size, viewport in [('phone', {'width': 390, 'height': 844}),
                                   ('tablet', {'width': 820, 'height': 1180})]:
                if only and size != only:
                    continue
                for qid in owners:
                    print('FINAL_IMAGE_BROWSER_CASE', size, qid, flush=True)
                    q = qmap[qid]
                    context = browser.new_context(viewport=viewport)
                    page = context.new_page()
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(f'http://127.0.0.1:{server.server_address[1]}/index.html', wait_until='networkidle')
                    page.wait_for_function("() => typeof window.QB?.nkOpenSubjectLibrary === 'function'", polling=200, timeout=30000)
                    page.evaluate("window.QB.nkOpenSubjectLibrary('Physiology')")
                    page.locator('button.nk-bank-card').filter(has_text='Marrow').click()
                    # Exact chapter identity avoids the I / II title prefix collision.
                    chapter = str(q['chapterId'])
                    assert chapter.isdigit()
                    page.locator(f'button.nk-topic-row[onclick="window.QB.openChapter(\'{chapter}\')"]').click()
                    page.locator('button.nk-library-row').nth(int(q['questionNumber']) - 1).click()
                    page.locator(f'[data-marrow-question="{qid}"]').wait_for(state='visible')
                    expected_question = [row['src'] for row in metadata[qid] if row['role'] == 'question']
                    expected_explanation = [row['src'] for row in metadata[qid] if row['role'] == 'explanation']
                    images = page.locator('.nk-marrow-figure-button img')
                    assert images.count() == len(expected_question), f'{qid}: explanation figure leaked before answering'
                    actual = images.evaluate_all(r'(nodes)=>nodes.map(n=>n.getAttribute("src").replace(/^\.\//,""))')
                    assert sorted(actual) == sorted(expected_question), f'{qid}: wrong question source image'
                    if expected_question:
                        page.wait_for_function('Array.from(document.querySelectorAll(".nk-marrow-figure-button img")).every(i=>i.complete&&i.naturalWidth>0)')
                        assert all(alt == 'Source figure' for alt in images.evaluate_all(r'(nodes)=>nodes.map(n=>n.alt)')), f'{qid}: question alt text is identifying'
                        page.screenshot(path=str(OUT / f'final-images-{size}-{qid}-unanswered.png'), full_page=True)
                    for e in [e for e in request['entries'] if e['questionId'] == qid]:
                        assert any(row['role'] == e['role'] and row['order'] == e['order'] for row in metadata[qid]), f'{e["referenceId"]}: reviewed binding absent'
                    if qid in blocked:
                        assert page.locator('.option-list button').count() == 0, f'{qid}: incomplete question is answerable'
                        assert 'Question content incomplete' in page.locator('.nk-question-unavailable').inner_text()
                        assert not errors, f'{qid}: browser errors {errors}'
                        page.screenshot(path=str(OUT / f'final-images-{size}-{qid}-source-omission.png'), full_page=True)
                        results.append({'questionId': qid, 'viewport': size,
                                        'questionFigures': len(expected_question),
                                        'explanationFigures': len(expected_explanation),
                                        'status': 'SOURCE_OMISSION_GATE',
                                        'explanationEvidence': 'Released binding and offline package verified; unavailable question cannot be answered'})
                        context.close()
                        continue
                    page.locator('.option-list button').nth(int(q['correctOption']) - 1).click()
                    page.locator(f'[data-marrow-explanation="{qid}"]').wait_for(state='visible')
                    for i in range(images.count()):
                        images.nth(i).scroll_into_view_if_needed()
                        page.wait_for_function('(i)=>{const image=document.querySelectorAll(".nk-marrow-figure-button img")[i];return image?.complete&&image.naturalWidth>0}', arg=i)
                    page.wait_for_function('Array.from(document.querySelectorAll(".nk-marrow-figure-button img")).every(i=>i.complete&&i.naturalWidth>0)')
                    actual = images.evaluate_all(r'(nodes)=>nodes.map(n=>n.getAttribute("src").replace(/^\.\//,""))')
                    assert sorted(actual) == sorted(expected_question + expected_explanation), f'{qid}: missing/wrong answered source image'
                    for e in [e for e in request['entries'] if e['questionId'] == qid]:
                        assert any(row['role'] == e['role'] and row['order'] == e['order'] for row in metadata[qid]), f'{e["referenceId"]}: reviewed binding absent'
                    page.screenshot(path=str(OUT / f'final-images-{size}-{qid}-answered.png'), full_page=True)
                    # The source-native masked micrograph and tiled question graph
                    # exercise the same real fullscreen viewer, including zoom.
                    if qid in {'marrow__PHYS_CH07_Q009', 'marrow__PHYS_CH06_Q007'}:
                        page.locator('.nk-marrow-figure-button').last.click()
                        page.wait_for_function('document.querySelector("#nk-source-viewer img")?.naturalWidth>0')
                        page.locator('#nk-source-viewer [data-z="+"]').click()
                        page.screenshot(path=str(OUT / f'final-images-{size}-{qid}-zoom.png'))
                        page.locator('#nk-source-viewer .nk-sv-close').click()
                    assert not errors, f'{qid}: browser errors {errors}'
                    results.append({'questionId': qid, 'viewport': size,
                                    'questionFigures': len(expected_question),
                                    'explanationFigures': len(expected_explanation)})
                    context.close()
            if only != 'tablet':
                healthy_open(browser, server.server_address[1])
                broken_file(browser, server.server_address[1])
                failed_question_file(browser, server.server_address[1])
                dead_picture_file(browser, server.server_address[1])
            browser.close()
        server.shutdown()
    (OUT / f'final-physiology-image-report{"-" + only if only else ""}.json').write_text(json.dumps(results, indent=2) + '\n')
    print('FINAL_PHYSIOLOGY_IMAGES_BROWSER_OK', len(results))


if __name__ == '__main__':
    main()
