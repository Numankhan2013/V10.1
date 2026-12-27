#!/usr/bin/env python3
"""Exercise question notes through generated Practice, reload, and Review."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright
from app_page import built_page


ROOT = Path(__file__).resolve().parents[1]
QUESTION_ID = "physiology-9-6"


def main() -> None:
    web = ROOT / "build/web"
    html = built_page(web)
    assert "NK_QUESTION_NOTES_V1_START" in html
    output = ROOT / "build/ui-checks"
    output.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(web)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            context = browser.new_context(viewport={"width": 390, "height": 844}, service_workers="block")
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
            page.goto(origin + "/#dashboard", wait_until="domcontentloaded")
            page.wait_for_function("window.QB && window.QB.getState")
            # My Subjects opens collapsed; enter the subject through the app entry point.
            page.evaluate("window.QB.nkOpenSubjectLibrary('Physiology')")
            page.locator("button.nk-bank-card").filter(has_text="PrepLadder").click()
            page.evaluate("id => window.QB.practiceOne(id)", QUESTION_ID)
            page.wait_for_function("id => window.QB.getState().activeSession?.questionIds?.[0]===id", arg=QUESTION_ID)
            page.evaluate("window.QB.nav('practice')")
            assert page.locator(".nk-question-note").count() == 0, "Notes should appear after answering"
            page.locator(".option").first.click()
            page.evaluate("window.QB.submitPractice()")
            note = page.locator(".nk-question-note")
            note.wait_for(state="visible")
            note.get_by_role("button", name="Open my notes").click()
            sheet = page.locator(".nk-note-page")
            sheet.locator(".nk-np-add-menu").get_by_role("menuitem", name="Text", exact=True).click()
            sheet.locator("textarea").fill("My recall cue: compare the two fibres.")
            sheet.get_by_role("button", name="Save", exact=True).click()
            # Geist plays a short save animation before committing the note; wait for the real save.
            page.wait_for_function(
                "([id, text]) => window.QB.getState().questionNotes?.[id]?.text === text",
                arg=[QUESTION_ID, "My recall cue: compare the two fibres."],
                timeout=5000,
            )
            sheet.locator("textarea").wait_for(state="detached", timeout=5000)
            assert sheet.locator("textarea").count() == 0
            assert sheet.locator(".nk-note-readonly").inner_text() == "My recall cue: compare the two fibres."
            sheet.get_by_role("button", name="Close notes").click()
            assert "My recall cue" in note.inner_text()
            page.screenshot(path=str(output / "question-notes-practice-phone.png"), full_page=True)

            page.reload(wait_until="domcontentloaded")
            page.wait_for_function("window.QB && window.QB.getState")
            note.wait_for(state="visible")
            assert "My recall cue: compare the two fibres." in note.inner_text(), "Note was lost after reload"
            note.get_by_role("button", name="Open my notes").click()
            # The block menu opens with a short morph; a tap mid-morph can miss Edit, so retry
            # until the editor opens (as the media and voice checks do).
            for attempt in range(3):
                if not page.locator(".nk-nb-menu:not(.is-ghost)").get_by_role("menuitem", name="Edit", exact=True).is_visible():
                    sheet.locator('.nk-nb[data-i="0"] .nk-nb-dots').click()
                try:
                    page.locator(".nk-nb-menu:not(.is-ghost)").get_by_role("menuitem", name="Edit", exact=True).click(timeout=4000)
                    sheet.locator("textarea").wait_for(state="visible", timeout=4000)
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    page.wait_for_timeout(300)
            sheet.locator("textarea").fill("Unsaved change")
            sheet.get_by_role("button", name="Cancel").click()
            assert sheet.locator(".nk-note-readonly").inner_text() == "My recall cue: compare the two fibres.", "Cancel changed the saved note"
            sheet.get_by_role("button", name="Close notes").click()

            page.evaluate("window.QB.nav('more')")
            page.get_by_role("button", name="My notes").click()
            page.locator(".nk-notes-item").wait_for(state="visible", timeout=10000)
            assert page.locator(".nk-notes-item").count() == 1, "More should open the saved-note index"
            assert page.locator(".nk-notes-item-text").inner_text() == "My recall cue: compare the two fibres."
            page.locator(".nk-notes-search input").fill("zebra crossing")
            assert page.locator(".nk-notes-item:visible").count() == 0
            page.locator(".nk-notes-search input").fill("fibres")
            assert page.locator(".nk-notes-item:visible").count() == 1
            previous_session = page.evaluate("window.QB.getState().activeSession?.id")
            page.locator(".nk-notes-item button").click()
            page.wait_for_function(
                "([id,previous]) => location.hash==='#practice' && window.QB.getState().activeSession?.questionIds?.[0]===id && window.QB.getState().activeSession?.id!==previous",
                arg=[QUESTION_ID, previous_session],
            )
            page.locator(".option").first.click()
            page.evaluate("window.QB.submitPractice()")
            note.wait_for(state="visible")
            assert "My recall cue: compare the two fibres." in note.inner_text()

            page.evaluate("""id => {
              const s=window.QB.getState();
              s.tests.push({id:'notes-review-test',title:'Notes review',questionIds:[id],answers:{[id]:1},
                questionTimes:{},createdAt:Date.now(),total:1,correct:1,incorrect:0,unattempted:0});
              window.QB.saveState();window.QB.reviewTest('notes-review-test');
            }""", QUESTION_ID)
            note = page.locator(".nk-question-note")
            note.wait_for(state="visible")
            assert "My recall cue: compare the two fibres." in note.inner_text(), "Review did not show the note"
            note.get_by_role("button", name="Open my notes").click()
            # The block menu opens with a short morph; a tap mid-morph can miss Delete, so retry
            # until the tombstone is saved and the empty state appears (as Edit does above).
            for attempt in range(3):
                delete_item = page.locator(".nk-nb-menu:not(.is-ghost)").get_by_role("menuitem", name="Delete", exact=True)
                if not delete_item.is_visible():
                    sheet.locator('.nk-nb[data-i="0"] .nk-nb-dots').click()
                try:
                    delete_item.click(timeout=4000)
                    page.wait_for_function(
                        "id => window.QB.getState().questionNotes?.[id]?.deleted === true",
                        arg=QUESTION_ID,
                        timeout=4000,
                    )
                    sheet.locator(".nk-np-empty").wait_for(state="visible", timeout=4000)
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    page.wait_for_timeout(300)
            assert page.evaluate("id => window.QB.getState().questionNotes?.[id]?.deleted", QUESTION_ID), "Removing a note needs a sync tombstone"
            assert sheet.locator(".nk-np-empty").is_visible()
            sheet.get_by_role("button", name="Close notes").click()
            # Geist hides the legacy "Add text, images or PDF pages" hint (it explains the obvious),
            # so assert the bar's empty state structurally instead.
            note.locator(".nk-note-bar:not(.has-note)").wait_for(state="visible")
            assert note.locator(".nk-note-bar-count").count() == 0, "Deleted note still counted on the bar"
            assert "My recall cue" not in note.inner_text(), "Deleted note text still shown on the bar"
            assert "Add text, images or PDF pages" in note.locator(".nk-note-bar-copy small").text_content()
            page.screenshot(path=str(output / "question-notes-review-phone.png"), full_page=True)
            assert not errors, f"Browser errors: {errors!r}"
            print("QUESTION_NOTES_BROWSER_OK bar=true practice=true reload=true review=true removal=true")
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
