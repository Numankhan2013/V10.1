"""Deterministic UWorld screenshot-PDF extractor.

Each question is a run of screenshots: an unanswered page, an answered page,
scrolled explanation pages and "Exhibit Display" popups. The answered and
scrolled pages are views of one scrolling document, so they are aligned on
shared OCR lines into a single canvas. Text is read once (from the view where
the line is furthest from the clipped edges) and any text inside a table,
picture or popup is dropped: that is the OCR leakage the manual review removed.
Pictures and tables ship as source crops; popups give full-size exhibits.
"""
from collections import Counter, defaultdict
import re
import numpy as np
from difflib import SequenceMatcher
from regions import exhibit_figure, boxes, images
import header_id

# Header OCR can be lowercase and drop letters ("question l: 19972", "item 3 or40").
QID_RE = re.compile(r'Question\s*(?:[Il1|]\s*d?|d)\W{0,3}(\d{2,6})', re.I)
ITEM_RE = re.compile(r'[Il1|]tem[\W_]{0,3}(\d{1,3})\s*[o0]\s*[rfl1]\s*(\d{1,3})', re.I)
OPT_RE = re.compile(r'(?:^|\s)([A-J8])\s*[.,]\s+(.*)$')
PCT_RE = re.compile(r'\(\s*(\d{1,3})\s*%\s*\)?\s*$')
JUNK_RE = re.compile(r'[»«{}\\~^¥§¤©®|]|(?:\s[^\sA-Za-z0-9(\[\-–—•"“‘\'<>=≥≤±%/+.,]{2,}\s)|\b(?:[b-hj-z]\s){3,}')


def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


def bands(a):
    """Content band between the blue toolbar and the blue footer (crop-space y)."""
    g = a.astype(int)
    blue = (g[..., 2] > 120) & (g[..., 2] - g[..., 0] > 70)
    frac = blue.mean(axis=1)
    top = 48
    for y in range(0, min(90, len(frac))):
        if frac[y] > .5:
            top = y + 1
    bottom = a.shape[0]
    for y in range(min(300, a.shape[0]), a.shape[0] - 15):
        if frac[y:y + 15].min() > .5:   # the footer is a tall solid bar, not a rule
            bottom = y
            break
    return top + 2, bottom - 2


STATUS_RE = re.compile(r'Correct\s*answer|\b[Aa]\w{3}ered\s*correct|^\s*(?i:(In)?correct)\s*$')


def status_band(body):
    """(top, bottom) of the answered view's status panel ("Correct", "Answered correctly"), or None if unanswered.
    OCR can garble the whole panel ("Aaswered", "\ufffdrroo"); then three or more choices printed with
    their percentages and the "Explanation" heading below them still mark an answered view."""
    lines = sorted(body, key=lambda l: (l['y0'], l['x0']))
    hit = next((l for l in lines if STATUS_RE.search(l['text'])), None)
    if hit:
        return hit['y0'], hit['y0'] + 60
    pct = [l for l in lines if PCT_RE.search(l['text'])]
    expl = next((l for l in lines if re.fullmatch(r'\s*Explanation\s*', l['text'])), None)
    if len(pct) >= 3 and expl and expl['y0'] > pct[-1]['y1']:
        return pct[-1]['y1'], expl['y0']
    return None


class Page:
    def __init__(self, doc, n):
        self.n = n
        self.a = np.asarray(doc.image(n)).astype(np.int16)
        self.lines = doc.lines(n)
        self.top, self.bottom = bands(self.a)
        head = ' '.join(l['text'] for l in self.lines if l['y0'] < self.top + 4)
        m = QID_RE.search(head)
        self.qid = m.group(1) if m else None
        m = ITEM_RE.search(head)
        self.item = (int(m.group(1)), int(m.group(2))) if m else None
        self.exhibit = exhibit_figure(self.a, self.lines)
        for l in self.lines:
            l['text'] = re.sub(r'\s?[°º0o]\s?/\s?[o0]\b|%[o0]\b', '%', l['text'])
            l['text'] = re.sub(r'(\d)\s*%\s*[>)\]}]+', r'\1%)', l['text'])
            l['text'] = re.sub(r'\{(?=[^{}()]*\))', '(', l['text'])   # "{67%)", "{taste)"
        body = [l for l in self.lines if self.top <= l['y0'] and l['y1'] <= self.bottom + 2]
        self.body = body
        text = ' '.join(l['text'] for l in body)
        self.status = status_band(body)
        self.answered = self.status is not None
        self.unanswered = not self.answered and any(l['text'].strip().lower() == 'submit' for l in body)


