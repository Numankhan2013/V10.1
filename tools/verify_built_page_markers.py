#!/usr/bin/env python3
"""The built page and its stylesheet keep every protected marker.

Reads the ~190 MB page once; the same checks as one grep per marker re-read it
from disk about sixty times and took five minutes in CI.
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    'NK_QUESTION_PRESENTATION_V1_START',
    'SOURCE_PDF_EXPLANATION_V18',
    'BIOCHEM_SOURCE_SOLUTIONS',
    'SUBJECT_SOURCE_SOLUTIONS',
    'anatomy-',
    'qbank-question-ui-v2',
    'qbank-practice-analysis-v1',
    'qbank-ui-polish-v1',
    'qbank-ui-polish-v2',
    'qbank-home-insights-polish-v1',
    'qbank-option-feedback-polish-v1',
    'qbank-practice-cleanup-v1',
    'qbank-option-hole-cleanup-v1',
    'nk-home-v4',
    'nk-home-v4-style',
    'NK_HOME_V5_FIXES',
    'nk-topics-v2',
    'openSubjectTopics',
    'resetScrollPosition',
    'requestAnimationFrame(() => window.scrollTo(0,0)',
    'nk-home-streak-header-v1',
    'nk-home-streak',
    'currentStreak()',
    'body:has(.nk-home-v4) .topbar',
    'nk-home-actions-v1',
    'Continue Practice',
    'Build a test',
    'Quick test',
    'NK_SOURCE_VISUALS_V11',
    'closeQuestionNavigator();',
    'sessionShell',
    'qb-nav-submit',
    "s.mode==='practice'",
    'nk-session-review',
    'nk-cbt-review-footer-v1',
    'review-fixed-actions',
    'nk-review-solution-grid-style',
    'nk-session-experience-v114',
    'nk-whole-app-vision-v114',
    'startAllSubjectPractice',
    'openMultiSubjectTestBuilder',
    'aria-label="NK QBank"',
    'nk-flame-svg',
    'nk-custom-study-modules-v1',
    'openStudyModuleBuilder',
    'nkSelectModuleQuestionIds',
    "route.page==='module-builder'",
    '&scale=4',
    'id="cr-grid"',
    'window.QB.openQuestionNavigator()',
    'showToast(msg,type',
    'root.innerHTML=',
    'NK_MARROW_STRUCTURED_TABLE_RENDERER_V1',
    'NK_FSRS_V6_START',
)
FORBIDDEN = (
    'id="v102-streak-layer-script"',
    'id="v102-streak-layer"',
)


def problems(text):
    return ([f'missing: {m}' for m in REQUIRED if m.encode() not in text]
            + [f'must not return: {m}' for m in FORBIDDEN if m.encode() in text])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--page', default='build/app/index.html')
    args = parser.parse_args()
    text = (ROOT / args.page).read_bytes() + b'\n' + (ROOT / 'app/src/main/assets/app.css').read_bytes()
    found = problems(text)
    if found:
        raise SystemExit('Built page markers: ' + '; '.join(found))
    print(f'BUILT_PAGE_MARKERS_OK required={len(REQUIRED)} forbidden={len(FORBIDDEN)}')


if __name__ == '__main__':
    main()
