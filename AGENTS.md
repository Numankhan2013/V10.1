# AGENTS.md — Universal Agent Entry Point (NK QBank)

This file is the **single entry point for all coding agents and harnesses**
(Codex, OpenCode, Claude Code, Cursor, Copilot, plain CLI, etc.).
Harness-specific files, if they exist, must be **thin adapters that point here**.
Do not duplicate project knowledge in harness-specific files.

## Canonical memory

- Operational handoff: `.project-memory/STATE.md` (read first, keep current)
- Memory schema and maintenance: `.project-memory/README.md`
- Product goals: `.project-memory/PRODUCT.md`
- Architecture: `.project-memory/ARCHITECTURE.md`
- Decisions: `.project-memory/DECISIONS.md`
- Roadmap: `.project-memory/ROADMAP.md`
- History: `.project-memory/SESSION_LOG.md`

Preserved legacy references (do not delete, do not fork knowledge from them):

- `memory.md` — long-form continuity note and historical rationale.
  `STATE.md` is the concise current handoff; keep current facts aligned in both.
- `docs/ENGINEERING_BASELINE.md`, `docs/STUDY_CLARITY.md`,
  `docs/V11_SOURCE_VISUALS.md`, `docs/CUSTOM_STUDY_MODULES.md`,
  `docs/MARROW_BANK_INTEGRATION.md` (required for Marrow/multi-bank work),
  `docs/MARROW_TOPIC_INDEX_TAXONOMY.md` (required for Topics taxonomy work),
  `docs/MARROW_EXPLANATION_FINE_TUNING.md` (required for Marrow explanation work),
  `docs/TOPICS_FSRS_FEATURE_HANDOFF.md` (required before consolidating Topics/FSRS recovery)
- `design-qa.md` — V11.4 visual QA scope (physical-device checks blocked in CI)
- `README.md` — build and baseline summary

If `.project-memory/` disagrees with the repository, **the repository wins**.
Fix the memory file in the same change when you notice drift.

## Session start (required before substantial changes)

1. Read `AGENTS.md` (this file) and `.project-memory/STATE.md`.
2. Read `PRODUCT.md` + `ARCHITECTURE.md` for the area you will touch;
   consult `ROADMAP.md` / `DECISIONS.md` / `SESSION_LOG.md` as needed.
3. Inspect actual repo state — do not rely on memory alone:
   `git status --short --branch`, `git log --oneline -10`,
   `git branch --show-current`, relevant files under `app/`, `tools/`,
   `.github/workflows/`, `docs/`.
4. Reconstruct context (active branch, last CI result, what is
   build-verified vs device-verified vs accepted baseline) before editing.
5. Run `python3 tools/verify_project_memory.py` when the task concerns memory,
   handoff, branch state, or release status.

## Local environment and verification

- Local development runs in Android Termux. Do not install or compile PyMuPDF
  locally, even if CMake, SWIG, and Clang are available.
- Run `python3 tools/verify_local.py` for source contracts, behavior tests,
  Python compilation, and JavaScript syntax. It preserves app assets.
- `python3 tools/verification_preflight.py` detects Android/Termux and clearly
  skips PDF-only generation. The three PyMuPDF entry points also use this guard.
- PDF generation and downstream generated-app/UI/mapping/package verification
  belong to `.github/workflows/build-apk.yml` on Ubuntu. Its mandatory
  `--require-pdf` preflight fails instead of skipping if dependencies are absent.
- A local skip or passing source tests does not establish full verification.
  Require a passing full GitHub Actions run for the candidate before claiming
  build verification. See `docs/LOCAL_DEVELOPMENT.md`.

## Session end (required after substantial work)

1. Update `.project-memory/STATE.md` so a new agent with zero history can
   continue: what changed, what currently works, known problems,
   unfinished work, logical next step. Keep it concise and current.
2. Append history to `.project-memory/SESSION_LOG.md`; move durable
   reasoning to `DECISIONS.md` and future work to `ROADMAP.md`.
3. Update `ARCHITECTURE.md` / `PRODUCT.md` only if the implementation
   actually changed.
4. Never turn `STATE.md` into an ever-growing log.
5. Run `python3 tools/verify_project_memory.py` before committing.

Do not hardcode the current commit as `HEAD` in `STATE.md`: a commit that edits
that value necessarily creates a new hash. Record the last substantive product
commit/run when useful and tell the next agent to resolve live HEAD from Git.

## Working rules (NK QBank)

- Motto: **we do not break anything while we build something**.
- Core study flows are complete; work is refinement, polish, and hardening.
- One narrow, deterministic change per milestone.
- **Every repair carries its tests.** Before pushing, search `tools/` for each
  question ID, count, label, selector or marker you changed, including the
  `verify_*_browser.py` files that normally run only in CI. Update what they
  expect in the same change and run the ones that match. Never skip or weaken a
  check. (Owner rule, 2026-12-26: agents forget this most often.)
- `app/src/main/assets/index.html` is source: edit its markup and scripts
  directly. Never add a build step that patches it (the 62 old
  `apply_*`/`install_*`/`fix_*` patch scripts were baked in and removed on
  2026-10-12; `verify_build_pipeline.py` rejects new ones). Question data never
  lives in the page: it carries `__NK_DATA_*__` tokens that
  `tools/build_app_data.py` (the single data owner) fills in CI.
- All CSS lives in one stylesheet, `app/src/main/assets/app.css`, in cascade
  order (Geist tokens and theme first, then the legacy feature sections, each
  headed `/* ── <name> ── */`). Declarations that always lost to a Geist rule
  were removed on 2026-10-12; check computed styles before changing a rule.
