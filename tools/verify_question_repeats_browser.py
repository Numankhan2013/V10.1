#!/usr/bin/env python3
"""A question printed twice is offered once; work already done on the repeat still opens."""

from __future__ import annotations

import argparse
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REPEAT, KEPT, TOPIC = "microbiology-38-2", "microbiology-q852151", "microbiology-38"
PROBE = """  window.__repeats={offered:()=>nkAllStudyQuestions(),desk:()=>nkRevisionDeskData().bookmarked.map(q=>q.id),
    notes:()=>nkSavedQuestionNotes().map(x=>[x.id,x.q?.id||null]),find:id=>nkFindStudyQuestion(id)?.id||null,
    topic:id=>nkBankRecord('Microbiology','PrepLadder').topics.find(t=>String(t.id)===id).questionCount,
    save:id=>{state.bookmarks={...state.bookmarks,[id]:true};state.questionNotes={...state.questionNotes,[id]:{blocks:[{type:'text',text:'mine'}],text:'mine',updatedAt:Date.now()}};}};
"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--web", type=Path, default=ROOT / "build/web")
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(args.web.resolve())))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_context(viewport={"width": 390, "height": 844}, service_workers="block").new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        def probe(route):
            response = route.fetch()
            body, mark = response.text(), "  function nkJson(value,fallback)"
            assert body.count(mark) == 1
            route.fulfill(response=response, body=body.replace(mark, PROBE + mark))

        page.route(url, probe)
        page.goto(url)
        page.wait_for_function("window.QB && window.__repeats")

        topic = page.evaluate("t=>__repeats.offered().filter(q=>q.bank==='PrepLadder'&&String(q.chapterId)===t).map(q=>q.id)", TOPIC)
        assert KEPT in topic and REPEAT not in topic and len(topic) == page.evaluate("t=>__repeats.topic(t)", TOPIC), topic
        stems = page.evaluate("t=>__repeats.offered().filter(q=>String(q.chapterId)===t).map(q=>q.question)", TOPIC)
        plain = [re.sub(r"[^a-z0-9]+", "", s.lower()) for s in stems]
        assert len(plain) == len(set(plain)), "the Immunity topic still prints a question twice"

        # A bookmark, a note and a saved session on the repeat outlive the change.
        page.evaluate("id=>__repeats.save(id)", REPEAT)
        assert page.evaluate("()=>__repeats.desk()") == [REPEAT]
        assert page.evaluate("()=>__repeats.notes()") == [[REPEAT, REPEAT]]
        assert page.evaluate("id=>__repeats.find(id)", REPEAT) == REPEAT
        page.evaluate("id=>QB.practiceOne(id)", REPEAT)
        page.locator(".option-list button").nth(3).click()
        page.wait_for_selector(".option-list .correct, .option-list .is-correct, .option-list [class*=correct]")
        page.wait_for_function("()=>/mannose/i.test(document.body.innerText)&&!document.querySelector('[data-nk-details-pending]')")
        assert not errors, errors
        browser.close()
    server.shutdown()
    print(f"QUESTION_REPEATS_BROWSER_OK topic_questions={len(topic)}")


if __name__ == "__main__":
    main()
