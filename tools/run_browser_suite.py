#!/usr/bin/env python3
"""Run independent browser verifiers concurrently and fail if any of them fails.

Every verifier serves build/web on its own ephemeral port and writes to its own
build/ output folder, so they are safe to run side by side. Each verifier's
output is buffered and printed as one block when it finishes, slowest first in
the queue so the pool drains evenly.
"""
import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Seconds measured on GitHub runners (2026-12-26). They only balance the work:
# an unlisted verifier still runs, and counts as DEFAULT_SECONDS.
DEFAULT_SECONDS = 30
SECONDS = {
    'tools/capture_marrow_image_review.py:--part=1/2': 156,
    'tools/capture_marrow_image_review.py:--part=2/2': 156,
    'tools/verify_marrow_explanation_refinement_browser.py:--width=390': 155,
    'tools/verify_marrow_explanation_refinement_browser.py:--width=820': 155,
    'tools/verify_question_note_voice_browser.py': 131,
    'tools/verify_question_interaction_browser.py': 122,
    'tools/verify_phys_final_images_browser.py:--size=phone': 122,
    'tools/verify_phys_final_images_browser.py:--size=tablet': 122,
    'tools/verify_learning_insights_browser.py': 95,
    'tools/verify_revision_desk_browser.py': 88,
    'tools/verify_refined_analysis_browser.py': 85,
    'tools/verify_question_note_media_browser.py': 82,
    'tools/verify_interaction_polish_browser.py': 77,
    'tools/verify_session_abandon_browser.py': 74,
    'tools/verify_continue_practice_browser.py': 74,
    'tools/verify_segment_slider_browser.py': 73,
    'tools/capture_study_ui_audit.py': 72,
    'tools/verify_marrow_bank_browser_v2.py': 68,
    'tools/verify_pyq_exam_journey_browser.py': 64,
    'tools/verify_interaction_quality_browser.py': 63,
    'tools/verify_review_learning_queue_browser.py': 63,
    'tools/verify_uworld_biochemistry_browser.py:--widths=390': 60,
    'tools/verify_uworld_biochemistry_browser.py:--widths=820': 60,
    'tools/verify_uworld_biochemistry_browser.py:--widths=1194': 60,
    'tools/verify_uworld_biochemistry_browser.py:--widths=1440': 60,
    'tools/verify_submit_attempted_browser.py': 53,
    'tools/verify_topic_continue_browser.py': 52,
    'tools/verify_study_plan_browser.py': 52,
    'tools/verify_scheduled_mock_ipad_browser.py': 46,
    'tools/verify_fsrs_rating_revision_browser.py': 45,
    'tools/verify_return_flow_browser.py': 42,
    'tools/verify_visual_refinement_browser.py': 42,
    'tools/verify_uworld_workspace_browser.py:--widths=820,1440': 41,
    'tools/verify_uworld_workspace_browser.py:--widths=390,1194': 40,
    'tools/verify_source_viewer_browser.py': 40,
    'tools/verify_preproduction_browser.py': 39,
    'tools/verify_marrow_content_hygiene_browser.py': 39,
    'tools/verify_app_clarity_browser.py': 38,
    'tools/verify_device_ui_fixes_browser.py': 38,
    'tools/verify_question_completeness_browser.py': 37,
    'tools/verify_practice_correction_browser.py': 35,
    'tools/verify_study_flow_browser.py': 34,
    'tools/verify_study_journey_browser.py': 32,
}


def cost(entry):
    return SECONDS.get(entry, DEFAULT_SECONDS)


def share(entries, shard, shards):
    """The entries this machine runs: slowest first, each to the least busy machine."""
    piles = [[0, index, []] for index in range(shards)]
    for entry in sorted(entries, key=lambda e: (-cost(e), e)):
        pile = min(piles)
        pile[0] += cost(entry)
        pile[2].append(entry)
    return piles[shard - 1][2]


def run(entry, timeout):
    # "tools/x.py:--flag=value" passes arguments, so one slow verifier can be split.
    script, *extra = entry.split(':')
    started = time.monotonic()
    try:
        done = subprocess.run([sys.executable, script, *extra], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        code, out = done.returncode, done.stdout + done.stderr
    except subprocess.TimeoutExpired as error:
        code, out = 124, f'{error.stdout or ""}{error.stderr or ""}\nTIMED OUT after {timeout}s'
    return entry, code, out, time.monotonic() - started


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scripts', nargs='+')
    parser.add_argument('--jobs', type=int, default=int(os.environ.get('NK_BROWSER_JOBS') or min(4, os.cpu_count() or 2)))
    parser.add_argument('--timeout', type=int, default=900)
    parser.add_argument('--shard', default='1/1', help='K/N: run only machine K\'s share of the list')
    args = parser.parse_args()
    shard, shards = map(int, args.shard.split('/'))
    if not 1 <= shard <= shards:
        raise SystemExit('Shard must be between 1 and ' + str(shards))
    missing = [entry for entry in args.scripts if not (ROOT / entry.split(':')[0]).is_file()]
    if missing:
        raise SystemExit('Missing browser verifiers: ' + ', '.join(missing))
    queue = share(dict.fromkeys(args.scripts), shard, shards)
    print(f'Machine {shard} of {shards}: {len(queue)} of {len(dict.fromkeys(args.scripts))} verifiers', flush=True)
    group = os.environ.get('GITHUB_ACTIONS') == 'true'
    failed, timings, started = [], [], time.monotonic()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for future in as_completed([pool.submit(run, script, args.timeout) for script in queue]):
            script, code, out, seconds = future.result()
            timings.append((seconds, script, code))
            title = f'{"PASS" if code == 0 else "FAIL"} {script} ({seconds:.0f}s)'
            print(f'::group::{title}' if group else f'===== {title}', flush=True)
            print(out.rstrip(), flush=True)
            if group:
                print('::endgroup::', flush=True)
            if code:
                failed.append(script)
                if group:
                    print(f'::error title=Browser verifier failed::{script} exited {code}', flush=True)
    print(f'\nBrowser suite: {len(queue) - len(failed)}/{len(queue)} passed in {time.monotonic() - started:.0f}s with {args.jobs} workers')
    for seconds, script, code in sorted(timings, reverse=True):
        print(f'  {seconds:6.0f}s  {"ok  " if code == 0 else "FAIL"}  {script}')
    if failed:
        print('\nFAILED: ' + ', '.join(failed))
        sys.exit(1)
    print('BROWSER_SUITE_OK')


if __name__ == '__main__':
    main()
