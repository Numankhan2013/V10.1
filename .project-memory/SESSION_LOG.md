# SESSION_LOG.md — Chronological Record of Substantial Sessions

Append new entries at the bottom. Keep each entry factual: branch/commit,
CI runs, what changed, verification, device status, next step.
`STATE.md` stays current; this file accumulates.

## 2026-09-06 — Run 220 accepted baseline (background)

- Branch `v11-source-visuals`, commit `73c04281696137fda712ae0b9b7079c9c4a15635`,
  run `34011265432` (`Build Home three-action refinement`) success.
- User physically tested and confirmed working; declared core features done,
  no regression. All later work builds forward from here.
- See `memory.md` §2 for the confirmed working-areas list.

## 2026-09-06 — V11.1 engineering foundation → V11.2 study clarity →
## V11.3 question experience → V11.4 whole-app vision (background)

- Hardening branches `v11.1-engineering-foundation`,
  `v11.2-study-clarity`, `v11.3-question-experience`,
  `v11.4-whole-app-vision` added deterministic transforms + tests without
  replacing the V10.3.11 question-first shell.
- V11.2 fixed subject counts/progress (`SUBJECTS.flatMap`, `state.attempts`,
  numeric-safe formatting) with `test_study_metrics.py`.
- V11.3.1 added shared Practice/CBT/Review experience
  (`nk-session-experience-v114`, docked footer, functional grid).
- V11.4 added whole-app visual system (`nk-whole-app-vision-v114`, subject
  identity, streak milestones, all-subject practice, multi-subject CBT).
- Docs added: `docs/ENGINEERING_BASELINE.md`, `docs/STUDY_CLARITY.md`,
  `docs/V11_SOURCE_VISUALS.md`, `design-qa.md` (device checks blocked in CI).

## 2026-09-06 — V11.4 vision test failure and fix (agent session)

- Commits `21c97d0` (permanent Practice-20), `f685aff` + `d0c67a1`
  (streak milestones) removed the conditional `startLibrary('review')` button
  from `tools/apply_whole_app_vision_v1.py`; `test_whole_app_vision_v1.py`
  still required it.
- Failures: Build V10.1 APK `34034905290`, `34034904068`, `34034791899`
  (`Whole-app vision markers missing: ["window.QB.startLibrary('review')"]`);
  Engineering Gate stayed green.
- Fix `9e6abc71eca192808e6fbd70d4127011c6a47ef0`
  (`Restore Due Review action alongside permanent all-subject practice`):
  Today’s Focus keeps permanent Practice-20 and adds conditional
  `Review N Due` (`startLibrary('review')`) when due>0 + 4-column
  `:has(>button:nth-child(4))` CSS with graceful fallback.
- Verification: Build V10.1 APK `34043059869` success (1m48s,
  `WHOLE_APP_VISION_OK`, packaged checks pass); Engineering Gate `34043059872`
  success. User confirmed the new APK works and UI changes are great.

## 2026-09-06 — V11.5 Custom Study Modules (build-verified candidate)

- Branch `v11.5-custom-study-modules` on top of `9e6abc7`.
- `Add persistent Custom Study Modules` + `Label V11.5 APK artifact` → HEAD
  `f13d12ff2708f518a9e6be839477623be5f471c4`.
- Added `tools/apply_custom_study_modules_v1.py`,
  `tools/study_modules_core.js`, `tools/test_custom_study_modules_v1.py`;
  extended `verify_build_pipeline.py` + `verify_product_contract.py`;
  added `docs/CUSTOM_STUDY_MODULES.md`; updated `README.md`, `memory.md`,
  workflow labels.
- CI: Build V10.1 APK `34049523411` (1m41s) + `34049637559` (1m40s) success;
  Engineering Gate `34049523425` + `34049637590` success.
- Status: **build-verified only**; awaiting physical-device test and explicit
  promotion. Do not call accepted baseline yet.

## 2026-09-06 — Harness-agnostic memory system created (this change)

- Added `AGENTS.md` (universal entry, session start/end rules, thin-adapter
  policy) + `.project-memory/` (`STATE`, `ROADMAP`, `DECISIONS`,
  `ARCHITECTURE`, `PRODUCT`, `SESSION_LOG`).
- Preserved `memory.md`, `docs/*`, `design-qa.md`, `README.md` unchanged;
  populated new files from verified repo state (branches, commits, run IDs,
  55 tools, pipeline order, 420 visuals, subject counts).
- No harness-specific duplicates created. Next: fresh-harness reconstruction
  check, then V11.5 device test → R1 question screen.

## 2026-09-06 — V11.5 physically accepted

- User installed the V11.5 Custom Study Modules APK and reported it “works
  beautifully,” with no questions about the feature.
- Promoted `f13d12f` / build `34049637559` from build-verified candidate to the
  accepted product baseline.

## 2026-09-06 — V11.6 content-quality candidate

- Separate branch `v11.6-content-quality`, commit `125d68b`.
- Added comparison/table-aware takeaway extraction and centralized question-stem
  sanitation. Audit: 719 questions, 78 PrepLadder/page-contaminated stems.
- Engineering Gate `34050921166` and full packaged APK build `34050921180`
  passed. Artifact `V11.6-content-quality-debug-apk`; physical acceptance pending.

## 2026-09-07 — Memory reconstruction audit and hardening

- Read all canonical and legacy memory from a fresh agent context and verified
  it against Git/GitHub. Structure and root placement were sound.
- Fixed stale V11.5 acceptance/CI facts and the impossible hardcoded-current-HEAD
  pattern; documented V11.6's separate lineage.
- Added a schema README, thin Claude/Gemini/Cursor/Copilot adapters, and
  `tools/verify_project_memory.py` to enforce placement and low-drift rules.

## 2026-09-07 — V11.6 accepted; V11.7 cross-device implementation started

- User confirmed V11.6 (`125d68b`, full run `34050921180`) was physically
  device-tested and accepted. V11.6 is now the immutable product baseline.
- Created `v11.7-cross-device-pwa-sync` from V11.6 and merged the harness-neutral
  memory lineage at `309aabb`; neither accepted/checkpoint branch was altered.
- Added shared PWA assets, adaptive iPad/tablet layout, service-worker caching,
  browser PDF.js source rendering, Cloudflare artifact/deployment wiring, public
  runtime config generation, Firebase email/password + normalized Firestore sync,
  ownership rules, local outbox/cursors, tombstones, and conflict tests.
- Android now has a deterministic private HTTPS asset-origin transform and a
  one-time bridge that migrates the prior file-origin localStorage before boot.
- Final product commit `1b1fc9f`: Engineering Gate `34076883867` and full
  generated/packaged Android + PWA run `34076883874` passed; artifact
  `V11.7-android-pwa`. Cloud deployment was skipped because no account variables
  or secrets exist. V11.7 is build-verified, not device-verified or accepted.

<!-- V11.7_DEPLOYMENT_HANDOFF_2026-09-07 -->
## V11.7 deployment handoff — 2026-09-07

- Active candidate: `v11.7-cross-device-pwa-sync`. Physically accepted rollback baseline remains **V11.6 Content Quality** at `125d68b`; do not call V11.7 accepted until Android migration and Android↔iPad sync pass on real devices.
- Firebase/Firestore is configured and builds now report `QBANK_RUNTIME_CONFIG_OK firebase=configured`. Exact GitHub Variables: `QBANK_FIREBASE_API_KEY`, `QBANK_FIREBASE_PROJECT_ID`, `QBANK_ANATOMY_PDF_URL`. Firestore user-scoped rules and the intentionally empty composite-index set are deployed.
- Cloudflare Pages project: `nk-qbank`. Exact GitHub Secrets: `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`. Push builds create preview deployments. Manual **Build V11.7 Android + PWA** dispatch now also promotes the same artifact to production so `nk-qbank.pages.dev` is updated deliberately.
- Anatomy source PDF uses the configured public R2 object URL because it is ~46 MiB; Biochemistry and Physiology PDFs ship inside `build/web`.
- Physical iPad testing found and fixed two browser runtime bugs: `278b6c5` fixed the blank-screen sync bootstrap (`nkAuth` initialization timing); `7b047e5` fixed PDF.js canvas creation by avoiding a local `document` name that shadowed the DOM document.
- Latest hashed preview opens successfully on iPad. Before the production-promotion workflow change, the root `nk-qbank.pages.dev` still served the older blank production deployment. Source-PDF rendering, Anatomy/R2 CORS, final production URL, Android in-place upgrade, and full two-way sync still require physical verification.
- Next: wait for CI on the current branch → manually dispatch **Build V11.7 Android + PWA** once → verify `https://nk-qbank.pages.dev` → add final Pages hostname to Firebase Authentication authorized domains → ensure R2 CORS allows the exact Pages origin and Range GETs → install V11.7 APK over V11.6 without uninstalling → verify old local data → same-account Android/iPad sync, offline/reconnect, force-close/reopen, sign-out/in tests.

## 2026-09-07 sync diagnostics
- Physical Android+iPad test showed Sync now flashing "Sync paused" and then remaining visually stuck on "Synchronizing…" with no state transfer.
- Root cause of the stuck label is confirmed in `tools/cross_device_sync_core.js`: the error render happened while `nkCloudBusy` was still true and `finally` cleared the flag without a final render. Initial auth also treated a failed first sync as success because `nkCloudSync(true)` returned false without being rethrown.
- Commit `6cd5322` fixes those control-flow defects and surfaces the actual Firebase/Firestore error text in the Sync card/toast. This is diagnostic plus correctness hardening; the underlying backend failure still needs one fresh physical test to reveal its exact message before calling sync working.

## 2026-09-07 — Firestore request-failure hardening
- User physically tested the diagnostic build on both Android and PWA. Sync no longer stays falsely stuck on “Synchronizing…”, but both targets report `Request failed` and transfer no state.
- Added runtime Firebase project-ID discovery through the public Identity Toolkit project-config endpoint and made Firestore use the discovered ID. This protects against a configured display name/stale project ID while keeping the explicit GitHub variable as fallback.
- Added stage-aware sync errors and HTTP status reporting so the next physical failure identifies whether the problem is project resolution, auth refresh, Firestore download, or upload.


## 2026-09-07 — Fix Firestore download HTTP 404
- Reproduced the deployed configuration and found `QBANK_FIREBASE_PROJECT_ID=nk_qbank`. The prior runtime discovery returned Firebase project number `174056010089`; Firestore returned 404 for that database path. The real Firebase/Firestore project ID is `nk-qbank`.
- Corrected the GitHub Actions variable to `nk-qbank` and changed sync project resolution to use the authenticated ID token's `aud`/`iss` project claim after token refresh.
- Added a regression test for JWT project resolution and updated the PWA sync documentation. Targeted local checks and Engineering Gate `34095662853` passed. Manual run `34095870813` built the APK/PWA artifact and promoted it to Cloudflare production; live Pages serves the corrected config and resolver. Physical Android↔PWA verification remains.


## 2026-09-07 — Fix Firestore upload permissions and add automatic retries
- The post-404 physical test reached Firestore downloads but upload was rejected with `Missing or insufficient permissions`. An authenticated disposable probe reproduced the failure: the REST `:batchWrite` endpoint returned HTTP 403 even with a minimal valid owner-scoped document, while an individual document `PATCH` of the identical fields returned HTTP 200 under the strict checked-in rules.
- Replaced batchWrite uploads with bounded groups of individual PATCH requests. Re-deployed and compilation-verified the strict owner-only/field-validating rules; a second authenticated probe passed, and both disposable Authentication users plus their one generated Firestore document were removed.
- Added silent signed-in synchronization every five minutes, on app foreground, and on reconnection. Existing save-triggered debounced synchronization and manual detailed errors remain.
- Engineering Gate `34100092384`, packaged push build `34100092358`, and manual production-promotion build `34100302605` passed. Live `nk-qbank.pages.dev` was verified to contain document PATCH, the five-minute timer, no batchWrite marker, and project ID `nk-qbank`.


## 2026-09-07 — Implement FSRS smart-review milestone

- Vendored pinned `ts-fsrs` 5.4.2 UMD and MIT license for Android/PWA offline use.
- Added schema-v2 scheduling, migration backup with legacy due preservation,
  deterministic attempt replay, Again/Hard/Good/Easy audit records, pending-Good
  recovery, CBT binary mapping, undo events, and synchronized FSRS preferences.
- Added all-subject Today queue with filters, 150/30 caps and required priority,
  counts, time estimate, seven-day forecast, lapse attention flags, and settings.
- Added pipeline/package contracts and behavior tests. Targeted local checks pass;
  full packaged build and physical upgrade/two-device acceptance remain pending.
- Explicitly paused the separate Android HTTP 403 and PWA refresh-loop sync work.

## 2026-09-07 — Confirm FSRS in APK and website

- User confirmed the new APK works with FSRS enabled and that the website/PWA
  also has functional FSRS review scheduling.
- Promoted FSRS from implemented/pending acceptance to build-verified and
  device/user-verified in project memory and documentation.
- Cross-device Firebase synchronization remains a separate verification item.


## 2026-09-07 — Resume sync after Termux access restored

- Confirmed repository writes work and preserved pre-existing documentation edits.
- Fixed upload acknowledgment races and waited for all concurrent batch requests
  before reporting failure. Failed/newer revisions stay in the outbox.
- Removed timestamp filtering from downloads: device-clock cursors miss late
  offline uploads. Full per-user reconciliation costs more reads but recovers them.
- Removed automatic service-worker skipWaiting during install and limited reload
  to an explicit Update action. Added executable lifecycle regression coverage.
- Added backend reason and upload collection/method diagnostics for the unresolved
  Android HTTP 403. No backend rules or accepted FSRS behavior changed.
- Local behavior and source/pipeline contract checks passed. An isolated generated
  build stopped at final_hardening.py because PyMuPDF (fitz) is unavailable in
  Termux; no physical acceptance or new APK build is claimed.


## 2026-09-07 — Make verification Termux-aware

- User confirmed PyMuPDF generation is CI-only; no installation/build retry made.
- Added source/behavior verification runner, tested Android/Termux detection and
  strict CI preflight, and guarded all three direct PyMuPDF generation entry points.
- Full workflow retains Ubuntu PDF/generated/packaged checks, adds Python/Node
  setup and a mandatory PDF dependency preflight. Pipeline contract enforces it.
- Ran remaining standalone generated-artifact checks against source; they reported
  missing generated UI/mappings as expected. Local runner explicitly defers these
  five checks instead of claiming passes. All 27 applicable local checks passed.
- Added expanded sync error details and collection-level download diagnostics;
  Android 403 is not fixed or reproduced. Requested fresh device error/build text.
- Preserved existing local work. Full CI verification of the candidate is pending;
  existing green runs cover the committed parent, not these working-tree changes.


## 2026-09-07 — Android sync confirmed; finish and push pending improvements

- User confirmed Android synchronization succeeds and explicitly stopped the 403
  investigation. Finish pending update UI, reliability, and verification changes.
- Before that confirmation, an Android-origin disposable-account REST probe passed
  authentication, all six collection queries, and PATCH (HTTP 200). Auth account
  deletion succeeded. One inert preferences tombstone remains under the disposable
  account path; no learner data or rules were changed. No further probing planned.
- Preserve accepted FSRS behavior and all local documentation. Push candidate and
  wait for full Linux CI, including PDF generation and packaged verification.


## 2026-09-07 — Verify pushed update/reliability candidate

- Pushed product commit `9d77dcb` on `v11.7-cross-device-pwa-sync`.
- Engineering Gate `34145834064` and full Android/PWA run `34145834079` passed.
  Linux CI executed PyMuPDF generation, source visual validation, generated UI,
  FSRS and CBT contracts, final JavaScript, Gradle APK, packaged validation and
  artifact upload. Cloudflare preview deployment passed; production was skipped.
- The candidate is build-verified. Its new update UI still needs physical testing;
  the user's successful Android sync confirmation is preserved separately.


## 2026-09-07 — Correct missed FSRS dock and sync feedback loop

- User reported the FSRS UI still did not match the supplied reference and both
  apps flickered during continuous sync. Inspected the JPG and approved dock spec.
- Moved recall markup from question content into the existing fixed practice footer
  immediately before Previous/Next. Added the brain medallion, Rate recall/default
  label, three text-only pills, purple Good, and static diffuse glow. Preserve
  scheduler semantics and hide the dock until a correct answer is submitted.
- Reproduced the sync loop: pulled preferences invoked the local-save hook, which
  scheduled a new sync even with no changed envelopes. Suppress capture only during
  synchronous remote merges, seed received hashes, and schedule only actual edits.
  Update status elements in place; do not reconstruct the page for unchanged syncs.
- Added regression coverage for no echo writes/timers/renders, local edits still
  uploading, pre-answer absence, footer placement, and rating behavior. Added Linux
  browser checks and screenshot artifacts for generated app widths 320/390/768.
- Candidate will be pushed, fully CI-verified, and promoted to production PWA.


## 2026-09-08 — Marrow Anatomy multi-bank pilot accepted on PWA preview

- Created isolated branch `feature/marrow-bank-pilot` from the working V11.7
  baseline; production PWA was not overwritten.
- Added a subject-level bank selector. Anatomy now exposes existing PrepLadder
  (1,068 questions / 50 topics) and Marrow (62 questions / 4 topics) while
  reusing the same Practice, CBT, Review, FSRS, sync, module and analytics
  engines.
- Marrow data is namespaced and hash-verified. The 62-question pilot covers
  Gametogenesis (19), Pre-Embryonic (13), Embryonic (16), and
  Placenta/Fetal Membranes/Twinning (14). Three incomplete-list source defects
  were resolved with provenance: `ANAT_CH02_Q010`, `ANAT_CH03_Q004`,
  `ANAT_CH04_Q013`.
- Marrow explanations use native structured text/tables and preserve the shared
  Key takeaway surface. PrepLadder remains on the source-PDF renderer. Added a
  Marrow-only source-derived takeaway fallback so the support surface never
  disappears when the general heuristic returns empty.
- Added real-browser verification for Anatomy → bank selector → Marrow topic →
  repaired question → answered structured explanation, plus regression back to
  PrepLadder. A case-sensitive `Key takeaway` assertion was corrected after
  the UI correctly rendered `KEY TAKEAWAY`.
- Pilot packaging initially caught two non-product issues: a Gradle
  `applicationId` quote mismatch in the side-by-side APK script and an early
  oversized GitHub data write that was truncated. The final implementation uses
  reversible single-quote-aware Android identity switching and chunked,
  cryptographically verified data transport.
- Final verification: Engineering Gate `34159542431` success; full Android+PWA
  run `34159542436` success; preview deployment
  `https://feature-marrow-bank-pilot.nk-qbank.pages.dev` success; production
  promotion intentionally skipped.
- User opened the preview and reported everything works beautifully. Requested
  future explanation improvement is presentation-only (typing/typography,
  bolding, spacing, structure), not wording changes.
- Added `docs/MARROW_BANK_INTEGRATION.md` and updated canonical memory. Next
  session must generalize the temporary Anatomy-only `MARROW_RECORD` to a
  subject-indexed/general bank registry before importing additional Anatomy,
  Physiology, and Biochemistry Marrow data.


## 2026-09-08 — 20-question Marrow explanation gold-standard pilot

- User approved testing the richer explanation architecture on 20–30 questions
  before scaling and explicitly corrected one architecture point: the FSRS recall
  dock must remain fixed/floating above Previous/Next after answer submission,
  never moved into the explanation flow.
- Selected 20 Anatomy Marrow questions (5 from each of the first four topics) to
  cover short explanations, sequences, mechanisms, long clinical explanations,
  and structured tables.
- Added `data/marrow/explanation_gold_pilot.json` with selective exam-relevant
  emphasis plus 60 concise generated distractor rationales. Generated content is
  stored separately from Marrow source text for auditability/regeneration.
- Enhanced only those 20 questions at render time: stronger typography,
  selective emphasis, preserved source tables, and a **Why the other options are
  wrong** section. The other 42 pilot questions remain unchanged as comparison.
- Added regression/browser checks that the original source table survives and
  that `.nk-fsrs-rating` remains visible inside fixed
  `.nk-session-footer`.
- Engineering Gate `34161682358` and full Android+PWA run `34161682378`
  passed. Browser checks passed, APK packaged, and feature preview deployed:
  `https://feature-marrow-bank-pilot.nk-qbank.pages.dev`
  (immutable `https://ce68af84.nk-qbank.pages.dev`). Production promotion
  intentionally skipped.
- Next: user visually reviews the 20-question pilot; refine the explanation
  grammar before any full-bank rollout.


## 2026-09-08 — Full 62-question Marrow Anatomy explanation rollout

- User physically reviewed the 20-question gold explanation pilot and described
  it as near-perfect. Typography, selective high-yield bolding, source-table
  treatment, and concise wrong-option rationales were accepted for full rollout.
- User requested only a *very, very small* increase in concision. Implemented
  without rewriting the source: the renderer suppresses only a short
  Key-Takeaway-duplicate lead paragraph, short dead image/figure boilerplate
  when no asset is rendered, and legacy source Option A/B/C/D paragraphs that
  are replaced by the standardized concise distractor section.
- Expanded `data/marrow/explanation_gold_pilot.json` from 20 to all 62 current
  Marrow Anatomy questions. The schema-v2 map now carries selective
  exam-discriminator emphasis and 186 generated distractor rationales. Generated
  rationales remain separate from the unchanged Marrow source transcription.
- Existing structured tables remain rendered as real tables. No bulletization
  is forced when paragraph prose is more appropriate.
- Hardened contracts so augmentation IDs exactly equal the 62 Marrow IDs,
  rationale keys equal the three incorrect option letters, rationales stay
  concise, and emphasis stays selective.
- Browser verification checks a question that was outside the original pilot,
  verifies micro-concision on PGC Q1 without losing migration nuance, preserves
  the prenatal-development table, and reasserts that the FSRS dock remains fixed
  above Previous/Next.
- Engineering Gate `34163197757` and full Android+PWA run `34163197772`
  passed. Side-by-side APK packaged and Cloudflare preview deployed:
  `https://feature-marrow-bank-pilot.nk-qbank.pages.dev` (immutable
  `https://bae56103.nk-qbank.pages.dev`). Production promotion was skipped.
- Next: user spot-checks the full rollout. Then generalize the temporary
  Anatomy-only `MARROW_RECORD` to a multi-subject bank registry before adding
  remaining Anatomy, Physiology and Biochemistry Marrow data.


## 2026-09-08 — Generalize Marrow registry and add bounded Physiology pilot

- Replaced the generated Anatomy-only `MARROW_RECORD` special case with the
  subject-indexed `MARROW_RECORDS` / `MARROW_BY_SUBJECT` /
  `BANKS_BY_SUBJECT` registry. Existing bank selection and all shared Practice,
  CBT, Review, FSRS, sync, module, persistence and analytics engines were reused.
- Added static protection against the old singular registry and a real-browser
  public-UI regression test. An initial browser assertion incorrectly called the
  internal `nkBankRecords()` helper from `window`; this was a test-only failure
  and was corrected to verify the learner-visible bank selector instead.
- Registry refactor passed Engineering Gate `34190814897` and full
  Android+PWA/browser/package run `34190814843`.
- Built a bounded Marrow Physiology pilot from verified ED8 JSONL Chapters 1–4:
  80 questions / 4 topics (21, 21, 24, 14). IDs are globally namespaced
  `marrow__PHYS_...`; structured source text/tables/figure metadata and
  provenance are preserved.
- Transport uses 11 compressed/base64 shards with manifest SHA-256 and strict
  length/count/identity validation. Data was added atomically through Git
  objects to avoid the earlier Anatomy oversized-write truncation failure.
- The loader converts the existing Anatomy payload plus Physiology pilot into
  `MARROW_DATA.records` before the generic registry stage. PrepLadder renderers
  and all existing question engines remain unchanged.
- The first extended data test exposed only backward compatibility with the
  older Anatomy manifest, which lacks the newer optional raw/compressed byte
  length fields. Validation now keeps those lengths optional for old manifests
  while retaining mandatory cryptographic hashes.
- Final candidate: Engineering Gate `34191865093` success; full Android+PWA
  run `34191865094` success. Real browser verified Physiology → bank selector
  → Marrow topic → first question → Structured text explanation → fixed FSRS
  dock → PrepLadder 38-topic regression; Biochemistry remains PrepLadder-only.
  Side-by-side APK packaging and feature-preview deployment passed; production
  promotion was skipped.
- Status: build/browser verified only. The user has not yet physically
  spot-checked or accepted the new Physiology pilot.
- Next: user checks the feature preview Physiology Marrow flow; if accepted,
  continue with a bounded Biochemistry pilot through the same registry, then
  expand remaining verified Marrow chapters in batches.

## 2026-09-08 — Topics depth, layered Back, and explicit FSRS save

- Implemented the approved Topics journey in the owning V11.4 transform, with editable section taxonomy and state-driven milestone treatment.
- Corrected completed session history to Analysis over Topics, matching the requested parent layer.
- Reframed FSRS controls as a dedicated More subsection and removed change-on-input persistence in favor of explicit save.
- Renamed the hidden Topics reference image to docs/ui-reference/topics-page-reference.jpg.
- Python/JavaScript syntax, FSRS behavior, product contracts, build-order checks, and project-memory checks pass locally. Ordered generated-app/browser checks remain Linux CI work.\n

## 2026-09-08 — Publish candidate and repair pre-existing build failure

- User authorized push, Cloudflare feature PWA deployment, and APK build.
- Corrected Analysis Back destination to Topics and restored the Marrow transform's required Topics heading anchor.
- Fixed Marrow gold-renderer installation guard: a symbol reference must not count as the installed declaration.
- Added browser coverage for grouped Topics, native Back after completion, and FSRS explicit save plus reload persistence.
- Deployment and build verification are pending the candidate CI run; no physical acceptance is implied.

- Publishing outcome: `6ba7ebe` pushed to feature/marrow-bank-pilot; Engineering Gate 34203639427 and full build 34203639327 succeeded. Browser regressions and packaged APK checks passed. Cloudflare deployment https://7023d1b5.nk-qbank.pages.dev updates the feature alias. APK/PWA artifact 10046898472 is available. Live markup was independently fetched and verified.

## 2026-09-08 — User rejection and corrective handoff

User rejected deployed candidate: unchanged-looking/unfaithful Topics, missing glow, below-list Continue Learning, inadequate FSRS controls, severely degraded PDF explanations. Quick source inspection confirmed sticky-after-list layout and inline details settings; PDF quality limitations identified but regression cause unconfirmed. Recorded exact evidence and next steps in docs/REJECTED_TOPICS_FSRS_HANDOFF.md. No product edits or deployment in this feedback session.

## 2026-09-08 — recovery implementation
Implemented approved recovery in existing transform owners: Topics separate path/glow/fixed tray/index/search; FSRS dedicated route with draft validation, save/cancel and unsaved departure; PDF crop-only density-aware lossless raster and fresh fullscreen raster; correct high-density fit; session-origin completion. Local checks pass; Linux build/browser/visual verification pending. Feature push deploy held until manual dispatch after screenshot review. No acceptance claim.


## 2026-09-08 — Marrow recovery CI fix and next integration scope

- Diagnosed the latest full-run failure at Marrow browser verification: the generated PWA correctly referenced the same-origin `/anatomy-source.pdf` route, but the plain CI static server did not execute the Cloudflare Pages worker and returned 404.
- Fixed only the browser test server by mapping that same route to the exact committed `app/src/main/assets/Anatomy_QBank_Source.pdf`; production PDF routing, Marrow data, and learner behavior were not changed.
- Substantive fix commit: `1c9826ae`.
- Verification: Engineering Gate `34241919403` success; full Android+PWA run `34241919548` success. The previously failing Marrow browser/PDF step passed, followed by side-by-side APK build, packaged APK verification, packaged product contract, reproducibility manifest, and artifact upload. Push deployment remained intentionally skipped.
- User's next integration instruction: when chunked Marrow JSON/JSONL is supplied, integrate the content into the existing shared bank registry and existing study engines first, source-faithfully and without explanation redesign. Explanation polish will be a later phase.


## 2026-09-08 — Expand Marrow to 2,115 questions across all three subjects

- User supplied three archives for immediate source-faithful ingestion and
  explicitly deferred explanation redesign:
  Anatomy Phase A Ch1–48, Biochemistry Phase A Ch1–26, Physiology Ch1–33.
- Validated the archive contents as JSONL and inventoried:
  Anatomy 819 questions / 48 chapters; Biochemistry 543 / 26;
  Physiology 753 / 33; total 2,115 questions.
- Reused the existing subject-indexed Marrow registry and every existing study
  engine. No new Practice, CBT, Review, FSRS, sync, module, persistence,
  analytics or navigation engine was created.
- Normalized the supplied records into deterministic Marrow bank envelopes and
  built manifest-verified compressed/base64 transport bundles:
  `anatomy_phase_a`, `biochemistry_phase_a`,
  `physiology_ch001_033`. Validation covers shard count, encoded/compressed/raw
  lengths, SHA-256, identity, topic/question counts, globally unique namespaced
  IDs, option/correct-answer shape and question→topic linkage.
- Kept the original 62 Anatomy and 80 Physiology pilot records as accepted
  regression/augmentation subsets rather than overwriting their behavior.
  The existing 142-question enhanced explanation map remains a subset; newly
  added questions intentionally use the source-faithful structured renderer.
- Preserved all three resolved Anatomy reconstructions:
  `ANAT_CH02_Q010` (4-2-1-3 sequence),
  `ANAT_CH03_Q004` (3-2-4-1 notochord sequence),
  `ANAT_CH04_Q013` (DCDA/MCDA/MCMA categories).
- Used small Git blob/tree writes for the generated bundles instead of a
  monolithic connector write. A transient connector staging bridge was used
  only to move generated text safely; committed shards/manifests are the sole
  repository/runtime truth.
- Updated `tools/apply_marrow_bank_pilot.py` so the expanded records replace
  the learner-facing Marrow envelope after the shared registry exists.
- Expanded `tools/test_marrow_bank_pilot.py` to assert 819/48 + 543/26 +
  753/33, 2,115 globally unique IDs, pilot-subset compatibility and resolved
  reconstructions.
- Updated Playwright browser coverage for all three subjects. The first full
  run after wiring failed at browser verification (run 402,
  `34244982211`) because the old test still asserted Biochemistry had only
  PrepLadder. That assertion was stale: two banks were now the intended
  product. The test was rewritten to enter Marrow Biochemistry, verify Chapter 1
  and its structured explanation, then return to PrepLadder.
- Found and fixed a second pilot-era assumption before final verification:
  Marrow topic grouping hard-coded every non-Physiology subject as
  `General Embryology`. Replaced it with subject-aware grouping for expanded
  Anatomy, Physiology and Biochemistry. This is navigation taxonomy only.
- Final integration checkpoint `bc500234` passed:
  Engineering Gate `34245190588` / run 193; full Android+PWA
  `34245190771` / run 403. Browser emitted
  `MARROW_BROWSER_OK registry=subject-indexed anatomy=819/48 biochemistry=543/26 physiology=753/33 total=2115`.
  Side-by-side APK and packaged product contract passed.
- Final build artifact: `V11.7-android-pwa`, artifact ID `10063767953`.
- The push-run feature deployment step was intentionally skipped by branch
  policy, so this green build was not yet the live preview. Next action is a
  feature-preview-only publish for the user's physical visual review.
- Status: expanded candidate is build/browser verified, not device-verified and
  not accepted. V11.6 `125d68b` remains the accepted rollback checkpoint.


## 2026-09-08 — Publish exact 2,115-question Marrow feature preview

- The final integration push run 403 was green but intentionally skipped
  Cloudflare deployment on `feature/marrow-bank-pilot`; the existing alias was
  therefore stale and was not handed to the user as the new candidate.
- Temporarily opened **feature-preview deployment only** in
  `.github/workflows/build-apk.yml`. Production promotion retained its explicit
  `github.ref_name != 'feature/marrow-bank-pilot'` guard throughout.
- First publish attempt (Engineering `34246776564`, build `34246776483`)
  stopped at `verify_project_memory.py`. The new STATE text preserved the
  accepted V11.6 baseline semantically but omitted the verifier's required
  literal `Accepted product commit:` field, so README/STATE alignment failed.
  Added `Accepted product commit: 125d68b`; no product code/data was changed.
- Fresh Engineering Gate `34246876859` / run 195 passed.
- Full publish run `34246876973` / run 405 passed end-to-end:
  Marrow browser verification, APK build, packaged APK verification, packaged
  product contract, reproducibility manifest, artifact upload, and Cloudflare
  feature-preview deployment.
- Published feature alias:
  `https://feature-marrow-bank-pilot.nk-qbank.pages.dev`.
  Immutable deployment:
  `https://2278b62b.nk-qbank.pages.dev`.
- Run 405 artifact `V11.7-android-pwa`: ID `10064442860`;
  screenshot artifact ID `10064414099`.
- Cloudflare **production promotion was skipped**. The temporary feature-push
  preview exception was restored immediately afterward in a `[skip ci]`
  handoff commit.
- Status remains build/browser verified only. The user now owns the physical
  PWA review and will decide the next phase from observed behavior.


## 2026-09-08 — User physically validates Marrow integration and recovered Topics/FSRS

- User opened the run-405 Marrow feature PWA and confirmed the question
  integration is successful.
- User specifically confirmed the recovered Topics journey UI/fixed Continue
  Learning tray and the dedicated FSRS customization controls are now live and
  good in this feature PWA.
- This resolves the earlier visual rejection of `6ba7ebe`; that rejection remains
  historical evidence, not the current verdict.
- The reason the older “main PWA” did not show these changes is branch/deployment
  separation: the full recovery lives on `feature/marrow-bank-pilot`, Git
  `main` is stale, and Marrow run 405 intentionally skipped Cloudflare production
  promotion. Do not rebuild the features from scratch when consolidating later.
- User identified the next Topics defect: **the major-section indexes are not
  source-true**. The visual journey itself should stay. Added
  `docs/MARROW_TOPIC_INDEX_TAXONOMY.md` with the requested Anatomy,
  Physiology and Biochemistry index order, current chapter guidance, PYQ rules,
  and explicit-review treatment for ambiguous cross-system topics.
- User identified explanations as the next major content-quality phase after the
  handoff. The Biochemistry screenshot demonstrates successful question/answer
  integration but rough raw structured/OCR prose. Added
  `docs/MARROW_EXPLANATION_FINE_TUNING.md` to preserve the existing
  142-question gold grammar while scaling source-faithful cleanup, emphasis,
  tables and wrong-option rationales through a separate augmentation layer.
- Added `docs/TOPICS_FSRS_FEATURE_HANDOFF.md` so the main agent can recover the
  exact good feature lineage and understand why production/main PWA can lag.
- No product implementation was requested in this session; documentation/memory
  only.
## 2026-09-08 — Unified-main consolidation begins

- Created `consolidation/main-unified` from the user-tested Marrow feature head.
- Audited stale `main`: its unique temporary workflow commits cancel out; the
  Review/WebView fixes are superseded or already present in the V11 lineage.
- Replaced Marrow section-number heuristics with an explicit 107-topic taxonomy,
  title assertions, canonical section order and complete-coverage tests.
- Hardened deployment so production requires an explicit `main` dispatch and
  exact full release SHA. No production deployment occurred.
- Local checks passed. Engineering run 196 and full Android/PWA run 406 passed
  at `87faccd`, including generated browser, PDF, APK and packaged contracts.
  The consolidation preview deployed; production promotion was skipped.
## 2026-09-08 — Main consolidation and explanation inventory

- PR #6 merged the verified feature lineage and explicit taxonomy into `main`.
- Canceled the first automatic main build before deployment after identifying
  that a Pages `--branch=main` preview could target the production environment.
- PR #7 made all main pushes skip Cloudflare. Main run 409 passed every build,
  browser and package gate; both Cloudflare steps were skipped.
- Added deterministic, text-free explanation triage for all 2,115 Marrow IDs and
  selected a 20-question cross-chapter Biochemistry gold sample. No source or
  learner-facing explanation was changed.


## 2026-09-08 — Marrow explanation-quality phase started

- User physically verified the newly deployed Marrow PWA, confirmed the current
  question/integration/taxonomy experience is correct, and declared that
  verification phase complete.
- User explicitly designated the existing 142 enhanced Marrow questions
  (62 Anatomy + 80 Physiology) as the gold-standard explanation reference.
- Started bounded Biochemistry quality work on
  `feature/marrow-biochem-explanation-gold-sample`.
- Added `data/marrow/explanation_biochem_gold_sample_v1.json`: the deterministic
  20-question cross-chapter sample now has takeaway, cleaned display text,
  selective emphasis and exactly three distractor rationales per question.
- Raw Marrow source bundles remain unchanged. Source ambiguity is preserved
  rather than invented, including the missing PCT lab panel and the missing
  numbered enzyme list in the vitamin-B12 combination question.
- Added a source-hash/ID/rationale contract test and wired the 20-question
  candidate through the existing Marrow renderer without changing its UI,
  FSRS footer, Practice/CBT/Review flow, source tables or navigation.
- The 142-question set remains the approved reference; the 20 Biochemistry
  questions remain candidate-human-review until visual approval.


## 2026-09-09 — Biochemistry explanation sample approved

- User physically reviewed the 20-question cross-chapter Biochemistry explanation
  sample and explicitly approved its quality: “They are good. We need that kind
  of explanation everywhere.”
- This promotes the explanation reference from 142 to **162 approved questions**
  (62 Anatomy + 80 Physiology + 20 Biochemistry).
- Full Android/PWA and Engineering Gate were green on the approved candidate.
- The remaining rollout target is **1,953 Marrow questions**, to be handled in
  deterministic chapter batches with raw source immutable and source ambiguity
  preserved rather than invented.


## 2026-09-09 — Full explanation rollout started: Biochemistry Chapter 1

- Merged the user-approved 20-question Biochemistry gold sample into `main`
  via PR #9 at merge commit `4d93f6f9`.
- Started deterministic full-bank rollout on
  `feature/marrow-explanation-rollout-biochem-ch01`.
- Added approved learner-facing augmentation for the remaining 22 questions in
  Biochemistry Chapter 1. Gold-sample Q23 already covered the chapter's final
  question, so Chapter 1 is now **23/23 enhanced**.
- Explanation inventory is now **184 enhanced / 1,931 pending**.
- Generalized the Biochemistry augmentation loader to accept future approved
  chapter batch files with collision, option/rationale, emphasis and source-ID
  checks. Raw source bundles remain unchanged.
- Added dedicated Chapter 1 rollout tests and browser coverage. Exact next content
  start after this batch: **Biochemistry Chapter 2**, skipping already-approved Q9.

## 2026-09-09 — Marrow image pipeline implementation; user-requested pause

- Updated local checkout to remote main and created `feature/marrow-image-pipeline`.
- Added PDF image audit, immutable native extraction, Ubuntu region-render fallback,
  provenance/QA registry, ID-bound inline rendering and existing zoom viewer integration.
- Initial commit `07ee53d` passed full Android/PWA CI `34311877059`; comparisons
  and microscopy viewer were inspected. Production remains unchanged.
- Expanded pilot: 18 inspected assets, 15 PASS, one SOURCE_LIMITED, two held for
  reconstruction; 16 app assets including two source-compared SVG reconstructions.
- Expanded batch registry tests pass. Pipeline ownership gate currently flags the
  read-only package checker being called once for web and once for APK; fix on resume.
- User requested a pause to preserve usage. Saved all work and resume instructions;
  expanded batch CI, physical review and full-bank classification remain unfinished.

## 2026-09-09 — Expanded Marrow image pilot build verification

- Resumed at the user's request and fixed the read-only package verifier's
  pipeline ownership classification.
- Full Android/PWA run `34328039057` passed for commit `748204b`, including
  browser rendering/zoom, web offline-cache hashes, APK asset hashes, packaged
  product contracts and artifact upload.
- Artifact `V11.7-android-pwa` ID `10094653587`; immutable preview
  `https://334bc346.nk-qbank.pages.dev`. Production promotion was skipped.
- The 18-asset audit set remains 15 PASS, one SOURCE_LIMITED and two
  REVIEW_REQUIRED. Sixteen reviewed assets are learner-facing; user/device
  approval and broader classification remain outstanding.
## 2026-09-09 — Marrow image pilot user-approved

- The user reviewed all sixteen released pilot figures in the deployed PWA and
  approved them as readable and good given the authoritative PDF sources.
- The approved pilot quality is now the minimum threshold for the wider image
  rollout; later assets may improve on it but must not regress below it.
- Authorization was given to merge the pilot, responsibly reconstruct the two
  held diagrams, and continue the image rollout in bounded QA-checked batches.
- Authentic medical/photo imagery remains source-preserved; reconstruction is
  restricted to faithful educational diagrams and annotation layers.

## 2026-09-09 — Marrow image rollout Batch 01 implemented

- Merged the user-approved image pilot through PR #12; production remained unchanged.
- Reconstructed the held notochord and glycolysis diagrams as source-faithful SVGs.
  Rendered source/production comparison found and corrected a false notochord lumen,
  a disconnected glycolysis branch and lost reversible-arrow semantics before PASS.
- Expanded to 28 approved assets serving 34 questions: Anatomy 12, Biochemistry 11,
  Physiology 11. Ten new native assets and six repeated-asset bindings passed review.
- Preserved exact pixels for two new muscle biopsy/histology assets; the question-time
  biopsy uses neutral alt text. No medical imagery was reconstructed or enhanced.
- Added independent binding QA/provenance. Rejected two wrong reuse candidates instead
  of attaching plausible but mismatched images. Added deterministic progress reporting,
  stricter local-marker SVG validation, and browser checks for reconstruction timing,
  fullscreen viewing and authentic question-time imagery.
- Source/local validation passes. Full Batch 01 Android/PWA/browser/package CI remains
  pending at this checkpoint; production promotion is forbidden.

## 2026-09-09 — Marrow image rollout Batch 01 build-verified

- Full Android/PWA run `34334231275` passed at product commit `44990c0`.
- CI released 28 assets to 34 questions; web and APK package verifiers confirmed
  exact content hashes, and the browser suite verified explanation-only timing,
  question-time biopsy placement, neutral alt text and fullscreen SVG viewing.
- Generated glycolysis-viewer and authentic-biopsy screenshots were inspected.
- Artifact `V11.7-android-pwa` ID `10097131223`; immutable preview
  `https://88a0ce10.nk-qbank.pages.dev`; alias
  `https://feature-marrow-image-rollout.nk-qbank.pages.dev`.
- Production promotion was skipped. This is build-verified, not a new physically
  accepted overall product baseline.

## 2026-09-09 — Marrow image rollout Batch 01 merged

- PR #13 merged the build-verified 28-asset / 34-question Batch 01 into `main`
  at merge commit `6d1b520`.
- Production remained unchanged. Full-bank image rollout is still active; Batch 02
  should prioritize unresolved stem-critical and multi-candidate figures.

## 2026-09-09 — Biochemistry Chapter 4 explanation refinement

- The user spot-checked roughly 10–15 questions from image Batch 01 and gave a
  green light to continue, then reprioritized work from images to explanations.
- Paused image Batch 02 before release. Its six native candidates are preserved
  as REVIEW_REQUIRED on `feature/marrow-image-rollout-batch-02-small` at
  checkpoint `6823d70`; none is learner-facing.
- Selected Biochemistry Chapter 4 because it has 11 questions and gold-sample Q5
  was already approved. Added source-preserving display augmentation for the
  remaining 10 questions, completing the chapter under the approved grammar.
- Added full chapter-ID, source-hash, distractor-key, emphasis and inventory
  checks plus browser coverage for the long classic-galactosemia explanation.
  Inventory is now 194 enhanced / 1,921 pending. Local verification passes 36
  checks; full generated-app/browser/APK CI is pending.


## 2026-09-09 — Reconcile Biochemistry Chapter 2 onto current explanation lineage

- Re-read the canonical Marrow explanation fine-tuning, bank integration,
  architecture, product and decision contracts before continuing.
- Recovered the previously authored 29-question Chapter 2 augmentation from the
  stale pre-image branch and rebased it as a bounded batch on top of the current
  Chapter 4 explanation lineage. Raw Marrow source remains unchanged.
- Corrected Chapter 2 batch metadata to the canonical source title
  `Glycolysis and gluconeogenesis` and current pre-batch reference count.
- Audited selective emphasis anchors and corrected exact-string mismatches so
  intended high-yield emphasis actually renders; no medical prose was rewritten.
- Restored generalized per-chapter rollout validation and added an executable
  requirement that every emphasis anchor exists in its display text.
- Added browser coverage for Chapter 2 Q1 while preserving existing Chapter 4,
  gold-sample, FSRS-footer and source-figure regressions.
- Regenerated the deterministic inventory through CI: **223 enhanced / 1,892
  pending**, with source hashes and review-flag counts unchanged.
- Exact next fresh content start after this verification batch: **Biochemistry
  Chapter 3 — Glycogen metabolism and glycogen storage disorders**.

## 2026-09-09 — Explanation rollout through Physiology Chapter 5

- Biochemistry explanation refinement reached Chapters 1–11 on the stacked
  immutable-source augmentation lineage. Chapter 11 exact candidate
  `efa9a0a61997929c052aac760e88363c61acef8b` passed Engineering Gate 257 and
  full Android/PWA run 529; production promotion was skipped.
- Switched the explanation-refinement workflow to Physiology. Existing approved
  Physiology pilot remains 80 questions across Chapters 1–4.
- Added `data/marrow/explanation_physio_ch05_v1.json` for Chapter 5 **Body
  Fluids**, 28/28 questions, preserving source figures/tables separately and
  adding source-faithful display text, selective emphasis and exactly three
  distractor rationales per SBA.
- Generalized the shared augmentation loader and deterministic inventory to
  discover `explanation_physio_ch*_v1.json`; added
  `tools/test_marrow_physio_explanation_rollout.py` and wired it into both
  Engineering Gate and full Android/PWA CI. Generalized the Biochemistry rollout
  global-count assertion so subject-local guarantees remain valid when another
  subject adds enhancement records.
- Chapter 5 exact verified candidate:
  `f170eb8517998cdaf4229240d2c2a273c6d98cf8`; PR #24; Engineering Gate 259
  **success**; full Android/PWA run 539 **success**.
- Real-browser regression: Physiology → Marrow → Body Fluids → Q17 verifies the
  permeant-urea / tonicity distinction and exactly three distractor rationales.
- Deterministic inventory after Chapter 5: **429 enhanced / 1,686 pending**,
  fingerprint
  `09989df1e8745f7338abf146fb4eb1337738ecaf4dafb1b69f9c76314e521ea8`.
- Verified preview:
  `https://3cce6bfb.nk-qbank.pages.dev`.
- Ownership handoff: primary agent will continue **source-image integration**;
  explanation refinement remains a separate workstream. If/when explanation
  work resumes, exact next target is Physiology Chapter 6 — **Physiology of
  Nerve**.



## 2026-09-09 — Marrow image rollout resumed through Batch 04

- Rebased image work on the verified explanation lineage through Biochemistry Chapters 1–11 and Physiology Chapter 5; explanation files were not altered.
- Released Batch 02's six source-compared candidates, then inspected two 30-binding native batches at native resolution against owning question metadata.
- Working totals: 79 approved assets, 94 released bindings and 87 released questions. Batch 03 and Batch 04 each released 27/30 bindings.
- Preserved native bytes for all medical/photo material. Rejected six false page-neighbor or reuse associations, including fructose-for-galactose, conductance-for-muscle-twitch, glial-chart-for-neuron, transamination-for-BH4 and two muscle-protein neighbor mismatches.
- Strengthened staging so new primary bindings carry independent QA status and exact page/xref/region, allowing valid assets to survive while wrong question ownership is rejected.
- Added browser coverage for two-stage MELAS imagery: one neutral question image before answering, then the authentic explanation panel after answering.
- Initial Batch 03 CI failed at inherited project-memory validation before product tests; restored the required accepted-baseline/product-commit/known-problems/next-step handoff fields. Full current candidate verification remains pending.

## 2026-09-09 — Marrow image rollout through Batch 07

- Continued the image-only workstream on top of the verified explanation lineage; explanation augmentations and immutable raw Marrow bundles were not changed.
- Visually source-compared 90 candidate bindings across Batches 05–07. Released 72 bindings and expanded learner coverage from 87 to 152 questions using 147 approved assets.
- Preserved authentic clinical photography, radiology, histology, microscopy and specimen assets byte-for-byte. Native educational diagrams were released only when labels, arrows, panels and question meaning met the approved baseline.
- Rejected 17 false page-neighbor/reuse mappings, including a tRNA-synthetase Rossmann image offered for LDH, prior-question muscle figures, Starling graphs offered for unrelated smooth-muscle questions, and action-potential figures offered for unrelated contraction questions.
- Held the native Golgi-tendon-organ sequence as REVIEW_REQUIRED because its dense labels are below the approved readability floor; it must be faithfully reconstructed rather than shipped blurry.
- Current deterministic totals: 150 registry assets (145 PASS, 2 SOURCE_LIMITED, 2 REJECTED, 1 REVIEW_REQUIRED), 192 bindings (166 released), and 152 released questions: Anatomy 58, Biochemistry 55, Physiology 39.
- Full Android/PWA CI passed Batches 05–07 (`34367383565`, `34367985338`, `34368514110`), including browser, offline hashes, APK packaging and exact packaged-image bytes. Latest immutable preview: `https://4d588745.nk-qbank.pages.dev`; artifact `V11.7-android-pwa` ID `10111037219`; production promotion skipped.


## 2026-09-09 — Home enhancement scoped and safely paused

- Chose a bounded Home-page enhancement as the best quality-to-usage task after
  the user deferred another large image phase. Created
  `feature/home-command-center-current` directly from the verified Batch 07 image
  branch; no product behavior or asset was changed.
- Audited the active Home renderer and ordered CI transform chain. The key build
  constraint is that Custom Study Modules modifies the V11.4 Today’s Focus panel
  after the whole-app visual transform, so the new Home transform must run after
  `apply_custom_study_modules_v1.py` and its test.
- Fixed implementation scope for the next session: retain every established Home
  action, add clearer action microcopy/accessibility/responsive layout, and use
  recommendation priority unfinished saved module → due FSRS review → Practice 20.
  This is presentation/action hierarchy only; Practice, CBT, Review, FSRS, sync,
  modules, content, and image pipelines remain protected.
- Stopped when the user reported about 15% usage remaining. Two
  `apply_patch` attempts failed at the Termux sandbox boundary before writing.
  No partial product edit exists. Resume with the deterministic transform and contract test, wire it
  after Custom Study Modules, add a Home browser screenshot/assertions, run local
  checks and full Android/PWA CI, then visually inspect the artifact.

## 2026-09-10 — Automation audit and Home command-center implementation

- Audited GitHub before resuming product work. The explanation lineage has green
  full builds through Physiology Chapter 8 (512 enhanced questions); Chapter 9
  has 27 authored records but its exact-head build fails because the deterministic
  inventory does not match. The Anatomy image automation safely staged six
  Chapter 9 candidates without releasing them, but also committed generated
  `tools/__pycache__` files, so that branch must not be merged wholesale.
- Implemented `apply_home_command_center_v1.py` after Custom Study Modules. The
  Home focus panel now exposes one explicit recommended action with deterministic
  priority saved module → due FSRS review → Practice 20, while preserving the
  remaining non-duplicate Continue Practice, Review Due, Practice 20 and Timed
  CBT actions plus the existing Study Sets section.
- Added a pure priority behavior check, exact fail-closed transform contract,
  idempotence/accessibility/responsive/reduced-motion assertions, protected build
  order, generated product markers and a 390×844 browser screenshot regression.
- `verify_local.py` passes 38 local checks. PDF generation, the generated browser
  screenshot, packaged APK checks and visual QA remain CI-only and pending.
- The first full run correctly failed the generated contract because the new
  card shortened the protected “Practice 20 Random Questions” label. Restored
  the exact learner-facing wording before rerunning the candidate.
- The next run reached the Home browser assertion; rendered `innerText` reflects
  CSS uppercase for the recommendation badge. Made that visual-text assertion
  case-insensitive without changing the UI or its source label.
- Exact product commit `3ec666c` passed Engineering Gate `34438517764` and full
  Android/PWA run `34438517773`, including generated JavaScript, real-browser,
  offline PWA, APK and packaged-contract checks. Inspected the generated 390 px
  Home screenshot: recommendation hierarchy, spacing, labels and mobile action
  layout are clear, with Study Sets and downstream sections intact. Immutable
  preview: `https://5a8a5212.nk-qbank.pages.dev`; artifact `10137126889`;
  production promotion skipped. Physical-device acceptance remains pending.


## 2026-09-12 — Biochemistry Ch2 Q6/Q7 canonical image coverage candidate

- Started `NKQ_BIOCHEM_COVERAGE_Q06_Q07_20260912_V3` from exact canonical SHA `e17b622b238280c127cd7c91a420dee82bdafdd9`.
- Recovered Q6 page 31/xref 1126/region `[162,110,450,326.16]` and Q7 page 31/xref 1125/region `[162,512.976,450,729.136]`. Both 600x450 native figures were source-compared; Q7 is the exact source represented by the existing PASS reconstruction and Q6 differs only by minor JPEG compression while preserving identical pathway semantics.
- Reused existing PASS asset `biochemistry-aa11f9fa6a08baea` by independent per-binding provenance; no duplicate asset was created.
- Candidate coverage: 110 raw / 109 effective / 69 released / 1 invalid / 70 resolved / 4 tracked-unreleased / 36 untracked / 31 text-cue. Subject remains INCOMPLETE.
- Next deterministic unresolved reference: `marrow__BIOCHEM_CH02_Q021:figure:1` (explanation, source pages [39], UNTRACKED_SOURCE_VISUAL). Exact-head full CI still required; no main or production promotion.

## 2026-09-12 — Biochemistry Q21 image recovery remains safely checkpointed

- Resumed CURRENT_UNFINISHED image batch `NKQ_BIOCHEM_COVERAGE_Q21_20260912` on `automation/marrow-images-biochemistry-coverage-20260912-q21`; target remains `marrow__BIOCHEM_CH02_Q021:figure:1`, explanation-only, authoritative Biochemistry ED8 page 39, composite xrefs 83/84/85, exact region `[161.491,55.671,450.509,272.328]`, with neighboring xref 86 excluded as Q22-owned.
- Recomputed the complete canonical 2,711-question source audit before mutation. Biochemistry remained 110 raw references / 109 effective / 69 released / 1 invalid-source-metadata / 70 resolved / 4 tracked-unreleased / 36 untracked / 31 text-cue review items. No completeness claim is allowed.
- The prior visual/source review remains valid for the inspected 1206×904 candidate identified by SHA-256 `07082b9d273f10881d05557827fff479dd18ed450f2ae874aa51bc460a7b03a4`; the unresolved issue is durable byte provenance, not question ownership or diagram semantics.
- Two bounded fail-closed integration attempts stopped before registry mutation: workflow `34684150752` reproduced the page/region as PNG SHA `f2a6b0691fffcbe3756d9db58d2baf28c3254f54ede9de577071b7b244bdc789`; workflow `34684256506` losslessly optimized the same current-toolchain render to SHA `8aed0451d7048ab99149fec8d3e93e9c3222a9a21f00a204ee9bbab2cbb7635a`. Neither matched the previously reviewed `07082b9d…` bytes, so neither was released.
- Per the runbook's two-attempt failure containment rule, no third same-class repair was attempted. Registry, release metadata, progress and learner-facing assets remain unchanged. Temporary one-shot integration tooling was removed.
- Safe specialist checkpoint is `e81157ca96a593975b00879fa425bd4690d3e637`; checkpoint file `data/marrow/images/recovery_checkpoints/biochem_ch02_q021_20260912.json` records both failed attempts and exact next action.
- Next image action: do not skip Q21 and do not blindly retry current encoders. Recover the exact reviewed` 07082b9d…` bytes from durable historical evidence if possible; otherwise choose one pinned deterministic encoding and perform fresh full-page/exact-region/native/phone/expanded visual QA before adopting a replacement production hash. Then integrate non-destructively, regenerate progress/coverage/release, run full image/browser/PWA/APK/package verification, and reconcile into canonical before releasing the image lane. Production remains untouched.

## 2026-09-12 — Canonical reconstruction and Continue Practice candidate

- Reconstructed the prior-day GitHub state before editing: `feature/marrow-canonical-full-current` is the sole integration trunk; the complete Marrow corpus is 2,711/134; the structured-table fix and Biochemistry Q6/Q7 images are canonical and green; Anatomy Ch6 Q1–Q7 still needs inventory/browser/full promotion. Historical stacked branches remain stable-ID evidence only.
- Created `fix/continue-practice-session-resume-20260912` from canonical, then rebased it after canonical advanced through the Q21 evidence-recovery checkpoint `a75f59c`. All newer Q21 byte-provenance findings were preserved. Main/production was not changed or promoted.
- Implemented explicit Pause/Submit controls and durable regular-Practice continuation through existing `activeSession`/test persistence: original ordered IDs and topic context survive Pause; answered correct/wrong questions are excluded; skipped/unseen remain; a completed topic advances to the next canonical topic. Wrong/Bookmarks, FSRS, Review, CBT and Custom Study Modules remain separate.
- Removed the legacy Practice mutation observer that hid a visible Submit control. Added deterministic 20→16 behavior coverage plus generated-PWA 320/390/768 px control/overlap checks and protected build/product contracts.
- Corrected local verification discovery so donor `*_core.py` and browser helper implementations are not executed as owner entrypoints. `verify_local.py` passes 41 local checks.
- Product commit `a717563` passed exact-head Engineering Gate `34684693663` and full Android/PWA/browser/APK/package/reproducibility run `34684715131`. Continue Practice browser verification passed at 320/390/768 px with exactly 16 remaining; generated screenshots were inspected and show clear, separated Pause/Submit and Previous/Next rows. Preview: `https://26c21c13.nk-qbank.pages.dev`; APK/PWA artifact `10294634822`; screenshot artifact `10294714739`; production promotion skipped. Canonical reconciliation and physical-device acceptance remain pending.

## 2026-09-12 — Biochemistry Q21 coverage recovery R2
- Canonical base: `d84a8093468c278a19e81e917bcc66da91f33574`; branch `automation/marrow-images-biochemistry-coverage-20260912-q21-r2`.
- Fresh visual QA run 34686576057 / artifact 10295084510 adopted deterministic raw 300-DPI region render SHA `f2a6b0691fffcbe3756d9db58d2baf28c3254f54ede9de577071b7b244bdc789` after the earlier non-reproducible optimized encoding was retired.
- Integrated `marrow__BIOCHEM_CH02_Q021:figure:1` explanation-only from page 39, xrefs 83/84/85; xref 86 excluded as Q22-owned. No medical/diagram detail was generated or altered.
- Coverage after release: 70 released, 4 tracked-unreleased, 35 untracked, 1 invalid metadata, 31 text-cue review items; subject incomplete.
- Next deterministic reference: `marrow__BIOCHEM_CH02_Q026:figure:1 (explanation, source pages [41], UNTRACKED_SOURCE_VISUAL)`.
- Production promotion prohibited; exact-head product CI still required before canonical reconciliation.


## 2026-09-12 — Biochemistry Q21 image recovery fully verified and reconciled

- Resumed the unfinished Ch2 Q21 explanation figure from the live canonical base `d84a8093468c278a19e81e917bcc66da91f33574` on `automation/marrow-images-biochemistry-coverage-20260912-q21-r2`.
- Fresh source comparison used authoritative Biochemistry ED8 page 39, composite xrefs 83/84/85, exact region `[161.491,55.671,450.509,272.328]`; neighboring xref 86 is Q22-owned and excluded. Full-page, exact-region, 1206x904 native, 390px phone and 768px expanded views were inspected in workflow **34686576057**, artifact **10295084510**.
- Adopted the deterministic raw 300-DPI source render SHA-256 `f2a6b0691fffcbe3756d9db58d2baf28c3254f54ede9de577071b7b244bdc789`; no reconstruction, generation, inpainting, or medical/diagram-detail alteration was used.
- Registry/release integration commit: `d7a1fc6fead85beb9354965b6621d6756cc30580`; exact-head CI handoff: `88a068182b76a0ab4730c90b93b35f30cb31ca2a`. Engineering Gate **34686820682** passed. Full Android/PWA/browser/image-comparison/APK/package/reproducibility/preview run **34686821723** passed. Production promotion was skipped.
- Post-release Biochemistry coverage: **110 raw / 109 effective / 70 released / 1 invalid source metadata / 71 resolved / 4 tracked-unreleased / 35 untracked / 31 text-cue review items**. Subject remains **INCOMPLETE**.
- The verified handoff was fast-forwarded into `feature/marrow-canonical-full-current` without a registry/progress conflict. Image writer lane released.
- Next deterministic source reference: `marrow__BIOCHEM_CH02_Q026:figure:1`, explanation, source page 41, two native candidates. Do not skip it for an easier later reference.

## 2026-09-12 — Biochemistry Q26 coverage recovery
- Canonical base: `72fa0b6a921015c2e35addaccf06c1949d938f35`; branch `automation/marrow-images-biochemistry-coverage-20260912-q26`.
- Direct QA of hash-verified ED8 page 41 established xref 92 as the Q26 explanation-owned glycolysis/gluconeogenesis figure; xref 91 is the separate neighboring pyruvate-carboxylase figure above the Q26 solution and was excluded.
- Released exact native 960x540 JPEG bytes SHA `22651a6eb0d53c783ebdaa8d967948ed3a88a2ef96669ed84c6788e18bf8645c`; no crop/reconstruction/generation/inpainting/sharpening.
- Coverage after release: 71 released, 4 tracked-unreleased, 34 untracked, 1 invalid metadata, 31 text-cue review items; subject incomplete.
- Next deterministic reference: `marrow__BIOCHEM_CH04_Q011:figure:1 (explanation, source pages [69], UNRELEASED_TRACKED)`.
- Production promotion prohibited; exact-head product CI still required before canonical reconciliation.


## 2026-09-12 — Biochemistry Q26 exact-head verification
- Q26 integration commit `36a0d000ee5268dd8fd1ca28f022cb960f503401`; exact certified product handoff `fa79b6cf4b0d8f3a81147886b8785229533aee67`.
- Engineering Gate **34692045844** passed; full Android/PWA/browser/image-comparison/APK/package/reproducibility/preview run **34692046932** passed; production promotion skipped.
- Post-release coverage remains 110 raw / 109 effective / 71 released / 1 invalid metadata / 72 resolved / 4 tracked-unreleased / 34 untracked / 31 text-cue; Biochemistry remains incomplete.
- Next deterministic reference is `marrow__BIOCHEM_CH04_Q011:figure:1` on source page 69; tracked asset PASS but binding REJECTED, so the next run must resolve that source-order item rather than skip it.

## 2026-09-12 — Biochemistry Ch4 Q11 fail-closed source-review checkpoint
- Canonical base at batch start: `36c9e1a92a3925c17f6914c2a6ffebf73948ba14`; specialist branch `automation/marrow-images-biochemistry-coverage-20260912-q11`; durable checkpoint `a3fa300a054393fd7f217580e634f481c0a7b649`.
- Fresh audit/coverage confirmed Q11 as the first deterministic Biochemistry backlog item: 110 raw / 109 effective / 71 released / 1 invalid metadata / 72 resolved / 4 tracked-unreleased / 34 untracked / 31 text-cue.
- Hash-verified ED8 source review: recorded page 69 xref 1146 is fructose metabolism, SHA `bb781d8346ed1c3677ac8faf3a5a54501d09f583509a91d1aa0d7ecf9d1198d4`; the Q11 explanation visually points to the galactose flowchart below, and page 70 xref 162 is the correct native 600x451 galactose-metabolism figure, SHA `e302242457457cdcabcca8ced492809b2f1947c049b719ff49a0be6bd6a222f6`. Historical rejected Q11/fructose binding must be preserved.
- Installer run `34694510806` failed before mutation because PDF text extraction garbled `galactose` on page 69. One bounded retry removed only that brittle assertion while retaining page/xref/region/hash/ownership gates; run `34694608472` then failed before mutation because text extraction also garbled the page-70 title. Two-attempt containment triggered; no third same-class attempt was made.
- Registry, progress, coverage and learner-facing assets remained unchanged. Temporary installer/workflow helpers were removed from the specialist branch and a durable JSON checkpoint was committed.
- Next run must resume Q11 from live canonical, trust rendered-page/native-xref/hash evidence rather than corrupted embedded text, recompute source coverage, and stop or mark REVIEW_REQUIRED if ownership cannot be proven without inference. Production untouched.

## 2026-09-12 — Biochemistry lane released; manual Physiology image Batch 01 verified and reconciled

- Re-resolved the sole integration trunk at `4f716c3a8eb2c6bc8030bb638a766580f5ddeca3`, inspected live Git/CI/writer ownership and shared fingerprints, and created `automation/marrow-images-physiology-manual-20260912-b01` from that exact SHA. Canonical registry was `7fad0b03f61d6d6faa2bcb1738fbd40be13e1c5084af04072594cf2eeb24d36c`; progress was `cf926fcffad1c1b0045e9d2f4398691c58d859105086cfd20f3052ed7617a61e`.
- Closed Biochemistry fail-closed: no live writer and no verified Q11 learner-facing result existed to reconcile. Specialist branch `automation/marrow-images-biochemistry-coverage-20260912-q11` and checkpoint `a3fa300a054393fd7f217580e634f481c0a7b649` retain provenance; Q11 remains `REVIEW_REQUIRED`, shared image state was not mutated, automated Biochemistry remains paused, and no later Biochemistry reference was started.
- Audited the complete canonical corpus and processed the first six deterministic Physiology references in order: `marrow__PHYS_CH01_Q009:figure:1`, `marrow__PHYS_CH01_Q018:figure:1`, `marrow__PHYS_CH01_Q021:figure:1`, `marrow__PHYS_CH01_Q021:figure:2`, `marrow__PHYS_CH02_Q020:figure:1`, and `marrow__PHYS_CH03_Q005:figure:2`.
- Authoritative rendered-page/native inspection in one-shot source-review workflow `34698354509` established that the first four references are table-only source-metadata false positives already represented as structured text; all four are explicitly adjudicated `SOURCE_METADATA_INVALID` without changing raw records. Q20 received PASS question-time asset/binding `physiology-f675135b3bc1c381`, a precise 300-DPI page-25 region `[161.52,55.775,450.48,272.225]` compositing native xrefs 54–57, 1204x903 PNG SHA `f675135b3bc1c3817fe0523dbef4f4d64d1c6e5463ab4358e19515d7eda1e8f9`. Q5 figure 2 received an independent PASS explanation-time binding to existing asset `physiology-95389f30f8277be3`, page 44 xref 100; neighboring xref 101 was excluded as Q7-owned. No generation, inpainting, retouching, or invented medical detail was used.
- Local registry/progress/coverage regeneration checks, source comparison, stable-ID ownership, source-visual/product/build contracts, all 42 applicable local checks, and Continue Practice unit regression passed. Product commit `719e2aa0cfbacb829781e9a7953af4717a6a6f5a` passed bridge `34699011297`, Engineering Gate `34699015727`, and full Android/PWA/browser/image-comparison/APK/package/reproducibility/preview run `34699016754`. Emitted Q20 fullscreen, Q5 post-answer, and source/production comparison images were inspected and passed. Screenshot artifact `10300255269`; APK/PWA artifact `10300085581`; preview `https://72286d5a.nk-qbank.pages.dev`; production promotion skipped.
- Immediately before reconciliation, canonical still resolved to `4f716c3a8eb2c6bc8030bb638a766580f5ddeca3` and its shared registry/progress fingerprints were unchanged. Verified commit `719e2aa0cfbacb829781e9a7953af4717a6a6f5a` was then fast-forwarded into `feature/marrow-canonical-full-current`; no registry conflict was chosen or overwritten. Working branch/base provenance is retained and the image writer is released.
- Post-batch Physiology coverage: **294 raw / 290 effective / 44 released / 4 invalid metadata / 48 resolved / 21 tracked-unreleased / 225 untracked / 28 text-cue review items**. Subject remains **INCOMPLETE**. Exact next source reference is `marrow__PHYS_CH03_Q007:figure:1`, explanation, source page 44, two native candidates, `UNTRACKED_SOURCE_VISUAL`; no second batch has begun.

## 2026-09-13 — Marrow learner-content sanitizer completed

- Investigated memory handoff `0efdd434` and substantive checkpoint `a3f0e3da`; neither was canonical or fully verified. Transplanted only the stable sanitizer scope onto sole canonical base `58bb99d5c1fc96a98b4f922a963dba16105487d1` on `fix/marrow-content-sanitizer-canonical-20260913`.
- Preserved raw ED8 source. Added conservative whole-value JSON/structured-text sanitation before and after Marrow injection across stems, options, option rationales, correct-answer text, explanations, takeaways and structured-explanation text/blocks; tables, figures and medical notation remain structured/unchanged. Full-corpus regression passed 2,711 questions and 27,898 learner-facing fields.
- The previous browser failure was caused by hidden topic-numbering coupling, not bad source taxonomy. Topic numbering is now an explicit protected workflow stage. Added a real 390x844 Physiology Ch5/Ch7 learner regression covering questions, options, post-answer support, tuned explanation and three distractor rationales.
- Exact candidate `45f6539fff535fadc6aaa6970894f9ff123422fa` passed local verification (43 checks), Engineering Gate `34738522874`, and full Android/PWA/browser/image/APK/package/reproducibility run `34738530102`. Preview `https://8d6d9366.nk-qbank.pages.dev`; production promotion skipped.
- Image audit conclusion: Batch 02 materialized on side branch (`aedfe316`) but latest targeted gate `34704088880` failed canonical wiring at `7505a7c`; it was never verified/reconciled. Canonical retains Batch 01 coverage and next reference `marrow__PHYS_CH03_Q007:figure:1`.

## 2026-09-13 — User-visible Physiology OCR/code debris corrected

- User review disproved the earlier sanitizer completion claim: the generated Ch7 screenshot itself still showed source-OCR debris such as `Perimysium Vo 2"` and `Epimysium ” x`. The former regression searched only serialized-JSON markers and therefore false-passed.
- Added a separate stable-ID display-override layer for all 28 Body Fluids (Ch5) and all 35 Muscle Physiology I (Ch7) questions. It replaces 63 learner stems, 252 option labels and displayed correct-answer text with reviewed clean text after fingerprinting the exact immutable source fields; raw ED8 bundles, correct-option indexes, explanations, images and product behavior remain unchanged.
- Strengthened browser QA to compare every one of the 315 changed learner-visible values through actual `practiceOne` rendering, then verify answer-time tuned explanations/rationales at Ch5 Q1 and Ch7 Q1, Q2 and Q35. Commit `55d7ac8a89c2bbf6a01db5d305b8c975c344c1f3`; Engineering `34740460617` passed; full Android/PWA/browser/APK/package run `34740465004` passed; preview `https://c4744474.nk-qbank.pages.dev`; production skipped.
- This closes the two reported Physiology chapters. It is not evidence that unreviewed chapters are free of OCR debris; continue the same source-fingerprinted override workflow rather than broad regex guessing.


## 2026-09-13 — Physiology Ch11 Q1–Q6 explanation batch acquired

- `FULLY_VERIFIED_HISTORY`: Anatomy Ch6 Q1–Q7 certified checkpoint `58bb99d5c1fc96a98b4f922a963dba16105487d1` is already an ancestor of canonical; stale PR #52 is historical and non-blocking.
- `CURRENT_UNVERIFIED`: Physiology Ch11 Q1–Q6 on `feature/marrow-explanation-physiology-ch11-q001-q006-20260913`, canonical base `4f943af34bb4bd49f644f2655e23459fc1534031`.
- Workload **16.0**: six base points; source figures Q1/Q2/Q5; OCR/garbling Q1/Q2/Q3/Q5/Q6; Q6 resolved reconstruction.
- Raw Physiology source SHA remains `f3cd6b9dccb2092743fa86de4b0bef682d61c83762e9f00fa3b04d0a355d89d6`; canonical corpus remains 1,014 Physiology / 2,711 global.
- Static validation passed after deterministic inventory regeneration: **594 enhanced / 2,117 pending**, fingerprint `f860fc38da57af2d20be05efa33a5594b08425008a2cbcb2f3dff0bfdd27b974`.
- Next action: add stable-ID browser regression, open/reconcile PR, and require exact-head Engineering + full Android/PWA/APK/package/reproducibility/preview success before `FULLY_VERIFIED`. Production promotion prohibited.

## 2026-09-14 — FSRS lifecycle and shared question-presentation hardening

- Audited the 2,686-question PrepLadder corpus and found eight records with extraction-owned matching/table fragments mixed into answer choices plus four records without a reliable answer contract.
- Added one runtime presentation normalizer and semantic matching/list renderer shared by Practice, CBT, and Review. It preserves immutable source data, reduces repaired questions to coherent A–D/A–E choices, and fails the four incomplete records closed.
- Correct-only attempts now enter FSRS. Pause commits pending answered work but leaves untouched IDs unseen; explicit final submission marks every remaining unanswered session ID skipped.
- Added deterministic transform/helper/full-corpus tests, generated-browser presentation coverage, and an end-to-end answer→Pause→FSRS / Submit→skipped regression on the actual Continue Practice path.
- Local checks pass; full Linux generated-app/browser/APK/package verification and physical-device review remain required. No production promotion was attempted.

## 2026-09-15 — PrepLadder visual quality pipeline implemented

- Kept stable question IDs/text ownership and replaced native-raster tight crop plus second background-color crop/resample with complete native frames. Opaque JPEG streams remain byte-identical; other rasters use a proportional lossless PNG safety canvas; graph/plot candidates use padded 288-DPI PDF regions.
- Added a complete generated inventory with PDF page/xref/coordinates, method, dimensions, hashes, question owner and risk flags. The audit-only quality stage checks hashes, size, aspect, meaningful/text boundary contact, neighboring questions and answer-revealing text, then emits high-risk-first source/production comparison sheets in batches of eight. Manual review remains explicitly pending.
- Added phone/tablet graph/table/clinical/diagram/multi-panel browser checks with fullscreen zoom, PWA offline precaching for every PrepLadder visual, APK inventory/PNG+JPEG checks, source-level regression contracts and CI artifact upload.
- Targeted presentation/FSRS/pipeline tests passed. Full local verification initially exposed two browser scripts missing from the Termux CI-only list and an overlong STATE handoff; both were corrected. Linux PDF regeneration, automated audit results, bounded sheet review, browser/APK/package CI and physical-device acceptance remain required; production was not promoted.

## 2026-09-15 — PrepLadder Linux generation cache failure isolated

- Candidate `6e4a1e989da34ba467f8340fa380b629ec891977` passed Engineering run `34994123213`, but full run `34994123200` stopped during source-visual generation before audit/browser/APK work: a failed native extraction had cached `None`, and a repeated xref attempted `dict(None)`.
- The narrow correction caches only successful native metadata and leaves failed native occurrences on the existing placement-specific PDF-region fallback. It does not change mappings, question IDs, crop policy, risk gates, structured-question behavior, or accepted Practice/FSRS flows. A source regression contract and all 46 available local checks pass; exact-head Linux verification remains required.


## 2026-09-16 — Shared scientific-notation presentation boundary

- Traced the defect to escaped plain-text rendering across all three session surfaces and a second bypass in enhanced Marrow explanations. Added one late, escape-first `nkScientificMarkup` boundary shared by Practice, timed CBT, Review, takeaways, PrepLadder explanations/tables, Marrow native structured text/tables and enhanced explanation/distractor text. Raw PrepLadder and Marrow records remain unchanged.
- The formatter emits semantic subscript/superscript markup for explicit powers, bounded biochemical/physiological formulae, blood gases, HbA1c, Greek receptor suffixes and ionic charges. It repairs only deterministic OCR losses such as Mg²■, Na■, pCO■ and HCO■■; ambiguous symbols remain visible. HTML-injection escaping remains a regression contract.
- Corpus audit: 424 PrepLadder and 695 Marrow learner fields exercise scientific markup. Remaining ambiguous surface loss is limited to seven PrepLadder records (5-10, 5-14, 14-9, physiology-9-18, physiology-20-7, physiology-23-11, physiology-26-20) and two Marrow stems (marrow__BIOCHEM_CH14_Q013, marrow__BIOCHEM_CH17_Q008). Another 55 PrepLadder and one Marrow explanation records contain residual placeholder glyphs and need source-backed per-record review rather than a global guess.
- Added generated-browser coverage for caret exponents in stems, ionic notation in choices/explanations and pCO₂/HCO₃⁻ display. All 46 available Termux checks pass. Full Linux generated-app/browser/APK/package verification and physical review remain pending; production was not promoted.

## 2026-09-17 — P0 fidelity campaign Phases 0–2

- Fetched and fast-forwarded canonical branch to required starting commit `758c0be2346d1b1459d699b1e4b40e9f90162cf3`; read all 418 campaign lines before repair. Phases 0 and 1 completed and reported. Starting Engineering run `35187611316` passed; full run `35187611321` failed at the native-explanation browser selector.
- Reproduced `physiology-9-6`, source page 253: all source rows exist; unpunctuated fibre value B was parsed as a repeated b label, dropping the fourth value and property. Options and correctOption=1 were unchanged.
- Phase 2 commit `212f632afe636304845b8cdb8b9ee06b0bc57721` adds paired structural integrity, duplicate-content validation, bounded unequal-source fingerprints, exact nerve regressions and canonical browser checks. Focused tests pass: 8 repaired option arrays, 18 invalid records, 48 semantic tables. Fourteen newly unavailable structures require Phase 3 source review, not guesses.
- Run `35198486810` passed the new nerve check, existing matching, ion, row-selection, combination and scientific-choice checks, then failed at obsolete `.feedback-body`. Correct native wrapper is the question-scoped `.nk-gold-explanation`; verifier correction retains semantic notation assertions and captures the native explanation screenshot.
- Phase 2 remains open pending new browser CI. User authorized campaign commits/pushes and requested GitHub browser verification without local installations. No production promotion, Phase 3 audit or acceptance claim.

## 2026-09-17 — PrepLadder Biochemistry 4-3 source-backed stem repair (local, uncommitted)

- Prior read-only investigation proved packaged `Biochemistry_QBank_Source.pdf` (SHA-256 `b500494d…a865ec`) page 82 question 3 stem `Which of the following tissues is unable to transport glucose independently of insulin?` and page 83 options A Hepatocytes / B Cardiac muscle / C RBC / D Neurons; canonical `4-3` instead carried the preceding question's fragment `GLUT3 c) Erythrocytes\n4.GLUT4 d) Skeletal Muscle`. Artifact `pwa.zip` from full run `35214461049` (SHA `7eed91c`) confirmed the record unchanged and normalizer `valid:true table:null`.
- Added `nkQuestionStemOverride` plus presentation-owned `stem` in `tools/question_presentation_core.js`: stable-ID + exact raw (1923549704) and hygiene-normalized (464611166) fingerprints; mismatch fails closed, wrong-ID returns null, and canonical data is never mutated. Table overrides were not abused for a stem-only defect.
- Added corpus regression in `tools/test_question_presentation_v1.py` covering raw and hygiene startup, idempotent repeated rendering, unchanged canonical options/order/answer (B/Cardiac muscle, `correctOption=2`), absent fragment, no table, fingerprint mismatch rejection and wrong-ID negative.
- Added a narrow generated-Practice browser regression in `tools/verify_question_presentation_browser.py` for exact prompt, four clickable canonical choices and canonical answer 2. Local Playwright is absent, so it was not executed locally.
- Evidence: focused test and all 46 `python3 tools/verify_local.py` checks pass (8 option normalizations, 8 invalid, 58 semantic tables). CI latest verified `7eed91c` rechecked live; the repair awaits Linux browser/build verification and user review. Phase 3 remains OPEN. No commits/pushes made; production untouched.

## 2026-09-17 — User-directed Biochemistry 5-10 dark-block diagnosis and narrow repair

- User explicitly authorized confirming remaining dark blocks and moving next steps; this is one exact-question repair, not completion of Phase 3 or Phase 4. Prior read-only session `ses_f506f49bdffe0yHbYCqcf4eXW1` established the deployed `77206c4` defect. Reconfirmed the full local canonical record: PrepLadder Biochemistry `5-10`, glycogen structure, source pages 101–101, A `1,2` / B `2,3` / C `1,2,3` / D `1,3`, `correctOption=3`. Raw and hygiene-normalized stem retain U+25A0 in `Glucose residues are connected by ■-1,4 linkage`, including after scientific markup.
- Re-extracted actual bundled PDF pages 101 and 117 with existing PDF.js in text-only Node mode (in-memory compatibility shims; no installations or source changes). Page 101 identifies Question 10 and the same four choices; PDF.js exposes the damaged glyph as `n`, whereas the canonical extraction contains `■`. Page 117 explicitly labels `Solution for Question 10` and states `Short chains of glucose residues are linked by α-1,4 glycosidic bonds (Statement 2)`. Direct PDF viewing is unsupported locally; this was text evidence, not visual/browser verification.
- Extended only `nkQuestionStemOverride` in `tools/question_presentation_core.js`: stable ID `5-10` plus exact fingerprint `236525982` (identical for raw and hygiene source) replaces the one confirmed square with α in presentation-owned stem. Generic scientific normalization is unchanged. No source-numbering additions, other candidates, canonical records/options/order/answer/pages, source PDFs, history, FSRS or persistence edits.
- Added actual-corpus raw/hygiene startup, exact full prompt/single-character replacement, idempotence, canonical immutability, answer C/3, no target square, source mismatch fail-closed, wrong-ID rejection and generic unknown-block preservation tests. Added generated Practice regression for exact stable ID, unchanged canonical source/pages, four enabled ordered choices, restored visible linkage/no square, answer C submission/feedback and unchanged post-answer prompt.
- Focused `python3 tools/test_question_presentation_v1.py` and all 46 `python3 tools/verify_local.py` checks pass (8 option normalizations, 8 invalid, 58 semantic tables). `python3 tools/verify_project_memory.py` and `git diff --check` pass. New browser regression was NOT executed: local browser/Playwright absent; no browser or container installation attempted.
- Live GitHub reconfirmed latest verified checkpoint `77206c41fb3a85fdac44f05efdcd89bbd33f1cf2`: Engineering `35220737574` and full `35220737666` both succeeded; the first network query timed out, retry succeeded. That checkpoint covers prior 4-3 work, not this uncommitted 5-10 repair. Next: exact-candidate Linux generated-browser/build/package verification and user review when authorized; Phase 3 remains OPEN and the broad scientific forensic inventory remains pending. No commits/pushes or production promotion; preserved untracked `.project-memory/STATE.md.orig`.

## 2026-09-19 — Resume P0 campaign; reconcile stale STATE; Phase 3 triage at f5daabe

- Resumed on `feature/marrow-canonical-full-current` at `f5daabe` (clean except untracked `.project-memory/STATE.md.orig`). Live GitHub recheck: Engineering `35228932515` and full `35228932475` both succeeded for `f5daabe`, so the prior STATE text claiming 5-10 was uncommitted/unverified was stale; STATE updated to the verified checkpoint.
- Local verification: `tools/test_question_presentation_v1.py` passes (4-3/5-10 stem OK, 8 repaired, 8 invalid, 58 semantic tables); `tools/verify_local.py` passes 46/46; `tools/verify_project_memory.py` passes; `git diff --check` passes.
- Re-ran `python3 tools/audit_question_structure.py --output build/question-fidelity` at `f5daabe`: PrepLadder 444 candidates (36 complete-generic, 22 source-backed, 272 false-positive, 114 incomplete-unsafe, 8 fail-closed); Marrow 273 candidates (173 false-positive, 100 incomplete-unsafe, 0 fail-closed). Source-review-required 219, unsafe-still-answerable 206, demonstrated rendered-cell defects still answerable 0.
- Narrowed true match-family residuals: PrepLadder `anatomy-9-1`, `anatomy-14-5`, `anatomy-40-10`, `anatomy-47-2` (fail-closed image-dependent) + combination-type `7-53`; Marrow 6 image-owned marked-structure matchings plus row-selection/figure-point cases. Bulk of incomplete-unsafe is combination/row-selection/enumerated adjudication, not proven parser loss.
- Next: adjudicate fail-closed/image-owned vs combination false-positives, then Phase 4 scientific-notation forensic audit per campaign. No commits/pushes in this resume session; production untouched.

## 2026-09-19 — Phase 3 residuals adjudicated (no product change)

- Wrote `.project-memory/PHASE3_STRUCTURE_ADJUDICATION_2026-09-19.md` at `f5daabe`: fail-closed 8 all correctly answering-disabled (4 known intentional + 4 image/source-dependent); true match-family residuals are image-owned or combination-type; bulk incomplete-unsafe is combination/row-selection/enumeration adjudication, not proven parser loss; 4-3/5-10 unresolved flags are an audit artifact (pre-override stem recorded), both build-verified.
- No new demonstrated failure class; no product/test/browser edits; no commits/pushes in this step. Local 46/46 pass; memory verify pass; audit --check deterministic pass. Production untouched. Next per campaign: Phase 4 scientific-notation forensic audit.

## 2026-09-19 — P0 memory pushed; Phase 4 forensic inventory complete (read-only)

- Committed and pushed `ee5d0dc` (STATE reconciliation at f5daabe + Phase 3 adjudication). No product code in that commit.
- Phase 4 forensic (no repairs): raw PrepLadder 117 with ■ / Marrow 2; post-normalization 60 questions with ■ (stem 8, option 3, explanation 56, structured 1); � 0. Category A: 5-10 (override-verified), 5-14 option B (explanation corroborates α-1,4, needs p102 source confirm), 4-12 explanation (same family). Category B ambiguous (no guessing): 14-9, physiology-9-18/20-7/23-11/26-20, Marrow CH14_Q013/CH17_Q008, F0/F1 + fragment classes. Wrote `.project-memory/PHASE4_NOTATION_FORENSIC_2026-09-19.md`. Local 46/46 + memory verify pass. Next: Phase 5 per-record source-backed repair starting with 5-14 p102 when authorized.

## 2026-09-19 — Phase 5 first repair: Biochemistry 5-14 option override (local, CI pending)

- Source evidence: bundled PDF p102 Q14 option B carries `■-1,4` in the authoritative text layer; p123 solution states `Glycogen phosphorylase cleaves α-1,4 linkages (Option B)`; the record's own explanation corroborates. α is source-confirmed, not guessed.
- Added `nkQuestionOptionOverride` in `tools/question_presentation_core.js` (stable-ID + raw/post-repair fingerprints `1528761351`/`2762270306`; mismatch fails closed without mutation; in-memory display copy only, stored source unchanged; idempotent via post-repair fingerprint + presentation cache). Wired into `nkQuestionPresentationFor` alongside the stem override.
- Added `BIOCHEM_5_14_OPTION_OK` unit regression (raw/hygiene startup, exact α, answer 4, letters/order unchanged, stored `■` intact, 10 mismatch mutations fail closed unmutated, wrong-ID null) and a generated-Practice browser regression (fixed choices, no ■, answer D, screenshot). Corpus counts unchanged (8 repaired, 8 invalid, 58 semantic tables); local 46/46 pass.
- Caution handled: an early Python-side fingerprint (`939228177`) mismatched JS serialization (Python uses `', '`/`': '` separators); recomputed JS-side before hardcoding.
- Next: commit/push, watch Engineering + full CI, then user preview review. Remaining Phase 5 queue unchanged (4-12 + ambiguous set need per-record source work).

## 2026-09-19 — 5-14 repair build/browser-verified at f19a866

- First 5-14 candidate `5c99208` passed Engineering but failed the full run on the new browser assertion (`post-answer presentation changed`): submitted options render as `div`, not `button`, so the tag-specific selector found zero nodes. Fixed in `f19a866` with tag-agnostic `.option-list .option` / `.option-text` checks mirroring the 4-3/5-10 pattern. No product logic changed.
- Exact-head Engineering `35429941297` + full `35429941288` both succeeded, including `BIOCHEM_5_14_OPTION_OK` and `BIOCHEM_5_14_BROWSER_OK exact_alpha=true no_square=true choices=4 canonical_answer=4`. STATE checkpoint advanced to `f19a866`. Production untouched; user preview review pending. Next per campaign: per-record Phase 5 repairs from authoritative pages only.

## 2026-09-19 — Phase 5 second repair: Biochemistry 4-12 explanation verified at bf1be33

- Source evidence (pypdf text layer): PDF p101 Q10 stem carries ■-1,4 while p117 solution states "Short chains of glucose residues are linked by α-1,4 glycosidic bonds (Statement 2)"; PDF p102 Q14 option B carries ■-1,4 while p123 solution states "Glycogen phosphorylase cleaves α-1,4 linkages (Option B)". Both 4-12 explanation embeds are the same glycogen family, so α is source-confirmed, not guessed.
- Added `nkQuestionExplanationOverride` in `tools/question_presentation_core.js` (stable-ID + 7-field explanation fingerprints raw `2733095777` / repaired `1814125949`; mismatch fails closed; in-memory display copy only via `replaceAll('■-1,4','α-1,4')`; stored source unchanged) and wired it into `nkQuestionPresentationFor` alongside stem/option overrides.
- Added `BIOCHEM_4_12_EXPLANATION_OK` unit regression (raw/hygiene startup, exact 2× α, answer 3, options/order unchanged, stored ■ intact, 10 mismatch mutations fail closed unmutated, wrong-ID null). Corpus counts unchanged (8 repaired, 8 invalid, 58 semantic tables); local 46/46 pass.
- First candidate `64ce88f` passed Engineering but failed the full run: the new browser check asserted repaired TEXT inside Practice feedback, but the built app renders Biochemistry explanations from source-PDF solution images (`repair_source_solution_renderer`), so no explanation text is learner-visible there. Fixed in `bf1be33`: browser check now asserts the PDF-image surface intact, no ■ on the Practice surface, and the live display copy repaired (serves Review/takeaway surfaces) via `__presentationQuestion` probe.
- Exact-head Engineering `35451848708` + full `35451848704` both succeeded, including `BIOCHEM_4_12_BROWSER_OK exact_alpha=true no_square=true choices=4 canonical_answer=3`. STATE checkpoint advanced to `bf1be33`. Production untouched; user preview review pending.
- Known follow-up (not Phase 5 scope): 4-12's explanation tail embeds the full next-chapter glycogen dump (Q1-17 + answer table); notation fixed, content-trim needs source review. Next per campaign: per-record Phase 5 repairs from authoritative pages only (ambiguous set).

## 2026-09-19 — Phase 5 ambiguous queue adjudicated (no product change)

- Resumed at `4c00bd9` (product code identical to verified `bf1be33`; tree clean). Re-checked the full remaining Phase 5 queue per record against authoritative source text layers (pypdf; installed pure-python `fonttools` for Marrow CFF/Symbol fonts — environment only, untracked).
- Deterministic sweep first: corpus-wide scan for further `■-1,4` / `■-1,6` family instances found only the four already-repaired display sites (stored strings intentionally unchanged). Deterministic set is empty.
- All 7 Category-B candidates stay flagged with fresh evidence: 14-9 solution p412 carries identical ■; 9-18 solution p291 carries identical blocks (first ■ already covered by safe generic Na+ rule); 20-7 solution never renders the V symbol; 23-11 solution writes bare UV/P yet keeps bare ■; 26-20 solution p766 keeps ■ (value arithmetically 1/3 but form unknown + diagram-owned, so not reconstructed); Marrow CH14_Q013 text layer garbled with `/uni25A0` leak even with fonttools (Δ9 inferred-only, forbidden); CH17_Q008 text layers unusable.
- Wrote `.project-memory/PHASE5_AMBIGUOUS_ADJUDICATION_2026-09-19.md`; updated STATE item 6. No core/test/data edits; no commits in this step yet. Production untouched. Next: commit handoff, then Phase 6 cross-surface learner regression per campaign.

## 2026-09-20 — Canonical image-automation readiness handoff

- User clarified ownership: image integration belongs to automations, not the primary agent. The P0 campaign's temporary image priority lock is lifted only for that automation lane; remaining fidelity work and source-quality gates remain open.
- Audited canonical `feature/marrow-canonical-full-current` at `356cce4`, matching remote. Exact-head Engineering `35453226391` and full Android/PWA/browser/APK/package run `35453226292` succeeded; production was not promoted. Local 46 checks passed. Image registry validation, progress `--check`, and coverage `--check` passed without modifying image state.
- Created `.project-memory/IMAGE_AUTOMATION_READY_2026-09-20.md` with the live-base, ownership, first Biochemistry reference, rendered-page review, coverage and reconciliation contract. Corrected stale image ownership/priority instructions and scientific-notation CI status. No image assets, bindings, source data or product code were changed. New handoff commit must receive its own exact-head CI before automations treat it as build-verified.


## 2026-09-21 — Biochemistry explanation canonical-memory drift repair
- Re-read `docs/MARROW_EXPLANATION_AUTOMATION_RUNBOOK.md`, `docs/MARROW_CANONICAL_AUTOMATION_POLICY.md`, mandatory project memory and implementation guidance from live canonical `0c57fd4deb0a0ffb6ea57865bef56ac00b52c1e0`.
- Reconciled derived `STATE.md` explanation memory with the deterministic canonical full-corpus inventory: **615 enhanced / 2,096 pending / 2,711 total**, fingerprint `2ad7006f78607d0974269e4aad0baaed9cba6124560885adb3e30f3e6651ce14`.
- Recorded Biochemistry Ch12 Q1–Q10 as FULLY_VERIFIED_HISTORY; no new explanation content was authored in this repair.
- Exact next Biochemistry source-order candidate after reacquiring a free explanation lane: Ch12 Q11–Q14. Raw source remains immutable; production promotion remains prohibited.

## 2026-09-22 — Core reliability hardening candidate

- Branched `feature/marrow-core-reliability-hardening-20260922` from freshly fetched canonical `105cf02e358d8f869d745e698fc4faa32d777c92`; preserved untracked `.project-memory/STATE.md.orig`.
- Added revisioned transactional learner-state persistence with pending journal, last-known-good recovery, visible retryable errors, and synchronous pagehide/background state + outbox capture.
- Added a versioned normal-Practice checkpoint, explicit active/paused/suspended/terminal lifecycle, Resume-or-Discard replacement gate, atomic/idempotent Practice and CBT submit, restart-safe exclusive CBT, and transient Review cleanup.
- Split normal Practice cloud sync from special sessions. Same-session progress merges per-question; different sessions and membership mismatches surface conflicts; terminal state cannot regress. Sync metadata now has journal/LKG recovery.
- Expanded unit/contracts for corruption, interrupted/quota failures, destructive-transition rollback, duplicate submit, CBT exclusivity, concurrent/offline merge behavior, outbox safety, and special-mode isolation. Expanded the generated browser loop for a fresh-context restart, bookmark persistence, major navigation/back smoke, phone/iPad viewports, Analysis and complete Review Solutions navigation.
- `python3 tools/verify_local.py` passes all 47 local checks. Full ordered Linux PDF/generated-browser/Android/PWA/APK/package CI and physical-device proof remain pending. Production was not promoted.

## 2026-09-22 — BC3 canonical reconciliation candidate

- Fetched canonical `d0a376f6e0bc687595b5b2c8f6dd73e884838e7a` and merged complete donor `db1f9ce` on `feature/marrow-bc3-reconcile-20260922`. No merge conflicts or content/image/automation changes. Regenerated explanation inventory through its owner; byte-identical to canonical.
- Donor dual-green runs: Engineering `35714734167`, Android/PWA `35714733642`. Added same-lifecycle real-answer restart/bookmark and read-only Review FSRS isolation assertions.
- Local runner now consistently classifies generated browser verifiers as CI-only, including canonical's new Anatomy Ch7 sentinel. Combined candidate CI pending; BC4 has not started.

## 2026-09-22 — BC3 canonical, BC4 started afterward

- Re-fetched canonical (still `d0a376f`), verified dual-green candidate `54f7d0fe210683e6236a00a6669f145734ae0335`, and fast-forwarded canonical to that exact SHA. Engineering `35738354092`; full Android/PWA/browser/APK/package `35738352700`; preview `https://1ece471a.nk-qbank.pages.dev`. Full Practice lifecycle, restart/bookmark, FSRS, and read-only Review isolation passed. All eight donor commits through `db1f9ce` are ancestors. Canonical content/image/automation paths remained byte-identical; inventory regenerated without differences.
- BC4 began on `feature/marrow-bc4-question-integrity-20260922` afterward. Real-handler tests reproduced ten failure cases grouped in the BC4 ledger. Shared interaction transaction and identity validation added, plus phone/tablet browser matrix. Canonical and production remain unchanged by BC4 until verification completes. Physical Android is not claimed.
- BC4 follow-up: full build adds an Android 35 emulator job using the exact uploaded APK, covering native Back and process death/restart at phone and tablet sizes. Browser runs exposed a special-mode stale modal (fixed at shared route completion) and two new test-fixture assumptions (initialized skip map/current CBT control). Final native/browser verification pending.

## 2026-09-23 — BC4 packaged Android continuation

- Resumed `feature/marrow-bc4-question-integrity-20260922` from `88febeb63192d13f2e5d5224b689d22af9f66653`; canonical remained `54f7d0fe210683e6236a00a6669f145734ae0335`. Read the BC4 ledger, prior session, commit range, workflow and Android driver before continuing. Preserved untracked `.project-memory/STATE.md.orig`.
- Original build `35763732659` failed only in the packaged Android job at the post-Pause `waitForURL('#dashboard')`; Engineering `35763733376`, regular build, and generated phone/tablet checks passed. Diagnostic `2cdb0e4` / run `35814299885` proved the packaged app was already on dashboard with lifecycle `paused`, index 1, no review overlay and visible Continue Practice. The driver had waited for a WebView document load after a same-document hash change.
- Replaced URL load waits with exact observable hash/state waits. Run `35815128443` then passed Pause, process restart, exact order/index, bookmark and attempt checks but timed out after native Back. Diagnostic `92fd7a8` / run `35816128887` proved Android Back moved `#practice` to the original empty-hash URL, where the app's router renders Home; screenshot and foreground activity confirmed it. Updated the driver to recognize that valid dashboard form while requiring rendered Home, a changed route and the same session/index. No product code or assertions were removed.
- Final substantive driver SHA `088f9906ed65f779f1dd0084459e7649973ee0a3`: local 50-check suite and 20 real-handler integrity assertions passed; Engineering `35817762986` succeeded; full Android/PWA run `35816916138` succeeded, including packaged phone and tablet APK launch, answer/bookmark, rapid Next, Pause, force-stop/reopen, native Back, double Submit, single result, Analysis → Review Solutions and read-only Review/FSRS isolation. Generated browser phone/tablet matrix, BC3 Continue Practice/CBT/Review/FSRS lifecycle, APK/package and PWA steps passed. Artifacts include Android screenshots and JSON reports. Classification: CI harness synchronization defect; no new product defect found. Physical Android device verification remains outstanding. BC4 promotion still requires exact-head candidate checks after this documentation change and a fresh canonical-head read.

## 2026-09-23 — BC4 promoted to canonical after exact-SHA gates

- Documentation-inclusive BC4 candidate `43328c12ffde4c79db2214f7a0a351b2d326b5d7` passed Engineering `35817957824` and full Android/PWA `35817948137`, including the packaged Android 35 emulator phone/tablet regression. Generated browser question-integrity and BC3 Continue Practice/CBT/Review/FSRS checks remained green.
- Re-fetched canonical at `54f7d0fe210683e6236a00a6669f145734ae0335`, confirmed it was an ancestor of the verified candidate with zero divergence, and fast-forwarded it without force to `43328c12ffde4c79db2214f7a0a351b2d326b5d7`. The canonical push itself passed Engineering `35818707731` and full Android/PWA `35818707723` on that SHA. Android job printed `ANDROID_QUESTION_INTERACTION_OK` after phone and tablet; generated browser matrix and BC3 lifecycle passed. No physical Android device was used and production was not promoted. This documentation record extends the canonical checkpoint; resolve its live SHA and exact CI in GitHub.

## 2026-09-23 — Study UI audit and first narrow fix batch

- Started from live canonical `4416250`, clean except pre-existing untracked `.project-memory/STATE.md.orig`. The exact prior Engineering and full runs were green. Android Termux could identify a physical phone but lacked input-injection and screenshot capability, so no physical APK behavior was claimed. The user reported a short preview pass for Review Solutions and CBT, with deeper testing still open.
- Added a generated-app screenshot walkthrough at 320×640, 390×844, simulated 150% larger text at 390×844, and 820×1180. The first baseline run `35821738540` captured 68 states with no page errors or document-level horizontal overflow. Inspecting those screenshots identified clipped long question context, source-question rather than session-position labels in the CBT final grid, crowded 320px status labels, and squeezed mobile Analysis metadata.
- Fixed the shared CBT/Practice grid renderer and CSS, shared question context CSS, and Analysis page header CSS. Corrected run `35822409845` captured 72 states and passed the browser assertions for grid numbering, label bounds, context bounds and CBT submission. Its build job passed; the packaged Android emulator job was still running when this entry was drafted. A follow-up adds image/viewer/explanation capture and increases grid status text size; resolve the final exact SHA and workflows before calling that follow-up build-verified. Production was not promoted.

## 2026-09-23 — Multiple paused chapters continuation (Codex handoff completed locally, CI pending)

- Took over Codex session `01a0cca4` multi-pause work from `8666d3b` (`feature/marrow-canonical-full-current`), which ended on usage-limit with 8 uncommitted files. Verified the diff preserved single-pause/BC3/BC4 contracts, FSRS pause/submit boundaries, and CBT/Review isolation before completing it.
- Implementation: `normalPracticeCheckpoints` collection + legacy `normalPracticeCheckpoint` latest-alias; `nkStartSessionReliably` auto-pauses live normal Practice (paused/suspended) instead of Resume-or-Discard; Home Continue resumes directly for one saved session and opens a Paused Practice chooser (`#nk-practice-sessions`) for several; per-ID resume/discard via `nkResumePracticeById`/`nkDiscardNormalPractice(sessionId)`; no-arg discard refuses to guess when several are saved; legacy replacement shim preserves single-session discard semantics only for the single-saved case; cross-device sync queues/merges per session ID and drops the obsolete `different-session` conflict while keeping membership-mismatch fail-closed.
- Hardening added in this pass: no-arg discard shows the chooser instead of deleting the most recent; replacement-discard path discards only the single saved ID explicitly; exported `nkPracticeSavedSessionsDialog` for testability. No question content, images, inventories, automation files, or unrelated UI touched.
- Local verification: `python3 tools/verify_local.py` 50/50 pass including `CONTINUE_PRACTICE_BEHAVIOR_OK`, `CONTINUE_PRACTICE_CONTRACT_OK multiple_paused_chapters=true`, `DURABLE_PERSISTENCE_BEHAVIOR_OK`, `CROSS_DEVICE_SYNC_BEHAVIOR_OK`; `node --check` clean; `verify_build_pipeline.py` and `verify_project_memory.py` pass. Generated-browser multi-pause regression (`MULTIPLE_PAUSED_CHAPTERS_OK`) and full Android/PWA/APK/package gates remain CI-only and pending on the exact candidate SHA. Production untouched.

## 2026-09-23 — Presentation browser isolation under multi-pause (same candidate)

- Full build `35833171312` on `0d927e0` failed twice at `verify_question_presentation_browser.py:434` (10-4 option click, element never stable) while Engineering stayed green. Parent `8666d3b` was green on the same step, so the multi-pause accumulation is the prime suspect: `open_practice` uses single-question `practiceOne`, which previously discarded the prior session via the replacement dialog but now retains every peek as a paused checkpoint.
- Fix (test setup only, no assertion weakened): `open_practice` now resets `activeSession`/`normalPracticeCheckpoints`/`normalPracticeCheckpoint` before each presentation open, restoring the hermetic single-session conditions the presentation checks were written for. Multi-pause accumulation itself remains explicitly covered by `verify_continue_practice_browser.py` (`MULTIPLE_PAUSED_CHAPTERS_OK`). No product code changed in this step.

## 2026-09-23 — Multi-pause browser diagnosis and reliability continuation

- Run `35835052983` on `5f5a756` still failed at the exact 10-4 Playwright click after fixture isolation, so accumulation was not the root cause. Diagnostic runs `35844859167` and `35845434978` showed the option fixed at top 704.40625 px before click, no active button animation, and a 1 px 704.40625 ↔ 703.40625 shift during pointer movement with scroll position fixed. The pre-existing `.option:hover{transform:translateY(-1px)}` moves the hit target under a pointer left by the preceding presentation check; the removed replacement dialog made that pointer state reachable. A narrow question-option hover override now keeps the hit target stationary; all original browser assertions remain.
- Three-session tests exposed a separate product issue: starting/resuming another session rewrote an already paused checkpoint's timestamp. Skip re-saving already paused sessions, skip paused elapsed accrual on pagehide, preserve terminal sync tombstones beyond 100 entries, and honor a newer legacy alias when normalizing by ID. Reject stale direct resume of terminal sessions and duplicate rapid starts. Extend the browser path with three actual chapter sessions, answers/FSRS, reload, chooser resume, special-mode isolation, completion/discard isolation, pagehide, double Pause and phone/tablet chooser captures. Focused Practice and sync tests pass locally; final CI and packaged Android checks still pending.
- First consolidated candidate `14f5c94` failed Engineering `35846603048` on Node 20 in a same-millisecond alias test: B and A had equal `updatedAt`, so the latest alias still pointed to A. The full run `35846591959` stopped at the same early gate before browser/APK steps. Fixed local checkpoint revision times to advance past the collection maximum, made latest-alias ties deterministic, and froze the test clock to cover that case. Ordered membership is now compared directly during cloud merge, including a forged matching-hash regression. These changes require fresh exact-SHA gates.
- Candidate `df2517a` passed Engineering `35846986087`, but full run `35846984426` still failed at the 10-4 click. The first hover override targeted the older V11.3 question wrapper; the generated browser renders V11.4 `.nk-v114-session` from `apply_session_experience_v2.py`. Moved the stationary-hover rule to that active renderer, removed the ineffective older override, and added a generated-app contract assertion. The browser click and correctness assertions remain intact. Fresh exact-SHA gates are required.
- Candidate `fabfabe` passed Engineering `35847651721` and the previously failing presentation browser step in full run `35847643848`. The run then reached Continue Practice and exposed a new three-session fixture error: it looked for Biochemistry inside `SUBJECT_QBANK_DATA`, which contains only Physiology and Anatomy. Candidate `2482d17` uses three real Physiology chapters, opens their Practice builder, passed Engineering `35848537504`, and passed the Continue Practice browser step in full run `35848530206` (remaining build/Android steps pending at this writing). The packaged Android extension had the same subject-bank fixture mistake and is corrected in the next candidate. Home now displays the saved-session count and offers the chooser even while one of several saved sessions is active; a focused regression covers that route.

## 2026-09-23 — Anatomy candidate build gate repair

- The newest failed full build, `35872090777` on `efd2ca3`, stopped in canonical explanation wiring: Anatomy Ch7 Q11–Q21 was authored as `candidate-rollout`, which inventory correctly excluded, while the runtime wiring rejected the file. Source-slice audit `35872090779` passed. The candidate is still unapproved and remains outside the 635 enhanced runtime explanations.
- Updated `apply_canonical_bank_explanation_wiring_v1.py` to validate candidate identity/count but skip candidate packaging. Unknown statuses and malformed batches still fail closed. Focused isolation/status checks passed; `python3 tools/verify_local.py` passed 50/50. Exact-head Engineering and full CI are required before calling this branch build-verified. Next: source/content validation, approved rollout test and inventory refresh, then exact-head gates and canonical reconciliation. Production was not promoted.
- That fix was committed as `2507aeb`. Engineering `35880772345` and full Android/PWA/browser/APK/emulator run `35880725166` passed on that exact SHA; preview `https://05ffd6d3.nk-qbank.pages.dev` deployed and production was skipped.

## 2026-09-23 — Anatomy Ch7 Q11–Q21 approval candidate

- Rechecked the unchanged canonical base and branch ownership. Audited all 11 canonical source IDs, stems/options/keys, explanations, figure metadata, and `pass` review statuses. The authored takeaways, display text, emphasis and three keyed distractor rationales passed source-aligned static validation. External embryology references supported the key discriminators; no source or answer data changed.
- Changed only this batch from `candidate-rollout` to `approved-rollout`; extended the Anatomy rollout validator to Q21; added a generated-browser Q19 pancreatic-divisum regression to the Marrow browser entrypoint; regenerated inventory to **646 enhanced / 2,065 pending / 2,711** with fingerprint `b32859a10f0aa88af8da1d3ef34cba64be946153fff2c06fd507620306ef28b2` and unchanged source/flag counts. Full handoff is `.project-memory/AUTOMATION_HANDOFF_ANATOMY_EXPLANATION_CH07_Q011_Q021_2026-09-23.md`. Exact-head content CI and canonical reconciliation remain pending; no physical-device claim or production promotion.
- Content commit `858c808` passed Engineering `35882922040`; full run `35882880054` reached the new Q19 browser regression and showed the manual FSRS dock absent after selecting wrong option A. That is the existing FSRS contract: wrong answers receive automatic Again, while the manual dock follows a correct answer. The regression now selects canonical correct option B while retaining all explanation and dock assertions; fresh exact-head full CI is required.
- Final batch head `43b1839` passed Engineering `35883623729` and full Android/PWA/browser/APK/emulator run `35883618689`, including the Q19 browser regression. PR #67 was reconciled into canonical as merge commit `7215d8f`. Canonical inventory refresh `35885212779`, Engineering `35885212819`, and full run `35885212827` all passed on that merge SHA. Preview `https://0e14d788.nk-qbank.pages.dev` deployed; production promotion was skipped. The batch is build-verified and reconciled; physical Android review remains separate.

## 2026-09-23 — Home UI integration audit candidate

- Canonical `81333f0` already includes the verified multiple-paused-chapters implementation at `cb3f44b`; the previous statement that canonical lacked it was incorrect. Merged the separate Home/Analysis UI branch into an isolated audit candidate based on current canonical, retaining the Anatomy explanation rollout and all automation-owned content. The user found a blocker: after two saved Practices, resuming and submitting one can make Home Continue Practice say to exit or submit the previous test. Promotion is stopped until this sequence and adjacent lifecycle paths pass generated browser and packaged Android checks.
- Root cause in the continuation guard: Review Solutions persists a read-only `activeSession` with mode `review`, and Home Continue rejected it as an unfinished interactive session. Resuming saved Practice now replaces that read-only review transactionally while timed CBT and interactive special modes remain guarded. A stale submitted/completed/discarded Practice `activeSession` is excluded from continuation and cannot be re-paused. Added focused unit checks and a generated-browser path with exactly two saved chapters, submit A, direct Home resume B, pause B, open A's Review Solutions, return Home, and resume B again. Exact-head CI is pending.
- Product commit `b36aa00b374c16d0e9946928061881ce8cc4fe80` passed Engineering `35898871319` and full Android/PWA `35898871311`. The generated browser printed `TWO_PAUSED_AFTER_SUBMIT_BROWSER_OK`, `THREE_PAUSED_PRACTICE_BROWSER_OK`, and `CONTINUE_PRACTICE_BROWSER_OK`; the packaged APK ran phone/tablet emulator multi-pause, force-stop/reopen, native Back and question-interaction regressions. All build, source, sync, FSRS, CBT, Review, content, packaged-contract, and preview-deploy steps passed. Preview: `https://a3be6b63.nk-qbank.pages.dev` (branch alias `https://feature-home-polish-canonica.nk-qbank.pages.dev`). Diff against canonical contains no `data/marrow`, workflow, or canonical explanation-wiring changes. User review, canonical reconciliation, physical in-place APK/data-preservation and real-device sync remain outstanding; production untouched.
- Before the documentation-only follow-up finished, live canonical advanced from `81333f0` to `13f5b7f` with Anatomy Ch8/Ch9 and Biochemistry Ch13 explanation batches. Canceled stale audit run `35967509289`, merged live canonical into the isolated audit branch without conflict, and preserved all automation-owned content. Re-run local and exact-head CI on the integration commit before recommending acceptance.
- Integrated checkpoint `b6dd246d2e1b81c5dfd3d848108008871cb5984f` passed 51 local checks, Engineering `35967933879`, and full run `35967933880` (build plus packaged Android phone/tablet emulator). Browser reported `TWO_PAUSED_AFTER_SUBMIT_BROWSER_OK`, `THREE_PAUSED_PRACTICE_BROWSER_OK`, and `CONTINUE_PRACTICE_BROWSER_OK`; packaged APK JS/product checks and 84 responsive UI captures passed. Emulator reported `ANDROID_MULTI_PAUSE_OK` on phone/tablet and `ANDROID_QUESTION_INTERACTION_OK`. Preview `https://60a1e660.nk-qbank.pages.dev`; artifacts `study-ui-audit`, `android-question-interaction`, `V11.7-android-pwa` on run `35967933880`. Canonical was still `13f5b7f` at final check. This final note changes only memory; no canonical or production push occurred. Physical in-place APK/data-preservation and real-device sync remain unverified.

## 2026-09-24 — User acceptance and canonical promotion

- The user confirmed the repaired preview works and explicitly requested promotion. Promote the clean audit branch by fast-forward from canonical `13f5b7f`, keeping production untouched. Product checkpoint `b6dd246` passed Engineering `35967933879` and full Android/PWA/browser/APK run `35967933880`; subsequent audit commits changed only memory. Recheck the live canonical head before push and require canonical-head CI after push. Physical in-place APK/data-preservation and real-device sync remain separate.

## 2026-09-24 — Bank-aware module and source-backed PYQ candidate

- The user approved the Marrow-like QBank workflow plan and prioritized a bank
  architecture that future question sources can use. A separate worktree/branch
  was created from the locally known canonical ref so active UI and automation
  worktrees stay untouched.
- Source inspection found 27 PrepLadder topics explicitly titled Previous Year
  Questions (1,118 questions: 346 Biochemistry, 362 Physiology, 410 Anatomy).
  The current Marrow ED8 import has no PYQ-labelled topics or exam/year fields.
- The candidate module builder now reads the shared bank registry, stores exact
  subject/bank/topic scope keys, keeps legacy frozen modules readable, supports
  All questions and source-backed PYQ filtering, and offers a PYQ topic shortcut.
  The PrepLadder registry adapter derives the `pyq` collection only from the
  explicit source topic title; raw question imports stay unchanged.
- This is an implementation candidate only. No generated build, CI, or physical
  device verification was run in this session; do not call it released.

## 2026-09-25 — QBank flow clutter audit and cleanup candidate

- The user physically reviewed the bank-aware custom module/PYQ preview and
  confirmed it works, then identified duplicate actions as the next priority.
  No canonical or production promotion was authorized.
- Fresh browser captures from run `36042991236` and click-handler tracing found
  repeated Home module/FSRS/test/history actions, a Tests Practice/Timed mode
  overlap, two timed sources opening the same builder, repeated More navigation,
  an overly long Insights topic list, and a duplicate result Review action.
  Evidence and step-by-step findings are in
  `docs/audits/qbank-flow-2026-09-25/`.
- Candidate changes conditionally show Home Continue only for real work, keep
  one module entry, use one subject/topic timed builder, retain separate
  wrong/bookmarked quick tests, remove repeat More links, collapse Insights
  topics behind Show all, and keep the chapter Practice/Timed Test distinction.
  Local and exact-head generated CI plus physical review are required before
  accepting this cleanup.
- Engineering run `36047623132` passed at `5409aff`. Build run `36047635922`
  stopped in the new More audit assertion because it assumed `libraryPage`
  followed `morePage` after all transformations. The assertion now bounds the
  next function generically; rerun the full build on the new exact head.
- At `8ab9f7e`, Engineering `36048520277` passed and build `36048498843`
  reached generated product contract verification. That contract still expected
  the old Tests labels “Full Question Bank” and “Question Source”; update it to
  protect “Choose subjects and topics” and “Quick test” in the new flow.
- At `c1ba435`, Engineering `36049571030` passed and build `36049552630`
  reached the final generated-app check. The workflow also contained stale
  grep checks for those two old labels in generated and packaged assets;
  both now assert the new Tests labels.
- At `4542160`, Engineering `36050418627` passed and build `36050395851`
  reached browser capture. The 320px Home first study action overlapped the
  bottom navigation in fresh state. Move study sets and subjects ahead of the
  streak card, increase the create action to 44px, and retain a coordinate
  assertion for the next capture run.
- `c863f1f` passed Engineering `36051479141` and full browser/PWA/APK/Android
  `36051447529`; preview is `https://6ac240e8.nk-qbank.pages.dev`. Fresh Home,
  320px Home, and Tests after captures are linked from the audit report. A
  capture-only condition was then fixed so the PYQ screenshot avoids a toast
  caused by toggling the already selected PrepLadder bank. Physical review of
  the cleaned flow and a saved-module state are outstanding.
- The user rejected the clean Home visual at `fcd9869`: Today's Focus supplied
  the Home feeling, and the streak belongs at the top. They accepted the
  remaining navigation cleanup. Official Marrow QBank and PrepLadder QBank/
  streak references were inspected. Restore the streak above a persistent
  Today’s Focus card; give fresh users an honest subject jump, resume active
  Practice or unfinished modules when present, and suppress a duplicated
  Continue button on the focused saved-module card. Keep Tests, More and
  Insights simplification intact. Capture both fresh and saved-module Home.
- `8339764` passed Engineering `36078896597` and full browser/PWA/APK/Android
  `36078893896`; preview is `https://eaa6041b.nk-qbank.pages.dev`. Fresh,
  320px and saved-module Home captures confirm the top streak and persistent
  Focus hierarchy, a visible 320px action, and one module Continue button.
  The user has not yet physically accepted this revised Home.

## 2026-09-25 — Custom module topic picker refinement

- The user confirmed the restored Home flow works, then reported that the
  custom module topic step is hard to use: a small nested scroll area, tiny
  rows, and a jump to the top after selecting a deep topic.
- Fresh phone/tablet captures at `d34ce8c` from full run `36095684713`
  confirmed a 390px list pane, 50px rows, 10.5px topic titles, and a Continue
  action below the initial phone viewport. The tap handler called `render()`.
- The candidate replaces the inner pane with normal page scroll, adds topic
  search and per-bank selection, enlarges row targets and builder text, keeps
  a selected-count Continue action above the bottom nav, and updates topic
  selection in place. The duplicate bottom Back controls were removed; the
  top Back control remains. Bank/topic IDs and pool logic are unchanged.
- Local source checks passed (`verify_local.py`: 51 checks, PDF pipeline skipped
  on Termux). Exact-head CI, after screenshots, and physical review are next.
- `bb341b6` passed Engineering `36097427788`, but its first capture showed
  Continue below the viewport on long phone lists and a half-width tablet
  list. `b48b45c` fixed the phone action; its browser run `36098059617`
  failed the new tablet-width assertion because a later PWA stylesheet forced
  two topic-group columns. `08b9e37` overrode that rule with builder scope.
- Browser capture on `08b9e37` passed at 320px, 390px, larger text, and tablet,
  including deep-row selection without a scroll jump, search, full-width
  tablet rows, and fixed phone Continue. Before/after evidence is in
  `docs/audits/custom-module-topics-2026-09-25/`.
- Final interaction cleanup hides the per-bank group action when just one bank
  is selected; with two banks, each group can still select its own topics.
  Exact-head full CI for this last cleanup and device review remain pending.

## 2026-09-25 — PYQ topic scope and Questions-step cleanup

- The user confirmed the revised Topics step works, then found that the
  Questions-step Source All/PYQ choice was redundant and misleading. Adding
  PYQ topics had secretly set a PYQ-only filter, so regular topics selected
  alongside them contributed no questions.
- The candidate removes that Source control and hidden draft filter. Selected
  regular and source-labelled PYQ topics now both contribute to the eligible
  question pool. The PYQ quick action still preselects the source-labelled
  topics across available banks; saved modules retain frozen question IDs.
- Node behavior checks cover mixed regular/PYQ scope and absence of the Source
  control. The generated browser capture now exercises a mixed selection.
  Engineering `36101824054` passed at `a94b329`; full browser/PWA/APK/emulator
  run `36101826646` is pending. Physical review remains.

## 2026-09-25 — Question-linked personal notes candidate

- Official Marrow QBank guidance emphasizes learner-written notes, bookmarks,
  custom modules, and revision. The first study-intelligence increment adds a
  compact note editor after answering in Practice and in Review Solutions.
- Notes use stable question IDs, durable local state, and one sync envelope per
  note, including a removal tombstone. Saving does not rerender the question,
  preserving reading position. No Home action was added.
- Local behavior, persistence/sync, and build-order checks pass. Generated
  browser and full APK/PWA/emulator verification are still pending.
- First generated browser run `36102658065` reached the note journey: save,
  reload, and Review controls worked, but an answered Practice reload reported
  `window.sourceSubjectV14 is not a function`. The source-PDF helper was
  installed in a later body script than initial Practice rendering. The
  renderer now derives its subject directly from the question's existing
  subject/ID/source reference; the browser check requires the note to appear
  immediately after reload with no manual navigation. Rerun full CI.
- `21e28e2` passed Engineering `36103198537` and full browser/PWA/APK/Android
  emulator `36103201213`. The generated browser journey passed note save,
  immediate reload, Review display, and removal. The preview
  `https://d3efc7b0.nk-qbank.pages.dev` serves the final note marker and has no
  Source control. Phone captures were inspected and saved in
  `docs/audits/study-scope-and-notes-2026-09-25/`. Physical device acceptance
  and production promotion remain open.

## 2026-09-25 — Read-only saved notes and the next notes page

- User checked the preview and accepted the existing notes functionality,
  then requested Save to close the editor and display a non-editable card with
  Edit and Delete in the top right.
- The question note surface now has explicit empty, editing, and saved states.
  Save returns to read-only text; Cancel preserves the stored note; Delete
  writes the existing sync tombstone. Failed saves keep the draft visible.
- More → My notes is a searchable cross-bank index of saved recall cues with
  direct Practice entry for available questions. It adds no Home action.
- The existing generated browser journey was updated for save, reload,
  edit/cancel, notes index/search, cross-bank entry, Review and delete. Local
  source verification passed; exact-head generated CI and physical review
  are pending.
- Engineering `36113070427` passed at `39a544a`. Full run `36113073510`
  reached the new index and stopped because the browser check counted cards
  immediately after hash navigation, before the page rendered. The check now
  waits for the card and for a new Practice session before continuing. Rerun
  exact-head full CI.
- The exact-head rerun at `34c5bcc` passed Engineering `36113707551` and
  full browser/PWA/APK/Android phone and tablet emulator `36113695753`.
  The browser journey covered the read-only card, reload, edit/cancel, index
  search and question launch, Review and deletion. Preview
  `https://4cc816c7.nk-qbank.pages.dev` serves the new notes markers;
  production was not promoted. Physical device review remains.
- User checked the preview and confirmed the notes changes work.

## 2026-09-25 — All-bank Quick Revision desk

- The next study-intelligence phase replaces the separate More Wrong and
  Bookmarks launch rows with one Quick revision entry. The page explicitly
  covers all subjects and question banks, with Mistakes, Bookmarks, Unseen,
  and Due counts.
- Mistakes/bookmarks/unseen start random sets of up to 20. Searchable full
  lists preserve browse and single-question access for mistakes/bookmarks.
  Due reuses the shared FSRS queue and its priority/daily-cap rules, starting
  at most 20 cards. Unseen excludes active attempts and submitted skips.
- The core and transform behavior check pass locally. The generated browser
  journey now checks global bank scope, full-list search/launch, four queue
  starts, 20-question sampling, and FSRS Due behavior. Exact-head CI is next.
- Engineering `36137989615` passed at `f31c38e`. Full run
  `36137993203` reached the new browser journey and found its correct
  bookmarked fixture was unintentionally due because no future schedule date
  was set. The fixture now gives that attempt a future FSRS date; rerun exact
  head before sharing the preview.
- Corrected the browser scope assertion to normalize layout whitespace while
  still requiring the exact all-subject/all-bank label. Exact-head Engineering
  `36139455865` and full generated browser/PWA/APK/phone+tablet emulator run
  `36139466345` passed at `a5f2380`. Preview `https://9907728f.nk-qbank.pages.dev`
  returns HTTP 200 with the Quick Revision markers. Production promotion was
  disabled. Physical user preview review remains pending.

- User checked the Quick Revision preview and liked the addition. The next
  candidate adds a collapsed subject/bank/topic focus within Quick Revision.
  All four counts and practice sets, plus the searchable full lists, share
  this scope. FSRS gained an optional bank filter before its queue cap, while
  the daily review cap remains global. Local behavior checks pass; generated
  browser/PWA/APK/emulator verification and physical preview review are next.
- First focused-revision full run `36146304612` reached the browser journey;
  it counted a focused Mistakes list immediately after navigation, before the
  route rendered. The check now waits for the Mistakes heading, then verifies
  the scoped list. Engineering `36146300092` passed; rerun full CI.
- The rerun at `1d3b32e` passed Engineering `36146934888` and full
  browser/PWA/APK/Android emulator `36146938774`. Its browser journey verified
  the subject, bank, and topic controls, scoped counts and Mistakes list, and
  clearing the focus. Preview `https://f9090829.nk-qbank.pages.dev` returns
  HTTP 200 and serves the focus markers. Production was not promoted; physical
  user review of the controls is pending.

## 2026-09-25 — Insights study-next candidate

- User accepted the Quick Revision focus preview. They could not find the topic
  filter and chose to leave that refinement for later.
- Added an Insights “Topics to revisit” section across all subjects and banks.
  It uses the latest active answer per distinct question, shows current misses
  and answered sample size, recommends topics with at least three answered
  and two still missed, and opens a Practice set of up to 20 current misses.
  No-evidence and no-current-weak-topic states are distinct.
- New deterministic transform, behavior check, and generated browser journey
  are wired into Engineering and full build. Local checks pass; generated
  browser/PWA/APK/emulator verification and physical preview review are next.
- Candidate `d8e50e0` passed Engineering `36149901357` and full generated
  browser/PWA/APK/Android emulator `36149908749`. The browser journey verified
  no-evidence state, a three-answer Anatomy Marrow recommendation, direct
  two-question Practice, and removal after an improved answer. Preview
  `https://221f15a2.nk-qbank.pages.dev` returns HTTP 200 with the Insights
  markers. Production was not promoted; physical user review remains.

## 2026-09-25 — Bank-aware timed CBT builder candidate

- User called Insights useful enough to move on and asked that the next
  selection UI receive the same full-page topic treatment as Create Module.
- The Tests multi-subject popup used only `SUBJECTS`, excluding Marrow. Added a
  late, bank-aware transform and three-step Tests builder: bank cards, spacious
  searchable topic rows with group/select/clear controls, then question count.
  Topics are keyed by exact subject, bank, and topic ID; the existing exam
  engine, timing, Review Solutions, and chapter-specific strict timed test
  remain shared. The Tests builder starts from all available banks/topics and
  lets the learner narrow the scope.
- Source behavior and generated-JavaScript syntax checks pass. Generated
  browser/PWA/APK/emulator CI and user preview review are pending. Production
  and canonical remain untouched.
- First full run `36153754707` reached the new browser journey, where its
  immediate bank-card count raced hash navigation. The check now waits for the
  rendered cards; rerun the full build. Engineering `36153754830` passed.
- Second full run `36154572326` passed the new Marrow selection/scroll/exam
  browser journey. It then hit the older screenshot audit's `#modal` assumption.
  The audit now captures the full-page bank, topic, and count steps and starts
  its CBT from that same new builder before continuing its question checks.
- Third full run `36155392291` passed generated browser checks, the updated
  screen-size audit, PWA packaging, and APK build. Phone/tablet captures showed
  roomy topic rows and an accurately scoped pool; the count screen's bank list
  was overly tall. Grouped bank names by subject and fixed the Start action
  above mobile navigation. The Android emulator job failed before launch while
  downloading the Google APIs system-image ZIP (unknown archive), not in app
  interaction; rerun the exact new candidate after the UI polish.
- Fourth full run `36156614322` reached the new browser journey and failed its
  stricter mobile geometry assertion after filling the custom count. The fixed
  action bar now sits 20px higher and the check reports measured bounds; rerun
  the exact candidate before claiming preview/build verification.
- Fifth full run `36157405503` measured the count-step Start button at
  y=839–887 while bottom navigation began at y=768. This points to fixed
  positioning inside the page transform on the longer count step. The builder
  now disables the page transform, as the full-page Topics flow already does;
  the next browser check will report computed position and transform if needed.
- Product commit `5d585de` passed Engineering `36213112458` and full
  browser/PWA/APK/Android emulator run `36158438170`. Its browser journey covered bank-exact Marrow Anatomy CBT,
  topic-tap scroll stability, accurate count/timing, and button clearance;
  the screen-size audit covered 320px/390px/larger-text/tablet. The final
  phone/tablet screenshots were inspected. Preview
  `https://2752f581.nk-qbank.pages.dev` returns HTTP 200. Production was not
  promoted; the user subsequently checked the feature preview and said it works.

## 2026-09-26 — Compact handoff and post-CBT analysis candidate

- The user checked the bank-aware CBT preview and confirmed it works, then
  requested context compaction and the next phase. `STATE.md` was reduced from
  a historical log to a concise operational handoff; detailed past work stays
  in this log and the dedicated source/presentation handoffs.
- The completed CBT result now derives source-exact subject/bank/topic rows
  from the saved test's frozen question IDs and answers. It shows correct,
  incorrect, and unattempted counts, avoids implying mastery from sparse
  samples, and offers one follow-up Practice action for that test's exact
  incorrect and unattempted IDs. It reuses the existing Practice engine and
  preserves the score, Review Solutions, history, and result persistence.
- The new phase is isolated on `feature/qbank-bank-aware-modules-20260924`.
  Source behavior checks and Engineering `36215597577` pass. Full run
  `36215602991` reached the existing question-interaction browser check, then
  timed out waiting for a CBT submit to clear its active session; later checks
  were skipped. Diagnostic rerun `36216099227` showed the double-clicked Submit
  had completed CBT and its second click landed on the new follow-up action,
  immediately starting Practice. The follow-up now ignores a repeated submit
  click, while a later intentional tap remains available. Canonical and
  production remain untouched.
- A browser-check follow-up replaced an inaccessible IIFE helper with exposed
  source data and the public `window.QB` navigation API. Final product commit
  `b65ad21` passed Engineering `36216951965` and full generated browser/PWA/
  APK/Android phone+tablet emulator `36216944458`. The full browser journey
  confirmed the older double-submit invariant, source-exact mixed-bank topic
  rows, saved-result reload, and retry of only the wrong/skipped IDs. The
  full-page 390px capture was inspected; the new section is readable and the
  action is clear. Preview `https://c22cbdd0.nk-qbank.pages.dev` returns HTTP
  200. Production and canonical remain unchanged; user preview review is next.

## 2026-09-26 — All-bank QBank tracker candidate

- The user checked the post-CBT analysis preview and said it works. The next
  Marrow-level gap chosen is a clear study map: existing Topics shows one bank
  at a time and the earlier Insights recommendation was useful but limited.
  Marrow's published QBank material emphasizes progress tracking and
  consistent module practice; this increment stays within the current three
  subjects and does not add or infer source labels.
- Added `tools/qbank_coverage_core.js` with a late deterministic owner
  transform. Insights now shows overall and per-bank answer-based coverage,
  topic completion, latest misses, search/status filters and exact topic
  navigation. The old active-bank chapter list is replaced to avoid a second
  competing topic list. No persistence schema or engine changes.
- `test_qbank_coverage_v1.py` and `verify_qbank_coverage_browser.py` are wired
  to the full build, with source-level bank/status/navigation checks already
  passing. Product `220f954` passed Engineering `36218442172` and full
  generated browser/PWA/APK/Android phone+tablet emulator `36218442273`.
  The new browser check confirmed exact PrepLadder/Marrow counts, a filtered
  in-progress topic, search, topic entry, and persistence after reload. Preview
  `https://697c1da1.nk-qbank.pages.dev` returned HTTP 200. Production
  promotion was skipped, canonical remains untouched, and user review remains.
  Full-page phone and tablet Insights captures from the generated UI audit
  were visually inspected: all six bank cards, overall 5,397-question/250-topic
  totals, search and status controls, and the eight-row initial topic list are
  legible with no duplicate active-bank chapter panel.

## 2026-09-26 — Exam practice candidate

- The user chose a narrow next phase: one verified-PYQ timed-test selection in
  the existing CBT builder, strict per-question chapter timing, and a complete
  saved-test review/follow-up journey. New subjects and tracker polish stay
  later. PrepLadder source topics contain 27 verified PYQ topics/1,118
  questions; Marrow has no verified PYQ facet.
- The builder now derives eligible topics from the selected bank records and
  per-question `studyCollections`, replaces topic selection on request, reports
  exact eligible counts, preserves the draft when none exist, and labels a
  saved session “PYQ CBT” only if every chosen question carries `pyq`.
- The chapter Topic Test’s 60-second clock now commits cumulative time on
  navigation, persists its absolute active-question entry timestamp, rejects
  late answers, locks expired questions, advances to available questions and
  auto-submits after the last one. A behavior check covers navigation, reload,
  locked-question jumps and final expiry. A generated browser check covers
  exact bank subsets, PYQ and mixed CBT submission, saved history, Review
  Solutions, topic breakdown, missed-question Practice and both-bank timer
  expiry on phone/tablet. The packaged Android emulator check also walks
  PYQ selection to Review Solutions on phone/tablet.
- Local source/behavior checks passed. The final product commit `13c3cd3`
  passed Engineering `36229006243` and full browser/PWA/packaged APK/Android
  phone+tablet emulator `36229004244`. Browser checks confirmed the exact
  27/1,118 all-bank PYQ set and 10/410, 9/362, 8/346 PrepLadder subsets;
  empty Marrow-only selection preserved the draft. Both-bank strict topic
  expiry after reload, saved PYQ and mixed tests, Review Solutions, topic
  breakdown, history, and missed-question Practice passed. Packaged Android
  checked PYQ selection and Review Solutions on phone and tablet while retaining
  the existing Pause/Continue and review regressions. Generated browser phone/
  tablet captures and Android review captures were inspected. Preview
  `https://e544d753.nk-qbank.pages.dev` returned HTTP 200. Production was
  not promoted; user physical review remains.

## 2026-09-26 — PYQ selection control refinement

- The user reviewed the exam-practice preview and confirmed the flow works,
  then pointed out that the standalone PYQ action consumes unnecessary space
  and cannot be turned off by tapping it again. The intended compact control
  belongs beside Select all and Clear all in the Topics toolbar.
- The PYQ control now has a pressed state and exact eligible count in that
  existing row. On selects verified PYQ topics; off removes those topics and
  keeps any regular topics added afterward. If no verified PYQs exist for the
  selected banks, the control is disabled with an in-place explanation and
  leaves the draft unchanged. Bank changes and global Select all/Clear all
  reset the toggle state. Product `af30703` passed local 64 checks,
  Engineering `36233896258`, and full generated browser/PWA/packaged APK/
  Android phone+tablet emulator `36233894250`. The browser check asserted the
  three controls share one row at both widths and verified toggle on/off and
  the complete exam journey. Generated browser and Android phone/tablet
  captures were visually inspected. Replacement preview
  `https://87a819e1.nk-qbank.pages.dev` returned HTTP 200. Production was
  not promoted. The user later confirmed the toggle works and accepted it as
  doable for now.

## 2026-09-26 — Android Back exit warning candidate

- The user reported that an accidental Android exit/back press during Practice
  or a test immediately makes the session disappear. `MainActivity.onBackPressed`
  previously called `WebView.goBack()` or exited the Activity without checking
  the active question route.
- Added a native warning for active `#practice` and `#exam` routes. Stay leaves
  the current question untouched; Exit uses the established history boundary,
  which saves pending question timing/recall. The timed-test message states
  that its timer keeps running. The change is reapplied after secure-origin
  generation by `tools/apply_android_back_guard_v1.py`; source/product and
  build-order contracts require it. Packaged Android phone/tablet checks now
  exercise Stay and Exit in Practice and CBT. Local 64 source checks pass;
  full CI and preview were initially pending. First full run `36243605111`
  built the APK but its emulator check looked for mixed-case "Stay" while
  Android exposed all-caps "STAY"; the native dialog itself was present.
  Refinement `445fd13` matched button labels case-insensitively and captured
  the displayed dialog after it appeared. Exact-head Engineering
  `36244266344` and full generated browser/PWA/packaged APK/Android
  phone+tablet emulator `36244266405` passed. The report showed native Back
  confirmation, force-stop Practice recovery, Review/FSRS, and PYQ CBT review
  passing at both sizes. Phone and tablet dialog screenshots were inspected.
  Web preview `https://0c0be99e.nk-qbank.pages.dev` returned HTTP 200; the
  native confirmation requires the packaged APK for user review. Production
  was not promoted.

## 2026-09-26 — Web preview Back warning recovery

- The user correctly reported that the Cloudflare preview lacked the Android
  exit warning and requested a working preview immediately. The prior change
  guarded only packaged Android `onBackPressed`; a web deployment could not
  demonstrate it.
- Added a Browser/PWA popstate warning in the shared question interaction
  layer for active Practice and timed-test routes. Stay restores the question
  history entry before hashchange; Exit follows the existing saved-session
  route. Packaged Android on `qbank.local` keeps its native warning without a
  duplicate web dialog. Initial generated browser run caught that an in-app
  subject change could also trigger the new warning; `f450ab7` marks app
  navigation separately and verifies that normal subject changes still work.
  Local source checks and Engineering `36248903088` passed. Full run
  `36248903102` passed generated browser, PWA, packaged APK, and Android
  phone/tablet emulator checks, then deployed the Cloudflare preview. Preview
  `https://8552f47f.nk-qbank.pages.dev` returned HTTP 200 and served the
  new Back warning code. Production was not promoted.

## 2026-09-27 — Timed CBT marked-question follow-up candidate

- The user confirmed the Browser/PWA Back preview works and directed explanation
  fine-tuning and image integration to their separate automations. For the next
  learner-facing phase, added a two-way Mark for review control to timed CBT and
  strict topic tests. Marks are independent of answers, saved through reload,
  visible in the question navigator and final review grid, and snapshotted into
  the saved test. A result action starts Practice on exactly the saved marked
  IDs, including questions answered correctly by guess.
- Product `31ac38a` preserves the shared CBT/Practice engines and source IDs.
  Local 66 checks, Engineering `36293641439`, and full generated browser/PWA/
  packaged APK/Android phone+tablet emulator run `36293641549` passed. Phone/tablet browser checks cover
  mark persistence, grids, saved history and follow-up. Cloudflare preview
  `https://da6eaa24.nk-qbank.pages.dev` returned HTTP 200 with the new code.
  User physical review is pending; production was not promoted.

## 2026-09-27 — Visible timed-test recovery after Exit

- The user confirmed the marked-question test flow works and asked to continue
  with another useful learner-facing phase. The earlier Android/browser Back
  warning retained timed-test state after Exit, but did not make that state
  discoverable. Added one Resume timed test card to Home, Tests, and the CBT
  builder, where Back from a newly started CBT actually lands.
  It shows exact answered and marked counts, reminds the learner that the timer
  continues, and returns to the same session. If time expired, the action uses
  the existing global submit or strict per-question expiry path.
- Product `78e391f` passed local 68 checks. The first packaged emulator run
  revealed that Android Back lands on `#test-builder`, beyond the initial Home
  and Tests card placements. The final transform adds the same card to the
  builder, and browser and Android checks now assert it there. Engineering
  `36298273342` and full browser/PWA/packaged APK/Android phone+tablet emulator
  run `36298273539` passed. Cloudflare preview
  `https://edd8fb9f.nk-qbank.pages.dev` returned HTTP 200 and served the
  builder card. User physical review remains pending; production was not promoted.

## 2026-09-27 — Timed-test protection when opening a saved module

- The user confirmed timed-test recovery works. They proposed integrating its
  Home notice into Today's Focus only if it could be done in under a minute
  without changing paused Practice or saved-module behavior. The Focus has
  multiple established resume branches, so that integration was deferred.
- A saved study module launched through `startStudyModule` could replace an
  active timed test because it bypassed the shared `startSession` guard. The
  module path now opens the same explicit Resume/Abandon/Cancel dialog. Cancel
  and Resume retain the test; Abandon persists the choice and then opens the
  requested module. Expired tests use their existing completion logic first.
- Product `91c59b8` with packaged Android check `2997cdb` passed local 68
  checks, Engineering `36300815881`, and full browser/PWA/packaged APK/Android
  phone+tablet emulator run `36300815905`. Cloudflare preview
  `https://e17cbb6d.nk-qbank.pages.dev` returned HTTP 200 and served the
  updated conflict dialog. User physical review is pending; production was
  not promoted.

## 2026-09-27 — PrepLadder source PDF contrast

- The user reported long-standing bleached PrepLadder explanation pages on
  Android. `docs/PDF_RENDERING_CONTRAST_INVESTIGATION.md` had previously found
  no app opacity/filter and deferred a correction pending device evidence. The
  earlier sharp fullscreen zoom repair remained intact. Baseline captures from
  full run `36300815905` showed pale text and blue at inline phone width.
- Applied a scoped display filter, `contrast(1.16) saturate(1.12)`, to source
  PDF page images/canvases and fullscreen source zoom. The first placement in
  `apply_question_experience_v1.py` was removed by a later style transform;
  generated browser run `36303495208` caught this. Product `70794a2` places
  it in the final `apply_session_experience_v2.py` style and checks the
  transform order. Original PDFs, rendered assets, and Marrow visuals are
  unchanged.
- Local 68 checks, Engineering `36303853277`, and full browser/PWA/APK/Android
  phone+tablet emulator `36303853023` passed. Browser assertions covered all
  three subjects, inline and zoom; Android checked Review Solutions. Before/
  after captures showed darker text and stronger blue with fine table lines
  visible. Preview `https://ce13d233.nk-qbank.pages.dev` returned HTTP 200
  and served the rule. Physical review is pending; production was not promoted.

## 2026-09-27 — Timed-test grid Abandon

- The user explicitly deprioritized multiple simultaneous tests and asked for an
  Abandon action inside the test grid, never on the question page. An unreleased
  multiple-test candidate was reverted before deployment. The final change adds
  confirmed Abandon to the navigator and final review grids only. Cancel or a
  failed state save keeps the test; confirmation clears the active test without
  recording attempts or a result, returns to Tests, and removes Resume.
- Product `5ea37d8` with browser-check fix `191ef61` passed local 70 checks,
  Engineering `36313958399`, and full browser/PWA/packaged APK/Android phone
  and tablet emulator `36313958394`. Preview
  `https://22a83cd1.nk-qbank.pages.dev` returned HTTP 200 and served the new
  action. The user checked the preview and said it works. Production was not
  promoted.

## 2026-09-27 — Exact CBT retake and initial/final comparison

- The user requested a higher-value exam feature after the grid Abandon fix.
  Tests already had timed wrong/bookmarked sets, so a proposed Quick Revision
  timed action would have duplicated that. Instead, completed global-timer CBT
  results now offer a one-tap exact-question retake with a fresh timer and blank
  answers. The single-active-test conflict guard remains in charge.
- The retake session carries the initial saved test ID in its context; the
  durable submission path writes `retakeOf` on the new saved result. Its result
  compares correct, accuracy, attempted, incorrect, unattempted, time,
  previously missed questions corrected, new misses, and source-exact topics
  missed in either attempt. Initial analysis can be opened directly; existing
  final-result overview, topic breakdown, Review Solutions, and missed-ID
  Practice remain available. Missing questions block an exact retake.
- Product `4a2d5af` with browser-check fix `108dfe3` passed local 70 checks,
  Engineering `36315690909`, and full browser/PWA/packaged APK/Android phone
  and tablet emulator `36315823769`. The Android comparison captures were
  inspected. Preview `https://726640e4.nk-qbank.pages.dev` returned HTTP 200
  and served the comparison; the user checked it and said it works. Production
  was not promoted.

## 2026-09-27 — UI integration and main deployment

- The user authorized integrating the secondary model's accepted UI updates into
  the accepted QBank study build, reconciling with current `main`, and promoting
  the whole production. The two code changes add per-destination identity to
  More/Quick Revision lists and metric-specific identity to completed test
  analysis tiles; they do not change question behavior or the home flow.
- Cherry-picked code commits `5e239fa` and `26b0a42`; merged `origin/main` to
  retain its current source-audit projections and runbooks. Integration branch:
  `integration/ui-canonical-main-20260927`.
- Local verification: `verify_project_memory.py` passed; `verify_local.py` passed
  70 checks; revision desk unit behavior/install passed. The whole-app vision
  unit check requires the CI generated-app transform position and is not a
  standalone local pass. Main commit `d4cf2edf4b1e4de29c0d5035c6047c684bac5fbf` passed full generated
  browser/PWA/APK/Android phone+tablet CI in run `36320714980`. The user-authorized
  exact-SHA release run `36321611129` passed its explicit SHA guard, regenerated
  and verified the app, built/verified the APK, and deployed production. Wrangler
  reported preview `https://ae11d530.nk-qbank.pages.dev` and alias
  `https://main.nk-qbank.pages.dev`; both aliases returned HTTP 200 and the
  deployed bundle contains the two UI changes. Later content comparison found
  the project root still serves its older deployment despite returning HTTP 200.
- The release run’s emulator job passed Android interaction assertions on phone
  and tablet (`ANDROID_INTERACTION_VIEWPORT_OK`, including native Back, force-stop
  resume, Practice/review/FSRS, PYQ CBT, timed-grid abandon, and CBT retake), but
  its final screenshot capture failed because the browser context closed. The
  preceding full exact-SHA run completed green on both devices. A second attempt
  hit the same post-interaction screenshot capture failure. Physical in-place APK
  upgrade/data preservation remains unverified; the `main` branch alias has
  the new PWA build, but the Pages root still needs its production branch fixed.

## 2026-09-27 — Correct the Cloudflare Pages root alias

- The user reported that the remembered root Pages domain still showed the old
  build. Content checks confirmed `https://nk-qbank.pages.dev` differs from
  both the current `main.nk-qbank.pages.dev` and `https://ae11d530.nk-qbank.pages.dev`
  deployment aliases. The similar hostname `nkqbanks.pages.dev` does not resolve.
- Cloudflare's Pages Direct Upload project had a production branch setting that
  the previous deploy did not update. The official Pages API requires updating
  `production_branch` for Direct Upload projects. The production workflow now
  PATCHes that field to `main` before uploading the exact approved release.
- Updated the release workflow to PATCH the Pages Direct Upload project
  `production_branch` to `main` before deployment. Full main CI `36324929838`
  passed; release `36325843382` updated the branch and deployed SHA
  `d43da3dbdaa639214d676b333152654568fe5ba9`.
- Verified the root, `main` alias, and preview
  `https://37799f47.nk-qbank.pages.dev` return HTTP 200 and share the same
  SHA-256 of the generated app response. The remembered spelling
  `nkqbanks.pages.dev` does not resolve; the configured canonical domain is
  `nk-qbank.pages.dev`. Physical Android in-place upgrade remains separate.
# 2026-09-30 — Approved study-tweak promotion audit

- User authorized promoting tweaks they confirmed work to main while keeping
  current image/explanation agents undisturbed. Used a separate clone and a
  new promotion branch based on main; no donor/canonical branch was changed.
- Notes and earlier accepted study features already exist in main. Recovered
  the all-bank question-finder runtime and validation delta from
  `20cd811`. The user then explicitly confirmed all later candidates except
  tap/haptic feedback: included account reset/switching, Practice correction,
  and Home/result refinements. Excluded the bundled haptic/latency candidate
  and all content/image changes.
- Product `f9b0d0145f49aaffab7fcca6d9da78b507905048` passed all 74 local
  checks, Engineering `36733960874`, and full browser/PWA/APK/Android
  phone+tablet run `36733869611`. Notes, Continue Practice, exact-ID search,
  correction, Home/result, and packaged regressions passed. Preview:
  `https://9629afb2.nk-qbank.pages.dev`.
- Promoted through PR #78 by fast-forwarding main from `971bd55` to the
  verified product plus a documentation-only `[skip ci]` handoff. No runtime
  code changes occur after the certified product. No production dispatch,
  existing branch deletion/update, or other agent workflow cancellation.
  Physical APK upgrade/data-preservation acceptance remains separate.

## Canonical integration history retained from image trunk

## 2026-09-28 — Manual Marrow Biochemistry image batch staged

- Resumed the claimed `manual-biochem-ch25-28-20260928` batch from live canonical `14e455e`; kept the separate Physiology Ch3–7 ledger claim intact. Integrated stable source references across Ch25–28: 16 PASS, 5 held for focused review, and one Q27 Q5 source-metadata invalid adjudication; all 22 references are tracked. Coverage now reports Biochemistry 110 raw / 108 effective / 87 released / 2 invalid / 8 tracked-unreleased / 13 untracked / 31 visual text cues.
- Local image validator/release, progress and coverage checks, image tests and `verify_local.py` passed before this continuation. Exact-head CI and canonical reconciliation remain pending.
- Discovered the first staging helper had produced region crops with Poppler on Termux, contrary to the repository's Ubuntu-only `marrow_images.py render-region` rule. Added an Ubuntu build step that renders the eight exact checkpoint regions and uploads a manifest plus source crops for review. Do not call this batch complete until the bytes are replaced/adopted from that CI artifact and the full exact-head build passes. Production remains untouched.

- Follow-up: the first full run `36415735858` stopped in the new artifact wrapper due to a path-discovery assertion (no app packaging or preview). Fixed the wrapper; the exact-head Engineering run `36415941547` passed. Full build `36415941717` rendered and uploaded all eight Ubuntu crops. Inspected each crop, replaced every non-JPEG local render's original/production bytes and content-addressed ID from that artifact, and regenerated runtime metadata/progress/coverage. Exact candidate CI on the adopted image bytes is still required.


## 2026-09-28 — Biochemistry Ch25–28 image batch partially integrated

- Exact product commit `87a572486b28f1644ad7d78b51fca10ca099f6a9` passed candidate Engineering `36416657111` and full Android/PWA/browser/APK/package/emulator run `36416656845`; the exact same SHA fast-forwarded to canonical and passed canonical Engineering `36418451083` plus full run `36418451115`. The packaged phone/tablet emulator interaction regression passed. Fresh 320px, standard phone, 150% text, and tablet UI captures were inspected; Android screenshots and the eight source-region render artifact are retained in CI artifacts. Preview `https://fdfaf659.nk-qbank.pages.dev` and the feature alias returned HTTP 200. Production promotion was skipped.
- The range remains **open**: 16/22 source refs released, five tracked readability/source-fidelity holds, and one exact Q27 Q5 invalid-metadata adjudication. There are no untracked references remaining within this claimed Ch25–28 range. The separate Physiology Ch3–7 batch remains claimed and must refresh shared image state from the new canonical head before writes.

## 2026-09-28 — Resolve and release five Biochemistry image holds

- Reviewed the five former Ch25–28 holds against exact source pages, source crops, and native image tiles. All five retain original pixels and are SOURCE_LIMITED: Q25.26 has small inline labels; Q26.18's watermark crosses fine factor labels; Q27.2/Q27.3 have faint but readable expanded condition labels; Q28.27's watermark crosses some bond detail. The existing image viewer supports tap-to-expand and zoom. No source pixels or scientific labels were reconstructed or sharpened.
- Integrated product commit `ef969540171b3cb19d724a28f3adbf0fba42f5f7`. Full batch accounting: 21 source references released, Q27.5 explicitly invalid by exact metadata adjudication, no untracked or review-required references in Ch25–28. Biochemistry overall remains incomplete at 110 raw / 108 effective / 92 released / 2 invalid / 3 tracked-unreleased / 13 untracked / 31 text-cue items.
- Candidate exact-head Engineering `36425459384` and full Android/PWA/browser/APK/package/emulator run `36425386902` passed. The product SHA fast-forwarded to canonical, then canonical Engineering `36427679654` and full run `36427679667` passed on that exact SHA; packaged Android phone/tablet interactions and Marrow browser checks passed. Preview `https://27f74250.nk-qbank.pages.dev` and canonical alias returned HTTP 200. Production promotion was skipped.

## 2026-09-30 — Source-check Marrow Physiology nerve learner text

- User reported severe question/option "JSON leak" in Marrow Physiology of Nerve. Inspection of the deployed Marrow bundle and ED8 PDF pages 93–103 showed OCR debris in the stored Ch6 learner text, while the shared JSON-wrapper sanitizer and bank registration were active. The raw compressed ED8 source remains unchanged.
- Two nonoverlapping source-review passes authored fingerprinted display overrides for all Ch6 Q1–34 stems and four options. Q20 option C is corrected from imported `I` to source `II`; answer indices remain unchanged. Ch6 Q10's printed source itself has numbered choices without a matching table, which the override preserves.
- The Marrow importer now accepts the existing Ch5/Ch7 manifest and two Ch6 manifests with exact ID ranges, bundle fingerprints, and ED8 PDF hash checks. Static content tests pass over 2,711 questions / 27,898 learner fields; `verify_local.py` passed 51 checks. Full generated browser/PWA/APK and preview checks remain pending at this entry.
- A conservative symbol heuristic found residual source-review candidates concentrated in Physiology Ch9–12. Do not strip those characters globally or claim those chapters cleaned without PDF comparison.

## 2026-09-30 — Extend Physiology stem/option source cleanup to Ch9–12

- While the Ch6 canonical build ran, two workers took exclusive Ch9–10 (45 questions) and Ch11–12 (44 questions) ranges. They checked rendered ED8 pages 173–180, 198–202, 210–215 and 225–230 and produced separate fingerprint/PDF-pinned manifests, preserving source wording, choice order, and answer indices.
- Combined reviewed display coverage is now 186 questions across Ch5–7 and Ch9–12. Ch9 Q14's diagram remains image-owned; no diagram content was inferred. Workers reported no unresolved stem/option transcription ambiguity. This coverage does not establish cleanliness of the other Physiology chapters or explanation text.
- The importer, corpus test, browser verifier, and structure-audit input list explicitly include both new manifests with exact stable-ID scopes. Canonical Ch6 product `20b12fcc` passed Engineering `36662743310`; full run `36662743308` was still running while this follow-up was prepared. Full verification of the follow-up remains pending.

## 2026-09-30 — Resume source-image integration during text CI

- User asked to resume image integration while learner-text CI runs. Live canonical coverage is 1,186 released / 18 metadata-invalid / 228 unresolved source references of 1,432, plus 59 text-cue checks. These are source-reference counts, not question counts or a claim that every learner question should show an image.
- Preserved the separate Physiology Ch3–7 reservation (49 unresolved references + one cue). Explicitly transferred the remaining paused Wave 2 scopes into four exclusive ledger batches: Anatomy Ch1–59 (69 refs), Anatomy Ch60–63 (52 refs), Physiology Ch8–14 (52 refs), and Biochemistry Ch1–24 plus Physiology Ch15–43 (6 refs + 58 cues). Three worker slots are available concurrently; the fourth starts when a slot opens. No extra reviewer is assigned.
- The dirty old Ch56–63 worktree remains a read-only donor of unfinished source work. Workers use fresh worktrees and validate their own scope; root serializes stable-ID registry/asset reconciliation and monitors the pending text CI. Ch6 browser text checks and build/deployment job passed; packaged Android interaction job was queued. Ch9–12 follow-up remains in full CI at `a6f2bca1`.

### Text CI integration follow-up

- Ch6 full run `36662743308` completed successfully, including packaged Android interactions and preview deployment. A fresh HTTP 200 fetch of the canonical feature alias matched all 34 reviewed Ch6 stems/options in its 2,711-question Marrow envelope.
- Ch9–12 Engineering `36663959324` passed. Full run `36663959370` stopped at the browser verifier on Ch9 Q12: reviewed source option `Cl-` renders as `Cl−` through the existing shared scientific formatter. The source content is correct; the verifier now computes its expected text through that same formatter rather than requiring the unformatted charge glyph. This is a targeted response to the reported CI failure; full retry remains required.
- Retry product `232f0182f26c891bbe459e9c9472816db7fa796f` passed Engineering `36665702451` and full generated browser/PWA/APK/package/Android phone+tablet run `36665702481`. A fresh canonical preview HTTP 200 fetch matched all 186 reviewed stems/options in its complete 2,711-question Marrow envelope. Text cleanup is build-verified and deployed to preview; production promotion and physical acceptance remain separate.

## 2026-09-30 — Resume image workers B/C integration

- Reconciled worker B `dc488f12` (Anatomy Ch60–63: 51 released / 1 invalid) and worker C `18766fd8` (Physiology Ch8–14: 19 released / 33 invalid) by stable-ID deltas; preserved unrelated text cleanup and images.
- Both workers passed release/progress/coverage and 51 local checks. Root found no conflicting registry/asset changes and regenerates shared derived files; source review was not repeated.
- Worker D started its exclusive Biochemistry Ch1–24 / Physiology Ch15–43 range after B freed a slot. A continues Anatomy Ch1–59; external Physiology Ch3–7 claim remains reserved. Canonical CI/preview verification pending; production deferred.

## 2026-09-30 — Anatomy Ch1–59 source checkpoint

- Worker A `0243a614` resolved 68 of 69 assigned refs: 64 released, four source-invalid; Ch45 Q4 is held because source marker is absent. Two corrected-page question assets are released with truthful citations.
- All local checks passed after restoring existing registry ordering and retrying the sole failed image test. Root integrates stable-ID deltas; full canonical CI pending.
- First image checkpoint `a656edd1` is live: metadata bytes matched canonical and a sampled new image matched its SHA-256; build/browser/APK packaging passed, full Android interaction run 36670768102 subsequently passed. Worker B resumes 29 unmodified Biochemistry cue questions after A frees the slot; C handles Physiology tail cues, D handles six known refs and cue architecture. Production remains deferred.

- Anatomy checkpoint `e3cef56d` passed Engineering `36673442104` and full browser/PWA/APK/Android `36673441905`; canonical preview metadata matched exactly (1,051 distinct visual-owning questions).
- D final `997f0c1f` passed normal release/progress/coverage and the targeted stale-progress retry; root merged four images, two invalid adjudications and two no-visual cue records. Combined regeneration waits for B/C cue commits. C source coverage closes 32 cue-derived refs; B reviewed 28 real cue questions plus Ch17 Q14 source omission.

## 2026-09-30 — Four-worker image phase final integration

- Integrated C tail `34b893fd` (32 source refs / 27 closed cues) and B tail `20cc85bb` (28 source refs / 29 closed cues), preserving D’s six-ref/two-cue checkpoint and all earlier text/source work. Both tail workers passed all 51 local checks; no source review was repeated by root.
- All 237 assigned items are accounted: 236 resolved, one held (Anatomy Ch45 Q4 lacks required source marker). B documents Biochemistry Ch17 Q14’s absent source teeth image as an omission. External Physiology Ch3–7 still owns 49 unresolved refs plus one cue.
- Exact source cue reviews add 60 source-derived reference rows with pinned PDF hashes/provenance; actual continuation pages remain explicit, and wrong roles/orders/pages or unreleased bindings fail closed. Root regenerates combined outputs and pushes mandatory canonical preview CI; production remains deferred.

## 2026-09-30 — Final image checkpoint verified and live

- Product `d0e76fcc` is dual-green: Engineering `36678220234`, full browser/PWA/APK/package/Android phone+tablet `36678220258`. Canonical preview metadata equals committed release bytes; new Biochemistry Ch23 Q9 union image bytes match the content-hash filename.
- Final source coverage: Anatomy 1,012 released / 15 invalid / 1 held of 1,028; Biochemistry 133 released / 5 invalid / 0 pending of 138; Physiology 239 released / 38 invalid / 49 pending of 326. Global 1,384 released / 58 invalid / 50 pending of 1,492, including 60 cue-derived refs. 58 of 59 cues reviewed; remaining cue belongs reserved Physiology Ch3–7.
- 1,107 questions carry 1,449 released bindings (347 question / 1,102 explanation). Owned 237-item phase resolved 236; source gaps remain explicit (Anatomy Ch45 Q4 marker, Biochemistry Ch17 Q14 teeth image). No additional source review, physical acceptance or production promotion.

## 2026-09-30 — User-directed full remaining image reconciliation

The cloned checkout was main with an outdated coverage ledger; the initial
1,243 outstanding-reference report was corrected after fetching canonical.
Canonical af7e0dff has 1,384 released, 58 invalid and 50 unresolved references,
plus one Physiology cue. The user explicitly directed the primary agent to
integrate all validated images and begin the unreviewed remainder without
per-batch full preview builds. Physiology Ch3–7 ownership is transferred.
34 donor references were exact-ID/hash/provenance reconciled; the Q20/page-149
proposal was excluded after direct source review found it belongs to Q19.
Fourteen ambiguous references and Q5 Q6's cue were source-reviewed; six
continuation-page corrections remain outside immutable imported source.
Q6 Q10's numbered question image is missing from source and remains held.
Ubuntu source extraction and the combined full preview/package build are
pending; no canonical or production release is claimed at this checkpoint.

Final source reconciliation: 34 historical references were accepted with exact
identity/provenance/stream checks; the excluded Q20 proposal was corrected by
direct source ownership review. Twelve of fourteen ambiguous references are
released, one duplicates an already released Q11 image, and Q6 Q10 is missing
its source question diagram and remains held. Q5 Q6 adds two exact native
source panels. Six metadata page errors have exact reviewed correction entries.
Source extraction runs 36693009335 and 36694166456 passed. All seven generated
composite/masked/Flate crops were inspected; Q3 Q13 was widened for its heading.
Totals: 1,413 released / 79 invalid / 2 held of 1,494; unresolved cues=0.
All 51 local checks passed, with the single stale-progress failure corrected
and the image invariant test rerun successfully. New phone/tablet learner
checks cover every freshly reviewed question and question/explanation timing.
Full combined canonical CI/preview remains pending; no production promotion.

## 2026-09-30 — Final bounded question-completeness pass

Parallel source review disposed of 238 unique IDs from the 5,397-question structural
scan (226 initial plus 12 supplements): 66 contextual reconstructions, 13 exact source
repairs, 126 already complete (52 ordinary/74 owned visual), and 33 underdetermined
source omissions. Integrated 79 repairs: 73 text/table/key contracts and six native
question images. Omission gates include ANAT62Q6. Source-backed text replacements
recover missing visual clues without fabricated pictures or diagnosis/answer leakage.
The accepted pinned ledger/compiler targets the shared presentation core; raw imports
remain immutable. Final missing-question-visual screening supplements the structural
queue. Gold explanation disclaimers were aligned with supported reconstructions.

Image ledger: 1,500 references / 1,419 released / 79 invalid / two archival holds /
zero unresolved cues; runtime 1,486 bindings / 1,306 assets / 1,128 questions.
Ordinary builds now skip optional archival source-region sheets (roughly 1 GB),
with explicit workflow input retaining regeneration. Prior checkpoint 7f326e61 full
run 36695040994 failed an ambiguous Muscle Physiology I locator matching II; exact
chapter selection is fixed. Final combined CI/preview remains pending; no production
promotion or new physical-device/user acceptance is claimed.

### Final residual review supplement — 2026-09-30

Eight additional visual-cue source checks and eight notation/glyph source checks
bring the bounded pass to 254 source-reviewed questions: 74 contextual/15 exact
repairs (89 total: 81 display contracts and eight native question images), 132
already complete (53 ordinary/79 visual), and 33 source-omission gates. The 114
compiled display entries pass source checks across four variants. Current CI queue
combines structure/glyph/runtime-question-visual scans and requires reviewed
dispositions; all 197 remaining heuristic candidates have review evidence, zero
unreviewed. Anatomy45Q23 and Physiology37Q9 add native question owners; the latter
uses complete graph JPEG object1775 instead of the explanation crop containing
clipped neighboring prose. Existing explanation PNG is preserved. Expected image
coverage becomes 1,502 references/1,421 released/79 invalid/two archival holds/zero
cues, subject to final regeneration confirmation. Prior local52checks passed before
these residual additions; final combined CI remains pending. No production claim.

### 2026-09-30 — Combined completeness browser follow-up

- Product commit `abf68b0607ee78667621a049ef557df5d55b0ad4`: Engineering Gate `36727678337` passed. Full run `36727677940` passed source/generation checks, then failed the older final-image browser verifier because it attempted to answer now-gated Physiology Ch6 Q10.
- Adapted that verifier to assert the exact source-omission notice, absence of answer buttons, retained released bindings, and package checks for gated owners. Ordinary image owners retain before/after-answer and viewer checks. Added new completeness browser evidence directory to artifact collection. Rerun required before preview/build verification claims.

- Follow-up run `36729022407` on `2909a9f8bb7443817dc5d14911a44c0cf866e3c9` passed Engineering `36729022391` and all 26 final Physiology image viewport cases. It then found an old Anatomy Ch6 Q2 browser assertion expecting dotted plain-text labels; the new semantic table correctly separates labels and cell values. Updated that assertion to verify the exact four table labels/values, and fixed a pre-initialization table-variable reference in the updated glycogen browser test. Browser checks now all run independently once dependencies succeed; the Marrow entrypoint aggregates all seven regressions. Any failure still blocks packaging/deployment. Final combined run remains required.

- Run `36730588131` on `a43e13fae313ca580ac767dcf5de3bc214a6b1eb` collected the independent browser checks: all seven Marrow browser regressions, populated table, matching/glycogen, Continue Practice, interaction integrity and PrepLadder visual/fullscreen checks passed. Two assertion incompatibilities remained: hygiene expected ordinary options on four exact approved omission gates, and the new completeness verifier queried buttons after answer feedback had replaced them with static option rows. Adapted both to assert the intended semantic gate/result rows. Content repairs are unchanged; full rerun required. Confirmed regenerated source/image counts and final 52-check local pass in state/strategy; corrected historical inventory/ownership drift.

### 2026-09-30 — Final completeness release certified

- Product checkpoint `de9c415cef4915d5b20a42abc9f2299a8595b173` passed Engineering `36732893469` and full run `36732893814`, including both build and Android phone/tablet emulator jobs. Preview `https://74f04894.nk-qbank.pages.dev` deployed; production promotion skipped.
- New completeness browser: 114 accepted contracts / 228 phone-tablet runtime checks / eight recovered source images; all gates, representative tables/text/keys and real answer interactions pass. Hygiene and all seven Marrow regressions pass; final-image browser 26 cases pass; Practice/interaction/PrepLadder fullscreen, APK syntax, offline bytes and packaged product contracts pass.
- Live preview independently verified: exact released visual metadata, all 114 compiled contracts, 33 deliberate gates, and exact source SHA-256 for eight recovered native image URLs. No reviewed/recoverable images await integration. Runtime: 1,306 released assets / 1,486 bindings / 1,128 owners; source inventory: 1,502 refs / 1,421 released / 79 invalid / two archival gaps / zero unresolved cues.
- User reports substantial improvement in a Physiology chapter, accepts disabling incomplete source questions and explicitly defers recovery to later. This is scoped preview feedback, not a complete physical/source audit of every question. Bounded 254-case pass is complete: 89 repairs / 132 already complete / 33 documented underdetermined omissions.

## 2026-09-30 — Completed image promotion preparation

- User authorized promoting all completed image integrations to main. Merged
  canonical `81822e4` (verified product `de9c415`) into isolated main-based
  `feature/marrow-image-main-promotion-20260930` from main `f0073c4`.
- Preserved approved account/study features and all their regression gates.
  Excluded the independent Biochemistry Ch14 Q1–Q8 explanation batch and
  regenerated main inventory at 662 enhanced / 2,049 pending / 2,711 total.
- Completed image registry/coverage and attached source-completeness recovery
  are retained exactly. All 75 local checks passed. Fresh combined full CI
  is required before main promotion. Existing branches remain unchanged.
- Details: `docs/COMPLETED_IMAGE_MAIN_PROMOTION_2026-09-30.md`. Production
  deployment and physical APK acceptance remain separate.

## 2026-09-30 — Completed images verified and promoted to main

- Exact combined product `a7f1be5176538cecda350511dd1d2a74b1ec9955` passed
  75 local checks, Engineering `36738373712`, and full browser/PWA/APK/Android
  phone/tablet run `36738347129`. Image metadata matches final canonical
  exactly; approved main study owners remain unchanged. All 114 completeness
  contracts passed 228 runtime cases, final Physiology imagery passed 26
  viewport cases, and notes/search/correction/Continue Practice passed.
- Preview: `https://001e687e.nk-qbank.pages.dev`. PR #79 promotes main from
  `f0073c4` by fast-forward to this verified product plus a documentation-only
  `[skip ci]` handoff. No runtime change follows the certified product.
- Independent Biochemistry Ch14 Q1–Q8 explanation rollout and tap/haptic work
  remain excluded. No worker branch was changed/deleted or run cancelled.
  Production deployment and physical APK/data-preservation acceptance remain
  separate. Future content work must preserve the combined main runtime.


## 2026-10-01 — Revision navigation and count-focused visual refinement

- User requested calmer study cards, Anki-style visible due/missed counts,
  Revision replacing the FSRS tab, and preserved FSRS graphs inside Revision.
- Extended the existing revision transform/core: neutral card borders/titles,
  small semantic icon/count colors, quiet More rows, global Home counts,
  primary Revision destination, scoped review forecast, existing FSRS/settings
  links, and active Revision state throughout FSRS subpages.
- Retained the all-bank pool logic, random 20-question samples, cap/rollover
  behavior, old route, shared Practice engine and persistence/source contracts.
- Updated behavior/browser checks for global versus scoped counts, cap/rollover,
  graph scope, all four launches and responsive navigation. All 75 local checks and the generated product contract pass. The Revision
  browser and required Pause/Home/Continue regression pass against an updated
  copy of the certified main generated baseline. Full CI initially caught two
  navigation renderer templates; the revision transform now replaces the
  existing renderer and the single-navigation contract passes. Candidate CI
  still establishes full APK/PWA verification; no physical acceptance claimed.


## 2026-10-01 — Add connected Home streak and milestone fire

- During Revision review the user liked the screenshots and requested a more
  motivating animated Home streak. Added the work to the same candidate/PR.
- The existing Home owner now renders connected adjacent studied days, broken
  colored links at gaps, a clear today ring, a custom SVG flame and soft glow
  that intensify at 3/7/14/30 days. Empty streak is a quiet ember. Gentle sway,
  inner flicker and milestone sparks are CSS-only; reduced motion is static.
- Existing `currentStreak` and `studyDayKeys` remain unchanged. No new study
  counters, stored rewards, timers, or persistence/sync model.
- Milestone/connection unit behavior, all six visual states at 320/390/889px,
  reduced-motion browser assertions, generated single-nav contract and the
  required multi-question Pause/Home/Continue regression pass on the updated
  certified generated baseline. Candidate CI still establishes full build
  verification; physical review and production remain separate.


## 2026-10-01 — Replace rejected amber streak with liquid violet motion

- User rejected the amber treatment and clarified the week strip should feel
  like water moving from today toward the next dot, without celebratory notices.
- Replaced warm card/rail coloring with the app's blue/violet language, liquid
  gradient flow across studied links and a stretching/receding frontier at today.
  Future markers stay neutral and semantically upcoming. The larger flame has
  independent outer/inner/core motion, aura and rising embers; milestone scale
  and energy grow, with all motion disabled by reduced-motion preference.
- Captured six seconds of actual rendered movement as GIF/MP4 under local
  `build/ui-checks/`. Read Duolingo's official streak habit/milestone motion
  posts for inspiration; retained this app's own visual theme and study model.
- All 75 local checks, tier/responsive/real-motion/reduced-motion browser checks,
  generated product contract, and local source-hygiene browser pass. Earlier CI
  had a gate probe sample DOM before visibility; the probe now awaits the
  existing source-gate notice, still failing on a missing gate. Source behavior
  and content remain unchanged. Full latest candidate CI must pass before
  claiming build verification; previous emulator capture failed during a PDF
  screenshot after its underlying PWA/APK build succeeded.


## 2026-10-01 — Certify the Revision and liquid Home streak candidate

- Product `d3247ca63d3db3f99fa9310be4c399dde0dd449a` passed all 75 local
  checks, Engineering `36838440726`, and full generated browser/PWA/packaged
  APK/Android phone+tablet run `36838433115`. Pause/Home/Continue, source
  hygiene, CBT, native Back, force-stop resume and source-PDF rendering passed.
- Preview `https://ca26da11.nk-qbank.pages.dev` returned HTTP 200. Its deployed
  HTML passed the full Revision/streak browser suite; direct live-browser checks
  passed animated Home, Revision navigation, and FSRS graphs with no page errors.
  Inspected full-CI Home and Android phone/tablet evidence. Local six-second
  motion GIF/MP4 records actual rendering, using seeded demonstration days.
- PR #80 remains a draft for user visual review. Main/production are unchanged;
  physical-device acceptance remains separate. This documentation-only
  `[skip ci]` handoff retains the certified product SHA above.


## 2026-10-01 — Patch unresolved mistakes and editable FSRS ratings

- User accepted the Revision/streak preview, requested an FSRS investigation,
  then authorized the recommended patch. Reproduced 24-question Biochemistry
  Practice and timed CBT: successful follow-up correctly scheduled reviews,
  but historical-wrong filtering retained resolved mistakes. One-shot ratings
  could not be changed, and stale checkpoints restored committed pending IDs.
- Mistakes now uses the latest active answer independently of FSRS eligibility.
  Saved Practice/CBT follow-up excludes corrected original misses and shows
  correction status, retaining original scores and topic analysis.
- Correct-answer rating controls remain visible and show the saved selection.
  Immutable amendment events replay the same retrieval at its original time;
  they sync through existing attempt envelopes and live outside answer history
  to avoid extra reviews, score counts or study days. Undo restores a prior
  grade; edits/Undo retain transactional rollback on failed persistence.
- Checkpoint merging honors explicit pending removals and rejects committed
  IDs. New generated-runtime browser coverage exercises 24 questions, grade
  changes, stale merge, peer revision delivery, reload, historical scores and
  a subsequent miss. Local/generated/browser checks pass on the updated
  certified baseline; full exact candidate CI remains pending.

- Certified patch product `4a14b0cfe8f231da0026fc5d621c1ebaf26fcc84`:
  75 local checks, Engineering `36875631994`, and full generated browser/
  PWA/APK/Android phone+tablet `36875623643` (attempt 2) pass.
  Pause/Home/Continue, persisted rating edits, correction queues, saved scores,
  native Back, force-stop resume, source PDFs and packaged contracts pass.
- Preview `https://f4e2534b.nk-qbank.pages.dev` passes the full deployed-HTML
  FSRS correction regression and direct live phone/tablet rating/reload/
  Revision/FSRS checks with zero page errors. Rating screenshots were checked.
- Initial Android evidence showed a Pixel Launcher ANR overlay; rerunning only
  that job with the identical APK passed both devices. No product change was
  made for that environmental failure.
- PR #80 stays draft; main/production unchanged. Physical acceptance remains
  separate. Final documentation was written through GitHub while the local
  workspace was offline; fetch the branch before subsequent local work.



## 2026-09-30 — Parallel Luna explanation refinement wave

User authorized parallel Luna authoring at suitable effort and combined release verification. Three high-effort Luna workers audited disjoint batches; the primary recovered PR75 Anatomy Ch11 donors and reviewed source-detail retention. Restored omitted mechanisms/details and qualified unsupported absolute wording with provenance. PR76 Biochemistry Ch14 Q1–8 is already canonical/live and must not be double-counted.

Candidate source inventory rises from 670 to 753 enhanced, pending 2,041 to 1,958: 56 Anatomy / 15 Biochemistry / 12 Physiology across 11 bounded chapter batches. Nine previously approved Biochemistry entries receive emphasis-only fixes and no count increment. Four Physiology source placeholders become populated reviewed display tables, including a transmitter-row continuation on page 220. Exact PDF/hash/page metadata pins table ownership despite inaccurate imported explanation-page associations. Raw sources and 33 omission gates stay unchanged; three missing-list Biochemistry items remain excluded from enhancement. Four medical interpretation caveats remain explicit.

Added contracts for exact reviewed content/source ownership, baseline preservation, no duplicate counts, reconstruction schemas and verbatim emphasis. Browser verification compares all 92 touched runtime configs on phone/tablet and exercises representative answer/distractor/FSRS/table surfaces. Single combined full CI/preview is pending; no new build/physical acceptance or production promotion claimed at this checkpoint.

Historical image handoffs removed from current STATE after final completeness release (these pending/count statements predate verified de9c415c):

- Verified canonical source-reference coverage at d0e76fcc: Anatomy 1,012 released / 15 invalid / 1 held of 1,028; Biochemistry 133 released / 5 invalid / 0 unresolved of 138; Physiology 239 released / 38 invalid / 49 unresolved of 326. One reserved Physiology cue remains. Active 2026-09-30 ledger transfers paused Wave 2 ownership into four nonoverlapping resume batches (69, 52, 52, 64 items); Physiology Ch3–7 remains separately reserved.
- Physiology Ch3–7 ownership transferred by the user on 2026-09-30 to the primary serial writer. Final source review and reconciliation from canonical `af7e0dff` are source-verified; the single combined full canonical preview/package build remains pending. Coverage is 1,413 released / 79 invalid / 2 source-held of 1,494 references; all text cues are resolved. Exact image source extraction passed Ubuntu runs `36693009335` and crop refinement `36694166456`. Biochemistry source visuals are integrated; Ch17 Q14’s promised teeth image is absent from source. Anatomy Ch45 Q4 lacks its source marker and Physiology Ch6 Q10 lacks its numbered question figure. Anatomy Ch62 Q6 is separately missing its numbered list in the original source (direct page-1188 review confirmed); no image is withheld for that question.

Local verification: 53 checks executed; the sole failure was the 150-line STATE limit, corrected by moving superseded image handoff lines into history. The memory gate was rerun successfully; all other source/behavior/JS checks passed. Compiled runtime map independently reproduces all 753 approved IDs. Generated tracked bytecode was restored before committing. Full generated-app/browser/APK verification remains pending.

## 2026-10-01 — Explanation release certification and resumed parallel queue

Checkpoint d4abce86068b4221e61e541c34dd29258de61cca passed Engineering 36742636966 and full Android/PWA/phone-tablet run 36742637191. The 83-question wave is deployed in https://e954d103.nk-qbank.pages.dev, bringing enhancements to 753 and pending to 1,958. Earlier handoff write was blocked by environment execution/connector approval restrictions.

Permissions restored for the integrator and Biochemistry/Physiology workers. No existing worker worktrees or new saved files existed, so created isolated worktrees at the verified canonical checkpoint. The Anatomy worker retained a stale runtime restriction; replacement resumes its reviewed Q15–18 source audit/draft. User requests all remaining explanations, Luna self-source review, exception-only integrator review and one combined build. The deterministic queue has 1,935 actionable IDs (914 Anatomy, 263 Biochemistry, 758 Physiology) and 23 already gated Marrow omissions. Existing 753 explanations and all source/answer guards remain protected. Additional workers are limited by available concurrent thread slots; reassign freed slots where useful. Candidate authoring/combined verification is in progress, not complete.

### Resumed integration checkpoint

Integrated existing worker commits without reauthoring: Anatomy 59 (493639f7, 5edf20e2, 27e61bf0), Biochemistry 64 (23461895), Physiology 26 (d0ed79f5). Source-worker validation passes all 149 newly integrated entries. Candidate inventory is 902 enhanced/1,809 pending; 1,786 actionable IDs remain plus 23 pending source gates. The latest wave manifest pins the partial checkpoint and explicitly lists unprocessed actionable IDs; its completion gate deliberately blocks full CI release until all actionable IDs are accounted for. Worker authoring continues in isolated worktrees. Existing 753 augmentation fingerprints and source/gate hashes are protected. Infrastructure passed all 54 local checks; full generated/browser/APK/preview verification has not run for this candidate. Source header-alias table normalization has a passing actual-source regression fixture.

- Continued existing worker commits: current unpublished integration checkpoint has 312 new validated entries / 1065 candidate enhancements, 1623 actionable remaining plus 23 deferred gaps. Latest wave source hashes, old augmentation fingerprints and gate ledger pass checkpoint validation with explicit incomplete state; full CI still requires complete actionable coverage. Anatomy table/figure ownership is preserved, and Physiology Ch13 Q11 now has a populated source-page/hash-pinned table. No preview push/build has occurred.

- User milestone reached and reported at 542 newly integrated/validated explanations (1,295 candidate enhanced). Freed Biochemistry worker reassigned to 252 Anatomy tail IDs and then 261 Physiology tail IDs with separate audits; primary workers have disjoint chapter boundaries. Subsequent merged authoring totals 647 new/1,400 candidate; checkpoint validation caught an Anatomy reconstruction status label, being corrected by its author. Exception review also caught a gonadal arterial variant explicitly supported by the retained native adrenal table; worker is correcting the rationale. No combined preview build/push yet.

- 2026-10-01 continued local integration: 710 new validated explanations / 1,463 candidate enhanced; 1,225 actionable remain plus 23 existing deferred gates. Anatomy status metadata and adrenal variant rationale corrected. Released source ledger hash is now checked against the earlier certified wave even when regenerating pins. Primary Anatomy and Physiology plus reassigned Biochemistry tail worker continue; no new preview deployment yet.

- Continued chapter checkpoints integrated and validated: 790 new / 1,543 candidate enhanced, 1,145 actionable remaining. User explicitly reaffirmed completing all explanations before one combined push/build. Anatomy primary through Ch27, tail through Ch55, Physiology primary through Ch19. No new preview triggered.

- Checkpoint advanced to 860 new validated / 1,613 candidate enhanced, 1,075 actionable remaining. Anatomy primary through Ch28 and tail through Ch57; Physiology drafting respiratory graphs/equations in Ch20. Source ambiguity handling preserves printed keys while avoiding false anatomical explanations. All work remains local pending full actionable completion.

- 2026-10-01 checkpoint: 1,027 new explanations integrated/validated / 1,780 candidate enhanced; 908 actionable remaining, 23 source gates unchanged. Biochemistry263 and Anatomy tail252 complete; reassigned worker starts Physiology tail261. Primary Anatomy315/662 and primary Physiology197/497 complete. User reaffirmed single final combined push/build, no partial deployment.

- 2026-10-01 continued checkpoint: 1,206 new validated / 1,959 candidate enhanced, 729 actionable remaining plus23 source-held. Primary Anatomy338/662, primary Physiology212/497, tail Physiology141/261. Latest pins/source/gates/baseline augmentation hashes pass; no preview push/build yet.

- Balanced untouched Physiology ownership: primary stops at Ch27 (332 total,120 remaining after212 complete); freed tail worker takes Ch28–33 (165) after Ch34–43, with separate middle audit. Completed work is not restarted.

- 2026-10-01 checkpoint: 1,385 new validated / 2,138 candidate enhanced,550 actionable remain. Biochemistry worker completed Bio263,Anatomy-tail252,Physiology-tail261 and continues untouched middle165. Primary Anatomy397/662,Physiology212/332. Duplicate Anatomy emphasis anchor corrected; worker validator now catches duplicate anchors locally. No push/deployment before full completion.

- Finished Physiology middle165 integrated; primary Physiology Ch22 added20. Rebalanced untouched AnatomyCh43–50 (137) to available tail worker; primary stops42. Primary Anatomy through38 now450/525. Authored integration1623new/2376candidate,312actions remain. Exception-only review caught false pancreatic A/D ambiguity: optionA is hypertonic, not isotonic; worker correcting rationale before release.

- Final balancing of untouched Physiology25–27 (69) to Anatomy primary after Anatomy through42 complete; primary Physiology stops24 with31 remaining. Both acknowledged. Previously authored content remains untouched.

- 2026-10-01 checkpoint1,698 new validated /2,451 candidate enhanced,237 actionable remain. Anatomy primary525complete now authors untouchedPhys25–27; primaryPhys232/263; tailworker authors Anatomy43–50. Pancreatic rationale corrected after actualoptiontext review, combinedchecks pass. One final build/push remains deferred until all authoringdone.

- Integrated all actionableAnatomy; checkpoint1,835new/2,588enhanced validates. Final100Physiology split17Ch23primary,48Ch25–26Anatomyworker,35Ch24&27tailworker. All confirmuntouchedranges anddisjointseparateaudits. No previewpush yet.

- 2026-10-01 checkpoint1,887new/2,640enhanced validates;48actions remain Ch25–26. FinalPDFexceptionreview recovered Ch27Q9 five-roworganflowtablefromp492 via existing orphan tableblock withPDFhash provenance;Ch27Q13actualfigure2D/2L vsD/L explains8x, sourcecontradiction resolved. Added narrow orphanblock/pagevalidator and regression/browserowner coverage; immutablebanks/gates unchanged. Full previewbuild awaits final48.

- Final1935-actionable authoring complete:2688enhanced/23deferred/2711total,zero unprocessed IDs. All55localchecks pass; final2orphan tablesCh25Q6/Ch26Q3 now rendered displayTables withsourceIDs/pages/PDFhash,completewave revalidated aftermerge. Ten tableowners recovered in thiswave. Existing753augmentation fingerprints,rawbanks,gates unchanged. Three explicit sourcecaveats remain inenhanceditems (Bio17Q22 missinglabs,Bio26Q15capping ambiguity,Phys32Q28fiberwording). One combined canonical push/fullpreviewbuild next; no newcandidate buildverification yet.

- Combined product08ded423 pushed: Engineering36841656512 passed; fullrun36841656565 failed in explanationbrowser onPHYSIO_CH23_Q018 selectiveemphasis beforedeployment. Rootcause: presentationtransform scientificformats text(H+ ->sup), but leavesanchorplainescaped. Narrowfix scientificformatsneedle identically. Actualrendererregression checksfailingH+,escaping,all2546authored displayconfigs including1935new; early inbothCIworkflows. All56localchecks pass; replacementbuild required. No source/explanationrecords changed byfix.

## 2026-10-01 — Completed explanation release and scientific-emphasis regression

Product `9d318f79d73d6f22a3c6f508e10f1fb243aea349` passed Engineering `36870646707` and full Android/PWA run `36870646652`, including phone/tablet Android WebView interaction, hardware Back, force-stop resume, review and FSRS checks. Preview: https://ac2f50ca.nk-qbank.pages.dev. Production was not promoted; physical acceptance is not implied.

All 1,935 actionable explanations from the initial 1,958 pending are authored and integrated: 914 Anatomy,263 Biochemistry,758 Physiology. Total2,688 enhanced /23 explicitly source-held /2,711. Complete-wave checks protect old753 augmentation fingerprints,immutable raw banks and unchanged answer gates. Ten source-reviewed explanation table owners were recovered, including three omitted table objects anchored to existing table-block IDs and original explanation pages.

Initial combined full run36841656565 failed before deployment on PHYSIO_CH23_Q018 emphasis: scientific formatter converted H+ to superscript HTML while anchor matching used plain escaped text. Fixed identical scientific formatting on text/needle, and added actual-renderer regression for the exact case, escaping and all2,546 authored display-text configurations. This regression runs early in bothCI workflows; all56 local checks passed. Replacement full browser suite passed3,870 exact runtime checks and562 rendered cases across phone/tablet. Live downloaded preview matches all2,688 approved configs exactly, includes corrected renderer and three orphan table recoveries; HTML SHA-256 bdc7702f8b9b6dc68b3ae1fbd6d7cd963baf6f2b274360c2b9eb158a3751c4f2.

Three enhanced items retain explicit source caveats (Bio17Q22 absent labs,Bio26Q15 capping ambiguity,Phys32Q28 fiber wording). All23 pre-existing pending source gates are deferred at user request. No actionable explanation work remains; do not restart completed workers. This final certification is docs-only with skipCI so it does not schedule another preview build.

## 2026-10-01 — User-approved combined main release

User approved explanation previewac2f50ca and runs1375(d3247ca6 liquid streak/Revision) and1378(4a14b0cf revision/FSRS fixes);1378descends1375. Integrated latest main/home-revision-hub with complete explanation branch, preserving both feature implementations and all2688 augmentation configs. Image coverage:1421released/79invalid/twoarchival gaps/zero reviewcues; not a literal all-source-reference completion claim. Added explicit approved-production commit-marker workflow to deploy only successful full main build artifact with exact commit/currentmain/APK identity verification and Pages production_branch=main. No unapproved automatic production releases; manual exactSHA flow remains. Combined localvalidation/buildpending.

- Main mergef286e555 passed79localchecks and Engineering36881025618. Fullrun1379/36881025495 passed explanations,Revision,editableFSRS andstudyjourneys, but UIcapture timedout waitingforanswerbuttons afterrandom all-bankCBTstart. That fixturecanselect intentionallygatedsourceitems; noactivequestion diagnosticwas saved. Changedonlycapturefixture toMarrowBiochemistry firsttopic andaddedactivequestion/session/visibletext diagnostics. CBTbuilderbehaviourtests pass; productgates/selectionbehaviour unchanged. Productionblockeduntilreplacement fullrunpasses.


## 2026-10-01 — Learning Insights implementation

User supplied phone/tablet analysis prototypes and requested all their learning dimensions in a scrollable responsive Insights screen. Built from combined main and reconciled its deterministic CBT screenshot repair18e4cd5. New owner/core/styles implement week/month/year browsing, same-elapsed comparisons, all-subject/bank scopes, paired outcome donuts, answer bars with interval details, study-time trend, topic/subject accuracy, actual spaced-review accuracy/due forecast, corrected-mistake recovery and module progress. Optional result sessionId metadata makes future timing attribution exact; legacy result matching avoids duplicating answer and session time.

During review, user explicitly removed Study Map and Topics to revisit, then required a top-of-page full-year heatmap. Calendar tiles show daily details, month labels, rolling/calendar-year selection, totals/longest run and phone scrolling. User approved its appearance and replaced fixed intensity buckets with continuous comparative count/maximum shade and glow, recalculated for displayed year/scope. Tests prove40/60 differ, doubling workload preserves relative color, and a new peak lightens earlier days. Local81 checks and four responsive browser journeys passed before the final heatmap steering; rerun final checks/CI. Continue Practice full generated regression passed. Existing medical data/images/explanations and five-tab navigation stay protected; Insights promotion is not authorized.

## 2026-10-01 — Approved combined production release completed

Product `18e4cd58a09f14169447dd7aaf13a6cc08971ceb` passed Engineering `36883870916` and full Android/PWA run1380 / `36883871119`, including Android emulator checks. The deterministic answerable-topic screenshot fixture passed. User-approved runs1375 and1378 features and all2,688 enhancements are merged into main. Full-build workflow_run production follow-up did not appear; a dedicated release-branch push deployed the existing verified artifact without rebuilding. Production run `36888530721` verified exact current-main/artifact/APK identity, set Pages production_branch=main and published https://3bbd46cc.nk-qbank.pages.dev. Root https://nk-qbank.pages.dev is byte-identical (HTML SHA-256 `f0f9bb3ce205c6f79ae024d5025ffcce8c977a0915dc178c5307c83be5145c2a`). Entire live2,688-entry explanation map equals approved configs; liquid streak, Revision and editable-rating markers are present. Main and content integration branch are synchronized with this docs-only release handoff; no new full build is required. Preserve23 source gates, two archival image gaps and422 PrepLadder source-comparison audit entries. This is user-approved production promotion, not a claim of new physical Android testing.

## 2026-10-01 — App-wide clarity pass with comparative Insights

The user supplied phone screenshots showing repeated page kickers/subtitles, definitions under obvious Revision labels, and excessive header gaps. They requested removal of noise across the app, and authorized promotion of the combined Insights/clarity candidate to main and https://nk-qbank.pages.dev after verification. The late deterministic clarity owner trims navigation-only markup, compacts main page headers, Revision queues, Home focus, FSRS settings and builders; counts/actions, safety warnings, save/sync states, subject/bank context and source questions/explanations remain protected. Insights now starts with title/controls and Activity, removes repeated chart instructions and promotional summary, and keeps metric definitions in collapsed help. Continuous heatmap intensity remains relative to the selected year/scope peak. Screenshot inspection and browser checks cover ten screens and two builders at320/390/820; all four populated Revision queues fit above phone navigation. Existing Continue Practice, missed-question/FSRS and Revision/streak browser checks pass. The previous94e1 build passed web/PDF/APK but Android tablet attempts lost a screenshot target and then timed out reconnecting WebView; neither is a certified final candidate. Full combined CI and production delivery remain pending. Current main release handoff ecf7906 was merged, retaining verified18e4 production content and release workflow.

## 2026-10-02 — Final clarity certification follow-up

Full candidate fce4277 run36894992491 passed source gates and earlier browser checks but stopped at verify_revision_desk_browser.py:181: the test searched for “Practice 1 mistakes” after the presentation owner correctly changed it to “Practice 1 mistake”. Update singular mistake/bookmark locators, rerun the whole journey and full candidate CI. Main remains ecf7906; user authorized promotion after checks pass. Earlier failed APK/Android attempts need not be rerun independently.

## 2026-10-02 — Canonical Insights/clarity release and analysis refinement

Certified product `1ba1635428a661c4e9c152e2e90d75b441c05b0b` passed feature full run36947218296, main full run36949193523 and both Engineering gates; phone/tablet emulator interaction checks passed. PR81 merged. Automatic production workflow did not start, so release-only branch `release/approved-production-20261002-clarity` pins that exact successful main artifact. Deployment36951774743 passed manifest/APK/current-main identity checks and published canonical https://nk-qbank.pages.dev. Root HTML exactly matches certified preview SHA25624ad5d627b94e25c9d6f79cbdc8ff73ec759f924ea8fde533d21c5d84cfb8737; fresh hosted390/820 contexts verified periods, relative intensity, reload and absent rejected sections. No physical-device claim.

User then requested contextual week/month/year chart labels, aligned donuts/bar labels, a compact test analysis with calm green/coral/amber outcomes, test-only subject/topic breakdown, honest score/accuracy and timing, and named repeatable mocks. New branch `feature/home-analysis-refinement` installs one late result owner, preserves Review/marked/correction/retake/module paths, and adds saved exact mock sets through durable state and per-entity sync/tombstones. Modules already have names and save/restart. Initial84 local checks and responsive320/390/820/1194 generated result/mock/alignment journey pass; final regressions and full CI are pending, so this refinement is not production-certified yet.

Latest user steering removes the top-right active-subject icon/text from the global header, including Test Analysis and Practice. The original whole-app header owner now omits the badge; source selection remains in the library and question context is preserved. Result screenshots are recaptured and the generated browser checks assert badge absence.

The user additionally requested removing the entire NK QBank global header outside Home to lift the content. The original header owner now returns empty markup on non-dashboard routes; Home retains its existing branding. This supersedes the badge-only candidate and requires fresh screenshots/full certification.

## 2026-10-02 — Interaction latency recovery and polish

- User authorized the excluded b143242/89f949e latency/native-owner work and a
  native-feel implementation pass without redesign. Recovered compatible deltas
  and added shared cancellable presses, committed in-place question mutations,
  restrained/reduced-motion motion and sheet focus/scroll containment.
- Local baseline CBT medians ~12.4 ms → ~4 ms. Responsive failed-save, editable
  FSRS, Continue, correction, study journey and result/mock checks passed.
  Ordinary navigation is silent; Practice has one outcome pulse. Full new
  candidate CI and production promotion remain pending; no physical haptic claim.
- Analysis/header run36953970794 passed build but Android disconnected during
  source-PDF element capture; requested unchanged-c662 failed-job rerun.
  Main/root still certified1ba. See docs/INTERACTION_POLISH_2026-10-02.md.

## 2026-10-02 — Certified interaction candidate promoted to main

Product a68e9c2d6e2b8f121b747c2aba53d9cc5ffeec75 passed feature full36956370295
(first attempt), both Engineering gates36956370263/36956374578, 87 local checks
and fresh hosted phone/tablet touch/Bookmark/Pause/Insights checks. Main was
fast-forwarded to the exact certified product; PR83 and ancestor PR82 are merged.
Main full36957980864 now verifies the official Android identity and supplies
the production artifact. Canonical root remains previous1ba until that run
passes and the exact artifact deploys; preserve main identity throughout deploy.
The isolated c662 run36953970794 also passed after its unchanged Android rerun.

### 2026-10-02 — User-reported press latency / gentle answer feedback

Main a68 is build-verified from feature CI, but the user reports its new interactions feel slower across the app. Hold canonical deployment while correcting shared110 ms state/release transitions and added route/question/sheet movement. A/B computed appearance confirms old answer colors persisted on the first frame; correction makes committed colors immediate with no transition. Preserve save/indexing/in-place improvements and rollback. User additionally requests subtle answer haptics: single7/9 ms browser pulses and native CLOCK_TICK outcomes. Fresh responsive/browser/native certification pending on `feature/home-answer-latency`; root still serves1ba.

The first latency correction's full run36959307370 caught a real pre-existing race exposed by faster clicks: a stale250 ms CBT cleanup closed a newly opened Review navigator. Reproduced locally, fenced cleanup to its submitted exam, removed legacy panel animation and added source ownership / generated300 ms Review survival checks. PYQ/mixed/history/Review/follow-up now pass on phone/tablet; fresh full certification is required. Superseded maina68 Android failed at WebView rediscovery after app reset, after its Pause/Back/multi-Pause paths passed.

## 2026-10-03 — Recover production promotion verification

User requested repair and rerun of the latest failed production candidate in V10.1. Main run36977682274 passed build, browser, content and packaged APK gates; Android phone passed, but tablet disconnected at the source-PDF locator screenshot. Replace only this element capture with the native viewport screenshot used elsewhere, keeping image readiness/contrast checks and requiring visible geometry. Fresh full main certification precedes promotion of the exact artifact. Production authorization comes from this user request; physical acceptance is separate.

All88 local checks, Engineering37088358732 and full main37088358628 passed at d1735d2129f9f53bccda036c08bce367d2de7542, including native phone/tablet paths and the fixed capture. Automatic deployment again did not start. Release branch release/approved-production-20261003-recovery pins this successful run and unchanged current-main commit; it additionally validates run conclusion/identity and compares live root/main HTML, service worker and runtime-config bytes to the downloaded artifact. Production promotion is authorized by the current user request.

Production artifact upload succeeded in37089858564, but the added live check was blocked by the site's default Python user-agent policy. A browser user-agent retry37090008945 confirmed all canonical-root bytes but exposed an older main preview alias, which is separate from production routing. Final verification reads Cloudflare canonical_deployment, requires environment=production / branch=main, and checks both canonical root and immutable production URL. Run37090193916 passed all deployment/routing/byte checks for full build37088358628 at unchanged maind1735d2129f9f53bccda036c08bce367d2de7542. Root HTML SHA-256=3fce9f7c07bf9c4721b1e58aa168bab76b0db8641cd9b2d908c46cbfe729fea9; service worker=f2a6e7b4a308dc60bc9880838b2c00c594402e70fff3df25916d46c94cb0a31b; runtime config=2f6ef42cd16f59ed73bc71201e46dff931f73a796911cdb9a5d41de90a160033. No physical-device claim. Final memory is preserved in a separate handoff branch to keep the production main/artifact identity unchanged.

## 2026-10-03 — Analysis colors, timing interpretation and PWA update identity

User requests clearer test breakdowns and Insights ranking bars, readable Review Solutions and investigation of notices after10–15s idle. Clarification explicitly preserves Practise missed questions in Test Analysis and removes the revision prompt from Insights only. Fixed outcome colors eliminate the actual defect where correct segments changed color at score thresholds; all outcome counts are text-labeled. Timing is a running count of questions within thresholds, so four short recorded questions correctly repeat four; labels, coverage and an all-under30s explanation now expose that meaning. Missing timing stays excluded rather than invented as zero. Native/CBT/Practice/saved-result data remain unchanged. Insights keeps score/accuracy ranking and gains clear fixed correct-answer fills while its revision prompt card is removed.

The update registration had no inactivity timer, but offered every waiting worker without comparing it to the network-first page already on screen. Build metadata and a worker version handshake now suppress same-build/unknown notices; real updates remain explicit, dismissible per tab/build and deferred during active study. Unit coverage verifies these cases; a real Chromium service-worker fixture stayed quiet16s and passed different-build/dismiss/reload/activation checks. Full source/rendering/candidate CI checks and preview pending.

All90 local checks passed. Locally patched certified production rendering passed responsive analysis, Insights and exact-set/mock tests at320/390/820/1194px; button and outcome checks read the final CSS cascade. Protected genuine multi-question Continue Practice, pause/no-skip, multi-paused sessions and analysis/review loops passed. Real Chromium worker installation stayed quiet16s and correctly handled same-build suppression, real-update dismissal across reload and explicit activation. These local checks do not replace the fresh ordered generated-app/PDF/APK/Android candidate run.

Initial full run37092081567 passed the new PWA lifecycle, analysis, Insights and protected-flow checks, but an additional app-clarity verifier still expected nine Insights cards. Update that stale expectation to eight and assert the revision prompt is absent. Its10-screen/two-builder local browser check passed at320/390/820px. Product implementation is unchanged; fresh full certification is restarted.

Replacement full run37092989586 passed the updated clarity and new browser checks but found the saved-CBT verifier coupled to the previous combined outcome label. Replace that assertion with individual labeled outcome counts and solid segment presence; preserve reload, retake exact IDs/comparison and missed-practice assertions. Local saved-CBT browser verification passes. Product implementation remains unchanged.

## 2026-10-03 — Impeccable interaction quality pass

User explicitly requests latest appropriate open-source Impeccable installed and used for Codex before further frontend work, an actual whole-app audit, restrained coherent interactions and no functional delay for animation. Installed official skill-v4.5.0 universal release and single Codex discovery copy/hooks; launcher context and deterministic scan ran. PRODUCT.md points to canonical product memory; DESIGN.md pins existing identity. Used technical audit, Operate, motion, craft floor and polish playbooks. Phone/tablet10-screen/Practice/grid audit identified full Practice repaint, filter focus loss, local mode replacement focus loss, dense heatmap tab traversal and small common controls. Preserve current executable haptic/press policy rather than inferring its exact values from earlier pending-correction notes.

Stage1 extends existing transactional paint callbacks after durable save: retain Practice question/stem/figures/header/options container, update locked answer rows and existing support/footer/FSRS dock, mount existing note editor and add plain outcome status. Scoring/answer/FSRS/attempt/save behavior is unchanged; full render remains the fallback. Source-contract and actual phone/tablet integrity/touch/rollback/rating checks pass. Stage2 keeps native Insights pickers and shell mounted while immediate data refresh retains focus, metrics disclosure and reading position; local analysis/topic/year modes restore focus/scroll. Activity keeps its compact year overview with one tab stop/spatial arrows/Enter details. Scoped44px targets, tabular numerals/caret and touch-hover restraint use existing CSS owner. New generated browser checks pass320/390/820/1194px and reduced motion, proving synchronous outcomes, retained nodes/pickers, correct/wrong locking and read-only analytics. Source90 checks and Insights/analysis/browser checks pass. Fresh ordered full CI/preview/native certification pending; production is unchanged and no physical-device claim is made.

Analysis candidate c4f590b2413de93c3c2b243232b0106cd440f160 passed both Engineering gates and full37093986785 including generated content/browser/PWA/APK and Android phone/tablet. Exact hosted phone/tablet checks passed at https://ee2927a6.nk-qbank.pages.dev; HTML SHA-256 afc9411ca72f451a0a7ae50eb19abb71046e01cfc25c3f474799bb0a85a21c02. PR88 is ready. Interaction product fdbbc2badc5a3839840ecb72b0e1de061908fd69 is stacked in PR89 and both fast gates37094947393/37094952595 passed; full37094947366 is running. Final source90 checks, responsive continuity and protected actual multi-session Pause/Continue checks passed. Production remains the October3 recovery artifact.

Interaction product fdbbc2badc5a3839840ecb72b0e1de061908fd69 passed full37094947366 after retrying a transient native Back-dialog driver check on the same packaged APK; both phone/tablet sequences passed. Exact hosted interaction/analysis/reduced-motion checks passed at https://0e7416d2.nk-qbank.pages.dev, HTML SHA-256 ed74e7238284419cf6e4c6ffda466b86eb6fc147b5374e95a1ef5c578a9b165d. PR89 is ready. No product workaround or weakened assertion was introduced for the transient failure.

## 2026-10-03 — Visual refinement with Impeccable

User additionally authorized visual identity/ratio/grouping/color comfort refinements while interaction CI ran. Applied installed layout/colorize/quieter/craft-floor/polish guidance after actual phone/tablet audit. Add one deterministic CSS owner after interaction polish, preserving every existing executable/source-content byte. Warm paper, quiet violet canvas, clearer labels, quieter Home focus, meaningful amber time, consistent borders/hierarchy, balanced intermediate-width Insights metric pairs and separate chart groups. Study viewport drops the hidden tablet navigation gutter and aligns question/options/recall/footer at740px. No new motion, data or behavior changes. New source byte-preservation and actual320/390/820/1194px contrast/geometry/long-copy/read-only regressions pass; existing continuity/reduced-motion/analysis/clarity/recall checks pass. Full fresh visual CI/preview/Android pending; production unchanged.

User then requested richer, less line-like icons throughout controls. Add a separate final shared glyph owner: existing recognizable geometry gains selective filled planes/stronger rounded contours, navigation grid gains rounded tiles and menu dots become solid. Subject/analysis glyphs share the treatment; recall brain gets subtle fill. No icon animation, network assets, data/action changes or source-diagram styling. Actual factories pass25 glyph names/four sizes/three subjects/fallback checks; rendered navigation/Practice glyphs and visual/interaction regressions pass.

Visual/icon product c6445527de29d6557cc32b9ad22073a6d4d5bd55 passed all93 local source/syntax checks, both Engineering gates37097235498/37097257022 and complete generated/PDF/browser/PWA/APK/Android run37097235503. Native phone/tablet passed Back/Stay/Exit, restart, same-session resume, three paused chapters, ratings and source rendering. Exact deployed source/CSS/glyph bytes and phone/tablet visual/contrast/geometry/long-copy/analysis checks passed at https://143b9176.nk-qbank.pages.dev; hosted immediate interaction and reduced-motion checks also passed. HTML SHA-256 d64674b722384c816687e37fa96de80f12b2c8f091a20c61ed9859f93445d38d. PR90 is ready, stacked on89/88; all three remain unmerged. A docs-only handoff records certification without changing the certified product/source metadata. Canonical production was re-fetched and still matches the recovered d1735d2 artifact SHA3fce9f7c07bf9c4721b1e58aa168bab76b0db8641cd9b2d908c46cbfe729fea9. No physical-device or aesthetic acceptance is claimed.

### 2026-10-03 — Impeccable study-flow continuity pass

User liked the certified visual/icon refinement and requested another UX/UI bug pass. Reproduced discarded unsaved notes, note editor hidden under the footer, rebuilding pagination and lost module-setting focus on actual phone/tablet surfaces. Fixed these within existing owners; temporary drafts are session/account fenced and explicit Save remains authoritative. Editing text is16px and Save retains violet identity.93 local contracts, phone/tablet draft/save/cancel/focus tests and320/390/820/1194px interaction/visual regressions passed; fullCI/hosted preview pending. See the dedicated study-flow handoff. No new production promotion or physical-device claims.

User then explicitly requested more audits/refinement before deployment. Cancelled initial candidate full37100662997 before preview and consolidated the additional Notes-origin/query fixes, step-heading focus, custom count validation and content-height review into the same PR91. Reproduced 0 advancing as one question before fixing it. Expanded real-browser tests cover failed saves, a complete Notes round trip,180 retained unique results and invalid/valid count transitions on phone/tablet; existing notes reload/review/delete and bank-isolated search/exam-guard regressions pass. Final full verification pending.

Study-flow product e9646cc9c5808b43c2d8bbdf21ffc9bba4644007 passed93 local checks, both fast gates37101565820/37101567831 and full37101565843 first attempt, including Android phone/tablet. Exact hosted flow/analysis/visual/reduced-motion checks passed at https://cd257e5f.nk-qbank.pages.dev; HTML SHA2567e40cc23dc2b89d09b4311d66c7d9f38d99616be8021e91a49d5a4bd2423ae8e. Additional40question grading/locking and touch-sheet recovery checks passed. Layout measurements were settled before judging the hosted long-copy footer check; no persistent obstruction was found. PR91 ready; canonical production unchanged. A docs-only handoff preserves the certified source/artifact; user requested continued auditing of other flows.

## 2026-10-03 — Return-flow audit following certified study-flow batch

User requested continuation. On `feature/home-return-flow-20261003`, inspected actual Revision/bookmark/search recovery and saved-test controls using installed Impeccable preservation/hardening guidance. Reproduced wrong bookmark return route and lost filter, lost checkpoint-only search origin, silent empty rename and keyboard removal focus loss. Batched scoped fixes with legacy/data/FSRS/guard regressions and permanent phone/tablet return-flow browser checks. Previous certified e9646cc/PR91 remains immutable; full candidate verification pending. See `docs/RETURN_FLOW_REFINEMENT_2026-10-03.md`.

Return-flow certification: product aced8f383af682834a91bcd64639d15f6df19d06 passed both Engineering gates37109357865/37109375136 and full37109357853 first attempt, including packaged Android phone/tablet. Hosted exact commit/core/style, return paths, rename failure/retry, removal focus, interaction/reduced-motion and visual390/820px checks passed at https://4e97ea33.nk-qbank.pages.dev; HTML SHA-25673217100cfc033769ba93df0f3859d98d2736851e8e67bc3f0bd73e0a65b5a2e. An initial hosted footer measurement preceded late layout settlement; network-idle/stable-height rerun and screenshot confirmed clearance without app edits. PR92 ready, stacked/unmerged; production bytes unchanged. Docs-only `handoff/return-flow-20261003` records certification without rebuilding the product. Physical/haptic acceptance unclaimed.

## 2026-10-03 — UWorld Biochemistry and continuous Revision pilot

User authorized Biochemistry-only reference integration, public search-engine
exclusion and continuous Revision queues. Canonical sourcebranch2cc0ea8 has
132 unique questions/729 PDF pages; originals/hashes preserved while importing
only Biochemistry into the refined return-flow product. Shared bank adapter,
A–H validation, original diagram choices, answer-gated explanation/source panels
and optional explicitly uncertain OCR reading aid implemented. Audit found
actual screenshot overlap/chrome despite ingest QA; rendered-source verification
found and repaired two explanation-page exclusions. Mistakes/Bookmarks now use
full eligible sets; Due keeps its daily limit/priority. Pause/Resume reuses shared
checkpoints; Finish counts answered work only. Crawler guards implemented with
explicit public-repository/access-control limits. Validation/certification pending.

### Revised pilot boundary: OCR text only

The user rejected the initial source-panel presentation, explicitly permitted
scrolling and prioritized iPad/desktop readability. They then directed OCR-only
integration now and a later Luna-agent validation of every question. The final
pilot removes PDF extraction/packaging and renders native text with a readable
measure, source-label emphasis and source objective.132 originals remain intact;
105 are structurally usable,27 missing-diagram records are reference-only and
excluded before scored pool selection. No completed medical fidelity review is
claimed. Targeted source/runtime and generated390/820/1194/1440px study checks
pass; certification and hosted evidence remain pending.

### OCR pilot certification

Product c7b505370b00f696b50ec2d81ea719283b8acced passes both Engineering gates
37128060474/37128062400 and full37128060483, including Android phone/tablet.
Earlier f0758b6/ea2c46c candidates failed the320px Revision geometry check;
short dashboard hints fix the regression while retaining the original assertion,
font sizes and44px controls. No failing check was relaxed. The native OCR
reading layout replaces the rejected panel prototype and was inspected in the
running app. Hosted https://690495d5.nk-qbank.pages.dev passes390/820/1194/1440px
UWorld and390/820px continuous Revision flows, plus real static/worker/PDF/Range/
HEAD crawler headers. HTML SHA-256 d833fdd0781061fe671c6689b344f1f53ef1748933f391134a5d725d9b066dec.
Production root independently remains3fce9f7c07bf9c4721b1e58aa168bab76b0db8641cd9b2d908c46cbfe729fea9.
PR93 stacks on92; the certified product branch remains unchanged. This docs-only
handoff preserves its exact build identity. Every-question Luna validation,
focused diagram/table recovery, physical acceptance and other subjects remain
outstanding. Workspace CLI credential expired; connected GitHub tools and public
read-only Git fetch remain usable.

## 2026-10-03 — UWorld reference refinement

User accepted prior pilot layout on phone/iPad/desktop and full Revision sessions,
then requested source cleanup, independent My UWorld navigation, source statistics
and clearer choice discussions. Six high-effort Luna batches reviewed132 records
against the supplied PDF; independent checks corrected OCR overlap and crop bounds.
Implemented source-pinned native documents, figures/tables, immediate per-option
percentages, legacy scope compatibility and ordinary-mistake provenance. One source
question remains held for an absent essential exhibit. All101 local checks and generated390/820/1194/1440px UWorld study flows pass,
including direct percentage placement, source figures/retry/zoom and native tables.
Full packaging and hosted certification are pending; production is unchanged.

The first full reference run37157432292 passed source/PWA image bytes and every
study/browser flow, then stopped on the UI capture's subject selector matching
both Biochemistry and its UWorld collection. Scoped that audit to My Subjects,
retaining all geometry/visibility/image assertions. A diagnostic audit initially
lacked its existing Marrow JPEG fixture; copying that fixture to ignored build/web
restores the original environment without changing app assets. The replacement
full candidate is pending. Restored the existing executable bit on the FSRS test.

## 2026-10-03 — Certified UWorld reference pilot

Product424e0ca8 passes101 local checks, both Engineering gates37158604008/
37158606814 and full37158603961, including Android phone/tablet. Actual hosted
390/820/1194/1440px UWorld flows pass at2f165b3a.nk-qbank.pages.dev; HTML SHA-256
9bc847becbabe6eb1cf9da681deaa808da1bc4bd1bb58762ab71a6fd48022c02. Source inventory,
184 offline paths, representative image hashes and crawler headers are verified.
Standard browser requests succeed where Cloudflare rejects the bare Python client.
PR94 is ready, stacked on93. Production's prior hash remains unchanged. This
handoff edits documentation only, preserving the certified product artifact.
No new physical-device or clinical acceptance is claimed; source gaps remain
explicit in the pilot document, and all other UWorld collections remain deferred.

## 2026-10-04 — Second UWorld collection

The user accepts the Biochemistry reference pilot's functionality, architecture,
percentages and objectives; device type for this latest acceptance is unspecified.
They defer explanation presentation changes and authorize one further collection.
Selected Poisoning & Environmental Exposure from source56fe817:33 questions/166
pages, complete JSONL and original PDF. Three Luna/high agents visually review
all items; root checks preserve source text, fix authoring schema/crop issues and
remove source percentages from a pre-answer question matrix. Shared typed/media
configuration and explicit two-collection registry preserve Biochemistry, while
A–I validation handles nine choices and linked stems retain independent context.
102 local checks and generated four-width flows pass including full-block
Pause/Continue, labs/graphs, CBT/review/modules and prior FSRS regressions.
Full CI and hosted certification remain pending. No production promotion or
physical Android/clinical certification is claimed. Details: UWORLD_SECOND_COLLECTION.md.

## 2026-10-04 — Certified second UWorld collection

Product795d94a9 passes102 local checks, both Engineering gates37165147978/
37165168319 and full37165147973, including packaged PWA/APK checks and Android
phone/tablet emulators. Actual hosted390/820/1194/1440px flows pass at
https://1b80a731.nk-qbank.pages.dev; HTML SHA-256
8df4bac9be93d1db712bc28e991caab936c9372f20df31296d98a3d44e97f9d9.
The combined165-document inventory has206 offline media paths; all184 prior
Biochemistry image hashes remain unchanged. Representative new media hashes,
crawler headers and the unchanged production hash are verified. All33 Poisoning
questions also pass an independent rendered walkthrough of29 tables/22 figures.
The hosted diagnostic uses a standard browser client header and the tools import
path; bare Python requests are rejected by Cloudflare. No product change was
needed for that diagnostic environment setup. PR95 is ready and unmerged,
stacked on94. This documentation-only handoff preserves the exact certified
product/artifact. No production promotion, physical-device acceptance or clinical
certification is claimed. Explanation aesthetics and other collections remain deferred.

## 2026-10-04 — UWorld and app-wide quality audit

The user confirms the second preview works and requests removal of redundant
UWorld collection footers and a broader Impeccable UI/UX/function pass. The
installed4.5.0 Operate/audit/harden/polish/craft guidance preserves the accepted
visual world. Three-size empty/populated screenshots and real control paths
reproduce inherited false topic taxonomy, reference-only Search returning to
blocks, incompatible bank filters, skipped later modal disclosures and small
builder targets. Narrow existing owners remove footers, use actual source blocks,
keep source references unscored/readable, filter them before scored search batches,
refresh compatible native bank choices without remounting controls, include native
summaries in modal focus and raise small builder actions to44px. No source/scoring/
FSRS/storage/sync or motion changes.102 local checks and UWorld/search/interaction
browser checks pass;78-screen confirmation has no page overflow/errors. Full
packaged CI and actual hosted certification remain pending; production unchanged.

A deeper keyboard check reproduces closed disclosures retaining layout boxes:
reverse focus stayed on Close. Full37183638634 is cancelled before preview delivery.
The shared predicate now excludes descendants of every closed disclosure while
keeping its own summary accessible. Forward/reverse/nested disclosure regressions,
102 local checks and repeated interaction checks pass. The replacement build is pending.

## 2026-10-04 — Certified UWorld and shared-app quality pass

Final product67a85ee3 (treeeceb16342a6e3d72473ad4b11435b1f532328e53) passes102
local checks, both Engineering gates37184200975/37184199171 and full37184199118,
including generated source/PWA/APK and Android35 phone/tablet emulator checks.
Actual hosted four-width UWorld flows plus phone/tablet Search and bidirectional/
nested disclosure focus pass at https://adf558ca.nk-qbank.pages.dev; HTML SHA-256
8d63e6f945826062ca4a422978093b1c693fdde8b29d62478fc65f454c3d2ce9. Hosted screenshots
confirm clean collection cards and intact source table presentation. All206 media
hashes/offline paths remain unchanged from the prior certified combined inventory;
representative hosted bytes and crawler headers pass. The first run37183638634
is intentionally cancelled and does not certify this artifact. Production HTML
remains3fce9f7c07bf9c4721b1e58aa168bab76b0db8641cd9b2d908c46cbfe729fea9.
PR96 is ready and unmerged, stacked on95. This docs-only handoff preserves the
verified product and artifact. No new physical-device/clinical certification,
production promotion, additional import or explanation redesign is claimed.

## 2026-10-04 — PDF-only Ophthalmology source extraction and integration

The user accepts taking extraction work into integration rather than preparing
JSONLs separately. Supplied JSONLs/PDFs remain reusable; Ophthalmology is explicitly
selected as the first PDF-only collection. Source56fe817 holds its pinned204-page,
45,046,309-byte original PDF. Three user-authorized Luna/high assignments visually
review all30 questions and source pages. Root owns source pin/page manifest,
canonical snapshot/typed schema reconciliation, crop/key/prose checks and the narrow
registry/CI integration. Original per-page OCR stays auditable; complete searchable
stems and ordered display stems have separate roles for inline exhibits.
Only Ophthalmology is added. Other supplied packages remain queued. The accepted
UWorld appearance and shared study/storage/sync engines remain protected. Source
review/full verification and hosted certification are in progress; production unchanged.

## 2026-10-04 — User authorizes preproduction audit and main-domain release

While Ophthalmology candidate4b23940 builds, the user explicitly requests a complete
UI/UX/function/security audit, confirmed fixes and promotion accessible through the
main domain. A fresh122-state browser capture precedes fixes. Confirmed issues:
account creation Back returns to sign-in and loses the email step; narrow Topics
clips the index action and crowds filter labels; dedicated FSRS offers an active
zero-card start action. Security review finds that completed Android starts still
expose the migration bridge/file access and private asset failures can fall through
to networking; hosted responses lack frame restrictions. The scoped repair branch
reuses existing owners and shared engines. Production remains the previous release
until the final candidate's full main CI and exact-artifact promotion succeed.

## 2026-10-04 — Audited UWorld release certified on the main domain

PR98 merges the accepted feature chain, source-reviewed Ophthalmology and scoped
UI/UX/security repairs. Production product 315cfcc passes 103 local checks,
Engineering 37191000202 and complete main 37191000207 including Android phone/
tablet emulators. Approved release 37192960486 verifies/reuses the exact successful
artifact and sets Pages production branch main. https://nk-qbank.pages.dev is live; HTML SHA-256 086b04f41fcf610af844b76652b7c6368392dc26d9bd8f609b258b2a6e77897b matches CI, and root HTML/config/
service worker/inventory/robots bytes match the immutable upload https://92774e98.nk-qbank.pages.dev.
All 283 UWorld assets/offline paths pass; previous 206 identities are unchanged.
Actual four-width UWorld/audit and phone/tablet Search/focus checks pass; source
PDF ranges, policy headers and browser frame denial pass. Certificate docs remain
a separate handoff so main retains the exact released product. No physical-device,
authenticated live-account or clinical acceptance is inferred.

## 2026-10-04 — Reproductive batch and scoped Continue Practice

User requests local integration of two collections before one combined preview,
with no production promotion. Supplied source56fe817 JSONLs/PDFs yield Male52
and Female81 questions across four blocks, all876pages reviewed in six Luna/high
batches. Reusable imported owner validates provenance while sharing the existing
presenter/media/study engines. Original imports remain immutable; Female1830's
six-option PDF correction uses an explicit pinned ledger. Native tables46,
figures306; root repairs289 crop bounds and confirms complete question exhibits.
Collection-specific icons replace DNA. Topics resumes exact-bank durable
Practice IDs/position/progress; Today’s Focus uses saved context rather than an
unrelated active session.104 local checks and existing320/390/820 Continue plus
new390/820/1440 Topics/Home browser cases pass. Combined five-collection browser390/820/1194/1440 also passes all133 new
questions; one full preview CI remains pending. Production315cfcc remains live. No physical-device or
clinical certification is inferred; report docs/UWORLD_REPRODUCTIVE_BATCH.md.

The combined preview candidate1b956851 passes Engineering37203647000 and
source media/offline plus UWorld/Continue browser stages in full37203646998.
Its timed-builder verifier falsely matches Male/Female using an insensitive
substring. Exact registry subject matching passes locally; verification-only
candidatee9a1c15/full37205213240 is published for the combined preview.
Production main-domain hash086b04f4 remains unchanged. Full corrected CI pending.

The deployed e9a1c15 preview passes actual four-width study flows and589
hosted media hashes/offline paths, retaining283 previous images; HTML d65c4ced
matches CI. Native verification hit Playwright's APK serialization limit before
app launch, then timed out. An isolated adb-streaming driver recovery reuses the
exact37205213240 artifact, checking its commit/APK/packaged HTML hashes without
rebuilding or deploying. Original full-run success is not claimed. Recovery
pending; production remains unchanged.

## 2026-10-04 — Reproductive preview and exact-artifact Android checks verified

Feature app e9a1c15 passes Engineering37205213243 and the complete build/package
job37205213240. Native installation hit Playwright's string limit before launch;
verifier33642325/recovery37208580256 validates the exact674756225-byte APK and
uses adb streaming without rebuilding or deployment. Phone/tablet native Back,
force-stop/multi-pause recovery, FSRS, CBT/Review and retake comparisons pass.
Hosted https://f0ec5f5d.nk-qbank.pages.dev passes390/820/1194/1440px study flows
for all133 new questions and589 image hashes/offline paths; prior283 identities
remain unchanged. HTML d65c4ced matches CI. Production086b04f4 remains unchanged.
The original full-run cancellation is recorded honestly; no physical-device,
live-account or clinical acceptance is inferred. A docs-only certificate keeps
all application bytes unchanged; no production promotion is authorized.

## 2026-10-04 — Explanation leakage, web-first workflow and Biostatistics starter

User reports Female Reproductive explanation leakage, suspects Male too, selects Biostatistics & Epidemiology next, requests Impeccable, and explicitly defers APKs. Investigated original failure:37203646998 had a Male/Female substring selector collision;37205213240 web/build passed but Android installer exceeded its single-string limit before launch on674756225-byte APK. Existing e9a1c15/3364232 fixes and exact-artifact recovery37208580256 already cover these failures. Current changes focus on verified source repairs and PWA-only default while preserving manual Android builds. Impeccable narrow Read/Operate refinement preserves incumbent typography/palette and source-native figures. Candidate records34 pinned display repairs and a10-question Biostatistics starter; source/CI/hosted evidence will be added after checks.

### Archived STATE interaction/analysis evidence

## Impeccable interaction quality — 2026-10-03

- Impeccable4.5.0 is installed for Codex in `.agents/skills/impeccable`; `DESIGN.md` preserves accepted warm paper/violet/amber, coherent two-tone icons, immediate in-place answering and restrained feedback. Certified interaction/visual/study/return-flow PR89–92 stack on88; their full builds and hosted checks pass. User accepts the subtle aesthetics. Preserve existing haptics, reduced motion, fixed footer, storage, FSRS, navigation and question logic.
- Latest prior return-flow productaced8f38/full37109357853 passed93 checks and actual hosted390/820px flows at https://4e97ea33.nk-qbank.pages.dev. Source reports: `docs/INTERACTION_QUALITY_2026-10-03.md`, `docs/VISUAL_REFINEMENT_2026-10-03.md`, `docs/STUDY_FLOW_REFINEMENT_2026-10-03.md`, `docs/RETURN_FLOW_REFINEMENT_2026-10-03.md`. Production unchanged; physical-device/haptic acceptance is separate.

## Analysis clarity and verified PWA updates — 2026-10-03

- Certified productc4f590b / PR88 passes90 local checks, both Engineering gates and full37093986785 including Android phone/tablet; hosted390/820px checks pass at https://ee2927a6.nk-qbank.pages.dev. Preserve fixed Correct/Incorrect/Unattempted colors/counts, recorded-only timing coverage, high-contrast Review Solutions and Insights-only revision-prompt removal. Test Analysis retains practice on its missed IDs.
- PWA prompts require a waiting worker with a verified different build; matching builds and inactivity stay quiet. Later persists for the tab and active study defers the notice; only an explicit click reloads. See `docs/INTERACTION_QUALITY_2026-10-03.md` for the subsequent interaction pass. Full historical evidence remains in SESSION_LOG; production unchanged and no physical acceptance claimed.

### 2026-10-04 — Next three Biostatistics review batches

User authorizes2–3 further sections/batches, source/local/preview inspection and qualified promotion to main and the canonical domain. Reviewed every Block1 page46–182 and prepared three10-question display batches, completing40 questions/182pages. Restored missing essential diabetes/BRCA charts, scientific labels, native source options and formula symbols without altering raw imports, keys or percentages. Source checks pass all108 commands. Approved-main helper gains exact hashed PWA support so default web-only releases can reach production without APK packaging. First10 hosted candidate passed four-width study flows and all595 media identities; actual scrolled Female869 figures paint. Full extension CI/hosted certification and promotion remain the next steps.

The final all-collection scan also found flattened gene-diagram OCR and13-globin in Biochemistry12263. Re-rendered native pages411–416 from hash-pinned original PDF806d95d6; restoredβ-globin and the prompt after its existing essential diagram, retaining all three original figure identities, options, key and percentages. Added a35th explicit display repair and regression coverage.

The bounded Impeccable phone/tablet/desktop display pass found long paragraphs in the new Biostatistics explanations, particularly1299. Restored logical source paragraph and formula breaks across29 new documents. A character-conservation assertion confirms no wording/numbers were changed; source figures, options, keys and percentages remain identical. The final hosted confirmation will verify the readable formula layout.

## 2026-10-04 — Complete Biostatistics Block1 certified on main/domain

Product `31bff6897b1134274abb8aa8dce299acd3abfb49` is build-verified by full PWA run [37221902987](https://github.com/Numankhan2013/V10.1/actions/runs/37221902987) and Engineering37221905764/37221902978. All108 local checks passed. Actual https://8ab5c01c.nk-qbank.pages.dev passes390/820/1194/1440px shared study flows, every52 Male/81 Female/40 Biostatistics question,13 Biostatistics tables and29 source figures, full-block Pause/Continue, deferred-feedback CBT/Review, search, frozen modules and source hygiene. The bounded finished Impeccable confirmation verifies restored paragraph/formula layout on phone/tablet/desktop. All618 hosted UWorld media hashes/offline paths pass; all589 previous media identities are unchanged.

The user explicitly authorized qualified main/domain promotion. Main was fast-forwarded to that exact tested SHA. Approved artifact-only release [37224697940](https://github.com/Numankhan2013/V10.1/actions/runs/37224697940) downloaded `V11.7-pwa` artifact11311266672 from37221902987, verified every web file/size/hash, exact manifest/current-main identity, and deployed with Pages production branch`main`. It did not rebuild or package an APK. The canonical https://nk-qbank.pages.dev now matches the qualified preview's HTML/config/service-worker/inventory/robots bytes. HTML SHA-256 is `4fbbdee625e9d621549f9d57276dcc786bdb0e7778d8f7085ed8e36a5226dc32`; all618 canonical-root media hashes/offline paths pass. A redundant main-push PWA run was intentionally canceled because the identical commit/artifact had already passed the complete pipeline. Earlier intermediate candidates were intentionally canceled after source/layout fixes; they are not qualification failures.

This is build-verified and hosted-verified. APKs remain manual opt-in; existing APKs are preserved and their size optimization is deferred. No new installed-device, authenticated-account or clinical acceptance is claimed. Remaining80 Biostatistics block questions plus supplemental19197 remain queued. The older `main.nk-qbank.pages.dev` preview alias remains stale, as in the prior release; use the canonical root. This is a Pages alias behavior, and canonical production is correct. A separate docs-only audit handoff records final evidence while preserving exact main application/artifact identity.

## 2026-10-05 — Compact My UWorld and moderate Block 2 candidate

User authorizes Impeccable Home consolidation plus a moderate next topic and verified main/domain release. One My UWorld entry now opens the full library. Reviewed95 native pages add20 Biostatistics Block2 questions,12 figures and17 typed tables; old40 rows/batches and original source keys/statistics remain immutable. All108 local checks pass. Four-width learner/source-media flows and full Ubuntu qualification/promotion are in progress; main remains certified31bff68 at this checkpoint. Report: `docs/UWORLD_BLOCK2_HOME_2026-10-05.md`.

## 2026-10-08 — Geist redesign preview layer (feature/home-geist-redesign)

User approved the neutral Vercel Geist / Linear / shadcn direction from the standalone prototype and asked for a real, working preview of the actual app. Built a presentation-only layer under `app/src/main/assets/redesign/` loaded from `<head>` (two link/script blocks in source `index.html`, seven precache entries in `sw.js`). The legacy ~50 style layers are not edited: `tools/redesign_generate_theme_css.py` maps every colour/gradient/shadow/radius/font declaration of the built app's CSSOM onto semantic tokens behind `html[data-nk-ui="geist"]`. Additive Profile screen (`#profile`, local name, lifetime metrics from stored attempts/tests, sync status from the saved auth, shortcuts). Theme switch in the top bar and More → Appearance (`nkq.theme`). Automation keeps the legacy UI so the existing browser contracts stay meaningful; `?ui=geist|legacy` forces either. Preview-only; no promotion.

## 2026-10-08 — Geist polish pass (feature/home-geist-polish-20261008)

User asked to solidify the approved Geist aesthetic without redesigning it: audit and fix UI/UX coherence, integrate only the explicitly approved prototype concepts from `preview/easyui-ui-concepts` (01 Home progress, 02 Insights controls, 03 charts, 05 topic tabs, 06 donut, 07 count picker, 10 source cards), rework 08 comparison (regression semantics), 09 forecast (today tile overlapping title, better haptics), 11 streak (too large, not doing much) and 12 heatmap (baseline only), and use established libraries where better. Built `redesign/nk-polish.css` + `redesign/nk-feel.js` on top of the redesign layer, vendored Motion 12.23.12 (MIT) and the ios-haptics technique (MIT). Verified locally against the deployed Geist preview with local assets at 320/390/820/1280 light/dark, interaction script (normal + reduced motion, zero errors) and 108 local checks. Report: `docs/GEIST_POLISH_2026-10-08.md`. Not accepted; no production promotion.

## 2026-10-08 — Logic and FSRS audit (feature/home-geist-polish-20261008)

User asked for a thorough functional audit, especially whether FSRS is as good as Anki. Audited the shipped runtime through an in-closure probe and the pinned ts-fsrs. Fixed: skipped-first queue ordering, minute-precision due (now whole-day), no learn-ahead (now 20 min), fuzz off (now on, deterministic), unanswerable questions stuck in FSRS/Unseen, hidden grade intervals, Continue Practice loop on unanswerable remaining questions, topic completion/accuracy and streak/progress undo leaks, legacy per-subject list routes. Verified sync, CBT, practice lifecycle, corrections, due sessions and modules unchanged. 108 local checks pass. Report: `docs/LOGIC_AUDIT_2026-10-08.md`.
## 2026-10-10 — Question notes: images, PDF pages and note page

- User chose importing GoodNotes exports over an in-app ink engine. Branch `ccr-47681b8d-1aikn7`.
- Added ordered note blocks (text/image/PDF page), IndexedDB asset store with full/preview/thumb variants, PDF page picker (3,200 px render), zoom viewer, chunked `noteAssets` transfer outside the envelope pull, `noteBlocks` sync kind compatible with older clients, Android `<input type=file>` chooser transform, and a pdf.js 6 `Map.getOrInsertComputed` polyfill (main thread only; the custom-port worker approach hung the pdf.js handshake).
- Per the user's mockup, the in-card editor became a compact My notes bar plus a full-screen note page with ⋮/long-press menus (Edit/View, Move up/down, Delete), floating + Add block and shimmer skeletons. Existing notes browser tests were rewritten for this flow.
- Verification: 110 local checks; local replay of the full build workflow passed; notes browser checks run locally against a patched build with Chromium 140 (two-device sync against an in-memory Firestore double). Full CI, hosted preview and device checks pending.

## 2026-10-10 — Shared viewer for source PDFs and note images

- Merged `feature/home-pdf-loader` (user's PDF loader, glyph repairs, Geist viewer) with main (#103 notes). User reported: long delay before the source page opens full screen, and hard-to-control panning.
- Cause of delay: each tap re-rendered a 12 MP raster, ran the tone curve synchronously, PNG-encoded and decoded it before opening. Now the viewer opens from a copy of the inline canvas, the sharp render starts after the opening motion, is cached (last two), and the tone curve yields in bands.
- Panning now follows the finger and clamps at edges (no rubber band/bounce; flick glide stops at edges). Note images use the same viewer (`NKViewer.show`), with prev/next and sideways swipe. Fixed: an early gesture during the opening motion blocked the sharp render.
- Added `tools/verify_source_viewer_browser.py` (Geist: open within two frames, sharpen, exact edges, cached reopen).

## 2026-10-04 — Verified reproductive feature preview (moved from STATE.md)

- Feature app candidatee9a1c15 is based on docs93a8196/product315cfcc. User authorizes two locally verified additions and one combined preview, explicitly no production promotion. Male52/281pages and Female81/595pages retain two blocks each; original JSONLs/PDFs are pinned to source56fe817. Pregnancy placeholder files are excluded. Report: `docs/UWORLD_REPRODUCTIVE_BATCH.md`.
- Reusable imported owner validates source/normalized hashes, keys, page ownership and complete overlays. Six Luna/high batches review all133 questions/876pages;46 native tables/306 source figure placements. Root reviews every crop sheet and repairs289 bounds, recovering missing exhibits. Female1830's six-choice repair has an explicit PDF/row-pinned ledger; original JSONL bytes remain immutable. Missing stats/source editorial inconsistencies remain documented.
- Collection icons replace universal DNA. Topics resumes exact-bank durable Practice IDs/position/answers, excludes special modes and hides completed-bank zero-left actions. Today's Focus uses saved context while retaining timed priority/multi-session choice.104 local checks, scoped Topics/Home390/820/1440 and combined390/820/1194/1440 pass.
- Engineering37205213243 and complete build/package job37205213240 pass. Original full-run Android installation hits Playwright's string limit before launch; recovery33642325/run37208580256 hash-checks/reuses that exact674756225-byte APK, streams installation via adb and passes phone/tablet/native Back/restart/FSRS/CBT checks. Full original run is not reported as success. Verification-only owners are retained for future main builds.
- https://f0ec5f5d.nk-qbank.pages.dev passes actual four-width flows/all133 new questions and all589 media hashes/offline paths; prior283 images are unchanged. Hosted HTML d65c4ced30a2aff44cb8494fbd350fb70b11612fe3497ec87df266ef7ea8a6a5 matches CI. Main-domain production086b04f4 remains unchanged after upload. No physical-device, authenticated-account or clinical acceptance is inferred; docs-only handoff preserves exact application bytes.

## 2026-10-12 — Bake the app page into source (stage 1)

- Branch `feature/home-v12-redesign` from `eb84d7f6` (run 1549 green). `index.html`,
  `MainActivity.java` and `source_visual_renderer.js` now hold the form the old
  pipeline generated; 62 patch scripts and their workflow steps removed.
- Data at `__NK_DATA_*__` tokens, filled by `tools/build_app_data.py`; filled page
  is byte-identical to the old generated page. Feature tests now read the page and
  core modules directly; `test_app_source_parity.py` keeps `tools/*_core.js` and
  feature CSS in step with the page.
- Verified locally: 70 of 72 non-browser test commands pass (the two left need
  CI-generated PDF assets); the new pipeline's `app/` tree and `build_web_dist`
  output were compared with the old pipeline's.
- Next: stage 2 (include directives), stage 3 (merged stylesheet).

## 2026-10-12 — Page modules (bake stage 2)

- The 29 `tools/*_core.js` modules and 6 feature stylesheets moved to
  `app/src/main/modules/` (without the `_core` suffix). The page holds a
  `/* @module <file> */` marker for each instead of a copy: 1.1 MB → 450 KB.
- `tools/app_page.py` assembles the page; tests and the source product contract
  read through it, and `build_app_data.py` assembles before filling data. The
  assembled page is identical to stage 1, and the filled page to the old 19 MB
  page.
- Removed six unused scripts that still patched index.html and two workflows
  for retired branches whose scripts no longer exist.

## 2026-10-12 — One stylesheet (bake stage 3)

- All CSS moved into `app/src/main/assets/app.css` (59 sheets: Geist tokens/theme/
  redesign/polish/PDF loader/viewer, then 52 former inline blocks, original cascade
  order). Declarations that lose on every element they match (a later same-selector
  rule or the `html[data-nk-ui="geist"]` twin) were removed: 904 KB → 808 KB source.
  `redesign_generate_theme_css.py` and the six feature `.css` modules were removed;
  `app_page.py` gained `app_css`, `css_section`, `built_page`.
- Verified with a computed-style fingerprint of every element at every browser-verifier
  screenshot, light and dark, stage 2 build vs merged build, against run-to-run noise:
  no real differences across 15 verifiers. A first version of the cleanup (a regex that
  dropped emptied rules) fused a selector and broke `.nk-na-metrics`; the comparison
  caught it and it was replaced by a brace-matched pass.
- Local gotcha: a full disk makes browser verifiers fail with
  `ERR_INSUFFICIENT_RESOURCES`; keep scratch web builds (~900 MB each) trimmed.

## 2026-10-13 — Post-bake fixes before promotion

- `startAllSubjectPractice` draws from `nkAllStudyQuestions()` (all banks) and registers the
  picked questions in `BY_ID`. A Mixed practice row on My Subjects was added and then removed
  at the user's request: no new UI entry points without asking first.
- My Subjects now shows the same per-bank (PrepLadder / Marrow) progress bars as Home.
  `nk-feel.js` had two functions named `enhanceSubjects`; the Home bank one shadowed the
  Insights one, which never ran. The bank one is now `enhanceSubjectBanks` (Home and My
  Subjects); the dead Insights one and its CSS were removed, so Insights is unchanged.
- Compared against the production artifact (39cc7161) with the study UI capture and an
  11-route light/dark phone/tablet pass: the only differences are intended (44px builder
  targets, 16px inputs, Restore points, per-bank bars on My Subjects) or environmental
  (CI-injected sync config, random CBT questions).
- Gold "why the other options are wrong" labels use `nkScientificMarkup` like the options.
- Removed the unused `nkInsightsExpanded` / `nkToggleInsightsExpanded`.
- Insights focus/coverage sections stay retired (deliberate since the 2026-10-01 Insights
  rebuild; `verify_learning_insights_browser.py` asserts they are absent).
- Local gotcha: `python3 tools/build_app_data.py` without `--check` writes the filled page
  over `app/src/main/assets/index.html`; build in a scratch worktree, never the source tree.

## 2026-10-14 — Microbiology Marrow subject (branch feature/microbiology-marrow)

- Integrated Microbiology Marrow QBank part 01 (102 questions, 5 modules) as a Marrow-only
  subject through the shared bank registry; no new study engine. Details in STATE.md and
  `docs/MARROW_BANK_INTEGRATION.md` (Microbiology section).
- Source cross-check: every stem and option was OCR-matched to the PDF pages; every answer
  key matches the source "x% got this right" poll for the keyed option. One extraction typo
  (MA1527 "Pemphighus") is corrected with page evidence in the builder.
- Local gotcha: `/tmp` is wiped between agent runs here; keep scratch builds under the workspace.

## Moved from STATE.md on 2026-10-14 (superseded handoff)

### My UWorld Home and Block 2 candidate — 2026-10-05

- User authorizes moderate next content, compact Home → My UWorld library, Impeccable refinement, local/hosted verification and promotion to main/canonical root. Active candidate: `feature/home-uworld-block2-20261005`, based on certified product31bff68 and docs197bdac. Main/root remain31bff68 until full qualification; resolve live Git/CI.
- Home/Study Library use one accessible My UWorld entry instead of six collection rows; names, source blocks and saved progress remain in the existing library. Shared study engines are preserved.
- Biostatistics now60 questions/pages1–277 in six10-question batches: all40 Block1 plus first20 Block2. All95 new native pages and12 figures/17 typed tables are reviewed; original JSONL/PDF/keys/percentages and previous40 rows/four batches are immutable. Registry388 questions/12 topics/6 collections; remaining61 complete source items queued. Report: `docs/UWORLD_BLOCK2_HOME_2026-10-05.md`.
- All108 local checks pass. Four-width generated learner flows, full Ubuntu PWA/Engineering qualification, actual hosted media/preview confirmation and production promotion are pending. No new physical-device/account-sync/clinical acceptance is inferred.
- Certified predecessor31bff6897b1134274abb8aa8dce299acd3abfb49 remains https://nk-qbank.pages.dev; full PWA37221902987/Engineering37221905764 pass, artifact-only production37224697940 passes, all618 media hash/offline paths preserved. Root HTML SHA-2564fbbdee625e9d621549f9d57276dcc786bdb0e7778d8f7085ed8e36a5226dc32. Old main preview alias is stale; use root. Default builds are web-only; APK/emulator requires explicit `build_apk=true`, existing APKs retained, size optimization deferred.
- Prior35 PDF/row-pinned display repairs cover33 reproductive questions plus Biochemistry633/12263. Reviewed documents own runtime/search prose; raw OCR is archival only. Previous certification: `docs/UWORLD_HYGIENE_BIOSTATISTICS_2026-10-04.md`.


## 2026-10-14 — Microbiology part 02 + Marrow peer statistics (branch `feature/microbiology-marrow`)

- Appended `Microbiology_Marrow_Qbank_02.jsonl` (98 questions; schema-2 field names; split PDF pages 1–21 = full PDF 27–47) through `PART_LAYOUT` in `tools/build_microbiology_marrow_bank.py`. Module 5 merged to 60 questions (source tabs run to 56–60), modules 6 (33/33) and 7 (20/30) added: 200 questions / 7 modules. Part-01 records unchanged except module 5's title. 36 user-supplied figures released (71 total).
- All 98 part-02 stems, options and poll percentages OCR-matched to the full PDF.
- Microbiology now shows UWorld-style peer statistics ("% got this right" chip, per-option pick rates after answering) from `sourceStats`.
- Local: test_microbiology_marrow_bank, test_marrow_topic_taxonomy, test_uworld_runtime_v1, test_marrow_bank_pilot, test_question_presentation_v1, verify_microbiology_marrow_browser pass. CI and device checks pending; not promoted.

## 2026-10-15 — Microbiology UI/UX + vulnerability review; Marrow emphasis fix (branch `feature/microbiology-marrow`)

- Adversarial review of the whole Microbiology learner path (Home groups → bank chooser → Topics → question → peer stats → Practice review → CBT withholding → search/modules/Insights) with `build/probe/micro_ux_review.py` (Playwright against `build/web`, phone/tablet/dark). No vulnerabilities or study-flow defects were found; peer statistics, CBT rate withholding, taxonomy sections, professional groups, persistence and Insights all verified green.
- One real UI bug found and fixed: extracted Marrow Microbiology explanations and derived Key takeaway sentences carry Markdown emphasis (`**bold**`, `*italic*`) that leaked raw into the UI — `richText` converted `**` only, and the takeaway card ran `nkScientificMarkup` without conversion. `richText` now ends in `nkEmphasisHtml` (flanking-aware pairing, triple-run support, unmatched-marker cleanup). Regression: `tools/test_microbiology_marrow_emphasis.py` (unit guards + 200-question corpus: no raw marker, balanced tags, stems/options marker-free), a marker-bearing question in `verify_microbiology_marrow_browser.py`, and the pinned contracts in `test_question_presentation_v1.py`.
- Blast-radius scan over every shipped bank and all Marrow shards: all 496 converted spans are Microbiology species italics; the 622 removed stars are OCR junk in ED8 raw text; multiplication and allele stars are preserved. Outside Microbiology the only behavior change is that OCR star junk no longer renders.
- Local web build gotcha repeated: `tools/build_app_data.py` writes the ~19 MB filled page over the source; rebuild `build/web` from a backup (`cp` → fill → `build_web_dist.py --version micro-emphasis` → restore, sha256 checked). Source page confirmed byte-identical afterwards.
- Home My Subjects professional groups (First/Second Prof, collapsed by default, persisted) were in the same working tree with their workflow/test registrations; both this and the emphasis fix were verified together and committed as one change. CI, preview and device acceptance pending; not promoted.
- Verifier robustness: `verify_marrow_bank_browser_core.py` served `build/web` from a single-threaded `socketserver.TCPServer`, which stalled the Biochemistry microscopy figure request on this machine (two identical failures; the same step loads instantly behind a threaded server). Its server is now `ThreadingTCPServer` (daemon threads), matching the Microbiology verifier.
- Local smoke runs of the three other touched verifiers classify cleanly against the same built dist: `verify_question_presentation_browser.py` and `verify_uworld_biochemistry_browser.py` stop only at checks that need CI-generated PyMuPDF assets (`biochemistry_source_solution_map.js` / `subject_source_solution_maps.js` and `source_visuals/uworld/*`, absent locally by preflight design — the fixture question's explanation and richText are provably uninvolved); `verify_marrow_bank_browser_v2.py` reaches its committed Geist FSRS-settings adapter, whose 5s `wait_for_url('**#fsrs-settings')` does not observe a hash push locally although the screen opens (`.nk-fsrs-settings input` becomes visible) — pre-existing adapter behavior, unrelated to this change. CI remains the venue for those three.

## Moved from STATE.md on 2026-10-15 (archival)

### Certified Biochemistry reference

- Product424e0ca80e57fc946ad96f41d38547bcbc23d089 / PR94 stacks on93 and passes full37158603961 plus both Engineering gates and101 local checks. Actual hosted four-width flows,184 offline assets and crawler headers pass at https://2f165b3a.nk-qbank.pages.dev; HTML SHA-2569bc847becbabe6eb1cf9da681deaa808da1bc4bd1bb58762ab71a6fd48022c02. Details/source limitations: `docs/UWORLD_BIOCHEMISTRY_PILOT.md`.
- 132 reviewed records/729pages;131 scored questions;1244 unscored because its essential exhibit is absent. Objectives1486/1071/107111 and figure sections1369/1244 are source-clipped. Missing stats stay null; accepted17px/70ch source-native layout, objective-after-explanation and immediate option percentages remain.
- Practice mistakes only tracks unresolved ordinary Practice/test misses; FSRS-only lapses affect scheduling without creating or resurrecting ordinary mistakes. Correct answers from any flow resolve an ordinary miss. Continuous Revision/Pause/Finish remains accepted. No new installed-Android, haptic or clinical certification is claimed.

## 2026-10-16 — Preview run catches a missed prof-groups verifier update

- Pushed `47f01eb8` and dispatched the preview workflow (run 38832164914). Engineering Gate 38832200719 passed; the PWA build failed in `tools/capture_study_ui_audit.py` line 174 — it still clicked `.nk-home-subjects button.nk-v3-subject-card`, which the professional-group change moved into a collapsed group (30 s actionability timeout). Every CI-suite verifier had been updated; this capture script was the one miss.
- Fixed by entering the subject through `window.QB.nkOpenSubjectLibrary('Biochemistry')` (same pattern as the verifier updates); `capture_study_ui_audit.py` passes locally (`STUDY_UI_AUDIT_CAPTURE_OK`, small-phone/phone/large-text-phone/tablet). No other tool clicks subject cards.
- The same preview re-run was also unblocked after pulling the user's source uploads (`Microbiology_Marrow_Qbank_03/_04.jsonl` + new `visuals/*.jpg`, parts explicitly "not integrated"): the bank builder failed on any `*.jsonl` without a `PART_LAYOUT` entry. `source_parts()` now selects only integrated parts and prints `MICROBIOLOGY_MARROW_PARTS_PENDING` for the rest, so the bank/figures gates and the visuals validator stay green until the parts are built in.

## 2026-10-16 — Preview deployed from the branch (build-verified)

- Pushed the two CI-unblocking fixes on top of the user's source uploads: `90370f93` (study UI audit capture enters subjects through `window.QB.nkOpenSubjectLibrary`) and `e1ffb2a5` (bank builder selects only `PART_LAYOUT` parts; prints `MICROBIOLOGY_MARROW_PARTS_PENDING` for parts 03-06).
- Build and verify PWA run 38835178732 and Engineering Gate 38835183424 both pass at `e1ffb2a5`. The run deployed the preview: https://feature-microbiology-marrow.nk-qbank.pages.dev (deployment https://e3098e11.nk-qbank.pages.dev, HTTP 200; serves the emphasis fix and professional groups). Not merged, not promoted.
- The workflow branch lists still do not match `feature/microbiology-marrow` (`feature/marrow-*` pattern only), so preview runs for this branch are dispatched manually.

## 2026-10-16 — Microbiology parts 03–06 integrated (branch `feature/microbiology-marrow`)

- Integrated the four remaining uploaded parts (`Microbiology_Marrow_Qbank_03..06.jsonl` + user figure crops) via `PART_LAYOUT` in `tools/build_microbiology_marrow_bank.py`. Page offsets were pinned without OCR: the seven split PDFs are contiguous cuts of the 173-page full Qbank (26/21/26/26/26/26/22); the first embedded page image of each split (raw DCTDecode bytes, pypdf in `/tmp/opencode/pylibs`) was SHA-256-matched to the corresponding full-PDF page, anchored by the known part-02 mapping (split p1 = full p27). Offsets: 03→47, 04→73, 05→99, 06→125 (0-based full-PDF page index), with mid/last-page spot checks on every split.
- Module continuity: each part's first module continues the previous part's last module (offsets 6/9/12/16) so they were joined with merged titles and true totals in `MODULE_OVERRIDES` (7 "Clostridium, Bacillus, Lactobacillus & Nocardia"; 10 "Vibrio, Campylobacter, Helicobacter pylori, Legionella & Bartonella"; 13 and 17 combine both halves where the continuation name alone lost content). Built bank: 636 questions / 22 topics / 199 figures; only Mycology 15/30 incomplete (parts 07+ exist on the device but are not uploaded). Existing IDs and all 200 parts 01–02 records are unchanged (progress carries over); four duplicated figure references (pearl `embedded_image_ids` + standalone block) resolve pearl-placement-wins via a `figures_seen` skip in `parse_v2`.
- Taxonomy: topics 8–22 added with 1:1 planned slots (Systemic bacteriology 5–14, Virology 15–21, Mycology 22); `MICROBIOLOGY_SECTION_ORDER` in `tools/test_marrow_topic_taxonomy.py` extended; new topic titles sourced from the built bank so the title-equality test holds.
- Emphasis hardening from the wider corpus: one new question (MA1639, CH14 Q15) had an extractor-glued bold opener (`resembling**"flow of seed"**`). The builder now separates it as display hygiene (note recorded; wording untouched) and `nkEmphasisHtml` accepts a mid-word `**` directly before an opening bracket; `tools/test_microbiology_marrow_emphasis.py` now runs the full 636-question corpus (8,886 chunks) and is registered in both workflows next to the bank gate.
- Local verification: `MICROBIOLOGY_MARROW_TEST_OK questions=636 topics=22 figures=199`, taxonomy OK (22 visible), `LOCAL_CHECKS_OK checks=95`, browser verifier `MICROBIOLOGY_BROWSER_OK ... questions=636 peer_stats=on emphasis=on`, adversarial probe `ALL_PROBE_CHECKS_OK`. User quality gates re-checked: a new-module question shows the "% got this right" chip and four option pick rates whose keyed option matches the chip (the bank test asserts this for every question), the explanation body size was compared by eye at 390 px (native Marrow reading size, unchanged from the approved design), a new explanation figure loads (naturalWidth 984) and Clostridium Q10 (an old part-02 question) is still in place under the merged module. CI dispatch + preview recheck next; not merged, not promoted.
- Workflow registration added: `test_microbiology_marrow_emphasis.py` (was local-only) now runs in `build-apk.yml` and `engineering-gate.yml` with the Microbiology bank gate.

## 2026-10-16 — Home band reveal on the Motion spring; parts 03-06 CI + preview rechecked (branch `feature/microbiology-marrow`)

- The parts 03-06 integration landed first: commit `2ef16704` pushed; PWA run 38844292538 + Engineering Gate 38844298386 pass; the deployed preview `https://feature-microbiology-marrow.nk-qbank.pages.dev/` was rechecked in a real browser (Second Prof → Microbiology → 1 bank card "636 questions" → 22 topic rows across the 4 taxonomy sections, no unclassified fallback, no page errors) — the integration is build-verified and live on the branch preview.
- The First Prof / Second Prof expanders were reworked toward good open-source UI-library behaviour (the user cited Arc/Ark-UI and shadcn-family collapse patterns). Frame sampling showed the old reveal snapped: the 240ms ease front-loaded (up to ~85px in the first painted frame), the cards appeared with no fade, and the list's `padding-top:8px` painted an 8px stub under every collapsed header (measured body height 8px when closed).
- The reveal now runs on the Motion build the Geist feel layer already vendors (Motion 12.23.12, MIT), adapting the Radix/shadcn/Ark-UI measured-height accordion: `nk-feel.js` gains `enhanceProfGroups` (wires live bands, `nkg-prof-live`), `nkProfPin` (document capture phase: freezes the current height/chevron before the app's own handler flips the class) and `nkProfSettle` (bubble phase: height keyframes 0↔content, spring stiffness 360 / damping 30 / mass 0.9; the card list fades in 6px behind the panel edge; chevron springs ±90°). Measured after: opens 0→298px in ~350ms with ~1% settle; closes land at exactly 0. Reduced motion keeps the previous grid-rows CSS instant path.
- Closed bands now rest at an explicit 0px and the reveal gap moved to the first card's margin, so no spacing can bleed under a collapsed header. Contracts updated: `test_professional_subject_groups.py` requires the Motion-layer tokens and the new CSS rules; `verify_microbiology_marrow_browser.py` asserts the live layer, closed 0px, and a close/reopen spring cycle; `build/probe/micro_ux_review.py` (local) checks the same. Edge cases verified locally: rapid mid-flight toggles settle consistently, open state persists across reload, reduced motion settles instantly with correct geometry.
- Result: PWA 38846593741 + Engineering Gate 38846598110 pass at `d4460395`, and a live browser recheck of `https://feature-microbiology-marrow.nk-qbank.pages.dev/` confirms the spring layer (closed 0px, open auto, close/reopen) plus the parts 03-06 integration (bank 636 / topics 22 / sections 4). Not merged, not promoted; device checks and user acceptance pending.

## 2026-10-16 — Microbiology Marrow completed with part 07 (726 questions / 25 topics / 6 sections) + error hunt

- Part 07 (`Microbiology_Marrow_Qbank_07.jsonl` + 36 figure crops, uploaded by the user) integrated via `PART_LAYOUT`: split 07 is full PDF pages 152–173 (SHA-256 of the first embedded page image against full page 152, plus 11/22 spot checks), `pageOffset` 151, first module continues module 22. `MODULE_OVERRIDES[22]` = combined halves with total 35 and the merged title; final part wins over part 06's incomplete 15/30. New topics: 23 General Parasitology & Helminthology (16), 24 Protozoology (39), 25 Applied & Clinical Microbiology (15). Build prints `MICROBIOLOGY_MARROW_OK questions=726 topics=25 parts=9 incomplete={}`.
- Two real integration errors found and fixed while auditing parts 03–06 work: (1) `plannedIndex` for the new systemic-bacteriology topics restarted at 01 mid-list (topics 8–14 duplicated slots already used earlier) — renumbered 01–10, topic `plannedSlots` synced, and `tools/test_marrow_topic_taxonomy.py` gained the explicit `MICROBIOLOGY_SLOT_MAP` + duplicate-slot assertion; (2) an emphasis display leak in new content: `nkEmphasisHtml` sees escaped text, so `'**Myeloma**` arrived as `&#39;**Myeloma**` whose `;` predecessor was not a flanking boundary; the opener set now includes `;` and the closer set `&` (entity boundaries), with regression cases for apostrophe-led bold, quoted bold and entity-wrapped italic (source MB8721 / CH25 Q014). The emphasis test now prints node stderr on failure.
- Taxonomy: 6 sections (Immunology, Systemic bacteriology, Virology, Mycology, Parasitology, Applied microbiology), 25 topics / 25 unique slots, topic 22 title synced to the merged Mycology title. Figures: 235 crops (36 new), refs↔files 1:1 both directions; 178 explanation + 57 stem figures account for every file. Quality flags audited: verbatim-preservation notes (typos, 'New' badges, one clipped-column table reconstruction); no orphan "Image Attribution" text reaches learners.
- Local verification: bank/taxonomy/emphasis tests green (726 questions / 10,164 chunks / 726 takeaways), `LOCAL_CHECKS_OK checks=95`, browser verifier `MICROBIOLOGY_BROWSER_OK ... topics=25 sections=6 questions=726 peer_stats=on part02=on ordered_explanation=on emphasis=on stem_figure=on part07=on canonical_banks=2 prof_groups=on` (the open_topic helper now asserts a unique topic-row match instead of matching two rows), probe `ALL_PROBE_CHECKS_OK`. Committed `72fe1a24`, pushed; Engineering Gate 38852775477 passed, PWA 38852765898.

## 2026-10-16 — Prof bands rebuilt from open-source recipes (look + reveal)

- The user asked for a deeper rework of only the First/Second Prof expanders: how they look, expand and collapse, explicitly directing to open-source sources (named transitions.dev). Researched and ported, on the vendored Motion 12 build:
  - transitions.dev `21-accordion` + `07-panel-reveal` + `_root` (MIT-style license permits agent reuse): panel mechanics, inner cross-blur (3px → 0), 12px rise, per-card stagger 40ms, `cubic-bezier(.22,1,.36,1)`, asymmetric close (faster exits);
  - motion-primitives accordion + animated-group (MIT): measured-height spring accordion and the staggered-group preset, trigger owns its own transition — the chevron springs separately and visibly overshoots (~−109° → −90°);
  - Radix/Base UI collapsible content-height pattern: freeze the band's pixel geometry on the capture-phase pin, spring between explicit numbers, hand back to `auto`.
- Look: shadcn item-style numeral tile ("1"/"2"), count pill, `hover:hover` lift, stronger border on the open band; the app.css grid-rows cross-fade remains the reduced-motion / no-Motion fallback; closed bands still rest at true 0px.
- Local evidence: frame trace 0→298px spring with no wobble, cards visibly staggered (opacity starts ~40ms apart, y from 12px, blur from 3px), chevron overshoot present; rapid-toggle/reload/reduced-motion edges green (`ANIM_EDGE_OK`); contract test locks tile markup + stagger/blur tokens; focused element screenshots (light/dark/hover/mid-flight/close) reviewed. `verify_local.py` 95 checks, browser verifier and probe green. Committed `d8267272`, pushed; PWA 38853996647 + Engineering Gate 38854321855 passed, and the repo-preview recheck after deploy is `PREVIEW_CHECK_OK motion=spring bank=726 topics=25 sections=6 tiles=on pill=on` — the live branch preview now serves the rebuilt bands; the user was shown element screenshots from the live preview.

## 2026-10-16 — Home band surface restyle (frontend-design / Impeccable) + Microbiology Marrow promoted to production

- The user approved the reveal motion and asked for one more thing: redesign how the two bands LOOK on the Home surface, naming Claude's frontend-design skill and Impeccable. Fetched both (anthropics/claude-code `plugins/frontend-design/skills/frontend-design/SKILL.md`; pbakaus/impeccable) and applied their process directly: state the brief (a wayfinding strip that must stay quieter than the cards it opens), choose ONE memorable element, remove accessories, let color come only from content.
- Redesign (display only; the shipped motion layer untouched): the truncating subject-name subtitle is gone. The second line is now a subject strip — one 22px icon chip per subject using the same Tabler subject icon as the cards inside (first four, then `+n`) — followed by the group's aggregate question count ("5,397 questions" First Prof; "726 questions" Second Prof). Joined names stay for screen readers via `nkg-sr-only` (the contract test pins the exact joined string). Tile grows to 32px with tabular numerals; the chevron moves into a 28px circular chip; open bands strengthen the tile and chevron borders; the shadow stays on tile/chevron only (the fluid strip stays flat). Rationale: no truncation, information-earning, one accent source (the content icons).
- Contract: `tools/test_professional_subject_groups.py` extended (strip classes, "6 questions"/"2 questions" aggregates, exact sr-only names, plus the new CSS/JS tokens). Everything re-run green on the final tree: bank 726/25/235, taxonomy, emphasis 10,164 chunks, `LOCAL_CHECKS_OK checks=95`, `MICROBIOLOGY_BROWSER_OK ... part07=on`, `ALL_PROBE_CHECKS_OK`, `ANIM_EDGE_OK`. Branch CI at `ebd1c947` (main's four SourcePDF upload commits merged first): Engineering Gate `38857895703` + PWA `38857901413` green; the branch preview was rechecked live — `PREVIEW_CHECK_OK ... tiles=on pill=on strip=on questions=on` (the extended check first rejected the stale preview, proving it discriminates).
- Promotion (explicitly requested: "promote it to the main and deploy it on the main domain"): main fast-forwarded `cd4f3091..ebd1c947`; dispatch run `38859432309` (`build_apk=false`, `promote_production=true`, `release_sha=ebd1c947e2741d83bfa1651463fb27aed921df6c`) passed — it asserted the Pages production branch `main` and published deployment `d06483c9`, which passes the full live check (`PREVIEW_CHECK_OK url=https://d06483c9.nk-qbank.pages.dev/ motion=spring bank=726 topics=25 sections=6 tiles=on pill=on strip=on questions=on`; served index.html 833,039 bytes, the CI `build_web_dist` shape, with the strip markup present).
- Note for future sessions: the canonical root `https://nk-qbank.pages.dev` is behind the owner's Cloudflare Access (by design, email PIN / Google), so verify production through the promoted deployment URL or the owner's browser session. Do NOT verify production from `main.nk-qbank.pages.dev`: it is a legacy alias frozen at the pre-branch single-file build (16 MB, no `nk-prof`/Microbiology markers) — the old `--branch=main` release flow used to update it, the current production promote step (no `--branch`) does not.

## 2026-10-16 — Home follow-up: UWorld entry chevron right-aligned, promoted

- The user reviewed the promoted Home surface and reported the UWorld entry's `>` chevron floating toward the middle of the "My UWorld" card instead of the card's right edge. Cause: the entry shares the subject-card grid (`44px 1fr 42px 18px`), but the Geist declutter rules hide its "Open" action (`display:none`), removing a grid child — the chevron fell into the meta column and the last column sat empty (~67px gap). The Mixed-practice card already solved the same case with a three-column override; the UWorld entry had missed it.
- Fix (display only): `app.css` Declutter block gains `html[data-nk-ui="geist"] :is(body,#nkg-root) .nk-home-uworld .nk-uworld-entry { grid-template-columns: 44px minmax(0, 1fr) 18px !important; }` directly below the rule that hides the action. `tools/test_home_command_center_v1.py` locks the rule; `tools/verify_uworld_biochemistry_browser.py` now asserts the chevron's right edge sits flush with the card's right padding (≤2px) at every CI width (that verifier cannot run fully locally — its exhibits are CI-recovered LFS crops — so geometry was pre-verified with a standalone probe: gap=1px at 390/820/1194/1440, height 72, no horizontal scroll).
- Evidence: `HOME_V3_CONTRACT_OK`, `PROFESSIONAL_SUBJECT_GROUPS_OK`, `LOCAL_CHECKS_OK checks=95`, light+dark card screenshots from the rebuilt dist. Committed `de1fac70` (branch + main fast-forward), promote dispatch `38865344724` (`build_apk=false`, `promote_production=true`, `release_sha=de1fac70…`) succeeded — published deployment `4e8fe836`; live checks `PREVIEW_CHECK_OK url=https://4e8fe836.nk-qbank.pages.dev/ motion=spring bank=726 topics=25 sections=6 tiles=on pill=on strip=on questions=on` and `LIVE_UWORLD_OK url=https://4e8fe836.nk-qbank.pages.dev/ chevron_gap=1px entry_h=72 hscroll=off`.

## 2026-10-16 — Tests page redesign (Mock shelf + Build)

- The user picked layout 1 of three sketched structures (`.impeccable/mocks/decision/`); the
  contract is in `.impeccable/surfaces/app-src-main-assets-index-html-tests.md`.
- `testsPage()` (index.html) now renders: resume card → Saved mocks shelf (newest in ink,
  "See all" turns it into a searchable grid; cards keep `.nk-na-mock-row > button` →
  `nkMockOpen`) → Score trend (last 10 timed results, right-aligned 10-slot bars, shown from 2
  results) → Quick test (Wrong / Bookmarked buttons) → Recent (`.nk-test-history`, 5 + older)
  → floating "Build a test" pill (`openMultiSubjectTestBuilder`).
- Quick test opens a real bottom sheet (`#nk-quick-sheet`, `nkQuickTestOpen/Set/Start/Close`);
  it must NOT reuse the `#nk-mock-sheet` ids/classes, which nk-feel turns into full screens.
- The saved-mocks wrapper in `refined_analysis.js` was removed (folded into `testsPage`).
- Browser tests now click "Build a test" instead of "Choose subjects and topics".
- CSS: section `nk-tests-shelf-v1` in app.css, just before `nk-visual-refinement-v1`.

## 2026-10-16 — Security and repository hygiene audit

- Round 1 (PR #111, merged `2c4cdd69`): synced test records pass through `nkSafeTest` before
  rendering and synced sessions must pass `nkSyncSessionShapeOk`; inline handler arguments use
  `${esc(JSON.stringify(String(x)))}` (never `'${esc(x)}'`, which the browser decodes back to
  quotes); full CSP + HSTS/COOP/CORP/Permissions-Policy in `tools/web_security_policy.py`, and
  `_headers` detaches Pages' wildcard CORS header; 14 dead workflows deleted, actions pinned to
  commit SHAs, concurrency added; bytecode/trigger/placeholder files removed; SECURITY.md added.
- 40 stale PRs closed. Branches cut from 246 to 6 (main, feature/home-v12-redesign,
  feature/no-answer-banner, feature/rarity-tiers, wip/bake-source, wip/geist-verifiers): 143
  merged branches deleted, 97 unmerged ones kept as `archive/<branch>` tags (restore with
  `git push origin archive/<b>:refs/heads/<b>`).
- Round 2: CSP forbids eval (the PDF tone fallback no longer uses `new Function`; Playwright's
  string `wait_for_function` needs report-only mode to test under the CSP); CI triggers are
  `main` + `feature/**`; 29 unreferenced tool scripts removed; CODEOWNERS added.
- Owner actions that cannot be done from the repo: Cloudflare Access on preview deployments
  and removing old previews; Firebase API-key restriction, App Check and a budget alert; a
  ruleset on `main`; a noreply commit email.

## 2026-10-16 — Home First/Second Prof bands — rebuilt look + reveal (library-sourced) (moved from STATE)

- `nk-feel.js` (`enhanceProfGroups` / `nkg-prof-live` / `nkProfPin` / `nkProfSettle`) composes published recipes on the vendored Motion 12: Radix/Base UI measured-height pattern (freeze pixel geometry before the class flips, spring between the heights, hand back to auto), transitions.dev Accordion + Texts reveal tokens (cards cross-blur 3px→0, rise 12px, 40ms per-card stagger, cubic-bezier(.22,1,.36,1)), motion-primitives accordion trigger (chevron on its own spring, overshoots ~−109°, settles −90°). Close is quicker than open (fade 150ms, height 260ms tween). Frame trace: 0→298px with no wobble; rapid toggles, reload persistence and reduced motion settle cleanly.
- Look in app.css: numeral tile (shadcn "item" idiom,) count pill, hover lift on `hover:hover`, stronger border when open; the grid-rows cross-fade stays as the reduced-motion / no-Motion fallback. `tools/test_professional_subject_groups.py` locks the tile markup and the stagger/blur tokens. Commit `d8267272` is build-verified: PWA 38853996647 + Engineering Gate 38854321855 pass, and the deployed preview recheck is `PREVIEW_CHECK_OK motion=spring bank=726 topics=25 sections=6 tiles=on pill=on` (live page serves the tile markup, the new nk-feel layer and the new app.css; element screenshots from the live preview reviewed in light and dark). Superseded by the surface restyle below; merged and promoted 2026-10-16 (see the Marrow section promotion bullet). Physical-device checks remain open.
- Surface restyle (same day; the user asked only for the look, motion untouched): the second line is a subject strip — one icon chip per subject using the same Tabler icon as the cards inside (first four, then `+n`) over the group's aggregate question total ("5,397 questions" / "726 questions"); joined names stay for screen readers (`nkg-sr-only`). Numeral tile 32px with tabular numerals; chevron in a 28px circular chip; open state strengthens tile+chevron borders; shadows only on tile/chevron. Process: Anthropic's `frontend-design` skill + Impeccable, consulted for the brief and structure (no dependency added). Contract locked in `tools/test_professional_subject_groups.py`; commit `3012eaf1`; branch preview and production deployment rechecks both `PREVIEW_CHECK_OK` with `strip=on questions=on`. New-surface user review open.


## 2026-10-16 — FSRS deep audit: three fixes, permanent adversarial suite, promoted to production

- The user asked for a complete audit of the FSRS system across the app ("any sort of bugs or issues across the app ... report them and fix them. SSS priority"): scheduler, host integration, persistence/sync and the browser surfaces. Method: (1) an adversarial Node battery driving the real `fsrs_scheduler.js` with a fake `Date` class — exact due boundaries, whole-day reviews, 20-minute learn-ahead, queue ordering, daily-cap arithmetic, rating-revision chains replayed against the pinned ts-fsrs 5.4.2 engine as an oracle, undo semantics, pending recovery, fuzz preview==record, per-attempt preferences, migration and cold-rebuild determinism; (2) a Playwright time-travel browser pass (`page.clock`) against the locally rebuilt PWA; (3) a queue performance probe over a heavy due backlog; (4) a merge review of the cross-device sync paths.
- Fixed three real defects. (1) `nkFsrsQueue` built a scheduling engine per sort comparison: now one engine per call, one retrievability value per card, and the "seen today" scan narrowed to due cards — 346 ms -> ~70 ms on a 2,984-due backlog with bit-identical ordering (the queue is rebuilt on every Home/Revision/FSRS render, so this was the user-visible cost). (2) Cross-device settings merged whole-object last-writer-wins, so two devices editing different FSRS settings between syncs silently lost one edit each: settings now merge per field with `state.fsrsPreferencesAt` stamps; payloads without stamps keep the previous whole-block merge so older clients are unaffected; locked by a new case in `tools/test_cross_device_sync_v1.py` (local-newer-wins, remote field adoption, untouched fields, legacy fallback). (3) `nkFsrsRecordAttempt` scheduled from an empty card when the derived cache was missing (interrupted write/damaged import): it now heals by replaying the stored attempts first (audit scenario S16).
- Reported, not changed: dead legacy `dueQuestions()`/`startLibrary('review')` and `streakMarkup()` (unreachable; removal deferred). Recorded as test-flow artifacts only: the final-review overlay deliberately hides session footers while open, and mocked-clock transitions can stall tooling visibility — the audit closes the overlay and verifies the dock on a real clock; no product change required.
- New permanent suite `tools/test_fsrs_audit_v1.py` (52 adversarial scenarios; `verify_local.py` now `LOCAL_CHECKS_OK checks=96`). Browser audit final marker `FSRS_BROWSER_AUDIT_OK cap: due=53 learning=40 rollover=13 session=40 | travel: pending->commit->step30m->graduate->undo->next-day-overdue`, plus real-clock dock probes for a review card and a relearning card. Findings ledger: `docs/FSRS_AUDIT_2026-10-16.md` (F1-F5).
- Shipped: product commit `056046a0` pushed to main; main push CI green (Engineering Gate `38889903337`, PWA `38889903319`); promote dispatch `38919155135` published `https://5f78b822.nk-qbank.pages.dev` — verified live (HTTP 200; the 834,682-byte page contains `retrOf`, the cache-heal and the conditional `fsrsPreferencesAt` payload markers; the previous deployment `4e8fe836` lacks them). Physical-device checks remain open.

## 2026-10-17 — PrepLadder Microbiology November 2025 edition merged

- Branch `feature/micro-prepladder-v2` from main `4063eca8` (FSRS daily-cap fix, PR #117).
- New edition (4 PDFs, 2,303 pages, 1,100 Q) reconciled onto Version X by
  `tools/prepladder_microbiology_edition.py`: 811 unchanged, 114 edited, 13 answer
  changes, 162 new; 102 Version X-only kept, 2 repeats dropped. Bank 1,202 Q / 42 topics.
- Missing Part 2–4 figures were taken from the PDFs (original embedded JPEG bytes);
  ■ glyph losses restored or dropped; bank test fails on any leftover ■.
- Local: bank test, `verify_local.py` (95), unit suite (4 known local-only failures).

## 2026-10-17 — PrepLadder Pathology added (new Second Prof subject)

- Branch `feature/prepladder-pathology` from main `a996e775` (Microbiology edition merge, PR #120).
- Source: Drive folder `PrepLadder_Pathology_Qbank_v2` (master JSONL 1,459 Q, manifest, 48 figure zips, 1,676 figures).
- New builder/test/browser verifier; Pathology identity (microscope icon, orange accent, Second Prof);
  global count pins updated (PYQ journey 60 topics · 2,343 Q; 5 subject cards).
- Fixed: lesson-title casing, `&x;=` URL leaks, long URLs widening structured explanations on phones.
- Gaps: 17 lost explanations (marked), 9 image-only option sets (`needs_review`), no PDF answer check.

## 2026-10-17 — PrepLadder Pharmacology added (Second Prof)

- Branch `feature/prepladder-pharmacology` from main `27536cb3` (PR #122).
- Source: Drive folder of the Pharmacology extraction (master JSONL 1,321 Q, manifest, 6 figure zips, 272 figures, `pharmaprep11.pdf`).
- The Pathology builder became a shared `tools/prepladder_text_bank.py` (Pathology shards byte-identical before the rule changes below).
- Checked against the PDF: all 1,321 keys match; 16 PYQ lessons (report said 17); 4 five-option questions.
- Rule fixes for every text bank: references-only explanations marked; a fragment followed by text is dropped
  (3 Pathology questions now show their figure without the "no explanation" note, 17 → 14); text after the
  references joins them; "Correct Option. C" lead removed; the app keeps an opening note when only references follow.
- Pins: PYQ journey 76 topics · 2,993 Q; 6 subject cards; builder bank count 10 + UWorld.

## 2026-10-17 — Pathology restructure imported (66/73 batches)

- Branch `feature/pathology-restructure-import` from main `c2833fb3`; result files taken from `restructure/pathology-all`.
- `tools/explanation_restructure.py check`: 1,218 passed, 99 unchanged, 0 rejected; imported into `restructured.json`.
- Pathology test now pins overlay 1,218 / 1,041 with points or tables / 312 tables; browser width checks ignore a table scrolling in its own box.
- Pending: batches 065, 068–073.

## 2026-10-17 — Pathology restructure complete (73/73 batches)

- Batches 065 and 068–073 restructured by in-session agents; batch 062's 3 skipped questions (76-8, 76-9, 77-1) done by hand.
- Import: 1,321 passed, 121 unchanged, 0 rejected. Test pins: overlay 1,321 / 1,135 with points or tables / 343 tables.
- Pathology and Pharmacology browser verifiers pass locally.

## 2026-10-17 — PrepLadder matching questions keep their options

- User report: Pharmacology "Clinical Trials and Miscellaneous" Q4/Q5 showed "Answer choices unavailable".
- Cause: `nkQuestionPresentationFor` blocks any "match" stem whose table parse fails; 34 PrepLadder text-bank questions (Pharma 11, Patho 18, Micro 5) hit it despite complete options.
- Fix: text banks (`bank=PrepLadder`, `explanationFormat=structured`) fall back to the plain stem; other banks unchanged. Pharmacology browser verifier checks Clinical Trials Q4 shows 4 options.

## 2026-10-17 — Pharmacology restructure pack + cut-off openings

- `tools/explanation_restructure.py` now covers any text bank (`--bank`, or read from the result file's name or folder); 66 Pharmacology batches exported; examples in `data/Prepladder/pharmacology/restructure/examples/`.
- `docs/EXPLANATION_RESTRUCTURE.md` prompts now target Pharmacology: rulings written "Incorrect options: Option B. …" become bold-label bullets; clean "**Drug (Option B):**" paragraphs stay unchanged; cut-off openings are left as they are.
- `TextBank.repair_opening`: 74 Pharmacology first words restored, 38 lost labels noted (leading punctuation dropped). Pathology 25-19's overlay entry got a new hash (only its leading comma changed). Microbiology (own builder) has 5 such openings, untouched.
- Per the user, the 38 lost openings are not left as they are: written by hand in `data/Prepladder/pharmacology/openings.json` (36 new openings, 2 already complete; 5-7, 5-43, 42-32 also explain the key), plus Pathology 25-19. `TextBank.reopen` applies them after the overlay; `overlay=False` (the restructure source) skips them, so the 66 exported batches are byte-identical and running agents are unaffected.

## 2026-10-18 — Pharmacology restructure complete (66/66 batches)

- User rate-limited; 11 in-session agents (6 batches each, high effort) restructured all 66 batches; the session limit interrupted them once, resumed after reset.
- Import: 1,155 passed, 160 unchanged, 0 rejected; 422 tables. 16-4 forced unchanged (misaligned table); 3-2's "Correct answer-" line dropped from the overlay.
- Openings layer: `lead` paragraphs (27-56, 55-3, bolded cut-offs) and table-first restructures (27-36). Tests pin overlay 1,155 / 1,033 with points or tables / 422 tables. Browser verifiers and phone screenshots (light/dark) clean.

## 2026-10-17 — Builder dock pin, Prof-band press flash, plus-button press — measured, fixed, probed

- The user reported two interactions in the Home / Test Builder flow: the Home "Prof 1/2" expanders grey-flash on touch ("the entire region gets the shading color ... it should have a smooth interaction"), and in the builder the plus-icon press "does not feel very good but it's still okay" plus "the Continue to Questions dock ... appears later. It has a significant delay compared to the screen itself." All three were reproduced and measured with Playwright/CDP probes against the locally rebuilt dist before any edit (probe scripts and timestamped JSON evidence under `/tmp/opencode/`: full-flow displacement sampler, press sampler, DOM-API phase timeline, per-frame pin-debug dump).
- Prof flash root cause: press sampling showed the polish layer's `.nk-pressed` scale `.98` with the background unchanged, and the grey commit exactly at click — `app.css` `.nk-prof-head:active` set `background:var(--nkg-active) !important` (the full-row press fill; the app-wide brightness filter did not apply to this element). Removed only the background; the tactile scale, the hover rule (gated on `hover:hover`) and the Motion spring open/close are untouched. Verified: press/click samples stay `rgb(250,250,250)` at every stage and the group still expands (`aria-expanded=true`).
- Builder dock root cause: the page-enter `slideIn` transforms `main.page`, which then becomes the containing block for `position:fixed` descendants — the action bar resolved against the page box (bottom ≈ 2130–2220 px) and left the viewport for the whole 340 ms slide (measured dock top 1964–2056 for ~310 ms; the entry carry-over repeats the slide, so the bar reads as "arriving after the screen"). The earlier probe-side workaround (`e39007c`, waiting for animations before reading the bar's scroll) documented the same mechanism. `nk-feel.slideIn` now collects fixed bottom docks in the bottom band and starts one constant companion `translate` animation per bar on the same 340 ms clock (aligned to the enter animation's start time via `enter.ready`), re-pointed to the settled page box during the first frames (the dock reservation padding is measured off while a transform is on the page), and dropped exactly when the enter motion finishes or is cancelled. Full-flow probe after the fix: `C_builder_step1 displaced_runs []` (was `[[676,676],[770,851],[893,962]]`), tabs / step 2 / session also `[]`, zero page errors; the per-frame dump shows the bar held at its resting position through the slide and released on the final frame.
- Plus pill: its `.nk-tests-build:active{scale(.97)}` never applied (interaction-polish's `scale(.98) !important` won every press — confirmed by computed style); replaced with a scoped `:is(:active,.nk-pressed){transform:scale(.95)!important}`. The button navigates away on click, so only the press-in is visible; the instant commit and the eased return stay with the polish layer.
- Step-1→2 delay (measured, not re-architected): the whole transition is one 0.9–1.4 s main-thread block — 319 ms markup build, 54 ms parse of the 305 KB shell, a single native `focus()` on the new `<h1>` costing 359–457 ms (the interaction-polish "announce the new step" focus), ~420 `swapIcon` innerHTML writes (~86 ms), then style/layout/paint. An A/B with the h1 focus skipped saved only ~67 ms (the focus mostly pays the layout the first paint needs anyway), so the announce-focus was deliberately left in place. `nkCbtPool()` now runs once per builder render (3× before, ~40 ms) with identical output, locked by the existing builder test.
- Gates: `tools/verify_local.py` 95 checks, `test_bank_aware_cbt_builder_v1` (behavior + install), `test_interaction_polish_v1`, `test_professional_subject_groups`, `verify_visual_refinement_browser` at 320/390/820/1194 all green locally; desktop smoke keeps the static in-flow bar untouched. Branch `feature/ux-dock-press-polish`; build-verified pending CI; physical-device checks open. To stay within STATE.md's 150-line cap, three superseded lines were folded out (the PrepLadder figure-trim note and the Marrow figure-audit bullet — both already in this log; the Notes/PDF-loader section became a Memory-pointers line).
- Promoted main `acc898ab` (PRs #124–#127): run `39094944533`, deployment `https://300c7f4e.nk-qbank.pages.dev`. Live check: Clinical Trials Q4 shows 4 options; 27-36 and 55-3 hand-written openings; Pathology 6-12 table headers Features/Transudate/Exudate.

## 2026-10-18 — App-wide press language v2 — the push-back removed everywhere

- The user reported ("fix the fragility... 90% of the buttons") that subject buttons, QBank banks inside subjects, topic rows and the Home Prof expanders "push back" on tap. Audit against the rebuilt dist: the press language moved controls on touch-down in ~25 rule families (scale .92–.995; shared polish `.98`; nav icon `.94`; option `.99` in four variants; `.nk-topic-cell` grew 1.3×; prof band `.985`; Build pill `.95`), and the Home hover lifts were `translateY(-1px)` rules ungated on touch — the subject and UWorld cards kept a stuck lift after a tap (2901-pixel diff persisting at 650 ms in the pre-fix tap-frame series; every family visibly scaled mid-press).
- Fix in `app/src/main/assets/app.css`: every movement-based press state removed — the shared polish scale, the nav icon shrink, all option scales, the Bookmark icon shrink, the prof-band scale (comment now documents the expand-only response), the `.topic-session-btn` translate, and every family scale (revision actions, test source card, nkg-action, module stepper, chapter actions, topic resume/map cell, saved practice, save-mock, toast action, subject/insights/test-shelf families, auth submit, note bar trimmed). Kept on purpose: the instant `.nk-pressed` commit + haptics, color-only press fills where the design already had them (builder group toggles and `.nk-module-topic` keep the liked `--nkg-hover` #f2f2f2 fill — verified fill-only, no transform, no residue), the option press ring, keyframes and all reveal/expand animations. Nine ungated `:hover` lifts are wrapped in `@media (hover: hover) and (pointer: fine)`; the desktop lift is verified via CDP `CSS.forcePseudoState` (subject card and Home focus action lift only on a fine pointer).
- Contracts updated instead of deleted: `tools/test_interaction_polish_v1.py` now asserts the polish section has no `transition:transform` and no non-`none` `:active` transform; `tools/verify_interaction_polish_browser.py` asserts `transform:none` during a real pointerdown in normal and reduced motion (both were asserting the old tactile scale).
- Verified locally against `build/web`: the real-touch CDP frame series for subject card / Prof band / UWorld card / topic row / bank card is pixel-identical (0 changed pixels) from touch-down through release and 650 ms after — previously the subject/UWorld cards never returned to pre. A 14-control computed-style press audit shows no transform/rect/bg/shadow/border change and no residue. Interaction-polish browser contract 5/5 viewports; visual refinement 4 widths; `verify_local.py` 99 checks green; probe verdicts for the plus-press (`transform:none`, `.nk-pressed` still commits) and the prof head (no grey, no movement, still expands). Docs addendum appended to `docs/INTERACTION_POLISH_2026-10-02.md`. Branch `feature/press-fragility-audit`; build-verified pending CI; physical press-feel check on the phone remains open — the whole point of the change is feel, so do not call it device-verified before the user confirms.

## 2026-10-18 — PrepLadder stem tables shipped; UWorld extractor OCR repairs

- User: matching questions are visible again but show as a flattened block; fix them "and any sort of other bug like that". Agents rebuilt 90 tables from the printed pages (probe: 125 stemTables app-wide, 0 conflicts, 0 flat lists left); 5 choice-text fixes. PR #131 merged; main's PWA run failed one verifier (Q14 needle now a CSS-uppercased header) → PR #132; promoted `25fa6b66` as deployment `da47464c`, verified live.
- UWorld extractor (`tools/uworld_auto/extract.py`): pages of one item resolve to one question ID before smoothing (popups and misread or missing IDs: 874/814, 2299/22599); answered views found by an OCR-garbled label or, failing that, choices with percentages above the Explanation heading (Microbiology's panel often OCRs as noise). Dermatology 64 → 97 questions (16 pages unclaimed); re-extractions of all five new collections in progress.
- The 2026-10-18 "pharmacology 1" Drive link is the same PrepLadder Pharmacology folder already integrated (2026-10-17).

## Moved from STATE.md 2026-10-18 — Previous certified production reference — 2026-10-04

- Production product `315cfcccc2a0d830aa851fbd136f3e8d14e215e8` / merged PR98 (user-authorized promotion): accepted interaction/visual/revision chain, three UWorld collections, app-wide audit repairs; all 103 local checks, Engineering `37191000202`, full run `37191000207` and release `37192960486` pass; canonical-root HTML SHA-256 `086b04f41fcf610af844b76652b7c6368392dc26d9bd8f609b258b2a6e77897b` matches `https://92774e98.nk-qbank.pages.dev`. Ophthalmology (30 q / 204 pages / 8 native tables / 77 source figure placements from source PDF `56fe817…`) and the 283-asset UWorld inventory are source/flow reviewed; audit repairs: account Back/email/contrast, Topics focus, empty FSRS actions, completed-start migration/file/private-asset boundaries, hosted frame/MIME/referrer policy. Build-verified/hosted-verified only — not physical-device or clinical acceptance; use the canonical root (older `main.` alias stale). Reports: `docs/PREPRODUCTION_AUDIT_2026-10-04.md`, `docs/UWORLD_OPHTHALMOLOGY_COLLECTION.md`.

## Moved from STATE.md 2026-10-19 — Production, IndexedDB progress and faster CI — 2026-10-12

- Branch `feature/home-v12-redesign`: progress lives in IndexedDB (`app/src/main/assets/nk-store.js`, loaded before every other script). Heavy `qbank_state_*`/backup keys are served from memory, committed per task in one IndexedDB transaction, and the primary is also written synchronously to localStorage so an instant reload never loses a save. First run migrates localStorage; restore points (30 min / daily / before reset, restore, migration) are listed under More > Restore points. Checked by `tools/verify_progress_store_browser.py`.
- CI: `tools/run_browser_suite.py` runs all browser verifiers four at a time in one step (Marrow wrapper's eight scripts and four UWorld widths are separate entries); UWorld exhibit crops are cached on their inputs (browser-case helpers excluded from the key). Full green run ≈16 min (was 25–35). Geist is the only UI (the `?ui=legacy` switch is retired) and every verifier tests it. Legacy markup/CSS remain as Geist's base. `tools/prune_unreachable_css.py` (run by `build_web_dist.py`) drops CSS whose required classes/ids appear in no markup, script or data of the build (~110 KB: ~56 KB legacy inline, ~52 KB pruned from `redesign/` sources). Legacy rules Geist overrides were then removed (see Bake).
- Bake: `app/src/main/assets/index.html` is source (≈180 KB: markup and scripts, no data, no module copies, no CSS). The 62 build-time patch scripts are retired (read them with `git show eb84d7f6:tools/<name>.py`); `MainActivity.java` and `source_visual_renderer.js` hold their generated form. Script features live in `app/src/main/modules/*.js` and sit in the page as `/* @module <file> */` markers; tests read the page via `tools/app_page.py`. Data sits at `__NK_DATA_<NAME>__` tokens, filled by `tools/build_app_data.py` (output byte-identical to the old 19 MB page). All CSS is one stylesheet, `app/src/main/assets/app.css` (old Geist files first, then the former inline blocks in cascade order, each headed `/* ── <name> ── */`); declarations that always lost to a Geist rule were removed, checked by a computed-style comparison over ~380 verifier screenshots (light/dark, phone/tablet): no real differences. Do not reintroduce page-patching steps; add CSS to `app.css` under a new section header.
- Open app findings (not yet fixed): gold wrong-option label uses `esc(o.text)`, not `nkScientificMarkup`; `startAllSubjectPractice` has no button; `nkInsightsExpanded`/`nkToggleInsightsExpanded` unused; the Insights focus and coverage sections are no longer shown since learning_insights replaced `analytics()`. Restoring or removing them needs the user's call.

## Moved from STATE.md 2026-10-19 — FSRS deep audit — three fixes, permanent suite, promoted — 2026-10-16

- Full-system FSRS audit (scheduler, host, persistence, sync, browser): `nkFsrsQueue` built an engine per sort comparison — now one engine + one retrievability value per card (346 ms → ~70 ms on a 2,984-due backlog, ordering unchanged); settings merge per field via `state.fsrsPreferencesAt` stamps (stamp-less payloads keep the whole-block merge); `nkFsrsRecordAttempt` heals a missing derived cache by replaying stored attempts. Permanent suite `tools/test_fsrs_audit_v1.py` (52 scenarios; `verify_local.py` 96 checks) plus real-clock browser rating-dock probes; ledger `docs/FSRS_AUDIT_2026-10-16.md` (F1–F5; dead legacy review paths and the final-review overlay footer rule recorded as non-changes). Product commit `056046a0`; main CI green (Engineering `38889903337`, PWA `38889903319`); promote `38919155135` published `https://5f78b822.nk-qbank.pages.dev` — live markers verified, the previous deployment lacked them. Physical-device checks remain open. **2026-10-17 correction:** F1's "seen today" narrowing to due cards broke the daily cap (cap 20 admitted 19 more after 20 reviews); PR #117 (`4063eca8`, promoted) restores the full scan, adds S4c (53 scenarios).

<!-- moved from STATE.md 2026-10-19 -->
## App-wide press language v2 — no movement on press — 2026-10-18

- Branch `feature/press-fragility-audit`; resolve live HEAD from Git. The user reported the app-wide "pushed back" feel (subject cards, QBank banks inside subjects, topic rows, Home Prof expanders). Root cause: the movement-based press layer — scale .92–.995 across ~25 rule families plus the shared .98 polish scale and a .94 nav shrink — and one Home hover lift (`translateY(-1px)`) that stuck to subject/UWorld cards after a touch tap. Fix in `app/src/main/assets/app.css`: every press movement removed (scale/translate/`transition:transform`); kept the instant `.nk-pressed` commit + haptics, existing color-only fills (builder group toggles and module topics keep the liked #f2f2f2 fill — now fill-only), the option press ring, keyframes/animations; nine ungated `:hover` lifts wrapped in `@media (hover: hover) and (pointer: fine)` (touch never keeps a lift; desktop hover verified via forced pseudo-state). Contracts updated: `tools/test_interaction_polish_v1.py` (no transform transition / no non-`none` `:active` transform in the polish section), `tools/verify_interaction_polish_browser.py` (press = `transform:none` in normal and reduced motion). Verified locally: real-touch tap frame series on subject/Prof/UWorld/topic/bank cards pixel-identical from touch-down to 650 ms after release (previously subject+UWorld kept a stuck 2901-pixel shift); 14-control computed-style press audit shows no transform/rect/bg/shadow residue; interaction-polish browser 5 viewports, visual refinement 4 widths and 99-check `verify_local.py` green; addendum in `docs/INTERACTION_POLISH_2026-10-02.md`. Build-verified pending CI; physical press-feel check on the phone is open. Earlier 2026-10-17 milestone (merged PR #119): prof-band grey flash removed, builder dock pinned on page-enter slides, Build pill press deepened.

## 2026-10-18 — Press language v3 — the dip: acknowledgment without movement

- The user phone-tested v2 ("They are not fragile anymore") and asked for feedback: "After clicking, for basically a millisecond, I'm not even sure which button I clicked." v3 keeps the zero-movement contract and adds a state-layer dip on the `.nk-pressed` class: `box-shadow: inset 0 0 0 9999px color-mix(in srgb, currentcolor 5%, transparent)` (~#f2f2f2 on white — the liked builder-toggle tone; inverse surfaces lighten like Material's on-color overlay). No scale, no translate, no entry transition.
- Research: transitions.dev's free set has no plain button-press recipe (motion-forward); shadcn issue #8960 is the same complaint — recommended `brightness-95`/inset shadow, later comments rejected the scale addition. The state layer is Material's recipe without movement.
- Class, never `:active`: real-touch Chromium keeps `:active` sticky after a tap (found when the dip masked the committed exam ring and failed its same-frame contract); the JS `.nk-pressed` lifecycle (pointerdown, 9px slop cancel, pointercancel, blur) already models presses precisely for touch and mouse, so the layer keys on it only.
- Release behavior: a completed tap adds `.nk-pressed-out` and the layer melts off over 180ms (`transition:box-shadow 180ms`), so the eye keeps the target through the action; scroll intents/cancellations clear instantly; the reduced-motion block suppresses the melt (instant exit) while the dip itself still shows (no motion).
- Surfaces vs controls: the dip excludes overlay backdrops/sheets (`:not(:where(.modal-backdrop,.nk-qs-backdrop,.qb-nav-backdrop,.phys-zoom-backdrop,.nk-session-review-backdrop,.v102-topic-modal,#nk-practice-sessions,#nk-mock-sheet,#nk-restore-sheet,#nk-quick-sheet))`); the sheets neutralizer also sets `box-shadow:none !important`.
- One language: ten per-family `:active` fills retired (builder tools/group actions, bank-list subjects, module topics, group toggle, pool grid, session-head icon buttons, topic options, mock rows, note bar, note dots/back). The option press ring never applied in Geist (two `!important` cleanup rules with ID specificity beat it), so options now carry the universal layer; the committed exam ring still flips on its own frame. `brightness(0.96)` dims (auth submit, reduced-motion block) retired.
- Specificity: geist `!important` transitions (`(1,3,1)` `.nav-item`) and `!important` shadow resets beat a flat `(0,2,3)` layer; the geist dip/melt rules carry a double `:is(body,#nkg-root)` boost `(2,3,2)`, and the RM block got the matching `.nk-pressed-out` suppressor (same specificity, later, so RM wins). Two early mis-edits — a descendant-combinator typo (two matching ancestors required) and the `:active` keying — were caught by the browser contract before landing.
- Contracts updated: `tools/test_interaction_polish_v1.py` (layer rides the class, never on `:active`; `transition:box-shadow 180ms` melt; `nk-pressed-out` in the module; no `brightness(0.96)`) and `tools/verify_interaction_polish_browser.py` (5 viewports: dip on press, instant cancel clear, melt on pointerup with RM suppression, options carry the layer, `transform:none` throughout).
- Verified locally against the rebuilt dist: new 16-control press-ack probe (`/tmp/opencode/ux_press_ack.py`) — subject card, prof head, nav item, focus CTA, icon button, streak card, topic row, filter chip, bank card, bank back, build pill, settings/profile rows, builder group toggle, module topic, dark-theme subject — layer present, zero geometry change, melt, clean release, pixel Δ ≈7–12/255 (darkening on light, lightening on inverse; dark theme +9). `verify_local.py` 99 checks; interaction browser contract 5/5; visual refinement 4 widths. Build-verified pending CI; the physical press-feel check on the phone is the acceptance step.

<!-- moved from STATE.md 2026-10-19 -->
## PrepLadder flattened stems now real tables — promoted — 2026-10-18

- 90 questions whose source PDF flattened match-the-following / statement lists into one run of text now render as tables (Pathology 41, Pharmacology 35, Microbiology 14). Hand-checked data `data/Prepladder/<bank>/stem_tables.json` (stem + columns + rows, lists in printed order so the table never gives the key away; every key label must head a cell or the build fails), applied by `tools/prepladder_stem_tables.py` in all three builders; `option_text.json` replaces 4 picture-choice sets whose descriptions gave the answer away and splits pharmacology-14-3's glued choice. App: a `stemTables` entry wins over the parser (`question_presentation.js`). Bank tests pin counts (49/41/35 stemTables) and rows. PRs #131 (`80952f25`) and #132 (`25fa6b66`, the Pharmacology browser verifier now asserts the tables; CSS uppercases headers so text needles must not use header words). Promote run `39137199204`, deployment `https://da47464c.nk-qbank.pages.dev`; live check at 390 px: pathology-13-5 and pharmacology-14-3 show 4-row tables, microbiology-33-17 shows its neutral choices, no page errors.

## 2026-10-19 — Pre-pause release v1.0.0 (PR #137, merge 03e8d9b7)

Moved from STATE.md at the pause:

### Press language v3 — instant press acknowledgment, zero movement — 2026-10-18 (merged with the 2026-10-19 bug-hunt release)

- `feature/press-ack-v3` (PR #130): on touch-down a control fills with `box-shadow: inset 0 0 0 9999px color-mix(in srgb, currentcolor 5%, transparent)` riding the `.nk-pressed` class (never raw `:active`, which sticks on real touch); completed taps melt it off over 180 ms (`.nk-pressed-out`, `interaction_polish.js`); slop/cancel/blur clear instantly; backdrops and sheets never dip. Contracts: `tools/test_interaction_polish_v1.py`, `tools/verify_interaction_polish_browser.py`. Detail in `SESSION_LOG.md`. The user chose to ship it with the bug-hunt fixes.

### Rarity tiers + Tests button + nav pill fixes — promoted — 2026-10-19

- PR #135 (`fix/ux-bughunt`, merge `233fdb90`) carries `feature/rarity-tiers` (on top of `feature/no-answer-banner`: Correct/Incorrect banner is screen-reader only in every bank). `question_rarity.js` gives Legendary/Great/Rare/Easy/Low signal from per-source percentile cutoffs (UWorld 38/46/62, Marrow 26/37/58; recompute with `tools/compute_rarity_cutoffs.py`, unchanged on 2,320 UWorld). UWorld and Marrow cohort chips carry `data-nk-tier`; foil/glint/glow only via CSS `:has(> .nk-answer-outcome.is-correct)`, a miss shows the tier in muted type. Browser-checked right vs wrong for every tier.
- Tests "Build a test" button renders after `shell()` (outside `main.page`): page-enter transforms on main had re-anchored the fixed button (65 px jump for ~300 ms). `nk-redesign.js` measures `--nkg-dock-h` synchronously on render (stale builder value gave a one-frame 92 px jump). `nk-feel.js` `navGlide` starts a rebuilt nav's pill lit at its old spot, so same-route re-renders (Home progress range, Insights filters) no longer blink the active tab.
- Full build on the branch (run 1740) and on main green; promote run `39268244561` → `https://1e2a3bbd.nk-qbank.pages.dev`; live `verify_uworld_biochemistry_browser.py --url` passed at 390 px.

## Moved from STATE.md priorities — 2026-10-20
- Completed final completeness pass source-reviewed 254 unique questions (226 initial + 28 supplemental): 89 repairs (74 contextual/15 exact; 81 text/table/notation/key and eight native images), 132 already complete, 33 underdetermined source omissions gated, including ANAT62Q6. Compiled display ledger: 114 entries; source tests pass across four variants. CI queue requires all new structural/glyph/question-visual candidates reviewed (195 current residual candidates; zero unreviewed). See `docs/QUESTION_COMPLETENESS_FINAL_PASS.md` and the pinned `data/question_completeness_reviews_v1.json` ledger. Raw imports remain immutable.
- Regenerated final image coverage: 1,502 references / 1,421 released / 79 invalid / two archival holds / zero unresolved cues; runtime 1,486 bindings / 1,306 assets / 1,128 owners. All 52 final local checks pass. Product checkpoint `de9c415cef4915d5b20a42abc9f2299a8595b173` is fully build-verified: Engineering `36732893469` and full browser/PWA/APK/package/Android-emulator run `36732893814` passed. Preview: `https://74f04894.nk-qbank.pages.dev`. All 114 contracts passed 228 runtime checks; eight recovered image URLs match exact native hashes in the live preview. Earlier image/browser assertion failures are resolved.
- Preview-only candidate `feature/home-geist-redesign` (2026-10-08, from main07f6e8c): user-approved neutral Geist redesign as a presentation layer in `app/src/main/assets/redesign/` (tokens, generated legacy colour map `tools/redesign_generate_theme_css.py`, component CSS, Phosphor/Geist vendored offline, theme Light/Dark/System, additive local Profile at `#profile`). Gated on `html[data-nk-ui="geist"]`; `?ui=legacy` restores the old look and browser automation (navigator.webdriver) keeps legacy so existing contract suites are unchanged. No logic/renderer edits; not accepted, not for main/production. Report: `docs/GEIST_REDESIGN_PREVIEW_2026-10-08.md`. Stacked polish candidate `feature/home-geist-polish-20261008`: system pass `redesign/nk-polish.css`, interaction layer `redesign/nk-feel.js` (vendored Motion 12.23.12, layered haptics), user-approved prototype concepts 01/02/03/05/06/07/10 integrated, 08/09/11/12 reworked per user feedback; 108 local checks pass; Full PWA 37805280869 + Engineering 37805281108 pass at aa65e83e; preview https://feature-home-geist-polish-20.nk-qbank.pages.dev. Logic/FSRS audit on the same branch (Anki-style due/learn-ahead/ordering/fuzz, unanswerable-question gates, Continue Practice loop, streak/accuracy undo leaks, legacy list routes): `docs/LOGIC_AUDIT_2026-10-08.md`; physical review pending. Report: `docs/GEIST_POLISH_2026-10-08.md`.
## 2026-10-22 — Six-area bug hunt: 31 findings reviewed, 30 fixes applied

- Branch `bug-hunt/2026-10-19` (off `main` at `25fa6b66`). Six agents each owned one app area (persistence/sync, study engines, question rendering, navigation/UI, Android/PWA/security, build/data/content) and wrote one memory file per confirmed finding under `.project-memory/bug-hunt/<area>/BUG-<area>-<NNN>-<slug>.md`, with evidence, learner impact, root cause, a proposed diff, verification and a `Main-agent review` block. The lead (area 06) reviewed every proposed fix: 30 approved, 1 flagged and rejected, and one approved only after its patch was reworked. The findings and the review are committed at `30a5fc31`.
- The largest win was also the review's most useful catch. `app/src/main/assets/index.html` carried a stale inline copy of `nkSourceTakeaway` next to the maintained module in `app/src/main/modules/question_content_hygiene.js`; `tools/app_page.py` inlines the module into the same script scope, so the later declaration won and the module's implementation never ran. Measured over all 10,105 shipped questions, 2,354 "Key takeaway" values were wrong and 1,940 rendered no card at all. Deleting the stale copy (`304b4531`) and adding a module/page shadowing guard to `tools/test_app_source_parity.py` fixed it; the emphasis test's `fragment()` helper was reworked to match braces while ignoring string, template and regex literals, so it now extracts the function that actually ships.
- One finding was rejected on evidence: `BUG-03-001` claimed UWorld question-block figures render non-essential, which would make 496 questions unanswerable. Every question-block figure carries `role: 'question'` and the build refuses a figure whose role does not match its slot (`tools/uworld_reviewed_document.py:47`), and the shipped expression already marks them essential. The proposed patch would have made it worse (it added a flag the function never read). The finding is withdrawn with the counter-evidence recorded (`2d59ea51`).
- Four more proposed patches were wrong as written and were reworked before being applied: the FSRS undo patch put the recovery call inside a `forEach` over a snapshotted key list, so a learner whose very first correct answer was the only rating still lost it; the Android native-bridge patch only removed a null guard; the `confirm()`/`prompt()` patch declared its handlers inside another method, which does not compile; and the `build_app_data.py --out` patch registered the argument after `parse_args` and contradicted itself with a second flag.
- The 30 approved fixes were applied one narrow change at a time, each with a regression that fails when the fix is reverted: durable-save rollback, progress-store pruning/usage/freeze/announce, Practice start corrupting a timed test, FSRS undo, a failed resume, pending ratings lost when a tab is hidden, the account snapshot adopting another device's identity, the timed expiry rolled back by the navigation transaction, the source-visual viewer missing a cached image, the ordered-block table renderer, UWorld option percentages, the four whole-phrase search filters, the Home subject card, the bankless topic chapter, the Android manifest, the WebView URI schemes, the service-worker range headers, the native bridge, the WebView dialogs, the web build's asset check, the data build overwriting the source page, and the PrepLadder flat explanation.
- `BUG-06-001` was the largest data change: the flat `explanation` of 2,668 of the 3,982 PrepLadder text-bank questions was captured before the restructure overlay, so the Key takeaway was computed from a document the learner does not see. The flat copy is now derived from the same blocks the app renders, and the table-flattening format was decided and stated (the table's title, then one line per row with the cells joined by two spaces — what the app's own table-aware takeaway picker splits a row on). The three banks were rebuilt and their shards committed; 357 takeaways changed, none lost its card and two gained one.
- `BUG-06-002` changed the build's data flow: `build_app_data.py` used to write the filled page back over the source page. It now writes `build/app/index.html` and never touches the source, the web build ships that page, and the pipeline's inline-JavaScript check, generated-contract check and 56 greps were repointed at it. The full pipeline cannot be run here, so this needs a passing GitHub Actions run.
- `BUG-06-003` installed a builder gate that fails when a stem pointing at a picture has no question-role figure, with the 13 Microbiology questions that already ship listed in `PENDING_QUESTION_FIGURES`. The 15 affected questions (13 Microbiology, 1 Anatomy, 1 Biochemistry) still need their figures released or to be withdrawn; the gate stops the class from growing but does not make them answerable. **Resolved later on 2026-10-22: 13 were cue false positives and stay shipped, 3 questions were withdrawn, and 1 figure was rebound — see the resolution entry below.**
- Verification: 12 new test files assert the fixed behaviour against the shipped code, and each was checked to fail when its fix was reverted. The whole Python suite is green except the ten UWorld tests that need `data/uworld/`, which this sparse checkout does not contain. The Android shell and the CI pipeline changes need a passing GitHub Actions run and a device check before they are called build-verified.

## 2026-10-22 — Figure-less Marrow questions resolved: 13 false positives, 3 withdrawals, 1 rebind

- The six-area report's "15 figure-less questions" did not survive evidence review. Thirteen Microbiology stems used "shown by" verbally ("Tumbling motility is shown by ___", "Kanagawa phenomenon is shown by ___"); they ask for an organism or phenomenon, not for a picture. Withdrawing them would have deleted valid questions. The builder cue in `tools/build_microbiology_marrow_bank.py` now matches only visual deixis ("shown below", "the region marked", "the image shows"), `PENDING_QUESTION_FIGURES` is empty, and all 13 stay shipped. Re-running the narrowed cue over all four Marrow banks produced exactly the questions below.
- Three questions genuinely could not be answered from the bank and are now withheld at the app shipping boundary: `marrow__ANAT_CH45_Q004` (stem asks about a marked region; the only candidate is the tracked, unreleased, unmarked page-816 crop `anatomy-ch45-q004-question-unmarked-source`, `REVIEW_REQUIRED`), `marrow__BIOCHEM_CH17_Q014` (stem says a teeth image is shown; `SOURCE_REVIEWED_NO_VISUAL` confirms neither the question nor explanation page prints one), and `marrow__MICRO_CH18_Q013` (stem cites a chest X-ray; only the GMS stain `MA7849_exp_img_1` was extracted).
- New `data/marrow/withdrawn_questions_v1.json` records each ID, reason, evidence and restore condition. `tools/marrow_bank_data.py` filters those IDs in `app_marrow_records()` only — the canonical shards and audits keep every record — and recomputes each topic's `questionCount`. The app now ships 3,434 Marrow questions: Anatomy 1,114 / Biochemistry 581 / Physiology 1,014 / Microbiology 725. `tools/build_app_data.py` validates Biochemistry explanation batches against the canonical source record, because the withdrawn question still owns its approved explanation.
- `marrow__PHYSIO_CH35_Q020` had the opposite defect: its released bar chart (`physiology-region-ff76eff3b68bd593`, reviewed as "matching the identification task") was bound only as an explanation, while the stem opens "The following picture shows...". The registry binding is now `role: question`; `marrow_visual_metadata.js` regenerated (`MARROW_IMAGES_RELEASE_OK questions=1128 assets=1306`).
- Verification: `tools/build_microbiology_marrow_bank.py --check`, `tools/test_microbiology_marrow_bank.py`, `tools/test_marrow_withdrawn_questions_v1.py`, `tools/marrow_images.py validate`, `node --check marrow_visual_metadata.js` and a direct `build_app_data.marrow_data()` build all pass locally. Also updated the browser count expectations to the shipped totals (Anatomy 1,114 / Biochemistry 581) and isolated `tools/test_crawler_exclusion.py` from a real `build/app/index.html` by pinning `BUILT_PAGE` to a missing fixture path; the first preview run (`39747095086`) failed there because the data step left a filled page behind. `tools/verify_question_completeness_browser.py` skips withdrawn IDs. A branch preview is being dispatched on `bug-hunt/2026-10-19`; production is not promoted and must not be promoted before the user compares it with `main`.

## Moved from STATE.md 2026-10-23 — First Prof 2025 editions as of 2026-10-20

- **Owner away ~4-5 days from 2026-10-20.** On return: check PR #142 (merge + promote if not done), then Anatomy. **Biochemistry:** PR #141 merged `ab2a0980`, promoted by run `39395776327`. **Physiology (PR #142, branch `feature/prepladder-physiology-11`):** `prep11physio.pdf` (958 Q / 49 lessons) via `tools/build_prepladder_physiology_bank.py` on the shared `tools/prepladder_edition_bank.py` (Biochemistry now uses it too; kwargs `key_fixes`, `reviewed`, `links`, `withdrawn`). 988 Q: 867 continue earlier `physiology-<ch>-<n>` ids, 91 new `physiology-q<QID>`, 54 earlier (30 dropped-by-2025 + 24 whose 2025 explanation is missing/fragment/figure-only, same key); 2 exact repeats dropped (`duplicates` in edition_map; completeness verifier skips them). 31-6 (graph choices printed by neither PDF) continues `physiology-24-6` with `options: []` → unavailable. 41-22 / 18-2 keys checked by hand (18-2 choices = "Diagram a–d" from the stem figure, `option_text.json`). `stem_tables.json`: 9-22, 19-12. All 27 old→new key changes audited: none need fixing. Index (10 sections, PDF order; PYQ lessons with their system): CNS, General, Nerve & Muscle, CVS, Blood, Renal, Respiratory, GIT, Endocrine, Reproductive — **not yet confirmed by the owner**. index.html `TEXT_EDITION(subject)` swaps the text bank in for the PDF-page record. PYQ journey pin now 98 topics · 3,228 Q. Figure-only 2025 explanations count as unusable (moved Biochemistry 15-2 to earlier).
- **Anatomy (not started):** Drive folder `1FpNacM7tohZTXYntkkAbOxIylMW_m4Pe` (list with `embeddedfolderview?id=`): `anatprep11.pdf` (`1BZpJz4SvvhpJJiQU6VOXXu5niVlRDMYn`); 01 master/manifests `1z1BEEzN5MaHS8IloQXTqAxcgY45TB4uy` (06 = complete 1,102-question JSONL `1rTz4oIcJimSzukW6s6AB8j40kShlRbOF`); 02 lesson JSONL parts `1S--TA1OQVDcIRPDpFB9kcxG2gWcM2uQf` (54 lessons, 10 regions); 03 images `1XTx73GhlBhZH2WVqgXZQ5f241XHSzzpe` has only 3 zips (L15 PYQ, L37-41, L42-46) — owner says search the whole Drive for the other image zips, else extract figures from the PDF; 04 needs-review `1ru4uIt_me9qNvRJSPoRk2kMwLeke90J_`. Plan: `prepladder_anatomy_glyphs.py` (PREFIX ANA11, ALIGN), builder like Physiology with `load_old` = Anatomy record of `subjects_qbank_data.js`, then the same verifier updates (presentation anatomy ids, marrow core Anatomy PDF loop, completeness anatomy representatives, PYQ totals, uworld counts).

<!-- moved from STATE.md 2026-10-23 -->
## Microbiology Marrow complete — part 07 integrated (726 questions / 25 topics / 6 sections) — 2026-10-16

- Branch `feature/microbiology-marrow`; resolve live HEAD from Git. All uploaded parts are integrated in `tools/build_microbiology_marrow_bank.py` (`PART_LAYOUT`, schema 2); split page offsets pinned by embedded page-image SHA-256 against the full 173-page Qbank (03→48, 04→74, 05→100, 06→126, 07→152). Built bank: **726 questions / 25 topics / 6 sections / 235 figures**, `incomplete={}`. Part 07's first module joins part-06's Mycology half (module 22 = Q1–35, combined title, true total 35); new topics: 23 General Parasitology & Helminthology (16), 24 Protozoology (39), 25 Applied & Clinical Microbiology (15). Parts 01–02 IDs unchanged; learner progress carries over. `source_parts()` still prints `MICROBIOLOGY_MARROW_PARTS_PENDING` for future un-integrated uploads.
- Error hunt over the earlier integration found and fixed real issues: (1) the systemic-bacteriology `plannedIndex` restarted mid-list — renumbered 01–10, synced topic `plannedSlots`, and `tools/test_marrow_topic_taxonomy.py` now locks the full chapter-to-slot map (`MICROBIOLOGY_SLOT_MAP`); (2) a display leak — `nkEmphasisHtml` runs after `nkScientificMarkup`, so an apostrophe-led bold (`'**Myeloma**` → `&#39;**Myeloma**`) hit an entity boundary the flanking rules did not know: `;` before and `&` after a marker run now count as punctuation, with one regression case per direction (source MB8721 / CH25 Q014); the emphasis test prints node stderr on failure instead of swallowing it.
- Local gates green: bank/taxonomy/emphasis tests (726/25/235; 10,164 chunks), `verify_local.py` (95 checks), browser verifier `MICROBIOLOGY_BROWSER_OK topics=25 sections=6 questions=726 peer_stats=on part07=on`, probe `ALL_PROBE_CHECKS_OK`. Integration commit `72fe1a24`: Engineering Gate 38852775477 + PWA 38852765898 passed (first deploy of the 726-question bank).
- **Promoted to production 2026-10-16 (user-authorized)**: main's four SourcePDF upload commits merged into the branch, then `main` fast-forwarded to `ebd1c947`; branch CI green at that SHA (Engineering Gate `38857895703`, PWA `38857901413`). Promote dispatch `38859432309` (`build_apk=false`, `promote_production=true`, exact `release_sha`) asserted the Pages production branch `main` and published deployment `d06483c9`, verified live: `PREVIEW_CHECK_OK url=https://d06483c9.nk-qbank.pages.dev/ motion=spring bank=726 topics=25 sections=6 tiles=on pill=on strip=on questions=on`. Canonical root `https://nk-qbank.pages.dev` sits behind the owner's Cloudflare Access (email PIN / Google, owner only; `*.nk-qbank.pages.dev` previews are not covered) and serves the latest production deployment. Verify production via the promoted deployment URL or the owner's session; `main.nk-qbank.pages.dev` is a legacy alias frozen at the pre-branch single-file build and is not production. Physical-device checks remain open; the branch is merged and promoted. Follow-up Home polish promoted the same day: the UWorld entry chevron now sits on the card's right edge (3-column grid override where the Geist declutter rules hide the entry's Open action; locked by the Home contract and the UWorld verifier's flush-right assertion), deployment `4e8fe836`, live checks `PREVIEW_CHECK_OK` + `LIVE_UWORLD_OK chevron_gap=1px`.

## 2026-11-12 — Explanation highlights (Hark), branch `feature/explanation-highlights`

- Owner asked for colour highlights in explanation text in every bank, persisted per question and synced across the Android WebView and the PWA. Built as one module (`question_highlights.js`) on top of `nkStudySupport`, a new `highlights` sync kind reusing the per-device envelope pattern, and a CSS section. Anchors: zone text offsets with quote/prefix/suffix fallback; whitespace-only table/list nodes and buttons/svg/headers are not counted.
- Verified locally: `test_question_highlights_v1.py` (anchoring, edits, tombstones, two-device merge, echo control), sync/notes/parity/pipeline/visual-refinement tests, and the new browser verifier at 390 px and 1280 px in light and dark. Physical Android long-press selection not verified.
## 2026-11-12 — Voice clips in My notes (`feature/note-voice`, local only)

- Branch `feature/note-voice` from `origin/main` `ad8b9f84`; not pushed (no credentials). Preview only; owner approval before merge.
- `question_notes.js`: `audio` block type (sanitized, ≤5 per note), recorder/player UI in the note page, Rename caption, voice counts in the bar and My notes list; `noteVoice` helpers (`nkNoteSyncNotes`, `nkNoteVoiceEnvelopes`, `nkNoteKeepVoice`, `nkNoteApplyVoice`). `question_note_media.js`: MediaRecorder capture, audio import, audio assets (meta + full) through the existing chunk upload/download with `kind:'audio'`, player hydration. `cross_device_sync.js`: four small edits (push `noteVoice` kind, capture it, keep clips when `noteBlocks` arrives, apply `noteVoice`); merges cleanly with `origin/feature/explanation-highlights` (`git merge-tree`). CSS section `nk-note-voice-v1`; Geist add-menu fan for four items + microphone icon; `Permissions-Policy` `microphone=(self)`.
- Finding: older versions' `nkNoteSanitizeBlocks` drops unknown block types and their capture re-uploads the shortened `noteBlocks` with a newer timestamp, so clips could not live in `noteBlocks`; hence the separate kind.
- Verification (local): `verify_local.py` same pass/fail set as the untouched base (failures are data/image/PDF files excluded from the sparse checkout); voice unit test; voice, media and notes browser verifiers passed against the public preview `20c6d67c` with this branch's modules/CSS swapped in by a local proxy (no full local build: data images/PDFs not checked out). Full GitHub Actions not run.
- Next: push, run Engineering Gate + full build, owner review on the preview, physical iPad/Android PWA check of recording (iOS records MP4/AAC).

## 2026-11-12 — Voice Pause/Resume; voice + highlights merged together
- Owner asked for a Pause option in the voice recorder that continues the same clip, then both features merged into `main` without breaking anything. Added Pause/Resume on `feature/note-voice` (`f762ac2c`), merged `feature/explanation-highlights` and `feature/note-voice` on `integration/notes-voice-highlights` off `main`; only `STATE.md`/`SESSION_LOG.md` conflicted (kept both). Code overlaps (`app.css`, `cross_device_sync.js`, both workflows) merged cleanly: sync kinds `highlights` and `noteVoice` both registered. Merge to `main` after Engineering Gate + full build pass on the PR. Production promotion not done.

## 2026-11-12 — "Not studied yet" flag (`feature/not-studied-flag`, Hark)

- Owner asked for a per-question "haven't studied this yet" flag in every practice/test, kept out of FSRS and all stats, synced, shown on Topics and the topic grid with a Practice flagged action, and clearing once answered later. Built as `modules/not_studied_flags.js` (wraps record/skip/submit/navigate/header/grids/topics/chapter), sync kind `notStudied` in `cross_device_sync.js`, CSS section `nk-not-studied-v1`. Doc `docs/NOT_STUDIED_FLAGS.md`.
- Fixed STATE drift: the highlights Undo pill described there was never merged (`hotfix/highlight-undo` abandoned).
- Verified locally: new `test_not_studied_flags_v1.py`, `verify_not_studied_browser.py` (390/1280, light/dark), plus fsrs, fsrs audit, cross-device sync, continue-practice resume, CBT result analysis, exam review flags, notes, highlights, voice, interaction integrity/polish, build pipeline, source parity, product contract (source stage), inline-script `node --check`. CI and merge recorded in the PR.

## 2026-11-13 — Not-studied flag hardening + result-grid fix (PR #170, Hark)
- Owner worry: answer then flag must leave nothing in FSRS/stats; flag→unflag must be exactly a no-op in every combination. Audit found: (1) unflag after a correct answer re-created it (new attempt/pending id and time; the chosen rating and any rating revisions were lost), so flag→unflag changed FSRS; (2) every flag/unflag appended undo + re-record events, so toggling accumulated events; (3) the Practice review sheet kept the skipped/answered colour under the flag (same look as skipped), and post-submit grids dropped flagged questions or showed nothing distinct; Review Solutions omitted them.
- Redesign: flags carry `session`; that session's attempts are hidden (wrapped `nkFsrsActiveAttempts`), never deleted; full card kept in local `notStudiedHeld`; earlier-session flags are withdrawn with undo events once, when cleared; Practice submit settles hidden answers with undo events. Results keep `allQuestionIds` + newer `updatedAt`; strip/Every answer/Review Solutions/navigators render flagged as Not studied.
- Tests: `test_not_studied_flags_v1.py` rewritten with a driven clock/RNG and the real FSRS + Continue Practice modules: 31 scenarios, byte-identical baselines (cards, events, revisions, due queue, counts, stats, results, checkpoints, sync payloads) + sync/merge/cross-device cases. Browser verifier gained result-grid, review-sheet and Review Solutions navigator checks (390 px + desktop, light/dark).

## 2026-11-14 — Abandon session + system Back (`feature/abandon-session`, Hark)
- Owner asked for an Abandon action for every session type that leaves no trace in FSRS, mistakes or stats. Built `modules/session_abandon.js` (supersedes `timed_abandon_grid.js` and its test), native `confirmAction` dialog in `MainActivity`, sync kind `abandoned`, CSS `nk-session-abandon-v1`; doc `docs/SESSION_ABANDON.md`.
- Added scope: Android system Back during a live session asks to abandon, in the APK and in the web app/PWA. Web: guard history entry while a session is live; base `navigate()` holds navigations off the session until the guard pops (history identical to an unguarded run). APK: `onBackPressed` asks `window.QB.nkSessionBack()`. Scheduled mocks and paused sessions keep the old exit warning. `verify_question_interaction_browser.py` and the emulator script now expect the abandon dialog on Back.
- Verified locally: `test_session_abandon_v1.py`, `test_session_back_guard_v1.py`, `test_not_studied_flags_v1.py`, `test_question_interaction_integrity.py`, Android shell/haptics/file-picker contracts, cross-device sync, study-module FSRS. CI results recorded on the branch.

## 2026-11-14 — Not-studied flag bug-report fixes
- Branch `fix/not-studied-flag-bugs` off `main` `1189b69b`. Fixed all 12 report items (see STATE.md); owner-decision items chosen conservatively: #3 flagged no-history questions leave the FSRS pool (skip mark kept); #4 refuse flags after time-up and show the raw score beside the excluded one (denominator unchanged). Local: `test_not_studied_flags_v1.py` green; `verify_local.py` non-data checks green (data-dependent tests skipped locally: sparse checkout without `data/`). CI preview pending.
- 2026-11-14 (cont.) Owner asked to ship abandon + flag fixes together: `integration/abandon-plus-ns-fixes` (merge `c1a4188f`; one tweak in `session_abandon.js`: a restored flag also clears its `notStudiedCleared` time). `main` fast-forwarded `1189b69b..c1a4188f` with owner approval; promote dispatch `43570418338` stopped at the browser stage on timing timeouts (voice recorder tap, note media, Submit redraw), so production did not change. The voice check now retries the add-menu tap (as `blocked_flow` already did) and prints page/guard state if the recorder never opens. Known, pre-existing: the Android emulator job (`build_apk=true`) fails on the bookmark toast (`QBankShell.toast` raises a Java exception; same on `1189b69b`, run `43569378915`), not caused by these branches; to investigate separately.

## 2026-11-15 — Due-review learning queue, advance after rating, flag leaves FSRS (`feature/review-learning-queue`, Hark)

- Branch off `main` `ac9bf744`; no merge, no promotion. New module
  `review_learning_queue.js` (installed after `session_abandon.js`), edits to
  `fsrs_scheduler.js` (two session settings, round-aware session rating,
  `learningRound` tag, scheduling-only `schedulerPreferences`),
  `durable_persistence.js` / `continue_practice_resume.js` /
  `cross_device_sync.js` (checkpoint learning fields, per-field preference
  sync), `learning_insights.js` (skip round repeats), `not_studied_flags.js`
  (R4: flagged = not eligible; answering again starts fresh).
- Decisions: rounds reopen in the same row (membership/hash/abandon guard
  untouched); result = latest answered round, time = sum of rounds; Insights
  count one answer per question per session; flag withdrawal on re-answer
  covers every earlier answer, manual unflag only what the flag withheld;
  saved results never rewritten.
- Local: new suite and every FSRS/revision/flags/resume/sync/abandon suite
  green; full `verify_local.py` needs data absent from the sparse clone.
  CI: see the branch runs. Not device-verified.

## 2026-11-15 (later) — Learning rounds fix pass (`feature/review-learning-queue`, Hark)

- Owner report (Android Chrome, 390 px, dark): the Round 2 pill pushed the flag/bookmark/grid out of the header over "Question 1 of 29"; Round 2 replayed all 29 questions (answered ones read-only) instead of only the 3–4 cards due again.
- Fix: rounds are now a pass over only the due-again cards (`roundPass`), counted alone, confined navigation, badge inside the counter; Round 3+ until none is left; an unanswered card blocks the next round; the result counts round 1 answers (owner: round 1 answers stay intact); chapter/Home accuracy skip repeats; `roundPass` in checkpoint/resume/sync; abandon dialog and paused-revision row count reopened cards; settings drop "Show when due" (interleaving cannot give a round its own counter; old value reads as end).
- Local: `test_review_learning_queue_v1.py` and related suites green; browser verifiers run against the branch preview's assets with the patched page (review learning queue, revision session, session abandon, not studied, continue practice, review dues, app clarity). Not device-verified.

## 2026-11-15 (afternoon) — Due review quiet finish + UI polish (`feature/review-quiet-finish`, Hark)

- Owner: a due review has no score; Finish (and Finish early) must skip the score page and Tests history; FSRS/practice Insights must not change. Then: UI is the priority — make the Review Done moment and "04 Review sessions" look good.
- Done: `nkRevisionFinish` quiet path for `kind==='due'`; `nkRlqEndRound`/`nkRlqFinish` end the review directly when nothing is left; `learning_insights.js` counts round 2+ time without a test record; Revision "Review done" note (`nk-review-done-v1`); settings group "During a review" with a segmented control and a styled switch (light/dark, 360–1280 px screenshots checked).
- Tests: `test_review_learning_queue_v1.py` (quiet finish asserts), `test_revision_session_v1.py`, `verify_review_learning_queue_browser.py` (expects `#quick-revision` + the note), `verify_app_clarity_browser.py` (radio pair). Not device-verified.
- Same afternoon: **Submit attempted** for normal Practice (`practice_submit_attempted.js`, `docs/PRACTICE_SUBMIT_ATTEMPTED.md`): sheet action, partial result (`partial`, `remainingIds`), topic "Continue where you left off", hollow-yellow skipped cells. Owner rules: blanks between answers = Skipped (FSRS skip rule unchanged); questions after the last answer stay out of FSRS; other topic options unchanged. `verify_submit_attempted_browser.py` added to the CI browser suite.

## 2026-11-21 — Scheduled-mock card missing on iPad (`fix/ipad-scheduled-mock-card`, Hark)

- Owner report: Home on the Android phone shows the scheduled-mock ticket, "MAKE-UP OWED · Mixed Subjects CBT · Missed Wed, Nov 18, 10:00 AM · 100 Qs · 100 min · Sit it" and the attendance streak; the iPad on the same account shows none of it.
- Checked: Home insertion is string-based with no breakpoint, UA or touch branch (the existing study-plan verifier already passes at 1194 px); no CSS hides the cards at tablet widths; bookings store `at` as epoch ms (no string parsing or timezone shift in display). Root cause: `state.scheduledMocks` was not in `NK_SYNC_KINDS`, so bookings never left the device that made them. Only the `missed_<id>` zero and make-up results synced (as `tests`).
- Fix: sync kind `scheduledMocks` with an add-only per-booking merge (no last-writer-wins, never deletes, outcome stamps union); `nkSchedStatus` lets a real sitting beat a stale miss and `nkSchedRecordMisses` withdraws the stale zero; booking-sheet time parsed by `nkSchedParseLocal`; `continue_practice_resume.js` `submitExam` calls `nkSchedNoteTaken` again (the stamp had been lost when that owner replaced the page's submitExam). Abandon still refused for scheduled mocks.
- Verification: `test_scheduled_mocks_sync_v1.py` (two Node device contexts, 12 scenarios; fails on the old modules) and `verify_scheduled_mock_ipad_browser.py` (phone Chromium 390 → iPad WebKit 820×1180 and 1180×820 through real envelopes; passed locally with `--fixture` in WebKit). Wired into both workflows; build-apk installs WebKit (falls back to Chromium with a printed notice). Not device-verified on the owner's iPad.

## 2026-11-21 — Device UI fixes — `fix/ipad-android-ui` (off `fix/ipad-scheduled-mock-card`, PR #174)  (owner report; preview only, merge/promote need owner approval)
- Android Home My Progress: figure + "vs last week" chip stay right of the label (`nk-home-progress-copy` nowrap; legacy `flex-wrap:wrap` let it fall under long labels). Today's plan: met goal reads "N today · goal of G met" with "goal of G met" as the goal control; unmet keeps "· Goal G" as one nowrap unit (`today_plan.js`).
- iPad/iPhone Safari: `html.nk-ios` (iPadOS = MacIntel + touch) in `nk-redesign.js`; session header solid with its colour extended 320 px above, session dock colour extended 320 px below (Safari 26 draws the page under its toolbars, so content showed above the sticky header); pinned bars get a one-frame `translate` redraw nudge after scroll/visualViewport resize. `.nk-continue-learning` and `.nk-session-footer` join `DOCK_PIN_SELECTOR` (page slide-in). CSS section `nk-device-ui-fixes-v1` (before the visual layer). Test `tools/verify_device_ui_fixes_browser.py` (fails on the old code). iPad part is not device-verified: Safari 26 toolbar behaviour can only be checked on the owner's iPad.

- Follow-up 2026-11-21 15:05 IST: owner on preview 123252a5 still saw the iPad header scroll away. On iPad/iPhone (`html.nk-ios`) the session header and progress hairline are now position: fixed with the session padded by their height; `@supports not (overflow: clip)` keeps html/body overflow visible on Safari < 16. Verifier runs the iPad case in WebKit. Phone app loads production (BuildConfig.APP_URL), so the iPad gets the phone's bookings only after production ships #174/#175.

## 2026-12-22 / 2026-12-23 — Parallel lanes: CI speedup, storage outbox hardening, UWorld workspace & multi-figure cleanup

- **`perf/ci-speedup` (`d139c42a`)**: CI run `51122095865` passed in ~20m07s (vs `main` `c5b6f431` run `44916013445` at 32m22s). Preview `https://36f9d882.nk-qbank.pages.dev` (alias `perf-ci-speedup.nk-qbank.pages.dev`) browser-verified HTTP 200, 0 console errors. Merged into `feature/uworld-workspace-ui` at `79a3a8f6`.
- **`fix/sync-outbox-storage-quota` (`bffe3b6b`)**: merged `perf/ci-speedup` on top of `d7371c95` (move `qbank_sync_*` to IndexedDB, compact winners, batch outbox saves) and `6555115e` (`Submit Test` atomic double-click test fix). Passed CI `51126683056` after canceling/rerunning hung optional WebKit install on shard `3/3`; preview `https://db51125e.nk-qbank.pages.dev` browser-verified. Line-by-line audit held `main` promotion because (a) it dragged in `perf/ci-speedup`, (b) `cross_device_sync.js` replaced `nkSyncMeta` on `nk-store-sync-recovered` without merging pre-hydration in-memory `outbox` entries, and (c) `nk-store.js` didn't compare against `bestSyncRaw` (missing newer `qbank_sync_pending_v2` already in IndexedDB) or refresh `localStorage` via `syncJournal(bestSyncRaw)` on recovery.
- **`fix/sync-outbox-main-hardened` (active lane off `origin/main` `c5b6f431`)**: cherry-picked `d7371c95` + `6555115e` only (no `perf/ci-speedup`), hardened `nk-store.js` (`bestSyncRaw` + `syncJournal(bestSyncRaw)`) and `cross_device_sync.js` (`nk-store-sync-recovered` merges newer/missing pre-hydration `outbox` entries + matching `localHashes` and saves if merged), and added regression tests in `tools/test_progress_store_v1.py` (`SYNC_PENDING_IN_DB`) and `tools/test_cross_device_sync_v1.py`. Pending local/CI verification, PR, preview check, and merge into `main`.
- **`feature/uworld-workspace-ui` (`4cb248ad` → `27e1795e` → `336c3421`)**:
  - `4cb248ad`: rebuilt strictly for `bank === 'UWorld'` (`html.nk-uw-active`), unified steel-blue header/footer, persistent zebra rail, `MutationObserver` surviving `nkInteractionRender()` (fixed `Next` wiping chrome), fixed Option E occlusion under Geist footer grid, restored strict `tools/verify_visual_refinement_browser.py` from `main`, kept `nk-uworld-workspace-v1` before `nk-visual-refinement-v1`, named `nkUwOnHash`.
  - `27e1795e`: added `timeout-minutes: 5` to `Install WebKit for the iPad verifiers` in `.github/workflows/build-apk.yml` (verified in run `51148546017` -> preview `https://f8631118.nk-qbank.pages.dev`).
  - `336c3421`: removed static `Lab Values` button/drawer/CSS; visually audited 266 WebP candidates across 7 contact sheets and added SHA-256-pinned `data/uworld/excluded_ui_figures.json` (149 leaked `[Submit]`/banner/option-box crops) filtered in `tools/uworld_auto_collection.py` (`5,818 → 5,669` figures); `extract.py` writes prose first; `fix_leaks.py` also filters `explanation`; `uworld_biochemistry.js` reorders uncaptioned leading figure runs into `Exhibits & summary tables` after main prose (2,040 Qs), converts inline `•` runs (≥2) to `<ul>`, preserves `\n+`, strips leading `QUWorld`/`OUWorld`/`CUWorld`, merges dangling `(Choice X).`, splits 36 sentence-ending mid-paragraph `(Choice X)` discussions without splitting inline `(Choice D).`; `uworld_workspace.js` marks wide images (`naturalWidth/naturalHeight >= 1.55`) and odd trailing singles `.is-wide`.
  - Verification for `336c3421`: local `16/16` tests + all 149 SHA-256 pins + Playwright check; Engineering Gate `51243180270` passed (2m43s); Build `51243180229` passed (`build` 16m1s, shards 5m47s/6m5s/7m7s after 1 rerun for PrepLadder voice-note prompt timeout flake, deploy 2m55s); preview `https://a8862a00.nk-qbank.pages.dev` (alias `feature-uworld-workspace-ui.nk-qbank.pages.dev`) browser-verified HTTP 200, 0 console errors, 0 broken images, PrepLadder untouched, `Lab Values` gone, `UWORLD_18950` prose-first + `<ul>` + 13/13 loaded exhibits + dark mode checked. Not device-verified.
  - Follow-ups found: `app.css:3457` Geist `.nk-uworld-figure > button > span` (`font-size:0; width:32px`) hides `.nk-uw-fig-count` (`1/13`) inside a blank grey pill on dark-mode screenshot; 142 Qs have 6+ explanation figs (37 have 8+, e.g. `UWORLD_18950` pages 147–173) needing LFS PDF page audit.

## 2026-12-23 — Mistake ladder review (`feature/mistake-ladder-review`) — branch baseline confirmed (NO production promotion)

- **Upstream sync:** PR #177 (`fix/sync-outbox-main-hardened` @ `259edf57`) merged into `main` as `b8ffc03c` (`[approved-production]`); merged cleanly into `feature/mistake-ladder-review` at `eba46f94`.
- **Commits on `feature/mistake-ladder-review`:**
  - `6c72d92f`: Option B 3-step Mistake/Guess/Skip ladder engine (`reviewMode: 'ladder'`, `ladderStep1Days: 7`, `ladderStep2Days: 28`, Classic FSRS selectable via `reviewMode: 'fsrs'`), `Guess?` toggle dock (`rating 2 ↔ 3`), `tools/test_mistake_ladder_v1.py`, Classic FSRS pinning in unit tests.
  - `f5dd883b`: `nkPatchRecall()` in `question_interaction.js` keeps dock class/text/`onclick` synced in place; aligned 5 browser tests.
  - `4a6525db`: outranked Geist `#nkg-root` rule so ladder cooldown sublabel stays visible (`51269343649` + `51269343694` green, 64/64 browser checks, preview `https://5d2bb93d.nk-qbank.pages.dev`).
  - `3a83d60c` + `bedae8a3`: full UI/CSS/sync sweep — `#fsrs` `Review schedule` interactive 30-day calendar (`nkLadderSchedule`), `#fsrs-insights` `Review insights` (`memory_insights.js`), neutral monochrome Geist dock (subtle amber `Guess`/`Recurring`, muted green `Step 2`/`Cleared`), Home `Fix mistakes` hidden in ladder mode (`today_plan.js`), copy updates (`revision_desk.js`, `learning_insights.js`, `practice_correction.js`), `nkMergeFsrsPreferences` sync for `reviewMode`/`ladderStep1Days`/`ladderStep2Days`, updated `#fsrs` selectors in `verify_visual_refinement_browser.py` and `verify_preproduction_browser.py` (`51298230453` + `51298230371` green).
  - `0f4a0867` (product baseline commit): fixed both High bugs found by the 29-scenario adversarial Node nuance audit — (1) `today_plan.js` `nkTodayCarried()` includes genuine skipped questions from before today (and legacy dateless skips) in Home's `Review` step; (2) `nkStartReviewOnly()` in `index.html` delegates to `nkReviewDuesStart({subject})` so `#fsrs` `Start review` shares `revisionQueueKind: 'due'`, paused-review conflict prompt, quiet `"Review done"` ending, and no spurious Tests/Result entry. Added regressions in `tools/test_mistake_ladder_v1.py`.
- **CI & preview (`0f4a0867`):** Engineering Gate `51327496390` **success**; Build and verify PWA `51327496273` **success** (all browser checks, packaged PWA contract, preview deploy; production promotion skipped). Preview: `https://7289210b.nk-qbank.pages.dev` (alias `https://feature-mistake-ladder-revie.nk-qbank.pages.dev`).
- **Core score & reconciliation test (`0f4a0867`):** 46/46 core invariants matched exactly under IST (`Asia/Kolkata`) across Timed Mock `+4/−1/0` + `Not studied` (`7 / 28`), skip rules, all 9 due-today surfaces (`7`), active pool (`14`), Step 1/Step 2/Cleared (`12/2/2`), 7d/30d forecasts (`9/14/14`), Home vs Insights (`5 → 6`, `60% → 67%`, `189,000 ms`, `reviews: 0 → 1`), `Revision → Mistakes` vs `Insights.unresolved` (`6`), `#fsrs` `Start review` quiet finish (`7 → 6`), lossless `'ladder' ↔ 'fsrs'` toggling, and out-of-order synced `Guess?`. Local suite: `tools/test_*.py` **98 passed, 0 failed** (`test_prepladder_qbank_bank.py` timed out at 45s locally; `test_uworld_auto.py` skipped locally for missing `numpy`), `PRODUCT_CONTRACT_OK`, `BUILD_PIPELINE_OK`.
- **Known remaining Medium/Low items (non-blocking):** `Recurring` count differs (`Review schedule` includes Step 2 `misses >= 2`, `Review insights` keeps `Ladder balance` mutually exclusive); `Repeatedly missed` keeps cleared questions; `Retry accuracy` / `Comeback rate` count `Guess?` retries as passed; hidden `dailyCap` still applies if lowered earlier in Classic FSRS; DST-only day-bucket off-by-one in `memory_insights.js` / `nkReviewForecast` (no IST impact); UWorld grouping label (`Cardiology` vs `UWorld`); `"Review done"` says `"cards"`. Nuances left as-is pending owner direction: immediate `Mistakes` drill advances ladder without waiting cooldown; guessing on a cleared question keeps lifetime `misses`; re-skipping shifts cooldown forward; out-of-order older Solid attempt advances a later skip.
- **Status:** **user-confirmed feature-branch baseline (NO production promotion, NOT merged to `main`, physical iPad/phone verification still pending)**. Global rollback pin remains V11.6 `125d68b`. Next: multi-agent debugging sweep across app modules.


## 2026-12-23 — Wave D (PR #178 verified) & Wave C (`fix/debug-wave-c-insights` in progress)

- **PR #177 status reminder:** `fix/sync-outbox-main-hardened` was squash-merged into `main` as `b8ffc03c48df4396fee03273572277b1bbbd05c6` and promoted live via `deploy-approved-main.yml` run `51270668235` (`2026-12-23T06:55:43Z`).
- **Wave D (`fix/debug-wave-d-cbt-notes` @ `db1e2c37`, PR #178 targeting `feature/mistake-ladder-review`, preview-only):**
  - Fixed all 25 Wave D bugs (7 High · 10 Medium · 8 Low) across 12 modules (`search_scopes.js`, `question_search.js`, `bank_aware_cbt_builder.js`, `exam_settings.js`, `refined_analysis.js`, `study_modules.js`, `scheduled_mocks.js`, `timed_resume_card.js`, `exam_review_flags.js`, `question_notes.js`, `question_note_media.js`, `question_highlights.js`), `index.html` (`321, 1012-1014, 1065, 1148-1153, 2054, 2091`), and 9 existing test files (`test_question_search_v1.py`, `test_scheduled_mocks_sync_v1.py`, `test_timed_resume_card_v1.py`, `test_custom_study_modules_v1.py`, `test_refined_analysis_v1.py`, `test_exam_review_flags_v1.py`, `test_question_notes_v1.py`, `test_question_note_voice_v1.py`, `test_question_highlights_v1.py`). Zero overlap with Waves A/B/C.
  - Extra parity catch: added `\u02bc` modifier letter apostrophe to `nkSearchFoldMap` in `search_scopes.js` to match `nkQuestionSearchFold`.
  - Verification: `node --check` clean on all 12 modules; `25/26` local suites passed (`verify_cbt_invariants.py` only fails locally on CI-generated `biochemistry_source_solution_map.js`); CI Engineering Gate `51347782535` **passed** (2m 26s); CI Build & verify PWA `51347772442` **passed** (32m 35s, preview deploy only, production promotion skipped). Preview: `https://9be9b798.nk-qbank.pages.dev` (alias `https://fix-debug-wave-d-cbt-notes.nk-qbank.pages.dev`), browser-verified (Home, Find a question return nav, CBT Step 3 minutes at 60s/90s, Schedule door-close rule `5 min` for 5-min test & capped `15 min` for ≥15-min tests, My notes empty state; 0 console/page errors). User spot-checked preview and confirmed working ("all of that works"). Not merged to `main`, not production-promoted, physical device checks pending.
  - Cross-wave follow-ups left to owners: Wave A optional `cross_device_sync.js` hook for `nkNotePruneOrphans()` (currently invoked at end of `nkNoteAssetsSync()`); Wave B `continue_practice_resume.js:311` (`pending.restart`), `:403` (`originRoute: s.originRoute`), `not_studied_flags.js:411-412` (`data-q-index`); D22 kept Option A (`collectionFilter==='pyq'` honored in `nkQuestionsForModuleDraft`, quick-study default `'all'`).
- **Wave C (`fix/debug-wave-c-insights`, branched off `origin/feature/mistake-ladder-review` @ `91b01a3e`, pushed — local tests green, PR/CI pending):**
  - Zero overlap with Wave A (`fix/debug-wave-a-sync-storage` @ `04c33a67`), Wave D (PR #178), or Wave B (`fix/debug-wave-b-session`).
  - Implemented all 15 Wave C bugs (3 High · 5 Medium · 7 Low) across 8 modules (`revision_session.js` untouched):
    - **C1 (High)**: `practice_submit_attempted.js:17` guards `nkSaPlan` with `!(typeof nkRevisionSessionKind==='function'&&nkRevisionSessionKind(s))`.
    - **C2 (High)**: `learning_insights.js` replaces lossy `nkLearningCollectMemo` key with exact dual 32-bit FNV-1a rolling digest (`nkLearningDigest`) over optional `nkStateVersion`, `attempts`, `fsrsRatingRevisions`, `tests`, `abandonedSessions`, `activeSession`, `fsrsReviewEligible`, `notStudied`, and bank count (keeps direct-mutation unit tests working).
    - **C3 (High)**: `memory_insights.js` filters `!(Number(a.learningRound)>1)` in both Mistake ladder and Classic FSRS `history` loops (Retry accuracy / Retention & Comeback rate).
    - **C4 (Medium)**: `revision_desk.js` adds `nkRevisionBrowseKind()` (and inline fallback inside `nkFilterRevisionBrowse` to keep `test_search_filters_v1.py` standalone extractor passing) for legacy `#wrong`/`#bookmarks` routes (`route.id===null`).
    - **C5 (Medium)**: `memory_insights.js` `nkMemoryGroups()` includes subjects whose enrolled questions have all cleared the Mistake ladder.
    - **C6 (Medium)**: `learning_insights.js` adds `testSessionId(t)` fallback matching `practice_<sid>` / `exam_<sid>` IDs on both lines 53 & 63 without editing `continue_practice_resume.js` (Wave B).
    - **C7 (Medium)**: `revision_desk.js` `nkRevisionAskPaused` counts archived `roundHistory` submissions in Round 2+.
    - **C8 (Medium)**: `qbank_coverage.js` filters questions with guarded `nkUworldEligible`, `nkFsrsAnswerable`, and `nkCountable`.
    - **C9 (Low)**: `fsrs_scheduler.js` guards `len>1&&at>=days[1].at` in `nkLadderSchedule`.
    - **C10 (Low)**: `fsrs_scheduler.js` `nkFsrsSetPreference` rejects non-numeric/empty/non-finite/non-string-or-number inputs without mutating preference or `fsrsPreferencesAt`.
    - **C11 (Low)**: `revision_desk.js` `nkSetRevisionScope` updates or removes `.nk-review-done`.
    - **C12 (Low)**: `today_plan.js` skips deleted/non-bank IDs in `nkTodayCounts` (`nkBankQuestionById` with `nkAllStudyQuestions` fallback) and fixes `.nk-today-later` singular grammar (`waits in Revision. It joins`).
    - **C13 (Low)**: `learning_insights.js` computes rolling 12-month `start` from `end` (`today+1`) minus 1 year so Mar 1 is included on leap day (`2028-02-29` → `Mar 1 2027 – Feb 29 2028`).
    - **C14 (Low)**: `learning_insights.js` `nkLearningRefresh` uses `:scope > button` and guards `buttons[focusIndex]` against injected `.nkg-seg` buttons.
    - **C15 (Low)**: `revision_desk.js` and `insights_focus.js` percent-encode single quotes (`.replace(/'/g,'%27')`), move `applySubject` (`openBank` fallback for tests) after `startSession !== false` with `BY_ID` preservation, scope `nkReviewDoneNote` by account/clock/non-terminal session, and clear `nkReviewDoneNote` via `startSession` wrapper.
  - Added regression tests in 8 existing test files (`test_memory_insights_v1.py`, `test_learning_insights_v1.py`, `test_mistake_ladder_v1.py`, `test_fsrs_audit_v1.py`, `test_qbank_coverage_v1.py`, `test_revision_session_v1.py`, `test_revision_desk_v1.py`, `test_insights_focus_v1.py`).
  - Next step for Wave C: open PR targeting `feature/mistake-ladder-review`, dispatch `build-apk.yml` (`build_apk=false`, `promote_production=false`), watch CI, browser-verify preview. Then Wave B (`fix/debug-wave-b-session`) is next (and can take B3/B6 in `practice_submit_attempted.js` once Wave C merges).

## 2026-12-23 — Wave C preview verified + Wave E (`fix/debug-wave-e-final-handoffs`) closing last 3 audit items

- **All 5 wave PRs are OPEN, mergeable, Engineering Gate green, and Build & verify PWA green (preview-only; NO `main` merge/promotion):**
  - **PR #178** (Wave D · `fix/debug-wave-d-cbt-notes` @ `db1e2c37`, D1–D25): Eng `51347782535`, Build `51347772442`, preview `https://9be9b798.nk-qbank.pages.dev` (browser + user verified).
  - **PR #179** (Wave C · `fix/debug-wave-c-insights` @ `af1ef5ed`, C1–C15): Eng `51372161224` (2m 15s), Build `51372152499` (~39m 18s), preview `https://e5813913.nk-qbank.pages.dev` (browser-verified C1/C4/C14/`#fsrs-insights`/`#fsrs` with 0 console errors + quick 1–2 min user look).
  - **PR #180** (Wave A pt 1 · `fix/debug-wave-a-sync-storage` @ `04c33a67`, A1–A6): Eng `51373401449`, Build `51344951609`.
  - **PR #181** (Wave A pt 2 · `fix/debug-wave-a-part2-sync-pwa` @ `af1b9690` → #180, A7–A14): Eng `51374633681`, Build `51374635348`.
  - **PR #182** (Wave B · `fix/debug-wave-b-session` @ `f6a87eea`, B1–B2, B4–B5, B7–B9 + handoffs C6/C15/D2/D5/D16): Eng `51375496428`, Build `51375500165`.
- **Wave E (`fix/debug-wave-e-final-handoffs`, branched off `fix/debug-wave-c-insights` @ `af1ef5ed`, targeting PR #179):**
  - Closes the final 3 deferred items across the 58-bug audit (zero overlap with #178's `index.html` hunks, #180/#181, or #182):
    - **B1 post-sync (`fsrs_scheduler.js:146-149`)**: `nkFsrsActiveAttempts` ignores `isUndo && reason==='not-studied'` records whose `sessionId` appears in `nkAbIds()` / `state.abandonedSessions`.
    - **B3 (`practice_submit_attempted.js:66`)**: `nkSaLeftOff` accepts `t.practiceContext?.completed===true` so a completed 1-question continuation supersedes an earlier partial test.
    - **B6 (`practice_submit_attempted.js:14,96` + `index.html:935`)**: excludes `nkSaFlagged(id)` from `nkSaAnswered` and `nkNsIsFlagged(id)` from `nkMarkSkippedFromSession` `last` calculation; uses `(t.allQuestionIds||t.questionIds||[]).length` in the partial result banner.
  - Added regression checks in `test_fsrs_audit_v1.py`, `test_revision_session_v1.py`, and `test_study_module_fsrs_v1.py`.
  - Next: verify local checks, push & open Wave E PR targeting `fix/debug-wave-c-insights`, run CI, then integrate #178, #179 (+ Wave E), #180 (+ #181), and #182 into `feature/mistake-ladder-review` when approved (still preview-only, NO `main` merge/promotion).

## 2026-12-24 — Integrated 58-bug stabilization merge on `feature/mistake-ladder-review` (PRs #178–#183)

- **Big-picture mission & release gate (elevated to top priority in `STATE.md`, `ROADMAP.md`, and `DEBUG_AUDIT_2026-12-23.md`):**
  - Stabilize the full NK QBank app on top of the Mistake ladder baseline (`0f4a0867`) + PR `#177` sync/storage fix (`b8ffc03c`) by fixing and integrating all **58 / 58 audited bugs** (`.project-memory/DEBUG_AUDIT_2026-12-23.md`) across 6 zero-conflict PRs (`#178`–`#183`), verify the combined preview in CI + browser + real Android/iPad devices, and **only after explicit user sign-off** decide on integrating Lane B (`feature/uworld-workspace-ui` @ `336c3421`) / Lane C (`perf/ci-speedup` @ `d139c42a`) and promoting to `main`.
  - **Strict non-promotion boundary:** **`main` remains untouched at `b8ffc03c` (PR `#177`, promoted live via `51270668235`). NO merge to `main` and NO production promotion were performed.**
- **All 6 PRs merged cleanly (`gh pr merge --merge`, 0 conflicts; `59 files changed, +1467/-256` from `0f4a0867` to `6d88fc33`, 30 files under `app/`):**
  1. **PR `#181` → `#180`**: `5d14f5bd` (`fix/debug-wave-a-part2-sync-pwa` @ `af1b9690`, A7–A14) — Eng `51374633681`, Build `51374635348`.
  2. **PR `#183` → `#179`**: `f8ae9ef7` (`fix/debug-wave-e-final-handoffs` @ `867d97be`, B1 post-sync, B3, B6) — Eng `51507640859`, Build `51507638339`, preview `https://86663511.nk-qbank.pages.dev` (browser-verified, 0 console/page errors).
  3. **PR `#180` → `feature/mistake-ladder-review`**: `424e0ef2` (`fix/debug-wave-a-sync-storage` @ `04c33a67`, A1–A6) — Eng `51373401449`, Build `51344951609`, preview `https://476187b9.nk-qbank.pages.dev` (browser-verified HTTP 200, 0 console errors across Home/Revision/`#fsrs`/`#fsrs-insights`/`#analytics`/`#more`/Practice+`Guess?` at `1280×712`, `1024×768`, `390×844`; minor notes: heatmap scrolled to Dec at `1024×768`, count-of-1 plurals `"1 reviews"`, `"1 active days"`, `"1 questions answered"`).
  4. **PR `#182` → `feature/mistake-ladder-review`**: `75a16415` (`fix/debug-wave-b-session` @ `f6a87eea`, B1–B2, B4–B5, B7–B9 + handoffs C6, C15, D2, D5, D16) — Eng `51375492508`/`51375496428`, Build `51375500165`.
  5. **PR `#179` → `feature/mistake-ladder-review`**: `ad959979` (`fix/debug-wave-c-insights` @ `af1ef5ed`, C1–C15) — Eng `51372161224`, Build `51372152499`, preview `https://e5813913.nk-qbank.pages.dev` (browser-verified + quick 1–2 min user look).
  6. **PR `#178` → `feature/mistake-ladder-review`**: `6d88fc33` (`fix/debug-wave-d-cbt-notes` @ `db1e2c37`, D1–D25) — Eng `51347782535`, Build `51347772442`, preview `https://9be9b798.nk-qbank.pages.dev` (browser-verified + user confirmed working).
- **Combined verification on `6d88fc33`:**
  - Local full suite (`tools/test_*.py` excl. `test_uworld_auto.py` requiring local `numpy`, plus `verify_product_contract.py --stage source`, `verify_build_pipeline.py`, `verify_project_memory.py`): **102 passed, 0 failed, 1 skipped**.
  - Combined `NK QBank Engineering Gate` on `6d88fc33`: **`51517031335` success** (intermediate merge runs auto-cancelled by concurrency; `Build and verify PWA` `51517031390` superseded by `5688f59f` memory commit).
- **Docs commit `5688f59f` status (checked 2026-12-24 ~05:42 UTC):** `Engineering Gate` `51517936874` **success**; `Build and verify PWA` `51517936893` **`in_progress`** (left running undisturbed).
- **Next step:** Finish final `feature/mistake-ladder-review` preview smoke check + physical-device QA (Android/iPad) before any `main` merge/promotion decision. Optional follow-ups remain `nkNotePruneOrphans()` hook in `cross_device_sync.js`, Mistake ladder polish items, Lane B `.nk-uw-fig-count` CSS fix + 142-Q LFS PDF audit, and Lane C `27e1795e` timeout cherry-pick.

## 2026-12-24 — UWorld Create Test (`feature/uworld-create-test`, branched from `5688f59f`, preview-only)

- **User goal:** USMLE/UWorld learners build mixed tests from subject pools rather than completing fixed source blocks. Requested a prominent **Create test** flow inside **My UWorld** with fair stratified sampling (e.g., `9 Q` across `5` subjects → `{2, 2, 2, 2, 1}`), live pool counts, elevated Geist-native UI (zero external CDN deps for offline WebView/PWA), and an explicit recommendation on the existing block list.
- **Architectural & UX choices (see `DECISIONS.md`):**
  - Hero `.nk-uwt-hub` + `Create test` CTA + quick-start pills (`Random 10`, `Random 20`, `Incorrect (N)`) + `Recent tests` on `#uworld`, while keeping all 21 `.nk-uworld-collection` cards clickable into source `Blocks` (with a `Create test · <Subject>` button at the top of each subject's Blocks view).
  - Dedicated `#uworld-create` Operate-mode screen in new module `app/src/main/modules/uworld_test_builder.js` (`.nk-uwt-*` prefix, zero collision with Lane B `.nk-uw-*`), zero edits to `uworld_biochemistry.js` or `bank_aware_cbt_builder.js`.
  - Algorithms: seeded `mulberry32` PRNG + Fisher-Yates shuffle, max-min fair water-filling (`balanced`, default) + Hamilton largest-remainder (`proportional`), and round-robin shuffled-round anti-clump interleaving.
  - Pool integrity: reuses `nkUworldAvailable`/`nkUworldEligible` (excludes 15 `source-blocked` Qs), `nkFsrsActiveAttempts` (excludes undone/rating-revision/abandoned), `nkNsIsFlagged` (excludes `Not studied` from standard pools; shows `Not studied` pill only when `>0`), and `state.bookmarks`.
  - Launches through `startSession(chosenIds, mode, title, 'normal')` with `originRoute: 'uworld'`, `uworldTestMeta`, `timerEnabled`/`timerMode`/`secondsPerQuestion`/`deadlineAt` (Timed `60s`/`90s`/`120s` per Q, default `90s`), or `practiceContext` (Tutor).
- **Wiring & polish edits:**
  - `app/src/main/assets/index.html`: `uworld` in `navigate()` `originRoute` fallback, `NK_TEST_ORIGINS`, `resultPage` Back label (`uworld:'My UWorld'`), `uworld-create` route render, `/* @module uworld_test_builder.js */` after `window.QB={...}`.
  - `app/src/main/modules/continue_practice_resume.js`: `'uworld'` in `savedOrigin` allowlist.
  - `app/src/main/assets/redesign/nk-redesign.js`: `'uworld-create': 'Create Test'` in `TITLES`; `.nk-uwt-dock` in iOS Safari `PINNED` redraw list.
  - `app/src/main/assets/app.css`: `/* ── nk-uworld-test-builder-v1 ── */` using pure Geist `--nkg-*` tokens (light + dark), hiding `.bottom-nav` on narrow `#uworld-create` (`max-width: 767px` or `max-height: 599px`), shifting `.nk-uwt-dock { left: 88px }` past the portrait tablet rail (`768px..919px`), hiding webkit number spinners, `z-index: 45`.
  - Pre-commit audit fixes: changed inner `<main class="nk-app-v114 nk-uwt-page">` to `<div role="region">` (no nested `<main>`), added `onblur` count sync, guarded `nkUwtLaunch` with `state.activeSession === before` (prevents overwriting an existing session when `startSession` returns `undefined` on conflict), and called `render()` after setting Timed timer overrides.
- **Verification (local only until CI runs):** `tools/test_uworld_test_builder_v1.py`, `test_uworld_biochemistry_v1.py`, `test_uworld_runtime_v1.py`, `test_bank_aware_cbt_builder_v1.py`, `test_continue_practice_resume_v1.py`, `test_question_interaction_integrity.py`, `test_session_abandon_v1.py`, `test_app_source_parity.py`, `verify_product_contract.py --stage source`, `verify_build_pipeline.py`, `node --check`, and assembled inline-JS syntax check.
- **PR `#184` CI + live preview `https://a492d958.nk-qbank.pages.dev/` (`e46d2238`, 2026-12-24):**
  - CI: Engineering Gate `51520961500`/`51521011682` **success**; Build `51520961543` **success** (~24m 20s).
  - Live browser QA (0 console errors, 0 page errors; HTTP 200 across `1280×720`, `1024×768`, `768×1024`, `390×844` light & dark): passed `#uworld` hub (`21` collections / `2,953` Q), `9 Q` / `5` subjects `[1,2,2,2,2]`, cap redistribution (`30 + 70`), Balanced vs Weighted (`[4,4,4,4,4]` vs `[1,1,3,4,11]`), `Timed`/`Tutor` pace toggles, search focus & sort, portrait tablet rail offset (`dock.left 88 >= nav.right 88`), phone `.bottom-nav` hidden, Tutor launch + reload persistence + `Recent tests` + `Incorrect (1)`, Timed `07:30` countdown, and `Biochemistry` `Blocks` (`4` rows) pre-selection (`1/21`).
  - **5 follow-up fixes applied in polish commit on PR `#184` (`53fab088`):** `.nk-uwt-page [hidden] { display: none !important; }` (fixes `Duration` row showing in Tutor mode because `display: flex` overrode `[hidden]`), `#app .nk-uwt-search input[type="search"]` border reset (eliminates double border from `app.css:3143`), `position: sticky` directly on `.nk-uwt-rail` (fixes scrolling off-screen), singular verb `"1 gets 1"` in `uworld_test_builder.js`, `refined_analysis.js` `backLabel` mapping `uworld` → `'My UWorld'`, and exact `Nm Ns total` in `examPage` subtitle when not a whole minute. (Known pre-existing UI item left out of scope: floating `CONTINUE LEARNING` card on `#topics` overlaps Block 4 at `1024×768`.)
  - **CI flake fix (`verify_scheduled_mock_ipad_browser.py`):** Build `51527618279` (A1 & A2) failed solely at `verify_scheduled_mock_ipad_browser.py:167` (`AssertionError: ('.nk-sched-makeup', None, 1180)`) — every other browser verifier passed. Root cause: `nav('tests'); nav('dashboard')` queued async `hashchange` renders so `expect(loc).to_be_visible()` matched the pre-navigation DOM while the queued `hashchange` detached `.nk-sched-makeup` right before `loc.bounding_box()`. Fixed with a `go()` helper awaiting `hashchange` completion plus a single retry in `visible_card()` (no app behavior change).

## 2026-12-25 — UWorld G1 stem-figure repair

- Branch `cursor/uworld-g1-stem-figures-2629` from `fix/uworld-qbank-concrete` (`4af28d7e`). Target PR base is `fix/uworld-qbank-concrete`. Not merged to `main`.
- Restored missing stem figures for `UWORLD_12299`, `1510`, `1511`, `15542`, `8569`, `1633`, `6643`, `15362`, `6547`, and `11805` from LFS source PDFs. Recovered the `UWORLD_12299` explanation opening from p368 OCR. Restored flattened stem tables for `UWORLD_18747` and `UWORLD_18419`. `UWORLD_18630` is text-only; `UWORLD_2105` stays blocked because the auscultation audio is absent from the PDF. Biostatistics `19806`/`1174`/`19848` already had structured stem tables.
- Microbiology unblocked `6643` and `6547`: manifest now 300 verified / 0 blocked. Before/after sheets: `docs/audits/uworld-qbank-debug-2026-12-25/g1-before-after/`.
- Reviewer bbox follow-up: `UWORLD_6547` p1288 `[190, 112, 535, 255]`; `UWORLD_1510` p6 `[236, 158, 530, 382]`; `UWORLD_1633` switched to p237 popup `[430, 108, 820, 555]`; `UWORLD_6643` p246 `[112, 172, 640, 556]`. Sheets refreshed.
- Next: G2 clipped explanation openings.

## 2026-12-25 — UWorld G2 clipped explanation openings

- Branch `cursor/uworld-g2-clipped-openings-2629` from `fix/uworld-qbank-concrete` (`6c45ec5f`), after G1 merge `d2dd065a`. Merged to `fix/uworld-qbank-concrete` as PR `#188`. Not merged to `main`.
- Restored source-PDF explanation openings for the live lowercase/clipped set and dropped diagram-label fragments that were sitting in front of the real prose. The base already removed the 8 watermark leaks and the `UWORLD_20099` prefix; this pass also dropped leftover `Fumarate` / `GMP AMP` debris. `UWORLD_21168` Choice E and educational objective were recovered from p159; Ethics is 116 verified / 0 blocked.
- Left unrepaired: `UWORLD_136` (`cGMP` legend), `UWORLD_106637` (`β-hCG`), `UWORLD_19031` (opening covered on p114), blocked `UWORLD_2001`, and empty objectives `UWORLD_1262` / `UWORLD_327` (popup fragments only). Male Reproductive `UWORLD_707` display text was restored; imported `normalized.jsonl` stayed pinned.
- Audit after repair: 2,773 questions, 2,762 verified, 11 blocked, 4 lowercase openings, 0 watermark leaks, 2 empty objectives. Report: `docs/audits/uworld-qbank-debug-2026-12-25/g2-clipped-openings-repair.md`.
- Local verification: `test_uworld_auto.py`, `test_uworld_content_hygiene.py`, `test_uworld_source_text.py`, `test_uworld_imported_collections.py`, and `verify_local.py` (131 checks). Full PDF/generated-app verification remains CI-only. Not device-verified.
- Next: remaining G2 text repairs, then G3 chrome recrops / native rerender pilot.

## 2026-12-25 — UWorld G2 leaked educational objectives

- Branch `cursor/uworld-g2-objective-leaks-2629`, rebased onto `fix/uworld-qbank-concrete` after PR `#188` merged. Merged to `fix/uworld-qbank-concrete` as PR `#189`. Not merged to `main`.
- Restored the source Educational objective for `UWORLD_8569`, `2011`, `11592`, `11605`, `483`, `472`, `15027`, and `1648`. Each stored objective had absorbed the next question vignette. Report: `docs/audits/uworld-qbank-debug-2026-12-25/g2-objective-leak-repair.md`.
- Rebase kept the PR `#188` clipped-opening rows and refreshed overlapping `source_record_sha256` / `jsonl_sha256` values.
- Local verification: `test_uworld_auto.py`, `test_uworld_content_hygiene.py`, `test_uworld_source_text.py`, `test_uworld_imported_collections.py`, and `verify_local.py` (131 checks). Full PDF/generated-app verification remains CI-only. Not device-verified.

## 2026-12-25 — UWorld G2 truncated explanation text

- Branch `cursor/uworld-g2-truncated-text-2629`, rebased onto `fix/uworld-qbank-concrete` after PR `#189` merged. Merged to `fix/uworld-qbank-concrete` as PR `#190`. Not merged to `main`.
- Restored source-visible truncated explanation and objective text for 13 records, including mid-tag `(Choice` endings, cut Choice E/D tails, and the leaked `UWORLD_1390` table footer. `UWORLD_18747` display text was completed; imported jsonl stayed pinned and the display-repair ledger hash was refreshed. `UWORLD_18803` keeps the PR `#188` opening and the `(Choice F)` tail. Report: `docs/audits/uworld-qbank-debug-2026-12-25/g2-truncated-text-repair.md`.
- Local verification: UWorld auto/hygiene/source/imported tests and `verify_local.py` (131 checks). Full PDF/generated-app verification remains CI-only. Not device-verified.
- Next: remaining narrow G2 text repairs.

## 2026-12-25 — UWorld G2 empty educational objectives

- Branch `cursor/uworld-g2-empty-objectives-2629`, rebased onto `fix/uworld-qbank-concrete` after PR `#190` merged. Merged to `fix/uworld-qbank-concrete` as PR `#191`. Not merged to `main`.
- Filled 17 empty Biochemistry display objectives from the source PDF. Left `uw2024_biochem_1486` empty because p242 shows only the heading. `UWORLD_1262` and `UWORLD_327` stay blocked and empty. `UWORLD_21168` stays on the clipped-opening repair already merged in PR `#188`. Report: `docs/audits/uworld-qbank-debug-2026-12-25/g2-empty-objective-repair.md`.
- The rebase did not overlap Biochemistry reviewed batches, so no `normalized.jsonl` or manifest hash refresh was required.
- Local verification: reviewed-document, biochemistry, and source-text tests, plus `verify_local.py` (131 checks). Full PDF/generated-app verification remains CI-only. Not device-verified.
- Next: structural G2 repairs and percent mismatches.


## 2026-12-25 — UWorld G2 structural repair

- Branch `cursor/uworld-g2-structural-repairs-2629`, rebased onto `fix/uworld-qbank-concrete` after PR `#191` merged. Merged to `fix/uworld-qbank-concrete` as PR `#192`. Not merged to `main`.
- Source-confirmed structural repairs: `UWORLD_106039` options D/E and page-visible subscripts; `UWORLD_15560` reviewed Choice E/A reconstruction; `UWORLD_15521` duplicated sentence and `REM` objective; `UWORLD_2045` `≥` glyphs and completed objective; `UWORLD_1871` dropped viewer label; `UWORLD_22331` dropped chart legend from the stem; `UWORLD_1877` dropped a leading glyph; `uw2024_biochem_12066` Choice D ending; `uw2024_biochem_21503` leaked item header and duplicated GAGs sentence.
- Rebase kept the merged G2 rows, including the `#188` opening on `UWORLD_939` and the `#191` objective on `uw2024_biochem_107111`. Overlapping `jsonl_sha256` values were refreshed from the merged jsonl bytes. Imported jsonl files stayed pinned.
- Left unchanged: `uw2024_biochem_108893` (source repeats the genotype list), blocked `UWORLD_2107` and `UWORLD_2108` (audio absent from the PDF). Report: `docs/audits/uworld-qbank-debug-2026-12-25/g2-structural-repair.md`.
- Next: percent-mismatch repairs after this structural PR. G3/G4 stay later.

## 2026-12-25 — UWorld G2 percent repair

- Branch `cursor/uworld-g2-percent-repairs-2629`, rebased onto `fix/uworld-qbank-concrete` after PR `#192` merged. Merged to `fix/uworld-qbank-concrete` as PR `#193`. Not merged to `main`.
- Source answered pages restored percents for `UWORLD_1572` (choice D 90), `UWORLD_379` (83), `UWORLD_285` (93), `UWORLD_318` (63), `UWORLD_93` (48), `UWORLD_1505` (76), and `UWORLD_171` (65).
- The rebase kept the merged G2 rows. No same-record overlap. Overlapping `jsonl_sha256` values were refreshed from the merged jsonl bytes.
- Report: `docs/audits/uworld-qbank-debug-2026-12-25/g2-percent-repair.md`.
- Next: breadcrumb footers only if source-confirmed. Null percents stay until each source page is checked. G3/G4 stay later.

## 2026-12-25 — UWorld G2 breadcrumb footer repair

- Branch `cursor/uworld-g2-breadcrumb-footers-2629`, rebased onto `fix/uworld-qbank-concrete` after PR `#193` merged. Target PR base is `fix/uworld-qbank-concrete`. Not merged to `main`.
- Removed the source Subject/System/Topic footer from 54 reviewed educational objectives. Female imported `normalized.jsonl` stayed byte-identical. `UWORLD_20932` stays blocked.
- `UWORLD_194` and `UWORLD_19577` keep the PR `#188` explanation openings and the footer removals. Their `source_record_sha256` values were recomputed from the combined jsonl rows. Overlapping manifest `jsonl_sha256` values were refreshed from the merged jsonl bytes.
- Report: `docs/audits/uworld-qbank-debug-2026-12-25/g2-breadcrumb-footer-repair.md`.
- Next: null percents only after each source page is checked. G3/G4 stay later.

## 2026-12-25 — UWorld G3 chrome recrops

- Branch `cursor/uworld-g3-chrome-recrops-2629` from `fix/uworld-qbank-concrete` at `5a3f04d1`. Target PR base is `fix/uworld-qbank-concrete`. Not merged to `main`.
- Recropped 35 explanation exhibits from the LFS source PDFs at native 144 dpi, WebP q92. Zoom/Reset/My Notebook chrome, the blue viewer footer, and the Telegram watermark are gone. The 35 exhibits stay in the bank and were not added to `excluded_ui_figures.json`.
- Reviewed figure boxes changed; `normalized.jsonl` and `source_record_sha256` stayed pinned. Null `answered_correctly_percent` values were left untouched. Modules and `app.css` were not edited.
- Report: `docs/audits/uworld-qbank-debug-2026-12-25/g3-chrome-recrop-repair.md`. Contact sheets: `docs/audits/uworld-qbank-debug-2026-12-25/g3-before-after/`.
- Opened PR `#195` targeting `fix/uworld-qbank-concrete`. Keep it unmerged.
- Combined preview build `51775578758` on `5a3f04d1` failed in the browser suite: `verify_question_note_voice_browser.py` timed out waiting for a deleted voice-note block, and `verify_device_ui_fixes_browser.py` found a leftover session-bar translate. Those failures are on the G2 SHA, outside this recrop.
- Next: wait for Engineering Gate on `#195` and Antigravity's next instruction. Null percents and G4 stay later.

## 2026-12-25 — UWorld G4 native 2× re-renders

- Branch `cursor/uworld-g4-native-rerenders-2629` from `fix/uworld-qbank-concrete` at `49a1e1c7`. Target PR base is `fix/uworld-qbank-concrete`. Not merged to `main`.
- Re-rendered 2,371 shipped Real-ESRGAN crops from the LFS source PDFs at native 144 dpi, WebP q92. `--only-upscaled` now skips the 149 hash-pinned excluded UI figures.
- Reviewed boxes, `normalized.jsonl`, and `source_record_sha256` stayed unchanged. Null percents, `UWORLD_8610`, and `UWORLD_18803` were left untouched. Modules and `app.css` were not edited.
- Report: `docs/audits/uworld-qbank-debug-2026-12-25/g4-native-rerender.md`. Contact sheets: `docs/audits/uworld-qbank-debug-2026-12-25/g4-before-after/`.
- Next: keep the G4 PR unmerged, then hand remaining preview QA and follow-ups to Antigravity. Not build-verified and not device-verified.




## 2026-12-25 — Antigravity coordination, G1–G4 integration, preview QA, and handoff to Claude Code

- **Parent-agent transfer:** Per explicit user instruction on 2026-12-25, **Claude Code** takes over as the parent agent beyond this handoff; Antigravity merged PR `#196`, recorded full state/findings here, posted handoff on PR `#186`, and now waits for Claude Code's instructions. `feature/mistake-ladder-review`, `main` (`b8ffc03c`), and production remain untouched.
- **CI hygiene & flaky-test fixes pushed directly to `fix/uworld-qbank-concrete` (PR `#186`):**
  - Diagnosed Build `51742379320` failure on `6c45ec5f` (from user log screenshots):
    1. `verify_uworld_biochemistry_browser.py` failed on `UWORLD_1737` across all 4 widths (`1194/1440/820/390`) because `CHROME` in `tools/uworld_content_hygiene.py:11` had optional prefix + `re.I`, matching plain `'UWorld'` in `.nk-uworld-explanation > header` (`"UWorld 2024 · Source reviewed"`). `nkUworldCleanProse` (`app/src/main/modules/uworld_biochemistry.js:74`) had the same bug.
    2. `verify_question_notes_browser.py:120` hit the `nk-feel.js` goo-morph ghost-menu race on `Delete` (same race `ac9bf744` already fixed for `Edit`).
  - **`24d75c3f`** fixed both regexes (plain `UWorld` allowed; corrupted prefixes, `USMLEWorld`, garbled spellings, and `UWorld, LLC` still caught/stripped), mirrored `:not(.is-ghost)` + retry + `wait_for_function` for `Delete`, and added unit tests. Verified locally (`UWORLD_CONTENT_HYGIENE_OK questions=2968`, `CHROME_EDGE_CASES_OK 18 6`, Node `test_uworld_renderer_transforms`, `BUILD_PIPELINE_OK`, `PRODUCT_CONTRACT_OK`), Eng Gate `51758838883` **success**, Build `51759293093` **success** → preview `https://c0a5e315.nk-qbank.pages.dev` (prod promotion skipped).
  - Note: `.github/workflows/build-apk.yml` auto-runs on `push` to `main`/`feature/**` only; `fix/uworld-qbank-concrete` uses manual `workflow_dispatch`.
  - **`086e97cd`** hardened two timing flakes discovered by combined Build `51775578758` on `5a3f04d1` (zero app code changed since `24d75c3f`): `tools/verify_device_ui_fixes_browser.py` (`wait_for_function` instead of `time.sleep(0.5)` for `nk-redesign.js` `120 ms + 2 rAF` scroll-nudge cleanup) and `tools/verify_question_note_media_browser.py` (`block_menu()` waits for `.nk-nb-menu:not(.is-ghost)` `dataset.open === 'true'` and running goo-morph animations before clicking; fixes both media and voice checks).
  - **`49a1e1c7`** fixed the 1 real visual bug caught in live preview QA: `app/src/main/assets/app.css` line 3490 (`.question-card .question-text :is(p, span, div) { font: 400 17px/1.62 ... !important }`) overrode line 3459 (`font-size: 0 !important`), overflowing `"Enlarge"` out of stem corner pills and enlarging `span.nk-uworld-figure-missing` from `13px` to `17px`. Added 2 high-specificity overrides after line 8007 (above `nk-visual-refinement-v1`). Playwright computed-style verified (`ok_pill_font: '0px'`, `scrollWidth: 28 / width: 28`, `bad_missing_font: '13px'`), `VISUAL_REFINEMENT_OWNER_OK`, Eng Gate `51805501238` **success**.
- **Sequential merges into `fix/uworld-qbank-concrete` (all via PR `#186` coordination thread with Grok/`cursor[bot]`, zero parallel merges, hashes & overlaps verified locally):**
  - **G1:** `#187` (`448cef70` → `d2dd065a`) — `UWORLD_12299` graph + opening prose, 9 stem figures, 2 stem tables, Microbiology `300 verified / 0 blocked`.
  - **G2 batch 1:** `#188` (`ebc92b65` → `d15c075f`, clipped openings), `#189` (`4ee928fd` → `d341d9d2`, 8 objective vignette leaks), `#190` (`4169d851` → `fdc7da5c`, truncated tails; verified `UWORLD_18803` keeps `#188` opening + `#190` `(Choice F)` tail), `#191` (`f0f2497c` → `84c61c1c`, 17 empty Biochem objectives).
  - **G2 batch 2:** `#192` (`3c382465` → `34f93edd`, structural text errors; verified `biochemistry/batch-1.json` keeps `uw2024_biochem_107111` + `uw2024_biochem_12066`), `#193` (`a3f1ccde` → `8c3a6d8c`, 7 answer-percent fixes), `#194` (`812f2a14` → `5a3f04d1`, 54 breadcrumb footers; verified `UWORLD_194` `source_record_sha256=b824d93a…` & `UWORLD_19577` `2d7e2b27…`).
  - **G3:** `#195` (`36394c9d` → `ca1774ec`, 35 recropped exhibits from `blue_footer_recrop_list.json`). All 8 contact sheets (`contact-01-05.png`–`contact-31-35.png` + `after-bottoms.png`) visually inspected **35/35 PASS** (zero toolbars/blue footers/Telegram watermarks; diagrams, labels, vessel tips, footnotes, copyright intact).
  - **G4:** `#196` (`bb633b90` → `aba2cf5c`, Eng Gate `51816942384` **success**). Replaced 2,371 shipped Real-ESRGAN crops with native 2× (144 dpi, WebP q92) rasters; `rerender.py --only-upscaled` skips 149 hash-pinned excluded UI figures. Visually inspected all 6 contact sheets (30/30 samples **PASS**; `UWORLD_1947` regained curve tint, zero GAN halos; small text naturally softer). `app.css` and `app/src/main/modules/*` untouched.
- **Combined Build & Browser QA (`086e97cd`, prior to `49a1e1c7` + G4):**
  - Eng Gate `51782255689` **success**, Build `51782247906` **success** (both previously flaky tests passed first run; preview deploy **success**, prod promotion **skipped**).
  - Full `browser` subagent QA on `https://3268628b.nk-qbank.pages.dev/` (1280×720, 1024×768, 768×1024, 390×844; Light + Dark): **0 console/page/HTTP errors**, **0 px overflow** on all 8 combos; `#uworld` (`2,956`), Microbiology (`300`, 0 blocked), `UWORLD_12299`, all 9 G1 stem figures, 2 stem tables, `UWORLD_2105` (`Reference only`, excluded from Cardio `405`), `UWORLD_459`/`390` (0 leaked exhibits), G2 checks (`18803`, `194`, `19577`, `8569`, `uw2024_biochem_107111`/`12066`, `1572` `90%`), G3 live exhibits (`11831`, `8610`, `196`, `1980`, `20767`), `#uworld-create` empty/clamp/abandon, and dark-mode contrast all **PASS** except the stem `Enlarge` pill bug (subsequently fixed in `49a1e1c7`).
  - Verification status: `086e97cd` is **build-verified + preview browser-verified**; `49a1e1c7` + G4 (`aba2cf5c`) is **Engineering-Gate verified only** (NOT yet preview-built, browser-verified, physical-device-verified, or accepted baseline).
- **Findings / Open follow-ups (not edited yet):**
  - **4 pre-existing explanation option-box screenshots NOT in `data/uworld/excluded_ui_figures.json`** (surfaced by G4 contact sheets; identical in `before` column): `UWORLD_11955` (`pathology_general_principles`, p153 `[23, 221, 460, 352]`), `UWORLD_469` (`dermatology`, p258 `[96, 157, 336, 253]`), `UWORLD_1432` (`ethics_legal_professional`, p295 `[72, 196, 584, 260]`), `UWORLD_762` (`immunology`, p554 `[88, 169, 256, 281]`). Keep `UWORLD_372` (stem serology table).
  - **4 minor non-blocking polish items:** `UWORLD_8610` prose opens with stray caption fragment `"(pleural effusion) •Transudate in pulmonary interstitial & alveolar spaces This patient has..."`; `UWORLD_18803` minor OCR spacing (`"11 0/70"`, `"fo llow-up"`, `"interferongamma"`, `"L selectin"`, `"( decreasing"`); `#uworld-create` `Enter` key does not clamp without blur; `Questions` search tab misses `"radioimmunoassay"` before Immunology lazy-loads (`Explanations` tab finds it immediately).
  - **Other open:** null `answered_correctly_percent` audit; 158 unreferenced Real-ESRGAN files remain on disk (do not ship).
  - **Note on PR `#186` comment pagination:** PR `#186` has >30 comments; always use `gh api --paginate repos/Numankhan2013/V10.1/issues/186/comments`.
  - **Active scheduled triggers:** 0 (all earlier watchers deleted).
- **Next step (awaiting Claude Code's instructions):** decide whether to exclude those 4 option-box screenshots and/or fix the 4 minor polish notes, then dispatch one combined `build-apk.yml` (`build_apk=false`, `promote_production=false`) on `fix/uworld-qbank-concrete` covering `49a1e1c7` + G4 (`aba2cf5c`) and verify the new preview (especially stem `Enlarge` pill + native 2× figures) before considering merging `#186` into `feature/mistake-ladder-review`.

## 2026-12-25 — Claude Code (parent agent): UWorld workspace UI and data audit
- Built `uworld_workspace.js` from research on real UWorld screens. A choice is now only selected; Submit records it. Other banks keep tap-to-answer. `source_visual_renderer.js` `reviewSticky` skips the workspace (it floated any "Next"/"Previous" button in CBT/review).
- UWorld browser cases now press "Submit answer"; new `test_uworld_workspace_v1.py` and `verify_uworld_workspace_browser.py`, both wired into CI.
- Local checks: `verify_local.py` 132 OK; UWorld biochemistry and workspace verifiers at 4 widths; 9 shared-session browser suites OK. Hand-reviewed UWorld figures were stand-ins (built only in CI).
- Audit of 2,968 records (text only, source PDFs not opened): no wrong key letter found; 22 questions unsafe to practise. Sent to Antigravity on PR #186.
- Reviewed and merged PR #197 by diffing every shipped record before/after and viewing all 157 figure removals; raised the verifier's unscored allowance from <30 to <=40 and Biochemistry eligible 131 -> 130 for the held questions. Merged the workspace UI on top.

## 2026-12-26 — Claude Code (parent agent): UWorld compared with its source PDFs
- CI rendered the pages; local Tesseract and sweep scripts compared every question, answer list, objective, explanation, table and picture with its own pages. Doubtful spots were read by eye.
- Batch 1 (`93fbe30c`, `65c6356d`): 938 questions repaired, missing tables restored, pictures belonging to other questions removed. Preview build run `51904622156` succeeded and was browser-checked.
- Batch 2: ledger now 1282 questions. Released the last 40 held; 21 of those hold rebuilt parts, tagged for the learner: 1262, 14743, 15021, 15419, 1596, 18620, 18927, 19031, 19422, 2001, 20586, 20932, 2096, 2105, 2107, 2108, 2109, 327, 7243, 87, biochem_1244.
- 63 lab panels that had run into the vignette are tables again; 8 of them had lost values (e.g. 1529 pressures, 19975 hormone levels, 15227 protein). 52 crops rendered by a temporary workflow (run `51913337628`, removed after use) and viewed.
- No key, option count, percentage or page list changed (compared with the pre-repair bank).
- Method limit: OCR sweeps find differences, they do not prove each sentence. Not device-verified.
- Absent from the bank though in the PDFs: 59 biostatistics; cardio 108070 1518 1652 18618 19567 20258 2055 2071 2106 2117 7646 8332; derm 17855 7649; endo 209; GI 14894 1605 391; pharm 1708 1777 852; immuno 2079; micro 111 14870 15152 15438 20848; pathology 14772 22635 22656; pulm 120 1541 1677 481 7660 7661; renal 1 2 3 7 8 8881 9.

## 2026-12-26 — Claude Code (parent agent): faster CI, same checks
- Previous full run (`51904622156`-era timings, 37 min): browser suites 14 min, UWorld crops 7.5, final page greps 5.5.
- `build-apk.yml` is now `build` -> `browser` (4 machines, 4 verifiers each) -> `deploy`. Deploy and the optional Android job wait for the build and every browser machine; the browser machines test the uploaded `V11.7-pwa` artifact that is deployed, so that upload may no longer fail silently.
- Three longest verifiers split by screen size or part; `run_browser_suite.py --shard K/N` balances by measured seconds. `test_ci_speed_contracts.py` proves every verifier runs exactly once and no split part is missing.
- 56 page greps became `verify_built_page_markers.py` (page read once, same markers). UWorld crops: each page drawn once, in parallel; a crop is reused only if PDF, page, box and bytes are unchanged. Two groups of independent source tests run four at a time.
- `AGENTS.md`: every repair updates the tests that expect the old state (owner rule).
- Result: run `51920481444` (`ba7b76dc`) passed in 22 min (37 before), 69/69 browser entries. It drew all 633 PDF crops afresh; all 5,773 pictures shared with the earlier preview have identical hashes. Run `51919381570` was cancelled: hung 10 min in checkout, superseded.
- Preview browser-checked: 7 repaired questions, 2,968 shown at 390/820/1440, no page errors. Not device-verified.
- Slowest remaining part: moving the 2.4 GB PWA artifact between jobs (29-212 s each). The older, unmerged `perf/ci-speedup` (`d139c42a`, 20 min) leaves `marrow_visuals` out of the browser machines' copy; not adopted yet.

## 2026-12-26 — Claude Code (parent agent): missing UWorld questions, testers' reports
- Imported 61 biostatistics + 46 other missed questions; bank 2,968 -> 3,075. Three of the 46 (kidney 10, endocrine 13776, GI 107787) had been wrongly rejected by the first import. 11 questions have picture choices. Recordings missing from the source (2106, 2117) are described in the stem and tagged `reconstructed`; 20848's opening words are rebuilt.
- 14 neighbours had swallowed a missing question's pages: pages returned, 11 wrong pictures (already hidden) deleted, so `excluded_ui_figures.json` is 457.
- OCR leftovers reported by Grok/Antigravity on PR #186 were swept as a class over the whole bank: 453 questions (split and glued words, hyphen spaces, CO₂/T4/FEV1, B/T cells). These are spelling rules, not page-by-page reads. No key, option count or percentage changed.
- App fixes from the reports: unsubmitted choices are no longer counted or scored as answered; a held Enter no longer rates or skips; Stay on the exit prompt no longer opens the Abandon sheet; Escape closes the calculator; one mark in timed blocks; Create Test keeps subjects across an empty pool; three-column tables fit a phone; `#insights` opens Insights; copy fixes.
- Not reproduced: bookmark clearing an unsubmitted choice (now pinned by the workspace browser check). Intended: no recall buttons on wrong or "not studied" questions; Insights compares the same days of last week. Left: Home study time counts answering only, Insights also counts reading the explanation.
- CI slim copy for the browser machines (run `51925120230`, 348cdc8d): green in 22 min 38 s, no real gain over 22 min.
- Build `51928266783` (`9a933b76`) failed in the four UWorld biochemistry browser checks: the sweep had joined 19441's lone "(Choice D)" to the paragraph above it. The label now opens its own paragraph; 1663's stray full stop is fixed; the content hygiene test rejects any such label in the whole bank. The other eight joined paragraphs were checked against their questions' meaning, six of them against the PDF text. Lesson: rerun `verify_uworld_biochemistry_browser.py` after every bank text sweep, not only the workspace check.
- Build `51931544310` (`316a7644`): first try failed only `verify_marrow_anatomy_ch07_q019_browser.py`, which read the explanation 0.12 s after answering, while the app still said "Loading explanation…". Reproduced by delaying the explanation packs; the failed job was re-run once and the build is green and deployed. Every verifier with that pattern now waits for the explanation (test-only change, made after that build).
- Preview checked in a browser: 3,075 questions; all 107 new ones open with every picture loaded; tester bugs replayed; tutor (pause, reload, resume, submit) and timed (submit, review) blocks at 390/820/1440; workspace suite at 390/820/1194/1440. Not device-verified.
- Held for the next major build (owner, 2026-12-26): top bar over a scrolled card, figure-loading flash, Minor group "4 +1", Home vs Insights study time.

## 2026-12-26 — Claude Code (parent agent): round-2 tester report, stricter text sweep (pushed, NOT built)
- Text: 619 more questions repaired through `source_repairs_v1.json` (1,692 records): split, glued and garbled words, "Band C" for "B and C", lost arrows, Greek letters, A1c, CN III, t½/Vd, B4/A2/B6/B12 options, junk before answer choices, duplicated fragments, figure captions inside stems, mismatched brackets. Only wording changed; keys, option letters, figures and pages are identical.
- 11 of those questions read "vitamin B2" for B12 because of OUR earlier cleanup (`B,2` -> `B2`), not the source. That wrong text is in preview build `51931544310` until the next build.
- `test_uworld_content_hygiene.py` now rejects these misreadings in the whole bank.
- App: a quick second Enter after submitting is ignored for 0.4 s (the reported single-press skip was not reproduced); the Abandon sheet and history count submitted answers only (a timed choice still counts at once); Create Test restores the learner's subjects and count after any pool; "1 active day", "1 answer".
- Not a bug: Shift+C strikes choice C only; Shift + the letter strikes that letter.
- Verified locally: 136 local checks, all UWorld tests, biochemistry and workspace browser suites at 390/820/1194/1440, abandon, search, interaction and Insights suites. `verify_insights_focus_browser.py` fails locally: it is not in CI and expects a "Topics to revisit" section that Insights no longer shows. Not device-verified.
- Next: owner plans the next build; it also takes the held cosmetics listed above and the study-time decision.

## 2026-12-26 — Claude Code (parent agent): round-3 report (18 items) and figure sweep (pushed, NOT built)
- Text (`source_repairs_v1.json`, now 1,838 records): bullet lists the import had flattened or dropped in about 103 questions, 21 educational objectives cut short (e.g. 7640), "SGL T2" in five questions, "aldolase 8" in 1073. Keys and option letters unchanged.
- Figures: 88 biochemistry crops redrawn: they held the exhibit window's bar or toolbar, or cut the picture (11930 had lost its left half; 757 its title). Checked by eye against the pages. CI draws them from the ledger's boxes, so locally they show stand-in art: look at them again in the next preview.
- 41 long tables captured in two halves are drawn as one figure (`nkUworldJoinHalves`); each half still enlarges on its own.
- App: figures and tables come before the other choices; no fade over a blank pane; the enlarged figure fits the screen, its label sits below the picture; Mark no longer shrinks; result Back is guarded; Home stops offering an unopened block; answer times agree; the revision forecast has 8 columns, so a review due on day 7 shows.
- Study time is answering plus reading on both Home and Insights: chosen by the agent, waiting for the owner's word.
- Not reproduced: result Back landing on Home (five scenarios tried; guarded and tested anyway). Source artefact: faint grey marks in 12299's graph.
- The 289 option-list screenshots found among the figures were already hidden by `excluded_ui_figures.json`; none reaches a learner.
- `test_uworld_content_hygiene.py` now rejects objectives that stop mid-sentence and exhibit-window frames inside a crop.
- Mishap: a scratch script reset the uncommitted `data/uworld` files; they were rebuilt from the saved ledger and compared with the previous build (38,494 texts, no difference). Lesson: commit content work before running helper scripts.

## 2026-12-26 — Claude Code (parent agent): round-3 build live and checked
- Build `51953340294` (`28c4ad6a`, preview only) green on the first try, 25 min; deployed to the branch preview.
- Checked on the live site: 3,075 questions; all 88 redrawn crops load and were viewed; UWorld biochemistry and workspace suites pass at 390/820/1194/1440 (the biochemistry one needs a browser user agent, the host answers Python's with 403); joined tables 8884, 741, 31; a day-7 review shows in the forecast. Not device-verified.
- Study time = answering plus reading: confirmed by the owner. Reading is added when the block is finished; an open block counts answering only, on Home and Insights alike (live check: 3m on both).
- Found live and fixed, NOT built: 13 redrawn crops started 3 points low and three of them (2037, 1475, 11595) shaved the title; Home said "0m" under a minute where Insights says "<1m". Both have tests.

## 2026-12-26 — Claude Code (parent agent): retest of the preview, last UWorld round (pushed, NOT built)
- The owner's retest confirmed 13 of 18 fixes. Owner rule from here: do not chase flaws too small to affect a learner; say when UWorld can be closed.
- Fixed: tab switches no longer hide or blur the arriving page (on an 8x slowed CPU a finished page stayed blank for 2 s); a tall question picture shrinks on tablets until the choices fit (12257); percentages follow the choice text; Home names the subject of a UWorld block; Insights says "Reviews done" and no longer repeats "UWorld".
- Dropped as too small: spacing in "37.6C", JPEG noise in 12299, ID formats in search, the tab lit on results opened from search, "Q1 Q1".
- Not reproduced: pictures in 1111 staying blank until scrolled to (all 11 loaded in 3 s without scrolling).

## 2026-12-26 — Claude Code (parent agent): sync audit after PR #177 (branch `claude/affectionate-noether-4p223d` only, NOT built)
- PR #177 is sound: sync records live in IndexedDB, not in the 5 MB browser storage that had filled up.
- Fixed: every pull read the whole account (every 5 minutes, on focus, on opening), which can use up a day's Firestore reads and then stop sync. Automatic pulls now read recent edits (2 h overlap, 3 days on opening); the whole account is read daily, on Sync now, on sign-in and after a restore.
- Fixed: a database connection dropped by iOS was never reopened, so later saves reached only the small mirror. It is reopened and the save retried; with no mirror the learner is told.
- Fixed: a batch with a refused record held back the uploads behind it.
- `tools/verify_cloud_sync_browser.py` covers all of it against a fake cloud (old code fails it). Known and left: two devices with the same unfinished session exchange two small records per pull.
- Build `51964494463` (66ccd67f) failed in one suite: on phones the choice text widened into the room of the crossing-out mark after answering, so lines moved. The percentage now sits in that room after the last word; the width check is back as it was. Not rebuilt yet.
- PrepLadder and Marrow sweep (40,533 questions, scripts plus 12 sampled on screen): no explanation contradicts its key. Fixed through `data/source_corrections.json`: 17 stems that pointed to a picture the source lacks, 11 repeated or garbled options, 1 empty explanation (new `explanation` field), all marked reconstructed. Left: `physiology-24-6`, whose choices were pictures; the app already disables it.

## 2026-12-26 — Claude Code (parent agent): repeated questions (branch `fix/uworld-qbank-concrete`)
- Owner noticed PrepLadder Immunity repeating its first questions at the end. Cause: merging the newer edition dropped earlier copies only on an exact match, so a respelling or a stray "A)" kept both.
- 293 repeats folded within one bank and subject (`data/question_repeats.json`). A lesson question also printed in a Previous Year section stays in both, and so do cross-subject copies and variants with another picture, table or patient. UWorld has none.
- `tools/test_question_repeats.py` requires the same answer and table; `REWORDED` lists the 19 reviewed pairs whose answer is only worded differently. A generic stem ("Match the following") is no proof of a repeat.
- Comparing copies exposed three wrong keys, fixed in `data/source_corrections.json`: `pathology-82-23` (FFP: AB), `anatomy-49-5`, `microbiology-19-7`.
- Checked locally: `verify_local.py`, UWorld at four widths, the general browser suites and `tools/verify_question_repeats_browser.py`. Local-only gaps (source PDF pages, visuals, progress-store 404s) are left to the build. `verify_insights_focus_browser.py` fails and is not part of the build; not investigated.

## 2026-12-26 — Claude Code (parent agent): retest findings on `84304d01` (branch `fix/uworld-qbank-concrete`)
- Mistake ladder: a right answer before the due day no longer skips the wait; the dock says when the check is due. Schedules are derived, so ones already skipped correct themselves.
- A right answer still waiting for its recall rating in a saved session is counted when the app opens (`nkPracticeRecoverWaiting`), once per attempt id.
- Run-on explanations: PrepLadder Microbiology had never had its layout restored. 787 runs across the banks were labelled (two Sonnet agents plus hand corrections) and cut by `tools/explanation_layout.py`; glued table cells and lines broken before a Greek letter are mended by rule in that bank.
- Key takeaway: it no longer invents "This occurs by ..." from a nearby table cell, and never shows a list opening, a source line, a list number or a note on a wrong choice. 4,347 takeaways changed; a sample was read.
- `data/source_corrections.json` can now rebuild or place a table (`tables`): the ABO/Rh table (`pathology-84-3`), herpesviruses, flukes, hepatitis B markers, prokaryote/eukaryote. `physiology-12-18` had two correct options (the report called it 12-2).
- Left: a few plus/minus rows (`microbiology-33-14`, `37-79`, `33-6`) stay as text; agent-doubted tables: `microbiology-33-7`, `35-5`, `prepladder-surgery-q848866` were read and are usable.

## 2026-12-26 — Claude Code (parent agent): second retest findings on `5e43273c` (branch `fix/uworld-qbank-concrete`)
- Marrow ED8 notes on the other options: on "not / false / except" questions some argued against true options. 543 such questions were filtered, the 214 suspicious notes read, 17 questions corrected (`ANAT_CH29_Q006`, `ANAT_CH29_Q014`, `ANAT_CH31_Q004`, `ANAT_CH18_Q002` were wrong; the rest vague). The heading on those questions is now "The other options".
- About 430 learner texts no longer talk about the import ("source-keyed", "printed key"). The review checksums in the wave, queue and cleanup files follow the new text. `test_marrow_anatomy_explanation_rollout.py` guards it.
- `physiology-9-3` (chronaxie the wrong way round) and leaked style code in two surgery explanations: `data/source_corrections.json`.
- Key takeaway: no linking word at the start, and never a sentence about an unnamed "it".

## 2026-12-26 — Claude Code (parent agent): third retest findings on `edfd3c2d` (branch `fix/uworld-qbank-concrete`)
- Marrow first-year pictures: a picture printed at the top of a page had been given to the question after it. Every picture in the three source PDFs is now mapped to the heading before it (`data/marrow/images/source_positions.json`, guarded by `test_marrow_images.py`): 148 wrong bindings removed, 425 solution and 26 question pictures added, 395 questions improved.
- "No Marrow picture until reopened": the picture files were `defer`, so one that hung held back every later one and the page's own start (that is why the "Question 1 of 20" line vanished too). They are now `async`, their lists merge in any order, the renderer waits for a late list, and files that have not run after 4 s are asked for again (`nk-picture-rescue` in `index.html`). `verify_phys_final_images_browser.py` makes the files hang and fail.
- If every try fails a "Pictures did not load. Tap to retry" button shows over the question. A leaked importer paragraph left `ANAT_CH30_Q019`. The browser core test expected the plot of Solution 6 on `PHYS_CH03_Q005`; updated.
- `ANAT_CH40_Q007`: the arrow marks the lower opening of the interosseous membrane; the takeaway said "proximal". `PHYS_CH06_Q033` wording and the `PHYSIO_CH29_Q007` crop fixed.

## 2026-12-26 — Claude Code (parent agent): partial loading found on `7bcc1c50` (branch `fix/uworld-qbank-concrete`)
- Any single script download that failed was never asked for again: without `nk-feel.js` the wordmark, tab pill and "Question X of N" are missing; without a picture list, all of a bank's pictures. `nk-file-rescue` (top of `index.html`) now fetches interface and picture files again, a failed question file reloads the page once, the worker retries a failed fetch once, and a late `nk-feel.js` redraws the page (`NKQ_UI.refresh`).
- The first version listened on `window`, which script load events never reach, so it fetched every picture file twice and warned falsely. `healthy_open` in `verify_phys_final_images_browser.py` now requires each file once; `broken_file` and `failed_question_file` break them on purpose.
- 34 Biochemistry explanations lost an importer line ("... remains preserved separately"); `ANAT_CH34_Q008` option A and `PHYSIO_CH32_Q028` reworded.

## 2026-12-26 — Claude Code (parent agent): interface round (branch `fix/uworld-qbank-concrete`)
- Owner asked for a glass bottom dock, a glass "continue" bar in Create Test and topics, and missed scheduled tests that can be moved. Blur is on the docks only, never on scrolling cards, with a plain fallback where it is unsupported or reduced. Tablets and desktop keep the side rail in the same glass.
- Topic strip in Marrow and PrepLadder: the whole strip responds, resumes at the next unanswered question and skips finished sessions.
- A missed scheduled test can be taken now, moved to another day or taken again with the same questions; it still counts as 0 in the average (owner's call). A booked test opens by itself on time.
- Lists keep their place after going back; tall pictures are capped with tap to expand; numbered statements each get a line; "Mark for review" is plain until it is on.
- Guards: `verify_glass_dock_browser.py`, `verify_study_flow_browser.py`. Left on purpose: topic line on Marrow and PrepLadder questions (it can give the answer away), one name for "study set" and "module".

## 2026-12-26 — Claude Code (parent agent): learning release promoted
- `409c6e8f` was judged ACCEPTABLE by the tester, fast-forwarded to `main` and promoted by run 52017927779 (deployed 22:49 UTC). Previous production commit, for a rollback: `b8ffc03c`.
- The deployed copy's build stamp was checked; the production address itself sits behind a login. `main.nk-qbank.pages.dev` serves an old leftover page, not production.

## 2026-12-27 — Claude Code (parent agent): first retest of the interface round on `e64591bf` (branch `fix/uworld-qbank-concrete`)
- A page sliding in carried its fixed bars along: they sat against the page box (the strip jumped on tablets) and, on a slow open, the space kept free under the list was measured mid-slide (last row hidden). `slideIn` in `nk-feel.js` now moves the content around a fixed bar; the pin animation is gone. `tapped_into` in `verify_glass_dock_browser.py` watches the bar frame by frame, also at a sixth of the speed.
- Numbered statements now really start on their own lines (`<br>`; plain line breaks collapsed). The topic strip no longer offers a finished session and names the section of a repeated title. A missed test that was moved and taken shows its score. The UWorld Start bar is glass.

## 2026-12-27 — Claude Code (parent agent): interface release promoted
- `871cd653` was judged ACCEPTABLE by the tester, fast-forwarded to `main` and promoted by run 52039570803 (deployed 02:00 UTC); the deployed copy's build stamp and the tapped-into topic lists were checked. Rollback: `409c6e8f`.
- Left for a later build: the small items and two owner decisions listed at the top of `STATE.md`.

## 2026-12-27 — Claude Code (parent agent): small interface items and the Marrow notes review (branch `fix/uworld-qbank-concrete`)
- Owner asked to fix the six small leftovers, the 67% mismatch and the wrong Marrow option notes. The topic page counted every attempt beside tiles that count the latest answer; it now uses the latest answer per question (`latestAccuracy`).
- Every takeaway, option note and explanation of the 2,686 augmented Marrow questions was read (ten packs, Sonnet readers; 100 planted mistakes, 93 caught) and each finding judged by the parent. 332 edits on 215 questions in `note_corrections_v1.json`: wrong facts, false statements in Marrow's own text, notes written before a missing list was rebuilt, and five explanations that printed a paragraph twice.
- Pictures: all 239 questions whose answer depends on a picture were checked by eye. One printed key was wrong (`ANAT_CH29_Q005`: carotid triangle is area 1, the book keys 4); two option labels swap so the keyed letter stays. The damaged fibula picture in `ANAT_CH54_Q011` is replaced by a render of the open BodyParts3D model in the same view (owner request; original kept).
- Guard: `test_explanation_source_cleanup_v1.py` checks that each correction reaches the learner and that no note predates a rebuilt question. Reading catches most, not all, mistakes.

## 2026-12-27 — Claude Code (parent agent): tables, second Marrow read, tester's small list (branch `fix/uworld-qbank-concrete`)
- Tables: the Marrow web export's merged cells (`rowspan`/`colspan`) were lost on import, so a value stood in one row and the rest looked blank. They are kept now (`spans`). 363 tables with real gaps were completed from the explanation or standard texts in `data/table_fills_v1.json`; 71 blanks are deliberate and listed there. Match-the-following tables show their own column names instead of "List I / List II".
- Second full read of the 2,686 augmented Marrow questions, shuffled, with 100 new planted mistakes (91 caught): 109 further edits on 87 questions, most of them slips in the book's own text. Judged by the parent, one by one. Where a printed key follows one book and others disagree, the note says so; keys stay.
- UWorld has its own `chapterStats` and never got the latest-answer percentage, so its topic pages would have read "0% correct" on the previous branch build; fixed with a test.
- Create Test starts with nothing ticked (checks must call `nkCbtSetBanks(true)`). `verify_insights_focus_browser.py` is not in CI and has failed since the Insights redesign.

- 2026-12-27: Preview run 52055613517 (`63743f34`) failed only `verify_glass_dock_browser.py` (320 px: "Save mock" clipped after "Start" became "Start test"); the bar's text is tighter below 360 px. Owner's answer on missed mocks: a made-up score replaces the 0 in the average (also when the paper was moved and sat later); a miss never made up stays 0; upcoming tests cannot be moved (`nkSchedReplacement`).

## 2026-12-27 — Claude Code (parent agent): tester's NOT YET on `489965a0` (branch `fix/uworld-qbank-concrete`)
- The two wrong facts (`ANAT_CH14_Q003` table, `ANAT_CH15_Q002` gut-wall strength) were Marrow's own text, not notes or fills. They slipped through because the readings never showed tables, a text fix was not carried to its table, and 23 shipped first-year questions had never been read. Narrow checks: every table against its paragraph, every "mainly/most/strongest" claim (2,909); corrections in `note_corrections_v1.json`, `table_fills_v1.json`, `explanation_rewrites_v1.json`. A new random 150 read in full: no wrong fact.
- `tools/marrow_wording.py` cleans the shown text (whole phrases in bold, bullets, no "the source says"). Rare-word scan of every shown first-year explanation: the remaining scan slips are fixed.
- 292 soft Marrow pictures replaced by the PDFs' embedded originals (`data/marrow/images/clean/`).
- Other banks, mechanical checks over 37,533 questions: 37 questions without an explanation have one, wrong option letters and "correct option ruled out" labels fixed (`mend_key_labels`, after the layouts), lost statement numbers restored. The ledger gained `lead` and `takeaway`. PrepLadder's incidental facts are only sampled: 3 slips in 65 (all subjects), 5 in 45 (first year), so expect more.
- PrepLadder's 124 earlier-edition questions explain with the original PDF page, so text edits never reached the learner. All were read; 32 pages were wrong or empty (worst: physiology-17-2 keyed hypotonicity as the vasopressin trigger) and are replaced through the ledger's new `rewrite` key, which the app labels as rewritten. Stray page footers left six stems; physiology-29-39 got its missing question back.
- UI: review/transition blank pane (transform-only, 1.5 s fallback), Pause returns to the opening page, resume opens the next unanswered question, one glass pane for strip and dock.
- Browser checks that need CI media (UWorld exhibits, PDF segments, PrepLadder visuals, note media `fitz`) cannot be judged on a local quick build.
- Preview run 52086699846 (`eee17558`) failed only `check_marrow_image_package.py`: it expected a picture bound to both question and explanation (`ANAT_CH29_Q014`) twice, after the change that shows it once. The check now allows that and nothing else.
- PrepLadder first-year full read, all 12 packs (3,542 questions; Antigravity read, parent agent ruled on every finding; 85 of 96 planted errors caught): 650 questions corrected, 14 keys changed. Packs 1-4: 212 questions, keys physiology-q859307, 33-8, 5-10, q865327, q889514, biochemistry 23-13. Packs 5-12: 438 questions, keys biochemistry-q866337, 21-12, anatomy-q865297, 29-11, 12-13, 26-11, 44-24, q860615. The planted-error rate suggests about 1 in 9 of the errors there may still stand; the rest of PrepLadder's 23,957 questions is unread.
- Preview run 52088655403 (`de747281`) failed the browser suites, and an earlier note here was wrong to call them "local quick build" failures: `eee17558` changed behaviour the checks relied on. Pause now returns to the opening page (four UWorld checks go Home themselves), the McCune-Albright picture is now 900 px wide, two PrepLadder questions got a written explanation, and the Continue strip rests on the dock. The streak-flame check waits for the first movement instead of 350 ms.
- To reproduce CI's browser suites locally, unzip the run's `browser-pwa` artifact (it has the UWorld exhibits) and run the check from a folder with `build/web` in it.
- Run 52114310135 (`1225fa50`): build and all browser suites green, deploy refused because the site had 20,136 files (Cloudflare Pages allows 20,000). `build_web_dist.py` now leaves out Marrow pictures no shipped file names (328 originals replaced by sharper copies; still in the repo) and stops at the limit. About 190 files of room remain: the next picture batch needs a real answer, such as R2.
- Run 52117518741 (`a3c428f8`) failed only on the streak flame: a real fault, not timing. The 1.5 s stall guard added to `anim()` in nk-feel.js also stopped the endless flame loop. Endless loops are now exempt, and the revision desk check looks for movement after that moment, so it fails on the old code every time.
- `fa1ea00a` released to production (run 52129514537) on the owner's yes, after the tester's NOT YET for three small text faults: BIOCHEM_CH05_Q005 option D, physiology-33-8, anatomy-29-11 (answer keys right). The automatic push run 52129517337 on the same commit failed only `verify_segment_slider_browser.py`: 9 frames painted in 1.2 s at 4x CPU slowdown, final position correct; it passed in the release run and three local runs.

## 2027-01-02 — Final release: long history, backup file, second-year packs (`claude/eager-feynman-ibjuio`)
- Saves reuse the text of unchanged answers; answers store 368 instead of 885 bytes; closed sessions older than 30 days keep only their marker; full cloud pulls are rarer with size, paged and resumable, so the free 50,000 reads a day suffice. `test_long_history_v1.py` was checked by seven deliberate breaks, all caught.
- More > Restore points saves and restores a backup file (`NKStore.exportText/importText`), covered by `verify_progress_store_browser.py`.
- Key check over all 40,533 questions: explanations almost never name another key than the stored one; the 86 questions with the most OCR debris in the data show clean text on screen.
- 142 local checks pass. Browser suites: the local failures occur on the earlier build too (missing CI-only files, one retired test).

### Moved from STATE.md on 2027-01-02 (history, wording unchanged)
- **Previous `main` (`b8ffc03c`, PR #177, 2026-12-23):** hardened IndexedDB `qbank_sync_*`, `bestSyncRaw`/`syncJournal` recovery, pre-hydration outbox merge & batched saves (live via `51270668235`) on `c5b6f431`. Open PRs: `#185` (`cursor/uworld-debug-report-2629`, report-only → `main`, do NOT merge), `#176` (`fix/android-regression-chapter-ids`). Other lanes: **Lane B** `feature/uworld-workspace-ui` @ `336c3421`, **Lane C** `perf/ci-speedup` @ `d139c42a`.
- **Released checks:** full build 1746 + Engineering Gate 1267 green on the head; `verify_local.py` 100 checks; click crawl of 41 pages and all session screens (light/dark, 390/820/1194) clean; text scan of all 13,073 rendered questions clean of visible leaks.
- **Known open items (content, not breakage):** a few rare OCR words remain in UWorld auto collections (e.g. "comfection") — extend `WORDS` in `fix_ocr_text.py`; figure labels leak into some UWorld explanation paragraphs; PrepLadder 422-entry audit backlog and 34 flattened matching tables (task #42); Biostatistics review; physical-device check of v1.0.0 on the owner's phone; stale merged branches were left in place (not deleted).
- Five auto-extracted collections registered in `tools/uworld_collections.py`: Microbiology 300 Q (298 verified), Dermatology 100, Immunology 109, Ethics, Legal & Professional 116 (115), ENT 40 = 665 Q / 662 verified. No question ID collides across the bank (`bank_records()` fails closed otherwise).
- Header IDs read from screenshots (`tools/uworld_auto/header_id.py`); flagged/unassembled questions transcribed by outside agents (`data/uworld/review/`); 11 packets stay unowned. Figures upscaled (line art only). Details: `docs/UWORLD_AUTO_PIPELINE.md`. PR #133 merged as `8b50a490` (CI green on the PR and on main); promoted by run `39237606258` (`build-apk.yml`, `promote_production=true`, `release_sha=8b50a490`) to `https://e52dc0b2.nk-qbank.pages.dev`; `verify_uworld_biochemistry_browser.py --url` passed live at 390 px (the hosted site 403s Python's default user agent: send a browser one).
