#!/usr/bin/env python3
"""Cloud sync against a fake Firestore: what each pull reads, late offline uploads, refused records, a lost database."""

from __future__ import annotations

import argparse
import json
import re
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DAY = 86_400_000
CORS = {f"Access-Control-Allow-{name}": "*" for name in ("Origin", "Headers", "Methods")}
CONFIG = "Object.defineProperty(window,'NK_QBANK_FIREBASE_CONFIG',{value:{apiKey:'k',projectId:'p'},writable:false})"
SIGN_IN = "()=>localStorage.setItem('qbank_firebase_auth_v1',JSON.stringify({uid:'u1',email:'t@example.com',idToken:'x.e30.y',refreshToken:'r1',expiresAt:Date.now()+3600000}))"
STATUS = "()=>document.querySelector('[data-nk-cloud-status]')?.textContent||''"
STORED = """()=>new Promise(done=>{const q=indexedDB.open('nk-qbank');q.onsuccess=()=>{const g=q.result.transaction('kv').objectStore('kv').get('qbank_state_v1');g.onsuccess=()=>{q.result.close();done(Object.keys(JSON.parse(g.result||'{}').bookmarks||{}))}}})"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


class Cloud:
    def __init__(self):
        self.docs, self.reads, self.refused = {}, 0, set()

    def attempt(self, name, age_days):
        at = int(time.time() * 1000 - age_days * DAY)
        # The full shape of a real answer: fields the app has to add would be uploaded again.
        card = {"schemaVersion": 2, "schedulerVersion": "fsrs6", "due": at, "nextReviewAt": at, "stability": 1, "difficulty": 5,
                "state": 2, "repetitions": 1, "lapses": 0, "elapsedDays": 0, "scheduledDays": 1, "learningSteps": 0, "lastReview": at}
        payload = {"qid": f"physiology-1-{1 + len(self.docs) % 30}", "attempt": {
            "id": name, "sessionId": "s-phone", "selected": 1, "correct": True, "timeSpent": 9000, "at": at, "reviewedAt": at,
            "source": "practice", "rating": 3, "ratingLabel": "Good", "schedulerVersion": "fsrs6",
            "schedulerPreferences": {"desiredRetention": 0.9, "dailyCap": 150, "maximumInterval": 365},
            "schedulerBefore": card, "schedulerAfter": card}}
        self.docs[f"attempts/phone--{name}"] = {"fields": {
            "kind": {"stringValue": "attempts"}, "entityId": {"stringValue": name}, "ownerDevice": {"stringValue": "phone"},
            "updatedAt": {"integerValue": str(at)}, "deleted": {"booleanValue": False},
            "payload": {"stringValue": json.dumps(payload, separators=(",", ":"))}, "schemaVersion": {"integerValue": "1"}}}

    def handle(self, route):
        request = route.request

        def reply(body, status=200):
            route.fulfill(status=status, content_type="application/json", headers=CORS, body=json.dumps(body))

        if request.method == "OPTIONS":
            return reply({})
        if "securetoken" in request.url:
            return reply({"id_token": "x.e30.y", "refresh_token": "r2", "user_id": "u1", "expires_in": "3600"})
        if ":runQuery" in request.url:
            query = json.loads(request.post_data)["structuredQuery"]
            kind = query["from"][0]["collectionId"]
            since = int(query.get("where", {}).get("fieldFilter", {}).get("value", {}).get("integerValue", 0))
            rows = [doc for path, doc in self.docs.items()
                    if path.startswith(kind + "/") and int(doc["fields"]["updatedAt"]["integerValue"]) >= since]
            self.reads += max(1, len(rows))
            return reply([{"document": doc} for doc in rows] or [{}])
        path = request.url.split("/users/u1/")[-1].split("?")[0]
        if request.method == "PATCH":
            fields = json.loads(request.post_data)["fields"]
            if fields["entityId"]["stringValue"] in self.refused:
                return reply({"error": {"message": "Missing or insufficient permissions."}}, 403)
            self.docs[path] = {"fields": fields}
            return reply({})
        return reply(self.docs[path]) if path in self.docs else reply({"error": {"message": "NOT_FOUND"}}, 404)


def check(url):
    cloud = Cloud()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(service_workers="block")
        context.route(re.compile(r"googleapis\.com"), cloud.handle)
        context.add_init_script(CONFIG)
        page = context.new_page()
        page.set_default_timeout(15000)
        page.goto(url)
        page.wait_for_function("window.QB&&window.NKStore?.backend==='indexeddb'")
        page.evaluate(SIGN_IN)

        def attempts():
            return page.evaluate("Object.values(QB.getState().attempts).flat().map(a=>a.id)")

        def synced():
            page.wait_for_function("()=>/^Synced/.test(document.querySelector('[data-nk-cloud-status]')?.textContent||'')")
            page.wait_for_timeout(400)

        def open_app():
            before = cloud.reads
            page.reload()
            page.wait_for_function("window.QB&&window.NKStore?.backend==='indexeddb'")
            page.evaluate("QB.nav('more')")
            page.wait_for_function("()=>document.querySelector('[data-nk-cloud-status]')")
            deadline = time.time() + 15
            while cloud.reads - before < 15 and time.time() < deadline:
                page.wait_for_timeout(100)
            synced()
            return cloud.reads - before

        def pull(action):
            before = cloud.reads
            page.evaluate(action)
            deadline = time.time() + 15
            while cloud.reads - before < 15 and time.time() < deadline:
                page.wait_for_timeout(100)
            synced()
            return cloud.reads - before

        automatic, manual = "window.dispatchEvent(new Event('online'))", "QB.nkCloudSyncNow()"

        for index in range(400):
            cloud.attempt(f"old{index}", 10 + index % 50)
        assert open_app() >= 400 and len(attempts()) == 400, "The first sync must download the whole account"

        # With nothing new, neither opening the app nor an automatic pull may read the account again.
        for name, reads in (("opening the app", open_app()), ("an automatic pull", pull(automatic))):
            assert reads < 60, f"{name} read {reads} documents with nothing new"

        # Another device's fresh answer, and one it recorded offline before our last pull, both arrive.
        cloud.attempt("fresh", 0)
        cloud.attempt("commute", 1 / 24)
        pull(automatic)
        assert {"fresh", "commute"} <= set(attempts()), "An automatic pull missed another device's answers"
        cloud.attempt("weekend", 2)
        open_app()
        assert "weekend" in attempts(), "Opening the app missed a device that was offline for two days"
        cloud.attempt("holiday", 9)
        assert pull(manual) >= 400 and "holiday" in attempts(), "Sync now must read the whole account"
        cloud.attempt("longer", 9)
        page.evaluate("()=>{const now=Date.now;Date.now=()=>now()+25*3600000}")
        assert pull(automatic) >= 400 and "longer" in attempts(), "The daily full pull did not happen"
        open_app()

        # A restore point is older than what was pulled: the next sync must bring the rest back.
        page.evaluate("()=>NKStore.snapshot('manual')")
        cloud.attempt("late", 9)
        pull(manual)
        assert "late" in attempts()
        page.evaluate("async()=>{const all=await NKStore.snapshots();await NKStore.restore(all.find(s=>s.reason==='manual').id)}")
        assert open_app() >= 400 and "late" in attempts(), "Answers pulled after the restore point were lost"

        # Records the server refuses must not hold back the ones behind them.
        bad, good = [f"physiology-1-{i}" for i in range(1, 6)], [f"physiology-2-{i}" for i in range(1, 41)]
        cloud.refused.update(bad)
        page.evaluate("ids=>{const s=QB.getState();ids.forEach(i=>s.bookmarks[i]={addedAt:Date.now(),updatedAt:Date.now()});QB.saveState()}", bad + good)
        page.wait_for_function("()=>/^Sync paused/.test(document.querySelector('[data-nk-cloud-status]')?.textContent||'')")
        sent = {path.split("--")[-1] for path in cloud.docs if path.startswith("bookmarks/")}
        assert sent == set(good), f"One upload sent {len(sent)} of {len(good)} good records"
        assert "403" in page.evaluate(STATUS), "A refused record must stay visible"

        # iOS drops the database connection in the background: the next save must open it again.
        page.evaluate("""()=>{const own=IDBDatabase.prototype.transaction;let dead=null;
          addEventListener('nk-store-error',()=>window.__storeError=true);
          IDBDatabase.prototype.transaction=function(){if(!dead){dead=this;this.close();}return own.apply(this,arguments);};
          QB.getState().bookmarks['physiology-3-1']={addedAt:1,updatedAt:1};QB.saveState();}""")
        page.wait_for_timeout(700)
        assert "physiology-3-1" in page.evaluate(STORED), "A lost database connection stopped every later save"
        assert not page.evaluate("Boolean(window.__storeError)")
        browser.close()
    print("CLOUD_SYNC_BROWSER_OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url")
    args = parser.parse_args()
    if args.url:
        return check(args.url)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT / "build/web")))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        check(f"http://127.0.0.1:{server.server_port}/")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
