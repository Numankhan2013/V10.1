# DECISIONS.md — Durable Technical / Product Decisions

Record the decision + why. Date/branch/commit where useful.

## 1. Keep the WebView monolith; no rewrite, no second shell (standing)

Rejected the V11 clean-foundation shell (duplicate nav, excess chrome,
replacement shell, lost question-first hierarchy). No wholesale native Compose
rewrite. Evolve component-by-component only. Basis: `memory.md` §3, Run 170
lesson (transformation restored old Home; fixed by restoring exact accepted
composition).

## 2. Candidate states are distinct (standing)

Implemented ≠ build-verified ≠ device-verified ≠ accepted baseline.
Only explicit user physical-device approval promotes a baseline. CI + static
checks are never sufficient. Basis: `docs/ENGINEERING_BASELINE.md`, Run 220
(`73c0428`, run `34011265432`).

## 3. Source visuals are provenance-locked infrastructure (revised 2026-09-15)

The original PDFs stay authoritative; exact normalized stem matching,
subject-specific PDFs, stable question IDs, aspect preservation and fullscreen
zoom/pan remain protected. Native JPEG streams are copied byte-for-byte. Other
native rasters retain every source pixel on a proportional lossless PNG safety
canvas. Graphs/plots that may own PDF vector text are rendered from the complete
detected figure placement at 288 DPI, then receive a 72-pixel lossless safety
canvas without collecting surrounding question prose. Background-color tight cropping, sharpening, AI
reconstruction and claims of recovered detail are prohibited. Every generated
visual must carry source page/coordinates, hashes, dimensions, method, owner and
risk flags; automated crop-safety gates and bounded source/production sheets do
not replace manual visual review.

## 4. Subject renderer isolation (standing)

Biochemistry known-good renderer stays isolated (no global replacement).
Physiology uses source-PDF tables/diagrams/graphs; never heuristically rebuild
flattened explanations into fake tables/bullets. Anatomy changes must come from
source inspection, not heuristics.

## 5. Session / Review protection (standing)

Final question → session-review navigator (answered/unanswered + jumping +
Submit/Finish); no persistent end-of-session toast; singleton transient toasts.
Review Solutions keeps one live engine: Previous/Next fixed footer (isolated
styling), grid/navigator, jump, End Review → originating analysis, source-PDF
explanations. Generic CSS must not clip the footer; no second navigator.

## 6. Home composition and streak ownership (V11 accepted)

One cohesive Home surface (not card stacks); Today’s Focus as command area;
Home-only streak below greeting (rectangular/chiseled, Home-axis aligned,
subtle motion OK); legacy global streak injector removed
(`v102-streak-layer*` must stay absent). Canonical `currentStreak()`/state
functions reused; no duplicate persistence. Header logo removal is Home-only.

## 7. Today’s Focus: permanent Practice-20 + conditional Review-Due (2026-09-06,
   `v11.4`, `9e6abc7`)

Kept `startAllSubjectPractice()` always visible (user direction) **and**
restored `${due? startLibrary('review') : ''}` (`Review N Due`) when due>0.
Rationale: prior toggle hid Practice-20 when due>0; the “always Practice”
follow-up hid the Review action the focus title promised and broke
`test_whole_app_vision_v1.py` (runs `34034905290`/`34034904068`/`34034791899`).
Fix preserves both markers, keeps 3-button layout when no due, switches to a
4-column `:has(>button:nth-child(4))` grid only when the 4th button exists;
older WebViews degrade to wrapped layout without breakage. Verified by run
`34043059869` (`WHOLE_APP_VISION_OK`) and user device confirmation.

## 8. Deterministic pipeline + syntax last (standing)

One owner script per transform; `verify_build_pipeline.py` enforces order and
single ownership; `fix_boot_syntax.py` + `node --check` run after **all**
transforms and again on packaged `assets/index.html`; packaged APK greps +
`verify_product_contract --stage packaged` + `verify_cbt_invariants` gate
release. Lesson from WebView syntax failures (transforms after the check) and
review-footer clipping.

## 9. Accurate progress semantics (V11.2, standing)

Subject stats use `SUBJECTS.flatMap` over all records; attempt history is
`state.attempts` (`qAttempts`), not `state.answers`; Topics completion is
attempted/total (all-wrong still counts as attempted); counts use numeric-safe
formatting (no `NaN Questions/Topics`); `BY_ID` unified across subjects.
Covered by `test_study_metrics.py`, `test_whole_app_vision_v1.py`.

## 10. Custom Study Modules reuse the Practice engine (V11.5, `f13d12f`)