def group_pages(pages):
    # Pages of one item are one question: a digit misread or dropped ("874"/"2299" for "814"/"22599"),
    # a header with no readable id, or a popup ("Exhibit Display", no "Mark" in its header) whose
    # header OCR is worse than the main screen's.
    def near(a, b):
        if len(a) == len(b):
            return sum(x != y for x, y in zip(a, b)) <= 1
        s, t = sorted((a, b), key=len)
        return len(t) - len(s) == 1 and any(t[:i] + t[i + 1:] == s for i in range(len(t)))
    run = []
    for p in pages + [None]:
        if p is not None and run and (not p.item or p.item == run[0].item):
            run.append(p); continue
        counts = {}
        for r in run:
            if r.qid:
                counts[r.qid] = counts.get(r.qid, 0) + (3 if getattr(r, 'main', False) else 1) + \
                    (10 if getattr(r, 'seen', False) else 0)
        main = max(counts, key=counts.get, default=None)
        last = max((i for i, r in enumerate(run) if r.item), default=-1)
        for i, r in enumerate(run):
            if not main:
                break
            if getattr(r, 'seen', False):   # read from the header image: trusted as is
                continue
            if r.qid is None:
                if i <= last:   # trailing pages with no header are left to the smoothing below
                    r.qid = main
            # Without an item header a changed digit may be the next question (2057, 2058): only a dropped digit counts.
            elif r.item and (not getattr(r, 'main', True) or near(r.qid, main)) or \
                    not r.item and near(r.qid, main) and len(r.qid) != len(main):
                r.qid = main
        run = [p] if p is not None and p.item else []
    # Smooth isolated OCR misreads of the question id.
    ids = [p.qid for p in pages]
    for i, p in enumerate(pages):
        prev = next((ids[j] for j in range(i - 1, -1, -1) if ids[j]), None)
        nxt = next((ids[j] for j in range(i + 1, len(ids)) if ids[j]), None)
        if getattr(p, 'seen', False):
            continue
        if (p.qid is None or (prev == nxt and p.qid != prev)) and prev and (prev == nxt or p.qid is None):
            p.qid = prev
    groups = []
    for p in pages:
        if groups and groups[-1][0].qid == p.qid:
            groups[-1].append(p)
        else:
            groups.append([p])
    return groups


def align(views):
    """Canvas offset per view from shared OCR lines (mode of y differences)."""
    offsets = {views[0].n: 0.0}
    for prev, cur in zip(views, views[1:]):
        diffs = []
        pk = {}
        for l in prev.body:
            k = norm(l['text'])
            if len(k) >= 12:
                pk.setdefault(k, []).append(l)
        for l in cur.body:
            for m in pk.get(norm(l['text']), []):
                if abs(m['x0'] - l['x0']) < 6:
                    diffs.append(round(m['y0'] - l['y0']))
        if diffs:
            d, _ = Counter(diffs).most_common(1)[0]
            near = [x for x in diffs if abs(x - d) <= 2]
            offsets[cur.n] = offsets[prev.n] + float(np.median(near))
        else:
            offsets[cur.n] = offsets[prev.n] + pixel_shift(prev, cur)
    return offsets, True


def pixel_shift(prev, cur):
    """Scroll distance between two views from their pixels; no overlap means they abut."""
    top, bot = max(prev.top, cur.top), min(prev.bottom, cur.bottom)
    A = prev.a[top:bot, :1000:2].mean(axis=2)
    B = cur.a[top:bot, :1000:2].mean(axis=2)
    H = A.shape[0]
    best, best_d = 1e9, None
    for d in range(4, H - 40):
        diff = np.abs(A[d:] - B[:H - d])
        # ignore rows that are pure background in both (would match anything)
        busy = (A[d:].std(axis=1) > 6) | (B[:H - d].std(axis=1) > 6)
        if busy.sum() < 25:
            continue
        m = diff[busy].mean()
        if m < best:
            best, best_d = m, d
    if best_d is not None and best < 6:
        return float(best_d)
    return float(prev.bottom - prev.top)


def inside(l, box, oy, pad=3):
    cy = (l['y0'] + l['y1']) / 2 + oy
    cx = (l['x0'] + l['x1']) / 2
    return box[0] - pad <= cx <= box[2] + pad and box[1] - pad <= cy <= box[3] + pad


def clipped(box, view, margin=12):
    return box[1] <= view.top + margin or box[3] >= view.bottom - margin


def thumb(a, box):
    from PIL import Image
    x0, y0, x1, y1 = [int(v) for v in box]
    im = Image.fromarray(a[y0:y1, x0:x1].astype(np.uint8)).convert('L').resize((48, 48))
    v = np.asarray(im, float).ravel()
    v -= v.mean()
    n = np.linalg.norm(v)
    return v / n if n else v


def paragraphs(lines):
    out, cur, last = [], [], None
    if not lines:
        return out
    gaps = [b['cy'] - a['cy'] for a, b in zip(lines, lines[1:]) if 0 < b['cy'] - a['cy'] < 40]
    step = float(np.median(gaps)) if gaps else 25.0
    for l in lines:
        t = l['text'].strip()
        new = last is not None and (l['cy'] - last['cy'] > step * 1.45 or re.match(r'^\(Choices?\s+[A-J]', t))
        if new and cur:
            out.append(cur); cur = []
        cur.append(t)
        last = l
    if cur:
        out.append(cur)
    res = []
    for p in out:
        s = ''
        for t in p:
            if s.endswith('-') and t[:1].islower():
                s = s[:-1] + t
            else:
                s = (s + ' ' + t).strip()
        res.append(re.sub(r'\s+', ' ', s))
    return res


