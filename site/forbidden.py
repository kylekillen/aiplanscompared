"""Forbidden-term check (stdlib only). Terms removed from the review at the owner's direction are listed in
site/forbidden_terms.json as sha256 hashes, so the list never repeats them.

Rule: lowercase the text, split it into word tokens with re.findall(r"[a-z]+"), and flag any single token whose sha256 is in
"tokens", and any adjacent pair "a b" (two tokens joined by one space) whose sha256 is in "pairs". Matching whole tokens means a
longer word that merely starts the same way is not flagged.

    from forbidden import scan_text, scan_tree
    scan_text(text)            -> list of hits, each {"offset", "kind", "context"}; context has the matched word masked
    scan_tree(root, exts=...)  -> list of (relative path, hits) for every text file under root with at least one hit
"""
import hashlib, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "forbidden_terms.json")) as _f:
    _T = json.load(_f)
TOKENS = set(_T["tokens"]); PAIRS = set(_T["pairs"])
ALLOWED = set(_T.get("allowed_phrases", [])); ALLOWED_EXACT = set(_T.get("allowed_phrases_exact", []))   # exact token runs exempt (the byline), hashed like the terms
WORD = re.compile(r"[a-z]+")
TEXT_EXTS = (".html", ".js", ".css", ".json", ".txt", ".md", ".xml", ".py", ".svg", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".sh", ".csv", ".tex", ".bib")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", ".venv-paper"}

def _h(s): return hashlib.sha256(s.encode()).hexdigest()

def _mask(text, a, b, spans):
    """Context around a hit, with every hit in it masked so the report does not spell the terms either."""
    lo, hi = max(0, a - 30), min(len(text), b + 30); s = list(text[lo:hi])
    for x, y in spans:
        for k in range(max(x, lo), min(y, hi)): s[k - lo] = "#"
    return "".join(s).replace("\n", " ")

def scan_text(text):
    low = text.lower(); toks = [(m.group(0), m.start(), m.end()) for m in WORD.finditer(low)]; found = []
    skip = set()
    if ALLOWED:
        for i in range(len(toks)):
            for n in range(2, 7):
                if i + n > len(toks) or _h(" ".join(t for t, _, _ in toks[i:i + n])) not in ALLOWED: continue
                a0, b0 = toks[i][1], toks[i + n - 1][2]
                if _h(text[a0:b0]) not in ALLOWED_EXACT: continue          # exact case and single spaces, as the byline is written
                # Only where the byline stands alone: a whole paragraph or element (<p>...</p>, Atom <name>...</name>), a markdown emphasis
                # line (*...*), the llms.txt label line ("Byline: ...."), or the config's own "byline" value. Anything else, including a
                # sentence-start "By ...", stays flagged.
                before, after = text[max(0, a0 - 40):a0], text[b0:b0 + 40]
                if not re.search(r"(?:^|\n|<p>|<p class=\"byline\">|<name>|\n\*|^\*|Byline: |\"byline\": \")$", before): continue
                if not re.match(r"(?:</p>|</name>|\*(?:\n|$)|\.(?:\n|$)|\",?\n)", after): continue
                skip.update(range(i, i + n))
    for i, (t, a, b) in enumerate(toks):
        if _h(t) in TOKENS and i not in skip: found.append((a, b, "token"))
        if i + 1 < len(toks) and not (i in skip and i + 1 in skip) and _h(t + " " + toks[i + 1][0]) in PAIRS: found.append((a, toks[i + 1][2], "pair"))
    spans = [(a, b) for a, b, _ in found]
    return [{"offset": a, "kind": k, "context": _mask(text, a, b, spans)} for a, b, k in found]

def scan_file(path):
    with open(path, "rb") as f: return scan_text(f.read().decode("utf-8", errors="ignore"))

def scan_tree(root, exts=TEXT_EXTS, skip_dirs=SKIP_DIRS):
    out = []
    for d, dirs, fs in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in skip_dirs and not x.startswith(".venv"))
        for f in sorted(fs):
            if exts and not f.lower().endswith(tuple(exts)): continue
            p = os.path.join(d, f); hits = scan_file(p)
            if hits: out.append((os.path.relpath(p, root), hits))
    return out

if __name__ == "__main__":
    import sys
    bad = 0
    for root in sys.argv[1:] or [HERE]:
        found = [(os.path.basename(root), scan_file(root))] if os.path.isfile(root) else scan_tree(root)
        if os.path.isfile(root): root = os.path.dirname(root)
        for rel, hits in found:
            if not hits: continue
            bad += len(hits)
            for h in hits: print(f"{os.path.join(root, rel)}: forbidden {h['kind']} at {h['offset']}: ...{h['context']}...")
    print("forbidden terms:", "clean" if not bad else f"{bad} hit(s)")
    sys.exit(1 if bad else 0)