Modules persist in `qbank_state_v1.studyModules` (filters, frozen IDs, answers,
timing, position, lifecycle, optional result ID); IDs frozen at creation and
never rebuilt by status changes; seeded shuffle (Mixed weighted
Wrong-heavy); cap at eligible count; dedupe by canonical ID; missing IDs
skipped. Sessions are normal Practice with `studyModuleId`; every save syncs
back; finish creates normal Practice Analysis; leave saves and returns Home;
restart clears progress but preserves frozen set + global history. Owned by
`apply_custom_study_modules_v1.py` before syntax validation; tested by
`test_custom_study_modules_v1.py`. See `docs/CUSTOM_STUDY_MODULES.md`.

## 11. Harness-agnostic memory (2026-09-06, this change)

`AGENTS.md` is the universal entry; `.project-memory/` holds operational truth
(`STATE` current, `ROADMAP` future, `DECISIONS` durable, `ARCHITECTURE` +
`PRODUCT` implementation/product, `SESSION_LOG` history). Harness files are
thin pointers only; no duplicated knowledge. Repo is source of truth; fix
memory on drift. `memory.md` + `docs/` preserved as background, not forked.

## 12. Memory discovery needs thin adapters and executable checks (2026-09-07)

No filename is automatically loaded by every possible coding harness.
Keep root `AGENTS.md` canonical, add only tiny pointers for common conventions
(Claude, Gemini, Cursor, Copilot), and reject duplicated project knowledge in
those adapters. `verify_project_memory.py` protects placement and low-drift
rules in CI. Exact live HEAD must be resolved from Git rather than committed to
`STATE.md`, because the commit containing an updated hash changes that hash.

## 13. Takeaways preserve semantic ownership (V11.6, `125d68b`)

Flattened source tables may place unrelated columns in one text stream. A key
takeaway must select the relevant column/fact, preserve comparison ownership,
and fall back to the correct answer when extraction is ambiguous. Source footer
metadata is sanitized centrally before questions reach Practice, CBT, modules,
or Review. The separate V11.6 candidate audited 719 questions and identified
78 affected stems; build `34050921180` passed, pending device acceptance.

## 12. Cross-device evolution keeps one product core (2026-09-07, V11.7)

Android and PWA consume the same deterministically generated HTML/data instead
of forking a simplified web rewrite. Question/source content stays static; only
private learner state is synchronized. Firestore uses normalized entity
collections and per-device revision envelopes: immutable records union, mutable
records use timestamp/device tie-breaking and tombstones, and same-generation
module completion merges. Android moves from `file://` to an intercepted private
HTTPS asset origin with a one-time migration bridge, avoiding both data loss and
unsafe universal file access. Cloudflare Pages hosts the PWA; the oversized
Anatomy PDF uses configurable R2 while PDF.js preserves browser source rendering.

<!-- V11.7_DEPLOYMENT_HANDOFF_2026-09-07 -->
## V11.7 deployment handoff — 2026-09-07

- Active candidate: `v11.7-cross-device-pwa-sync`. Physically accepted rollback baseline remains **V11.6 Content Quality** at `125d68b`; do not call V11.7 accepted until Android migration and Android↔iPad sync pass on real devices.
- Firebase/Firestore is configured and builds now report `QBANK_RUNTIME_CONFIG_OK firebase=configured`. Exact GitHub Variables: `QBANK_FIREBASE_API_KEY`, `QBANK_FIREBASE_PROJECT_ID`, `QBANK_ANATOMY_PDF_URL`. Firestore user-scoped rules and the intentionally empty composite-index set are deployed.
- Cloudflare Pages project: `nk-qbank`. Exact GitHub Secrets: `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`. Push builds create preview deployments. Manual **Build V11.7 Android + PWA** dispatch now also promotes the same artifact to production so `nk-qbank.pages.dev` is updated deliberately.
- Anatomy source PDF uses the configured public R2 object URL because it is ~46 MiB; Biochemistry and Physiology PDFs ship inside `build/web`.
- Physical iPad testing found and fixed two browser runtime bugs: `278b6c5` fixed the blank-screen sync bootstrap (`nkAuth` initialization timing); `7b047e5` fixed PDF.js canvas creation by avoiding a local `document` name that shadowed the DOM document.
- Latest hashed preview opens successfully on iPad. Before the production-promotion workflow change, the root `nk-qbank.pages.dev` still served the older blank production deployment. Source-PDF rendering, Anatomy/R2 CORS, final production URL, Android in-place upgrade, and full two-way sync still require physical verification.
- Next: wait for CI on the current branch → manually dispatch **Build V11.7 Android + PWA** once → verify `https://nk-qbank.pages.dev` → add final Pages hostname to Firebase Authentication authorized domains → ensure R2 CORS allows the exact Pages origin and Range GETs → install V11.7 APK over V11.6 without uninstalling → verify old local data → same-account Android/iPad sync, offline/reconnect, force-close/reopen, sign-out/in tests.



## 14. FSRS v6 schedules are derived from immutable attempts (2026-09-07)