def collect(views, offsets, zones, y_min, y_max):
    """Lines of several aligned views, each kept once from its least-clipped view."""
    cands = []
    for v in views:
        oy = offsets.get(v.n)
        if oy is None:
            continue
        for l in v.body:
            cy = (l['y0'] + l['y1']) / 2 + oy
            if not (y_min < cy < y_max) or l['x0'] > 1000:
                continue
            if any(inside(l, z, oy) for z in zones):
                continue
            if not re.search(r'[A-Za-z]{3}', l['text']) and len(l['text']) < 16:
                continue
            cands.append({'text': l['text'], 'cy': cy, 'x0': l['x0'], 'edge': min(l['y0'] - v.top, v.bottom - l['y1'])})
    cands.sort(key=lambda c: c['cy'])
    kept = []
    for c in cands:
        dup = next((k for k in kept if abs(k['cy'] - c['cy']) < 7 and abs(k['x0'] - c['x0']) < 40), None)
        if dup:
            if c['edge'] > dup['edge']:
                kept[kept.index(dup)] = c
        else:
            kept.append(c)
    rows = []
    for l in sorted([k for k in kept if k['edge'] > 1], key=lambda c: c['cy']):
        if rows and abs(rows[-1][-1]['cy'] - l['cy']) < 6:
            rows[-1].append(l)
        else:
            rows.append([l])
    out = []
    for r in rows:
        r.sort(key=lambda c: c['x0'])
        gaps = [b['x0'] - a['x0'] - len(a['text']) * 6 for a, b in zip(r, r[1:])]
        out.append({**r[0], 'text': ' '.join(c['text'] for c in r), 'edge': min(c['edge'] for c in r),
                    'pieces': len(r), 'gap': max(gaps) if gaps else 0, 'longest': max(len(c['text']) for c in r)})
    return out


def option_box(view, lines, limit_y):
    """The bordered panel holding the answer choices (above the status panel)."""
    best = None
    for b in boxes(view.a, view.top, min(view.bottom, int(limit_y) + 2)):
        inner = [l for l in lines if inside(l, b, 0, pad=2)]
        score = sum(bool(OPT_RE.search(l['text']) or PCT_RE.search(l['text'])) for l in inner)
        if score >= 2 and (best is None or score > best[0]):
            best = (score, b)
    return best[1] if best else None


def split_options(lines):
    """Answer choices end with their '(NN%)' statistic; letters are read but not trusted."""
    lines = sorted(lines, key=lambda l: (l['y0'], l['x0']))
    split = []
    for l in lines:
        parts = [p for p in re.split(r'(?<=\d%\))\s+', l['text']) if p.strip()]
        if len(parts) == 1:
            parts = re.split(r'\s(?=(?:[vVxX]\s)?[B-J]\.\s)', l['text'])
        if len(parts) > 1 and all(len(p) > 3 for p in parts):
            for k, p in enumerate(parts):
                split.append({**l, 'text': p, 'y0': l['y0'] + k * .1, 'y1': l['y1'] + k * .1})
        else:
            split.append(l)
    lines = split
    # A right-aligned "(24%)" can sort just above its own choice; join it to that row.
    alone = [l for l in lines if re.fullmatch(r'\(\s*\d{1,3}\s*%\s*\)?', l['text'].strip())]
    rows = [dict(l) for l in lines if l not in alone]
    for p in alone:
        overlap = lambda r: min(r['y1'], p['y1']) - max(r['y0'], p['y0'])
        row = max((r for r in rows if len(r['text'].strip()) > 3), key=overlap, default=None)   # not a radio "0"
        if row is not None and overlap(row) > 0 and 0 < p['x0'] - row['x1'] < 80 and not PCT_RE.search(row['text']):
            row['text'] = row['text'].rstrip() + ' ' + p['text'].strip()
        else:
            rows.append(p)
    lines = sorted(rows, key=lambda l: l['y0'])
    chunks, cur = [], []
    has_pct = sum(bool(PCT_RE.search(l['text'])) for l in lines) >= 2
    for l in lines:
        t = l['text'].strip()
        if not t or re.fullmatch(r'[XVvx✓✗]', t):
            continue
        starts = OPT_RE.search(t)
        if (has_pct and not cur and chunks and not (starts and starts.start() < 8) and len(t) > 2
                and not PCT_RE.search(t) and l['y0'] - chunks[-1][-1]['y1'] < 16
                and l['x0'] >= chunks[-1][0]['x0'] + 15):
            # A wrapped choice whose percentage sits on its first line: the tail belongs
            # to that choice, and the percentage moves to the end.
            prev = chunks[-1]
            k = max(i for i, c in enumerate(prev) if PCT_RE.search(c['text']))
            pct = PCT_RE.search(prev[k]['text'])
            rest = prev[k]['text'][:pct.start()].strip()
            if rest:
                prev[k] = {**prev[k], 'text': rest}
            else:
                prev.pop(k)
            prev.append({**l, 'text': t + ' ' + pct.group(0).strip()})
            continue
        if cur and not has_pct and starts and l['y0'] - cur[-1]['y1'] > 6:
            chunks.append(cur); cur = []
        cur.append(l)
        if has_pct and PCT_RE.search(t):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    options = []
    for i, ch in enumerate(chunks):
        text = ' '.join(c['text'].strip() for c in ch)
        m = OPT_RE.search(text)
        body = m.group(2) if m and m.start() < 8 else re.sub(r'^\W{0,4}\w?\W{0,3}', '', text)
        letter = chr(65 + i)
        body = re.sub(r'^\W{0,3}(?:[O0@G6Qa(®]\W{0,2}\s*)?(?:' + letter + r'\b[.,]?|[A-J0-9]\s?[.,])\s+', '', body.strip())
        body = re.sub(r'\s+(?:[vV][xX]?|[xX][vVx]|Xx|v)\s*$', '', body)
        options.append({'letter': letter, 'read_letter': m.group(1) if m and m.start() < 8 else None,
                        'text': body.strip(), 'y': ch[0]['y0'], 'y1': ch[-1]['y1']})
    return options


