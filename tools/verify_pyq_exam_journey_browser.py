#!/usr/bin/env python3
"""Exercise source-labelled PYQ and mixed CBT journeys in the generated PWA."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from playwright.sync_api import expect, sync_playwright
from app_page import built_page
import prepladder_qbank_bank as web_export

# PYQ lessons of the PDF banks, with the web-export questions merged into them.
PDF_BANKS = (('Anatomy', 14), ('Physiology', 20), ('Biochemistry', 19), ('Microbiology', 6), ('Pathology', 27), ('Pharmacology', 16))
PYQ = {subject: web_export.shipped_counts(subject.lower())['pyq'] for subject, _ in PDF_BANKS}
# The web-export subjects bring their own PYQ lessons.
from question_repeats import offered
NEW_PYQ = [t for r in web_export.app_records() for t in offered(r)['topics'] if t.get('pyq')]
ALL_TOPICS = 102 + len(NEW_PYQ)
ALL_PYQ = 3293 + sum(PYQ.values()) - (475 + 451 + 492 + 610 + 615 + 650) + sum(t['questionCount'] for t in NEW_PYQ)


ROOT = Path(__file__).resolve().parents[1]


STOP_TIMERS='()=>{const top=setTimeout(()=>{},0);for(let id=1;id<=top;id++)clearInterval(id);}'

def main() -> None:
    web = ROOT / 'build/web'
    assert 'NK_BANK_AWARE_CBT_BUILDER_V1_START' in built_page(web)
    output = ROOT / 'build/ui-checks'
    output.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(web)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width, height in ((390, 844), (820, 1180)):
                context = browser.new_context(viewport={'width': width, 'height': height}, service_workers='block')
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
                page.goto(origin + '/#tests', wait_until='domcontentloaded')
                page.wait_for_function('window.QB?.getState')

                def open_builder():
                    page.evaluate("window.QB.nav('tests')")
                    page.get_by_role('button', name='Build a test').click()
                    page.wait_for_url('**/#test-builder')

                def bank_row(bank, subject):
                    # Geist groups bank rows under a per-bank heading instead of repeating
                    # the bank name on every row: pick the subject row inside that group.
                    group = page.locator('.nk-cbt-builder .nkg-bank-group').filter(has=page.locator('header h3', has_text=bank))
                    expect(group).to_have_count(1)
                    row = group.locator('.nk-module-subject').filter(has_text=subject)
                    expect(row).to_have_count(1)
                    return row

                def choose_prep(subject):
                    page.get_by_role('button', name='Clear all').click()
                    bank_row('PrepLadder', subject).click()
                    page.get_by_role('button', name='Continue to topics').click()

                for subject, topics, questions in ((subject, topics, PYQ[subject]) for subject, topics in PDF_BANKS):
                    open_builder()
                    choose_prep(subject)
                    toggle = page.locator('#nk-cbt-pyq-toggle')
                    # Geist renders the topic tools as wrapping chips: on a phone the PYQ chip may
                    # take its own row, but every chip must stay fully on screen, unclipped,
                    # non-overlapping and aligned with the other chips in its row.
                    tools = page.locator('.nk-cbt-topic-tools button').evaluate_all("""(nodes)=>nodes.map(node=>{const r=node.getBoundingClientRect();
                        return {top:r.top,left:r.left,right:r.right,bottom:r.bottom,clipped:node.scrollWidth>node.clientWidth+1}})""")
                    assert len(tools) == 3, tools
                    viewport_width = page.evaluate('innerWidth')
                    assert all(t['left'] >= 0 and t['right'] <= viewport_width and not t['clipped'] for t in tools), tools
                    assert all(a['right'] <= b['left'] or b['right'] <= a['left'] or a['bottom'] <= b['top'] or b['bottom'] <= a['top']
                               for i, a in enumerate(tools) for b in tools[i + 1:]), tools
                    rows = []
                    for t in sorted(tools, key=lambda t: t['top']):
                        if rows and abs(t['top'] - rows[-1][0]['top']) < 3:
                            rows[-1].append(t)
                        else:
                            rows.append([t])
                    assert len(rows) <= 2 and all(abs(t['top'] - row[0]['top']) < 3 for row in rows for t in row), tools
                    if width >= 768:
                        assert len(rows) == 1, ('tablet keeps the topic tools on one row', tools)
                    expect(toggle.locator('small')).to_have_text(f'{topics:,} topics · {questions:,} Q')
                    before = page.locator('#nk-cbt-footer-count').inner_text()
                    toggle.click()
                    expect(toggle).to_have_attribute('aria-pressed', 'true')
                    expect(page.locator('#nk-cbt-footer-count')).to_have_text(f'{topics:,} topics · {questions:,} questions')
                    toggle.click()
                    expect(toggle).to_have_attribute('aria-pressed', 'false')
                    # Turning PYQs off returns to the selection made before turning them on.
                    expect(page.locator('#nk-cbt-footer-count')).to_have_text(before)

                open_builder()
                page.get_by_role('button', name='Clear all').click()
                bank_row('Marrow', 'Anatomy').click()
                page.get_by_role('button', name='Continue to topics').click()
                before_empty = page.locator('#nk-cbt-footer-count').inner_text()
                expect(page.locator('#nk-cbt-pyq-toggle')).to_be_disabled()
                expect(page.locator('#nk-cbt-footer-count')).to_have_text(before_empty)
                expect(page.locator('.nk-cbt-pyq-empty')).to_contain_text('no previous-year questions')

                open_builder()
                page.get_by_role('button', name='Select all').click()
                page.get_by_role('button', name='Continue to topics').click()
                expect(page.locator('#nk-cbt-pyq-toggle small')).to_have_text(f'{ALL_TOPICS} topics · {ALL_PYQ:,} Q')
                page.locator('#nk-cbt-pyq-toggle').click()
                expect(page.locator('#nk-cbt-pyq-toggle')).to_have_attribute('aria-pressed', 'true')
                expect(page.locator('#nk-cbt-footer-count')).to_have_text(f'{ALL_TOPICS:,} topics · {ALL_PYQ:,} questions')
                page.screenshot(path=str(output / f'pyq-topics-{width}.png'), full_page=True)
                page.get_by_role('button', name='Continue to questions').click()
                page.locator('#nk-cbt-custom-count').fill('2')
                page.get_by_role('button', name='Start test').click()
                page.wait_for_function("window.QB.getState().activeSession?.mode==='exam'")
                session = page.evaluate('window.QB.getState().activeSession')
                assert session['title'] == 'Previous year questions test' and len(session['questionIds']) == 2, session
                assert page.locator('.option-list .correct').count() == 0
                first = session['questionIds'][0]
                wrong = page.evaluate('''id=>{
                  const q=[...(window.NK_DATA_MARROW_DATA?.records||[]).flatMap(r=>r.questions||[]),...(window.QBANK_DATA?.questions||[]),...(window.SUBJECT_QBANK_DATA.subjects||[]).flatMap(r=>r.questions||[])].find(q=>String(q.id)===String(id));
                  return Number(q.correctOption)%4+1;
                }''', first)
                page.locator('.option-list button').nth(wrong - 1).click()
                assert page.evaluate('window.QB.getState().activeSession.answers',)[first] == wrong
                assert page.locator('.option-list .correct').count() == 0
                page.evaluate('window.QB.submitExam(false)')
                page.wait_for_function("location.hash.startsWith('#result') && !window.QB.getState().activeSession")
                test = page.evaluate('window.QB.getState().tests.at(-1)')
                assert test['title'] == 'Previous year questions test' and test['answers'][first] == wrong
                expect(page.get_by_role('heading', name='Topic breakdown')).to_be_visible()
                page.get_by_role('button', name='Review Solutions', exact=True).click()
                page.wait_for_function("window.QB.getState().activeSession?.mode==='review'")
                page.locator('#cr-grid').click()
                # Exercise the old 0/80/250 ms submission-cleanup window: a
                # newly opened Review navigator belongs to this new session.
                page.wait_for_timeout(300)
                expect(page.locator('#qb-question-navigator')).to_be_visible()
                page.locator('#qb-question-navigator').get_by_role('button', name='End Review', exact=True).click()
                expect(page.get_by_role('heading', name='Topic breakdown')).to_be_visible()
                page.evaluate("window.QB.nav('tests')")
                expect(page.locator('.nk-test-history')).to_contain_text('Previous year questions test')
                page.evaluate('id=>window.QB.nav(\'result\',id)', test['id'])
                page.get_by_role('button', name='Practise missed questions').click()
                page.wait_for_function("window.QB.getState().activeSession?.context==='cbt-followup'")
                followup = page.evaluate('window.QB.getState().activeSession')
                assert first in followup['questionIds']

                # A regular topic added after the PYQ action creates a mixed source set.
                page.evaluate("()=>{window.QB.endSession();window.QB.nav('tests');}")
                open_builder()
                choose_prep('Anatomy')
                page.locator('#nk-cbt-pyq-toggle').click()
                regular = page.locator('.nk-cbt-topic-group .nk-cbt-topic').filter(has_not_text='· PYQs').first
                regular.click()
                selected_count = int(page.locator('#nk-cbt-footer-count').inner_text().split(' topics')[0].replace(',', ''))
                assert selected_count == 15
                expect(page.locator('#nk-cbt-pyq-toggle')).to_have_attribute('aria-pressed', 'true')
                page.get_by_role('button', name='Continue to questions').click()
                pool = int(page.locator('.nk-cbt-summary > div').nth(1).locator('strong').inner_text().split()[0].replace(',', ''))
                page.locator('#nk-cbt-custom-count').fill(str(pool))
                page.get_by_role('button', name='Start test').click()
                page.wait_for_function("window.QB.getState().activeSession?.mode==='exam'")
                mixed = page.evaluate('window.QB.getState().activeSession')
                assert mixed['title'] != 'Previous year questions test' and len(mixed['questionIds']) == pool
                page.evaluate('window.QB.submitExam(false)')
                expect(page.get_by_role('heading', name='Topic breakdown')).to_be_visible()
                saved = page.evaluate('window.QB.getState().tests.at(-1)')
                assert saved['title'] != 'Previous year questions test' and saved['total'] == pool
                assert page.locator('.nk-cbt-analysis-row').count() >= 2
                page.screenshot(path=str(output / f'pyq-mixed-result-{width}.png'), full_page=True)

                for bank in ('PrepLadder', 'Marrow'):
                    topic = page.evaluate("""bank=>bank==='PrepLadder'
                      ?window.SUBJECT_QBANK_DATA.subjects.find(r=>r.subject==='Anatomy').topics[0].id:'1'""", bank)
                    page.evaluate('''({bank,topic})=>window.QB.nkOpenSubjectChapter('Anatomy',bank,topic)''', {'bank': bank, 'topic': topic})
                    page.wait_for_function("location.hash.startsWith('#chapter')")
                    page.evaluate('topic=>window.QB.nkStartTopicTimedTest(topic)', topic)
                    page.wait_for_function("window.QB.getState().activeSession?.timerMode==='per-question'")
                    strict = page.evaluate('window.QB.getState().activeSession')
                    assert len(strict['questionIds']) > 1
                    # Stop this page's 250 ms exam ticker first: the expiry must be found by the
                    # reloaded page's boot recovery, not raced by the old page just before reload.
                    page.evaluate(STOP_TIMERS)
                    page.evaluate('''()=>{const s=window.QB.getState().activeSession;
                      s.strictQuestionStartedAt=Date.now()-61000;window.QB.saveState();}''')
                    page.reload(wait_until='domcontentloaded')
                    page.wait_for_function("window.QB.getState().activeSession?.index===1")
                    after_reload = page.evaluate('window.QB.getState().activeSession')
                    assert after_reload['strictExpired'][strict['questionIds'][0]] is True
                    assert page.locator('.option-list .correct').count() == 0
                    page.evaluate(STOP_TIMERS)
                    page.evaluate('''()=>{const s=window.QB.getState().activeSession;
                      s.index=s.questionIds.length-1;
                      for(const id of s.questionIds.slice(0,-1)){s.strictExpired[id]=true;s.strictQuestionTime[id]=60000;}
                      s.questionEnteredAt=Date.now()-61000;s.strictQuestionStartedAt=s.questionEnteredAt;
                      window.QB.saveState();}''')
                    page.reload(wait_until='domcontentloaded')
                    page.wait_for_function("!window.QB.getState().activeSession && location.hash.startsWith('#result')")
                    completed = page.evaluate('window.QB.getState().tests.at(-1)')
                    assert completed['timerMode'] == 'per-question' and completed['autoSubmitted'] is True
                assert not errors, errors
                context.close()
            browser.close()
    finally:
        server.shutdown()
    print(f'PYQ_EXAM_JOURNEY_BROWSER_OK verified={ALL_PYQ}/{ALL_TOPICS} subsets=true pyq=true mixed=true history=true review=true followup=true phone_tablet=true')


if __name__ == '__main__':
    main()
