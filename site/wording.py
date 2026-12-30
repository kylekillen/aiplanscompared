"""Shared wording rules for the site (pass 3). Imported by build_content.py, build_site.py and verify_site_data.py.

  us(text)                      American spelling and plain labels for strings that come verbatim out of paper/results.json
                                (range drivers, sizing notes). results.json itself is not changed; the verifier applies the same map.
  british(text)                 British spellings found outside quotation marks.
  shorthand(text)               Unnamed-plan shorthand and internal labels that a cold reader cannot resolve.
  apply_first_mentions(md, N)   Makes the first mention of each plan on a page its full name (N is the naming table).
  first_mention_problems(t, N)  Plans whose short name appears on a page before (or without) the full name.
Stdlib only."""
import re

# ---- 1. strings from results.json: spelling, and labels that only made sense inside the modeling
US = [
    ("cheque", "check"), ("favour", "favor"), ("judgement", "judgment"),
    ("none / low / central / high leakage from the collectability arm", "nothing, a little, a middling share or a large share escapes the tax"),
    ("collectability arm", "study of how much tax escapes"),
    ("as rendered in section 13", "with the benefit levels we chose"),
    ("; consumption-basket prices as in section 13", "; prices adjusted for what households buy"),
    ("permit money only, levy rate zero", "permit money only, no tax on capital income"),
    ("levy rate on capital income", "tax rate on capital income"),
    ("annual share-and-land levy rate", "yearly rate of the share and land levy"),
]
def us(text):
    text = re.sub(r"\b([Pp])rogramme(s?)\b", r"\1rogram\2", text)      # whole word: programmers keep their letters
    for a, b in US:
        text = text.replace(a, b).replace(a.capitalize(), b.capitalize())
    return text

# ---- 2. British spellings (outside quotation marks)
BRITISH = re.compile(r"\b(cheques?|programmes?|colou?red|colours?|favours?|favoured|favourite|favourable|labour|judgements?|modelled|modelling|"
                     r"organis\w+|recognis\w+|centres?|centred|defence|behaviours?|whilst|analyse[ds]?|realis\w+|"
                     r"licence|grey|neighbours?|learnt|per cent|catalogue|travelled|cancelled|labelled|fulfil|sceptic\w*|emphasis(e|ed|es|ing)|utilis\w+|"
                     r"capitalis(e|ed|es|ing|ation)|prioritis\w+|summaris\w+|minimis\w+|maximis\w+|stabilis\w+|subsidis\w+|penalis\w+)\b", re.I)
QUOTED = re.compile(r"\u201c[^\u201d]*\u201d|\"[^\"]*\"")
def british(text):
    return [m.group(0) for m in BRITISH.finditer(QUOTED.sub(" ", text))]