def extract_question(views_all, pdf_sha):
    issues, notes = [], []
    qid = views_all[0].qid
    # Some PDFs store a question's screenshots newest-first; restore reading order.
    ia = next((i for i, v in enumerate(views_all) if v.answered and not v.exhibit), None)
    iu = next((i for i, v in enumerate(views_all) if v.unanswered and not v.exhibit), None)
    if ia is not None and iu is not None and iu > ia:
        views_all = views_all[::-1]
    pages = sorted(v.n for v in views_all)
    answered = next((i for i, v in enumerate(views_all) if v.answered and not v.exhibit), None)
    if answered is None:
        return None, ['no answered page']
    ans = views_all[answered]
    scroll = [v for v in views_all[answered:] if not v.exhibit]
    offsets, ok = align(scroll)
    if not ok:
        issues.append('scroll alignment failed')
        scroll = [v for v in scroll if offsets.get(v.n) is not None]
    # ---- question, options, statistics from the answered view
    lines = sorted(ans.body, key=lambda l: (l['y0'], l['x0']))
    opt_box = option_box(ans, lines, ans.status[0])
    if opt_box is None:
        return None, ['options panel not found']
    opt_lines = [l for l in lines if inside(l, opt_box, 0, pad=2) and l['x0'] > opt_box[0] + 4]
    options = split_options(opt_lines)
    for o in options:
        m = PCT_RE.search(o['text'])
        o['selection_percent'] = int(m.group(1)) if m and int(m.group(1)) <= 100 else None
        o['text'] = PCT_RE.sub('', o['text']).strip()
        o['text'] = re.sub(r'\s*\(\s*\d{1,3}\s*%?\s*$', '', o['text']).strip()
    first_opt_y = opt_box[1]
    # The stem is read from the views before answering (it may span several scrolls and a
    # picture); the answered view is used only when it is the sole view.
    stem_views = [v for v in views_all[:answered] if not v.exhibit] or [ans]
    soff, _ = align(stem_views)
    last = stem_views[-1]
    sl = sorted(last.body, key=lambda l: (l['y0'], l['x0']))
    stem_box = opt_box if last is ans else option_box(last, sl, last.bottom)
    cut = soff[last.n] + (stem_box[1] if stem_box else (opt_box[1] if last is ans else last.bottom))
    # ---- regions helper: reject answer panels, stat banners, zoom toolbars, watermarks, and solid blue footer crops
    UI_CHROME_RE = re.compile(
        r'Answered\s*correct|Correct\s*answer|Time\s*Spent|Version|Block\s*Time\s*Elapsed|'
        r'My\s*Notebook|Flashcards|End\s*Block|Zoom\s+(?:In|Out)|t\.me/|USMLEWorld',
        re.I,
    )

    def is_ui_panel(v, b, kind, inner):
        texts = [l['text'] for l in inner]
        if any(UI_CHROME_RE.search(t) for t in texts):
            return True
        if any(re.fullmatch(r'\s*Submit\s*', t, re.I) for t in texts):
            return True
        opt_hits = sum(bool(OPT_RE.search(t) or PCT_RE.search(t)) for t in texts)
        # Filter BOTH bordered tables AND inline image crops of the option panel / highlighted choice row.
        if opt_hits >= 2:
            return True
        if any(OPT_RE.search(t) and PCT_RE.search(t) for t in texts) and (b[3] - b[1]) <= 64:
            return True
        x0, y0, x1, y1 = max(0, int(b[0])), max(0, int(b[1])), min(v.a.shape[1], int(b[2])), min(v.a.shape[0], int(b[3]))
        if y1 - y0 >= 8 and x1 - x0 >= 20:
            crop = v.a[y0:y1, x0:x1]
            blue = (crop[..., 2] > 120) & (crop[..., 2] - crop[..., 0] > 70) & (crop[..., 2] - crop[..., 1] > 45) & (crop[..., 0] < 110)
            if blue[:min(4, blue.shape[0])].mean() > 0.55 or blue[max(0, blue.shape[0] - 4):].mean() > 0.55:
                return True
        return False

    def same_thumb(t1, t2, thresh=0.92):
        return float(np.dot(t1, t2)) > thresh

    stem_zones, stem_media, clipped_stem = [], [], False
    for v in stem_views:
        for kind, found in (('table', boxes(v.a, v.top, v.bottom)), ('image', images(v.a, v.top, v.bottom, lines=v.body))):
            for b in found:
                cb = [b[0], b[1] + soff[v.n], b[2], b[3] + soff[v.n]]
                if cb[1] >= cut:
                    continue
                inner = [l for l in v.body if inside(l, b, 0)]
                if is_ui_panel(v, b, kind, inner):
                    continue
                stem_zones.append(cb)
                if not clipped(b, v):
                    stem_media.append({'kind': kind, 'canvas': [cb[0], cb[1] - 100000, cb[2], cb[3] - 100000], 'page': v.n,
                                       'bbox': [int(x) for x in b], 'role': 'question', 'thumb': thumb(v.a, b)})
                else:
                    clipped_stem = True
    stem_lines = collect(stem_views, soff, stem_zones, -1e9, cut)
    # The viewer marks the right choice with a green tick left of the radio button.
    green = []
    g = ans.a.astype(int)
    for o in options:
        y0, y1 = int(o['y']) - 4, int(o['y1']) + 4
        zone = g[max(0, y0):y1, 18:52]
        tick = ((zone[..., 1] > 100) & (zone[..., 1] - zone[..., 0] > 25) & (zone[..., 1] - zone[..., 2] > 15)).sum()
        green.append(tick)
    misread = [o['letter'] for o in options if o['read_letter'] and o['read_letter'].isalpha() and o['read_letter'] != o['letter']]
    if misread:
        issues.append('choice letters disagree with order: ' + ','.join(misread))
    for o in options:
        o.pop('y'); o.pop('y1'); o.pop('read_letter')
    stat_text = ' '.join(l['text'] for l in lines if ans.status[0] - 1 <= l['y0'] < ans.status[1])
    correct = None
    ca = next((i for i, l in enumerate(lines) if re.search(r'Correct\s*answer', l['text'])), None)
    if ca is not None:
        for l in lines[ca:ca + 6]:
            m = re.search(r'(?:answer\s+|^\s*)([A-J])\s*$', l['text'])
            if m and abs(l['x0'] - lines[ca]['x0']) < 30:
                correct = m.group(1); break
    tick_letter = options[int(np.argmax(green))]['letter'] if options and max(green) >= 3 and sorted(green)[-2:-1] != [max(green)] else None
    pct_line = re.search(r'(\d{1,3})\s*%\s*\W*\s*Answered', stat_text) or re.search(r'(\d{1,3})\s*%', stat_text)
    answered_pct = int(pct_line.group(1)) if pct_line and int(pct_line.group(1)) <= 100 else None
    by_pct = [o['letter'] for o in options if answered_pct is not None and o['selection_percent'] == answered_pct]
    pct_letter = by_pct[0] if len(by_pct) == 1 else None
    votes = [x for x in (tick_letter, pct_letter, correct) if x]
    if len(set(votes)) > 1:
        issues.append(f'correct answer signals disagree: tick {tick_letter}, percent {pct_letter}, text {correct}')
    correct = tick_letter or pct_letter or correct
    tm = re.search(r'(\d{1,2})\s*min\w*\W+(\d{1,2})\s*sec', stat_text) or re.search(r'(\d{1,2})\s*sec', stat_text)
    time_s = (int(tm.group(1)) * 60 + int(tm.group(2)) if tm and tm.lastindex == 2 else int(tm.group(1)) if tm else None)
    ver = re.search(r'\b(20[12]\d)\b', stat_text)
    stem = paragraphs(stem_lines)
    # ---- regions on every scroll view, mapped to canvas
    zones, media = [], []
    q_bottom = first_opt_y - 4
    for v in [x for x in views_all if not x.exhibit and offsets.get(x.n) is not None]:
        oy = offsets[v.n]
        for kind, found in (('table', boxes(v.a, v.top, v.bottom)), ('image', images(v.a, v.top, v.bottom, lines=v.body))):
            for b in found:
                # option list, stat panel, zoom toolbar, and blue footer crops are UI chrome, not content
                cb = [b[0], b[1] + oy, b[2], b[3] + oy]
                inner = [l for l in v.body if inside(l, b, 0)]
                if is_ui_panel(v, b, kind, inner):
                    continue
                zones.append(cb)
                if not clipped(b, v):
                    role = 'question' if (v is ans and b[3] <= q_bottom) else 'explanation'
                    media.append({'kind': kind, 'canvas': cb, 'page': v.n, 'bbox': [int(x) for x in b], 'role': role, 'thumb': thumb(v.a, b)})
    # Keep stem media from stem_views plus any unclipped stem item found only on ans (e.g., clipped on stem_views).
    ans_stem = [m for m in media if m['role'] == 'question']
    for m in ans_stem:
        if not any(same_thumb(m['thumb'], s['thumb'], 0.90) for s in stem_media):
            stem_media.append(m)
    media = [m for m in media if m['role'] != 'question'] + stem_media
    # ---- explanation lines on canvas, deduplicated
    # Search across ALL scroll views in case the "Explanation" heading scrolled below ans.
    expl_canvas_y = None
    for sv in scroll:
        hit = next((l['y0'] for l in sv.body if re.match(r'^\W*Explanation\W*$', l['text'])), None)
        if hit is not None:
            expl_canvas_y = hit + offsets[sv.n] + 8
            break
    if expl_canvas_y is None:
        notes = ['explanation heading not found']
        # Measure the actual bottom of status-panel OCR lines instead of a blind +53 px cutoff.
        status_re = re.compile(r'Correct\s*answer|Answered\s*correct|Time\s*Spent|Version|Incorrect|^\s*\d+\s*%\s*$|^\s*\d+\s*(?:min|sec)', re.I)
        stat_lines = [l for l in ans.body if ans.status[0] - 4 <= l['y0'] <= ans.status[1] + 24 and status_re.search(l['text']) and len(l['text']) < 85]
        stat_bottom = max((l['y1'] for l in stat_lines), default=ans.status[0] + 45)
        expl_canvas_y = stat_bottom + offsets[ans.n] + 1
    kept = collect(scroll, offsets, zones, expl_canvas_y, 1e9)
    # Subject / system / topic labels follow the objective as one spaced-out row.
    meta_i = next((i for i, k in enumerate(kept) if k.get('pieces', 1) >= 2 and k.get('gap', 0) > 60 and k.get('longest', 99) < 45 and
                   any(re.match(r'^\W*Educational\s+objective', x['text'], re.I) for x in kept[:i])), None)
    if meta_i is not None:
        kept = kept[:meta_i]
    obj_at = next((i for i, k in enumerate(kept) if re.match(r'^\W*Educational\s+objective', k['text'], re.I)), None)
    if obj_at is not None:
        for i in range(obj_at + 1, len(kept)):
            if SUBJECT_RE.match(kept[i]['text']) and len(kept[i]['text']) < 110:
                kept = kept[:i]; break
    texts = [k['text'] for k in kept]
    ref_i = next((i for i, t in enumerate(texts) if re.match(r'^\W*(References?|Copyright)\b', t)), len(texts))
    obj_i = next((i for i, t in enumerate(texts) if re.match(r'^\W*Educational\s+objective', t, re.I)), None)
    body = kept[:obj_i if obj_i is not None else ref_i]
    objective = ' '.join(t for t in texts[obj_i + 1:ref_i]) if obj_i is not None else ''
    if obj_i is not None and re.sub(r'^\W*Educational\s+objective\W*', '', texts[obj_i], flags=re.I):
        objective = (re.sub(r'^\W*Educational\s+objective\W*', '', texts[obj_i], flags=re.I) + ' ' + objective).strip()
    prose = paragraphs(body)
    # Approximate canvas y of each explanation paragraph so anchored figures interleave in source order.
    prose_with_y = []
    if body:
        p_gaps = [b['cy'] - a['cy'] for a, b in zip(body, body[1:]) if 0 < b['cy'] - a['cy'] < 40]
        p_step = float(np.median(p_gaps)) if p_gaps else 25.0
        cur_lines, last_l = [], None
        for l in body:
            t = l['text'].strip()
            new = last_l is not None and (l['cy'] - last_l['cy'] > p_step * 1.45 or re.match(r'^\(Choices?\s+[A-J]', t))
            if new and cur_lines:
                prose_with_y.append((cur_lines[0]['cy'], paragraphs(cur_lines)[0]))
                cur_lines = []
            cur_lines.append(l)
            last_l = l
        if cur_lines:
            prose_with_y.append((cur_lines[0]['cy'], paragraphs(cur_lines)[0]))
    # ---- exhibits: popups before the answer belong to the question
    exhibits = []
    for i, v in enumerate(views_all):
        if v.exhibit and v.exhibit[0]:
            exhibits.append({'kind': 'exhibit', 'page': v.n, 'bbox': [int(x) for x in v.exhibit[0]],
                             'role': 'question' if i < answered else 'explanation', 'thumb': thumb(v.a, v.exhibit[0])})
    # Cells of a table seen while it was half scrolled are not tables of their own.
    def covered(m, others):
        c = m['canvas']; area = max(1, (c[2] - c[0]) * (c[3] - c[1]))
        for o in others:
            if o is m or 'canvas' not in o:
                continue
            k = o['canvas']
            ix = max(0, min(c[2], k[2]) - max(c[0], k[0])); iy = max(0, min(c[3], k[3]) - max(c[1], k[1]))
            if ix * iy / area > .6 and (k[2] - k[0]) * (k[3] - k[1]) > area:
                return True
        return False
    big = media + [{'canvas': z} for z in zones]
    media = [m for m in media if not covered(m, big)]
    # Preserve stem ownership if a post-answer exhibit popup matches a stem image thumbnail.
    for ex in exhibits:
        if ex['role'] != 'question' and any(same_thumb(ex['thumb'], sm['thumb'], 0.92) for sm in stem_media):
            ex['role'] = 'question'
    # Anchor explanation popups to matching inline thumbnails so reading order survives and unmatched inline figs are NOT dropped.
    inline_expl = [m for m in media if m['role'] == 'explanation' and m['kind'] == 'image']
    for ex in exhibits:
        if ex['role'] == 'explanation':
            match = max(inline_expl, key=lambda m: float(np.dot(ex['thumb'], m['thumb'])), default=None)
            if match is not None and same_thumb(ex['thumb'], match['thumb'], 0.90):
                ex['canvas'] = match['canvas']
                ex['anchored'] = True
    # dedupe media: identical popups opened twice, and inline pictures that a popup actually shows full size
    uniq = []
    for m in exhibits + sorted(media, key=lambda m: m['canvas'][1]):
        if any(same_thumb(m['thumb'], u['thumb'], 0.97) for u in uniq):
            continue
        if m['kind'] == 'image' and any(u['kind'] == 'exhibit' and u['role'] == m['role'] and same_thumb(m['thumb'], u['thumb'], 0.90) for u in uniq):
            continue
        if m['kind'] == 'image' and any(u.get('canvas') and abs(m['canvas'][1] - u['canvas'][1]) < 6 and u['role'] == m['role'] for u in uniq):
            continue
        uniq.append(m)
    q_media = [m for m in uniq if m['role'] == 'question']
    e_media = [m for m in uniq if m['role'] == 'explanation']
    node = lambda m: {'type': 'figure', 'page': m['page'], 'bbox': m['bbox'], 'role': m['role']}
    # Interleave anchored explanation figures with prose; place unanchored popups after main prose (before choice discussions).
    anchored_e = sorted([m for m in e_media if m.get('canvas') is not None], key=lambda m: m['canvas'][1])
    unanchored_e = [m for m in e_media if m.get('canvas') is None]
    expl_nodes = []
    if anchored_e and prose_with_y:
        ai = 0
        for py, ptext in prose_with_y:
            while ai < len(anchored_e) and anchored_e[ai]['canvas'][1] < py:
                expl_nodes.append(node(anchored_e[ai])); ai += 1
            expl_nodes.append({'type': 'paragraph', 'text': ptext})
        while ai < len(anchored_e):
            expl_nodes.append(node(anchored_e[ai])); ai += 1
    else:
        expl_nodes = [{'type': 'paragraph', 'text': p} for p in prose] + [node(m) for m in anchored_e]
    if unanchored_e:
        insert_at = next((i for i, n in enumerate(expl_nodes) if n['type'] == 'paragraph' and re.match(r'^\(Choices?\s+[A-J]', n['text'], re.I)), len(expl_nodes))
        expl_nodes[insert_at:insert_at] = [node(m) for m in unanchored_e]
    # ---- checks
    letters = [o['letter'] for o in options]
    if not 4 <= len(options) <= 9 or letters != list('ABCDEFGHI')[:len(options)]:
        issues.append(f'options {letters}')
    if correct not in letters:
        issues.append('correct answer not read')
    pcts = [o['selection_percent'] for o in options]
    collecting = bool(re.search(r'Collecting\s+Statistics', stat_text, re.I))
    if all(p is None for p in pcts) and collecting:
        notes.append('source shows no statistics yet')
    elif None in pcts:
        issues.append('missing choice percent')
    elif not 96 <= sum(pcts) <= 104:
        issues.append(f'choice percents sum {sum(pcts)}')
    if correct in letters and answered_pct is not None and pcts[letters.index(correct)] is not None and abs(pcts[letters.index(correct)] - answered_pct) > 1:
        issues.append('answered% differs from correct choice%')
    if not stem:
        issues.append('empty stem')
    if not prose:
        issues.append('empty explanation')
    elif 'explanation heading not found' in notes and prose[0].strip()[:1].islower():
        issues.append('clipped explanation opening (heading not found)')
    stem_text = ' '.join(stem)
    if re.search(r'\b(shown (?:below|in the (?:image|graph|figure|diagram|photograph|tracing|radiograph|CT|MRI|ECG))|following (?:ECG|image|graph|figure|diagram|photograph|tracing|radiograph))\b', stem_text, re.I) and not q_media:
        issues.append('visual cue in stem without stem figure')
    if clipped_stem and not q_media:
        issues.append('clipped stem figure needs source check')
    if not objective:
        issues.append('no educational objective')
    junk = [t for t in stem + prose + [objective] + [o['text'] for o in options] if JUNK_RE.search(' ' + t + ' ')]
    if junk:
        m = JUNK_RE.search(' ' + junk[0] + ' ')
        issues.append('suspicious OCR: …' + junk[0][max(0, m.start() - 40):m.end() + 20] + '…')
    if any(len(re.sub(r'\W', '', o['text'])) <= 2 for o in options):
        issues.append('choices look like pictures or a table')
    if any(not o['text'] for o in options):
        issues.append('empty choice text (image option?)')
    doc = {
        'id': 'UWORLD_' + str(qid), 'reviewed_pages': pages,
        'question': stem_text, 'options': [{k: o[k] for k in ('letter', 'text', 'selection_percent')} for o in options],
        'correct_label': correct, 'question_blocks': [node(m) for m in q_media],
        'explanation': expl_nodes,
        'educational_objective': objective,
        'statistics': {'answered_correctly_percent': answered_pct,
                       'selection_percent': {o['letter']: o['selection_percent'] for o in options}},
        'status': 'verified' if not issues else 'blocked', 'issues': issues,
        '_notes': notes,
        '_meta': {'item': ans.item, 'time_spent_seconds': time_s, 'version_year': int(ver.group(1)) if ver else None},
    }
    return doc, issues