Use pinned, offline `ts-fsrs` 5.4.2 (MIT), which implements FSRS v6, rather
than maintaining a custom interval ladder. Attempts are the synchronization and
replay truth; reviews are schema-v2 derived card caches. Disable fuzz for
Android/PWA determinism, preserve legacy due dates until each card's first new
rating, and apply preference changes only to future ratings. Default retention is
90%, maximum interval 365 days, and incorrect recall uses one 10-minute step.
Anki export and on-device parameter optimization remain separate future work.


## 15. Question-bank source is a data dimension, not a second product engine (2026-09-08)

Marrow and PrepLadder must share the existing subject/topic/session/review
architecture. A subject may expose multiple bank/source records, selected before
Topics. Bank-specific content/rendering may differ, but Practice, CBT, Review,
Custom Study Modules, FSRS, persistence, sync, bookmarks, wrong/due queues,
analytics, and navigation must not fork.

Marrow uses stable namespaced IDs and native structured explanations. PrepLadder
retains its existing source-PDF renderer. Marrow wording is source-owned:
readability work may change typography, semantic bolding, spacing, lists and
tables, but must not paraphrase or silently rewrite the explanation text.

The Anatomy pilot's single `MARROW_RECORD` is explicitly temporary. Scaling to
Physiology/Biochemistry requires a subject-indexed/general bank registry, not
copy-pasted special cases. Large imported bundles use deterministic sharding +
hash manifests, and every new bank expansion stays preview-only until browser
gates and user physical verification pass.

Rationale and executable procedure: `docs/MARROW_BANK_INTEGRATION.md`.


## 16. Topics use journey-state UI plus explicit major-section taxonomy (2026-09-08)

The accepted Topics-page direction is a mobile syllabus journey: numbered
left-side milestones connected by a soft path, with aligned topic cards. State is
communicated deliberately and minimally. Completed topics use a green-tinted
milestone plus right-side green check; paused/in-progress topics use a blue-tinted
milestone plus right-side blue pause; unattempted topics use a subtle
purple/lavender milestone treatment **and no right-side hollow-circle/placeholder
icon**.

The useful controls are All / In Progress / Completed / Not Started, search,
index/list access, and a bottom Continue Learning resume tray. Free/locked/star
commerce metadata is excluded from this professional QBank surface.

Topics are not a permanently flat list. The UI/data presentation must support a
major-section parent above child topics (Anatomy examples: General Embryology,
Histology). Because the present dataset does not expose a complete authoritative
parent mapping, classification may be derived from existing topic labels and
inspection of representative question/source content. The result must live in
one centralized, reviewable mapping; it must not rewrite source question content
or create duplicate question engines. Ambiguous assignments should remain
explicitly reviewable rather than being silently guessed.

Rationale: the user wants the topic list to communicate syllabus structure and
study progression at a glance while preserving the current QBank architecture
and avoiding decorative or paywall noise.

## 2026-09-08 — User rejection and corrective handoff

Do not equate passing CI or screenshot capture with reference fidelity or physical acceptance. The user rejected 6ba7ebe. Require visual comparison and initial-viewport dock checks, a dedicated settings destination, and same-question PDF legibility checks before claiming completion.


## 17. Marrow expansion is content-first and enhancement is layered (2026-09-08)

Decision: when verified Marrow JSON/JSONL is supplied, integrate the complete
source-faithful content into the shared bank registry first. Do not block data
existence on explanation redesign, figure binaries, or generated distractor work.

The stored source transcription is the authoritative layer. Presentation and
generated augmentation stay separate and auditable. The already approved
62-question Anatomy + 80-question Physiology enhancement may remain active as a
subset while newly ingested questions use the native structured source renderer.

Why:
- the user explicitly asked to make the questions exist and work first, then
  improve explanations later;
- keeping ingestion and enhancement separate prevents a broad presentation pass
  from silently changing medical source content;
- one shared registry preserves Practice/CBT/Review/FSRS/sync/modules/analytics
  behavior and avoids a subject-specific fork.

Durable implementation rules:
- manifests + compressed/raw SHA-256 + count/shape/linkage checks fail closed;
- globally namespaced IDs are mandatory;
- accepted pilot IDs must remain subsets of expanded records;
- transport/staging mechanisms are not runtime dependencies;
- browser tests must evolve with intentional bank-matrix changes.

Lesson from run 402: the product correctly added a Marrow Biochemistry bank, but
the browser regression still asserted “Biochemistry is PrepLadder-only.” A
regression test can become stale when a deliberate requirement changes; update
the assertion to the new public contract rather than treating the intended new
bank as a product failure.

Lesson from navigation wiring: the pilot-era topic-section shortcut grouped every
non-Physiology Marrow topic under General Embryology. Full cross-subject data
requires subject-aware taxonomy; presentation classification must not rewrite
question content.