# ---- 3. shorthand a cold reader cannot resolve. Built by reading the pass-2 copy; each entry is (pattern, what to write instead).
SHORTHAND = [
    (r"\b(the|our) (safety-inclusive )?picks?\b", "name the design (the composite design; the composite with a cap)"),
    (r"\bour two picks\b", "name the two designs"),
    (r"\bthe levy\b", "say whose: the composite design's tax, this plan's levy, a tax on capital income"),
    (r"\bthe plain levy\b", "name the design"),
    (r"\bthe tiers\b", "the triggered tiers"),
    (r"\bthe permit plan\b", "Plan A"),
    (r"\bthe wealth fund\b", "the Public Wealth Fund, or the Sanders bill's fund"),
    (r"\bthe (same )?package\b", "name the design"),
    (r"\bAltman's (plan|design|levy)\b", "Altman's fund"),
    (r"\bSanders'?s? (plan|design|fund)\b", "the Sanders bill"),
    (r"\bGarman's (plan|fund)\b", "Citizens' Equity"),
    (r"\bBastani's (plan|version)\b", "Bastani's program"),
    (r"\bown[ -]scale\b", "at the size its proposer gave it"),
    (r"\bmatched[ -]scale\b", "resized to pay what Plan A pays"),
    (r"\bat matched size\b", "resized to pay what Plan A pays"),
    (r"\b(collectability|site|comparison|referee) arm\b|\bthe arm\b", "say what the study was"),
    (r"\bsite block\b", "the figures for this site"),
    (r"\b(referee|hostile|this|last|each|earlier|later|same|first|second|third|fourth|one|two|three|four|eight) pass(es)?\b|\bpass (one|two|three|four)\b|\bpass by pass\b|\bthese passes\b", "round"),
    (r"\b(every|each|the|this) cards?\b|\bkanban\b", "plan, or section"),
    (r"\bcontenders?\b", "plan"),
    (r"\b(wirecutter|product review|shoppers?|best buy|also-rans?)\b", "drop the product-review conceit"),
    (r"\ban instrument\b|\bbranded plan\b", "say plainly that it is a composite this review assembled"),
    (r"\bthis plan's dial\b|\bthe dial\b", "say what is being set"),
]
SHORTHAND_RE = [(re.compile(p, re.I), why) for p, why in SHORTHAND]
def shorthand(text):
    out = []
    for rx, why in SHORTHAND_RE:
        m = rx.search(text)
        if m: out.append((m.group(0), why))
    return out

# ---- 4. first mention of each plan on a page is its full name
SHORT_RX = {}   # plan id -> compiled pattern for the short form
def _rx(s): return re.compile(r"(?<![\w])" + re.escape(s) + r"(?![\w])", re.I)
def _mask(text, names, extra=True):
    """Blank out every full name and title (any plan), so a short form inside a full name is not counted as a short mention."""
    m = text
    fulls = sorted({n[k] for n in names.values() for k in ("full", "title") if n.get(k)}, key=len, reverse=True)
    for f in fulls:
        m = _rx(f).sub(lambda x: "\x02" * len(x.group(0)), m)
    if extra:   # link targets, figure markers, code and quoted withdrawn lines are not prose
        for pat in (r"\]\([^)]*\)", r"\[\[[^\]]*\]\]", r"`[^`]*`", r"(?m)^> Withdrawn.*$"):
            m = re.sub(pat, lambda x: "\x02" * len(x.group(0)), m)
    return m
def _first_full(text, n):
    best = None
    for k in ("full", "title"):
        if n.get(k):
            mm = _rx(n[k]).search(text)
            if mm and (best is None or mm.start() < best): best = mm.start()
    return best
def first_mention_problems(text, names):
    bad = []; masked = _mask(text, names)
    for pid, n in names.items():
        if not n.get("short") or n.get("exempt"): continue
        m = _rx(n["short"]).search(masked)
        if not m: continue
        fp = _first_full(text, n)
        if fp is None or fp > m.start(): bad.append((pid, n["short"], text[max(0, m.start() - 50):m.end() + 30].replace("\n", " ")))
    return bad
def apply_first_mentions(md, names, warn=None):
    for pid, n in sorted(names.items(), key=lambda kv: -len(kv[1].get("short") or "")):
        if not n.get("short") or n.get("exempt"): continue
        masked = _mask(md, names); m = _rx(n["short"]).search(masked)
        if not m: continue
        fp = _first_full(md, n)
        if fp is not None and fp <= m.start(): continue
        s, e = m.start(), m.end(); orig = md[s:e]; full = n["full"]
        if orig[0].isupper(): full = full[0].upper() + full[1:]
        if md[e:e + 8] == " authors" and md[max(0, s - 4):s].lower() == "the ":
            md = md[:s - 4] + ("The" if md[s - 4] == "T" else "the") + " authors of " + n["full"] + md[e + 8:]; continue
        if md[e:e + 2] in ("'s", "\u2019s") and warn is not None: warn.append((pid, md[max(0, s - 60):e + 40].replace("\n", " ")))
        md = md[:s] + full + md[e:]
    return md
