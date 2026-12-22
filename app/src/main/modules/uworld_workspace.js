  /* NK_UWORLD_WORKSPACE_V1_START
   * Shared UWorld-inspired study workspace for Practice, Timed CBT and Review
   * across every bank (single engine, presentation + local study tools only).
   * Zero session/attempt state mutation, zero tutorial bloat.
   */
  const NK_UW_FONT_SIZES = ['15px', '16px', '17.5px', '19px'];
  const NK_UW_LAYOUT_KEY = 'nk_uw_layout_v1';
  const NK_UW_FONT_KEY = 'nk_uw_font_v1';
  const NK_UW_RAIL_KEY = 'nk_uw_rail_v1';
  const nkUwStruckMap = new Map();
  let nkUwCalcExpr = '';
  let nkUwLabQuery = '';
  let nkUwGallery = { assets: [], index: 0 };

  const NK_UW_LABS = [
    ['Serum / Electrolytes', [
      ['Sodium (Na⁺)', '136–146 mEq/L'],
      ['Potassium (K⁺)', '3.5–5.0 mEq/L'],
      ['Chloride (Cl⁻)', '95–105 mEq/L'],
      ['Bicarbonate (HCO₃⁻)', '22–28 mEq/L'],
      ['Calcium (total)', '8.4–10.2 mg/dL'],
      ['Calcium (ionized)', '4.5–5.6 mg/dL'],
      ['Magnesium (Mg²⁺)', '1.5–2.0 mEq/L'],
      ['Phosphorus', '3.0–4.5 mg/dL'],
      ['Osmolality', '275–295 mOsm/kg'],
    ]],
    ['Renal / Metabolic', [
      ['BUN', '7–20 mg/dL'],
      ['Creatinine', '0.6–1.2 mg/dL'],
      ['Glucose (fasting)', '70–100 mg/dL'],
      ['HbA1c', '<5.7%'],
      ['Uric acid', '3.0–8.2 mg/dL'],
      ['Albumin', '3.5–5.5 g/dL'],
      ['Total protein', '6.0–7.8 g/dL'],
    ]],
    ['ABG (Arterial)', [
      ['pH', '7.35–7.45'],
      ['PaCO₂', '33–45 mm Hg'],
      ['PaO₂', '75–105 mm Hg'],
      ['HCO₃⁻', '22–28 mEq/L'],
      ['Lactate', '0.5–2.0 mEq/L'],
    ]],
    ['Hematology (CBC / Coags)', [
      ['Hemoglobin (M / F)', '13.5–17.5 / 12.0–16.0 g/dL'],
      ['Hematocrit (M / F)', '41–53% / 36–46%'],
      ['MCV', '80–100 fL'],
      ['WBC count', '4,500–11,000 /mm³'],
      ['Platelets', '150,000–400,000 /mm³'],
      ['Reticulocytes', '0.5–1.5%'],
      ['PT / INR', '11–15 s / 0.8–1.2'],
      ['aPTT', '25–40 s'],
      ['ESR (M / F)', '0–15 / 0–20 mm/h'],
    ]],
    ['Hepatic / Lipids / Pancreas', [
      ['AST (SGOT)', '12–38 U/L'],
      ['ALT (SGPT)', '10–40 U/L'],
      ['Alkaline phosphatase', '25–100 U/L'],
      ['Bilirubin (total / direct)', '0.1–1.0 / 0.0–0.3 mg/dL'],
      ['Amylase / Lipase', '25–125 / 13–60 U/L'],
      ['Total cholesterol', '<200 mg/dL'],
      ['LDL / HDL', '<100 / >40 mg/dL'],
      ['Triglycerides', '<150 mg/dL'],
    ]],
    ['CSF / Urine', [
      ['CSF Opening pressure', '70–180 mm H₂O'],
      ['CSF WBC', '0–5 /mm³'],
      ['CSF Protein', '15–45 mg/dL'],
      ['CSF Glucose', '40–70 mg/dL (⅔ serum)'],
      ['Urine Osmolality', '50–1,200 mOsm/kg'],
      ['Urine Specific gravity', '1.003–1.030'],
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

  function nkUwStrikeKey(session, qid) { return `${session?.id || 'local'}::${qid || ''}`; }
  function nkUwStruckSet(session, qid) {
    const key = nkUwStrikeKey(session, qid);
    if (!nkUwStruckMap.has(key)) nkUwStruckMap.set(key, new Set());
    return nkUwStruckMap.get(key);
  }
  function nkUwToggleStrike(letter) {
    const s = state?.activeSession;
    const qid = s?.questionIds?.[s.index];
    if (!s || !qid || !letter) return;
    if (s.mode === 'review' || (s.mode === 'practice' && s.submitted?.[qid])) return;
    const set = nkUwStruckSet(s, qid);
    if (set.has(letter)) set.delete(letter); else set.add(letter);
    nkUwSyncStrikethrough();
  }
  function nkUwSyncStrikethrough() {
    const s = state?.activeSession;
    const qid = s?.questionIds?.[s.index];
    const locked = !s || !qid || s.mode === 'review' || (s.mode === 'practice' && Boolean(s.submitted?.[qid]));
    const set = !locked ? nkUwStruckSet(s, qid) : null;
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
        badge.textContent = '×';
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
          const cur = state?.activeSession;
          const cid = cur?.questionIds?.[cur.index];
          if (!cur || !cid || cur.mode === 'review' || (cur.mode === 'practice' && cur.submitted?.[cid])) return;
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
    // Tokenize numbers & operators without eval/Function.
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
    document.getElementById('nk-uw-labs')?.remove();
    document.getElementById('nk-uw-calc')?.remove();
    document.getElementById('nk-uw-gallery')?.remove();
  }

  function nkUwRenderLabsBody() {
    const q = nkUwLabQuery.trim().toLowerCase();
    const sections = NK_UW_LABS.map(([group, rows]) => {
      const filtered = q ? rows.filter(([k, v]) => k.toLowerCase().includes(q) || v.toLowerCase().includes(q) || group.toLowerCase().includes(q)) : rows;
      if (!filtered.length) return '';
      return `<section class="nk-uw-lab-group"><h4>${esc(group)}</h4><table><tbody>${filtered.map(([k, v]) => `<tr><td>${esc(k)}</td><td>${esc(v)}</td></tr>`).join('')}</tbody></table></section>`;
    }).join('');
    return sections || '<p class="nk-uw-lab-empty">No matching lab values.</p>';
  }

  function nkUwToggleLabs() {
    const existing = document.getElementById('nk-uw-labs');
    if (existing) { existing.remove(); return; }
    document.getElementById('nk-uw-calc')?.remove();
    const drawer = document.createElement('aside');
    drawer.id = 'nk-uw-labs';
    drawer.className = 'nk-uw-drawer';
    drawer.setAttribute('role', 'dialog');
    drawer.setAttribute('aria-label', 'Reference lab values');
    drawer.innerHTML = `<div class="nk-uw-drawer-head"><strong>Lab Values</strong><button type="button" class="nk-uw-drawer-close" aria-label="Close lab values">×</button></div>`
      + `<div class="nk-uw-drawer-search"><input type="search" placeholder="Search labs" value="${esc(nkUwLabQuery)}" aria-label="Search lab values"></div>`
      + `<div class="nk-uw-drawer-body">${nkUwRenderLabsBody()}</div>`;
    drawer.querySelector('.nk-uw-drawer-close').onclick = () => drawer.remove();
    drawer.querySelector('input').addEventListener('input', ev => {
      nkUwLabQuery = ev.target.value;
      drawer.querySelector('.nk-uw-drawer-body').innerHTML = nkUwRenderLabsBody();
    });
    document.body.appendChild(drawer);
    setTimeout(() => drawer.querySelector('input')?.focus?.(), 20);
  }

  function nkUwToggleCalc() {
    const existing = document.getElementById('nk-uw-calc');
    if (existing) { existing.remove(); return; }
    document.getElementById('nk-uw-labs')?.remove();
    const box = document.createElement('aside');
    box.id = 'nk-uw-calc';
    box.className = 'nk-uw-calc';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', 'Calculator');
    const keys = ['7','8','9','/','4','5','6','*','1','2','3','-','C','0','.','+','√','(',')','='];
    box.innerHTML = `<div class="nk-uw-drawer-head"><strong>Calculator</strong><button type="button" class="nk-uw-drawer-close" aria-label="Close calculator">×</button></div>`
      + `<div class="nk-uw-calc-disp" aria-live="polite">${esc(nkUwCalcExpr || '0')}</div>`
      + `<div class="nk-uw-calc-keys">${keys.map(k => `<button type="button" data-k="${k}">${k === '*' ? '×' : k === '/' ? '÷' : k}</button>`).join('')}</div>`;
    const disp = box.querySelector('.nk-uw-calc-disp');
    box.querySelector('.nk-uw-drawer-close').onclick = () => box.remove();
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
    nkUwWritePref(NK_UW_RAIL_KEY, nkUwRailOpen() ? '0' : '1');
    nkUwApplySessionChrome();
  }
  function nkUwToggleTheme() {
    const isDark = document.documentElement.getAttribute('data-nk-theme') === 'dark';
    if (window.NKQ_UI && typeof window.NKQ_UI.setTheme === 'function') window.NKQ_UI.setTheme(isDark ? 'light' : 'dark');
    else document.documentElement.setAttribute('data-nk-theme', isDark ? 'light' : 'dark');
  }

  function nkUwGroupFigures(root) {
    const container = root.querySelector('.nk-uworld-reading, .nk-source-section .feedback-body, .nk-marrow-ordered');
    if (!container) return;
    const allFigs = [...container.querySelectorAll('.nk-uworld-figure, .nk-marrow-figure')];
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
    // Pair consecutive figures into a balanced 2-column grid on tablet/desktop.
    let node = container.firstElementChild;
    while (node) {
      if (node.matches('.nk-uworld-figure, .nk-marrow-figure')) {
        const run = [node];
        let next = node.nextElementSibling;
        while (next && next.matches('.nk-uworld-figure, .nk-marrow-figure')) {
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
    const flagged = state?.notStudied || {};
    const marks = session.reviewFlags || {};
    const bookmarks = state?.bookmarks || {};
    const frag = document.createDocumentFragment();
    ids.forEach((id, i) => {
      const q = (typeof BY_ID !== 'undefined' && BY_ID[id]) || null;
      const ans = session.answers?.[id];
      const sub = Boolean(session.submitted?.[id]);
      const isFlagged = Boolean(flagged[String(id)]?.on === true);
      const isMarked = Boolean(marks[String(id)] || bookmarks[String(id)]);
      let status = 'unseen', mark = '';
      if (isFlagged) { status = 'ns'; mark = '⚑'; }
      else if (exam) {
        if (isMarked) { status = 'flag'; mark = '⚑'; }
        else if (ans != null && ans !== '') { status = 'ans'; mark = '•'; }
      } else if (sub && q) {
        const ok = Number(q.correctOption) === Number(ans);
        status = ok ? 'ok' : 'bad';
        mark = ok ? '✓' : '×';
      } else if (ans != null && ans !== '') { status = 'ans'; mark = '•'; }
      else if (isMarked) { status = 'flag'; mark = '⚑'; }
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `nk-uw-rail-item${i === session.index ? ' is-active' : ''}`;
      btn.setAttribute('aria-label', `Question ${i + 1}${status === 'ok' ? ', correct' : status === 'bad' ? ', incorrect' : status === 'ans' ? ', answered' : status === 'flag' ? ', marked' : ''}`);
      if (i === session.index) btn.setAttribute('aria-current', 'true');
      btn.innerHTML = `<span>${i + 1}</span><i class="is-${status}" aria-hidden="true">${mark}</i>`;
      btn.addEventListener('click', () => window.QB?.goIndex?.(i));
      frag.appendChild(btn);
    });
    nav.appendChild(frag);
    return nav;
  }

  function nkUwToolbarMarkup(s, q) {
    const layout = nkUwLayout();
    const fontPx = NK_UW_FONT_SIZES[nkUwFontIndex()];
    const railOpen = nkUwRailOpen();
    const metaParts = [];
    if (q?.bank === 'UWorld') metaParts.push('UWorld');
    else if (q?.bank) metaParts.push(q.bank);
    if (q?.subject && q.bank !== 'UWorld') metaParts.push(q.subject);
    else if (q?.subject && typeof NK_UWORLD_COLLECTIONS !== 'undefined') {
      const col = NK_UWORLD_COLLECTIONS.find(r => r.subject === q.subject);
      if (col?.collection) metaParts.push(col.collection);
    }
    const modeLabel = s.mode === 'exam' ? 'Timed' : s.mode === 'review' ? 'Review' : 'Practice';
    return `<div class="nk-uw-toolbar" role="toolbar" aria-label="Study tools">`
      + `<div class="nk-uw-tb-left">`
      + `<button type="button" class="nk-uw-tb-btn nk-uw-hide-mobile${railOpen ? ' is-on' : ''}" data-uw-act="rail" aria-pressed="${railOpen}" aria-label="Toggle question list"><span>Items</span></button>`
      + `<span class="nk-uw-tb-meta">${esc([modeLabel, ...metaParts].join(' · '))}</span>`
      + `</div>`
      + `<div class="nk-uw-tb-right">`
      + `<button type="button" class="nk-uw-tb-btn nk-uw-hide-compact${layout === 'split' ? ' is-on' : ''}" data-uw-act="layout" aria-pressed="${layout === 'split'}" aria-label="Toggle split view"><span>${layout === 'split' ? 'Split' : 'Stack'}</span></button>`
      + `<button type="button" class="nk-uw-tb-btn" data-uw-act="labs" aria-label="Lab values"><span>Labs</span></button>`
      + `<button type="button" class="nk-uw-tb-btn nk-uw-hide-mobile" data-uw-act="calc" aria-label="Calculator"><span>Calc</span></button>`
      + `<button type="button" class="nk-uw-tb-btn" data-uw-act="font" aria-label="Text size ${esc(fontPx)}"><span>A+</span></button>`
      + `<button type="button" class="nk-uw-tb-btn" data-uw-act="theme" aria-label="Toggle dark mode"><span>Color</span></button>`
      + `</div></div>`;
  }

  function nkUwApplySessionChrome() {
    const page = document.querySelector('.qbank-session-page');
    const s = state?.activeSession;
    if (!page || !s) { nkUwCloseOverlays(); return; }
    const wrap = page.querySelector('.nk-v114-session');
    if (!wrap) return;
    const q = (typeof BY_ID !== 'undefined' && BY_ID[s.questionIds?.[s.index]]) || null;
    const layout = nkUwLayout();
    const railOpen = nkUwRailOpen();
    page.classList.toggle('nk-uw-split-on', layout === 'split');
    page.classList.toggle('nk-uw-rail-on', railOpen);
    page.style.setProperty('--nk-uw-font-size', NK_UW_FONT_SIZES[nkUwFontIndex()]);

    // Slim UWorld tool strip right beneath the session header and progress hairline.
    const anchor = wrap.querySelector('.nk-session-progress') || wrap.querySelector('.nk-session-head');
    if (anchor) {
      let tb = wrap.querySelector('.nk-uw-toolbar');
      const html = nkUwToolbarMarkup(s, q);
      if (!tb) {
        const tmp = document.createElement('div');
        tmp.innerHTML = html;
        tb = tmp.firstElementChild;
        anchor.after(tb);
      } else {
        tb.outerHTML = html;
        tb = wrap.querySelector('.nk-uw-toolbar');
      }
      tb.querySelectorAll('[data-uw-act]').forEach(btn => {
        btn.addEventListener('click', () => {
          const act = btn.dataset.uwAct;
          if (act === 'rail') nkUwToggleRail();
          else if (act === 'layout') nkUwToggleLayout();
          else if (act === 'labs') nkUwToggleLabs();
          else if (act === 'calc') nkUwToggleCalc();
          else if (act === 'font') nkUwCycleFont();
          else if (act === 'theme') nkUwToggleTheme();
        });
      });
    }

    // Left item rail inside a body wrapper on tablet/desktop.
    const qShell = wrap.querySelector('.question-shell');
    if (qShell) {
      let bodyWrap = wrap.querySelector('.nk-uw-body');
      if (!bodyWrap) {
        bodyWrap = document.createElement('div');
        bodyWrap.className = 'nk-uw-body';
        qShell.parentNode.insertBefore(bodyWrap, qShell);
        bodyWrap.appendChild(qShell);
      }
      const oldRail = bodyWrap.querySelector('.nk-uw-rail');
      oldRail?.remove();
      if (railOpen) {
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
    }

    // Group consecutive figures in explanations into balanced 2-col grids.
    nkUwGroupFigures(wrap);

    // Ensure non-destructive strikethrough controls sit on unanswered options.
    nkUwSyncStrikethrough();
  }

  // Wrap render() so every session route gets the shared workspace automatically,
  // skipping mid-transaction calls so focus and scroll preservation remain intact.
  const nkUwOriginalRender = render;
  render = function () {
    const out = nkUwOriginalRender.apply(this, arguments);
    if (typeof nkInteractionTransaction !== 'undefined' && nkInteractionTransaction) return out;
    try { nkUwApplySessionChrome(); } catch (_) {}
    return out;
  };
  if (typeof nkPatchPracticeOutcome === 'function') {
    const nkUwOriginalPatch = nkPatchPracticeOutcome;
    nkPatchPracticeOutcome = function () {
      const ok = nkUwOriginalPatch.apply(this, arguments);
      if (ok) {
        try {
          const wrap = document.querySelector('.qbank-session-page .nk-v114-session');
          if (wrap) { nkUwGroupFigures(wrap); nkUwSyncStrikethrough(); }
        } catch (_) {}
      }
      return ok;
    };
  }
  document.addEventListener('keydown', ev => {
    if (ev.key === 'Escape') nkUwCloseOverlays();
  });
  /* NK_UWORLD_WORKSPACE_V1_END */