## 18. Topic indexes are an explicit source taxonomy, not a runtime heuristic (2026-09-08)

The user physically approved the recovered journey UI but rejected the
medical/source accuracy of the major-section grouping. Therefore the next Topics
change must preserve the existing journey/glow/fixed-tray design and replace
grouping with one centralized, explicit, reviewable subject+topic mapping.

Required category order and current chapter guidance are canonicalized in
`docs/MARROW_TOPIC_INDEX_TAXONOMY.md`. Ambiguous cross-system topics are review
items; do not silently guess. PYQ topics stay at the end of their parent index.

## 19. Recovered Topics/FSRS live on the Marrow feature line until deliberate consolidation (2026-09-08)

The user confirmed the good Topics and FSRS customization implementations on the
Marrow feature PWA. Their absence from the older production/main PWA is explained
by branch/deployment separation: Git `main` is stale, the full recovery lives on
`feature/marrow-bank-pilot`, and run 405 skipped production promotion.

Future consolidation must carry forward the exact working feature implementation
rather than recreating it. Detailed handoff:
`docs/TOPICS_FSRS_FEATURE_HANDOFF.md`.

## 20. Explanation fine-tuning is a separate immutable-source augmentation phase (2026-09-08)

Question ingestion success does not mean learner-facing explanation quality is
finished. Raw ED8 transcription remains immutable; OCR cleanup, Key Takeaway,
selective emphasis, structured display and distractor rationales live in a
separate auditable layer. Use the approved 142-question grammar as reference and
follow `docs/MARROW_EXPLANATION_FINE_TUNING.md`.

## 21. Consolidate before further Marrow expansion (2026-09-08)

Use the tested Marrow feature line as the foundation for a restored authoritative
`main`, then continue question ingestion through the same subject-indexed bank
registry. Waiting for every future chapter would extend branch drift without
reducing architectural risk. Audit and preserve stale-main history, but resolve
conflicts in favor of the tested V11 feature implementation.

The first unified production candidate includes the explicit Topics taxonomy.
Production promotion is a separate release action requiring `main`, an explicit
boolean request, and an exact full commit SHA. V11.6 `125d68b` remains the
accepted rollback baseline until a later candidate is physically accepted.

## 22. Continue Practice resumes explicit shared session state (2026-09-12)

Regular topic Practice uses the existing synced activeSession and completed-test
history, augmented with explicit lifecycle, original ordered question IDs and stable
subject/bank/topic context. Pause retains the session and Submit completes it;
resume restores the full original ordered question list and saved position with
answered progress intact. A genuinely complete topic routes Continue Practice
to the immediately next canonical topic. Wrong/Bookmarks, FSRS, Review, CBT and
Custom Study Modules are not reclassified as ordinary continuation sessions.

The legacy v102-practice-layer mutation observer is removed because hiding every
Practice button labelled Submit contradicts the approved two-control contract.
Generated viewport regressions, not static marker checks alone, own reachability and
footer-collision protection. Production promotion remains a separate explicit act.

## 23. FSRS eligibility follows session lifecycle; presentation normalization is shared (2026-09-14)

Every answered attempt, correct or incorrect, is eligible for FSRS. Pause first
commits any pending answered rating but creates no history for untouched questions.
Explicit final Practice/CBT submission marks every remaining unanswered ID from
that session as skipped. This boundary preserves resumability while ensuring a
completed session has a complete scheduling record.

Question-presentation repair is runtime-derived from immutable source records and
shared by Practice, CBT, and Review. A coherent A–D/A–E run owns the answer choices;
numbered/lettered extraction fragments become semantic matching/list support, never
buttons. If a usable choice contract or correct index cannot be established, the
question fails closed instead of recording a potentially false answer.

## 24. Durable learner state and normal Practice sync are separate concerns (2026-09-22)

`activeSession` remains the compatible live UI surface, but normal Practice also
owns one versioned checkpoint with immutable membership, explicit lifecycle, and
per-question revision metadata. Special sessions may suspend that checkpoint but
must not become Home's Continue Practice. Terminal checkpoint states outrank stale
active copies.

All learner-state writes use one success-reporting, revisioned transaction with a
pending journal and last-known-good recovery copy. Destructive transitions may
navigate or clear live state only after this transaction succeeds. Normal Practice
sync uses its checkpoint rather than the transient `sessions/active` entity:
same-session progress merges per question, membership mismatches fail closed, and
different unfinished sessions surface a conflict. Full rationale and defect
coverage: `docs/CORE_RELIABILITY_DEFECT_LEDGER_2026-09-22.md`.

## 25. Multiple paused Practice chapters share one active session (2026-09-23)