WORD = re.compile(r"[A-Za-z]+")
# OCR renders accented letters as '~' or drops them; restore the medical/proper terms UWorld uses.
ACCENTS = [(r"\b([mM])[~\-]?ullerian", r"\1üllerian"), (r"\bfianc[~e]\b", "fiancé"), (r"\bMeni[~e]re", "Ménière"),
           (r"\bSj[~o]gren", "Sjögren"), (r"Guillain-Barr[~e]\b", "Guillain-Barré"), (r"\bcaf[~e]-au-lait", "café-au-lait"),
           (r"\bna[~i]ve\b", "naive"), (r"\bB[~a]r[~a]ny", "Bárány")]
SUBJECT_RE = re.compile(r"^\W*(Pathology|Pharmacology|Physiology|Biochemistry|Microbiology|Immunology|Anatomy|Genetics|"
                        r"Histology|Embryology|Behavioral science|Biostatistics|Epidemiology|Social Sciences|Ethics|"
                        r"Psychiatry|Medicine|Pediatrics|Obstetrics|Gynecology|Surgery|Neurology)\b")
SHORT_WORDS = set("a i an as at be by do eg ie go he if in is it me my no of on or so to up us we vs mg ml dl kg cm mm id ii iv vi pH".lower().split())


def build_vocab(pages):
    c = Counter()
    for p in pages:
        for l in p.lines:
            c.update(w.lower() for w in WORD.findall(l['text']))
    return c


