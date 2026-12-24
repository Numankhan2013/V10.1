# Multi-Agent Debug Audit & Parallel Fix Ledger — 2026-12-23

> Base branch: `feature/mistake-ladder-review` (product baseline **`0f4a0867`**, **all 6 PRs `#178`–`#183` MERGED as `6d88fc33`**, preview-only, **NO `main` merge / NO production promotion**).
> **Mission:** Stabilize the entire NK QBank app on top of the Mistake ladder baseline (`0f4a0867`) + PR #177 sync/storage fix (`b8ffc03c`), verify the combined preview in CI + browser + physical Android/iPad, and **only after explicit user sign-off** decide on UWorld (`336c3421`) / CI speedup (`d139c42a`) / `main` integration.
> Already-known Medium/Low Mistake Ladder items in `.project-memory/SESSION_LOG.md` and PR #177 items already fixed in `main` (`b8ffc03c`) are excluded.
>
> **Totals:** **15 High · 2 Medium-High · 21 Medium · 20 Low = 58 / 58 audited bugs FIXED & MERGED** on `feature/mistake-ladder-review` (zero merge conflicts).

## Parallel Wave Ownership Matrix (ALL 5 WAVES MERGED — 2026-12-24)

Every wave branched cleanly off `feature/mistake-ladder-review` (or its parent wave PR) with exclusive file ownership and merged cleanly with zero conflicts:

| Wave | Status | Owner / Branch / Merge SHA | Exclusive File Ownership | Cross-Wave Coordination |
|---|---|---|---|---|
| **Wave A** — Sync crashes, data loss & account-switch hardening (A1–A14) | **MERGED (`#180` `424e0ef2`, `#181` `5d14f5bd` → `#180`)** | `fix/debug-wave-a-sync-storage` @ `04c33a67` (Build `51344951609`) + `fix/debug-wave-a-part2-sync-pwa` @ `af1b9690` (Build `51374635348`) | `app/src/main/modules/cross_device_sync.js`, `app/src/main/assets/nk-store.js`, `app/src/main/assets/sw.js`, `tools/build_web_dist.py`, `tools/test_cross_device_sync_v1.py`, `tools/test_progress_store_v1.py`, `tools/test_build_app_data_out_v1.py` | Clean merge. Optional follow-up hook for `nkNotePruneOrphans()` (currently called at end of `nkNoteAssetsSync()`). |
| **Wave B** — Session integrity, abandon & timer drift (B1–B2, B4–B5, B7–B9 + handoffs) | **MERGED (`#182` `75a16415`)** | `fix/debug-wave-b-session` @ `f6a87eea` (Build `51375500165`) | `app/src/main/modules/session_abandon.js`, `app/src/main/modules/not_studied_flags.js`, `app/src/main/modules/continue_practice_resume.js`, `app/src/main/modules/practice_single_review_grid.js`, `app/src/main/modules/durable_persistence.js`, `app/src/main/modules/question_interaction.js` | Clean merge. Includes handoffs C6, C15, D2, D5, D16. Remaining B1 post-sync + B3 + B6 closed in Wave E (`#183`). |
| **Wave C** — Revision, Insights & ladder edge cases (C1–C15) | **MERGED (`#179` `ad959979`, browser + quick-user verified)** | `fix/debug-wave-c-insights` @ `af1ef5ed` (Eng `51372161224`, Build `51372152499`, preview `https://e5813913.nk-qbank.pages.dev`) | `app/src/main/modules/revision_session.js`, `app/src/main/modules/revision_desk.js`, `app/src/main/modules/learning_insights.js`, `app/src/main/modules/memory_insights.js`, `app/src/main/modules/qbank_coverage.js`, `app/src/main/modules/fsrs_scheduler.js`, `app/src/main/modules/today_plan.js`, `app/src/main/modules/insights_focus.js`, `app/src/main/modules/practice_submit_attempted.js` | Clean merge; preview-only (no `main` merge/promotion). |
| **Wave D** — CBT, modules, search, notes & media (D1–D25) | **MERGED (`#178` `6d88fc33`, browser + user verified)** | `fix/debug-wave-d-cbt-notes` @ `db1e2c37` (Eng `51347782535`, Build `51347772442`, preview `https://9be9b798.nk-qbank.pages.dev`) | `app/src/main/modules/search_scopes.js`, `app/src/main/modules/study_modules.js`, `app/src/main/modules/exam_settings.js`, `app/src/main/modules/refined_analysis.js`, `app/src/main/modules/scheduled_mocks.js`, `app/src/main/modules/exam_review_flags.js`, `app/src/main/modules/timed_resume_card.js`, `app/src/main/modules/question_notes.js`, `app/src/main/modules/question_note_media.js`, `app/src/main/modules/question_search.js`, `app/src/main/modules/question_highlights.js`, `app/src/main/assets/index.html` *(lines `321, 1012-1014, 1065, 1148-1153, 2054, 2091`)* | Clean merge; preview-only. D22 kept Option A. |
| **Wave E** — Final deferred handoffs (B1 post-sync, B3, B6) | **MERGED (`#183` `f8ae9ef7` → `#179`, browser-verified)** | `fix/debug-wave-e-final-handoffs` @ `867d97be` (Eng `51507640859`, Build `51507638339`, preview `https://86663511.nk-qbank.pages.dev`) | `app/src/main/modules/fsrs_scheduler.js:146-149`, `app/src/main/modules/practice_submit_attempted.js:14,66,96`, `app/src/main/assets/index.html:935` | Completes the final 3 items out of 58 audit bugs (zero overlap). |

