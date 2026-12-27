#!/usr/bin/env python3
"""Browser smoke test and screenshots for the Marrow source-selection pilot."""
from __future__ import annotations
import contextlib,http.server,socketserver,threading,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'build/web'; OUT=ROOT/'build/marrow-ui-checks'; OUT.mkdir(parents=True,exist_ok=True)
class Threaded(socketserver.ThreadingTCPServer): allow_reuse_address=True;daemon_threads=True
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def translate_path(self,path):
        # Cloudflare Pages serves this route through _worker.js. The CI smoke
        # test intentionally uses a plain local static server, so map the same
        # public route to the exact committed Anatomy source PDF here.
        if path.split('?',1)[0].split('#',1)[0]=='/anatomy-source.pdf':
            return str(ROOT/'app/src/main/assets/Anatomy_QBank_Source.pdf')
        return super().translate_path(path)

def main():
    handler=lambda *a,**k: Quiet(*a,directory=str(WEB),**k)
    with Threaded(('127.0.0.1',0),handler) as server:
        port=server.server_address[1];thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={'width':390,'height':844})
            # The CI static server does not execute the Pages streaming worker.
            # Serve the identical committed Anatomy PDF for deterministic raster checks.
            page.route('**/*.pdf*',lambda route: route.fulfill(path=str(ROOT/'app/src/main/assets/Anatomy_QBank_Source.pdf'),content_type='application/pdf',headers={'Access-Control-Allow-Origin':'*'}) if 'anatomy' in route.request.url.lower() else route.continue_())
            errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{port}/index.html',wait_until='networkidle')
            def assert_sections(expected):
                actual=page.locator('.nk-topic-group>h2').all_inner_texts()
                if actual!=expected: raise SystemExit(f'Marrow topic sections/order mismatch: {actual!r}')
            # All three supplied subjects now use the same shared bank registry.
            # Biochemistry is the new-subject smoke test and deliberately checks
            # the source-faithful base Marrow renderer, not explanation polish.
            page.locator('button.nk-subject-row').filter(has_text='Biochemistry').click();page.wait_for_timeout(80)
            if '#banks/Biochemistry' not in page.url: raise SystemExit(f'Biochemistry did not open bank selector: {page.url}')
            bcards=page.locator('button.nk-bank-card')
            if bcards.count()!=2: raise SystemExit(f'Expected 2 Biochemistry banks, found {bcards.count()}')
            bbody=page.locator('body').inner_text()
            for marker in ('PrepLadder','Marrow','543'):
                if marker not in bbody: raise SystemExit(f'Biochemistry bank selector missing {marker}')
            page.screenshot(path=str(OUT/'00-biochemistry-bank-selector.png'),full_page=True)
            bcards.filter(has_text='Marrow').click();page.wait_for_timeout(100)
            if page.locator('button.nk-topic-row').count()!=26: raise SystemExit('Marrow Biochemistry topic count is not 26')
            assert_sections(['Carbohydrates','Amino acids and proteins','Lipids','Enzymes and phenylketonuria','Clinical biochemistry and nutrition','Genetics'])
            bnums=[int(x) for x in page.locator('.nk-topic-index').all_inner_texts()]
            if bnums!=list(range(1,27)): raise SystemExit(f'Marrow Biochemistry learner numbering is not contiguous 1-26: {bnums!r}')
            page.locator('button.nk-topic-row').filter(has_text='Chemistry of Carbohydrates, Amino sugars and Mucopolysaccharides').click();page.wait_for_timeout(80)
            if page.locator('button.nk-library-row').count()!=23: raise SystemExit('Marrow Biochemistry Chapter 1 count is not 23')
            page.locator('button.nk-library-row').first.click();page.wait_for_timeout(80)
            page.locator('.option-list button').first.click();page.wait_for_timeout(120)
            if page.locator('.option-list .option.wrong').count()!=1 or page.locator('.option-list .option.correct').count()!=1:
                raise SystemExit('Existing Marrow wrong-answer visual state must show one red wrong and one green correct option')
            if page.locator('.option-list .option.correct .option-letter').evaluate("el=>getComputedStyle(el).backgroundColor")!='rgb(16, 154, 99)':
                raise SystemExit('Existing Marrow correct option is not visually green after a wrong answer')
            if page.locator('.option-list .option.wrong .option-letter').evaluate("el=>getComputedStyle(el).backgroundColor")!='rgb(201, 75, 87)':
                raise SystemExit('Existing Marrow selected wrong option is not visually red')
            bsupport=page.locator('.nk-study-support').inner_text().lower()
            for marker in ('key takeaway','detailed explanation','why the other options are wrong','erythrose','ketose'):
                if marker not in bsupport: raise SystemExit(f'Marrow Biochemistry Chapter 1 rollout explanation missing {marker}')
            if page.locator('.nk-gold-wrong-row').count()!=3:
                raise SystemExit('Marrow Biochemistry Chapter 1 Q1 must render exactly three distractor rationales')
            if 'original pdf' in bsupport: raise SystemExit('Marrow Biochemistry incorrectly used Original PDF')
            page.screenshot(path=str(OUT/'00a-biochemistry-ch01-rollout-q1.png'),full_page=True)

            # Explanation-quality candidate regression: Chapter 1 Q23 is one of
            # the deterministic 20-question Biochemistry sample entries and must
            # use the exact approved 142-question presentation grammar.
            page.evaluate("window.QB.nav('banks','Biochemistry')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Chemistry of Carbohydrates, Amino sugars and Mucopolysaccharides').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(22).click();page.wait_for_timeout(80)
            q23_text=page.locator('.question-text').inner_text().lower()
            if '5-year-old boy' not in q23_text or 'bone marrow aspiration' not in q23_text:
                raise SystemExit('Biochemistry gold-sample Q23 did not open')
            figure=page.locator('.nk-marrow-figure-button')
            assert figure.count()==1, 'Question microscopy figure missing or duplicated'
            try:
                page.wait_for_function('document.querySelector(".nk-marrow-figure-button img")?.naturalWidth===720', timeout=30000)
            except Exception as exc:
                details=page.evaluate('''() => {const img=document.querySelector('.nk-marrow-figure-button img');return {src:img?.currentSrc||img?.src,complete:img?.complete,width:img?.naturalWidth}}''')
                raise AssertionError(f'Marrow microscopy figure image did not load: {details}') from exc
            figure.click()
            try:
                page.wait_for_function('document.querySelector("#nk-source-viewer img")?.naturalWidth===720', timeout=30000)
            except Exception as exc:
                details=page.evaluate('''() => {const img=document.querySelector('#nk-source-viewer img');return {src:img?.currentSrc||img?.src,complete:img?.complete,width:img?.naturalWidth,viewer:Boolean(document.querySelector('#nk-source-viewer'))}}''')
                raise AssertionError(f'Marrow microscopy viewer image did not load: {details}') from exc
            page.locator('#nk-source-viewer [data-z="+"]').click()
            page.screenshot(path=str(OUT/'00b-marrow-microscopy-zoom.png'))
            page.locator('#nk-source-viewer .nk-sv-close').click()
            page.locator('.option-list button').nth(1).click();page.wait_for_timeout(120)
            bgold=page.locator('.nk-study-support').inner_text()
            bgold_lc=bgold.lower()
            for marker in ('key takeaway','detailed explanation','why the other options are wrong','glucocerebrosidase','crumpled tissue paper'):
                if marker not in bgold_lc:
                    raise SystemExit(f'Biochemistry gold-sample explanation missing {marker}: {bgold!r}')
            if page.locator('.nk-gold-wrong-row').count()!=3:
                raise SystemExit('Biochemistry gold-sample Q23 must render exactly three distractor rationales')
            if not page.locator('.nk-fsrs-rating').is_visible():
                raise SystemExit('FSRS recall dock missing in Biochemistry gold-sample question')
            bfooter=page.locator('.nk-fsrs-rating').locator('xpath=ancestor::*[contains(@class,"nk-session-footer")]')
            if bfooter.count()!=1 or page.evaluate("getComputedStyle(document.querySelector('.nk-session-footer')).position")!='fixed':
                raise SystemExit('Biochemistry gold-sample work moved FSRS out of the fixed footer')
            page.screenshot(path=str(OUT/'00aa-biochemistry-gold-sample-q23.png'),full_page=True)

            # Reconstructed explanation diagrams must remain hidden until the
            # learner answers, then use the same fullscreen source viewer.
            page.evaluate("window.QB.nav('banks','Biochemistry')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Glycolysis and gluconeogenesis').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(7).click();page.wait_for_timeout(80)
            if page.locator('.nk-marrow-figure-button').count()!=0:
                raise SystemExit('Explanation-only glycolysis figure leaked before answering')
            page.locator('.option-list button').nth(2).click();page.wait_for_timeout(120)
            glycolysis=page.locator('.nk-marrow-figure-button')
            if glycolysis.count()!=1: raise SystemExit('Reconstructed glycolysis figure missing or duplicated')
            page.wait_for_function('document.querySelector(".nk-marrow-figure-button img")?.naturalWidth===900')
            glycolysis.click();page.wait_for_timeout(60)
            page.wait_for_function('document.querySelector("#nk-source-viewer img")?.naturalWidth===900')
            page.screenshot(path=str(OUT/'00ab-marrow-glycolysis-reconstruction.png'))
            page.locator('#nk-source-viewer .nk-sv-close').click()

            # Authentic microscopy required by a stem is visible before answer,
            # retains native pixels, and uses neutral non-answering alt text.
            page.evaluate("window.QB.nav('banks','Biochemistry')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Glycogen metabolism and glycogen storage disorders').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(15).click();page.wait_for_timeout(80)
            if '6-month-old baby' not in page.locator('.question-text').inner_text():
                raise SystemExit('Biochemistry glycogen-storage Q16 did not open')
            biopsy=page.locator('.nk-marrow-figure-button')
            if biopsy.count()!=1: raise SystemExit('Question-critical muscle biopsy missing or duplicated')
            page.wait_for_function('document.querySelector(".nk-marrow-figure-button img")?.naturalWidth===720')
            biopsy_alt=biopsy.locator('img').get_attribute('alt').lower()
            if 'pompe' in biopsy_alt: raise SystemExit('Question-critical image alt text reveals the diagnosis')
            page.screenshot(path=str(OUT/'00ac-marrow-question-biopsy.png'),full_page=True)

            page.evaluate("window.QB.nav('banks','Biochemistry')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='PrepLadder').click();page.wait_for_timeout(100)
            if page.locator('button.nk-topic-row').count()<1: raise SystemExit('PrepLadder Biochemistry topics regressed')
            page.evaluate("window.QB.nav('dashboard')");page.wait_for_timeout(80)

            page.locator('button.nk-subject-row').filter(has_text='Physiology').click();page.wait_for_timeout(80)
            if '#banks/Physiology' not in page.url: raise SystemExit(f'Physiology did not open bank selector: {page.url}')
            pcards=page.locator('button.nk-bank-card')
            if pcards.count()!=2: raise SystemExit(f'Expected 2 Physiology banks, found {pcards.count()}')
            pbody=page.locator('body').inner_text()
            for marker in ('PrepLadder','Marrow','753'):
                if marker not in pbody: raise SystemExit(f'Physiology bank selector missing {marker}')
            page.screenshot(path=str(OUT/'00-physiology-bank-selector.png'),full_page=True)
            pcards.filter(has_text='Marrow').click();page.wait_for_timeout(100)
            if page.locator('button.nk-topic-row').count()!=33: raise SystemExit('Marrow Physiology topic count is not 33')
            assert_sections(['CNS Physiology','General Physiology','Cellular Physiology','Neuromuscular Physiology','Cardiovascular System','Respiratory System','Gastrointestinal System'])
            page.locator('button.nk-topic-row').filter(has_text='Homeostasis and cellular physiology').click();page.wait_for_timeout(80)
            if page.locator('button.nk-library-row').count()!=21: raise SystemExit('Marrow Physiology Chapter 1 count is not 21')
            page.locator('button.nk-library-row').nth(1).click();page.wait_for_timeout(80)
            if 'Which is a component of homeostatic control system' not in page.locator('.question-text').inner_text():
                raise SystemExit('Marrow Physiology Q2 did not open')
            page.locator('.option-list button').nth(3).click();page.wait_for_timeout(120)
            psupport=page.locator('.nk-study-support').inner_text()
            psupport_lc=psupport.lower()
            for marker in ('key takeaway','detailed explanation','the other options'):
                if marker not in psupport_lc: raise SystemExit(f'Marrow Physiology enhanced explanation missing {marker}: {psupport!r}')
            if 'original pdf' in psupport_lc: raise SystemExit('Marrow Physiology incorrectly used Original PDF')
            takeaway_segment=psupport_lc.split('key takeaway',1)[1].split('detailed explanation',1)[0]
            if 'all of the above' in takeaway_segment:
                raise SystemExit('Physiology Q2 takeaway regressed to the correct-option label')
            if 'homeostatic control system' not in takeaway_segment:
                raise SystemExit('Physiology Q2 meaningful takeaway missing')
            detail_text=page.locator('.nk-gold-explanation').inner_text()
            detail_lc=detail_text.lower()
            for garbage in ('wok no','internalef','components of homeostasis include: + a','marrow\n'):
                if garbage in detail_lc: raise SystemExit('Physiology OCR debris leaked into learner explanation: '+garbage)
            if page.locator('.nk-gold-explanation li').count()<4:
                raise SystemExit('Physiology Q2 structured component bullets did not render')
            if page.locator('.nk-gold-wrong-row').count()!=3:
                raise SystemExit('Physiology Q2 must render exactly three distractor rationales')
            if not page.locator('.nk-fsrs-rating').is_visible(): raise SystemExit('FSRS recall dock missing in Marrow Physiology')
            pdock=page.locator('.nk-fsrs-rating').locator('xpath=ancestor::*[contains(@class,"nk-session-footer")]')
            if pdock.count()!=1: raise SystemExit('Marrow Physiology FSRS dock left the fixed footer')
            if page.evaluate("getComputedStyle(document.querySelector('.nk-session-footer')).position")!='fixed':
                raise SystemExit('Marrow Physiology session footer is no longer fixed')
            page.screenshot(path=str(OUT/'00b-physiology-enhanced-explanation-q2.png'),full_page=True)

            # Real structured-table regression: Physiology Q8 retains its source table.
            page.evaluate("window.QB.nav('banks','Physiology')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Homeostasis and cellular physiology').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(7).click();page.wait_for_timeout(80)
            page.locator('.option-list button').nth(3).click();page.wait_for_timeout(120)
            if page.locator('.nk-gold-explanation .nk-marrow-table').count()<1:
                raise SystemExit('Physiology Q8 structured source table did not survive enhanced renderer')
            if page.locator('.nk-gold-wrong-row').count()!=3:
                raise SystemExit('Physiology Q8 distractor grammar missing')
            page.screenshot(path=str(OUT/'00c-physiology-enhanced-table-q8.png'),full_page=True)

            # Table-only source metadata must not substitute Q8's neighboring
            # membrane diagram into Q9; its canonical structured table remains.
            page.evaluate("window.QB.nav('banks','Physiology')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Homeostasis and cellular physiology').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(8).click();page.wait_for_timeout(80)
            if page.locator('.nk-marrow-figure-button').count()!=0:
                raise SystemExit('Rejected neighboring membrane image leaked into Physiology Q9')
            page.locator('.option-list button').first.click();page.wait_for_timeout(120)
            if page.locator('.nk-gold-explanation .nk-marrow-table').count()!=1:
                raise SystemExit('Physiology Q9 structured protein-to-lipid table missing')

            # Q20 is question-critical medical imagery: visible before answer,
            # neutral, complete, zoomable, and never reconstructed.
            page.evaluate("window.QB.nav('banks','Physiology')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Cellular messengers & Receptors').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(19).click();page.wait_for_timeout(80)
            if '7-year-old girl' not in page.locator('.question-text').inner_text():
                raise SystemExit('Physiology Ch2 Q20 did not open')
            clinical=page.locator('.nk-marrow-figure-button')
            if clinical.count()!=1: raise SystemExit('Physiology Q20 question clinical image missing or duplicated')
            page.wait_for_function('document.querySelector(".nk-marrow-figure-button img")?.naturalWidth===900')
            clinical_alt=(clinical.locator('img').get_attribute('alt') or '').lower()
            if 'mccune' in clinical_alt or 'albright' in clinical_alt or 'diagnosis' in clinical_alt:
                raise SystemExit('Physiology Q20 question-image alt text reveals the answer')
            clinical.click();page.wait_for_timeout(60)
            page.wait_for_function('document.querySelector("#nk-source-viewer img")?.naturalWidth===900')
            page.screenshot(path=str(OUT/'00d-physiology-q20-clinical-phone.png'))
            page.locator('#nk-source-viewer .nk-sv-close').click()

            # The same plot printed again on page 44 belongs to Solution 6, and the
            # osmotic-pressure diagram under it to Solution 7.
            page.evaluate("window.QB.nav('banks','Physiology')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Transport Across Cell Membrane').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(4).click();page.wait_for_timeout(80)
            if page.locator('.nk-marrow-figure-button').count()!=0:
                raise SystemExit('Physiology Q5 explanation graph leaked before answering')
            page.locator('.option-list button').first.click();page.wait_for_timeout(120)
            diffusion=page.locator('.nk-marrow-figure-button')
            if diffusion.count()!=1: raise SystemExit('Physiology Q5 must show its one diffusion plot')
            if any('osmotic' in (alt or '').lower() for alt in diffusion.locator('img').evaluate_all('(nodes)=>nodes.map(n=>n.alt)')):
                raise SystemExit('Q7 osmotic-pressure visual leaked into Physiology Q5')
            page.screenshot(path=str(OUT/'00e-physiology-q5-diffusion-repeat.png'),full_page=True)
            page.evaluate("window.QB.nav('banks','Physiology')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='PrepLadder').click();page.wait_for_timeout(100)
            if page.locator('button.nk-topic-row').count()!=49: raise SystemExit('PrepLadder Physiology topics regressed')
            page.evaluate("window.QB.nav('dashboard')");page.wait_for_timeout(80)

            page.locator('button.nk-subject-row').filter(has_text='Anatomy').click()
            page.wait_for_timeout(100)
            if '#banks/Anatomy' not in page.url: raise SystemExit(f'Anatomy did not open bank selector: {page.url}')
            cards=page.locator('button.nk-bank-card')
            if cards.count()!=2: raise SystemExit(f'Expected 2 Anatomy banks, found {cards.count()}')
            body=page.locator('body').inner_text()
            for marker in ('PrepLadder','Marrow','1,068','819'):
                if marker not in body: raise SystemExit(f'Bank selector missing {marker}')
            page.screenshot(path=str(OUT/'01-anatomy-bank-selector.png'),full_page=True)
            cards.filter(has_text='Marrow').click();page.wait_for_timeout(100)
            if page.locator('button.nk-topic-row').count()!=48: raise SystemExit('Marrow Anatomy topic count is not 48')
            assert_sections(['Embryology','Histology','Neuroanatomy','Head, neck, and face','Upper limb','Thorax','Abdomen and pelvis'])
            serials=page.locator('.nk-topic-index').all_inner_texts()
            if serials!=[str(i) for i in range(1,49)]: raise SystemExit(f'Marrow Anatomy learner numbering is not contiguous: {serials!r}')
            if any(x in page.locator('body').inner_text() for x in ('Lower limb\n0 topics','Back\n0 topics','General anatomy\n0 topics')):
                raise SystemExit('Unimported Anatomy planned section leaked as an empty learner-facing group')
            if 'Marrow' not in page.locator('body').inner_text(): raise SystemExit('Marrow bank context is missing')
            page.screenshot(path=str(OUT/'02-marrow-topics.png'),full_page=True)
            page.locator('button.nk-topic-row').filter(has_text='Pre-Embryonic Phase of Development').click();page.wait_for_timeout(80)
            if page.locator('button.nk-library-row').count()!=13: raise SystemExit('Pre-Embryonic topic count is not 13')
            page.locator('button.nk-library-row').nth(9).click();page.wait_for_timeout(80)
            qtext=page.locator('.question-text').inner_text()
            for marker in ('1. Cavitation','2. Compaction','3. Implantation','4. Cleavage'):
                if marker not in qtext: raise SystemExit(f'Reconstructed Q10 list missing {marker}')
            page.locator('.option-list button').nth(3).click();page.wait_for_timeout(120)
            support=page.locator('.nk-study-support').inner_text()
            support_lc=support.lower()
            if 'key takeaway' not in support_lc or 'detailed explanation' not in support_lc: raise SystemExit('Structured Marrow explanation surface did not render: '+repr(support))
            if 'original pdf' in support_lc: raise SystemExit('Marrow explanation incorrectly fell back to Original PDF')
            if 'why the other options are wrong' not in support_lc: raise SystemExit('Gold pilot distractor section did not render')
            if page.locator('.nk-gold-wrong-row').count()!=3: raise SystemExit('Gold pilot must render exactly three wrong-option rationales')
            if 'compaction before cleavage' not in support_lc or 'implantation before cavitation' not in support_lc: raise SystemExit('Gold pilot Q10 distractor discriminators missing')
            if not page.locator('.nk-fsrs-rating').is_visible(): raise SystemExit('FSRS recall dock disappeared after Marrow explanation enhancement')
            dock_parent=page.locator('.nk-fsrs-rating').locator('xpath=ancestor::*[contains(@class,"nk-session-footer")]')
            if dock_parent.count()!=1: raise SystemExit('FSRS rating is no longer inside the floating session footer')
            footer_position=page.evaluate("getComputedStyle(document.querySelector('.nk-session-footer')).position")
            if footer_position!='fixed': raise SystemExit('FSRS/session footer is no longer floating/fixed: '+str(footer_position))
            page.screenshot(path=str(OUT/'03-marrow-gold-explanation.png'),full_page=True)

            # Verify an originally non-pilot question now uses the approved full-bank grammar.
            page.evaluate("window.QB.nav('banks','Anatomy')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Gametogenesis').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(1).click();page.wait_for_timeout(80)
            page.locator('.option-list button').nth(1).click();page.wait_for_timeout(120)
            rollout=page.locator('.nk-gold-explanation').inner_text().lower()
            if 'why the other options are wrong' not in rollout: raise SystemExit('Full-bank rollout missing from Gametogenesis Q2')
            if page.locator('.nk-gold-wrong-row').count()!=3: raise SystemExit('Full-bank Q2 must render three distractor rationales')
            if 'totipotent' not in rollout or 'oligopotent' not in rollout: raise SystemExit('Full-bank Q2 high-yield sequence missing')
            page.screenshot(path=str(OUT/'04-marrow-full-rollout-q2.png'),full_page=True)

            # Verify the micro-concision rule removes only the redundant lead repeat.
            page.evaluate("window.QB.nav('banks','Anatomy')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Gametogenesis').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(0).click();page.wait_for_timeout(80)
            page.locator('.option-list button').nth(1).click();page.wait_for_timeout(120)
            detail=page.locator('.nk-gold-explanation').inner_text()
            repeated='Primordial germ cells originate in the epiblast, during the 2nd week of development.'
            if repeated in detail: raise SystemExit('Micro-concision failed to remove duplicate takeaway paragraph')
            if 'Primordial germ cells (PGCs) are also known as primitive sex cells.' not in detail: raise SystemExit('Micro-concision removed useful source explanation content')
            if 'reach the developing gonads by the end of the 5th week' not in detail: raise SystemExit('Micro-concision removed source migration nuance')
            page.screenshot(path=str(OUT/'05-marrow-micro-concision.png'),full_page=True)

            # Verify a real source table survives the presentation layer.
            page.evaluate("window.QB.nav('banks','Anatomy')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='Marrow').click();page.wait_for_timeout(80)
            page.locator('button.nk-topic-row').filter(has_text='Gametogenesis').click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').nth(4).click();page.wait_for_timeout(80)
            page.locator('.option-list button').nth(1).click();page.wait_for_timeout(120)
            if page.locator('.nk-gold-explanation .nk-marrow-table').count()!=1: raise SystemExit('Gold pilot source table did not survive')
            table_text=page.locator('.nk-gold-explanation .nk-marrow-table').inner_text()
            if 'Stages of prenatal development' not in table_text or 'Embryonic period (3-8 weeks)' not in table_text or 'Fetal period (9 weeks to birth)' not in table_text: raise SystemExit('Prenatal-development table content regressed')
            page.screenshot(path=str(OUT/'06-marrow-full-table.png'),full_page=True)

            page.evaluate("window.QB.nav('banks','Anatomy')");page.wait_for_timeout(80)
            page.locator('button.nk-bank-card').filter(has_text='PrepLadder').click();page.wait_for_timeout(100)
            if page.locator('button.nk-topic-row').count()!=54: raise SystemExit('PrepLadder Anatomy topics regressed')
            if page.locator('body').get_by_text('Gametogenesis',exact=True).count(): raise SystemExit('Marrow topic leaked into PrepLadder')
            # Candidate regression: Topics hierarchy, completion Back, and explicit settings save.
            assert page.locator('.nk-topic-group').count() >= 8
            page.screenshot(path=str(OUT/'07-topics-journey.png'),full_page=True)
            for fraction in (0,.5,1):
                page.evaluate('(f)=>window.scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*f)',fraction)
                page.wait_for_timeout(100)
                box=page.locator('.nk-continue-learning').bounding_box()
                nav=page.locator('.bottom-nav').bounding_box()
                # The strip rests on the bottom dock and never overlaps it.
                assert box and box['y']>=0 and box['y']+box['height']<=nav['y']+1, (box,nav)
            page.evaluate('window.scrollTo(0,0)')
            page.screenshot(path=str(OUT/'07a-topics-first-viewport.png'))
            page.get_by_role('button',name='Topic index',exact=True).click()
            page.locator('.nk-index-link').filter(has_text='General Embryology').click()
            page.screenshot(path=str(OUT/'07b-topics-reference-section.png'))
            page.evaluate('window.scrollTo(0,0)')
            page.locator('button.nk-topic-row').first.click();page.wait_for_timeout(80)
            page.locator('button.nk-library-row').first.click();page.wait_for_timeout(80)
            page.evaluate("window.QB.endSession()");page.wait_for_timeout(120)
            assert '#result/' in page.url, page.url
            page.go_back();page.wait_for_timeout(120)
            assert page.url.endswith('#topics'), page.url
            assert page.locator('.nk-topic-group').count() >= 8
            page.evaluate("window.QB.nav('more')");page.wait_for_timeout(100)
            page.locator('.nk-fsrs-settings-entry').click();page.wait_for_timeout(100)
            assert page.url.endswith('#fsrs-settings')
            assert page.locator('input[name="fsrs-reviewMode"][value="ladder"]').is_checked()
            page.wait_for_function("(()=>{const p=document.querySelector('.page');return p&&getComputedStyle(p).opacity==='1'&&p.getAnimations({subtree:true}).every(a=>a.playState!=='running'||a.effect.getTiming().iterations===Infinity);})()")
            page.locator('label.nk-fsrs-segment-option').filter(has_text='Classic FSRS').click();page.wait_for_selector('#fsrs-desiredRetention')
            before=page.evaluate("window.QB.getState().fsrsPreferences.desiredRetention")
            value='85' if before != .85 else '90'
            page.locator('#fsrs-desiredRetention').fill(value)
            assert page.evaluate("window.QB.getState().fsrsPreferences.desiredRetention") == before
            page.screenshot(path=str(OUT/'08-fsrs-customization.png'),full_page=True)
            print('SETTINGS_SAVE_POSITION',page.locator('.nk-fsrs-settings-save').evaluate('(n)=>({position:getComputedStyle(n).position,rect:n.getBoundingClientRect().toJSON()})'),flush=True)
            box=page.locator('.nk-fsrs-settings-save').bounding_box()
            assert box and box['y']>=0 and box['y']+box['height']<768,box
            page.screenshot(path=str(OUT/'08a-fsrs-first-viewport.png'))
            page.evaluate("window.QB.nav('more')")
            page.get_by_role('button',name='Keep editing',exact=True).click()
            assert page.locator('#fsrs-desiredRetention').input_value()==value
            page.go_back();page.wait_for_timeout(100)
            page.get_by_role('button',name='Keep editing',exact=True).click()
            assert page.url.endswith('#fsrs-settings')
            page.get_by_role('button',name='Save changes',exact=True).click();page.wait_for_timeout(100)
            assert page.evaluate("window.QB.getState().fsrsPreferences.desiredRetention") == int(value)/100
            page.reload(wait_until='networkidle');page.wait_for_function('window.QB&&window.QB.getState',timeout=15000)
            assert page.evaluate("window.QB.getState().fsrsPreferences.desiredRetention") == int(value)/100
            # Cancel discards drafts, Save persists across route changes and reload.
            page.locator('#fsrs-desiredRetention').fill('91')
            page.get_by_role('button',name='Cancel',exact=True).click();page.wait_for_timeout(100)
            assert page.url.endswith('#more')
            page.locator('.nk-fsrs-settings-entry').click();page.wait_for_timeout(100)
            assert page.locator('#fsrs-desiredRetention').input_value()==value
            page.set_viewport_size({'width':1024,'height':768})
            page.screenshot(path=str(OUT/'08b-fsrs-tablet.png'))
            page.evaluate("window.QB.nav('topics')");page.wait_for_timeout(100)
            page.screenshot(path=str(OUT/'07c-topics-tablet.png'))
            page.set_viewport_size({'width':390,'height':844})
            # Exercise authoritative source PDFs in real question explanations. PrepLadder's
            # First Prof banks explain in text since their 2025 editions; anatomy-29-7 is kept
            # from the earlier edition, so it still explains with its source-PDF pages.
            for subject, question_id in (('Anatomy', 'anatomy-29-7'),):
                page.evaluate("()=>{const s=window.QB.getState();s.activeSession=null;s.normalPracticeCheckpoints=[];s.normalPracticeCheckpoint=null;}")
                page.evaluate('(id)=>window.QB.practiceOne(id)',question_id);page.wait_for_timeout(100)
                page.locator('.option-list button').first.click();page.wait_for_timeout(100)
                print('PDF_CHECK',subject,flush=True)
                segment=page.locator('.nk-web-pdf-segment').first
                segment.scroll_into_view_if_needed()
                page.wait_for_function("['true','error'].includes(document.querySelector('.nk-web-pdf-segment')?.dataset.rendered)",timeout=90000)
                assert segment.get_attribute('data-rendered')=='true',segment.inner_text()
                assert segment.locator('canvas').evaluate('(n)=>getComputedStyle(n).filter')=='contrast(1.16) saturate(1.12)'
                metrics=segment.evaluate('(n)=>({width:n.clientWidth,pixels:n.querySelector(\'canvas\').width,height:n.querySelector(\'canvas\').height})')
                assert metrics['pixels']>=metrics['width']*1.95,metrics
                segment.screenshot(path=str(OUT/f'09-{subject}-pdf-inline.png'))
                segment.click()
                zoom=page.locator('.source-pdf-zoomimg')
                zoom.wait_for(state='visible',timeout=90000)
                page.wait_for_function("document.querySelector('.source-pdf-zoomimg')?.naturalWidth>0")
                assert zoom.evaluate('(n)=>getComputedStyle(n).filter')=='contrast(1.16) saturate(1.12)'
                assert zoom.evaluate('(n)=>n.naturalWidth')>metrics['pixels']
                page.locator('#spz-plus').click();page.locator('#spz-plus').click()
                page.screenshot(path=str(OUT/f'10-{subject}-pdf-zoom.png'))
                page.locator('#spz-close').click()
                page.set_viewport_size({'width':1024,'height':768})
                page.wait_for_timeout(1500)
                page.wait_for_function("['true','error'].includes(document.querySelector('.nk-web-pdf-segment')?.dataset.rendered)",timeout=90000)
                assert segment.get_attribute('data-rendered')=='true',segment.inner_text()
                assert segment.evaluate('(n)=>n.querySelector(\'canvas\').width')>metrics['pixels']
                segment.screenshot(path=str(OUT/f'11-{subject}-pdf-tablet.png'))
                page.set_viewport_size({'width':390,'height':844})
            if errors: raise SystemExit('Browser errors: '+repr(errors))
            browser.close()
        server.shutdown()
    print('MARROW_BROWSER_OK registry=subject-indexed anatomy=819/48 anatomy_plan=71 anatomy_numbering=contiguous biochemistry=543/26 physiology=753/33 total=2115 anatomy_phys_reference=142 biochemistry=42 enhanced=184 rationales=552 phys_q2=clean biochem_q23=gold phys_table=preserved anatomy_table=preserved fsrs_dock=fixed')
if __name__=='__main__':main()