Normal Practice keeps one live `activeSession` but may retain several paused
checkpoints in `normalPracticeCheckpoints`, with the legacy
`normalPracticeCheckpoint` kept as the latest-alias for migration, persistence,
and cloud compatibility. Starting another chapter auto-pauses the live chapter
instead of forcing Resume-or-Discard; Home Continue resumes directly for a single
saved chapter and opens an explicit Paused Practice chooser for several.
Discard and resume are per session ID; a discard call without an ID must not
guess when several sessions exist. CBT exclusivity, Review read-only behavior,
FSRS pause/submit boundaries, and membership-mismatch fail-closed sync are
unchanged. Different unfinished chapters on different devices merge by session ID
rather than conflicting.

Already paused checkpoints are immutable during unrelated session starts,
resumes, and pagehide saves. Terminal checkpoints remain available as sync
tombstones so an older remote paused copy cannot reopen completed work. When
the legacy single-checkpoint alias and collection contain the same ID, the
newer revision wins during normalization.

## 26. QBank coverage is answer-based and source-exact (2026-09-26)

The Insights tracker derives each topic from `[subject, bank, topicId]` in the
shared bank registry and counts unique questions with an active answer history.
Latest incorrect answers are a separate revision signal; they do not block
topic completion or imply a mastery score. One bank's topics appear at a time,
and the tracker replaces the old active-bank chapter list in Insights. This
offers a readable study map without a new Home action, duplicate topic list,
or second progress persistence model.

## 2026-09-30 — Promote approved tweaks without disturbing active integration

The user wants tweaks they explicitly confirm work promoted to main after
verification rather than left only on feature branches. Recover only approved
runtime deltas onto current main in an isolated checkout; validate their
combined product with Engineering and the full browser/PWA/APK/Android checks.
Preserve active integration branches and their workflows. Do not bundle an
unapproved candidate because it shares donor history. In this session the user
approved account reset/switching, search, Practice correction, and Home/result
refinements but explicitly excluded tap/haptic feedback. Main promotion and
production deployment remain separate actions.

## 2026-10-02 — Recover latency with selective haptics

The user now authorizes excluded latency work and native-feel polish. Preserve
the design and transactional study invariants. Visual feedback starts at
pointer-down; outcomes/haptics follow successful saves. Ordinary navigation is
silent; unsupported platforms retain visual feedback. Full CI precedes release.

## UWorld source reference and interaction placement — 2026-10-03

Refine the132-question Biochemistry pilot before scaling. Keep collections apart
from traditional subjects; adapt source content through pinned typed display
documents rather than rewriting canonical imports or forking study engines.
Preserve UWorld's original explanation order and source choice discussions;
educational objectives remain after explanations to avoid answer hints.
Option-selection percentages belong beside each option, revealed immediately
with answered feedback and withheld during CBT. No disclosure is needed.
Practice mistakes represents unresolved ordinary misses; scheduled-review lapses
remain the responsibility of FSRS and never create or resurrect that queue.

## Web-first builds, optional APK packaging (2026-10-04)

The user uses browser previews and explicitly defers APK work. The shared full workflow now verifies/packages/deploys a PWA on pushes and default manual runs. Only manual `build_apk=true` enables Gradle, APK package checks, Android artifact upload and emulator interaction. PWA manifests hash all shipped files without requiring an APK. Preserve existing APKs and the on-demand build path; optimize Android size when requested. Web build verification does not claim Android/device acceptance. This user instruction supersedes earlier mandatory-APK milestone wording in the engineering baseline.

## Reviewed prose owns learner-facing UWorld text (2026-10-04)

Raw imports remain immutable archives but do not ship as alternate explanations or search fallbacks. Source-locked reviewed documents own runtime prose, options, typed tables and visuals. Reject observed screenshot chrome and long repeated paragraph runs before generation; fixes must remain explicit PDF/record-pinned display overlays. A partial next collection is labeled by its actual original question range; importing its entire unreviewed source is prohibited.

## FSRS availability, ordering and fuzz follow Anki (2026-10-08)

Supersedes the fuzz part of decision 14. ts-fsrs 5.4.2 seeds fuzz from the
review time, repetition count and difficulty×stability, so replay from
immutable attempts stays identical on every device; fuzz is therefore enabled
to spread review load. Review cards are due for their whole local calendar
day; learning/relearning steps have a 20-minute learn-ahead. The queue serves
learning steps, then reviews by lowest retrievability, then never-answered
submitted-as-skipped questions, so skips never crowd out real reviews.
Questions that accept no answer are excluded from FSRS, Unseen and
Continue Practice remaining work. Not adopted (contract or sync impact):
in-session re-queue of lapses (membership-hash checkpoints), Again for
correct answers (rating revisions are limited to Hard/Good/Easy across sync),
and a separate new-card limit (FSRS stays review-only).

## Skip rule: only questions before the last answered one enter FSRS (2026-10-08)

