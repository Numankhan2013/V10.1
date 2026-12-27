#!/usr/bin/env python3
"""UWorld question workspace: select then Submit, rail, tools, split explanation, CBT and review."""
import argparse
import json
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SIZES = {390: (390, 844), 820: (820, 1180), 1194: (1194, 834), 1440: (1440, 900)}
NOW = '''(()=>{const s=QB.getState().activeSession,id=s.questionIds[s.index];
  return {id,index:s.index,mode:s.mode,answer:s.answers[id]??null,submitted:!!s.submitted?.[id],attempts:(QB.getState().attempts[id]||[]).length,ids:s.questionIds}})()'''


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def submit(page):
    return page.get_by_role('button', name='Submit answer', exact=True)


def start_block(page):
    page.evaluate('QB.nav("uworld")')
    page.locator('.nk-uworld-collection').filter(has_text=re.compile('Cardiovascular')).click()
    page.locator('.nk-topic-row').first.click()
    page.locator('.nk-chapter-actions').get_by_role('button', name='Practice', exact=False).click()
    page.locator('.nk-uw-session').wait_for()


def check(page, width, output):
    options = page.locator('.nk-uw-session .option-list button.option')
    wide = width >= 768
    start_block(page)
    first = page.evaluate(NOW)
    assert len(first['ids']) > 5
    expect(submit(page)).to_be_disabled()

    # Choosing, changing and crossing out never reveal or record anything.
    options.nth(1).click()
    options.nth(0).click()
    expect(options.nth(0)).to_have_attribute('aria-pressed', 'true')
    expect(options.nth(1)).to_have_attribute('aria-pressed', 'false')
    options.nth(2).locator('.nk-uw-strike').click()
    expect(options.nth(2)).to_have_class(re.compile('nk-uw-struck'))
    now = page.evaluate(NOW)
    assert now['answer'] == 1 and not now['submitted'] and now['attempts'] == 0, now
    assert page.locator('.nk-uw-verdict,.nk-study-support,.option.correct,.option.wrong,.nk-uworld-option-percent').count() == 0
    page.screenshot(path=str(output / f'selected-{width}.png'))

    # Submit lands the result in place, once.
    page.evaluate('window.__stem=document.querySelector(".question-text")')
    submit(page).click()
    expect(page.locator('.nk-uw-verdict')).to_be_visible()
    now = page.evaluate(NOW)
    assert now['submitted'] and now['attempts'] == 1, now
    faded = '''s=>[...document.querySelectorAll(s)].filter(e=>Number(getComputedStyle(e).opacity)<1).map(e=>e.className)'''
    assert page.evaluate(faded, '.nk-source-section,.nk-question-note') == [], 'The explanation fades in over a blank pane'
    assert page.evaluate('__stem.isConnected'), 'Submitting replaced the question'
    assert submit(page).count() == 0 and page.locator('.option-list .correct').count() == 1
    expect(page.locator('.nk-uw-verdict')).to_contain_text('Answered correctly')
    expect(page.locator('.nk-uw-stars')).to_have_attribute('aria-label', re.compile(r'^Difficulty [1-5] of 5$'))
    # Read both boxes in one step: the result may still be scrolling into view.
    question, explanation = page.evaluate('''['.nk-uw-question','.nk-study-support'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}})''')
    if width >= 1100:
        assert explanation['x'] >= question['x'] + question['width'] - 1, 'Explanation is not beside the question'
        assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1'), 'The page scrolls behind the split view'
    else:
        assert explanation['y'] >= question['y'] + question['height'] - 1, 'Explanation is not below the question'
    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
    page.wait_for_timeout(300)
    page.screenshot(path=str(output / f'submitted-{width}.png'))

    # Redrawing an answered question shows the same result.
    verdict = page.locator('.nk-uw-verdict').inner_text()
    page.get_by_role('button', name='Next', exact=True).click()
    assert page.evaluate(NOW)['index'] == 1
    assert page.evaluate(faded, '.question-shell,.nk-session-count strong') == [], 'The next question fades in over a blank pane'
    page.get_by_role('button', name='Previous', exact=True).click()
    assert page.locator('.nk-uw-verdict').inner_text() == verdict
    page.get_by_role('button', name='Next', exact=True).click()

    mark = page.locator('.nk-uw-mark')
    mark.click()
    expect(mark).to_have_attribute('aria-pressed', 'true')
    expect(mark).to_contain_text('Mark question')
    assert mark.evaluate("e=>{const t=getComputedStyle(e).transform;return t==='none'?1:new DOMMatrix(t).a}") > .95, 'Marking shrinks the label'
    expect(page.locator('.nk-uw-rail-flag')).to_have_count(1)

    if wide:
        rail = page.locator('.nk-uw-rail-item')
        expect(rail).to_have_count(len(first['ids']))
        expect(rail.nth(0)).to_have_class(re.compile('is-(correct|incorrect)'))
        expect(rail.nth(1)).to_have_attribute('aria-current', 'true')
        rail.nth(3).click()
        assert page.evaluate(NOW)['index'] == 3
        rail.nth(1).click()
        expect(page.locator('.nk-uw-elapsed')).to_have_text(re.compile(r'^\d\d:\d\d:\d\d$'))
        page.get_by_role('button', name='Items', exact=True).click()
        expect(page.locator('.nk-uw-rail')).to_be_hidden()
        page.get_by_role('button', name='Items', exact=True).click()
        expect(page.locator('.nk-uw-rail')).to_be_visible()
    else:
        page.get_by_role('button', name='Tools', exact=True).click()
        expect(page.locator('.nk-uw-tools')).to_be_visible()
    page.get_by_role('button', name='Calculator', exact=True).click()
    calculator = page.locator('#nk-uw-calc')
    for key in ['1', '2', '×', '3', '=']:
        calculator.get_by_role('button', name=key, exact=True).click()
    expect(calculator.locator('output')).to_have_text('36')
    calculator.get_by_role('button', name='Close calculator', exact=True).click()
    expect(calculator).to_have_count(0)
    # Escape closes it even when focus is elsewhere.
    page.evaluate("QB.nkUwTool('calc')")
    expect(calculator).to_have_count(1)
    page.evaluate('document.activeElement?.blur()')
    page.keyboard.press('Escape')
    expect(calculator).to_have_count(0)

    # Keyboard: a letter chooses, Shift + letter crosses out, Enter submits and then moves on.
    page.keyboard.press('b')
    page.keyboard.press('Shift+C')
    expect(options.nth(2)).to_have_class(re.compile('nk-uw-struck'))
    assert page.evaluate(NOW)['answer'] == 2 and not page.evaluate(NOW)['submitted']
    # Marking a question keeps its unsubmitted choice.
    mark.click()
    mark.click()
    assert page.evaluate(NOW)['answer'] == 2 and not page.evaluate(NOW)['submitted']
    expect(submit(page)).to_be_enabled()
    page.evaluate('document.activeElement?.blur()')
    # A held Enter submits once: it neither rates the question nor skips the result.
    for _ in range(4):
        page.keyboard.down('Enter')
    page.keyboard.up('Enter')
    # Neither does an impatient second and third tap.
    page.keyboard.press('Enter')
    page.keyboard.press('Enter')
    expect(page.locator('.nk-uw-verdict')).to_be_visible()
    page.wait_for_timeout(150)
    now = page.evaluate(NOW)
    assert now['index'] == 1 and now['submitted'] and now['attempts'] == 1, now
    assert page.locator('.nk-fsrs-pill[aria-pressed="true"]').count() == 0, 'The Enter that submitted also rated the question'

    # An unsubmitted choice survives Pause and Continue, still unsubmitted.
    page.get_by_role('button', name='Next', exact=True).click()
    options.nth(0).click()
    held = page.evaluate(NOW)
    # A choice still waiting for Submit is not counted as answered.
    page.evaluate('QB.openSessionReview()')
    review = page.locator('#nk-session-review')
    expect(review.locator('.nk-session-review-summary strong')).to_contain_text('2 answered')
    expect(review.locator('.nk-session-review-q').nth(2)).to_contain_text('Not submitted')
    page.evaluate('QB.__sessionReviewClose()')
    # Leaving by address asks once; Stay keeps the question and raises nothing else.
    asked = []
    def stay(dialog):
        asked.append(dialog.message)
        dialog.dismiss()
    page.once('dialog', stay)
    page.evaluate('location.hash="#uworld"')
    page.wait_for_timeout(300)
    assert len(asked) == 1 and 'will be saved' in asked[0], asked
    assert page.locator('#nk-abandon-confirm').count() == 0, 'Stay opened the Abandon sheet'
    assert page.evaluate('location.hash') == '#practice' and page.evaluate(NOW)['id'] == held['id']
    page.evaluate('QB.nkPausePractice()')
    page.evaluate('QB.nav(\"dashboard\")')  # Pause returns to the opening page
    page.locator('.nk-home-focus-action').click()
    page.locator('.nk-uw-session').wait_for()
    back = page.evaluate(NOW)
    assert back['id'] == held['id'] and back['ids'] == held['ids'] and back['answer'] == 1 and not back['submitted'], back
    expect(submit(page)).to_be_enabled()

    # Timed CBT: no Submit, no feedback, the shared timer; then review.
    page.evaluate('() => {const s=QB.getState();s.activeSession=null;s.normalPracticeCheckpoints=[];s.normalPracticeCheckpoint=null;QB.saveState();}')
    page.evaluate('QB.nav("tests")')
    page.get_by_role('button', name='Build a test').click()
    page.get_by_role('button', name='Clear all', exact=True).click()
    page.locator('.nk-cbt-builder .nk-module-subject').filter(has_text='UWorld · Cardiovascular').click()
    page.get_by_role('button', name='Continue to topics', exact=True).click()
    page.get_by_role('button', name='Continue to questions', exact=True).click()
    page.locator('#nk-cbt-custom-count').fill('5')
    page.get_by_role('button', name='Start test', exact=True).click()
    page.wait_for_function('QB.getState().activeSession?.mode==="exam"')
    options.first.wait_for()
    assert submit(page).count() == 0
    assert page.locator('.nk-uw-session .bookmark-toggle').count() == 0, 'A timed block shows two marks'
    expect(page.locator('#exam-timer')).to_have_count(1)
    expect(page.locator('#exam-timer')).to_be_visible()
    page.wait_for_function('''() => [...document.querySelectorAll('img[data-uworld-essential="true"]')].every(i=>i.complete&&i.naturalWidth>0)''')
    options.nth(1).click()
    expect(options.nth(1)).to_have_class(re.compile('selected'))
    assert page.locator('.nk-uw-verdict,.option.correct,.option.wrong').count() == 0
    if wide:
        expect(page.locator('.nk-uw-rail-item').first).to_have_class(re.compile('is-answered'))
    mark = page.get_by_role('button', name='Mark for review')
    mark.click()
    expect(page.get_by_role('button', name='Marked for review')).to_have_attribute('aria-pressed', 'true')
    expect(page.locator('.nk-uw-rail-flag')).to_have_count(1)
    page.get_by_role('button', name='Next', exact=True).click()
    page.get_by_role('button', name='Previous', exact=True).click()
    for name in ['Previous', 'Next']:
        box = page.get_by_role('button', name=name, exact=True).bounding_box()
        assert (box['y'] < 80) if wide else (box['y'] > 700), 'Navigation left its bar'
    page.screenshot(path=str(output / f'cbt-{width}.png'))
    page.evaluate('QB.openSessionReview()')
    page.locator('#nk-session-review').get_by_role('button', name='Submit Test', exact=True).click()
    page.locator('[data-v102-review-cta]').click()
    page.wait_for_function('QB.getState().activeSession?.mode==="review"')
    expect(page.locator('.nk-uw-verdict')).to_be_visible()
    expect(page.locator('.nk-uworld-explanation')).to_be_visible()
    page.get_by_role('button', name='Next', exact=True).click()
    expect(page.locator('.nk-uw-verdict')).to_contain_text('Omitted')
    page.screenshot(path=str(output / f'review-{width}.png'))
    page.evaluate('QB.endReview()')

    # Choices that are pictures show every picture, and a three-column table fits a phone.
    page.evaluate('QB.practiceOne("UWORLD_209")')
    page.locator('.nk-uw-session').wait_for()
    pictures = page.locator('.nk-uw-session .option-list img')
    expect(pictures).to_have_count(5)
    for i in range(5):
        pictures.nth(i).scroll_into_view_if_needed()
    page.wait_for_function('''() => [...document.querySelectorAll('.nk-uw-session .option-list img')].every(i=>i.complete&&i.naturalWidth>200)''')
    page.screenshot(path=str(output / f'pictures-{width}.png'))
    page.evaluate('() => {const s=QB.getState();s.activeSession=null;QB.saveState();QB.practiceOne("UWORLD_19550")}')
    page.locator('.nk-uw-session .nk-uworld-table-scroll').first.wait_for()
    assert page.locator('.nk-uw-session .nk-uworld-table-scroll').first.evaluate('b=>b.scrollWidth<=b.clientWidth+1'), 'The table is cut off'
    page.evaluate('() => {const s=QB.getState();s.activeSession=null;QB.saveState();}')

    # The explanation reads prose, then figures, then the other choices; its bullets are a list.
    page.evaluate('QB.practiceOne("uw2024_biochem_757")')
    assert page.evaluate('QB.getState().activeSession.title') == 'UWorld question 757'
    options.nth(1).click()
    submit(page).click()
    # Each percentage follows its choice's last word, also when the choice wraps.
    assert page.locator('.option-list .option-text > .nk-uworld-option-percent').count() == page.locator('.option-list .option').count()
    reading = page.locator('.nk-uw-session .nk-uworld-reading')
    expect(reading.locator('.nk-uworld-list > li')).to_have_count(2)
    assert '•' not in reading.inner_text()
    assert reading.evaluate('''r=>{const at=s=>[...r.querySelectorAll('*')].indexOf(r.querySelector(s));return at('.nk-uworld-list')<at('.nk-uworld-figure')&&[...r.querySelectorAll('.nk-uworld-figure')].every(f=>f.compareDocumentPosition(r.querySelector('.nk-uworld-choices'))&4)}''')
    figure = reading.locator('.nk-uworld-figure').first
    figure.scroll_into_view_if_needed()
    page.wait_for_function('''()=>{const i=document.querySelector('.nk-uworld-reading .nk-uworld-figure img');return i.complete&&i.naturalWidth>0}''')
    assert figure.evaluate('''f=>f.querySelector('button>span:not(.nk-uworld-figure-missing)').getBoundingClientRect().top>=f.querySelector('img').getBoundingClientRect().bottom-1'''), 'The enlarge control covers the figure'
    figure.locator('button').click()
    page.wait_for_function('''()=>document.querySelector('#nk-source-viewer img')?.naturalWidth>0''')
    page.wait_for_timeout(200)
    assert page.evaluate('''()=>{const i=document.querySelector('#nk-source-viewer img'),a=i.getBoundingClientRect(),b=i.parentElement.getBoundingClientRect();return a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1}'''), 'The enlarged figure does not fit'
    page.keyboard.press('Escape')
    # Back from the results reaches My UWorld even when the finished session's own entry lies underneath.
    page.evaluate('QB.getState().activeSession.originRoute="uworld"')
    page.evaluate('QB.finishPracticeSession?.()??QB.endSession()')
    page.locator('.nk-na-back').wait_for()
    expect(page.locator('.nk-na-back')).to_have_attribute('aria-label', 'Back to My UWorld')
    page.evaluate('()=>{const r=location.hash;history.replaceState(null,"","#practice");history.pushState(null,"",r);}')
    page.locator('.nk-na-back').click()
    page.wait_for_function('location.hash==="#uworld"')
    page.get_by_role('heading', name='My UWorld', exact=True).wait_for()
    page.evaluate('() => {const s=QB.getState();s.activeSession=null;QB.saveState();}')

    # A tall question picture gives way to the choices on a tablet.
    if width == 820:
        page.evaluate('QB.practiceOne("UWORLD_12257")')
        page.wait_for_function('''()=>{const i=document.querySelector('.nk-uworld-figure.is-question img');return i?.complete&&i.naturalWidth>0&&parseFloat(i.style.maxHeight)>=220}''')
        page.evaluate('() => {const s=QB.getState();s.activeSession=null;QB.saveState();}')
    # A finished page is never hidden while it slides in.
    assert page.evaluate('''()=>new Promise(done=>{QB.nav('analytics');requestAnimationFrame(()=>requestAnimationFrame(()=>done([document.querySelector('main.page'),...document.querySelectorAll('main.page section')].every(n=>+getComputedStyle(n).opacity>.9))))})'''), 'The page is hidden on arrival'

    # Other banks keep their own screen and answer on tap.
    page.evaluate('QB.practiceOne("physiology-1-1")')
    page.wait_for_function('QB.getState().activeSession?.mode==="practice"')
    page.locator('.option-list button').first.wait_for()
    assert page.locator('.nk-uw-session').count() == 0 and not page.evaluate('document.documentElement.hasAttribute("data-nk-uw")')
    page.locator('.option-list button').first.click()
    assert page.evaluate(NOW)['submitted']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', help='Verify a hosted preview instead of build/web')
    parser.add_argument('--widths', default='390,820,1194,1440')
    args = parser.parse_args()
    output = ROOT / 'build/uworld-workspace-checks'
    output.mkdir(parents=True, exist_ok=True)
    server = None
    if not args.url:
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT / 'build/web')))
        threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = args.url.rstrip('/') if args.url else f'http://127.0.0.1:{server.server_port}'
    done = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for width in map(int, args.widths.split(',')):
                size = SIZES[width]
                context = browser.new_context(viewport={'width': size[0], 'height': size[1]}, service_workers='block',
                                              has_touch=width <= 820, is_mobile=width <= 820)
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda e, errors=errors: errors.append(str(e)))
                page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
                page.goto(origin, wait_until='domcontentloaded')
                page.wait_for_function('!!window.QB')
                try:
                    check(page, width, output)
                except Exception:
                    page.screenshot(path=str(output / f'failure-{width}.png'))
                    raise
                assert not errors, errors
                done.append(width)
                context.close()
            browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
    print('UWORLD_WORKSPACE_BROWSER_OK', json.dumps({'widths': done}))


if __name__ == '__main__':
    main()
