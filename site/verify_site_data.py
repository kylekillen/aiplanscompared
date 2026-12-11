"""Verifier for the site dossier.  Exits non-zero if
  1. any number object {value, key, tag} in site-data.json does not equal results.json at that key, or a bare number sits outside one;
  2. any marker [[displayed||key||TAG]] in the markdown, in paper/TECHNICAL.md or in a site-data.json string does not match results.json
     at that key (to the precision displayed);
  3. any digit appears in the copy outside a marker (years, bill numbers and a short allowlist excepted), or a spelled-out number of thirteen or more;
  4. any claim withdrawn in the record (paper/CHANGELOG.md, which must contain each entry's anchor) reappears (allowed only on a line
     starting "> Withdrawn" in what-we-got-wrong.md);
  5. a win count, or the phrase the standing verdict bans, appears;
  6. any READ figure was not found in its saved source text when the model was last built;
  7. (if site/build exists) any built HTML page shows a figure that does not match results.json at its key, shows a digit outside a
     traced figure, repeats a withdrawn claim, drops a figure the content carries, keeps an unfilled placeholder, or has a broken
     relative link; or the switcher's data file disagrees with results.json;
  8. anything removed from the site appears anywhere at all: (a) entries in withdrawn_claims.json with "scope": "everywhere", and
     (b) the forbidden terms of site/forbidden_terms.json (stored as hashes; matched on whole word tokens and adjacent pairs, see
     site/forbidden.py), in the content, site-data.json, site.config.json, the raw bytes of every text file in site/build (html, js,
     css, json, txt, md, xml; attributes and comments included), paper/TECHNICAL.md and (forbidden terms only) paper/CHANGELOG.md;
  9. (unless SITE_AUDIO=0, the no-audio build) a page that should have the listen player lacks it, or its audio manifest or files are
     missing or empty; with SITE_AUDIO=0 the audio checks are skipped and no page may still carry the player;
 10. (pass 3) a British spelling appears outside quotation marks, in the copy, the pages, the switcher data or the scripts;
 11. (pass 3) a plan is referred to by shorthand a cold reader cannot resolve, or by an internal label (see wording.SHORTHAND);
 12. (pass 3) a plan's short name appears on a page before its full name (the naming table is "names" in site-data.json), a plan has no
     entry in the naming table, or its five facts (who proposed it, who that is, when, where, what it proposes) are missing.
The technical write-up (paper/TECHNICAL.md, built as technical.html with a markdown twin technical.md) gets rules 2, 4, 8 and 10. It is
exempt from rule 3 (it states parameters and equations with free digits), rule 11 (it is written for experts and names model
internals) and rule 12 (it is not a page about the plans, and the naming rule is for the reader-facing pages).
Usage: python3 site/verify_site_data.py   (stdlib only; SITE_AUDIO=0 for a build made with build_audio.py --off)"""
import json, os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wording, forbidden
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); OUT = os.path.join(HERE, "content"); PAPER = os.path.join(ROOT, "paper")
RES = json.load(open(os.path.join(PAPER, "results.json")))
ERR = []
TECH = os.path.join(PAPER, "TECHNICAL.md"); TECH_PAGE = "technical.html"; TECH_TWIN = "technical.md"
AUDIO_ON = os.environ.get("SITE_AUDIO", "1") != "0"
def err(where, msg):
    ERR.append(f"{where}: {msg}")

def get(key):
    x = RES
    for p in key.split("/"):
        x = x[int(p)] if isinstance(x, list) else x[p]
    return x

# ---- strings that come verbatim from results.json (variant labels, class definitions) may carry digits
SITE_STRINGS = set()
def _collect(x):
    if isinstance(x, dict):
        for v in x.values(): _collect(v)
    elif isinstance(x, list):
        for v in x: _collect(v)
    elif isinstance(x, str) and re.search(r"\d", x): SITE_STRINGS.add(x); SITE_STRINGS.add(wording.us(x))
_collect(RES["site"])
SITE_STRINGS_SORTED = sorted(SITE_STRINGS, key=len, reverse=True)