Supersedes decision 23's "final submission adds every remaining unanswered
question as skipped". One shared function (`nkMarkSkippedFromSession`) now
applies to Practice Submit, timed-test Submit, Finish of a revision pass and
Finish of a study module: a question counts as skipped, and enters FSRS, only
if it comes before the last answered question in the session. Questions after
it were never reached and stay unseen, a session with no answers marks
nothing, and questions that already have history are left alone. Pause and
Save & exit never mark anything. Reason: finishing a long session early (or
abandoning a module) must not flood FSRS with questions never looked at, while
a question deliberately passed over mid-session is a real weak spot.

Amendment (same day): dwell time. A question you worked on but could not
answer, typically the last few questions of a module you completed, would
otherwise be dropped because it follows the last answered question. The skip
rule therefore also counts an unanswered question as skipped when its recorded
per-question time is at least 15 seconds (`ENGAGED_MS` in
`nkMarkSkippedFromSession`). Time is already recorded for every visited
question and persists across pause/resume, so no new UI is needed; a quick
glance (under 15 s) does not count. Skipped questions use one colour, amber
(`--nkg-amber`), in Test analysis and Insights.


## 2026-10-09 · UWorld imports are extracted deterministically

New UWorld collections are produced by `tools/uworld_auto/` (alignment of scrolled screenshots, OCR-leak removal inside detected tables/pictures, three-signal answer key, automatic QA) instead of per-question model review. Only flagged questions need review (`review_packet.py`, `reviewed/fixes.json`); they ship `source-blocked` until fixed. Crops are committed per collection so CI does not download multi-GB PDFs. See `docs/UWORLD_AUTO_PIPELINE.md`.
## Note images import instead of in-app ink (2026-10-10)

The user writes handwriting in GoodNotes and wants it attached to a question
note together with text, images and selected PDF pages, at most about ten
pages, with no lag. Importing beats an in-app ink engine: GoodNotes already
handles writing, and an in-browser Pencil pipeline would be weeks of iPad
latency work. PDF pages are rasterized at 3,200 px on the long edge so small
handwriting stays legible; exports that already fit keep their original bytes.
Image bytes never enter the localStorage study state or the envelope outbox,
and never join the five-minute full pull: they live in IndexedDB and move
once per device as chunked `noteAssets` documents. Ordered parts sync as a
separate `noteBlocks` kind so older clients keep reading plain `notes` text
without echoing changes that would erase images.

## Marrow emphasis conversion lives at the richText boundary (2026-10-15)

The Microbiology Marrow shard is the only source whose explanation text carries
Markdown emphasis. Conversion stays in one place — `richText` in
`app/src/main/assets/index.html` — so every Marrow surface (ordered blocks,
tables, headings, legacy text) and PrepLadder source explanations share it. The
gold ED8 renderer keeps its own reviewed emphasis anchors.

Pairing is flanking-aware rather than a regex swap: a `*` opens emphasis only at
a word boundary and never directly before a digit, so `900 mg * 100 ml` and
`15 g/dL *1.34 mL` stay literal, and HLA/CYP allele text is untouched. Runs of
`***` toggle bold+italics together because the source uses them for a bold span
that ends or starts in italics. A derived Key takeaway sentence is cut out of a
longer span, so an unmatched opener/closer is dropped instead of shown; stars
that sit where no marker could sit (word-glued, math) are always kept. OCR star
junk in other banks' raw text disappears as a side effect — the only behavior
change outside Microbiology per the blast-radius scan.

## Press acknowledgment is an ink layer on the polish class (2026-10-18)

Press feedback must tell the user which control they touched without moving
anything. The layer is `box-shadow: inset 0 0 0 9999px color-mix(in srgb,
currentcolor 5%, transparent)` — the control's own ink at the builder-toggle
tone — because it inherits the control's shape for free, layers over gradients
and media, and lightens inverse surfaces exactly like Material's on-color
state layer while staying movement-free (shadcn #8960's brightness remedy,
without the rejected scale). It keys on the polished `.nk-pressed` class,
never raw `:active`, because real-touch Chromium keeps `:active` sticky and
would leave controls shaded; the JS lifecycle (down, 9px slop cancel,
pointercancel, blur) marks presses precisely for touch and mouse. A completed
tap melts the layer in 180ms (`.nk-pressed-out`) so the acknowledgment
survives the action that follows; scroll intents clear it instantly; reduced
motion keeps the instant exit. Overlay backdrops and sheets are surfaces, not
controls, and never dip. Geist rules use `!important` transitions and shadow
resets with ID specificity, so every layer rule needs the double
`:is(body,#nkg-root)` boost `(2,3,2)`, and the reduced-motion suppressor must
match it.

## Async buttons report their result in place (2026-10-24)

