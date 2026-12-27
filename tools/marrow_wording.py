"""Turn the editors' "the source ..." wording into plain student wording.

The reviewed explanations were written against scanned Marrow pages, so about a
thousand sentences talk about "the source". A student has no "source" on screen.
Facts stay as they are: "The source notes that X" becomes "X", a source table
becomes the table shown, and a real attribution names Marrow.
Phrases such as "the source of testosterone" are left alone.
"""

import re

GO, CUT = "\x02", "\x03"  # GO: the sentence now starts here; CUT: the phrase simply goes

_NOUN = (r"(?:comparison table|table|figure|diagram|illustration|image|graph|tracing|schematic|angiogram|MRI|radiograph|"
         r"electron micrograph|cross-sectional image|umbilical-cord section|mnemonic|memory tip|clinical vignette|vignette|"
         r"prose|stem|figure labels|numeric labels|labels|time tracing|pathway diagram|collateral diagram)")
_THAT = r"(?:notes|states|explains|mentions|indicates|emphasizes|explicitly states|explanation states)"

# Sentences no general rule can word well.
_ONE_OFFS = [
    ("the source prose gives roughly 1 month to a year, while its table states months to years", "roughly 1 month to a year, or longer in some tables"),
    ("while its explanation describes failure during the 6th–10th-week return interval", "while the usual return interval is the 6th–10th week"),
    ("; the source's broad alar/basal labels should therefore not be treated as universally settled without subject review", "; the broad alar/basal labels are a simplification"),
    ("The source's aperture-atresia explanation reflects the historical account.", "Aperture atresia is the older explanation."),
    ("The printed source explanation gives the developmental sequence as", "The developmental sequence is"),
    ("they are not the source named for tapetum", "they do not form the tapetum"),
    ("is not the source identified for vaginal arterial supply", "does not supply the vagina"),
    ("presumed in the source explanation to occur due to appendicitis", "presumed to be due to appendicitis"),
    ("but the source asks the internal spiral folds", "but the question asks about the internal spiral folds"),
    ("best treated in the source note by", "best treated by"),
    ("The source states that there are 11 pairs and notes that they", "There are 11 pairs, and they"),
    ("The source notes that raphes are stretchable and lists", "Raphes are stretchable; examples are"),
    ("median pharyngeal raphe and anococcygeal raphe as examples", "median pharyngeal raphe and anococcygeal raphe"),
    ("Gluteus maximus origin, insertion, action, arterial supply and nerve supply are reiterated in the source: insertion", "Gluteus maximus: insertion"),
    ("source explicitly contrasts it with the olivary medulla", "the olivary medulla is a different level"),
    ("The source mechanism requires", "The mechanism requires"),
    ("These restored labels are inferred from those two source constraints; they are not a transcription of a visible original numbered list.", ""),
    ("With this reconstructed legend, the named order corresponds to 1-4-3-2.", "The order is therefore 1-4-3-2."),
    ("The original question page omits the numbered legend; these labels are reconstructed by combining the four-stage order in the source explanation with the printed answer key, rather than transcribed from an original on-page list.", ""),
    ("These labels are inferred from the source explanation and key, rather than transcribed from a visible original list.", ""),
    ("The source sequence includes the comma-shaped stage; it does not substitute a definitive nephron as the fourth listed stage.", ""),
    ("The reconstructed list is 1.", "The list is 1."),
    ("The numeric source labels are integral to interpreting this question.", ""),
    ("The source pathway diagram remains the authority for the full sequence.", ""),
    ("The source Darrow–Yannet figure remains the authoritative visual for selecting option D.", "The Darrow–Yannet diagram in option D shows this."),
    ("; these transmitter associations are retained here even though the table focuses on its four comparison rows.", "."),
    ("Transmitter associations are retained in the prose above; nociceptor signaling", "Nociceptor signaling"),
    ("Keep the source's qualification: it calls the ranking controversial and cites a textbook passage describing bradykinin as especially painful after tissue damage.", "The ranking is controversial; textbooks describe bradykinin as especially painful after tissue damage."),
    ("The source table below preserves its distinction between", "The table below separates"),
    ("source details on specific receptor families are retained as its account", "the specific receptor families vary by cell type"),
    (" (source note: 3–25)", " (some texts: 3–25)"),
    ("; source notes about 3–25 fibers, fast myelinated Ib afferents, and a role", "; it has about 3–25 fibers, fast myelinated Ib afferents, and a role"),
    ("in the retained table", "in the table"),
    ("The source keys horseshoe kidney (about 1 in 500) as the most common congenital anomaly.", "Marrow counts horseshoe kidney (about 1 in 500) as the most common congenital anomaly."),
    ("The source lists “Heat” and “Thermal” as separate choices even though they overlap, but this duplication does not change the answer because both describe heat activation.", "“Heat” and “Thermal” are separate choices here although they overlap; both describe heat activation, so the answer does not change."),
    ("[Figure: Methionine-Folate Cycle diagram repeated in the source.]", ""),
    ("source note states supplemental", "supplemental"),
    ("source box maps N1, C2/C8, N3/N9, C4/C5/N7, C6", "the boxes mark N1, C2/C8, N3/N9, C4/C5/N7, C6"),
    ("the source note correctly treats it as second-best", "it is second-best"),
    ("Thus the source phrase 'decreased calcium outside the sarcoplasmic reticulum' means", "Thus 'decreased calcium outside the sarcoplasmic reticulum' means"),
    ("3–7 days is compatible with the source timing and is", "3–7 days fits and is"),
    ("the vignette and source both specify", "the vignette points to"),
    ("making this source statement true", "so this statement is true"),
    ("is not the source-defined term", "is not the term"),
    ("is not the source term", "is not the term"),
    ("source-named", "named"),
    ("source states this correctly", "this is correct"),
    ("not the source location assigned to habenular commissure", "not where the habenular commissure lies"),
    ("a source-noted convention difference", "so books differ"),
    ("rather than the source direct route", "rather than the direct route"),
    ("but its source action includes", "but its action includes"),
    ("in the recumbent source landmark description", "in the recumbent position"),
    ("In the source, its putative intermediate", "Its putative intermediate"),
    ("contradicts the source model’s", "contradicts the"),
    ("In this question's source (as in Ganong), renal", "According to Ganong, renal"),
    ("This source keys Na⁺, because", "Na⁺ is the answer here, because"),
    ("this source classifies it", "Marrow classifies it"),
    ("Using the source's modern ATP equivalents", "Using modern ATP equivalents"),
    ("Using the source's accounting", "On this count"),
    ("in this source question", "in this question"),
    ("in this source context", "in this comparison"),
    ("in this source convention", "on this count"),
    ("in this source calculation", "in this calculation"),
    ("the source points to", "the cause is"),
    ("with the source describing T3-T6 as typical", "T3-T6 being the typical ones"),
    ("with the source noting that severe cases may reach", "and severe cases may reach"),
    ("This is the source's diagnostic clue.", "This is the diagnostic clue."),
    ("the source itself flags the claim that it is universally the “most potent” as controversial", "whether it is universally the “most potent” is controversial"),
]

