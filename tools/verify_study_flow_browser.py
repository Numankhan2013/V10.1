#!/usr/bin/env python3
"""Exercise draft continuity, progressive search and module focus on phone/tablet."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import threading
from playwright.sync_api import sync_playwright
from verify_learning_insights_browser import PROBE
from app_page import built_page
ROOT=Path(__file__).resolve().parents[1]
def assert_no_ios_zoom(field,label):
    # Text fields below 16px make iOS zoom the page on focus.
    size=field.evaluate('n=>getComputedStyle(n).fontSize')
    assert float(size[:-2])>=16,f'{label} input is {size}; below 16px iOS zooms on focus'
def main():
    web = ROOT/'build/web'
    html = built_page(web)
    assert '/* ── nk-visual-refinement-v1 ── */' in html
    probe = PROBE+'window.__visualQuestion=()=>nkCurrentQuestion();window.__studyPersistence=saveState;window.__studyFailSave=()=>{saveState=()=>false;};window.__studyRestoreSave=()=>{saveState=window.__studyPersistence;};\n'
    diagnostic = html.replace('  window.QB={', probe+'  window.QB={', 1).encode()

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path.split('?',1)[0] in ('/','/index.html'):
                self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers()
                try:
                    self.wfile.write(diagnostic)
                except (BrokenPipeError,ConnectionResetError):
                    pass
            else:
                super().do_GET()

        def log_message(self,*_):
            pass

    server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(web)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    output = ROOT/'build/study-flow-checks';output.mkdir(exist_ok=True)
    reports=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            for width,height in [(390,844),(820,1180)]:
                context=browser.new_context(viewport={'width':width,'height':height},service_workers='block',has_touch=True,is_mobile=True)
                page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin) else r.abort())
                page.goto(origin);page.wait_for_function('QB?.getState');page.evaluate('QB.startAllPractice()')
                page.wait_for_selector('.option-list button');q=page.evaluate('__visualQuestion()')
                page.locator('.option-list button').nth(int(q['correctOption'])-1).click()
                bar=page.locator('.nk-question-note .nk-note-bar')
                barBox=bar.bounding_box()
                assert barBox['height']<=96,('note bar should stay compact',width,barBox)
                bar.click();sheet=page.locator('.nk-note-page');sheet.wait_for(state='visible')
                sheet.locator('.nk-np-add-menu').get_by_role('menuitem',name='Text',exact=True).click()
                save=sheet.get_by_role('button',name='Save',exact=True);bounds=save.bounding_box()
                assert bounds['y']>=0 and bounds['y']+bounds['height']<=height,('editor hidden',width,bounds)
                draft='Recall cue with α and العربية <script>safe</script>'
                sheet.locator('textarea').fill(draft)
                page.screenshot(path=str(output/f'note-{width}.png'))
                assert not page.evaluate('Object.values(QB.getState().questionNotes||{}).some(n=>n.text?.includes("Recall cue"))'),'draft persisted without Save'
                sheet.locator('.nk-note-cancel').click()
                assert sheet.locator('textarea').count()==0 and not page.evaluate('Object.values(QB.getState().questionNotes||{}).some(n=>n.text?.includes("Recall cue"))'),'Cancel must discard'
                # The add menu morphs open; a tap during the morph can miss, so retry until the editor opens.
                for _ in range(3):
                    if sheet.locator('textarea').count():break
                    if not sheet.locator('.nk-np-add-menu').get_by_role('menuitem',name='Text',exact=True).is_visible():
                        sheet.locator('.nk-np-add-btn').click()
                    sheet.locator('.nk-np-add-menu').get_by_role('menuitem',name='Text',exact=True).click()
                    try:sheet.locator('textarea').wait_for(timeout=3000)
                    except Exception:pass
                assert sheet.locator('textarea').input_value()==''
                sheet.locator('textarea').fill(draft);save.click()
                # Geist commits the save after its ~560 ms check animation; wait for the real save.
                sheet.locator('textarea').wait_for(state='detached',timeout=5000)
                assert sheet.locator('.nk-note-readonly').inner_text()==draft
                # The block menu opens with a short morph; retry the Edit tap until the editor opens.
                for _ in range(3):
                    if sheet.locator('textarea').count():break
                    if not page.locator('.nk-nb-menu').get_by_role('menuitem',name='Edit',exact=True).is_visible():
                        sheet.locator('.nk-nb[data-i="0"] .nk-nb-dots').click()
                    page.locator('.nk-nb-menu').get_by_role('menuitem',name='Edit',exact=True).click()
                    try:sheet.locator('textarea').wait_for(timeout=3000)
                    except Exception:pass
                sheet.locator('textarea').fill('Failed save: keep my recall cue')
                page.evaluate('__studyFailSave()');sheet.get_by_role('button',name='Save',exact=True).click()
                sheet.locator('.nk-nb-edit-actions [role="status"]').filter(has_text='Save failed').wait_for(timeout=5000)
                assert sheet.locator('textarea').input_value()=='Failed save: keep my recall cue'
                assert page.evaluate('Object.values(QB.getState().questionNotes).some(n=>n.text.includes("<script>safe</script>"))')
                page.evaluate('__studyRestoreSave()');sheet.locator('.nk-note-cancel').click()
                sheet.get_by_role('button',name='Close notes').click()
                assert 'Recall cue' in bar.inner_text() and page.locator('.nk-note-page').count()==0
                page.evaluate("QB.nav('notes')")
                notesSearch=page.locator('.nk-notes-search input');notesSearch.fill('Recall cue')
                assert_no_ios_zoom(notesSearch,'notes search')
                assert page.locator('.nk-notes-search svg').count()==1
                page.locator('.nk-notes-item:visible button').first.click();page.wait_for_selector('.option')
                assert page.evaluate('QB.getState().activeSession.originRoute')=='notes'
                page.locator('.option').first.click();page.evaluate('QB.endSession()')
                page.locator('.nk-na-back').wait_for();assert page.locator('.nk-na-back').get_attribute('aria-label')=='Back to notes'
                page.locator('.nk-na-back').click();page.wait_for_selector('.nk-notes-search input')
                assert page.locator('.nk-notes-search input').input_value()=='Recall cue'
                assert page.locator('.nk-notes-item:visible').count()==1
                page.screenshot(path=str(output/f'notes-return-{width}.png'))
                page.evaluate("QB.nav('question-search')")
                page.locator('.nk-question-search-filters select').first.select_option('Anatomy')
                page.evaluate('window.__oldRow=document.querySelector(".nk-question-search-item")')
                count=page.locator('.nk-question-search-item').count()
                more=page.locator('.nk-question-search-more');more.focus();page.keyboard.press('Enter')
                assert page.evaluate('__oldRow.isConnected')
                assert page.locator('.nk-question-search-item').count()==count+30
                assert page.evaluate('document.activeElement.closest(".nk-question-search-item")!==null'),'pagination lost keyboard focus'
                for _ in range(4):
                    page.locator('.nk-question-search-more').click()
                    assert page.evaluate('__oldRow.isConnected')
                ids=page.locator('.nk-question-search-id').all_text_contents()
                assert len(ids)==len(set(ids))==180,'duplicate or dropped results after repeated append'
                page.screenshot(path=str(output/f'search-{width}.png'))
                # A topic's Back button returns to the list where it was left.
                page.evaluate("QB.openBank('Physiology','PrepLadder')");page.wait_for_timeout(500);page.evaluate('scrollTo(0,900)');left=page.evaluate('scrollY')
                assert left>300;page.locator('[onclick*="openChapter"]').nth(12).evaluate('n=>n.click()');page.locator('.nk-topic-map').wait_for();page.wait_for_timeout(300)
                page.locator('.nk-back-link').first.click();page.wait_for_timeout(500)
                assert abs(page.evaluate('scrollY')-left)<5,'the topic list lost its place'
                # A booked test opens on time while its ticket is on screen.
                page.evaluate("""()=>{const s=QB.getState();s.scheduledMocks=[{id:'clock',name:'Clock',questionIds:['physiology-12-1','physiology-12-2'],at:Date.now()+2500,createdAt:Date.now()-9e6,marking:{correct:1,wrong:0,blank:0},seconds:60}];QB.nav('tests')}""")
                page.locator('[data-sched-ticket="clock"].is-upcoming').wait_for();page.locator('[data-sched-ticket="clock"].is-open .nk-sched-go').wait_for(timeout=8000)
                page.evaluate('QB.getState().scheduledMocks=[]')
                page.evaluate('QB.openStudyModuleBuilder()')
                page.get_by_role('button',name='Continue',exact=True).click()
                assert page.evaluate('document.activeElement.matches(".nk-module-builder h1")')
                page.get_by_role('button',name='Select all',exact=True).click()
                page.get_by_role('button',name='Continue to questions',exact=True).click()
                custom=page.get_by_role('button',name='Custom',exact=True);custom.focus();page.keyboard.press('Enter')
                assert page.evaluate('document.activeElement.textContent==="Custom"')
                assert_no_ios_zoom(page.locator('.nk-module-count-block input'),'module custom count')
                countInput=page.locator('#nk-module-custom-count')
                for invalid in ['', '0', '501', '1.5']:
                    countInput.fill(invalid)
                    assert page.get_by_role('button',name='Continue',exact=True).is_disabled(),('invalid count advanced',invalid)
                    assert countInput.get_attribute('aria-invalid')=='true'
                    assert 'whole number from 1 to 500' in page.locator('#nk-module-availability').inner_text()
                countInput.fill('24')
                assert page.get_by_role('button',name='Continue',exact=True).is_enabled()
                assert countInput.get_attribute('aria-invalid')=='false'
                page.get_by_role('button',name='Continue',exact=True).click()
                assert_no_ios_zoom(page.locator('.nk-module-name input'),'module name')
                assert page.evaluate('document.activeElement.matches(".nk-module-builder h1")')
                gap=page.locator('.nk-module-builder-card').evaluate('n=>n.getBoundingClientRect().bottom-n.lastElementChild.getBoundingClientRect().bottom')
                assert gap<=24,('review leaves oversized blank space',width,gap)
                page.screenshot(path=str(output/f'module-review-{width}.png'))
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
                assert not errors,errors
                reports.append({'width':width,'draft_save_cancel':True,'editor_clear':True,'append_and_focus':True,'module_focus':True,'notes_roundtrip':True,'save_failure':True,'invalid_counts':True,'repeat_pagination':True})
                context.close()
            browser.close()
    finally:
        server.shutdown();server.server_close()
    (output/'report.json').write_text(json.dumps(reports,indent=2))
    print('STUDY_FLOW_BROWSER_OK',json.dumps(reports))
if __name__=='__main__':main()