Buttons that start network work (cloud sync, sign-in, create account) use
`nkButtonState(button, 'loading'|'success'|'error'|'idle', label)` in
`interaction_polish.js`, adapted from beUI's StatefulButton (MIT). The button
locks its width, shows a spinner while busy (`disabled`, `aria-busy`), then
draws a check or cross with the result label and returns to idle after
1.8s. This replaces the separate "Progress is up to date" toast: the answer
appears where the user tapped. beUI's spring press scale was not adopted
because press feedback must not move the control (see the press-acknowledgment
decision above). `cross_device_sync.js` calls it through `nkSyncButton`, which
falls back to plain `disabled` when the polish module is absent, as it is in
the module's isolated test. Reduced motion drops the spin and blur and keeps
the static state.

## Buttons spring on press (2026-10-24, supersedes the no-movement rule for buttons)

The owner reviewed beUI's buttons and approved the press shrink. `button` and
`[role="button"]` settle to `scale: .97` while `.nk-pressed` (120ms ease-out)
and spring back on release through `.nk-pressed-out` (300ms
`cubic-bezier(.34,1.56,.64,1)`, peaking near 1.003); the class now lives 320ms
so the spring finishes. The ink layer stays. It uses the individual `scale`
property, never `transform`, so controls positioned with `transform` keep their
place. Links, clickable cards without a button role, answer options and
overlay backdrops still never move. Reduced motion sets `scale: none`.

## Printed stem tables are data for structured PrepLadder banks (2026-10-24)

The source-fingerprinted matching overrides in `question_presentation.js`
(see `MATCHING_TABLE_ARCHITECTURE_HANDOFF_2026-09-14.md`) never reach the
structured PrepLadder banks: `nkQuestionPageBank(q)` is false for
`explanationFormat === 'structured'`, which renders `stemTables` from the
shard instead. Matching and list questions whose table was lost in extraction
are therefore fixed in `data/Prepladder/<bank>/stem_tables.json`, copied by
hand from the printed question and applied at shard build by
`tools/prepladder_stem_tables.py`. A printed table may replace an extracted one
only when the extracted one has no rows (its lists landed in the headers);
any table with rows still fails the build. 2026-10-24 adds 21 entries across
anatomy (new file), biochemistry, microbiology, pathology, pharmacology and
physiology. Questions whose options are self-contained or image-owned, and
ordinary uses of "match" (HLA matching, injuries during a match), stay as
plain MCQs.

## Anatomy ships with PDF explanations; unrestructured questions are held back (2026-10-24)