MARK = re.compile(r"\[\[([^\[\]|]*)\|\|([^\[\]]*?)\|\|(READ|DERIVED|ASSUMED)\]\]")
def check_marker(where, disp, key):
    try: raw = get(key)
    except Exception: return err(where, f"marker key not in results.json: {key}")
    if raw is None:
        if disp != "none": err(where, f"{key} is null but displayed {disp!r}")
        return
    if isinstance(raw, bool) or not isinstance(raw, (int, float)): return err(where, f"{key} is not a number")
    m = re.fullmatch(r"\$?(-?[\d,]*\.?\d+)%?", disp)
    if not m: return err(where, f"cannot parse displayed value {disp!r} for {key}")
    txt = m.group(1).replace(",", ""); d = float(txt)
    if "." in txt: q = 10.0 ** -len(txt.split(".")[1])
    else:
        z = len(txt) - len(txt.rstrip("0")); q = 10.0 ** z if (z and len(txt.lstrip("-")) > z) else 1.0
        if len(txt.lstrip("-")) > 2 and z == 0: q = 1.0
    scales = (100.0, 1.0) if disp.endswith("%") else (1.0,)
    if not any(abs(d - raw * s) <= 0.5 * q * (1 + 1e-9) + 1e-12 for s in scales):
        err(where, f"displayed {disp!r} does not match {key} = {raw}")

ALLOW = [r"\b(January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, (19|20)\d\d\b", r"\b[Vv]ersion \d+\.\d+\b", r"\b(19|20)\d\d\b", r"\bS\. ?\d{3,5}\b", r"\bH\.R\. ?\d{3,5}\b", r"\bH\.Res\. ?\d{3,5}\b", r"\bS\d{4}\b", r"\b[Tt]op 1 percent\b", r"\b[Tt]op 0\.1 percent\b", r"\b22-year-old\b"]
WORDS = re.compile(r"\b(thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)\b", re.I)
RECORD = open(os.path.join(PAPER, "CHANGELOG.md")).read()   # the record of every withdrawn claim: the changelog alone
WITHDRAWN = json.load(open(os.path.join(HERE, "withdrawn_claims.json")))
for w in WITHDRAWN:
    if w["anchor_in_record"] not in RECORD: err("withdrawn_claims.json", f"anchor not found in paper/CHANGELOG.md: {w['anchor_in_record']!r}")
EVERYWHERE = [w for w in WITHDRAWN if w.get("scope") == "everywhere"]
SITE_HOST = re.sub(r"^https?://", "", json.load(open(os.path.join(HERE, "site.config.json"))).get("site_url") or "").strip("/")
def check_raw(where, raw):
    """Removed material must not appear at all: no exemption for quoted lines, attributes, comments or data files."""
    # One exemption, kept on purpose: the site's own address from site.config.json ("site_url"), which the canonical links, sitemap
    # and machine files must carry. With whole-token matching (forbidden.py) it no longer needs exempting from the forbidden terms;
    # the replacement is harmless and keeps the "everywhere" patterns off the host name.
    if SITE_HOST: raw = raw.replace(SITE_HOST, " ")
    for w in EVERYWHERE:
        m = re.search(w["pattern"], raw, re.I)
        if m: err(where, f"removed from the site but present ({w['id']}): ...{raw[max(0, m.start()-40):m.end()+30]!r}...")
    check_forbidden(where, raw)
def check_forbidden(where, raw):
    """Terms removed at the owner's direction (site/forbidden_terms.json, hashed). The report masks the word."""
    for h in forbidden.scan_text(raw): err(where, f"forbidden term ({h['kind']}) at offset {h['offset']}: ...{h['context']}...")
TEXT_EXTS = (".html", ".js", ".css", ".json", ".txt", ".md", ".xml")
BANNED = [(r"easy to collect", "standing verdict: neither tax may be called easy to collect"),
          (r"\b(in|of) [\w-]+( to [\w-]+)? of (the )?(thirty-two|32|sixteen|16) worlds\b", "standing verdict: no win counts"), (r"\bworlds? (out )?of (thirty-two|32)\b", "standing verdict: no win counts")]

def check_text(where, text, allow_withdrawn_lines=False, technical=False):
    """technical=True (the technical write-up): markers, withdrawn claims, banned phrases and British spelling only; no digit or shorthand rule."""
    if SITE_HOST: text = text.replace(SITE_HOST, " ")   # the site's own address (see check_raw)
    for ln_no, line in enumerate(text.split("\n"), 1):
        loc = f"{where}:{ln_no}"
        wl = allow_withdrawn_lines and line.startswith("> Withdrawn")
        for disp, key, _tag in MARK.findall(line): check_marker(loc, disp, key)
        rest = MARK.sub(" ", line)
        if "[[" in rest or "||" in rest: err(loc, "malformed marker")
        if not wl:
            for w in WITHDRAWN:
                if re.search(w["pattern"], rest, re.I): err(loc, f"withdrawn claim reappears ({w['id']})")
            for pat, why in BANNED:
                if re.search(pat, rest, re.I): err(loc, why)
        if wl: continue
        plain = re.sub(r"`[^`]*`", " ", re.sub(r"https?://\S+", " ", re.sub(r"\]\([^)]*\)", "]", rest)))
        for w_ in wording.british(plain): err(loc, f"British spelling outside a quotation: {w_!r}")
        if technical: continue
        for w_, why in wording.shorthand(wording.QUOTED.sub(" ", plain)): err(loc, f"shorthand a cold reader cannot resolve: {w_!r} ({why})")
        rest = re.sub(r"\]\([^)]*\)", "]", rest); rest = re.sub(r"https?://\S+", " ", rest); rest = re.sub(r"`[^`]*`", " ", rest)
        for s_ in SITE_STRINGS_SORTED:
            if s_ in rest: rest = rest.replace(s_, " ")
        for pat in ALLOW: rest = re.sub(pat, " ", rest)
        m = re.search(r"\d[\d,.]*", rest)
        if m: err(loc, f"number outside a marker: {m.group(0)!r} in ...{rest[max(0, m.start()-40):m.end()+20].strip()}...")
        m = WORDS.search(rest)
        if m: err(loc, f"spelled-out number outside a marker: {m.group(0)!r}")