def rejoin(text, vocab):
    """Undo OCR splits such as 'intern a' or 's t rongly' when the joined word is attested."""
    toks = text.split(' ')
    out, i = [], 0
    while i < len(toks):
        done = False
        for n in (3, 2):
            part = toks[i:i + n]
            if len(part) < n or not all(re.fullmatch(r"[A-Za-z]+", t.rstrip('.,;:)')) for t in part[:-1]):
                continue
            core = ''.join(part)
            tail = re.search(r"[.,;:)]*$", core).group(0)
            word = core[:len(core) - len(tail)] if tail else core
            if not re.fullmatch(r"[A-Za-z]+", word):
                continue
            joined = vocab.get(word.lower(), 0)
            counts = [vocab.get(t.rstrip('.,;:)').lower(), 0) for t in part]
            bogus_short = any(len(t.rstrip('.,;:)')) <= 2 and t.rstrip('.,;:)').lower() not in SHORT_WORDS for t in part)
            if (joined >= 3 and not all(c >= 3 for c in counts)) or (joined >= 2 and bogus_short):
                out.append(word + tail); i += n; done = True
                break
        if not done:
            out.append(toks[i]); i += 1
    return ' '.join(out)


def polish(doc, vocab):
    if not doc:
        return doc
    def fix(t):
        t = rejoin(t, vocab)
        t = re.sub(r'<\s?:\s?!\s?', '≥', t)                  # OCR of the ≥ sign
        for pat, rep in ACCENTS:
            t = re.sub(pat, rep, t)
        t = re.sub(r'\b([A-Z]{2,})ls\b', r'\1Is', t)        # UTls -> UTIs
        return re.sub(r'\b([A-Z]{2,})l\b', r'\1I', t)       # UTl -> UTI
    doc['question'] = fix(doc['question'])
    doc['educational_objective'] = fix(doc['educational_objective'])
    for o in doc['options']:
        o['text'] = fix(o['text'])
    for n in doc['explanation']:
        if n['type'] == 'paragraph':
            n['text'] = fix(n['text'])
    return doc


