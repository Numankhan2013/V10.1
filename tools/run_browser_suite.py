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
# Measured on GitHub runners (run 44916013445); anything unlisted is assumed quick.
MEASURED_SECONDS = {
    'tools/verify_marrow_explanation_refinement_browser.py': 331,
    'tools/capture_marrow_image_review.py': 303,
    'tools/verify_phys_final_images_browser.py': 232,
    'tools/verify_uworld_biochemistry_browser.py:--widths=390': 181,
    'tools/verify_uworld_biochemistry_browser.py:--widths=1440': 175,
    'tools/verify_uworld_biochemistry_browser.py:--widths=1194': 172,
    'tools/verify_uworld_biochemistry_browser.py:--widths=820': 171,
    'tools/verify_question_note_voice_browser.py': 130,
    'tools/verify_question_interaction_browser.py': 120,
    'tools/verify_learning_insights_browser.py': 92,
    'tools/verify_revision_desk_browser.py': 83,
    'tools/verify_refined_analysis_browser.py': 83,
    'tools/verify_question_note_media_browser.py': 81,
    'tools/verify_interaction_polish_browser.py': 77,
    'tools/verify_continue_practice_browser.py': 73,
    'tools/verify_segment_slider_browser.py': 72,
    'tools/capture_study_ui_audit.py': 72,
    'tools/verify_session_abandon_browser.py': 70,
    'tools/verify_marrow_bank_browser_v2.py': 65,
    'tools/verify_pyq_exam_journey_browser.py': 63,
    'tools/verify_review_learning_queue_browser.py': 63,
    'tools/verify_interaction_quality_browser.py': 63,
    'tools/verify_topic_continue_browser.py': 53,
    'tools/verify_submit_attempted_browser.py': 51,
    'tools/verify_scheduled_mock_ipad_browser.py': 48,
    'tools/verify_marrow_content_hygiene_browser.py': 45,
    'tools/verify_study_plan_browser.py': 45,
    'tools/verify_fsrs_rating_revision_browser.py': 44,
    'tools/verify_visual_refinement_browser.py': 43,
    'tools/verify_return_flow_browser.py': 41,
    'tools/verify_practice_correction_browser.py': 39,
    'tools/verify_preproduction_browser.py': 39,
    'tools/verify_source_viewer_browser.py': 39,
    'tools/verify_device_ui_fixes_browser.py': 37,
    'tools/verify_question_completeness_browser.py': 37,
    'tools/verify_app_clarity_browser.py': 36,
    'tools/verify_study_flow_browser.py': 32,
    'tools/verify_study_journey_browser.py': 31,
    'tools/verify_prepladder_qbank_browser.py': 27,
    'tools/verify_pwa_update_browser.py': 27,
    'tools/verify_microbiology_marrow_browser.py': 26,
    'tools/verify_bank_aware_cbt_builder_browser.py': 24,
    'tools/verify_question_notes_browser.py': 21,
    'tools/verify_question_search_browser.py': 21,
    'tools/verify_prepladder_pathology_browser.py': 21,
    'tools/verify_prepladder_pharmacology_browser.py': 21,
    'tools/verify_recall_dock_browser.py': 18,
    'tools/verify_progress_store_browser.py': 18,
    'tools/verify_review_dues_browser.py': 16,
    'tools/verify_cbt_result_analysis_browser.py': 16,
    'tools/verify_question_presentation_browser.py': 15,
    'tools/verify_question_highlights_browser.py': 15,
    'tools/verify_marrow_physio_ch11_q001_q006_browser.py': 15,
    'tools/verify_prepladder_microbiology_browser.py': 15,
    'tools/verify_marrow_structured_table_browser.py': 15,
    'tools/verify_prepladder_visuals_browser.py': 15,
    'tools/verify_prepladder_physiology_browser.py': 14,
    'tools/verify_prepladder_anatomy_browser.py': 13,
    'tools/verify_prepladder_biochemistry_browser.py': 13,
    'tools/verify_marrow_anatomy_ch07_q010_browser.py': 13,
    'tools/verify_marrow_anatomy_ch07_q019_browser.py': 12,
    'tools/verify_marrow_anatomy_ch06_q018_browser.py': 11,
    'tools/verify_marrow_anatomy_ch06_q002_browser.py': 11,
    'tools/verify_not_studied_browser.py': 7,
}
DEFAULT_SECONDS = 25


def estimate_seconds(entry):
    if entry in MEASURED_SECONDS:
        return MEASURED_SECONDS[entry]
    script = entry.split(':')[0]
    return MEASURED_SECONDS.get(script, DEFAULT_SECONDS)


WEBKIT_SCRIPTS = {
    'tools/verify_device_ui_fixes_browser.py',
    'tools/verify_scheduled_mock_ipad_browser.py',
}


def shard_scripts(scripts, shard, shards):
    """Greedy longest-processing-time assignment, pinning WebKit scripts together."""
    buckets = [[] for _ in range(shards)]
    loads = [0] * shards
    pinned = [entry for entry in scripts if entry.split(':')[0] in WEBKIT_SCRIPTS]
    rest = [entry for entry in scripts if entry.split(':')[0] not in WEBKIT_SCRIPTS]
    for entry in sorted(pinned, key=lambda item: (-estimate_seconds(item), item)):
        buckets[shards - 1].append(entry)
        loads[shards - 1] += estimate_seconds(entry)
    for entry in sorted(rest, key=lambda item: (-estimate_seconds(item), item)):
        idx = min(range(shards), key=lambda i: (loads[i], len(buckets[i]), i))
        buckets[idx].append(entry)
        loads[idx] += estimate_seconds(entry)
    return buckets[shard], loads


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
    parser.add_argument('--shard', type=int, default=None, help='0-based shard index')
    parser.add_argument('--shards', type=int, default=1, help='Total number of shards')
    args = parser.parse_args()
    unique = list(dict.fromkeys(args.scripts))
    missing = [entry for entry in unique if not (ROOT / entry.split(':')[0]).is_file()]
    if missing:
        raise SystemExit('Missing browser verifiers: ' + ', '.join(missing))
    if args.shards < 1:
        raise SystemExit('--shards must be >= 1')
    if args.shard is not None:
        if not (0 <= args.shard < args.shards):
            raise SystemExit(f'--shard must be in [0, {args.shards - 1}]')
        queue, loads = shard_scripts(unique, args.shard, args.shards)
        print(f'Shard {args.shard + 1}/{args.shards}: {len(queue)}/{len(unique)} verifiers (est. {loads[args.shard]}s across loads {loads})', flush=True)
    else:
        queue = sorted(unique, key=lambda entry: (-estimate_seconds(entry), entry))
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
    label = f'shard {args.shard + 1}/{args.shards}: ' if args.shard is not None else ''
    print(f'\nBrowser suite {label}{len(queue) - len(failed)}/{len(queue)} passed in {time.monotonic() - started:.0f}s with {args.jobs} workers')
    for seconds, script, code in sorted(timings, reverse=True):
        print(f'  {seconds:6.0f}s  {"ok  " if code == 0 else "FAIL"}  {script}')
    if failed:
        print('\nFAILED: ' + ', '.join(failed))
        sys.exit(1)
    print('BROWSER_SUITE_OK')


if __name__ == '__main__':
    main()