# ---- 1. site-data.json
DATA = json.load(open(os.path.join(OUT, "site-data.json")))
check_raw("site-data.json", open(os.path.join(OUT, "site-data.json")).read())
check_raw("site.config.json", open(os.path.join(HERE, "site.config.json")).read())
NOBJ = [0]
def walk(x, path):
    if isinstance(x, dict):
        if set(x.keys()) == {"value", "key", "tag"}:
            NOBJ[0] += 1
            if x["tag"] not in ("READ", "DERIVED", "ASSUMED"): err(path, "bad tag")
            try: raw = get(x["key"])
            except Exception: return err(path, f"key not in results.json: {x['key']}")
            if raw != x["value"]: err(path, f"value {x['value']} != results.json {raw} at {x['key']}")
            return
        for k, v in x.items(): walk(v, path + "/" + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x): walk(v, path + f"/{i}")
    elif isinstance(x, bool) or x is None: return
    elif isinstance(x, (int, float)): err(path, f"bare number {x} outside a number object")
    elif isinstance(x, str):
        if x in SITE_STRINGS: return
        check_text("site-data.json" + path, x)
walk(DATA, "")
NAMES = DATA.get("names", {})
for p in DATA["plans"]:
    n = NAMES.get(p["id"])
    if not n or not all(n.get(k) for k in ("full", "short", "title")): err("site-data.json", f"plan {p['id']} has no full name, short form and title in the naming table"); continue
    if p.get("full_name") != n["full"] or p.get("short_name") != n["short"]: err("site-data.json", f"plan {p['id']}: names differ from the naming table")
    c = p.get("cast") or {}
    for k in ("by", "who", "when", "proposes"):
        if not (c.get(k) or "").strip(): err("site-data.json", f"plan {p['id']}: missing fact '{k}' (who proposed it, who that is, when, what it proposes)")
    if p["tier"] not in ("winner", "safety_pick", "no_plan") and not c.get("where"): err("site-data.json", f"plan {p['id']}: a published plan needs a link to where it was published")
def check_first_mentions(where, text):
    for pid, short, ctx in wording.first_mention_problems(text, NAMES): err(where, f"'{short}' appears before the full name of the plan ({NAMES[pid]['full']}): ...{ctx}...")
# same fields for every plan
keys0 = set(DATA["plans"][0].keys())
for p in DATA["plans"]:
    if set(p.keys()) != keys0: err("site-data.json", f"plan {p['id']} does not have the same fields as the first plan")
    for sc in ("own_scale", "matched_scale"):
        o = p["outcomes"][sc]
        if "not_applicable" in o: continue
        for w in ("little_happens", "fast", "very_fast", "explosive"):
            if set(o[w]["classes"].keys()) != set(DATA["meta"]["classes"].keys()): err("site-data.json", f"{p['id']}/{sc}/{w}: classes missing")
tiers = [p["tier"] for p in DATA["plans"]]
for need in ("winner", "safety_pick", "runner_up", "also_ran", "no_plan"):
    if need not in tiers: err("site-data.json", f"no plan with tier {need}")

# ---- 2-5. markdown
MD = sorted(f for f in glob.glob(os.path.join(OUT, "*.md")) + glob.glob(os.path.join(OUT, "plans", "*.md")) if os.path.basename(f) != "GAPS.md")   # GAPS.md is an internal note, not site copy
NMARK = 0
for f in MD:
    t = open(f).read(); NMARK += len(MARK.findall(t)); check_raw(os.path.relpath(f, OUT), t)
    check_text(os.path.relpath(f, OUT), t, allow_withdrawn_lines=os.path.basename(f) == "what-we-got-wrong.md")
    check_first_mentions(os.path.relpath(f, OUT), t)
