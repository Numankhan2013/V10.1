# FSRS smart review

NK QBank includes a functional offline FSRS v6 review system in both the Android APK and the responsive website/PWA. Both targets use the same generated HTML and the same pinned scheduler assets, so review behavior stays consistent across platforms.

## Runtime behavior

- `ts-fsrs` 5.4.2 is vendored under `app/src/main/assets/vendor/ts-fsrs/` with its MIT license; the app never depends on a runtime CDN.
- The scheduler uses FSRS v6 with ts-fsrs fuzz enabled (its seed is the review time, repetition count and difficulty×stability, so every device replays identical intervals while review load spreads across days), 90% desired retention, a 365-day maximum interval, and 10-minute learning and relearning steps.
- Existing `state.reviews` entries migrate to schema v2. A local migration backup is created, and each legacy due date is preserved until that card receives its first new FSRS rating.
- Immutable attempts are the replay and synchronization truth. Schema-v2 review cards are derived from sorted attempts, and each rated attempt stores the preferences it was scheduled with plus the card's earlier due date. (Full before/after card copies were dropped on 2027-01-02: they made up two thirds of the saved progress and replaying the attempts gives the same cards.)
- Practice ratings support Again, Hard, Good, and Easy. CBT answers map to binary Again/Good outcomes, and a pending Good rating can be recovered if a session closes between answer submission and navigation.
- Every answered question enters the FSRS pool, regardless of correctness. Pausing commits answered questions (including a pending default-Good rating) but never adds untouched questions. Finalizing a session (Practice Submit, timed-test Submit, Finish a revision pass, Finish a study module) applies one **skip rule**: an unanswered question counts as skipped, and enters FSRS, if it comes *before your last answered question* (you moved past it) **or** you spent real time on it (15 s or more of recorded dwell time, so a hard question at the very end of a module that you tried and could not answer still counts). Questions you never opened, or only glanced at, after your last answer stay unseen; a session with no answers marks only questions you genuinely worked on. Example: in a 20-question session where you answer 1, 3, 4 and 5, question 2 enters FSRS as skipped and 6–20 do not, unless you worked on one of them for 15 s or more. Pause and Save & exit never mark anything. Questions that already have answer history are untouched by the rule.
- Availability follows Anki: a review card is due for its whole local calendar day; learning/relearning steps may be studied up to 20 minutes early (`nkFsrsIsDue`, shared by Home, Revision, the FSRS page and Insights).
- The all-subject Today queue orders learning/relearning steps first (by due time), then reviews from least to most retrievable, then submitted-as-skipped questions that were never answered; applies the 150-distinct-card daily cap; supports subject/topic filters; shows counts and estimates; and provides a seven-day forecast plus lapse attention flags.
- Questions that accept no answer (incomplete-source gates) are never review-eligible, never marked skipped and never listed as Unseen or as remaining Continue Practice work.
- The recall dock shows each grade's next interval on the button (for example Hard 15m · Good 2d · Easy 7d).
- Settings change future ratings without rewriting past attempt history. Undo records a reversible event rather than deleting synchronized history.
- Settings synchronize per field: each edit stamps `state.fsrsPreferencesAt[field]`, cross-device merge keeps the newest value for each field independently, and payloads without stamps keep the whole-block merge so older clients are unaffected.

## Build and verification

The deterministic pipeline installs FSRS after cross-device integration and verifies the generated source, web artifact, and packaged APK assets. `tools/test_fsrs_v1.py` covers migration, replay, all-attempt eligibility, ratings, queue caps and filters, preferences, undo, pending-rating recovery, and the offline vendor assets. `tools/test_fsrs_audit_v1.py` adds the adversarial audit battery: due/learn-ahead boundaries, cap arithmetic, revision chains against engine replays, undo, fuzz, cold-rebuild determinism, damaged-cache healing, preference stamps and a queue performance canary. The generated-browser Continue Practice regression owns the Pause-versus-Submit boundary.