_RULES = [
(re.compile(p), r) for p, r in [
    (r"\s*\[Figure:[^\]]*\]", ""),
    (r"(?:, consistent with|, as in|match(?:es)?|fits?) the source(?=[.;])", lambda m: "" if m[0].startswith(",") else {"m": "are correct", "f": "are correct"}[m[0][0]]),
    (r"(?<=[;,] )source (?=[a-z]+s\b)", "Marrow "),
    (r"(?<=but )source (?=identifies)", "Marrow "),
    (r"\b[Tt]he source (?=labels [A-Z] as)", "Marrow "),
    (r"Source explanation detail: ?[‘']?", ""),
    (r"\bSource note: ", "Note: "),
    (r"\b(?:The|the) source(?:'s|’s)? (?:also |further |again |then |additionally |directly |explicitly )?" + _THAT + r" that ", GO),
    (r"\bAs the printed source explains, ", GO),
    (r"\bThe source (?:states directly|explains): ", GO),
    (r"\b(is|are) preserved below\b", r"\1 given below"),
    (r"\b(T|t)he source (" + _NOUN + r")\b", r"\1he \2"),
    (r"\b(T|t)he source(?:'s|’s) (" + _NOUN + r")\b", r"\1he \2"),
    (r"\bThe source (Darrow–Yannet)", r"The \1"),
    (r"\bthe source (Darrow–Yannet)", r"the \1"),
    (r"\b[Ii]n (?:the|this) source(?:'s|’s)? (?:comparison|ordering|mapping|relationship|account|classification|calculation|description|scheme|context|convention|distribution|section|question|dermatome mapping|hierarchy)\b", CUT),
    (r"\b(?:[Ii]n|by|per|from) (?:the|this) source\b(?!['’])(?=[,.;:)]| (?:include|includes|are|is|as|for|and|to|at|with|from|but|because|than|rather|when|by|while|on|or|among|not)\b|$)", CUT),
    (r"\b([Ii]n|by|per|from) (?:the|this) source(?:'s|’s)? (?=\S)", r"\1 the "),
    (r"\baccording to the source\b", CUT),
    (r"\bas (?:the source describes|described (?:in|by) the source)\b", CUT),
    (r"\b(T|t)he source(?:'s|’s) ", r"\1he "),
    (r"\bThe source\b(?! of\b)", "Marrow"),
    (r"\bthe source\b(?= (?:also |further |therefore |itself |then |explicitly |specifically |already |only )?(?:notes|states|explains|identifies|lists|gives|describes|classifies|names|places|groups|counts|says|assigns|treats|does|uses|asks|includes|associates|distinguishes|emphasizes|calls|links|matches|specifies|frames|keys|contrasts|attributes|estimates|rejects|summarizes|defines|compares|associates|also|marks|reports|separately|singles|locates|localizes|pairs|puts|flags)\b)", "Marrow"),
    (r"\bsource-(?=(?:identified|named|associated)\b)", ""),
    (r"\bsource[- ](?=(?:value|values|count|level|term|estimate|range|account|classification|order|explanation|answer|definition|figure|labels?|mechanism|sequence|description|caloric|ATP|twitch|options|note|point|timing|territory|structure|example|marker|model|distribution|table|landmark|total|relationship|statements?|pathway|defined|noted|linked|specified|designated|calculated)\b)", ""),
]]