---

## Wave A (Lane 3) — Sync, Storage & PWA (4 High · 2 Medium-High · 5 Medium · 3 Low) — MERGED (`#180` `424e0ef2` + `#181` `5d14f5bd`)

*A1–A6 merged via PR `#180` (`04c33a67`); A7–A14 merged into `#180` via PR `#181` (`af1b9690`).*

1. **[A1 · High] `nkMergePracticeCheckpoint` throws `TypeError` on remote terminal checkpoint, aborting pull**
   - `app/src/main/modules/cross_device_sync.js:511-515`
   - **Mechanism:** Line 512 sets `state.activeSession = null`, then line 514 runs outside `else` (`state.activeSession.roundPass`), crashing every sync for `practiceSessions` and all subsequent kinds.
   - **Fix:** Move line 514 inside the `else { ... }` block.

2. **[A2 · High] Account switch resets `metaRevision` to `1` and loses pre-hydration rollback snapshots**
   - `app/src/main/modules/cross_device_sync.js:136-178`, `app/src/main/assets/nk-store.js:21, 98-102, 276-281, 297-299`
   - **Mechanism:** (a) New target `syncMeta` omits `metaRevision`, so reload before IDB flush can trigger recovery of Account A's `syncMeta` alongside Account B's `state` and `uid`; (b) pre-hydration `hydrate()` deletes `qbank_account_snapshot_v1_<fromUid>`, permanently blocking sign-in/sync on failed switch recovery.
   - **Fix:** Preserve `metaRevision = Math.max(old, next)`; await `NKStore.ready` before switching (and preserve dirty non-primary `HEAVY` keys in `hydrate()`); await `NKStore.flush()` before deleting pending switch key.

3. **[A3 · High] `.slice(-100)` inside `nkApplyCloudEnvelope` evicts newest unsynced `tests`, `savedMocks`, and `studyModules`**
   - `app/src/main/modules/cross_device_sync.js:429, 563, 568, 582, 651, 659`
   - **Mechanism:** Pulling `updatedAt ASC` before `nkPushOutbox` appends older records and slices `-100` after every item, evicting freshly finished local item `t101`.
   - **Fix:** Merge all pulled records per kind first, sort chronologically, then slice `-100`.

4. **[A4 · High] `preferences` and `modules` use single-winner `nkChooseWinner`, defeating their commutative merges**
   - `app/src/main/modules/cross_device_sync.js:454-467, 538, 570-583, 599`
   - **Mechanism:** Line 538 omits `'preferences'` and `'modules'`, dropping concurrent skips/`fsrsPreferences`/earlier `studyStartedAt` and concurrent module answers from the older-timestamped device.
   - **Fix:** Add `'preferences'` and `'modules'` to line 538's per-device merge list (`activeSubject` still follows winning timestamp).

5. **[A5 · Medium-High] Fresh device emits `sessions/active` tombstone that wipes another device's live offline timed exam**
   - `app/src/main/modules/cross_device_sync.js:312-313, 596, 655-657`
   - **Fix:** Track `nkSyncMeta.known.activeSession` and only emit a tombstone when transitioning from a known synced session.