class Stub:
    """Header-only view of a page (no raster) used to group pages cheaply."""
    def __init__(self, doc, n):
        self.n = n
        self.lines = doc.lines(n)
        head = ' '.join(l['text'] for l in self.lines if l['y0'] < 50)
        m = QID_RE.search(head)
        self.qid = m.group(1) if m else None
        seen, score = header_id.read(doc, n)
        self.seen = bool(seen) and score >= header_id.CONFIDENT
        if self.seen:
            self.qid = seen
        self.main = 'Mark' in head
        m = ITEM_RE.search(head)
        self.item = (int(m.group(1)), int(m.group(2))) if m else None


def extract(doc, pdf_sha, first=1, last=None, progress=None):
    """Group pages from their OCR headers, then rasterise one question at a time (bounded memory)."""
    last = last or doc.pages
    stubs = [Stub(doc, n) for n in range(first, last + 1)]
    vocab = build_vocab(stubs)
    results = []
    for k, sg in enumerate(group_pages(stubs)):
        if progress and k % 10 == 0:
            progress(sg[0].n)
        if not sg[0].qid:
            results.append((None, ['unidentified pages %d-%d' % (sg[0].n, sg[-1].n)], [p.n for p in sg]))
            continue
        g = []
        for st in sg:
            pg = Page(doc, st.n)
            pg.qid = st.qid
            g.append(pg)
        d, issues = extract_question(g, pdf_sha)
        d = polish(d, vocab)
        if d:
            # QA ran before the OCR repairs; drop the OCR flag if the repaired text is clean.
            texts = [d['question'], d['educational_objective']] + [o['text'] for o in d['options']] + \
                    [n['text'] for n in d['explanation'] if n['type'] == 'paragraph']
            if not any(JUNK_RE.search(' ' + t + ' ') for t in texts):
                d['issues'] = [i for i in d['issues'] if not i.startswith('suspicious OCR')]
                issues = d['issues']
                d['status'] = 'verified' if not issues else 'blocked'
        results.append((d, issues, [p.n for p in g]))
        del g
    return results