FSRS acceptance status as of 2026-09-07: the new APK was installed and confirmed working, and the website/PWA was opened and confirmed functional. The separate Firebase cross-device synchronization acceptance remains tracked in the project memory and deployment handoff.


## Recall dock

After a correct answer is submitted, the Hard / Good / Easy recall dock appears
inside the fixed practice footer, immediately above Previous / Next. It uses the
approved brain medallion, Rate recall / Default: Good label, text-only pills,
purple Good default, and a static lilac glow. It is absent before answering and
in CBT/review modes. Incorrect answers retain automatic Again; Next still commits
an unanswered recall prompt as Good. Scheduler semantics are unchanged.

## Learning cards in a due review (2026-11-15, `feature/review-learning-queue`)

Module `app/src/main/modules/review_learning_queue.js` (`NK_REVIEW_LEARNING_QUEUE_V1`),
styles `/* ── nk-review-learning-queue-v1 ── */` in `app.css`. **Due-review sessions
only** (`revisionQueueKind:'due'`, started by Revision → Review due): normal
Practice, Today's Review (`spaced-review`), mistakes, bookmarks, modules and
timed tests are unchanged.

**Learning rounds (Anki style).** A rating that leaves the card in learning or
relearning (FSRS state 1/3: Again from a wrong answer, or Hard on a card still in
a step) puts the question in `session.learningQueue[qid] = {due, round}` with the
card's FSRS due time. The queue entry follows the card: revising Hard→Good
(graduated) removes it; a pending rating does not enter until it commits; a
not-studied flag removes it (unflag puts it back if the card is still learning).

- **Round 1** is the whole set, as before.
- When the last card of a round is done **and every card of that round is
  answered or flagged**, the queued cards due within the 20-minute learn-ahead
  (`NK_FSRS_LEARN_AHEAD`) become the next round: `session.roundPass =
  {round, ids}`, earliest due first. Only those cards; each starts **fresh and
  unanswered** (its previous answer, submitted flag, time, outcome, rating and
  attempt id move to `session.roundHistory[qid]`). A round with an unanswered
  card opens the session sheet instead (the line above its actions says what
  waits "after this round").
- In round 2+ the **header counter, progress bar and the session sheet count
  only the round's cards** ("1 / 4"); Next / Previous / sheet jumps stay inside
  the round (Previous is disabled on its first card; a jump to another card is
  refused). A small "Round N" badge sits **inside the counter**
  (`.nk-session-count.has-round`), so the back button, flag, bookmark and grid
  keep their places at every width (it was a fourth header grid item and pushed
  the actions onto a second row).
- A card that comes due again in round N makes round N+1; when nothing is
  queued **the review ends by itself** (no sheet): see "Quiet finish" below.
- Cards due **later** than the learn-ahead are never pulled in by themselves: a
  dialog says "1 learning card due in 34 min" with **Study now** (opens them now
  as the next round) and **Finish** (ends the review quietly); Finish leaves them
  for a later due review with their FSRS due time.
