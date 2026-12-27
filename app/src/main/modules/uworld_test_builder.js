/* NK_UWORLD_TEST_BUILDER_V1_START
 * Dedicated UWorld Create Test flow: subject-pooled mixed tests with
 * balanced water-filling or proportional stratified sampling, anti-clump
 * interleaving, and zero forked quiz engines (delegates to startSession).
 */
(function () {
  'use strict';

  const NK_UWT_MAX_COUNT = 100;
  const NK_UWT_PRESETS = [5, 10, 20, 30, 40];
  const NK_UWT_PACES = [60, 90, 120];
  const NK_UWT_DEFAULT_PACE = 90;

  const nkUwtDraft = {
    mode: 'tutor',        // 'tutor' | 'timed'
    pool: 'unused',       // 'unused' | 'incorrect' | 'marked' | 'all' | 'flagged'
    strategy: 'balanced', // 'balanced' | 'proportional'
    count: 20,
    secondsPerQuestion: NK_UWT_DEFAULT_PACE,
    selected: [],         // array of collection record.subject strings
    chosen: null,         // the learner's own subjects and count, kept while a pool cannot show them
    chosenCount: null,
    initialized: false,
    search: '',
    sort: 'az',           // 'az' | 'available' | 'weakest'
    mixSeed: 1,
    showBreakdown: false
  };

  function nkUwtRng(seed) {
    let t = (Number(seed) >>> 0) || 1;
    return function () {
      t = (t + 0x6D2B79F5) >>> 0;
      let r = Math.imul(t ^ (t >>> 15), 1 | t);
      r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
      return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
    };
  }

  function nkUwtFreshSeed() {
    if (typeof crypto !== 'undefined' && typeof crypto.getRandomValues === 'function') {
      const a = new Uint32Array(1);
      crypto.getRandomValues(a);
      return (a[0] >>> 0) || 1;
    }
    return ((Math.random() * 0xFFFFFFFF) >>> 0) || 1;
  }

  function nkUwtShuffle(items, rng) {
    const arr = items.slice();
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      const tmp = arr[i];
      arr[i] = arr[j];
      arr[j] = tmp;
    }
    return arr;
  }

  /**
   * Allocate `count` questions across non-empty subject buckets.
   * - balanced: max-min fair water-filling (|alloc[i]-alloc[j]| <= 1 for uncapped buckets).
   * - proportional: Hamilton largest-remainder method weighted by bucket capacity.
   * Returns array of integers summing to min(count, sum(caps)).
   */
  function nkUwtAllocate(buckets, targetCount, strategy, seed) {
    const caps = buckets.map(b => Math.max(0, Number(b.cap != null ? b.cap : (b.items ? b.items.length : 0))));
    const totalCap = caps.reduce((s, c) => s + c, 0);
    const target = Math.max(0, Math.min(Math.floor(Number(targetCount) || 0), totalCap));
    const alloc = caps.map(() => 0);
    if (!target || !buckets.length) return alloc;
    const rng = typeof seed === 'function' ? seed : nkUwtRng(seed || 1);

    if (strategy === 'proportional') {
      const exact = caps.map(c => (c / totalCap) * target);
      let assigned = 0;
      const order = [];
      for (let i = 0; i < caps.length; i++) {
        const base = Math.min(caps[i], Math.floor(exact[i]));
        alloc[i] = base;
        assigned += base;
        order.push({ i, rem: exact[i] - Math.floor(exact[i]), tie: rng() });
      }
      let left = target - assigned;
      order.sort((a, b) => (b.rem - a.rem) || (b.tie - a.tie));
      let guard = 0;
      while (left > 0 && guard++ < totalCap + caps.length) {
        let progressed = false;
        for (let k = 0; k < order.length && left > 0; k++) {
          const idx = order[k].i;
          if (alloc[idx] < caps[idx]) {
            alloc[idx]++;
            left--;
            progressed = true;
          }
        }
        if (!progressed) break;
      }
      return alloc;
    }

    // Default: fair equal-share water-filling.
    let remaining = target;
    while (remaining > 0) {
      const active = [];
      for (let i = 0; i < caps.length; i++) {
        if (alloc[i] < caps[i]) active.push(i);
      }
      if (!active.length) break;
      const share = Math.floor(remaining / active.length);
      if (share >= 1) {
        let moved = 0;
        for (let k = 0; k < active.length; k++) {
          const i = active[k];
          const add = Math.min(share, caps[i] - alloc[i]);
          alloc[i] += add;
          remaining -= add;
          moved += add;
        }
        if (!moved) break;
      } else {
        const shuffled = nkUwtShuffle(active, rng).sort((a, b) => alloc[a] - alloc[b]);
        for (let k = 0; k < remaining && k < shuffled.length; k++) {
          alloc[shuffled[k]]++;
        }
        remaining = 0;
      }
    }
    return alloc;
  }

  /**
   * Interleave picked groups round-robin with shuffled rounds so questions from
   * the same subject rarely appear back-to-back.
   */
  function nkUwtInterleave(groups, seed) {
    const rng = typeof seed === 'function' ? seed : nkUwtRng(seed || 1);
    const active = groups.filter(g => g && g.items && g.items.length > 0);
    const maxLen = active.reduce((m, g) => Math.max(m, g.items.length), 0);
    const out = [];
    let lastKey = null;
    for (let r = 0; r < maxLen; r++) {
      const round = [];
      for (let i = 0; i < active.length; i++) {
        if (r < active[i].items.length) round.push({ key: active[i].key, item: active[i].items[r] });
      }
      const mixed = nkUwtShuffle(round, rng);
      if (mixed.length > 1 && lastKey !== null && mixed[0].key === lastKey) {
        const swap = mixed[0];
        mixed[0] = mixed[1];
        mixed[1] = swap;
      }
      for (let k = 0; k < mixed.length; k++) {
        out.push(mixed[k].item);
        lastKey = mixed[k].key;
      }
    }
    return out;
  }

  function nkUwtSample(buckets, count, strategy, seed) {
    const rng = nkUwtRng(seed || nkUwtFreshSeed());
    const nonEmpty = buckets.filter(b => b.items && b.items.length > 0);
    const alloc = nkUwtAllocate(nonEmpty, count, strategy, rng);
    const picked = nonEmpty.map((b, i) => ({
      key: b.key,
      label: b.label,
      items: nkUwtShuffle(b.items, rng).slice(0, alloc[i])
    })).filter(g => g.items.length > 0);
    return {
      questions: nkUwtInterleave(picked, rng),
      allocation: nonEmpty.map((b, i) => ({ key: b.key, label: b.label, count: alloc[i], cap: b.items.length }))
    };
  }

  // Expose pure algorithm helpers for standalone Node tests.
  if (typeof window !== 'undefined') {
    window.NK_UWT_ALGO = {
      allocate: nkUwtAllocate,
      interleave: nkUwtInterleave,
      sample: nkUwtSample,
      shuffle: nkUwtShuffle
    };
  }

  function nkUwtCollections() {
    if (typeof NK_UWORLD_COLLECTIONS !== 'undefined' && Array.isArray(NK_UWORLD_COLLECTIONS)) {
      return NK_UWORLD_COLLECTIONS;
    }
    return [];
  }

  function nkUwtEligibleQuestions(record) {
    if (!record || !Array.isArray(record.questions)) return [];
    if (typeof nkUworldAvailable === 'function') return nkUworldAvailable(record);
    if (typeof nkUworldEligible === 'function') return record.questions.filter(nkUworldEligible);
    return record.questions;
  }

  function nkUwtActiveAttempts(qid) {
    const key = String(qid);
    if (typeof nkFsrsActiveAttempts === 'function') return nkFsrsActiveAttempts(key);
    const raw = (typeof state !== 'undefined' && state?.attempts?.[key]) || [];
    return Array.isArray(raw) ? raw.filter(a => a && !a.isUndo && !a.isRatingRevision) : [];
  }

  function nkUwtIsFlagged(qid) {
    return typeof nkNsIsFlagged === 'function' ? Boolean(nkNsIsFlagged(qid)) : Boolean(typeof state !== 'undefined' && state?.notStudied?.[String(qid)]?.on === true);
  }

  function nkUwtIsMarked(qid) {
    return Boolean(typeof state !== 'undefined' && state?.bookmarks?.[String(qid)]);
  }

  function nkUwtQuestionStatus(q) {
    const flagged = nkUwtIsFlagged(q.id);
    const active = nkUwtActiveAttempts(q.id);
    const last = active.length ? active[active.length - 1] : null;
    const marked = nkUwtIsMarked(q.id);
    return {
      flagged,
      answered: Boolean(last),
      correct: Boolean(last && last.correct === true),
      incorrect: Boolean(last && last.correct === false),
      marked
    };
  }

  function nkUwtPoolsForRecord(record) {
    const qs = nkUwtEligibleQuestions(record);
    const pools = { unused: [], incorrect: [], marked: [], all: [], flagged: [] };
    let answered = 0, correct = 0;
    for (let i = 0; i < qs.length; i++) {
      const q = qs[i];
      const st = nkUwtQuestionStatus(q);
      if (st.flagged) {
        pools.flagged.push(q);
        continue;
      }
      pools.all.push(q);
      if (!st.answered) pools.unused.push(q);
      else {
        answered++;
        if (st.correct) correct++;
        if (st.incorrect) pools.incorrect.push(q);
      }
      if (st.marked) pools.marked.push(q);
    }
    return {
      record,
      subject: String(record.subject || ''),
      label: String(record.collection || record.subject || '').replace(/^UWorld\s*·\s*/i, ''),
      eligible: qs.length,
      answered,
      correct,
      pct: answered ? Math.round((correct / answered) * 100) : null,
      pools
    };
  }

  function nkUwtAllStats() {
    const cols = nkUwtCollections();
    const rows = cols.map(nkUwtPoolsForRecord);
    const totals = { total: 0, unused: 0, incorrect: 0, marked: 0, all: 0, flagged: 0, answered: 0, correct: 0 };
    rows.forEach(r => {
      totals.total += r.eligible;
      totals.unused += r.pools.unused.length;
      totals.incorrect += r.pools.incorrect.length;
      totals.marked += r.pools.marked.length;
      totals.all += r.pools.all.length;
      totals.flagged += r.pools.flagged.length;
      totals.answered += r.answered;
      totals.correct += r.correct;
    });
    totals.pct = totals.answered ? Math.round((totals.correct / totals.answered) * 100) : null;
    return { rows, totals };
  }

  function nkUwtPoolLabel(pool) {
    return ({ unused: 'Unused', incorrect: 'Incorrect', marked: 'Marked', all: 'All', flagged: 'Not studied' })[pool] || 'Unused';
  }

  function nkUwtIcon(name, size) {
    const s = size || 18;
    const paths = {
      check: '<path d="M5 12.5 9.5 17 19 7.5" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
      plus: '<path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/>',
      minus: '<path d="M5 12h14" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/>',
      shuffle: '<path d="M16 3h5v5M4 20 21 3M21 16v5h-5M15 15l6 6M4 4l5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
      clock: '<circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M12 7v5l3 2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
      layers: '<path d="m12 3 9 4.5-9 4.5-9-4.5L12 3Zm-9 9 9 4.5 9-4.5M3 16.5l9 4.5 9-4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
      search: '<circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="m20 20-3.5-3.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
      back: '<path d="m15 18-6-6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
      arrow: '<path d="M5 12h14m-6-6 6 6-6 6" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    };
    return `<svg width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true">${paths[name] || ''}</svg>`;
  }

  function nkUwtFormatClock(totalSec) {
    const s = Math.max(0, Math.round(totalSec));
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const r = s % 60;
    if (h) return `${h}h ${m}m`;
    if (r) return `${m}m ${r}s`;
    return `${m} min`;
  }

  function nkUwtEnsureDraft() {
    const { rows, totals } = nkUwtAllStats();
    const validSet = new Set(rows.map(r => r.subject));
    nkUwtDraft.selected = nkUwtDraft.selected.filter(s => validSet.has(s));
    if (nkUwtDraft.pool === 'flagged' && !totals.flagged) nkUwtDraft.pool = 'unused';
    if (!nkUwtDraft.initialized) {
      nkUwtDraft.selected = rows.filter(r => r.pools[nkUwtDraft.pool].length > 0).map(r => r.subject);
      nkUwtDraft.initialized = true;
      nkUwtDraft.mixSeed = nkUwtFreshSeed();
    }
    return { rows, totals };
  }

  function nkUwtPlan(rows) {
    const pool = nkUwtDraft.pool;
    const selectedSet = new Set(nkUwtDraft.selected);
    const buckets = rows
      .filter(r => selectedSet.has(r.subject) && r.pools[pool].length > 0)
      .map(r => ({ key: r.subject, label: r.label, items: r.pools[pool] }));
    const available = buckets.reduce((s, b) => s + b.items.length, 0);
    const maxCount = Math.min(NK_UWT_MAX_COUNT, available);
    const count = maxCount > 0 ? Math.max(1, Math.min(Math.floor(Number(nkUwtDraft.count) || 1), maxCount)) : 0;
    const allocList = count > 0 ? nkUwtAllocate(buckets, count, nkUwtDraft.strategy, nkUwtDraft.mixSeed) : [];
    const allocMap = new Map();
    buckets.forEach((b, i) => allocMap.set(b.key, allocList[i] || 0));
    const activeAlloc = buckets.map((b, i) => ({ key: b.key, label: b.label, count: allocList[i] || 0, cap: b.items.length })).filter(a => a.count > 0);
    return { buckets, available, maxCount, count, allocMap, activeAlloc };
  }

  function nkUwtDistributionText(plan) {
    if (!plan.activeAlloc.length || !plan.count) return 'Select subjects to preview your question mix.';
    const n = plan.activeAlloc.length;
    if (n === 1) return `All ${plan.count} from ${plan.activeAlloc[0].label}`;
    const counts = plan.activeAlloc.map(a => a.count);
    const min = Math.min(...counts), max = Math.max(...counts);
    if (nkUwtDraft.strategy === 'balanced') {
      if (min === max) return `Equal split: ${min} each across ${n} subjects`;
      const high = counts.filter(c => c === max).length;
      const low = counts.filter(c => c === min).length;
      if (high + low === n) return `Balanced: ${high} ${high === 1 ? 'gets' : 'get'} ${max}, ${low} ${low === 1 ? 'gets' : 'get'} ${min}`;
      return `Balanced (${min}–${max} per subject, capped by pool)`;
    }
    return `Weighted by pool size (${min}–${max} per subject)`;
  }

  function nkUwtSortedRows(rows) {
    const pool = nkUwtDraft.pool;
    const q = nkUwtDraft.search.trim().toLowerCase();
    const filtered = q ? rows.filter(r => r.label.toLowerCase().includes(q)) : rows.slice();
    filtered.sort((a, b) => {
      if (nkUwtDraft.sort === 'available') {
        return (b.pools[pool].length - a.pools[pool].length) || a.label.localeCompare(b.label);
      }
      if (nkUwtDraft.sort === 'weakest') {
        const pa = a.pct === null ? 101 : a.pct;
        const pb = b.pct === null ? 101 : b.pct;
        return (pa - pb) || (b.pools.incorrect.length - a.pools.incorrect.length) || a.label.localeCompare(b.label);
      }
      return a.label.localeCompare(b.label);
    });
    return filtered;
  }

  function nkUwtRecentTests() {
    const tests = Array.isArray(typeof state !== 'undefined' ? state?.tests : null) ? state.tests : [];
    return tests
      .filter(t => t && !t.noResult && (t.originRoute === 'uworld' || t.uworldTestMeta || /^UWorld\s+(?:·|Incorrect|Marked|Not studied|Unused)\b/.test(String(t.title || ''))))
      .slice()
      .sort((a, b) => Number(b.createdAt || 0) - Number(a.createdAt || 0))
      .slice(0, 4);
  }

  function nkUwtHubMarkup() {
    const { totals } = nkUwtAllStats();
    const done = totals.answered;
    const denom = totals.all || totals.total;
    const correctPct = denom ? (totals.correct / denom) * 100 : 0;
    const wrongPct = denom ? ((done - totals.correct) / denom) * 100 : 0;
    const recent = nkUwtRecentTests();
    const recentHtml = recent.length ? `<section class="nk-uwt-recent" aria-label="Recent UWorld tests"><div class="nk-uwt-section-head"><h3>Recent tests</h3><span>${recent.length}</span></div><div class="nk-uwt-recent-list">${recent.map(t => {
      const score = t.total ? Math.round((Number(t.correct || 0) / Number(t.total)) * 100) : 0;
      const kind = t.kind === 'practice' ? 'Tutor' : 'Timed';
      const idArg = esc(JSON.stringify(String(t.id)));
      return `<button type="button" class="nk-uwt-recent-row" onclick="window.QB.openTest(${idArg})"><span class="nk-uwt-recent-copy"><strong>${esc(t.title || 'UWorld test')}</strong><small>${kind} · ${fmtNum(t.total || 0)} Q · ${esc(fmtDate(t.createdAt, false))}</small></span><span class="nk-uwt-recent-score">${score}%</span></button>`;
    }).join('')}</div></section>` : '';

    return `<section class="nk-uwt-hub" aria-label="UWorld test builder">
      <div class="nk-uwt-hub-head">
        <div class="nk-uwt-hub-stat">
          <strong>${fmtNum(totals.unused)}</strong>
          <span>unused of ${fmtNum(denom)}${totals.flagged ? ` · ${fmtNum(totals.flagged)} not studied` : ''}</span>
        </div>
        <button type="button" class="nk-uwt-cta" onclick="window.QB.nkUwtOpen()">${nkUwtIcon('plus', 17)}<span>Create test</span></button>
      </div>
      <div class="nk-uwt-meter" role="img" aria-label="${fmtNum(totals.correct)} correct, ${fmtNum(done - totals.correct)} incorrect, ${fmtNum(totals.unused)} unused">
        <i class="is-correct" style="width:${correctPct.toFixed(2)}%"></i>
        <i class="is-wrong" style="width:${wrongPct.toFixed(2)}%"></i>
      </div>
      <div class="nk-uwt-metrics">
        <div><b>${fmtNum(totals.correct)}</b><span>Correct</span></div>
        <div><b>${fmtNum(totals.incorrect)}</b><span>Incorrect</span></div>
        <div><b>${fmtNum(totals.marked)}</b><span>Marked</span></div>
        <div><b>${totals.pct === null ? '—' : totals.pct + '%'}</b><span>Accuracy</span></div>
      </div>
      <div class="nk-uwt-quick">
        <button type="button" class="nk-uwt-quick-pill" ${totals.unused ? '' : 'disabled'} onclick="window.QB.nkUwtQuickStart('unused',10)">${nkUwtIcon('shuffle', 14)}<span>Random 10</span></button>
        <button type="button" class="nk-uwt-quick-pill" ${totals.unused ? '' : 'disabled'} onclick="window.QB.nkUwtQuickStart('unused',20)">${nkUwtIcon('shuffle', 14)}<span>Random 20</span></button>
        <button type="button" class="nk-uwt-quick-pill is-incorrect" ${totals.incorrect ? '' : 'disabled'} onclick="window.QB.nkUwtQuickStart('incorrect',20)"><span>Incorrect (${fmtNum(totals.incorrect)})</span></button>
      </div>
    </section>${recentHtml}`;
  }

  function nkUwtSubjectCardMarkup(r, pool, selected, allocCount, maxAlloc) {
    const avail = r.pools[pool].length;
    const disabled = avail === 0;
    const sharePct = maxAlloc > 0 && selected && allocCount > 0 ? Math.max(8, Math.round((allocCount / maxAlloc) * 100)) : 0;
    const subjArg = esc(JSON.stringify(r.subject));
    const subMeta = pool === 'incorrect'
      ? `${fmtNum(avail)} to review`
      : r.pct !== null
        ? `${r.pct}% accuracy · ${fmtNum(r.answered)}/${fmtNum(r.eligible)}`
        : `${fmtNum(r.eligible)} total`;
    return `<button type="button" role="checkbox" aria-checked="${selected ? 'true' : 'false'}" class="nk-uwt-subj${selected ? ' is-selected' : ''}${disabled ? ' is-empty' : ''}" data-uwt-subj="${esc(r.subject)}" ${disabled ? 'aria-disabled="true"' : ''} onclick="window.QB.nkUwtToggleSubject(${subjArg})">
      <span class="nk-uwt-check" aria-hidden="true">${nkUwtIcon('check', 12)}</span>
      <span class="nk-uwt-subj-copy">
        <strong>${esc(r.label)}</strong>
        <small>${esc(subMeta)}</small>
      </span>
      <span class="nk-uwt-subj-right">
        <b class="nk-uwt-avail">${fmtNum(avail)}</b>
        <span class="nk-uwt-alloc" ${selected && allocCount > 0 ? '' : 'hidden'}>+${allocCount}</span>
      </span>
      <span class="nk-uwt-subj-bar" aria-hidden="true"><i style="width:${sharePct}%"></i></span>
    </button>`;
  }

  function nkUwtBreakdownMarkup(plan) {
    if (!plan.activeAlloc.length) return '';
    const chips = plan.activeAlloc.map(a => `<span class="nk-uwt-break-chip"><span>${esc(a.label)}</span><b>${a.count}</b></span>`).join('');
    return `<div class="nk-uwt-breakdown">${chips}</div>`;
  }

  function nkUwtLaunchInner(plan) {
    const timed = nkUwtDraft.mode === 'timed';
    const disabled = plan.count <= 0;
    const meta = disabled
      ? (nkUwtDraft.selected.length ? `No ${nkUwtPoolLabel(nkUwtDraft.pool).toLowerCase()} questions in selected subjects` : 'Select at least 1 subject')
      : `${timed ? `Timed · ${nkUwtFormatClock(plan.count * nkUwtDraft.secondsPerQuestion)}` : 'Tutor · Untimed'} · ${nkUwtPoolLabel(nkUwtDraft.pool)}`;
    const btnText = disabled ? (nkUwtDraft.selected.length ? 'No questions available' : 'Select a subject') : `Start ${plan.count}-question test`;
    return `<div class="nk-uwt-launch-summary">
      <strong>${plan.count} ${plan.count === 1 ? 'question' : 'questions'} · ${plan.activeAlloc.length} ${plan.activeAlloc.length === 1 ? 'subject' : 'subjects'}</strong>
      <small>${esc(meta)}</small>
    </div>
    <button type="button" class="nk-uwt-start" ${disabled ? 'disabled' : ''} onclick="window.QB.nkUwtStart()">${esc(btnText)}${disabled ? '' : nkUwtIcon('arrow', 16)}</button>`;
  }

  function nkUworldCreatePage() {
    const { rows, totals } = nkUwtEnsureDraft();
    const pool = nkUwtDraft.pool;
    const plan = nkUwtPlan(rows);
    const ordered = nkUwtSortedRows(rows);
    const selectedSet = new Set(nkUwtDraft.selected);
    const maxAlloc = plan.activeAlloc.reduce((m, a) => Math.max(m, a.count), 0);

    const poolItems = [
      { id: 'unused', label: 'Unused', count: totals.unused },
      { id: 'incorrect', label: 'Incorrect', count: totals.incorrect },
      { id: 'marked', label: 'Marked', count: totals.marked },
      { id: 'all', label: 'All', count: totals.all }
    ];
    if (totals.flagged > 0) poolItems.push({ id: 'flagged', label: 'Not studied', count: totals.flagged });

    const presetsHtml = NK_UWT_PRESETS.map(n => {
      const dis = n > plan.maxCount;
      return `<button type="button" class="nk-uwt-preset${plan.count === n ? ' is-active' : ''}" data-uwt-preset="${n}" ${dis ? 'disabled' : ''} onclick="window.QB.nkUwtSetCount(${n})">${n}</button>`;
    }).join('') + `<button type="button" class="nk-uwt-preset${plan.maxCount > 0 && plan.count === plan.maxCount && !NK_UWT_PRESETS.includes(plan.maxCount) ? ' is-active' : ''}" data-uwt-preset="max" ${plan.maxCount ? '' : 'disabled'} onclick="window.QB.nkUwtSetCount(${Math.max(1, plan.maxCount)})">Max${plan.maxCount ? ` (${plan.maxCount})` : ''}</button>`;

    const body = `<div class="nk-app-v114 nk-uwt-page" role="region" aria-label="Create UWorld Test">
      <button type="button" class="nk-back-link" aria-label="Back to My UWorld" onclick="window.QB.nav('uworld')">${nkUwtIcon('back', 18)} My UWorld</button>
      <header class="nk-uwt-header">
        <h1>Create Test</h1>
        <span class="nk-uwt-header-pool" data-uwt-total>${fmtNum(plan.available)} available</span>
      </header>

      <div class="nk-uwt-layout">
        <div class="nk-uwt-main">
          <section class="nk-uwt-section" aria-label="Test and question mode">
            <div class="nk-uwt-control-row">
              <div class="nk-uwt-field">
                <span class="nk-uwt-label">Test mode</span>
                <div class="nk-uwt-seg" role="radiogroup" aria-label="Test mode">
                  <button type="button" role="radio" aria-checked="${nkUwtDraft.mode === 'tutor'}" data-uwt-mode="tutor" class="${nkUwtDraft.mode === 'tutor' ? 'is-active' : ''}" onclick="window.QB.nkUwtSetMode('tutor')">Tutor</button>
                  <button type="button" role="radio" aria-checked="${nkUwtDraft.mode === 'timed'}" data-uwt-mode="timed" class="${nkUwtDraft.mode === 'timed' ? 'is-active' : ''}" onclick="window.QB.nkUwtSetMode('timed')">Timed</button>
                </div>
              </div>
              <div class="nk-uwt-field nk-uwt-pace-field" data-uwt-pace-wrap ${nkUwtDraft.mode === 'timed' ? '' : 'hidden'}>
                <span class="nk-uwt-label">Pace</span>
                <div class="nk-uwt-seg is-compact" role="radiogroup" aria-label="Seconds per question">
                  ${NK_UWT_PACES.map(sec => `<button type="button" role="radio" aria-checked="${nkUwtDraft.secondsPerQuestion === sec}" data-uwt-pace="${sec}" class="${nkUwtDraft.secondsPerQuestion === sec ? 'is-active' : ''}" onclick="window.QB.nkUwtSetPace(${sec})">${sec}s/Q</button>`).join('')}
                </div>
              </div>
            </div>

            <div class="nk-uwt-field">
              <span class="nk-uwt-label">Question pool</span>
              <div class="nk-uwt-pool-pills" role="radiogroup" aria-label="Question pool">
                ${poolItems.map(p => `<button type="button" role="radio" aria-checked="${pool === p.id}" data-uwt-pool="${p.id}" class="nk-uwt-pool-pill${pool === p.id ? ' is-active' : ''}${p.count === 0 && p.id !== 'all' ? ' is-zero' : ''}" onclick="window.QB.nkUwtSetPool('${p.id}')"><span>${esc(p.label)}</span><b>${fmtNum(p.count)}</b></button>`).join('')}
              </div>
            </div>
          </section>

          <section class="nk-uwt-section" aria-label="Question count and mixing">
            <div class="nk-uwt-count-head">
              <div>
                <span class="nk-uwt-label">Number of questions</span>
                <div class="nk-uwt-presets">${presetsHtml}</div>
              </div>
              <div class="nk-uwt-stepper" aria-label="Question count stepper">
                <button type="button" aria-label="Decrease question count" data-uwt-step="-1" ${plan.maxCount <= 0 ? 'disabled' : ''} onclick="window.QB.nkUwtStepCount(-1)">${nkUwtIcon('minus', 15)}</button>
                <input type="number" inputmode="numeric" min="${plan.maxCount <= 0 ? 0 : 1}" max="${Math.max(0, plan.maxCount)}" value="${plan.count}" ${plan.maxCount <= 0 ? 'disabled' : ''} aria-label="Questions count" data-uwt-count-input oninput="window.QB.nkUwtSetCount(this.value,true)" onblur="window.QB.nkUwtSetCount(this.value,false)" onkeydown="if(event.key==='Enter')this.blur()" />
                <button type="button" aria-label="Increase question count" data-uwt-step="1" ${plan.maxCount <= 0 ? 'disabled' : ''} onclick="window.QB.nkUwtStepCount(1)">${nkUwtIcon('plus', 15)}</button>
              </div>
            </div>
            <div class="nk-uwt-slider-wrap">
              <input type="range" class="nk-uwt-slider" min="1" max="${Math.max(1, plan.maxCount)}" value="${Math.max(1, plan.count)}" ${plan.maxCount <= 1 ? 'disabled' : ''} data-uwt-slider aria-label="Question count slider" oninput="window.QB.nkUwtSetCount(this.value,true)" />
              <div class="nk-uwt-slider-scale"><span>1</span><span data-uwt-cap-note>${plan.available > NK_UWT_MAX_COUNT ? `Max ${NK_UWT_MAX_COUNT} per test` : `${fmtNum(plan.maxCount)} available`}</span></div>
            </div>

            <div class="nk-uwt-mix-row">
              <div class="nk-uwt-mix-copy">
                <span class="nk-uwt-label">Subject mixing</span>
                <p data-uwt-dist>${esc(nkUwtDistributionText(plan))}</p>
              </div>
              <div class="nk-uwt-seg is-compact" role="radiogroup" aria-label="Subject mixing strategy">
                <button type="button" role="radio" aria-checked="${nkUwtDraft.strategy === 'balanced'}" data-uwt-strategy="balanced" class="${nkUwtDraft.strategy === 'balanced' ? 'is-active' : ''}" onclick="window.QB.nkUwtSetStrategy('balanced')">Balanced</button>
                <button type="button" role="radio" aria-checked="${nkUwtDraft.strategy === 'proportional'}" data-uwt-strategy="proportional" class="${nkUwtDraft.strategy === 'proportional' ? 'is-active' : ''}" onclick="window.QB.nkUwtSetStrategy('proportional')">Weighted</button>
              </div>
            </div>
            <div class="nk-uwt-mix-actions">
              <button type="button" class="nk-uwt-link-btn" onclick="window.QB.nkUwtToggleBreakdown()" data-uwt-break-btn>${nkUwtDraft.showBreakdown ? 'Hide breakdown' : 'Show breakdown'}</button>
              <button type="button" class="nk-uwt-link-btn" onclick="window.QB.nkUwtReshuffle()">${nkUwtIcon('shuffle', 13)}<span>Reshuffle split</span></button>
            </div>
            <div data-uwt-breakdown ${nkUwtDraft.showBreakdown ? '' : 'hidden'}>${nkUwtBreakdownMarkup(plan)}</div>
          </section>

          <section class="nk-uwt-section nk-uwt-subjects-sec" aria-label="Select subjects">
            <div class="nk-uwt-subjects-head">
              <h2>Subjects <span data-uwt-sel-count>${nkUwtDraft.selected.length}/${rows.length}</span></h2>
              <div class="nk-uwt-bulk">
                <button type="button" onclick="window.QB.nkUwtSelectAll()">Select all</button>
                <button type="button" onclick="window.QB.nkUwtClearAll()">Clear</button>
              </div>
            </div>
            <div class="nk-uwt-tools">
              <label class="nk-uwt-search">${nkUwtIcon('search', 16)}<input type="search" placeholder="Filter subjects" aria-label="Filter subjects" value="${esc(nkUwtDraft.search)}" oninput="window.QB.nkUwtSetSearch(this.value)" /></label>
              <select class="nk-uwt-sort" aria-label="Sort subjects" onchange="window.QB.nkUwtSetSort(this.value)">
                <option value="az" ${nkUwtDraft.sort === 'az' ? 'selected' : ''}>A–Z</option>
                <option value="available" ${nkUwtDraft.sort === 'available' ? 'selected' : ''}>Most available</option>
                <option value="weakest" ${nkUwtDraft.sort === 'weakest' ? 'selected' : ''}>Weakest first</option>
              </select>
            </div>
            <div class="nk-uwt-grid" data-uwt-grid>
              ${ordered.length ? ordered.map(r => nkUwtSubjectCardMarkup(r, pool, selectedSet.has(r.subject), plan.allocMap.get(r.subject) || 0, maxAlloc)).join('') : '<p class="nk-uwt-empty">No subjects match that filter.</p>'}
            </div>
          </section>
        </div>

        <aside class="nk-uwt-rail" aria-label="Test summary">
          <div class="nk-uwt-rail-card">
            <h3>Summary</h3>
            <dl class="nk-uwt-dl">
              <div><dt>Mode</dt><dd data-uwt-sum-mode>${nkUwtDraft.mode === 'timed' ? `Timed (${nkUwtDraft.secondsPerQuestion}s/Q)` : 'Tutor'}</dd></div>
              <div><dt>Pool</dt><dd data-uwt-sum-pool>${esc(nkUwtPoolLabel(pool))}</dd></div>
              <div><dt>Subjects</dt><dd data-uwt-sum-subj>${plan.activeAlloc.length} of ${rows.length}</dd></div>
              <div><dt>Mix</dt><dd data-uwt-sum-mix>${nkUwtDraft.strategy === 'balanced' ? 'Balanced' : 'Weighted'}</dd></div>
              <div data-uwt-sum-time-row ${nkUwtDraft.mode === 'timed' ? '' : 'hidden'}><dt>Duration</dt><dd data-uwt-sum-time>${nkUwtFormatClock(plan.count * nkUwtDraft.secondsPerQuestion)}</dd></div>
            </dl>
            <p class="nk-uwt-rail-dist" data-uwt-rail-dist>${esc(nkUwtDistributionText(plan))}</p>
            <div data-uwt-rail-launch>${nkUwtLaunchInner(plan)}</div>
          </div>
        </aside>
      </div>
    </div>`;
    return shell(body, 'dashboard') + `<div class="nk-uwt-dock" data-uwt-dock>${nkUwtLaunchInner(plan)}</div>`;
  }

  function nkUwtPatchCreate() {
    const page = typeof document !== 'undefined' ? document.querySelector?.('.nk-uwt-page') : null;
    if (!page) { if (typeof render === 'function') render(); return; }
    const { rows, totals } = nkUwtEnsureDraft();
    const pool = nkUwtDraft.pool;
    const plan = nkUwtPlan(rows);
    const selectedSet = new Set(nkUwtDraft.selected);
    const maxAlloc = plan.activeAlloc.reduce((m, a) => Math.max(m, a.count), 0);
    const rowBySubj = new Map(rows.map(r => [r.subject, r]));

    const setText = (sel, text) => { const el = page.querySelector(sel); if (el) el.textContent = text; };
    setText('[data-uwt-total]', `${fmtNum(plan.available)} available`);
    setText('[data-uwt-sel-count]', `${nkUwtDraft.selected.length}/${rows.length}`);
    setText('[data-uwt-dist]', nkUwtDistributionText(plan));
    setText('[data-uwt-rail-dist]', nkUwtDistributionText(plan));
    setText('[data-uwt-sum-mode]', nkUwtDraft.mode === 'timed' ? `Timed (${nkUwtDraft.secondsPerQuestion}s/Q)` : 'Tutor');
    setText('[data-uwt-sum-pool]', nkUwtPoolLabel(pool));
    setText('[data-uwt-sum-subj]', `${plan.activeAlloc.length} of ${rows.length}`);
    setText('[data-uwt-sum-mix]', nkUwtDraft.strategy === 'balanced' ? 'Balanced' : 'Weighted');
    setText('[data-uwt-sum-time]', nkUwtFormatClock(plan.count * nkUwtDraft.secondsPerQuestion));
    setText('[data-uwt-cap-note]', plan.available > NK_UWT_MAX_COUNT ? `Max ${NK_UWT_MAX_COUNT} per test` : `${fmtNum(plan.maxCount)} available`);
    setText('[data-uwt-break-btn]', nkUwtDraft.showBreakdown ? 'Hide breakdown' : 'Show breakdown');

    const paceWrap = page.querySelector('[data-uwt-pace-wrap]');
    if (paceWrap) paceWrap.hidden = nkUwtDraft.mode !== 'timed';
    const sumTimeRow = page.querySelector('[data-uwt-sum-time-row]');
    if (sumTimeRow) sumTimeRow.hidden = nkUwtDraft.mode !== 'timed';

    page.querySelectorAll('[data-uwt-mode]').forEach(btn => {
      const on = btn.getAttribute('data-uwt-mode') === nkUwtDraft.mode;
      btn.classList.toggle('is-active', on); btn.setAttribute('aria-checked', String(on));
    });
    page.querySelectorAll('[data-uwt-pace]').forEach(btn => {
      const on = Number(btn.getAttribute('data-uwt-pace')) === nkUwtDraft.secondsPerQuestion;
      btn.classList.toggle('is-active', on); btn.setAttribute('aria-checked', String(on));
    });
    page.querySelectorAll('[data-uwt-pool]').forEach(btn => {
      const pid = btn.getAttribute('data-uwt-pool');
      const on = pid === pool;
      const pCount = Number(totals[pid] || 0);
      btn.classList.toggle('is-active', on);
      btn.classList.toggle('is-zero', pCount === 0 && pid !== 'all');
      btn.setAttribute('aria-checked', String(on));
      const badge = btn.querySelector('b');
      if (badge) badge.textContent = fmtNum(pCount);
    });
    page.querySelectorAll('[data-uwt-strategy]').forEach(btn => {
      const on = btn.getAttribute('data-uwt-strategy') === nkUwtDraft.strategy;
      btn.classList.toggle('is-active', on); btn.setAttribute('aria-checked', String(on));
    });
    page.querySelectorAll('[data-uwt-preset]').forEach(btn => {
      const raw = btn.getAttribute('data-uwt-preset');
      if (raw === 'max') {
        btn.disabled = !plan.maxCount;
        btn.textContent = plan.maxCount ? `Max (${plan.maxCount})` : 'Max';
        btn.setAttribute('onclick', `window.QB.nkUwtSetCount(${Math.max(1, plan.maxCount)})`);
        btn.classList.toggle('is-active', plan.maxCount > 0 && plan.count === plan.maxCount && !NK_UWT_PRESETS.includes(plan.maxCount));
      } else {
        const n = Number(raw);
        btn.disabled = n > plan.maxCount;
        btn.classList.toggle('is-active', plan.count === n);
      }
    });

    page.querySelectorAll('[data-uwt-step]').forEach(btn => { btn.disabled = plan.maxCount <= 0; });
    const countInput = page.querySelector('[data-uwt-count-input]');
    if (countInput) {
      countInput.disabled = plan.maxCount <= 0;
      countInput.min = String(plan.maxCount <= 0 ? 0 : 1);
      countInput.max = String(Math.max(0, plan.maxCount));
      if (document.activeElement !== countInput) countInput.value = String(plan.count);
    }
    const slider = page.querySelector('[data-uwt-slider]');
    if (slider) {
      slider.max = String(Math.max(1, plan.maxCount));
      slider.disabled = plan.maxCount <= 1;
      slider.value = String(Math.max(1, plan.count));
    }

    const breakBox = page.querySelector('[data-uwt-breakdown]');
    if (breakBox) {
      breakBox.hidden = !nkUwtDraft.showBreakdown;
      if (nkUwtDraft.showBreakdown) breakBox.innerHTML = nkUwtBreakdownMarkup(plan);
    }

    const grid = page.querySelector('[data-uwt-grid]');
    if (grid) {
      const focusedSubj = document.activeElement?.getAttribute?.('data-uwt-subj') || null;
      const ordered = nkUwtSortedRows(rows);
      grid.innerHTML = ordered.length
        ? ordered.map(r => nkUwtSubjectCardMarkup(r, pool, selectedSet.has(r.subject), plan.allocMap.get(r.subject) || 0, maxAlloc)).join('')
        : '<p class="nk-uwt-empty">No subjects match that filter.</p>';
      if (focusedSubj) {
        const restore = [...grid.querySelectorAll('[data-uwt-subj]')].find(el => el.getAttribute('data-uwt-subj') === focusedSubj);
        if (restore?.focus) restore.focus({ preventScroll: true });
      }
    }

    const launchHtml = nkUwtLaunchInner(plan);
    const railLaunch = page.querySelector('[data-uwt-rail-launch]');
    if (railLaunch) railLaunch.innerHTML = launchHtml;
    const dock = document.querySelector?.('[data-uwt-dock]');
    if (dock) dock.innerHTML = launchHtml;
  }

  function nkUwtOpen(subject) {
    const { rows } = nkUwtEnsureDraft();
    if (subject) {
      const match = rows.find(r => r.subject === subject || r.label === subject);
      if (match) {
        nkUwtDraft.selected = [match.subject];
        nkUwtDraft.pool = match.pools.unused.length ? 'unused' : (match.pools.incorrect.length ? 'incorrect' : 'all');
        nkUwtDraft.count = Math.min(20, Math.max(1, match.pools[nkUwtDraft.pool].length));
        nkUwtDraft.mixSeed = nkUwtFreshSeed();
        nkUwtDraft.chosen = null;
        nkUwtDraft.chosenCount = nkUwtDraft.count;
      }
    }
    navigate('uworld-create');
  }

  function nkUwtSetMode(mode) {
    if (mode !== 'tutor' && mode !== 'timed') return;
    nkUwtDraft.mode = mode;
    nkUwtPatchCreate();
  }

  function nkUwtSetPace(sec) {
    const n = Number(sec);
    if (!NK_UWT_PACES.includes(n)) return;
    nkUwtDraft.secondsPerQuestion = n;
    nkUwtPatchCreate();
  }

  function nkUwtSetPool(pool) {
    if (!['unused', 'incorrect', 'marked', 'all', 'flagged'].includes(pool)) return;
    nkUwtDraft.pool = pool;
    nkUwtDraft.mixSeed = nkUwtFreshSeed();
    const { rows } = nkUwtEnsureDraft();
    const withItems = rows.filter(r => r.pools[pool].length > 0).map(r => r.subject);
    // Every pool starts from the learner's own choice. A pool with none of those subjects shows all it
    // has instead, and the choice comes back with the next pool that can hold it.
    if (!nkUwtDraft.chosen) nkUwtDraft.chosen = [...nkUwtDraft.selected];
    if (nkUwtDraft.chosenCount == null) nkUwtDraft.chosenCount = nkUwtDraft.count;
    const chosen = nkUwtDraft.chosen.filter(s => rows.some(r => r.subject === s));
    nkUwtDraft.selected = withItems.length && !chosen.some(s => withItems.includes(s)) ? withItems : chosen;
    const plan = nkUwtPlan(rows);
    if (plan.maxCount > 0) nkUwtDraft.count = Math.min(Math.max(1, nkUwtDraft.chosenCount || 1), plan.maxCount);
    nkUwtPatchCreate();
  }

  function nkUwtSetStrategy(strategy) {
    if (strategy !== 'balanced' && strategy !== 'proportional') return;
    nkUwtDraft.strategy = strategy;
    nkUwtPatchCreate();
  }

  function nkUwtSetCount(val, fromInput) {
    if (fromInput && String(val ?? '').trim() === '') return;
    const raw = Number(val);
    if (!Number.isFinite(raw) && fromInput) return;
    const { rows } = nkUwtEnsureDraft();
    const plan = nkUwtPlan(rows);
    if (plan.maxCount <= 0) { nkUwtDraft.count = 0; nkUwtPatchCreate(); return; }
    nkUwtDraft.count = Math.max(1, Math.min(Math.floor(raw || 1), plan.maxCount));
    // Leaving the box without a change is not a new choice.
    if (nkUwtDraft.count !== plan.count) nkUwtDraft.chosenCount = nkUwtDraft.count;
    nkUwtPatchCreate();
  }

  function nkUwtStepCount(delta) {
    const { rows } = nkUwtEnsureDraft();
    const displayed = nkUwtPlan(rows).count;
    nkUwtSetCount(displayed + Number(delta || 0), false);
  }

  function nkUwtToggleSubject(subject) {
    const { rows } = nkUwtEnsureDraft();
    const rec = rows.find(r => r.subject === subject);
    if (!rec) return;
    const idx = nkUwtDraft.selected.indexOf(subject);
    if (idx >= 0) nkUwtDraft.selected.splice(idx, 1);
    else if (rec.pools[nkUwtDraft.pool].length > 0) nkUwtDraft.selected.push(subject);
    else { if (typeof showToast === 'function') showToast(`No ${nkUwtPoolLabel(nkUwtDraft.pool).toLowerCase()} questions in ${rec.label}.`); return; }
    nkUwtDraft.chosen = null;
    nkUwtDraft.mixSeed = nkUwtFreshSeed();
    nkUwtPatchCreate();
  }

  function nkUwtSelectAll() {
    const { rows } = nkUwtEnsureDraft();
    const q = nkUwtDraft.search.trim().toLowerCase();
    const matches = rows.filter(r => (!q || r.label.toLowerCase().includes(q)) && r.pools[nkUwtDraft.pool].length > 0).map(r => r.subject);
    nkUwtDraft.selected = [...new Set([...nkUwtDraft.selected, ...matches])];
    nkUwtDraft.chosen = null;
    nkUwtDraft.mixSeed = nkUwtFreshSeed();
    nkUwtPatchCreate();
  }

  function nkUwtClearAll() {
    nkUwtDraft.selected = [];
    nkUwtDraft.chosen = null;
    nkUwtPatchCreate();
  }

  function nkUwtSetSearch(val) {
    nkUwtDraft.search = String(val || '');
    nkUwtPatchCreate();
  }

  function nkUwtSetSort(val) {
    if (!['az', 'available', 'weakest'].includes(val)) return;
    nkUwtDraft.sort = val;
    nkUwtPatchCreate();
  }

  function nkUwtToggleBreakdown() {
    nkUwtDraft.showBreakdown = !nkUwtDraft.showBreakdown;
    nkUwtPatchCreate();
  }

  function nkUwtReshuffle() {
    nkUwtDraft.mixSeed = nkUwtFreshSeed();
    nkUwtPatchCreate();
  }

  function nkUwtBuildTitle(pool, activeAlloc, count) {
    const prefix = pool === 'incorrect' ? 'UWorld Incorrect' : pool === 'marked' ? 'UWorld Marked' : pool === 'flagged' ? 'UWorld Not studied' : pool === 'unused' ? 'UWorld Unused' : 'UWorld';
    if (activeAlloc.length === 1) return `${prefix} · ${activeAlloc[0].label} · ${count} Q`;
    if (activeAlloc.length >= nkUwtCollections().length) return `${prefix} · Mixed · ${count} Q`;
    return `${prefix} · ${activeAlloc.length} subjects · ${count} Q`;
  }

  function nkUwtLaunch(config) {
    const { rows } = nkUwtAllStats();
    const pool = config.pool || 'unused';
    const mode = config.mode === 'timed' ? 'timed' : 'tutor';
    const strategy = config.strategy === 'proportional' ? 'proportional' : 'balanced';
    const secPerQ = NK_UWT_PACES.includes(Number(config.secondsPerQuestion)) ? Number(config.secondsPerQuestion) : NK_UWT_DEFAULT_PACE;
    const wanted = new Set(config.selected || []);
    const buckets = rows
      .filter(r => wanted.has(r.subject) && r.pools[pool].length > 0)
      .map(r => ({ key: r.subject, label: r.label, items: r.pools[pool] }));
    const available = buckets.reduce((s, b) => s + b.items.length, 0);
    const count = Math.max(0, Math.min(Math.floor(Number(config.count) || 0), Math.min(NK_UWT_MAX_COUNT, available)));
    if (!count || !buckets.length) {
      if (typeof showToast === 'function') showToast('Select at least one subject with available questions.', 'bad');
      return false;
    }

    const result = nkUwtSample(buckets, count, strategy, config.seed || nkUwtFreshSeed());
    const chosenIds = result.questions.map(q => String(q.id));
    if (!chosenIds.length) {
      if (typeof showToast === 'function') showToast('No eligible questions found.', 'bad');
      return false;
    }
    if (typeof BY_ID !== 'undefined' && BY_ID) {
      result.questions.forEach(q => { BY_ID[String(q.id)] = q; });
    }
    const title = nkUwtBuildTitle(pool, result.allocation.filter(a => a.count > 0), chosenIds.length);
    const sessionMode = mode === 'timed' ? 'exam' : 'practice';
    const uworldTestMeta = {
      mode,
      pool,
      strategy,
      secondsPerQuestion: mode === 'timed' ? secPerQ : null,
      subjects: result.allocation.filter(a => a.count > 0).map(a => a.key),
      allocation: result.allocation.filter(a => a.count > 0).map(a => ({ subject: a.label, count: a.count }))
    };
    const launchOptions = {
      originRoute: 'uworld',
      uworldTestMeta,
      ...(sessionMode === 'exam'
        ? {
            timerEnabled: true,
            timerMode: 'global',
            secondsPerQuestion: secPerQ,
            deadlineAt: Date.now() + chosenIds.length * secPerQ * 1000
          }
        : {
            practiceContext: {
              subject: 'UWorld',
              bank: 'UWorld',
              topicId: 'uworld-custom',
              title,
              questionIds: chosenIds.slice()
            }
          })
    };
    const before = state?.activeSession;
    const started = startSession(chosenIds, sessionMode, title, 'normal', false, launchOptions);
    if (started === false || !state?.activeSession || state.activeSession === before) return false;

    const s = state.activeSession;
    s.originRoute = 'uworld';
    s.uworldTestMeta = uworldTestMeta;
    if (sessionMode === 'exam') {
      s.timerEnabled = true;
      s.timerMode = 'global';
      s.secondsPerQuestion = secPerQ;
      s.deadlineAt = launchOptions.deadlineAt;
    } else {
      s.practiceContext = launchOptions.practiceContext;
    }
    if (typeof saveState === 'function') saveState();
    if (typeof render === 'function') render();
    return true;
  }

  function nkUwtStart() {
    const { rows } = nkUwtEnsureDraft();
    const plan = nkUwtPlan(rows);
    return nkUwtLaunch({
      mode: nkUwtDraft.mode,
      pool: nkUwtDraft.pool,
      strategy: nkUwtDraft.strategy,
      secondsPerQuestion: nkUwtDraft.secondsPerQuestion,
      selected: nkUwtDraft.selected,
      count: plan.count,
      seed: nkUwtFreshSeed()
    });
  }

  function nkUwtQuickStart(pool, count) {
    const { rows } = nkUwtAllStats();
    const subjects = rows.filter(r => r.pools[pool]?.length > 0).map(r => r.subject);
    if (!subjects.length) {
      if (typeof showToast === 'function') showToast(`No ${nkUwtPoolLabel(pool).toLowerCase()} UWorld questions available.`);
      return false;
    }
    return nkUwtLaunch({
      mode: 'tutor',
      pool,
      strategy: 'balanced',
      secondsPerQuestion: NK_UWT_DEFAULT_PACE,
      selected: subjects,
      count,
      seed: nkUwtFreshSeed()
    });
  }

  // Expose route renderer globally for index.html render().
  if (typeof window !== 'undefined') window.nkUworldCreatePage = nkUworldCreatePage;
  globalThis.nkUworldCreatePage = nkUworldCreatePage;

  // Wrap My UWorld library page (#uworld) to lead with Create Test + Pool hub
  // while preserving all 21 .nk-uworld-collection cards and exact headings.
  if (typeof nkUworldLibraryPage === 'function') {
    const nkUwtOriginalLibrary = nkUworldLibraryPage;
    nkUworldLibraryPage = function () {
      const out = nkUwtOriginalLibrary.apply(this, arguments);
      const { rows } = nkUwtAllStats();
      const head = `<div class="nk-uwt-section-head nk-uwt-subjects-label"><h2>Subjects</h2><span>${rows.length} subjects</span></div>`;
      return out.replace('<div class="nk-v3-subject-list">', nkUwtHubMarkup() + head + '<div class="nk-v3-subject-list">');
    };
  }

  // Add a clean "Test this subject" action inside each UWorld collection's Blocks view.
  if (typeof topics === 'function') {
    const nkUwtOriginalTopics = topics;
    topics = function () {
      const out = nkUwtOriginalTopics.apply(this, arguments);
      if (typeof activeBank === 'undefined' || activeBank !== 'UWorld') return out;
      const rec = typeof nkBankRecord === 'function' ? nkBankRecord(activeSubject, 'UWorld') : null;
      if (!rec) return out;
      const label = String(rec.collection || activeSubject).replace(/^UWorld\s*·\s*/i, '');
      const arg = esc(JSON.stringify(String(rec.subject)));
      const action = `<div class="nk-uwt-subject-action"><button type="button" class="nk-uwt-cta is-subtle" onclick="window.QB.nkUwtOpen(${arg})">${nkUwtIcon('plus', 15)}<span>Create test · ${esc(label)}</span></button></div>`;
      return out.replace(/(<\/header>)/, '$1' + action);
    };
  }

  if (typeof window !== 'undefined' && window.QB) {
    Object.assign(window.QB, {
      nkUwtOpen,
      nkUwtSetMode,
      nkUwtSetPace,
      nkUwtSetPool,
      nkUwtSetStrategy,
      nkUwtSetCount,
      nkUwtStepCount,
      nkUwtToggleSubject,
      nkUwtSelectAll,
      nkUwtClearAll,
      nkUwtSetSearch,
      nkUwtSetSort,
      nkUwtToggleBreakdown,
      nkUwtReshuffle,
      nkUwtStart,
      nkUwtQuickStart
    });
  }
})();
/* NK_UWORLD_TEST_BUILDER_V1_END */