- Larger script features live in `app/src/main/modules/` (one `.js` per
  feature, unit-tested on its own) and sit in the page as
  `/* @module <file> */` markers. Edit the module file; tests read the page
  through `tools/app_page.py`, which puts the modules in place, and
  `build_app_data.py` writes the assembled page in CI.
- Protected: Practice, Timed CBT, session review + navigator, Review
  Solutions + grid + Previous/Next + End Review, persistence, Home/Topics/
  Tests/Insights/More + subject switching, source-faithful renderers,
  source visuals + fullscreen zoom/pan, offline WebView operation.
- Do not revive the rejected duplicate-navigation V11 shell; do not do a
  wholesale native Compose rewrite; do not touch source visuals casually;
  keep Biochemistry isolated; keep Physiology source-PDF authoritative.
- Build order matters: `tools/verify_build_pipeline.py` enforces it; the data
  step runs after the source checks and before anything reads the generated
  page; inline-JS `node --check` runs on the filled page; packaged
  `assets/index.html` must also be checked.
- Labels are not interchangeable: **build-verified** (CI+packaged checks pass)
  ≠ **device-verified** (installed on physical Android) ≠ **accepted baseline**
  (explicit user approval). Never claim physical testing the user did not confirm.
- Prefer building over narrating; verify by execution (`python3`, `node --check`,
  `gh run view`, artifact inspection) where possible.

## File map (verified 2026-09-07, branch `v11.7-cross-device-pwa-sync`)

- `app/src/main/assets/index.html` — WebView app markup and scripts (~180 KB,
  module markers and data tokens; CI fills it to ~19 MB)
- `app/src/main/assets/app.css` — the app's only stylesheet (~810 KB source;
  the web build prunes unreachable rules)
- `app/src/main/modules/` — feature scripts included into the page
- `app/src/main/assets/*.pdf` — Anatomy / Biochemistry / Physiology sources
- `app/src/main/assets/source_visuals/` — ~420 lossless PNG display cache
- `app/src/main/assets/source_visual_metadata.js`,
  `source_visual_renderer.js`, `subjects_qbank_data.js`
- `tools/` — data builders and test/verify files; order enforced by
  `tools/verify_build_pipeline.py`; contracts by
  `tools/verify_product_contract.py` and `tools/verify_cbt_invariants.py`
- `.github/workflows/build-apk.yml` — deterministic Android + PWA pipeline
  (`Build V11.7 Android + PWA`); `engineering-gate.yml` — fast contract gate
- `data/subjects_qbank_lzma.b64.part*` — bundled subject data parts
- `data/marrow/*` + `docs/MARROW_BANK_INTEGRATION.md` — hash-verified Marrow pilot data and canonical multi-bank expansion runbook

## Harness adapters (thin only)

Committed adapters for harnesses that do not reliably discover root
`AGENTS.md`: `CLAUDE.md`, `GEMINI.md`, `.cursorrules`,
`.cursor/rules/project-memory.mdc`, and `.github/copilot-instructions.md`.
Each must remain a thin pointer such as:

> Read `AGENTS.md` and `.project-memory/STATE.md` first; canonical memory lives
> in `.project-memory/`; the repository is the source of truth.

Do not copy product/architecture/roadmap content into adapters.

<!-- V11.7_DEPLOYMENT_HANDOFF_2026-09-07 -->
## V11.7 deployment handoff — 2026-09-07

- Active candidate: `v11.7-cross-device-pwa-sync`. Physically accepted rollback baseline remains **V11.6 Content Quality** at `125d68b`; do not call V11.7 accepted until Android migration and Android↔iPad sync pass on real devices.
- Firebase/Firestore is configured and builds now report `QBANK_RUNTIME_CONFIG_OK firebase=configured`. Exact GitHub Variables: `QBANK_FIREBASE_API_KEY`, `QBANK_FIREBASE_PROJECT_ID`, `QBANK_ANATOMY_PDF_URL`. Firestore user-scoped rules and the intentionally empty composite-index set are deployed.
- Cloudflare Pages project: `nk-qbank`; canonical root: `https://nk-qbank.pages.dev`. The production release workflow sets the Direct Upload project production branch to `main` before upload. Release `d43da3dbdaa639214d676b333152654568fe5ba9` was promoted in run `36325843382`; root, `main.nk-qbank.pages.dev`, and preview `https://37799f47.nk-qbank.pages.dev` serve byte-identical builds (HTTP 200). (2026-10-16 addendum: promotions now deploy without `--branch`, so `main.nk-qbank.pages.dev` is a legacy alias frozen at the pre-Microbiology single-file build; verify production via the promoted deployment URL or the owner's Access session — see `STATE.md`.)
- Anatomy source PDF uses the configured public R2 object URL because it is ~46 MiB; Biochemistry and Physiology PDFs ship inside `build/web`.
- Physical iPad testing found and fixed two browser runtime bugs: `278b6c5` fixed the blank-screen sync bootstrap (`nkAuth` initialization timing); `7b047e5` fixed PDF.js canvas creation by avoiding a local `document` name that shadowed the DOM document.
- Latest hashed preview opens successfully on iPad. Before the production-promotion workflow change, the root `nk-qbank.pages.dev` still served the older blank production deployment. Source-PDF rendering, Anatomy/R2 CORS, final production URL, Android in-place upgrade, and full two-way sync still require physical verification.
- Remaining physical checks: install the current APK over the existing Android install without uninstalling; verify local data preservation and same-account Android/iPad sync, offline/reconnect, force-close/reopen, and sign-out/in behavior. PWA production root is current.