6. **[A6 · Medium-High] `nkMergeFsrsPreferences` wipes timestamped settings when incoming `fsrsPreferencesAt` is omitted (and accepts `NaN` strings)**
   - `app/src/main/modules/cross_device_sync.js:315, 460-467` (downstream `fsrs_scheduler.js:34-36, 42-43`)
   - **Fix:** Treat missing `at` as `{}` so positive local stamps survive; validate types/ranges before assigning.

7. **[A7 · Medium · MERGED `#181`]** `nkRefreshAuth` (via `nkNoteAssetsSync`) races with `nkCloudSignOut`, resurrecting or clobbering `nkAuth` — `cross_device_sync.js:212-218, 261-270`, `question_note_media.js:307-313`. Snapshot `uid` + `refreshToken` before `await nkFetchJson` and abort without writing if changed.
8. **[A8 · Medium · MERGED `#181`]** Mirror-overflow flag loss bypasses `NKStore.recovering`, enabling phantom-`deviceId` sync & `PRIMARY` reload loops — `nk-store.js:32-33, 154-163, 295, 303-309, 340`, `cross_device_sync.js:100-119, 276, 719`. Always `await window.NKStore?.ready` in `nkCloudInit`; require `envAt > Number(winner.updatedAt||0)` and matching `ownerDevice` in recovery; add `early == null && stored[PRIMARY] != null` recovery branch in `nk-store.js:303`.
9. **[A9 · Medium · MERGED `#181`]** `sw.js` caches V2's `index.html` into V1's `SHELL_CACHE`, causing offline boot failure & mixed-version `.mjs`/`.json` — `app/src/main/assets/sw.js:30, 34-38, 90-95, 99`, `pwa_update.js:35`, `tools/build_web_dist.py:163`. Only overwrite `SHELL_CACHE`'s `'./index.html'` when `nk-qbank-build` matches `BUILD_VERSION`; stamp `.mjs` in `ASSET_TAG`; compare exact cache names in `activate`.
10. **[A10 · Medium · MERGED `#181`]** `sw.js` `navigate` handler caches redirected `/index.html` without stripping `redirected` — `app/src/main/assets/sw.js:91` (vs `precache:22-24`). Reuse the plain-`Response` strip helper.
11. **[A11 · Medium · MERGED `#181`]** `NKStore.restore()` swallows `flush()` failure and reports success while freezing the tab — `app/src/main/assets/nk-store.js:127-152, 224-236`. Only freeze/resolve `true` after `tx.oncomplete`.
12. **[A12 · Low · MERGED `#181`]** `nkSyncIdsSafe` bypass (`qid`, `makeupFor`, object keys, `depth > 6`) and per-map `__proto__` override — `cross_device_sync.js:457, 527-534, 541-588`.
13. **[A13 · Low · MERGED `#181`]** `NKStore.removeItem` leaves stale `PRIMARY`/`SYNC_PRIMARY` when `ready`, and stale `qbank_sync_*` before `ready` — `nk-store.js:108-119, 256-324`.
14. **[A14 · Low · MERGED `#181`]** Remote account reset on Device B does not re-render UI after clearing state — `cross_device_sync.js:384, 648-660`.

---

## Wave B (Lane 1) — Session & Persistence (1 High · 6 Medium · 2 Low) — MERGED (`#182` `75a16415` + Wave E `#183` `f8ae9ef7`)

1. **[B1 · High] Abandoning a Practice session after answering a pre-flagged question permanently destroys prior attempts & review history**
   - `session_abandon.js:94-115, 160-176` (`nkNsClearEarlier` wrapper, `nkAbRestoreFlags`, `nkAbandonCommit`); `not_studied_flags.js:107-118, 214-230`
   - **Mechanism:** Answering a pre-flagged question calls `nkNsClearEarlier('q1', true)`, emitting a permanent `'not-studied'` undo against prior attempt `a0`. `session_abandon.js` only saves `priorFlag`, so abandoning `s2` restores the flag while leaving `a0` undone and `state.reviews.q1 === null`.
   - **Fix:** Capture undo event IDs/prior review snapshot alongside `prior` (or defer withdrawing pre-`s` attempts until pause/completion); also clear `s.abandonFlags[id]` on manual unflag.

2. **[B2 · Medium] Real topic `"Systematic Review, Meta-Analysis, and Evidence-Based Studies"` is misclassified as a special Review session**
   - `continue_practice_resume.js:10-14`, `durable_persistence.js:19-23`, `session_abandon.js:49-55`
   - **Mechanism:** Community Medicine lesson `009` matches `/(fsrs|spaced|review|wrong|bookmark)/i` against `s.title`, disabling durable checkpoints, Pause, Continue Practice, single review grid, and `Submit attempted`.
   - **Fix:** Match the special-session regex only against `s.originRoute` and `s.context` (never arbitrary topic `s.title` when those exist).