if os.path.exists(TECH):
    t = open(TECH).read(); NMARK += len(MARK.findall(t)); check_raw("paper/TECHNICAL.md", t)
    check_text("paper/TECHNICAL.md", t, technical=True)
else: err("paper/TECHNICAL.md", "missing (the technical write-up page is built from it)")
check_forbidden("paper/CHANGELOG.md", RECORD)
for need in ["home.md", "how-we-tested.md", "what-we-got-wrong.md", "for-experts.md"] + [p["page"] for p in DATA["plans"]]:   # GAPS.md (an internal working note) is not required
    if not os.path.exists(os.path.join(OUT, need)): err(need, "page missing")
home = open(os.path.join(OUT, "home.md")).read()
for must in ("best we can tell from a model with wide unknowns", "not any one person's published plan", "We did not model it", "No economist outside this project has reviewed any of it yet",
             "This is our judgment, not a result of the test", "What the test does not show", "We do not rank either on safety"):
    if must not in home: err("home.md", f"required framing missing: {must!r}")
_cut = home.find("## " + json.load(open(os.path.join(HERE, "site.config.json")))["findings_heading"])
if _cut < 0: err("home.md", "no findings section")
for p in DATA["plans"]:   # every plan is introduced, with its proposer, before anything is said about how it tested
    if NAMES.get(p["id"]) and NAMES[p["id"]]["title"] not in home[:_cut]: err("home.md", f"plan {p['id']} is not introduced by its full name before the findings")
    if (p.get("cast") or {}).get("by", "\x00") not in home[:_cut]: err("home.md", f"plan {p['id']}: who proposed it is not stated before the findings")
    pg_ = open(os.path.join(OUT, p["page"])).read() if os.path.exists(os.path.join(OUT, p["page"])) else ""
    _v = pg_.find("\n*")
    if not all(lab in pg_[:_v if _v > 0 else 0] for lab in ("**Proposed by.**", "**Who that is.**", "**When.**", "**Where to read it.**", "**What it proposes.**")): err(p["page"], "the five facts about who proposed the plan must come before the verdict")
if home.find("not any one person's published plan") > _cut: err("home.md", "the statement that the best-testing design is a composite must come before the findings")

# ---- 6. READ figures
bad = [k for k, v in RES["site"]["sources_read"].items() if not v["found_in_saved_text"]]
if bad: err("results.json", f"READ figures not found in saved source text: {bad}")

# ---- 7. the built pages (site/build), if present
from html.parser import HTMLParser
BUILD = os.path.join(HERE, "build")
BLOCK_TAGS = {"dt", "dd", "dl", "p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "tr", "div", "section", "article", "header", "footer", "nav", "main", "figure", "figcaption", "blockquote",
              "summary", "details", "ul", "ol", "table", "thead", "tbody", "title", "button", "label", "legend", "fieldset", "option", "select", "pre", "noscript", "body", "html", "head", "a"}
VOID = {"meta", "link", "br", "img", "hr", "input", "source", "wbr"}
NOVF_OK = re.compile(r"zip, [\d.]+ (KB|MB)")   # the only untraced digits allowed in a page: the size of the download
AXIS_OK = re.compile(r"(0\.001|0\.01|0\.1|1|10|100|1,000|10,000|100,000)\u00d7")   # scale marks on a chart axis: powers of ten only, never a result
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines = []; self.buf = []; self.stack = []; self.skip = 0; self.figs = []; self.fig = None; self.novf = []; self.axis = []; self.mapn = []; self.refs = []; self.ids = set(); self.wd = 0
    def flush(self):
        t = re.sub(r"\s+", " ", "".join(self.buf)).strip(); self.buf = []
        if t: self.lines.append(("> " if self.wd else "") + t)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k) is not None: self.refs.append(a[k])
        if tag == "img":
            if not (a.get("alt") or "").strip(): err("html", "image without alt text: " + str(a.get("src")))
            self.flush(); self.lines.append(a.get("alt") or ""); return
        if tag in VOID: return
        kind = "skip" if (tag in ("script", "style") or "data-audio-ui" in a) else "mapn" if "data-mapn" in a else "novf" if "data-novf" in a else "axis" if "data-axis" in a else "fig" if "fig" in (a.get("class") or "").split() else "wd" if (tag == "blockquote" and "withdrawn" in (a.get("class") or "")) else "code" if tag == "code" else ""
        if tag in BLOCK_TAGS and tag != "a": self.flush()
        self.stack.append((tag, kind))
        if kind == "mapn": self.skip += 1; self.mapn.append([a.get("data-mapn"), ""])
        if kind in ("skip", "novf", "axis"):
            self.skip += 1
            if kind == "novf": self.novf.append("")
            if kind == "axis": self.axis.append("")
        elif kind == "fig": self.fig = [a.get("data-key", ""), a.get("data-tag", ""), ""]
        elif kind == "wd": self.wd += 1
        elif kind == "code": self.buf.append("`")
    def handle_endtag(self, tag):
        if tag in VOID: return
        while self.stack:
            t, kind = self.stack.pop()
            if kind in ("skip", "novf", "axis", "mapn"): self.skip -= 1
            elif kind == "fig":
                k, tg, d = self.fig; self.fig = None; self.figs.append((d, k, tg)); self.buf.append(f"[[{d}||{k}||{tg}]]")
            elif kind == "code": self.buf.append("`")
            if t in BLOCK_TAGS and t != "a": self.flush()
            if kind == "wd": self.wd -= 1
            if t == tag: break
    def handle_data(self, data):
        if self.skip:
            if self.stack and self.stack[-1][1] == "mapn": self.mapn[-1][1] += data; return
            if self.stack and any(k == "novf" for _, k in self.stack) and not any(k == "skip" for _, k in self.stack): self.novf[-1] += data
            elif self.stack and self.stack[-1][1] == "axis": self.axis[-1] += data
            return
        if self.fig is not None: self.fig[2] += data
        else: self.buf.append(data)