- The card is never duplicated: `questionIds` / `sessionQuestionIds` keep their
  membership, so the checkpoint `membershipHash`, the abandon/Back guard and sync
  stay stable. `nkFsrsSessionRating` only sees the live round's attempt
  (attempts at or after the round's `reopenedAt`).
- Every round records a normal FSRS attempt (`source:'fsrs-review'`; round 2+
  also carries `learningRound:N`), so scheduling history is the full Anki log.
  The daily cap keeps exempting same-day learning repeats.
- **Quiet finish (2026-11-15, `feature/review-quiet-finish`, owner request).** A
  due review has no score: finishing it (after the last card, Finish on the wait
  line, or Finish early from the session sheet) saves **no `state.tests` entry**
  and opens **no result page**; `nkRevisionFinish` clears the session and goes to
  Revision (`quick-revision`). Revision shows a calm **"Review done"** note
  (`nkReviewDoneMarkup`, `revision_desk.js`, styles `nk-review-done-v1`): "N
  cards reviewed." then "M more are due now" with **Keep going**, "Today's limit
  is done", or **"All caught up"** with "Next review in 12 min / today at 6:40 pm
  / tomorrow / on Tuesday". It is memory only (never saved or synced), fades
  after ten minutes, and goes when dismissed or a session starts. Insights read
  the FSRS attempts, so reviews done, questions practiced and study time are
  unchanged (`learning_insights.js` counts round 2+ time when no test record
  exists; older saved due-review tests are not double counted). Side effect:
  due reviews no longer appear in Insights "recent sessions" (it reads
  `state.tests`). Wrong/bookmark/unseen practice, Today's Review and tests keep
  their result page.
- **Older saved due-review results count each question once, by its round 1 answer** (later rounds are
  relearning, kept in FSRS history); the question's time is the sum of its
  rounds. Insights (`nkLearningCollect`), chapter accuracy (`chapterStats`) and
  Home accuracy (`nkHomeProgressStats`) skip `learningRound` attempts (Home study
  time keeps them); streaks count days, so repeats never inflate them.
- Persistence: `learningQueue`, `roundHistory` and `roundPass` ride in the
  practice checkpoint (`nkCheckpointFromSession`; `nkNormalizeCheckpoint` keeps
  only member ids and drops a pass below round 2), Continue Practice
  pause/resume, the live session (reload) and the sync merge
  (`nkMergePracticeCheckpoint`: per question, the copy with more rounds owns the
  live answer, its time and the queue entry; the copy with the higher round owns
  `roundPass`). `learningReturnIndex` (the earlier interleaving build) is still
  read from old payloads and dropped on the next Next. The abandon dialog and
  the paused-revision row count a reopened card as answered.

**Setting** "Learning cards": **Round 2 at the end**
(`learningInSession:'end'`, default) or **Off** (one pass). The value `'due'`
saved by the first build (cards interleaved as soon as due) now reads as
`'end'`: interleaving cannot give a round its own counter.

**Advance after rating** (default on). In a due review, the first Hard/Good/Easy
on an answer (committing its pending rating) saves it, keeps the pressed state
for ~250 ms (`.nk-fsrs-rating.is-advancing`), then runs Next (the next card, the
next round after the last card, the end of the review, or the session sheet
when a card is still unanswered). Wrong answers never
advance. Changing an already saved rating only saves. A tap while the advance
waits is ignored; the timer fires only if the same session, question and round
are current, the session is not paused, the question is not flagged and no
sheet or dialog is open; Next/Previous/grid jumps, flag toggles, Pause and
Abandon cancel it.

Both settings live in Review settings → "During a review" (a two-option segmented control and a switch; `nkFsrsSessionSettingsMarkup`, styles at the end of `nk-review-learning-queue-v1`), stored in
`state.fsrsPreferences.learningInSession` / `advanceAfterRating`, stamped per
field in `fsrsPreferencesAt` and merged per field by sync. Attempts record only
the three scheduling values as `schedulerPreferences`.

Tests: `tools/test_review_learning_queue_v1.py` (Round 2 = only the due-again
cards, fresh, counted alone; header badge inside the counter before the actions;
Previous/jumps confined; Round 3; loop ends; round 1 answers in the result;
chapter/Home accuracy skip repeats; unanswered card blocks the next round;
Hard/Good; later cards never pulled in; Off; pause/reload/resume in Round 2;
older/damaged checkpoints; advance after rating; flags; other sessions
untouched; daily cap; sync merge of rounds and `roundPass`);
`tools/verify_review_learning_queue_browser.py` (real app, 390 and 1280 px,
light and dark, header layout also at 360/430 px: Round 2 has only the missed
card, 1 / 1 with the badge, header controls on one row, sheet lists only the
round, bookmark/flag, reload, counted by round 1). Not device-verified.
