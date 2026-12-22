  /* NK_UWORLD_WORKSPACE_V1_START
   * Authentic UWorld / USMLE-style clinical study workspace activated strictly
   * when viewing a bank === 'UWorld' question (Practice, Timed CBT, or Review).
   * PrepLadder, Marrow, and all other screens stay 100% untouched.
   * Zero session/attempt state mutation, zero eval/Function, zero tutorial bloat.
   */
  const NK_UW_FONT_SIZES = ['15px', '16px', '17.5px', '19px'];
  const NK_UW_LAYOUT_KEY = 'nk_uw_layout_v1';
  const NK_UW_FONT_KEY = 'nk_uw_font_v1';
  const NK_UW_RAIL_KEY = 'nk_uw_rail_v1';
  const nkUwStruckMap = new Map();
  let nkUwCalcExpr = '';
  let nkUwLabQuery = '';
  let nkUwLabTab = 'all';
  let nkUwLabsOpen = false;
  let nkUwCalcOpen = false;
  let nkUwMobileRailOpen = false;
  let nkUwApplying = false;
  let nkUwObserver = null;
  let nkUwResizeObserver = null;

  const NK_UW_LABS = [
    ['serum', 'Serum', [
      ['Sodium (Na⁺)', '136–146 mEq/L'],
      ['Potassium (K⁺)', '3.5–5.0 mEq/L'],
      ['Chloride (Cl⁻)', '95–105 mEq/L'],
      ['Bicarbonate (HCO₃⁻)', '22–28 mEq/L'],
      ['Calcium (total)', '8.4–10.2 mg/dL'],
      ['Calcium (ionized)', '4.5–5.6 mg/dL'],
      ['Magnesium (Mg²⁺)', '1.5–2.0 mEq/L'],
      ['Phosphorus', '3.0–4.5 mg/dL'],
      ['Osmolality', '275–295 mOsm/kg'],
      ['BUN', '7–20 mg/dL'],
      ['Creatinine', '0.6–1.2 mg/dL'],
      ['Glucose (fasting)', '70–100 mg/dL'],
      ['HbA1c', '<5.7%'],
      ['Uric acid', '3.0–8.2 mg/dL'],
      ['Albumin', '3.5–5.5 g/dL'],
      ['Total protein', '6.0–7.8 g/dL'],
    ]],
    ['cbc', 'CBC', [
      ['Hemoglobin (M / F)', '13.5–17.5 / 12.0–16.0 g/dL'],
      ['Hematocrit (M / F)', '41–53% / 36–46%'],
      ['MCV', '80–100 fL'],
      ['WBC count', '4,500–11,000 /mm³'],
      ['Platelets', '150,000–400,000 /mm³'],
      ['Reticulocytes', '0.5–1.5%'],
      ['PT / INR', '11–15 s / 0.8–1.2'],
      ['aPTT', '25–40 s'],
      ['ESR (M / F)', '0–15 / 0–20 mm/h'],
      ['TSH', '0.5–5.0 μU/mL'],
    ]],
    ['abg', 'ABG', [
      ['pH (arterial)', '7.35–7.45'],
      ['PaCO₂', '33–45 mm Hg'],
      ['PaO₂', '75–105 mm Hg'],
      ['HCO₃⁻', '22–28 mEq/L'],
      ['Lactate', '0.5–2.0 mEq/L'],
      ['SaO₂', '95–100%'],
    ]],
    ['hepatic', 'Liver', [
      ['AST (SGOT)', '12–38 U/L'],
      ['ALT (SGPT)', '10–40 U/L'],
      ['Alkaline phosphatase', '25–100 U/L'],
      ['Bilirubin (total / direct)', '0.1–1.0 / 0.0–0.3 mg/dL'],
      ['Amylase / Lipase', '25–125 / 13–60 U/L'],
      ['Total cholesterol', '<200 mg/dL'],
      ['LDL / HDL', '<100 / >40 mg/dL'],
      ['Triglycerides', '<150 mg/dL'],
    ]],
    ['fluid', 'CSF/Urine', [
      ['CSF Opening pressure', '70–180 mm H₂O'],
      ['CSF WBC', '0–5 /mm³'],
      ['CSF Protein', '15–45 mg/dL'],
      ['CSF Glucose', '40–70 mg/dL (⅔ serum)'],
      ['Urine Osmolality', '50–1,200 mOsm/kg'],
      ['Urine Specific gravity', '1.003–1.030'],
      ['Urine pH', '4.5–8.0'],
      ['Urine Sodium', '20–40 mEq/L'],
    ]],
  ];

  function nkUwReadPref(key, fallback) {
    try { const v = localStorage.getItem(key); return v == null ? fallback : v; } catch (_) { return fallback; }
  }
  function nkUwWritePref(key, value) {
    try { localStorage.setItem(key, String(value)); } catch (_) {}
  }
  function nkUwLayout() { return nkUwReadPref(NK_UW_LAYOUT_KEY, 'split') === 'stack' ? 'stack' : 'split'; }
  function nkUwFontIndex() {
    const n = parseInt(nkUwReadPref(NK_UW_FONT_KEY, '1'), 10);
    return Number.isInteger(n) && n >= 0 && n < NK_UW_FONT_SIZES.length ? n : 1;
  }
  function nkUwRailOpen() { return nkUwReadPref(NK_UW_RAIL_KEY, '1') !== '0'; }

  function nkUwIcon(name) {
    const icons = {
      sidebar: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><line x1="9" y1="4" x2="9" y2="20"/></svg>',
      labs: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 3h6"/><path d="M10 3v6.5L5.2 18.4A2 2 0 0 0 7 21h10a2 2 0 0 0 1.8-2.6L14 9.5V3"/><line x1="7.5" y1="15" x2="16.5" y2="15"/></svg>',
      calc: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><rect x="8" y="6" width="8" height="4" rx="1"/><path d="M8.5 14h.01M12 14h.01M15.5 14h.01M8.5 17.5h.01M12 17.5h.01M15.5 17.5h.01"/></svg>',
      split: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><line x1="12" y1="4" x2="12" y2="20"/></svg>',
      theme: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16Z" fill="currentColor" stroke="none"/></svg>',
      close: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg>',
      check: '<svg viewBox="0 0 16 16" width="11" height="11" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="3 8.5 6.5 12 13 4.5"/></svg>',
      cross: '<svg viewBox="0 0 16 16" width="11" height="11" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="4" y1="4" x2="12" y2="12"/><line x1="12" y1="4" x2="4" y2="12"/></svg>',
      flag: '<svg viewBox="0 0 16 16" width="11" height="11" fill="currentColor" aria-hidden="true"><path d="M3 2h1v12H3V2zm2 1h7.5l-2 3.2L12.5 9.5H5V3z"/></svg>',
      dot: '<svg viewBox="0 0 12 12" width="7" height="7" fill="currentColor" aria-hidden="true"><circle cx="6" cy="6" r="4"/></svg>',
    };
    return icons[name] || '';
  }

  function nkUwCurrentSessionQuestion() {
    const s = (typeof state !== 'undefined' && state?.activeSession) || null;
    if (!s || !['practice', 'exam', 'review'].includes(s.mode)) return { s: null, q: null };
    const id = s.questionIds?.[s.index];
    if (id == null) return { s, q: null };
    const q = (typeof BY_ID !== 'undefined' && BY_ID[id])
      || (typeof nkFindStudyQuestion === 'function' ? nkFindStudyQuestion(id) : null)
      || null;
    return { s, q };
  }

  function nkUwIsUworldQuestion(q) {
    return Boolean(q && q.bank === 'UWorld');
  }

  function nkUwShortId(q) {
    const raw = String(q?.id || '');
    const m = raw.match(/(\d{3,7})$/);
    if (m) return m[1];
    return raw.length > 10 ? raw.slice(-8) : raw;
  }

  function nkUwStrikeKey(session, qid) { return `${session?.id || 'local'}::${qid || ''}`; }
  function nkUwStruckSet(session, qid) {
    const key = nkUwStrikeKey(session, qid);
    if (!nkUwStruckMap.has(key)) nkUwStruckMap.set(key, new Set());
    return nkUwStruckMap.get(key);
  }
  function nkUwToggleStrike(letter) {
    const { s, q } = nkUwCurrentSessionQuestion();
    if (!s || !nkUwIsUworldQuestion(q) || !letter) return;
    if (s.mode === 'review' || (s.mode === 'practice' && s.submitted?.[q.id])) return;
    const set = nkUwStruckSet(s, q.id);
    if (set.has(letter)) set.delete(letter); else set.add(letter);
    nkUwSyncStrikethrough();
  }
  function nkUwSyncStrikethrough(active) {
    const { s, q } = nkUwCurrentSessionQuestion();
    const isUw = active !== undefined ? active : nkUwIsUworldQuestion(q);
    if (!isUw) {
      document.querySelectorAll('.nk-uw-strike').forEach(el => el.remove());
      document.querySelectorAll('.option.nk-uw-struck').forEach(el => el.classList.remove('nk-uw-struck'));
      return;
    }
    const locked = !s || !q || s.mode === 'review' || (s.mode === 'practice' && Boolean(s.submitted?.[q.id]));
    const set = !locked ? nkUwStruckSet(s, q.id) : null;
    document.querySelectorAll('.qbank-session-page .option-list > .option').forEach(opt => {
      const letter = opt.querySelector('.option-letter')?.textContent?.trim()?.toUpperCase();
      if (!letter) return;
      const isStruck = Boolean(set && set.has(letter));
      opt.classList.toggle('nk-uw-struck', isStruck);
      let badge = opt.querySelector('.nk-uw-strike');
      if (locked) {
        badge?.remove();
        return;
      }
      if (!badge) {
        badge = document.createElement('span');
        badge.className = 'nk-uw-strike';
        badge.setAttribute('role', 'button');
        badge.setAttribute('tabindex', '0');
        badge.innerHTML = nkUwIcon('cross');
        badge.addEventListener('click', ev => { ev.stopPropagation(); ev.preventDefault(); nkUwToggleStrike(letter); });
        badge.addEventListener('keydown', ev => {
          if (ev.key === 'Enter' || ev.key === ' ') { ev.stopPropagation(); ev.preventDefault(); nkUwToggleStrike(letter); }
        });
        opt.appendChild(badge);
      }
      badge.setAttribute('aria-label', `${isStruck ? 'Remove strikethrough on' : 'Strike out'} option ${letter}`);
      badge.setAttribute('aria-pressed', isStruck ? 'true' : 'false');
      if (!opt.dataset.nkUwCtx) {
        opt.dataset.nkUwCtx = '1';
        opt.addEventListener('contextmenu', ev => {
          const cur = nkUwCurrentSessionQuestion();
          if (!cur.s || !nkUwIsUworldQuestion(cur.q)) return;
          if (cur.s.mode === 'review' || (cur.s.mode === 'practice' && cur.s.submitted?.[cur.q.id])) return;
          ev.preventDefault();
          nkUwToggleStrike(letter);
        });
      }
    });
  }

  function nkUwSafeEval(raw) {
    const rawStr = String(raw || '').trim();
    if (!rawStr) return '0';
    if (/[^0-9+\-*/().%\s]/.test(rawStr)) return 'Err';
    const tokens = rawStr.match(/\d*\.?\d+|[+\-*/()%]/g);
    if (!tokens || !tokens.length) return 'Err';
    let pos = 0;
    const peek = () => tokens[pos];
    const eat = () => tokens[pos++];
    function parseExpr() {
      let left = parseTerm();
      while (peek() === '+' || peek() === '-') {
        const op = eat(), right = parseTerm();
        left = op === '+' ? left + right : left - right;
      }
      return left;
    }
    function parseTerm() {
      let left = parseFactor();
      while (peek() === '*' || peek() === '/' || peek() === '%') {
        const op = eat(), right = parseFactor();
        left = op === '*' ? left * right : op === '/' ? (right === 0 ? NaN : left / right) : left / 100 * right;
      }
      return left;
    }
    function parseFactor() {
      const t = peek();
      if (t === '+') { eat(); return parseFactor(); }
      if (t === '-') { eat(); return -parseFactor(); }
      if (t === '(') { eat(); const v = parseExpr(); if (peek() !== ')') return NaN; eat(); return v; }
      if (t != null && /^\d*\.?\d+$/.test(t)) { eat(); return parseFloat(t); }
      return NaN;
    }
    const result = parseExpr();
    if (!Number.isFinite(result) || pos !== tokens.length) return 'Err';
    return String(Math.round(result * 1e8) / 1e8);
  }

  function nkUwCloseOverlays() {
    nkUwLabsOpen = false;
    nkUwCalcOpen = false;
    nkUwMobileRailOpen = false;
    document.getElementById('nk-uw-labs')?.remove();
    document.getElementById('nk-uw-calc')?.remove();
    document.documentElement.classList.remove('nk-uw-labs-on', 'nk-uw-mobile-rail-on');
  }

  function nkUwRenderLabsBody() {
    const q = nkUwLabQuery.trim().toLowerCase();
    const groups = nkUwLabTab === 'all' || q ? NK_UW_LABS : NK_UW_LABS.filter(([id]) => id === nkUwLabTab);
    const sections = groups.map(([, label, rows]) => {
      const filtered = q ? rows.filter(([k, v]) => k.toLowerCase().includes(q) || v.toLowerCase().includes(q) || label.toLowerCase().includes(q)) : rows;
      if (!filtered.length) return '';
      return `<section class="nk-uw-lab-group"><h4>${esc(label)}</h4><table><tbody>${filtered.map(([k, v]) => `<tr><td>${esc(k)}</td><td>${esc(v)}</td></tr>`).join('')}</tbody></table></section>`;
    }).join('');
    return sections || '<p class="nk-uw-lab-empty">No matching lab values.</p>';
  }

  function nkUwEnsureLabsDrawer() {
    let drawer = document.getElementById('nk-uw-labs');
    if (!nkUwLabsOpen) {
      drawer?.remove();
      document.documentElement.classList.remove('nk-uw-labs-on');
      return;
    }
    document.documentElement.classList.add('nk-uw-labs-on');
    if (drawer) return;
    drawer = document.createElement('aside');
    drawer.id = 'nk-uw-labs';
    drawer.className = 'nk-uw-drawer';
    drawer.setAttribute('role', 'dialog');
    drawer.setAttribute('aria-label', 'Reference lab values');
    const tabs = [['all', 'All'], ...NK_UW_LABS.map(([id, label]) => [id, label])];
    drawer.innerHTML = `<div class="nk-uw-drawer-head"><strong>Lab Values</strong><button type="button" class="nk-uw-drawer-close" aria-label="Close lab values">${nkUwIcon('close')}</button></div>`
      + `<div class="nk-uw-drawer-search"><input type="search" placeholder="Search labs (e.g. Na, pH, MCV)" value="${esc(nkUwLabQuery)}" aria-label="Search lab values"></div>`
      + `<div class="nk-uw-lab-tabs" role="tablist" aria-label="Lab categories">${tabs.map(([id, label]) => `<button type="button" role="tab" data-lab-tab="${id}" aria-selected="${nkUwLabTab === id ? 'true' : 'false'}" class="${nkUwLabTab === id ? 'is-on' : ''}">${esc(label)}</button>`).join('')}</div>`
      + `<div class="nk-uw-drawer-body">${nkUwRenderLabsBody()}</div>`;
    drawer.querySelector('.nk-uw-drawer-close').onclick = () => { nkUwLabsOpen = false; nkUwEnsureLabsDrawer(); nkUwSyncToolStates(); };
    drawer.querySelector('input').addEventListener('input', ev => {
      nkUwLabQuery = ev.target.value;
      drawer.querySelector('.nk-uw-drawer-body').innerHTML = nkUwRenderLabsBody();
    });
    drawer.querySelectorAll('[data-lab-tab]').forEach(btn => {
      btn.addEventListener('click', () => {
        nkUwLabTab = btn.dataset.labTab;
        drawer.querySelectorAll('[data-lab-tab]').forEach(b => {
          const on = b.dataset.labTab === nkUwLabTab;
          b.classList.toggle('is-on', on);
          b.setAttribute('aria-selected', on ? 'true' : 'false');
        });
        drawer.querySelector('.nk-uw-drawer-body').innerHTML = nkUwRenderLabsBody();
      });
    });
    document.body.appendChild(drawer);
  }

  function nkUwToggleLabs() {
    nkUwLabsOpen = !nkUwLabsOpen;
    nkUwEnsureLabsDrawer();
    nkUwSyncToolStates();
    if (nkUwLabsOpen) setTimeout(() => document.querySelector('#nk-uw-labs input')?.focus?.(), 20);
  }

  function nkUwEnsureCalcOverlay() {
    let box = document.getElementById('nk-uw-calc');
    if (!nkUwCalcOpen) { box?.remove(); return; }
    if (box) return;
    box = document.createElement('aside');
    box.id = 'nk-uw-calc';
    box.className = 'nk-uw-calc';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', 'Calculator');
    const keys = ['7','8','9','/','4','5','6','*','1','2','3','-','C','0','.','+','√','(',')','='];
    box.innerHTML = `<div class="nk-uw-drawer-head"><strong>Calculator</strong><button type="button" class="nk-uw-drawer-close" aria-label="Close calculator">${nkUwIcon('close')}</button></div>`
      + `<div class="nk-uw-calc-disp" aria-live="polite">${esc(nkUwCalcExpr || '0')}</div>`
      + `<div class="nk-uw-calc-keys">${keys.map(k => `<button type="button" data-k="${k}">${k === '*' ? '×' : k === '/' ? '÷' : k}</button>`).join('')}</div>`;
    const disp = box.querySelector('.nk-uw-calc-disp');
    box.querySelector('.nk-uw-drawer-close').onclick = () => { nkUwCalcOpen = false; nkUwEnsureCalcOverlay(); nkUwSyncToolStates(); };
    box.querySelectorAll('.nk-uw-calc-keys button').forEach(btn => {
      btn.addEventListener('click', () => {
        const k = btn.dataset.k;
        if (k === 'C') nkUwCalcExpr = '';
        else if (k === '√') {
          const val = parseFloat(nkUwSafeEval(nkUwCalcExpr));
          nkUwCalcExpr = Number.isFinite(val) && val >= 0 ? String(Math.round(Math.sqrt(val) * 1e8) / 1e8) : 'Err';
        } else if (k === '=') nkUwCalcExpr = nkUwSafeEval(nkUwCalcExpr);
        else nkUwCalcExpr = (nkUwCalcExpr === 'Err' ? '' : nkUwCalcExpr) + k;
        disp.textContent = nkUwCalcExpr || '0';
      });
    });
    document.body.appendChild(box);
  }

  function nkUwToggleCalc() {
    nkUwCalcOpen = !nkUwCalcOpen;
    nkUwEnsureCalcOverlay();
    nkUwSyncToolStates();
  }

  function nkUwToggleLayout() {
    nkUwWritePref(NK_UW_LAYOUT_KEY, nkUwLayout() === 'split' ? 'stack' : 'split');
    nkUwApplySessionChrome();
  }
  function nkUwCycleFont() {
    const next = (nkUwFontIndex() + 1) % NK_UW_FONT_SIZES.length;
    nkUwWritePref(NK_UW_FONT_KEY, String(next));
    nkUwApplySessionChrome();
  }
  function nkUwToggleRail() {
    if (window.innerWidth < 900) {
      nkUwMobileRailOpen = !nkUwMobileRailOpen;
      document.documentElement.classList.toggle('nk-uw-mobile-rail-on', nkUwMobileRailOpen);
      nkUwSyncToolStates();
      return;
    }
    nkUwWritePref(NK_UW_RAIL_KEY, nkUwRailOpen() ? '0' : '1');
    nkUwApplySessionChrome();
  }
  function nkUwToggleTheme() {
    const isDark = document.documentElement.getAttribute('data-nk-theme') === 'dark';
    if (window.NKQ_UI && typeof window.NKQ_UI.setTheme === 'function') window.NKQ_UI.setTheme(isDark ? 'light' : 'dark');
    else document.documentElement.setAttribute('data-nk-theme', isDark ? 'light' : 'dark');
  }

  function nkUwSyncToolStates() {
    const bar = document.querySelector('.nk-uw-tools');
    if (!bar) return;
    const layout = nkUwLayout();
    const railOn = window.innerWidth < 900 ? nkUwMobileRailOpen : nkUwRailOpen();
    const fontPx = NK_UW_FONT_SIZES[nkUwFontIndex()];
    const set = (act, on, label) => {
      const b = bar.querySelector(`[data-uw-act="${act}"]`);
      if (!b) return;
      b.classList.toggle('is-on', Boolean(on));
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (label) b.setAttribute('aria-label', label);
    };
    set('rail', railOn, railOn ? 'Hide question list' : 'Show question list');
    set('layout', layout === 'split', layout === 'split' ? 'Split view on' : 'Stacked view on');
    set('labs', nkUwLabsOpen, nkUwLabsOpen ? 'Close lab values' : 'Open lab values');
    set('calc', nkUwCalcOpen, nkUwCalcOpen ? 'Close calculator' : 'Open calculator');
    const fontBtn = bar.querySelector('[data-uw-act="font"]');
    if (fontBtn) fontBtn.setAttribute('aria-label', `Text size ${fontPx}`);
    const layoutLabel = bar.querySelector('[data-uw-act="layout"] .nk-uw-lbl');
    if (layoutLabel) layoutLabel.textContent = layout === 'split' ? 'Split' : 'Stack';
  }

  function nkUwGroupFigures(root) {
    const container = root.querySelector('.nk-uworld-reading');
    if (!container) return;
    const allFigs = [...container.querySelectorAll('.nk-uworld-figure')];
    if (allFigs.length > 1) {
      allFigs.forEach((fig, idx) => {
        if (!fig.querySelector('.nk-uw-fig-count')) {
          const badge = document.createElement('span');
          badge.className = 'nk-uw-fig-count';
          badge.textContent = `${idx + 1}/${allFigs.length}`;
          (fig.querySelector('button') || fig).appendChild(badge);
        }
      });
    }
    let node = container.firstElementChild;
    while (node) {
      if (node.matches('.nk-uworld-figure')) {
        const run = [node];
        let next = node.nextElementSibling;
        while (next && next.matches('.nk-uworld-figure')) {
          run.push(next);
          next = next.nextElementSibling;
        }
        if (run.length >= 2) {
          const grid = document.createElement('div');
          grid.className = 'nk-uw-fig-grid';
          container.insertBefore(grid, run[0]);
          run.forEach(el => grid.appendChild(el));
        }
        node = next;
      } else {
        node = node.nextElementSibling;
      }
    }
  }

  function nkUwBuildRail(session) {
    const ids = Array.isArray(session?.questionIds) ? session.questionIds : [];
    if (!ids.length) return null;
    const nav = document.createElement('nav');
    nav.className = 'nk-uw-rail';
    nav.setAttribute('aria-label', 'Question list');
    const exam = session.mode === 'exam';
    const flagged = (typeof state !== 'undefined' && state?.notStudied) || {};
    const marks = session.reviewFlags || {};
    const bookmarks = (typeof state !== 'undefined' && state?.bookmarks) || {};
    const frag = document.createDocumentFragment();
    ids.forEach((id, i) => {
      const q = (typeof BY_ID !== 'undefined' && BY_ID[id]) || null;
      const ans = session.answers?.[id];
      const sub = Boolean(session.submitted?.[id]);
      const isFlagged = Boolean(flagged[String(id)]?.on === true);
      const isMarked = Boolean(marks[String(id)] || bookmarks[String(id)]);
      let status = 'unseen', mark = '';
      if (isFlagged) { status = 'ns'; mark = nkUwIcon('flag'); }
      else if (exam) {
        if (isMarked) { status = 'flag'; mark = nkUwIcon('flag'); }
        else if (ans != null && ans !== '') { status = 'ans'; mark = nkUwIcon('dot'); }
      } else if (sub && q) {
        const ok = Number(q.correctOption) === Number(ans);
        status = ok ? 'ok' : 'bad';
        mark = ok ? nkUwIcon('check') : nkUwIcon('cross');
      } else if (ans != null && ans !== '') { status = 'ans'; mark = nkUwIcon('dot'); }
      else if (isMarked) { status = 'flag'; mark = nkUwIcon('flag'); }
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `nk-uw-rail-item${i === session.index ? ' is-active' : ''}${i % 2 === 1 ? ' is-alt' : ''}`;
      btn.setAttribute('aria-label', `Item ${i + 1}${status === 'ok' ? ', correct' : status === 'bad' ? ', incorrect' : status === 'ans' ? ', answered' : status === 'flag' || status === 'ns' ? ', flagged' : ''}`);
      if (i === session.index) btn.setAttribute('aria-current', 'true');
      btn.innerHTML = `<span class="nk-uw-rail-num">${i + 1}</span><i class="is-${status}" aria-hidden="true">${mark}</i>`;
      btn.addEventListener('click', () => {
        if (window.innerWidth < 900) {
          nkUwMobileRailOpen = false;
          document.documentElement.classList.remove('nk-uw-mobile-rail-on');
        }
        window.QB?.goIndex?.(i);
      });
      frag.appendChild(btn);
    });
    nav.appendChild(frag);
    return nav;
  }

  function nkUwMeasureChrome() {
    const html = document.documentElement;
    if (!html.classList.contains('nk-uw-active')) return;
    const head = document.querySelector('.nk-v114-session > .nk-session-head');
    const prog = document.querySelector('.nk-v114-session > .nk-session-progress');
    const strip = document.querySelector('.nk-v114-session > .nk-exam-strip');
    const foot = document.querySelector('.nk-session-footer');
    const topH = Math.ceil((head ? head.getBoundingClientRect().height : 54) + (prog ? prog.getBoundingClientRect().height : 3) + (strip ? strip.getBoundingClientRect().height : 0));
    const footH = Math.ceil(foot ? foot.getBoundingClientRect().height : 54);
    html.style.setProperty('--nk-uw-top-h', `${topH}px`);
    html.style.setProperty('--nk-uw-foot-h', `${footH}px`);
    if (!nkUwResizeObserver && typeof ResizeObserver !== 'undefined') {
      nkUwResizeObserver = new ResizeObserver(() => nkUwMeasureChrome());
    }
    if (nkUwResizeObserver) {
      nkUwResizeObserver.disconnect();
      if (head) nkUwResizeObserver.observe(head);
      if (strip) nkUwResizeObserver.observe(strip);
      if (foot) nkUwResizeObserver.observe(foot);
    }
  }

  function nkUwTeardown() {
    const html = document.documentElement;
    html.classList.remove('nk-uw-active', 'nk-uw-rail-on', 'nk-uw-split-on', 'nk-uw-has-support', 'nk-uw-labs-on', 'nk-uw-mobile-rail-on');
    html.style.removeProperty('--nk-uw-top-h');
    html.style.removeProperty('--nk-uw-foot-h');
    html.style.removeProperty('--nk-uw-font-size');
    nkUwResizeObserver?.disconnect();
    nkUwCloseOverlays();
    document.querySelectorAll('.nk-uw-tools, .nk-uw-qid, .nk-uw-rail, .nk-uw-foot-meta, .nk-uw-fig-count, .nk-uw-rail-btn').forEach(el => el.remove());
    nkUwSyncStrikethrough(false);
  }

  function nkUwBuildTools(s) {
    const layout = nkUwLayout();
    const fontPx = NK_UW_FONT_SIZES[nkUwFontIndex()];
    const railOn = window.innerWidth < 900 ? nkUwMobileRailOpen : nkUwRailOpen();
    const wrap = document.createElement('div');
    wrap.className = 'nk-uw-tools';
    wrap.setAttribute('role', 'toolbar');
    wrap.setAttribute('aria-label', 'Study tools');
    wrap.innerHTML =
      `<button type="button" class="nk-uw-tbtn nk-uw-hide-sm${layout === 'split' ? ' is-on' : ''}" data-uw-act="layout" aria-pressed="${layout === 'split'}" aria-label="${layout === 'split' ? 'Split view on' : 'Stacked view on'}">${nkUwIcon('split')}<span class="nk-uw-lbl">${layout === 'split' ? 'Split' : 'Stack'}</span></button>`
      + `<button type="button" class="nk-uw-tbtn${nkUwLabsOpen ? ' is-on' : ''}" data-uw-act="labs" aria-pressed="${nkUwLabsOpen}" aria-label="Lab values">${nkUwIcon('labs')}<span class="nk-uw-lbl">Lab Values</span></button>`
      + `<button type="button" class="nk-uw-tbtn nk-uw-hide-xs${nkUwCalcOpen ? ' is-on' : ''}" data-uw-act="calc" aria-pressed="${nkUwCalcOpen}" aria-label="Calculator">${nkUwIcon('calc')}<span class="nk-uw-lbl">Calc</span></button>`
      + `<button type="button" class="nk-uw-tbtn" data-uw-act="font" aria-label="Text size ${esc(fontPx)}"><span class="nk-uw-aa">A</span></button>`
      + `<button type="button" class="nk-uw-tbtn" data-uw-act="theme" aria-label="Reverse color">${nkUwIcon('theme')}<span class="nk-uw-lbl nk-uw-hide-md">Color</span></button>`;
    wrap.querySelectorAll('[data-uw-act]').forEach(btn => {
      btn.addEventListener('click', ev => {
        ev.stopPropagation();
        const act = btn.dataset.uwAct;
        if (act === 'layout') nkUwToggleLayout();
        else if (act === 'labs') nkUwToggleLabs();
        else if (act === 'calc') nkUwToggleCalc();
        else if (act === 'font') nkUwCycleFont();
        else if (act === 'theme') nkUwToggleTheme();
      });
    });
    return { wrap, railOn };
  }

  function nkUwApplySessionChrome() {
    if (nkUwApplying) return;
    nkUwApplying = true;
    nkUwObserver?.disconnect();
    try {
      const page = document.querySelector('.qbank-session-page');
      const { s, q } = nkUwCurrentSessionQuestion();
      if (!page || !s || !nkUwIsUworldQuestion(q)) {
        nkUwTeardown();
        return;
      }
      const wrap = page.querySelector('.nk-v114-session');
      if (!wrap) { nkUwTeardown(); return; }

      const html = document.documentElement;
      const layout = nkUwLayout();
      const railOpen = nkUwRailOpen();
      const hasSupport = Boolean(wrap.querySelector('.nk-study-support'));
      html.classList.add('nk-uw-active');
      html.classList.toggle('nk-uw-split-on', layout === 'split');
      html.classList.toggle('nk-uw-rail-on', railOpen);
      html.classList.toggle('nk-uw-has-support', hasSupport);
      html.style.setProperty('--nk-uw-font-size', NK_UW_FONT_SIZES[nkUwFontIndex()]);

      // Unified single full-width steel-blue UWorld header bar.
      const head = wrap.querySelector('.nk-session-head');
      if (head) {
        head.querySelector('.nk-uw-rail-btn')?.remove();
        head.querySelector('.nk-uw-tools')?.remove();
        head.querySelector('.nk-uw-qid')?.remove();
        const backBtn = head.querySelector('.nk-session-back');
        const railBtn = document.createElement('button');
        railBtn.type = 'button';
        railBtn.className = `nk-uw-rail-btn${railOpen ? ' is-on' : ''}`;
        railBtn.setAttribute('aria-pressed', railOpen ? 'true' : 'false');
        railBtn.setAttribute('aria-label', railOpen ? 'Hide question list' : 'Show question list');
        railBtn.innerHTML = nkUwIcon('sidebar');
        railBtn.addEventListener('click', ev => { ev.stopPropagation(); nkUwToggleRail(); });
        if (backBtn) backBtn.after(railBtn); else head.prepend(railBtn);

        const countEl = head.querySelector('.nk-session-count');
        if (countEl) {
          const qidEl = document.createElement('span');
          qidEl.className = 'nk-uw-qid';
          const shortId = nkUwShortId(q);
          qidEl.textContent = shortId ? `ID: ${shortId}` : 'UWorld';
          countEl.appendChild(qidEl);
        }
        const actions = head.querySelector('.q-actions');
        const { wrap: tools } = nkUwBuildTools(s);
        if (actions) head.insertBefore(tools, actions);
        else head.appendChild(tools);
      }

      // Left numbered item rail inside workspace body wrapper.
      const qShell = wrap.querySelector('.question-shell');
      if (qShell) {
        let bodyWrap = wrap.querySelector('.nk-uw-body');
        if (!bodyWrap) {
          bodyWrap = document.createElement('div');
          bodyWrap.className = 'nk-uw-body';
          qShell.parentNode.insertBefore(bodyWrap, qShell);
          bodyWrap.appendChild(qShell);
        }
        bodyWrap.querySelector('.nk-uw-rail')?.remove();
        const rail = nkUwBuildRail(s);
        if (rail) {
          bodyWrap.insertBefore(rail, qShell);
          const act = rail.querySelector('.is-active');
          if (act && rail.clientHeight > 0) {
            const top = act.offsetTop, h = act.offsetHeight;
            if (top < rail.scrollTop) rail.scrollTop = top;
            else if (top + h > rail.scrollTop + rail.clientHeight) rail.scrollTop = top + h - rail.clientHeight;
          }
        }
      }

      // Bottom blue bar metadata label (mode + collection) between Prev and Next.
      const footInner = document.querySelector('.nk-session-footer .fixed-actions-inner');
      if (footInner) {
        footInner.querySelector('.nk-uw-foot-meta')?.remove();
        const col = (typeof NK_UWORLD_COLLECTIONS !== 'undefined' && NK_UWORLD_COLLECTIONS.find(r => r.subject === q.subject)?.collection) || q.subject || 'UWorld';
        const modeLabel = s.mode === 'exam' ? 'Timed Exam' : s.mode === 'review' ? 'Review Mode' : 'Tutor Mode';
        const meta = document.createElement('div');
        meta.className = 'nk-uw-foot-meta';
        meta.innerHTML = `<strong>${esc(modeLabel)}</strong><span>${esc(col)}</span>`;
        const nextBtn = footInner.querySelector('.primary-btn');
        if (nextBtn) footInner.insertBefore(meta, nextBtn); else footInner.appendChild(meta);
      }

      // Restore persistent docked Lab Values drawer & Calculator if open.
      nkUwEnsureLabsDrawer();
      nkUwEnsureCalcOverlay();
      nkUwSyncToolStates();

      // Group consecutive explanation figures into balanced 2-column grids.
      nkUwGroupFigures(wrap);

      // Non-destructive strikethrough controls inside reserved right column.
      nkUwSyncStrikethrough(true);

      // Measure header and footer heights so panes never hide behind bars.
      nkUwMeasureChrome();
    } finally {
      nkUwApplying = false;
      nkUwStartObserver();
    }
  }

  function nkUwStartObserver() {
    if (typeof MutationObserver === 'undefined') return;
    const root = document.getElementById('app');
    if (!root) return;
    if (!nkUwObserver) {
      nkUwObserver = new MutationObserver(() => {
        if (!nkUwApplying) {
          try { nkUwApplySessionChrome(); } catch (_) {}
        }
      });
    }
    nkUwObserver.observe(root, { childList: true });
  }

  // Wrap render() and nkPatchPracticeOutcome(), plus observe #app child swaps so
  // transaction-committed renders (question_interaction.js nkInteractionRender)
  // always keep the full UWorld workspace, rail, and docked Lab Values alive.
  const nkUwOriginalRender = render;
  render = function () {
    const out = nkUwOriginalRender.apply(this, arguments);
    try { nkUwApplySessionChrome(); } catch (_) {}
    return out;
  };
  if (typeof nkPatchPracticeOutcome === 'function') {
    const nkUwOriginalPatch = nkPatchPracticeOutcome;
    nkPatchPracticeOutcome = function () {
      const ok = nkUwOriginalPatch.apply(this, arguments);
      if (ok) {
        try {
          const { q } = nkUwCurrentSessionQuestion();
          if (nkUwIsUworldQuestion(q)) {
            document.documentElement.classList.add('nk-uw-has-support');
            const wrap = document.querySelector('.qbank-session-page .nk-v114-session');
            if (wrap) { nkUwGroupFigures(wrap); nkUwSyncStrikethrough(true); }
            nkUwMeasureChrome();
          }
        } catch (_) {}
      }
      return ok;
    };
  }
  function nkUwOnHash() {
    try { nkUwApplySessionChrome(); } catch (_) {}
  }
  window.addEventListener('hashchange', nkUwOnHash);
  window.addEventListener('resize', () => {
    if (document.documentElement.classList.contains('nk-uw-active')) {
      nkUwMeasureChrome();
      nkUwSyncToolStates();
    }
  });
  document.addEventListener('keydown', ev => {
    if (ev.key === 'Escape') {
      nkUwCloseOverlays();
      nkUwSyncToolStates();
    }
  });
  if (typeof document !== 'undefined') nkUwStartObserver();
  /* NK_UWORLD_WORKSPACE_V1_END */