MAPN = []
NHTML = NFIG = NLINK = NSW = 0; NAUD = [0, 0, 0.0]
if os.path.isdir(BUILD):
    man = json.load(open(os.path.join(BUILD, "manifest.json")))
    pages = {}
    for d, _, fs in os.walk(BUILD):
        for f in fs:
            if f.endswith(".html"):
                rel = os.path.relpath(os.path.join(d, f), BUILD); raw = open(os.path.join(d, f)).read()
                pg = Page(); pg.feed(raw); pg.close(); pg.flush(); pages[rel] = pg
                if "%%" in raw: err(rel, "unfilled placeholder")
    for d, _, fs in os.walk(BUILD):
        for f in fs:
            if f.endswith(TEXT_EXTS + (".svg",)):
                with open(os.path.join(d, f), "rb") as fh_: check_raw("build/" + os.path.relpath(os.path.join(d, f), BUILD), fh_.read().decode("utf-8", errors="ignore"))
    for rel in man["pages"]:
        if rel not in pages: err(rel, "listed in the manifest but not built")
    for rel, pg in sorted(pages.items()):
        NHTML += 1
        # links: relative only, and every one must land on a file (and an id) inside the build
        for r in pg.refs:
            if rel == "404.html": break   # added by finalize_build.py after this check normally runs; it is served at any path, so its links are root-absolute on purpose
            NLINK += 1
            if re.match(r"^(https?:|mailto:|data:)", r): continue
            if r.startswith("/") or re.match(r"^[a-z]+:", r): err(rel, f"link is not relative: {r}"); continue
            path, _, frag = r.partition("#")
            path = path.split("?", 1)[0]   # finalize_build.py adds ?v=<hash> to asset links; the file is the same
            tgt = os.path.normpath(os.path.join(os.path.dirname(rel), path)) if path else rel
            if tgt.startswith(".."): err(rel, f"link leaves the site: {r}"); continue
            if not os.path.exists(os.path.join(BUILD, tgt)): err(rel, f"broken link: {r}"); continue
            if frag and tgt in pages and frag not in pages[tgt].ids: err(rel, f"link to a missing anchor: {r}")
        for t in pg.novf:
            if not NOVF_OK.fullmatch(t.strip()): err(rel, f"unchecked text that is not a file size: {t.strip()[:80]!r}")
        for t in pg.axis:
            if not AXIS_OK.fullmatch(t.strip()): err(rel, f"axis mark that is not a power of ten: {t.strip()[:40]!r}")
        for k_, v_ in pg.mapn: MAPN.append((rel, k_, v_.strip()))
        if rel in man["not_number_checked"]: continue
        NFIG += len(pg.figs)
        check_text("build/" + rel, "\n".join(pg.lines), allow_withdrawn_lines=(rel == "what-we-got-wrong.html"), technical=(rel == TECH_PAGE))
        if rel != TECH_PAGE: check_first_mentions("build/" + rel, "\n".join(pg.lines))
        src = man["content_source"].get(rel)
        if src:
            have = {}; want = {}
            for d_, k_, _ in pg.figs: have[(d_, k_)] = have.get((d_, k_), 0) + 1
            for d_, k_, _ in MARK.findall(open(os.path.join(OUT, src)).read()): want[(d_, k_)] = want.get((d_, k_), 0) + 1
            for (d_, k_), n_ in want.items():   # every figure the content carries must be on the page at least as often
                if have.get((d_, k_), 0) < n_: err("build/" + rel, f"figure in {src} is missing from the page: {d_} at {k_}")
    # ---- the listen player (build_audio.py): every page has a manifest, every file in it exists, no duration is zero.
    # Skipped for the no-audio build (SITE_AUDIO=0), which must carry no player at all; pages in the manifest's "no_audio" never have one.
    if TECH_PAGE in pages and TECH_PAGE not in man["pages"]: err("build/manifest.json", "technical.html is built but not listed")
    if TECH_PAGE not in pages: err("build/" + TECH_PAGE, "the technical write-up page was not built")
    NO_AUDIO = set(man.get("no_audio", []))
    for rel in (man["pages"] if not AUDIO_ON else sorted(NO_AUDIO)):
        raw_ = open(os.path.join(BUILD, rel)).read() if os.path.exists(os.path.join(BUILD, rel)) else ""
        if "data-audio-ui" in raw_ or "<!--AUDIO-->" in raw_ or "audio.js" in raw_: err("build/" + rel, "the listen player is on a page that should have none" + ("" if AUDIO_ON else " (SITE_AUDIO=0)"))
    for rel in (man["pages"] if AUDIO_ON else []):
        if rel in NO_AUDIO: continue
        mp = os.path.join(BUILD, "audio", rel[:-5] + ".json")
        if not os.path.exists(mp): err("build/" + rel, "no audio manifest (run site/build_audio.py after build_site.py)"); continue
        am = json.load(open(mp)); NAUD[0] += 1
        raw_ = open(os.path.join(BUILD, rel)).read()
        if 'id="au-data"' not in raw_ or 'class="au-start"' not in raw_: err("build/" + rel, "the listen control is not on the page")
        if not am.get("sections"): err("build/" + rel, "audio manifest has no sections")
        tot_ = 0.0
        for s_ in am.get("sections", []):
            fp = os.path.join(BUILD, "audio", s_["file"]); NAUD[1] += 1
            if not (s_.get("title") or "").strip(): err("build/" + rel, f"audio section {s_.get('id')} has no title")
            if not os.path.exists(fp) or os.path.getsize(fp) < 1000: err("build/" + rel, f"audio file missing or empty: {s_['file']} ({s_.get('title')})")
            if not s_.get("duration") or s_["duration"] <= 0: err("build/" + rel, f"audio section with no duration: {s_.get('title')}")
            if s_["file"] not in raw_: err("build/" + rel, f"audio file in the manifest but not on the page: {s_['file']}")
            if f'data-au="{s_["id"]}"' not in raw_: err("build/" + rel, f"audio section has no anchor on the page: {s_.get('title')}")
            tot_ += s_.get("duration") or 0
        if abs(tot_ - am.get("total_seconds", -1)) > 0.5: err("build/" + rel, "audio manifest total does not match its sections")
        NAUD[2] += tot_
    if "index.html" in pages:
        txt = " ".join(pages["index.html"].lines)
        for must in ("best we can tell from a model with wide unknowns", "not any one person's published plan", "We did not model it", "No economist outside this project has reviewed any of it yet",
             "This is our judgment, not a result of the test", "What the test does not show", "We do not rank either on safety"):
            if must not in txt: err("build/index.html", f"required framing missing: {must!r}")
    for d, _, fs in os.walk(BUILD):   # interface strings, chart labels and the switcher's data: American spelling there too
        for f in fs:
            if f.endswith((".js", ".css")):
                for m_ in wording.BRITISH.finditer(open(os.path.join(d, f), errors="replace").read()): err("build/" + os.path.relpath(os.path.join(d, f), BUILD), f"British spelling: {m_.group(0)!r}")
    # the switcher's data file
    swp = os.path.join(BUILD, "assets", "switcher-data.js")
    if os.path.exists(swp):
        sw = json.loads(re.fullmatch(r"window\.SWITCHER_DATA=(.*);\s*", open(swp).read(), re.S).group(1))
        for pid, scs in sw["cells"].items():
            for sc, ws in scs.items():
                for w_, cs in ws.items():
                    for c_, ms in cs.items():
                        for m_, v in ms.items():
                            base = f"site/outcomes/{pid}/{sc}/{w_}/classes/{c_}/{m_}"; where = "switcher-data.js:" + base
                            for end, disp, val in (("low", v[0], v[2]), ("high", v[1], v[3])):
                                NSW += 1; check_marker(where, disp, base + "/" + end)
                                try:
                                    if get(base + "/" + end) != val: err(where, f"{end} value {val} != results.json")
                                except Exception: pass
                            for end, ix in (("low", v[4]), ("high", v[5])):
                                try: same = wording.us(get(base + "/" + end + "_when")) == sw["whens"][ix]
                                except Exception: same = False
                                if not same: err(where, f"{end}-end range driver is not the string results.json gives")
        for pid, scs in sw.get("feels", {}).items():      # the "feels like" dollars in the switcher
            for sc, ws in scs.items():
                for w_, cs in ws.items():
                    for c_, ms in cs.items():
                        for m_, v in ms.items():
                            base = f"site/feels_like_2026/outcomes/{pid}/{sc}/{w_}/{c_}/{m_}"
                            for end, disp in (("low", v[0]), ("high", v[1])): NSW += 1; check_marker("switcher-data.js:" + base, disp, base + "/" + end)
        for c_, disp in sw.get("today", {}).items(): NSW += 1; check_marker("switcher-data.js:today", disp, "site/feels_like_2026/base_2025_income_in_2026_dollars/" + c_)
        if "feels_note" in sw: check_text("switcher-data.js text", sw["feels_note"] + "\n" + sw.get("buys_note", ""))
        for pid, scs in sw.get("buys", {}).items():
            for sc, ws in scs.items():
                for w_, cs in ws.items():
                    for c_, v in cs.items():
                        for e_, row in zip(("low", "high"), v):
                            for s_, disp in zip(("goods_and_services", "housing", "ranked"), row):
                                NSW += 1; check_marker("switcher-data.js:buys", disp, f"site/outcomes/{pid}/{sc}/{w_}/classes/{c_}/in_2040/buys_at_{e_}/{s_}")
        for w_, wv in sw["worlds"].items():
            for pre_, disp, key_, post_ in wv["facts"]:
                NSW += 1; check_marker("switcher-data.js:" + key_, disp, key_); check_text("switcher-data.js worlds", pre_ + " " + post_)
            check_text("switcher-data.js worlds", wv["label"] + "\n" + wv["short"])
        loose = [sw["note"]] + list(sw["na"].values()) + [x for c in sw["classes"].values() for x in c.values()] + [x for g in ("measures", "scales") for c in sw[g].values() for x in c.values()] + list(sw["tiers"].values()) + [p_["short"] for p_ in sw["plans"]] + [x for f_ in sw.get("families", {}).values() for x in f_.values()]
        check_text("switcher-data.js text", "\n".join(loose))
    else: err("build", "assets/switcher-data.js missing")