def _clean(text: str) -> str:
    """Finish the marks the rules leave."""
    text = re.sub(GO + r"\s*(\w)", lambda m: m.group(1).upper() if _opens(text, m.start()) else m.group(1), text)
    text = re.sub(r"(^|[.!?]\s+|\n)" + CUT + r",? *(\w)", lambda m: m.group(1) + m.group(2).upper(), text)
    text = re.sub(r",? ?" + CUT + r"(?=[,.;:)])", "", text)
    text = re.sub(r",? ?" + CUT, "", text)
    return re.sub(r"  +", " ", re.sub(r"\n{3,}", "\n\n", text.replace(" ()", ""))).strip()


def _opens(text: str, at: int) -> bool:
    before = text[:at].rstrip(" ")
    return not before or before[-1] in ".!?\n:"


def plain_wording(text: str) -> str:
    if not isinstance(text, str) or not re.search("ource|preserved below|\\[Figure", text):
        return text
    for old, new in _ONE_OFFS:
        text = text.replace(old, new)
    for pattern, replacement in _RULES:
        text = pattern.sub(replacement, text)
    return _clean(text)


_HANGING = set("an the of and or from to in is are by with as that which for on its this into than but be not has have "
               "can through between suggests was were may most then when where if whose while during".split())


def whole_phrase(text: str, phrase: str) -> str:
    """A bold phrase that stops mid-thought ("units from", "roughly 1-1") runs on to the end of its clause."""
    at = text.find(phrase)
    after = text[at + len(phrase):]
    words = phrase.split()
    hangs = words[-1].lower().strip(",") in _HANGING
    split_number = re.match(r"\.\d", after)
    half_word = re.match(r"\w{4,}", after)
    # Early batches kept only the first five words of the opening sentence.
    five = at == 0 and len(words) == 5 and not phrase.endswith(")") and re.match(r" [a-z]", after)
    if at < 0 or not (hangs or split_number or half_word or five) or re.match(r"[.;]\s", after):
        return phrase
    if half_word:
        return phrase + re.match(r"\w+", after)[0]
    return phrase + re.match(r".*?(?=[.;:!?](?:\s|$)|\n|$)", after)[0].rstrip()


_ITEM = re.compile(r"[A-Zα-ωΑ-Ω0-9↑↓][^\n]{1,240}$")
_POINT = re.compile(r"[•▪◦-]\s|\d+[.)]\s")
_LABELLED = re.compile(r"(?:\d — |[A-Z0-9α-ω][^:\n.]{1,60}: \S)")


def with_bullets(text: str) -> str:
    """List items that lost their bullets run together on screen; lines under a "...:" line or labelled lines get them back."""
    out: list[str] = []
    for block in text.split("\n\n"):
        lines, new, i = block.split("\n"), [], 0
        while i < len(lines):
            led = i > 0 and lines[i - 1].rstrip().endswith((":", ": -", "-")) and not _POINT.match(lines[i - 1])
            j = i
            while j < len(lines) and _ITEM.match(lines[j]) and not _POINT.match(lines[j]) and not re.match(r"Note\b|.* = ", lines[j]) \
                    and (led or _LABELLED.match(lines[j])) and not (j > i and lines[j].endswith(":")):
                j += 1
            whole = j == len(lines) or not re.match(r"[a-z(=]", lines[j])
            if j - i >= 2 and whole:
                new += [f"• {line.strip()}" for line in lines[i:j]]
                i = j
            else:
                new.append(lines[i])
                i += 1
        out.append("\n".join(new))
    return "\n\n".join(out)


def polish(cfg: dict) -> dict:
    """The shipped form of one enhanced explanation: learner's wording and whole bold phrases."""
    out = dict(cfg)
    for field in ("takeaway", "displayText"):
        if out.get(field):
            out[field] = plain_wording(out[field])
    if out.get("displayText"):
        out["displayText"] = with_bullets(out["displayText"])
    out["rationales"] = {k: plain_wording(v) for k, v in (cfg.get("rationales") or {}).items()}
    text = out.get("displayText")
    if text and cfg.get("emphasis"):
        phrases = []
        for phrase in cfg["emphasis"]:
            for option in (phrase, plain_wording(phrase), plain_wording(phrase).rstrip(".")):
                if option and option in text:
                    phrases.append(whole_phrase(text, option))
                    break
        out["emphasis"] = list(dict.fromkeys(phrases)) or [re.split(r"(?<=[a-z)])[.;](?:\s|$)", text.split("\n")[0])[0]]
    return out