**Superseded (2026-10-24):** after reviewing the preview the owner chose to ship Anatomy with its text explanations, and all 55 restructure batches were then imported (PR #145).

Until every Anatomy restructure batch (`anatomy-001…055`) is imported and
checked, a push to `main` shows Anatomy explanations as the PDF pages, and the
text explanations stay unpublished as the agents' restructuring input.
Questions with no matching old PDF explanation (new in the 2025 edition, or
whose explanation changed from the old QBank) are held back from learners until
their batch is restructured, not shipped with unstructured text or with no
explanation. Exact counts must be measured when this is implemented. The
owner decided this; do not ship unstructured Anatomy text without asking.

## 2026-11-12 — "Not studied" flags: exclusion by refusal, lifecycle by session start

Flagged questions are kept out of learning data at the write points (attempt
recording, skip marking, the just-saved result) instead of filtering every
reader, so Insights, coverage, CBT analysis and FSRS need no changes and cannot
drift. A flag clears on answering only when it predates the session; a flag set
during the session keeps that answer out (Practice withdraws already-recorded
attempts with FSRS undo events, which already sync). Results are sanitized once
at creation (`notStudiedIds` marker) and never rewritten later.

## Current look accepted for refinement; DESIGN.md follows it (2026-12-26)

The owner likes the black-and-white Geist look on `main` and wants it refined,
not redesigned. They declined a bold question line. `DESIGN.md` had still described
the violet, warm-paper direction of 2026-10-03, which the Geist layer replaced
from 2026-10-08, so design agents were told to preserve colours the app no longer
shows. `DESIGN.md` now records the rendered look, and the `--nkg-*` tokens in
`app.css` are the source of truth for values. Dated design docs stay as history.

## 2026-12-23 — UWorld-only workspace scoping, excluded UI-chrome ledger, and static Lab Values removal

- UWorld workspace overhaul is strictly isolated to `bank === 'UWorld'` via `html.nk-uw-active` (keeping `nk-uworld-workspace-v1` before `nk-visual-refinement-v1`, using higher specificity against Geist rules, and never modifying PrepLadder or Marrow). A guarded `MutationObserver` on `#app` keeps chrome intact across closure-local `nkInteractionRender()` swaps without touching `question_interaction.js`.
- Leaked UWorld UI-chrome screenshots (`[Submit]` buttons, result banners, plain radio-option boxes) are excluded via the SHA-256-pinned ledger `data/uworld/excluded_ui_figures.json` inside `AutoCollection.reviewed_documents()`, preserving immutable `normalized.jsonl`, `manifest.json` pins, and raw WebP assets on disk.
- The generic static `Lab Values` drawer was removed from the UWorld toolbar because USMLE normal-reference-range tables were mistaken for patient-specific question labs; question-provided labs remain directly in the stem.
- Auto-extracted UWorld explanations reorder uncaptioned leading figure runs after main prose (and before `Understanding the other choices`) at render time and in `tools/uworld_auto/extract.py`, while reviewed captioned/mid-prose figures stay inline.
- `Install WebKit for the iPad verifiers` carries `timeout-minutes: 5` (with existing `continue-on-error: true`) so stalled apt mirrors fall back cleanly to Chromium instead of hanging CI shards.

## 2026-12-23 — Default review mode: 3-step Mistake/Guess/Skip Ladder (`feature/mistake-ladder-review` @ `0f4a0867`, branch baseline, no promotion)

- Replaced QBank FSRS bloat as the default review mode (`reviewMode: 'ladder'`) because solid correct answers flooded daily reviews alongside external Anki use. Classic FSRS remains selectable (`reviewMode: 'fsrs'`) with `state.reviews` still kept up to date on every attempt/revision for lossless toggling.
- **Rules:** solid correct answers never enter review; wrong answers, correct answers toggled `Guess?` (`rating: 2 ↔ 3`, reusing `fsrsRatingRevisions` with zero sync-schema change), and genuine skips (before last answered OR `>= 15s` dwell) enter Step 1 (`ladderStep1Days`, default `7`, bounds `3–14`); one solid retry → Step 2 (`ladderStep2Days`, default `28`, bounds `14–60`); second solid retry → Cleared; wrong/guess on Step 1/2 drops back to Step 1 (`misses++`, `recurring = active && misses >= 2`, sorted first when ready). Tail unattempted stays out.
- **UI & consistency:** internal keys/routes (`#fsrs`, `#fsrs-insights`, `#review-dues`, `state.reviews`, `state.fsrsPreferences`, `source: 'fsrs-review'`) stay unchanged. `#fsrs` renders `Review schedule` (30-day interactive bar chart, neutral Geist palette with subtle amber `Guess`/`Recurring` and muted green `Step 2`/`Cleared`); Home `Today's Plan` hides `Fix mistakes` in ladder mode and includes due skipped questions from before today (`nkTodayCarried`); `#fsrs` top `Start review` delegates to `nkReviewDuesStart({subject})` so every due-review entry shares `revisionQueueKind: 'due'` and quiet `"Review done"` finish. No `"Fix list: 28 · Warmup 10"` banners or tutorial tips.
- User confirmed `0f4a0867` as the **feature-branch baseline only** (no production promotion, not merged to `main`, physical device checks still pending). V11.6 `125d68b` remains the global rollback pin.

## 2026-12-24 — UWorld Create Test: subject-pooled mixed tests, fair water-filling, and preserved Blocks (`feature/uworld-create-test`)

- **Problem:** UWorld source blocks are mixed sets, not conceptual topics, so forcing learners block-by-block mismatched USMLE/UWorld workflows; the existing `#test-builder` still treated blocks as selectable chapters.
- **Hero Create Test + preserved Blocks:** `#uworld` now leads with a Geist-native pool hub (unused/total meter, Correct/Incorrect/Marked/Accuracy, primary `Create test` CTA, quick-start pills, `Recent tests`), while keeping all 21 `.nk-uworld-collection` cards clickable into their original `Block 1..N` rows (with a `Create test · <Subject>` pre-selected action on each subject's Blocks header). Keeps resumable block progress intact and preserves every existing UWorld browser verifier contract without forking `uworld_biochemistry.js` or `bank_aware_cbt_builder.js`.
- **Fair stratified mixing:** default `balanced` mode uses max-min fair water-filling (`|alloc[i] - alloc[j]| <= 1` for uncapped subjects, e.g. `9 Q` across `5` subjects → `{2, 2, 2, 2, 1}`, redistributing surplus when small subjects cap out); optional `proportional` mode uses Hamilton largest-remainder weighting. Selected buckets are interleaved round-robin in shuffled rounds with round-boundary swaps to avoid adjacent same-subject clumps.
- **Isolation & zero engine fork:** implemented in `app/src/main/modules/uworld_test_builder.js` with `.nk-uwt-*` CSS tokens (`--nkg-*` only, zero external runtime/CDN deps, zero collision with Lane B `.nk-uw-*`), reusing `nkUworldAvailable`/`nkUworldEligible`, `nkFsrsActiveAttempts`, `nkNsIsFlagged`, `state.bookmarks`, and delegating launches to `startSession(chosenIds, sessionMode, title, 'normal')` guarded by `state.activeSession !== before`.