# ---- 6. the machine-readable layer: llms.txt, llms-full.txt, a markdown twin per page, data files, changelog feed
NMACH = [0, 0, 0]   # files re-derived, compact figures checked, number objects checked in the data files
if os.path.isdir(BUILD) and os.path.exists(os.path.join(BUILD, "llms.txt")):
    sys.path.insert(0, HERE); import build_machine as BM
    try: EXPECT, _TW, _ = BM.build_all()
    except Exception as e_: err("machine layer", f"could not be re-derived from the sources: {e_!r}"); EXPECT = {}
    for path_, text_ in EXPECT.items():   # every machine file is exactly what the page sources give: no stale or hand-edited file
        fp_ = os.path.join(BUILD, path_)
        if not os.path.exists(fp_): err("build/" + path_, "machine file missing"); continue
        if open(fp_).read() != text_: err("build/" + path_, "differs from what the sources give (stale build or edited by hand)")
        NMACH[0] += 1
    for rel_ in man["pages"]:   # every page has its markdown twin, and its head points to it
        if not os.path.exists(os.path.join(BUILD, rel_[:-5] + ".md")): err(rel_, "no markdown twin (.md) for this page")
        raw_ = open(os.path.join(BUILD, rel_)).read()
        for need_ in ('rel="canonical"', 'type="text/markdown"', "llms.txt", "application/ld+json", 'name="description"'):
            if need_ not in raw_: err(rel_, f"head lacks {need_}")
    # every figure in the text files is a figure the pages show, with the same tag; no other digits; no withdrawn claim
    SHOWN = set()
    for f_ in MD: SHOWN |= {(d_, BM.TAGC[g_]) for d_, _k, g_ in MARK.findall(open(f_).read())}
    SHOWN |= {(d_, BM.TAGC[g_]) for d_, _k, g_ in MARK.findall(open(os.path.join(OUT, "site-data.json")).read())}
    if os.path.exists(TECH): SHOWN |= {(d_, BM.TAGC[g_]) for d_, _k, g_ in MARK.findall(open(TECH).read())}
    TOK = re.compile(r" \[(R|D|A)\]")
    for d_, _, fs_ in os.walk(BUILD):
        for f_ in fs_:
            if not (f_.endswith(".md") or f_ in ("llms.txt", "llms-full.txt")) or "/data" in d_: continue
            where_ = "build/" + os.path.relpath(os.path.join(d_, f_), BUILD); wwg_ = f_ in ("what-we-got-wrong.md", "llms-full.txt")
            tech_ = os.path.relpath(os.path.join(d_, f_), BUILD) == TECH_TWIN   # the technical write-up: free digits allowed (see the docstring)
            for n_, line_ in enumerate(open(os.path.join(d_, f_)).read().split("\n"), 1):
                if f_ == "llms-full.txt" and line_.startswith("<!-- page: "): tech_ = line_.rstrip().endswith("/" + TECH_PAGE + " -->")
                line_ = line_.replace(BM.LEGEND, " ").replace(SITE_HOST, " ") if SITE_HOST else line_.replace(BM.LEGEND, " ")
                cut_ = []
                for m_ in TOK.finditer(line_):
                    words_ = line_[:m_.start()].split(" "); hit_ = None
                    for k_ in (1, 2, 3):
                        cand_ = " ".join(words_[-k_:]).lstrip("(*|")
                        if (cand_, m_.group(1)) in SHOWN: hit_ = cand_; break
                    NMACH[1] += 1
                    if hit_ is None: err(f"{where_}:{n_}", f"figure tagged [{m_.group(1)}] is not one the pages show: ...{line_[max(0, m_.start()-30):m_.end()]!r}"); continue
                    cut_.append((m_.start() - len(hit_), m_.end()))
                rest_ = line_
                for a_, b_ in reversed(cut_): rest_ = rest_[:a_] + " " + rest_[b_:]
                if not (wwg_ and line_.startswith("> Withdrawn")):
                    for w_ in WITHDRAWN:
                        if re.search(w_["pattern"], rest_, re.I): err(f"{where_}:{n_}", f"withdrawn claim reappears ({w_['id']})")
                rest_ = re.sub(r"<!--.*?-->", " ", rest_); rest_ = re.sub(r"\]\([^)]*\)", "]", rest_); rest_ = re.sub(r"https?://\S+", " ", rest_); rest_ = re.sub(r"`[^`]*`", " ", rest_)
                for s_ in SITE_STRINGS_SORTED:
                    if s_ in rest_: rest_ = rest_.replace(s_, " ")
                for pat_ in ALLOW: rest_ = re.sub(pat_, " ", rest_)
                if line_.startswith("> Withdrawn") or tech_: continue   # quotations of withdrawn text keep their old wording, as on the page; the write-up states parameters
                m_ = re.search(r"\d[\d,.]*", rest_)
                if m_: err(f"{where_}:{n_}", f"number without a tag: {m_.group(0)!r} in ...{rest_[max(0, m_.start()-40):m_.end()+20].strip()}...")
    # the data files: every number object matches results.json; text inside them passes the same checks as site-data.json
    _b4 = NOBJ[0]
    for f_ in ("plans", "worlds", "households"):
        j_ = json.load(open(os.path.join(BUILD, "data", f_ + ".json")))
        walk(j_[f_], "data/" + f_ + ".json")
    for s_ in json.load(open(os.path.join(BUILD, "data", "sources.json")))["sources"]: walk(s_["figure"], "data/sources.json/" + s_["id"])
    NMACH[2] = NOBJ[0] - _b4; NOBJ[0] = _b4
    if open(os.path.join(BUILD, "data", "site-data.json")).read() != open(os.path.join(OUT, "site-data.json")).read(): err("build/data/site-data.json", "not the same as content/site-data.json")
elif os.path.isdir(BUILD): err("build", "machine layer missing (run site/build_machine.py after build_audio.py)")

print(f"number objects checked in site-data.json: {NOBJ[0]} | markers checked in markdown: {NMARK} | pages: {len(MD)} | withdrawn-claim patterns: {len(WITHDRAWN)} (of which removed everywhere: {len(EVERYWHERE)}) | READ figures: {len(RES['site']['sources_read'])}")
if os.path.isdir(BUILD): print(f"built site: {NHTML} HTML pages | figures checked in HTML: {NFIG} | links checked: {NLINK} | switcher figures checked: {NSW} | " + (f"audio: {NAUD[0]} page manifests, {NAUD[1]} sections, {NAUD[2]/3600:.2f} hours" if AUDIO_ON else "audio: off (SITE_AUDIO=0), audio checks skipped"))
else: print("built site: no site/build folder, HTML not checked")
if os.path.isdir(BUILD): print(f"machine layer: {NMACH[0]} files re-derived and matched | tagged figures checked in text: {NMACH[1]} | number objects checked in data files: {NMACH[2]}")
if ERR:
    print(f"FAIL: {len(ERR)} problem(s)")
    for e in ERR[:60]: print("  -", e)
    sys.exit(1)
print("PASS")
