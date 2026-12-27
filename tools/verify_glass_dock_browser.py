#!/usr/bin/env python3
"""The glass dock: its shape, the gliding pill, nothing hidden under it, readable over anything, solid without glass."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
import re
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
TABS = ['Home', 'Revision', 'Tests', 'Insights', 'More']
ROUTES = ['dashboard', 'quick-revision', 'tests', 'analytics', 'more', 'profile', 'topics', 'fsrs-settings']


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


STATE = """() => {
  const nav=document.querySelector('.bottom-nav'),n=nav.getBoundingClientRect(),c=getComputedStyle(nav),items=[...nav.querySelectorAll('.nav-item')];
  const active=nav.querySelector('.nav-item.active'),glide=nav.querySelector('.nkg-nav-glide');
  const box=e=>{const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,w:r.width,h:r.height}};
  const shown=e=>e&&getComputedStyle(e).display!=='none';
  return {left:n.left,right:innerWidth-n.right,top:n.top,bottom:innerHeight-n.bottom,h:n.height,radius:parseFloat(c.borderTopLeftRadius),
    blur:c.backdropFilter||c.webkitBackdropFilter,bg:c.backgroundColor,active:active?.innerText.trim(),a:active&&box(active),g:glide&&box(glide),
    solid:items.map(i=>shown(i.querySelector('.nkg-on'))),outline:items.map(i=>shown(i.querySelector('.nkg-off'))),
    cut:items.filter(i=>{const l=i.querySelector('.nav-label');return l.scrollWidth>i.clientWidth+1}).length,small:items.filter(i=>{const r=i.getBoundingClientRect();return r.width<44||r.height<44}).length}}"""


def lum(rgb):
    v = [(c / 255) / 12.92 if c / 255 <= .03928 else ((c / 255 + .055) / 1.055) ** 2.4 for c in rgb]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)


def ready(page, origin, theme):
    page.goto(origin + '/#dashboard', wait_until='domcontentloaded')
    page.wait_for_function('window.QB && window.QB.getState && window.NKQ_UI')
    page.evaluate('t=>window.NKQ_UI.setTheme(t)', theme)
    page.locator('.bottom-nav .nkg-nav-glide').wait_for(state='attached')


def tapped_into(browser, origin):
    """A bar above the dock stands still from its first frame, also when the page is entered by a tap on a slow
    device, and the last row can be read and tapped above it."""
    watch = """() => {window.__bars=[];const end=performance.now()+1400;(function look(){
      const e=document.querySelector('aside.nk-continue-learning,.nkg-builder .nk-cbt-main-actions,.nk-uwt-dock');
      if(e){const r=e.getBoundingClientRect();window.__bars.push([r.left,r.top,r.width].map(Math.round).join())}
      if(performance.now()<end)requestAnimationFrame(look)})()}"""
    last = """() => {const bar=document.querySelector('aside.nk-continue-learning,.nkg-builder .nk-cbt-main-actions,.nk-uwt-dock').getBoundingClientRect();
      const rows=[...document.querySelectorAll('.nk-topic-row,.nkg-builder .nk-module-subject')].filter(e=>e.checkVisibility());
      return [rows.length,Math.round(rows.at(-1).getBoundingClientRect().bottom-bar.top)]}"""
    for width, height, slow in ((390, 844, 1), (390, 844, 6), (820, 1180, 1), (820, 1180, 6)):
        context = browser.new_context(viewport={'width': width, 'height': height}, service_workers='block')
        page = context.new_page()
        page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
        ready(page, origin, 'light')
        context.new_cdp_session(page).send('Emulation.setCPUThrottlingRate', {'rate': slow})
        for bank in ('PrepLadder', 'Marrow', 'builder'):
            page.evaluate("b=>b==='builder'?window.QB.nav('tests'):window.QB.nav('banks','Microbiology')", bank)
            button = page.get_by_role('button', name='Build a test').first if bank == 'builder' else page.locator('main button').filter(has_text=bank).first
            button.wait_for()
            page.wait_for_timeout(500)
            page.evaluate(watch)
            button.click()
            page.wait_for_timeout(1800)
            places = page.evaluate('[...new Set(window.__bars)]')
            assert len(places) == 1, (width, slow, bank, 'the bar moved', places)
            page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)')
            page.wait_for_timeout(200)
            rows, over = page.evaluate(last)
            assert rows and over <= 0, (width, slow, bank, 'last row under the bar', over)
        context.close()


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT / 'build/web')))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width, height in ((320, 640), (390, 844), (844, 390), (820, 1180), (1280, 800)):
            for theme in ('light', 'dark'):
                context = browser.new_context(viewport={'width': width, 'height': height}, service_workers='block', reduced_motion='reduce')
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
                ready(page, origin, theme)
                rail = width >= 768 and height >= 600
                for tab in TABS:
                    page.locator('.bottom-nav button').filter(has_text=tab).click()
                    page.wait_for_function('t=>document.querySelector(".bottom-nav .nav-item.active")?.innerText.trim().startsWith(t)&&document.querySelector(".nkg-nav-glide.is-on")', arg=tab)
                    s = page.evaluate(STATE)
                    where = (width, theme, tab, s)
                    assert s['radius'] >= 30 and 'blur' in s['blur'], where
                    assert abs(s['a']['x'] - s['g']['x']) < 1.5 and abs(s['a']['y'] - s['g']['y']) < 1.5, where
                    assert s['solid'] == [t == tab for t in TABS] and s['outline'] == [t != tab for t in TABS], where
                    assert not s['cut'] and not s['small'], where
                    assert s['left'] >= 8 and (rail or (abs(s['left'] - s['right']) <= 1 and s['bottom'] >= 12)), where
                # The end of every page can be read and tapped above the dock.
                for route in ROUTES:
                    page.evaluate('r=>{location.hash=r}', route)
                    page.wait_for_timeout(250)
                    page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)')
                    page.wait_for_timeout(80)
                    hidden = page.evaluate("""() => {
                      const n=document.querySelector('.bottom-nav').getBoundingClientRect(),fixed=e=>{for(;e&&e!==document.body;e=e.parentElement)if(getComputedStyle(e).position==='fixed')return true;return false};
                      return [...document.querySelectorAll('main :is(button,a,input,select,summary)')].filter(e=>e.checkVisibility()).filter(e=>{
                        const r=e.getBoundingClientRect();return r.width&&r.height&&!e.closest('.bottom-nav')&&r.bottom>n.top+1&&r.top<n.bottom-1&&r.right>n.left+1&&r.left<n.right-1}).map(e=>(fixed(e)?'fixed ':'')+(e.innerText||e.outerHTML).slice(0,80))}""")
                    assert not hidden, (width, theme, route, hidden)
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'), (width, route)
                # The test builder's bar floats on every screen in the same glass, with its words whole.
                page.evaluate('window.QB.openMultiSubjectTestBuilder();window.QB.nkCbtSetBanks(true)')  # a new test starts with nothing ticked
                for step in ('banks', 'topics', 'questions'):
                    bar = page.locator('.nkg-builder :is(.nk-cbt-main-actions,.nk-cbt-actions)')
                    bar.wait_for()
                    page.wait_for_timeout(700)
                    b = bar.evaluate('''e=>{const r=e.getBoundingClientRect(),n=document.querySelector('.bottom-nav').getBoundingClientRect(),p=[...e.querySelectorAll('button')].map(x=>[x,x.getBoundingClientRect()]);
                      return {left:r.left,right:innerWidth-r.right,bottom:innerHeight-r.bottom,blur:getComputedStyle(e).backdropFilter,hits:!(r.right<=n.left||r.left>=n.right||r.bottom<=n.top||r.top>=n.bottom),
                        cut:p.filter(([x,q])=>x.scrollWidth>x.clientWidth+1||q.right>r.right+1||q.left<r.left-1||q.height<44).map(([x])=>x.innerText)}}''')
                    assert b['left'] >= 12 and b['right'] >= 12 and b['bottom'] >= 12 and 'blur' in b['blur'] and not b['hits'] and not b['cut'], (width, theme, step, b)
                    if step != 'questions':
                        bar.locator('.is-primary').click()
                # Icons and words stay readable over the worst thing that can pass under.
                page.evaluate("c=>document.body.insertAdjacentHTML('beforeend','<div style=\"position:fixed;inset:0;z-index:39;background:'+c+'\"></div>')", '#000' if theme == 'light' else '#fff')
                page.wait_for_timeout(120)
                box = page.locator('.bottom-nav .nav-item:not(.active)').nth(1).bounding_box()
                shot = Image.open(BytesIO(page.screenshot(clip={'x': box['x'] + 2, 'y': box['y'] + box['height'] / 2 - 1, 'width': 3, 'height': 3}))).convert('RGB')
                ink = [int(float(x)) for x in re.findall(r'[\d.]+', page.locator('.bottom-nav .nav-item:not(.active)').nth(1).evaluate('e=>getComputedStyle(e).color'))[:3]]
                ratio = contrast(ink, shot.getpixel((1, 1)))
                assert ratio >= 4.5, (width, theme, ratio, ink, shot.getpixel((1, 1)))
                # Reduced transparency: the same dock in a solid surface.
                context.new_cdp_session(page).send('Emulation.setEmulatedMedia', {'features': [{'name': 'prefers-reduced-transparency', 'value': 'reduce'}]})
                solid = page.evaluate(STATE)
                assert solid['blur'] == 'none' and solid['bg'].startswith('rgb('), solid
                assert not errors, errors
                context.close()
        tapped_into(browser, origin)
        # A question takes the whole screen; the dock steps aside.
        page = browser.new_page(viewport={'width': 390, 'height': 844})
        ready(page, origin, 'light')
        page.evaluate("window.QB.practiceOne('1-1')")
        page.locator('.nk-session-footer').wait_for()
        assert page.locator('.bottom-nav').count() == 0 or not page.locator('.bottom-nav').is_visible()
        browser.close()
    print('GLASS_DOCK_BROWSER_OK widths=320,390,844x390,820,1280 themes=2 tabs=5 routes=%d' % len(ROUTES))


if __name__ == '__main__':
    main()