3. **[B3 · Medium] `"Continue where you left off"` stays stuck permanently when 1 question remains after `Submit attempted`** *(coordinate `practice_submit_attempted.js` with Wave C)*
   - `practice_submit_attempted.js:66-72` (`nkSaLeftOff`)
   - **Fix:** Allow a later non-partial test to supersede `t1` when `t.practiceContext?.completed` is true (or covers `t1`'s `remainingIds`).

4. **[B4 · Medium] Backgrounded/locked tab time and active-Practice reload inflate `questionTimes`**
   - `continue_practice_resume.js:417-445` (`nkReliabilityInit`, `visibilitychange`)
   - **Fix:** Reset `s.questionEnteredAt = Date.now()` on `visibilityState === 'visible'` and on boot in `nkReliabilityInit` for active Practice (and consider `questionTimes` on `exam` without changing `deadlineAt`).

5. **[B5 · Medium] Final Practice review grid reads raw `state.attempts[id].at(-1)`, showing undone/correct answers as `wrong`**
   - `practice_single_review_grid.js:41-44` (`openSessionReview` wrapper)
   - **Fix:** Read the session's active attempt via `nkFsrsActiveAttempts(id)` or compare `s.answers[id]` with `correctOption`.

6. **[B6 · Medium] Flagged-after-answered questions skew `Submit attempted` cutoff, skip marks, result banner, and delete `"Continue where you left off"`** *(coordinate `practice_submit_attempted.js` with Wave C; `index.html:935` with Wave D)*
   - `practice_submit_attempted.js:14-23, 37-39, 98-99`, `not_studied_flags.js:289-297`, `index.html:935`
   - **Fix:** Exclude `nkSaFlagged(id)` in `nkSaAnswered` and `nkMarkSkippedFromSession` `last` calculation; use `(t.allQuestionIds || t.questionIds || []).length` in the banner; disallow partial submit with no non-flagged answer.

7. **[B7 · Medium] `#nk-abandon-confirm` modal & `nkAbPending` stay orphaned over the Result page on timed auto-submit**
   - `session_abandon.js:224-249`, `continue_practice_resume.js:340-360`, `question_interaction.js:94-96`
   - **Fix:** Call `nkAbCloseSheet()` (and clear `nkAbPending`) in `question_interaction.js:95` when navigating out of `practice`/`exam`.

8. **[B8 · Low] `nkNsPatchButton(id)` mutates DOM before `selectPractice`'s outer transaction commits**
   - `not_studied_flags.js:228`, `question_interaction.js:88-92`. Defer via `nkAfterQuestionCommit(() => nkNsPatchButton(id))`.

9. **[B9 · Low] Normal Practice submitted via `nkSubmitPracticeSession()` loses `originRoute` and falls back to `'topics'`**
   - `continue_practice_resume.js:403, 409, 412`, `question_interaction.js:33`. Copy `originRoute: s.originRoute || 'topics'` (and `sessionId: String(s.id)` for C6!) onto saved tests at `continue_practice_resume.js:353, 403`.

---

## Wave C (Lane 2) — Review & Insights (3 High · 5 Medium · 7 Low) — MERGED (`#179` `ad959979` + Wave E `#183` `f8ae9ef7`)

1. **[C1 · High] `Submit attempted` leaks into Revision (`due`, `wrong`, `bookmarks`) sessions and truncates/corrupts them**
   - `revision_session.js:8-9`, `practice_submit_attempted.js:16-23, 24-48, 51-63`
   - **Fix:** Gate `nkSaPlan` with `&& !(typeof nkRevisionSessionKind==='function' && nkRevisionSessionKind(s))`.

2. **[C2 · High] `nkLearningCollectMemo` serves stale Insights after earlier-test edits/deletions or `abandonedSessions` changes**
   - `learning_insights.js:288-296`
   - **Fix:** Key off a digest covering `abandonedSessions` + all `tests` fields (or `nkStateVersion`).

3. **[C3 · High] `nkMemoryData` counts `learningRound > 1` repeats in Retry accuracy / Retention & Comeback rate (both modes)**
   - `memory_insights.js:91-94` (ladder), `105-109` (Classic FSRS)
   - **Fix:** Filter `!(Number(a.learningRound) > 1)` in both `history` pipelines.

4. **[C4 · Medium] Legacy `#wrong` / `#bookmarks` deep links lose search state and launch normal resumable Practice** — `revision_desk.js:172, 182`, `index.html:2135`.
5. **[C5 · Medium] `nkMemoryGroups` omits subjects whose questions have all cleared the Mistake ladder** — `memory_insights.js:69, 179-181`.
6. **[C6 · Medium] `nkLearningCollect` double-counts time when `test.sessionId` is omitted (`continue_practice_resume.js`)** — `learning_insights.js:53`, `continue_practice_resume.js:353, 403` *(Wave B writes `sessionId: String(s.id)`; Wave C adds fallback `t.id === 'practice_' + a.sessionId` / `'exam_' + a.sessionId`)*.
7. **[C7 · Medium] `nkRevisionAskPaused` undercounts answered questions mid-Round 2+** — `revision_desk.js:201` (match `revision_session.js:39`).
8. **[C8 · Medium] `nkCoverageData` counts unanswerable / UWorld-ineligible questions** — `qbank_coverage.js:11`.
9. **[C9 · Low] `nkLadderSchedule(filters, 1)` crashes with `TypeError` (`days[1].at`)** — `fsrs_scheduler.js:84, 115`.
10. **[C10 · Low] `nkFsrsSetPreference` writes `NaN` on non-numeric input** — `fsrs_scheduler.js:336`.
11. **[C11 · Low] `nkSetRevisionScope` leaves `.nk-review-done` banner stale** — `revision_desk.js:55-56`.
12. **[C12 · Low] `nkTodayCounts` counts deleted/non-bank questions & `.nk-today-later` singular grammar (`"1 review wait"`)** — `today_plan.js:23-30, 104`.
13. **[C13 · Low] `nkLearningYearActivity` skips Mar 1 on leap day (`2028-02-29`)** — `learning_insights.js:214-215`.
14. **[C14 · Low] `nkLearningRefresh` drops focus on period Prev/Next (`nk-feel.js` injects `.nkg-seg`)** — `learning_insights.js:268, 275, 282`.
15. **[C15 · Low] Minor side effects / hardening:** `nkOpenRevisionQuestion` (`revision_desk.js:183`) & `nkPracticeInsightFocus` (`insights_focus.js:43`) call `openBank` before `startSession`; `nkReviewDoneMarkup` (`revision_desk.js:141`); `encodeURIComponent` single-quote hardening; `continue_practice_resume.js:52` drops `originRoute: 'fsrs-insights'` on restore (Wave B).

---

## Wave D (Lane 4) — CBT, Modules, Search, Notes & Media (7 High · 10 Medium · 8 Low) — MERGED (`#178` `6d88fc33`)

1. **[D1 · High] Infinite HTTP retry loop when an explanation detail pack fails to load**
   - `search_scopes.js:35-48, 75, 94-101`, `question_search.js:94`, `question_details.js:31`
   - **Fix:** Guard `search_scopes.js:37` on `if (nkSearchLoad?.key === key && (nkSearchLoad.running || nkSearchLoad.failed > 0)) return;`.

2. **[D2 · High] `restartStudyModule` resurrects progress while module is active, and wipes progress when blocked by a live timed test**
   - `study_modules.js:480-484`, `index.html:292-295`
   - **Fix:** Check live timed exam before confirming/resetting; clear matching `state.activeSession = null` *before* `saveState()`.

3. **[D3 · High] `exam_settings.js` mutates an already-running Quick Test when `nkCbtStart()` is blocked/fails**
   - `exam_settings.js:18-28, 93`, `bank_aware_cbt_builder.js:296-307`, `index.html:1010-1015`
   - **Fix:** Only call `nkExamApply()` when `out !== false && state.activeSession?.mode === 'exam' && state.activeSession.id !== prevSessionId`.

4. **[D4 · High] Stale `nkCbtDraft.savedMockId` silently launches old mock after editing the draft**
   - `refined_analysis.js:157-158`
   - **Fix:** Clear `nkCbtDraft.savedMockId = null` whenever draft fields change (or persist only once no live exam blocks launch).

5. **[D5 · High] Broken return navigation from Find a question and My notes**
   - `question_notes.js:165-171`, `question_search.js:120-129, 136-138`, `index.html:325-332, 392-398, 1065, 2087-2096` *(Wave B handles `continue_practice_resume.js:403`)*
   - **Fix:** Replace `openBank(...)` with `applySubject(...)` in `question_notes.js:165`; copy `originRoute: s.originRoute` onto `test` in `index.html:2087-2096`; add `'question-search'` and `'notes'` to `NK_TEST_ORIGINS`.

6. **[D6 · High] Async `importFiles` in note sheet commits stale `blocks` after closing the sheet, overwriting newer edits**
   - `question_notes.js:320-323, 332-335`
   - **Fix:** Check `if (!sheet.isConnected) return;` *before* `commit(...)`, or re-read fresh `nkNoteBlocks(state.questionNotes?.[qid])` after `await`.

7. **[D7 · High] Microphone `MediaStream` tracks leak if `MediaRecorder` construction or `start()` throws**
   - `question_note_media.js:359-370`
   - **Fix:** Stop tracks in a `catch` block around `new MediaRecorder` / `recorder.start(1000)`.

8. **[D8 · Medium]** `nkSchedConfirm` / `nkSchedRecordMisses` do not roll back on `saveState() === false` — `scheduled_mocks.js:69-77, 198-200`.
9. **[D9 · Medium]** Missed zero-score scheduled mock counts as attempt & `retakeOf` baseline in Saved Mocks — `refined_analysis.js:164, 210`.
10. **[D10 · Medium]** CBT builder Step 3 shows hardcoded `1 min/Q` (`testsPage` row hardcodes `${sum.total} min`) — `exam_settings.js:75-82`, `bank_aware_cbt_builder.js:338`, `index.html:1152`.
11. **[D11 · Medium]** `nkSchedParseLocal` accepts rolled-over minutes (`12:60`) & DST spring-forward shifted hours — `scheduled_mocks.js:47-52`.
12. **[D12 · Medium]** `nkSchedTicket` ignores `m.makeupTestId` after make-up rolls off 100-test cap — `scheduled_mocks.js:112, 117`.
13. **[D13 · Medium]** `nkSchedTicket` shows raw `correct/total` % instead of marks-adjusted score — `scheduled_mocks.js:111-112`.
14. **[D14 · Medium]** `nkSchedStart` overwrites `s.deadlineAt` with `m.questionIds.length`, diverging from ticker — `scheduled_mocks.js:211, 217-219`, `index.html:1977, 2150`.
15. **[D15 · Medium]** Schedule button in Saved Mock sheet stays enabled when `blocked` — `scheduled_mocks.js:272-278`, `refined_analysis.js:240, 251`.
16. **[D16 · Medium]** `openQuestionNavigator` shifts review flags onto wrong buttons when a question is missing from `BY_ID` — `exam_review_flags.js:47-51`, `index.html:2046-2048`.
17. **[D17 · Medium]** Non-draft note media/voice deleted on another device stays orphaned forever in IndexedDB — `question_note_media.js:238-243` *(hook into `cross_device_sync.js` after Wave A merges)*.
18. **[D18 · Low]** `nkMockPick()` filters stricter than `nkCbtPoolSize()` (`refined_analysis.js:154` vs `bank_aware_cbt_builder.js:8`).
19. **[D19 · Low]** Sticky `suppressClick` after note long-press (`question_notes.js:421, 442-451`).
20. **[D20 · Low]** Misleading `"TIME LIMIT REACHED / Finish timed test"` copy on strict timer resume (`timed_resume_card.js:14, 21`).
21. **[D21 · Low]** Booking rule copy hardcodes `"Doors close 15 minutes later."` (`scheduled_mocks.js:174`).
22. **[D22 · Low]** `nkOpenQuickStudy('pyq')` / `nkQuestionsForModuleDraft` ignores `collectionFilter` (`study_modules.js:175-195, 234-243`; check `test_custom_study_modules_v1.py:69`).
23. **[D23 · Low]** Completed early-finished module card shows remaining count + dead `resultTestId` redirect (`study_modules.js:440, 500-501`, `refined_analysis.js:120`).
24. **[D24 · Low]** Inline `onclick` uses `encodeURIComponent` inside single quotes (`question_search.js:79`, `question_notes.js:137`).
25. **[D25 · Low]** Extras: `search_scopes.js:59-68` unfolded snippet `<mark>`; `question_note_media.js:56-68` LRU 48 cap; `question_highlights.js:214-218, 341-342` rollback / `pointercancel`; unused `nkNoteDrafts` write (`question_notes.js:250`).
