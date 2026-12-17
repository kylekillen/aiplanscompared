#!/usr/bin/env python3
"""The "listen" layer of the plans review site.

Runs AFTER build_site.py. For every built page it
  1. reads the built HTML (the page itself, so the voice can never say something the page does not) and writes a spoken
     script: one audio section for the top of the page, one per top-level heading, and one per collapsed detail section;
  2. synthesizes each section with the local Kokoro voice af_heart, checks every
     chunk against the local speech-to-text server, and stores one MP3 per section in site/audio-cache/, named by a hash
     of the spoken text, so an edit re-synthesizes only the sections whose words changed. A section longer than about
     4.5 minutes is heard in parts of two to four minutes, cut before a sub-heading where it can be, else at a paragraph end. Where the whole section is already in the cache, its parts are cut out of that file at the silences
     the build put between paragraphs (found by aligning the planned gaps with the silent runs), each cut confirmed by
     transcript, not spoken again; a part that cannot be cut cleanly, or whose words changed, is synthesized;
  3. copies the files a page needs into build/audio/, writes a manifest per page, and puts the player's data and its
     no-JavaScript download links into the page.

Spoken-script rules: headings are announced; prose is read as written; tables and charts are not read cell by cell (the
sentences around them are read, then "the full table is on the page"); links, source tags, results-file keys, footnote
marks, chips and buttons are not spoken; years, symbols and a short list of names are respelled for the voice (RESPELL).

Usage:  python3 site/build_audio.py              synthesize what is missing, then wire the pages
        python3 site/build_audio.py --no-synth   never call the voice; fail if a section is missing from the cache
        python3 site/build_audio.py --scripts    write the spoken scripts to audio-cache/scripts/ and stop
        python3 site/build_audio.py --report     also print duration and size per page
        python3 site/build_audio.py --off        no audio: strip the player's place and its scripts from every page, write no
                                                 build/audio (the no-audio build, `make site-noaudio`; the verifier then runs with SITE_AUDIO=0)
The technical write-up (technical.html) never gets a player and is not in "Play everything": it is long and technical, and
equations and parameter tables do not read well aloud.
Stdlib, plus ffmpeg, plus numpy for cutting long sections (in paper/.venv-paper, which `make site` uses). Local servers only: Kokoro at 127.0.0.1:8765, speech-to-text at 127.0.0.1:8766. Neither is
started, stopped or configured here; if the voice is busy or down this waits, retries, then fails loudly.
"""
import difflib, hashlib, html, json, os, re, shutil, subprocess, sys, time, urllib.request
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
CACHE = os.path.join(HERE, "audio-cache")
CFG = json.load(open(os.path.join(HERE, "site.config.json")))
VOICE, SPEED = "af_heart", 1.0
TTS_URL = "http://127.0.0.1:8765/v1/audio/speech"
def _listening(host, port):
    import socket
    try: socket.create_connection((host, port), timeout=2).close(); return True
    except OSError: return False
# The speech-to-text server may run on this machine or on a helper machine on the local link. PLANS_STT_URL picks it;
# otherwise this machine's port is used if it answers, else the helper's (PLANS_STT_HELPER_URL, with a default). Without a
# transcriber every chunk "fails" its check and is retried for hours, so main() stops at once if neither answers.
STT_HELPER_URL = os.environ.get("PLANS_STT_HELPER_URL", "http://127.0.0.1:8766/v1/audio/transcriptions")
STT_URL = os.environ.get("PLANS_STT_URL") or ("http://127.0.0.1:8766/v1/audio/transcriptions" if _listening("127.0.0.1", 8766) else STT_HELPER_URL)
def _stt_up():
    import urllib.parse
    u = urllib.parse.urlparse(STT_URL); return _listening(u.hostname, u.port or 80)
RATE = 24000                 # Kokoro's own sample rate
BITRATE = "40k"              # mono MP3: plays everywhere, iPhone Safari included
LUFS = -17.0                 # every section is brought to the same loudness
VERSION = "v2-pausefix"      # bump to re-synthesize everything (v2: the voice bake-off's pause and script fix, 8 Dec 2026)
MAXCHUNK = 420               # characters per request to the voice: well under its limit, split at sentence ends
# Pauses (seconds). Many listeners use 2x, which halves every one of them, and Kokoro's own pauses inside a sentence run 0.27 to
# 0.76 s, so a structural pause must stay longer than a comma at 2x. Settled in a voice bake-off (not in this repository):
# a heading leaves 0.55 s at 2x, a list item 0.37 s. Every heading, label, list item and sentence is its own request to the voice.
GAP = {"lead": 0.25, "h_before": 1.3, "h_after": 1.1, "p": 0.85, "note": 0.85, "list_start": 0.85, "li": 0.75, "list_end": 1.0,
       "label": 0.5, "sent": 0.35, "tail": 1.1}
ORDINAL = "First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth".split()
AUDIO_WORKERS = int(os.environ.get("AUDIO_WORKERS", "1"))     # one request to the voice at a time: the machine runs other jobs too
MEM_PAUSE, MEM_STOP, MEM_STOP_AFTER = 30, 20, 300             # free-memory guard (percent, percent, seconds), checked before each section
ARGS = set(sys.argv[1:])

# ------------------------------------------------------------------ respelling: what the voice gets wrong, and the fix
# Checked by ear-by-transcript against the local speech-to-text server. Left alone because the voice says them right:
# Altman, Anthropic, DeepMind, OpenAI, Garman, Clancy, AI, GDP, percent signs and dollar amounts.
RESPELL = [
    (r"\bGrowiec\b", "Groviets"),          # Polish: GROH-vyets
    (r"\bKorinek\b", "Kor-in-eck"),        # KOR-ih-neck
    (r"\bAyanna\b", "Eye-anna"),           # the voice drops a syllable otherwise
    (r"\bTcherneva\b", "Cherneva"),        # the T is silent
    (r"\bBastani\b", "Bastahni"),
    (r"\bKokotajlo\b", "Coco-tylo"),       # ko-ko-TIE-low
    (r"\bAmadé\b", "Ahmaday"),
    (r"\bDoucet\b", "Doo-set"),
    (r"\bImas\b", "Eemas"),
    (r"\bSzkr\u00f3bka\b", "Skroobka"),
    (r"\bMaciej\b", "Mahchay"),
    (r"\bWeyl\b", "Wile"),
    (r"\bGough\b", "Goff"),
    (r"\bSchatz\b", "Shahts"),
    (r"\bresults\.json\b", "results dot jason"),
    (r"\bsite-data\.json\b", "site data dot jason"),
    (r"\bH\.Res\.", "House Resolution"),
    (r"\bH\.R\.", "H R"),
    (r"\bS\. (?=\d)", "Senate bill "),
]
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()
def two(n): return ONES[n] if n < 20 else TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
def year_words(y):
    y = int(y); c, r = divmod(y, 100)
    if y == 2000: return "two thousand"
    if 2000 < y < 2010: return "two thousand " + ONES[r]
    if r == 0: return two(c) + " hundred"
    return two(c) + " " + ("oh " + ONES[r] if r < 10 else two(r))
DECADE = {"0": "hundreds", "1": "tens", "2": "twenties", "3": "thirties", "4": "forties", "5": "fifties", "6": "sixties", "7": "seventies", "8": "eighties", "9": "nineties"}

def plain(t):
    """Symbols to words. The result still shows digits; it is what the transcript check compares against."""
    t = t.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'").replace("\u00a0", " ").replace("\u2026", "...")
    t = re.sub(r"\b((?:19|20)\d\d)\s*[-\u2013]\s*(\d\d)\b(?![\d,.]\d)", lambda m: f"{m.group(1)} to {m.group(1)[:2]}{m.group(2)}", t)      # 2028-40
    t = re.sub(r"(?<=\d)\s*[\u2013\u2014]\s*(?=\d)", " to ", t)
    t = re.sub(r"\s*[\u2013\u2014]\s*", ", ", t)
    t = re.sub(r"(?<![\w.])-(?=\d)", "minus ", t)
    t = re.sub(r"\$\s?(\d+(?:,\d{3})*(?:\.\d+)?)(\s+(?:thousand|million|billion|trillion))?", lambda m: f"{m.group(1)}{m.group(2) or ''} dollars", t)
    t = re.sub(r"(?<=\d)\s?\u00d7", " times", t).replace("\u00d7", " times ")
    t = re.sub(r"(?<=\d)\s?%", " percent", t).replace("%", " percent")
    t = re.sub(r"\s*&\s*", " and ", t)
    t = re.sub(r"\be\.g\.,?", "for example,", t); t = re.sub(r"\bi\.e\.,?", "that is,", t); t = re.sub(r"\bvs\.?(?=\s)", "versus", t)
    t = re.sub(r"(?<=[A-Za-z])/(?=[A-Za-z])", " or ", t)
    t = t.replace("\u2248", "about ").replace("\u2265", "at least ").replace("\u2264", "at most ").replace("\u2192", " to ")
    t = re.sub(r"[*\[\]`_#<>|]", " ", t)
    t = re.sub(r"\(\s*[,;]?\s*\)", " ", t)
    t = re.sub(r"\s+([,.;:?!])", r"\1", t)
    t = re.sub(r"([,;:])\1+", r"\1", t); t = re.sub(r",\s*\.", ".", t)
    return re.sub(r"\s+", " ", t).strip()
def voiced(t):
    """What is sent to the voice: years as a person says them, names respelled."""
    t = re.sub(r"\b(19|20)(\d)0s\b", lambda m: two(int(m.group(1))) + " " + DECADE[m.group(2)], t)
    t = re.sub(r"(?<![\d$.,\-])\b((?:19|20)\d\d)\b(?![\d%]|[,.]\d)", lambda m: year_words(m.group(1)), t)
    for pat, rep in RESPELL: t = re.sub(pat, rep, t)
    return t

# ------------------------------------------------------------------ 1. the spoken script, read off the built page
SKIP_TAGS = {"script", "style", "noscript", "svg", "nav", "pre", "sup", "button", "select", "label", "legend", "table", "footer"}
SKIP_CLASSES = {"film", "tbl", "chart", "mini-fold", "astable", "tags", "crumb", "filter", "ph", "vh", "fold-x", "fold-s", "go", "more", "cast-flag", "sw", "byline", "pager", "au", "rc-legend", "rc-note", "fy"}
NOTE_OF = {"tbl": "T", "astable": "T", "chart": "C", "sw": "S", "fy": "F"}
NOTES = {"T": "The full table is on the page.", "C": "The chart is on the page.", "CT": "The chart and the full table are on the page.", "S": "The switcher is on the page.", "F": "The household finder is on the page."}
BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "dt", "dd", "summary", "blockquote", "figcaption", "div", "section", "ul", "ol", "dl", "details", "header", "article", "figure", "td", "th", "main"}
VOID = {"meta", "link", "br", "img", "hr", "input", "source", "wbr", "use", "path", "circle"}
HEAD = {"h1", "h2", "h3", "h4", "h5", "h6"}
SOURCE_LINK = {"source", "sources", "link"}

class Script(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.raw = raw; self.line_at = [0]
        for m in re.finditer("\n", raw): self.line_at.append(m.end())
        self.stack = []; self.skip = 0; self.in_main = False; self.buf = []; self.btype = "p"; self.block_pos = None
        self.secs = []; self.cur = None; self.top_title = ""; self.pending_detail = None; self.after_detail = False; self.notes = ""
        self.link_at = []; self.code_at = []
        self.feed(raw); self.close()
        if self.cur: self.flush(); self.flush_notes()
        self.secs = [s for s in self.secs if s["blocks"]]
    def off(self):
        l, c = self.getpos(); return self.line_at[l - 1] + c
    def start(self, kind, pos, title=None, collapsed=False):
        self.flush_notes()
        self.cur = {"kind": kind, "pos": pos, "title": title, "collapsed": collapsed, "blocks": []}; self.secs.append(self.cur)
    def flush_notes(self):
        if self.notes and self.cur is not None:
            key = "".join(k for k in "CTSF" if k in self.notes); key = key if key in NOTES else key[0]
            self.cur["blocks"].append(("note", NOTES[key], None))
        self.notes = ""
    def flush(self):
        t = plain("".join(self.buf)); self.buf = []
        bt = self.btype; self.btype = "p"
        if not t or not re.search(r"[A-Za-z0-9]", t): return
        if any(f.get("summary") for f in self.stack): bt = "h"
        if self.pending_detail is not None:
            self.start("detail", self.pending_detail, title=t.rstrip("."), collapsed=True); self.pending_detail = None; self.after_detail = False
            for f in reversed(self.stack):
                if f.get("fold"): f["own"] = True; break
        elif self.after_detail:
            self.start("cont", self.block_pos, title=self.top_title + ", continued", collapsed=any(f.get("fold") for f in self.stack)); self.after_detail = False
        if self.cur is None: return
        if self.cur["title"] is None and bt == "h": self.cur["title"] = t.rstrip("."); self.top_title = self.cur["title"]
        self.flush_notes()
        if not re.search(r"[.?!:;\"')]$", t): t += "."
        self.cur["blocks"].append((bt, t, self.block_pos))     # where the block starts in the HTML: a part of a long section is anchored there
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); cls = set((a.get("class") or "").split())
        if tag == "main": self.in_main = True; self.start("lead", None); return
        if not self.in_main: return
        if tag in VOID:
            if tag == "br": self.buf.append(" ")
            return
        fr = {"tag": tag}
        if self.skip: self.skip += 1; fr["skip"] = True; self.stack.append(fr); return
        kick = "kicker" in cls and not any("tested" in f.get("cls", ()) for f in self.stack)
        if tag in SKIP_TAGS or (cls & SKIP_CLASSES) or kick:
            if tag in BLOCK: self.flush()
            for c in cls:
                if c in NOTE_OF: self.notes += NOTE_OF[c]
            self.skip = 1; fr["skip"] = True; self.stack.append(fr); return
        fr["cls"] = cls
        if tag in BLOCK:
            self.flush()
            if not self.buf: self.block_pos = (self.off(), tag)
        if tag == "details":
            fr["fold"] = True; fr["own"] = False; self.pending_detail = (self.off(), tag)
        elif tag == "summary": fr["summary"] = True
        elif tag in HEAD:
            self.btype = "h"
            if tag == "h1": self.cur["pos"] = (self.off(), tag)
            elif tag == "h2":
                infold = self.pending_detail is not None
                self.start("section", (self.off(), tag), collapsed=infold); self.pending_detail = None; self.after_detail = False
        elif tag == "dt": self.btype = "dt"
        elif tag == "li": self.btype = "li"
        elif tag == "a": self.link_at.append(len(self.buf))
        elif tag == "code": self.code_at.append(len(self.buf))
        self.stack.append(fr)
    def handle_endtag(self, tag):
        if not self.in_main or tag in VOID: return
        if tag == "main": self.flush(); self.flush_notes(); self.in_main = False; return
        while self.stack:
            fr = self.stack.pop()
            if fr.get("skip"): self.skip = max(0, self.skip - 1)
            else:
                t = fr["tag"]
                if t == "a" and self.link_at:
                    k = self.link_at.pop()
                    if "".join(self.buf[k:]).strip().lower() in SOURCE_LINK: del self.buf[k:]
                elif t == "code" and self.code_at:
                    k = self.code_at.pop(); c = "".join(self.buf[k:]).strip()
                    if "/" in c or "_" in c or len(c.split()) > 3 or re.search(r"[=(){}]", c):      # a key or a command: not spoken; "one key" keeps the sentence whole
                        del self.buf[k:]; self.buf.append("One key" if not "".join(self.buf).strip() else "a key")
                elif t in ("dt",): self.btype = "dt"; self.flush()
                elif t in BLOCK:
                    if t in HEAD or t == "summary": self.btype = "h"
                    elif t == "li" and self.buf: self.btype = "li"
                    self.flush()
                    if t == "details" and fr.get("own"): self.flush_notes(); self.after_detail = True
                    if t == "details" and not fr.get("own"): self.pending_detail = None
            if fr["tag"] == tag: break
    def handle_data(self, data):
        if self.in_main and not self.skip: self.buf.append(data)

ABBR = re.compile(r"(?:(?<!Plan )\b[A-Z]|\b(?:Mr|Mrs|Ms|Dr|Sen|Rep|St|No|Inc|Jr|Sr|vs|U\.S|H\.R|H\.Res|Prof|Gov|approx|cf|al))\.$")
def sentences(t):
    parts = re.split(r"(?<=[.?!])([\"')]*)\s+(?=[\"'(]?[A-Z0-9])", t); out = []; cur = ""
    it = iter(parts)                                    # re.split with one group: text, closer, text, closer, ...
    for seg in it:
        closer = next(it, "") or ""
        cur += seg + closer
        if ABBR.search(seg): cur += " "; continue
        out.append(cur.strip()); cur = ""
    if cur.strip(): out.append(cur.strip())
    return [s for s in out if s]
def chunks(t):
    """One paragraph -> requests to the voice, each at most MAXCHUNK characters, cut only at sentence ends (or, for a
    single over-long sentence, at a comma or a space)."""
    out = []; cur = ""
    for s in sentences(t):
        while len(s) > MAXCHUNK:
            cut = max(s.rfind("; ", 0, MAXCHUNK), s.rfind(", ", 0, MAXCHUNK))
            if cut < MAXCHUNK // 3: cut = s.rfind(" ", 0, MAXCHUNK)
            if cur: out.append(cur); cur = ""
            out.append(s[:cut + 1].strip()); s = s[cut + 1:].strip()
        if cur and len(cur) + 1 + len(s) > MAXCHUNK: out.append(cur); cur = s
        else: cur = (cur + " " + s).strip()
    if cur: out.append(cur)
    return out
def end_sentence(t):
    """Every utterance ends in a full stop (or ? !): a colon, semicolon or comma at the end keeps the voice's pitch up and it runs on."""
    t = t.rstrip()
    if t[-1:] in (":", ";", ","): t = t[:-1].rstrip() + "."
    if not re.search(r"[.?!][\"')\u201d]*$", t): t += "."
    return t
GLUE_OK = re.compile(r"(?:Mc|Mac|Open|Deep|You|Linked|Git|Ph|Chat|Java|Power|Mid|Pay|Black|Fed|Wiki|Nvidia|Data|Tik|Face|Bit|Coin|Air|Drop|Post|Over|Tech)$")
def unglue(t):
    """'Tax and checkTax what ...' (a heading run into its text by the HTML) -> 'Tax and check. Tax what ...'. Leaves
    camel-case names (McKinsey, DeepMind, YouTube, ...) alone."""
    return re.sub(r"(?<=[a-z])(?=[A-Z][a-z])", lambda m: "" if GLUE_OK.search(t[:m.start()].split(" ")[-1]) else ". ", t)
def plan_section(sec):
    """A section -> [(gap before in seconds, text sent to the voice, text to compare the transcript with, block type,
    HTML position of the block or None for an utterance that continues a block)]. Only the first two go into the hash.
    The bake-off fix (voice-bakeoff/RESULTS.md): each heading, label, list item and sentence is its own utterance ending in a
    full stop; a heading glued to its text is split; a list of three or more is cued "First, Second, Third"; a short label
    ("What it is.", a definition list's term, "Capital income:") is its own utterance; pauses survive 2x."""
    blocks = []; label = None; lpos = None
    for bt, text, pos in sec["blocks"]:
        if bt == "dt" and label is None: label = text; lpos = pos; continue
        if label is not None:
            bt = "li" if blocks and blocks[-1][0] == "li" else "p"
            blocks.append((bt, text, lpos, label)); label = None; continue
        blocks.append((bt, text, pos, None))
    if label is not None: blocks.append(("p", label, lpos, None))
    # each list item's place in its run of items, and the run's length
    place = [None] * len(blocks); i = 0
    while i < len(blocks):
        j = i
        while j < len(blocks) and blocks[j][0] == "li": j += 1
        for k in range(i, j): place[k] = (k - i, j - i)
        i = max(j, i + 1)
    items = []; prev = None
    for (bt, text, pos, lab), pl in zip(blocks, place):
        t = unglue(text); units = []                     # (kind, text)
        glued = t.split(". ", 1)[0] + "." if t != text and bt == "h" else None
        cue = ""
        if bt == "li" and pl and pl[1] >= 3: cue = (ORDINAL[pl[0]] if pl[0] < len(ORDINAL) else "Next") + ", "
        def lead(x):                                     # "First, a tax on ..." but "First, Jakub Growiec ..." and "First, AI ..."
            if not cue: return x
            return cue + (x[0].lower() + x[1:] if re.match(r"^[A-Z][a-z]* [a-z(]", x) and not re.match(r"^(I|AI)\b", x) else x)
        if bt == "h":                                    # a heading of two sentences stays one heading; text glued onto it is a paragraph
            if glued:
                units += [("h", end_sentence(s)) for s in sentences(glued)]
                units += [("hp", end_sentence(s)) for s in sentences(end_sentence(t[len(glued):].strip()))]
            else: units += [("h", end_sentence(s)) for s in sentences(end_sentence(t))]
        else:
            if lab is not None:
                units.append(("label", end_sentence(lead(lab)))); body = t
            else:
                m = re.match(r"^([^.:;!?]{2,48}): (.+)$", t) if bt in ("li", "p") else None
                if m and len(m.group(1).split()) <= 6:
                    units.append(("label", end_sentence(lead(m.group(1))))); body = m.group(2)
                else: body = lead(t)
            body = body[:1].upper() + body[1:] if units else body
            for s in sentences(end_sentence(body)):     # "What it is. A yearly tax ...": each sentence is its own utterance anyway
                cs = chunks(end_sentence(s))                # a sentence over MAXCHUNK is split at a comma; only its last piece ends in a stop
                units += [(bt, c) for c in cs[:-1]] + [(bt, end_sentence(cs[-1]))]
        for k, (kind, u) in enumerate(units):
            if k > 0: gap = GAP["label"] if units[k - 1][0] == "label" else GAP["h_after"] if units[k - 1][0] == "h" and kind != "h" else GAP["sent"]
            elif prev is None: gap = GAP["lead"]
            elif bt == "h": gap = GAP["h_before"]
            elif prev == "h": gap = GAP["h_after"]
            elif bt == "note" or prev == "note": gap = GAP["note"]
            elif bt == "li" and prev == "li": gap = GAP["li"]
            elif bt == "li": gap = GAP["list_start"]
            elif prev == "li": gap = GAP["list_end"]
            else: gap = GAP["p"]
            items.append((gap, voiced(u), u, {"label": "label", "hp": "p"}.get(kind, bt), pos if k == 0 else None))
        prev = bt
    return items
def sec_hash(items):
    return hashlib.sha1(json.dumps([VERSION, VOICE, SPEED, RATE, BITRATE, LUFS, sorted(GAP.items()), [(it[0], it[1]) for it in items]], ensure_ascii=False).encode()).hexdigest()[:16]

# ------------------------------------------------------------------ 1b. long sections are heard in parts of two to four minutes
# A section over SPLIT_OVER seconds is cut at item boundaries into parts, preferring a sub-heading, then a paragraph end. Each
# part is its own file and cache entry (its hash is the hash of its own items, the first gap set to the lead). Where the whole
# section is already in the cache, the parts are cut out of it at the silences the build put between items, not spoken again.
SPLIT_OVER = 270.0           # seconds: longer than this is split
PART_AIM, PART_MAX, PART_MIN = 195.0, 285.0, 70.0
CPS = 15.0                   # characters per second the voice speaks, measured over the whole cache
CUT_COST = {"h": 0.0, "p": 1.0, "li": 2.5}
def est_seconds(items):
    return sum(it[0] for it in items) + sum(len(it[1]) for it in items) / CPS + GAP["tail"]
def split_ranges(items, D):
    """Item ranges [(a, b)] for the parts of a section that runs D seconds: the cheapest set of cuts where every part is at
    most PART_MAX long (by estimate, scaled to D), parts near PART_AIM cost least, and a cut before a heading costs nothing."""
    n = len(items)
    if D <= SPLIT_OVER or n < 2: return [(0, n)]
    e = [it[0] + len(it[1]) / CPS for it in items]; k = D / (sum(e) or 1); e = [x * k for x in e]
    at = [0.0]
    for x in e: at.append(at[-1] + x)
    cand = [i for i in range(1, n) if items[i][4] is not None and items[i][3] != "note" and items[i - 1][3] != "h"]
    pts = [0] + cand + [n]
    for hi in (min(PART_MAX, SPLIT_OVER), PART_MAX + 15, PART_MAX + 45):     # never one part: the whole is over SPLIT_OVER
        best = {0: (0.0, None)}
        for b in pts[1:]:
            for a in pts:
                if a >= b: break
                if a not in best: continue
                L = at[b] - at[a]
                if L > hi or (L < PART_MIN and b != n and a != 0) or (L < PART_MIN / 2): continue
                c = best[a][0] + ((L - PART_AIM) / 70.0) ** 2 + (CUT_COST.get(items[b][3], 1.5) if b < n else 0.0)
                if b not in best or c < best[b][0]: best[b] = (c, a)
        if n in best:
            out = []; b = n
            while b: a = best[b][1]; out.append((a, b)); b = a
            return out[::-1]
    return [(0, n)]
def heading_text(raw, pos, fallback):
    """The words of the heading at pos, for a part's title: without a <small> sub-line or a source tag."""
    off, tag = pos; m = re.compile(r"<%s\b[^>]*>(.*?)</%s>" % (tag, tag), re.S).match(raw, off)
    if not m: return fallback
    t = re.sub(r"<(small|sup|button|svg)\b.*?</\1>", " ", m.group(1), flags=re.S)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()
    return t or fallback
def expand(s, raw=None):
    """One section -> its parts (or itself). Duration from the cache when the whole section is there, else an estimate."""
    jp = os.path.join(CACHE, s["hash"] + ".json")
    D = json.load(open(jp))["duration"] if os.path.exists(jp) else est_seconds(s["items"])
    rng = split_ranges(s["items"], D)
    if len(rng) == 1: return [s]
    out = []
    for n, (a, b) in enumerate(rng, 1):
        its = list(s["items"][a:b]); first = its[0]
        if n > 1: its[0] = (GAP["lead"],) + tuple(first[1:])
        head = n > 1 and first[3] == "h"
        title = s["title"] if n == 1 else (heading_text(raw, first[4], first[2].rstrip(".")) if raw else first[2].rstrip(".")) if head else f"{s['title']}, part {n}"
        out.append({"kind": s["kind"] if n == 1 else "part", "pos": s["pos"] if n == 1 else first[4], "title": title, "collapsed": s["collapsed"],
                    "items": its, "hash": sec_hash(its), "parent": s["hash"], "parent_title": s["title"], "parent_items": s["items"],
                    "n": n, "parts": len(rng), "range": (a, b), "heading": head})
    return out

# ------------------------------------------------------------------ 2. the voice, the transcript check, the encoder
def tts(text, speed=SPEED):
    body = json.dumps({"model": "kokoro", "voice": VOICE, "speed": speed, "input": text}).encode()
    for attempt in range(8):
        try:
            return urllib.request.urlopen(urllib.request.Request(TTS_URL, data=body, headers={"Content-Type": "application/json"}), timeout=300).read()
        except Exception as e:
            wait = min(60, 5 * (attempt + 1)); print(f"  voice server busy or down ({e}); waiting {wait}s and retrying", flush=True); time.sleep(wait)
    raise SystemExit("build_audio: the Kokoro server at 127.0.0.1:8765 did not answer after eight tries. Nothing was started or stopped. Run again when it is up, or build with --no-synth.")
def stt(path):
    for attempt in range(4):
        try:
            out = subprocess.check_output(["curl", "-s", "-m", "300", STT_URL, "-F", "file=@" + path, "-F", "model=whisper-1"])
            return json.loads(out).get("text", "")
        except Exception as e:
            time.sleep(3 * (attempt + 1))
    return None
def pcm(mp3_bytes):
    """Decode to raw mono samples and trim the silence at both ends (a little is kept so soft consonants survive)."""
    f = "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.05,areverse"
    return subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-af", f, "-ar", str(RATE), "-ac", "1", "-f", "s16le", "pipe:1"], input=mp3_bytes, stdout=subprocess.PIPE, check=True).stdout
NUMWORD = set(ONES) | set(TENS[2:]) | {"hundred", "thousand", "million", "billion", "trillion", "point", "oh", "fold"}
def words(t):
    """Words for the transcript check. The speech-to-text server writes a number as digits one time and as words the next,
    so any run of number words or digits becomes one mark: the check is for dropped or garbled passages, not for digits."""
    t = t.lower().replace("%", " percent ").replace("$", " dollars ")
    t = re.sub(r"(?<=\d),(?=\d)", "", t); t = re.sub(r"(?<=\d)x\b", " times", t)
    t = re.sub(r"[^a-z0-9 ]", " ", t.replace("'", "")); out = []
    for w in t.split():
        if w in ("dollars", "dollar", "a", "an", "the", "and", "percent"): continue
        if w in NUMWORD or re.search(r"\d", w):
            if not out or out[-1] != "#": out.append("#")
        else: out.append(w)
    return out
def compare(script, heard):
    """Returns (ratio, worst run of script words with nothing heard for them, that passage)."""
    a, b = words(script), words(heard or "")
    if not a: return 1.0, 0, ""
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False); worst = 0; where = ""
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ("delete", "replace"):
            lost = (i2 - i1) - (j2 - j1)
            if lost > worst: worst = lost; where = " ".join(a[i1:i2])
    return sm.ratio(), worst, where
_DICT = None
def dictionary():
    global _DICT
    if _DICT is None:
        p = "/usr/share/dict/words"; _DICT = set(w.strip().lower() for w in open(p)) if os.path.exists(p) else set()
    return _DICT
DROPPABLE = {"dollars", "dollar", "a", "an", "the", "of", "and", "percent", "to"}
def toks(t):
    t = t.lower().replace("%", " percent ").replace("$", " dollars ").replace("'", "").replace("\u2019", "")
    t = re.sub(r"(?<=\d),(?=\d)", "", t)
    return [w.strip(".") for w in re.sub(r"[^a-z0-9. ]", " ", t).split() if w.strip(".")]
def suspects(script, heard):
    """Places where the transcript suggests a clipped or swallowed word: a word cut short ("treat" for "treaty"), two words
    run into one, a sound that is not a word, or words with nothing heard for them. Names and number formats are ignored."""
    a, b = toks(script), toks(heard or ""); names = set(toks(" ".join(re.findall(r"\b[A-Z][\w'\u00e9\u00f3-]+", script)))); D = dictionary(); out = []
    num = lambda w: bool(re.search(r"\d", w)) or w in NUMWORD
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op not in ("replace", "delete"): continue
        A, B = a[i1:i2], b[j1:j2]
        if all(num(w) or w in DROPPABLE for w in A) or all(w in names or w in DROPPABLE for w in A): continue
        if any(num(w) for w in A) and any(num(w) for w in B): continue
        if "".join(A) == "".join(B): continue
        kind = None
        if not B: kind = "nothing heard"
        elif len(A) >= 2 and len(B) == 1: kind = "run together"
        elif len(A) > len(B) + 1: kind = "words missing"
        elif len(A) == 1 and len(B) == 1:
            x, y = A[0], B[0]
            if x in names: continue
            if len(y) >= 2 and len(x) > len(y) and x.startswith(y): kind = "cut short"
            elif D and y not in D and y.rstrip("s") not in D and re.sub(r"(ed|ing|es)$", "", y) not in D and x not in names: kind = "not a word"
        if kind: out.append([i1, i2, " ".join(A), " ".join(B), kind])
    return out
def second_listen(path, script, first):
    """The transcriber mishears fast, clean synthetic speech now and then. Before a suspect counts, the same audio is
    slowed to four fifths and transcribed again; only what both listens trip on is kept."""
    s1 = suspects(script, first)
    if not s1: return first, []
    slow = path + ".slow.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af", "atempo=0.8", "-b:a", "96k", slow], check=True)
    second = stt(slow) or ""; os.remove(slow)
    s2 = suspects(script, second)
    keep = [s for s in s1 if any(s[0] < t[1] and t[0] < s[1] for t in s2)]
    return (second if len(s2) < len(s1) else first), keep
def chunk_ok(script, heard):
    r, lost, _ = compare(script, heard); n = len(words(script))
    if n <= 3: return bool(words(heard or ""))               # a word or two (a label, a name): it only has to be there
    return lost <= 2 and r >= (0.6 if n < 8 else 0.8)
def recheck():
    """Re-read every cached section's check with the current rules (no synthesis). Prints what is still flagged."""
    left = 0
    for f in sorted(os.listdir(CACHE)):
        if not re.fullmatch(r"[0-9a-f]{16}\.json", f): continue
        m = json.load(open(os.path.join(CACHE, f))); keep = []
        for q in m["flagged"]:
            r, lost, where = compare(q["script"], q["heard"]); q.update(ratio=round(r, 3), lost=lost, where=where)
            if q.get("suspects") or not chunk_ok(q["script"], q["heard"]): keep.append(q)
        r, lost, where = compare(m["script"], m["transcript"])
        m["flagged"] = keep; m["whole"] = {"ratio": round(r, 3), "lost": lost, "where": where}
        json.dump(m, open(os.path.join(CACHE, f), "w"), indent=1, ensure_ascii=False)
        if keep or lost > 4 or r < 0.9:
            left += 1; print(f"{m['hash']}  {m['title'][:60]!r}: whole-section match {r:.3f}, longest unheard run {lost} words" + (f" ({where[:80]!r})" if lost > 4 else ""))
            for q in keep: print(f"    chunk {q['ratio']} lost {q['lost']} suspects {q.get('suspects')}\n      script: {q['script'][:260]}\n      heard:  {q['heard'][:260]}")
    print(f"recheck: {left} section(s) need a look")
def speak_chunk(v, c, tmp):
    """Synthesize one chunk and check it by transcript. A chunk that fails is tried again, sentence by sentence and a
    touch slower; the best take is kept and the result recorded."""
    best = None; sv, sc = sentences(v), sentences(c); many = len(sv) > 1 and len(sv) == len(sc)
    plan = [(SPEED, False)] + ([(SPEED, True)] if many else []) + [(0.95, False), (1.06, False)] + ([(0.92, True)] if many else [(0.9, False)])
    for attempt, (speed, split) in enumerate(plan):
        parts = list(zip(sv, sc)) if split else [(v, c)]
        raw = b""; heard = []; sus = []
        for k, (part, script) in enumerate(parts):
            mp3 = tts(part, speed); open(tmp, "wb").write(mp3); h, s = second_listen(tmp, script, stt(tmp) or ""); heard.append(h); sus += s
            raw += (b"\0\0" * int(RATE * GAP["sent"]) if k else b"") + pcm(mp3)
        h = " ".join(heard); r, lost, where = compare(c, h); ok = chunk_ok(c, h) and not sus
        take = {"pcm": raw, "heard": h, "ratio": round(r, 3), "lost": lost, "where": where, "ok": ok, "tries": attempt + 1, "suspects": [s[2:] for s in sus]}
        if best is None or (take["ok"], -len(sus), -take["lost"], take["ratio"]) > (best["ok"], -len(best["suspects"]), -best["lost"], best["ratio"]): best = take
        if ok: break
    return best
def loudness(raw):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0", "-af", "loudnorm=print_format=json", "-f", "null", "-"], input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr.decode(errors="replace"))
    try: return float(json.loads(m.group(0))["input_i"])
    except Exception: return None
def synth_section(h, title, items):
    tmp = os.path.join(CACHE, f".tmp-{os.getpid()}-{h}.mp3"); raw = b""; qa = []; t0 = time.time()
    for gap, v, c in (it[:3] for it in items):
        take = speak_chunk(v, c, tmp)
        raw += b"\0\0" * int(RATE * gap) + take["pcm"]
        qa.append({"script": c, "heard": take["heard"], "ratio": take["ratio"], "lost": take["lost"], "where": take["where"], "ok": take["ok"], "tries": take["tries"], "suspects": take["suspects"]})
    raw += b"\0\0" * int(RATE * GAP["tail"])
    if os.path.exists(tmp): os.remove(tmp)
    li = loudness(raw); dur = len(raw) / 2 / RATE
    gain = 0.0 if li is None or li < -60 else max(-12.0, min(12.0, LUFS - li))
    if dur < 4: gain = max(-2.0, min(6.0, gain))             # a few words measure unreliably: stay near the voice's own level
    out = os.path.join(CACHE, h + ".mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=disabled",
                    "-c:a", "libmp3lame", "-b:a", BITRATE, "-ar", str(RATE), "-ac", "1", "-metadata", "title=" + title, "-metadata", "artist=" + CFG["site_name"], out + ".part.mp3"], input=raw, check=True)
    os.replace(out + ".part.mp3", out)
    meta = {"hash": h, "title": title, "duration": round(dur, 2), "bytes": os.path.getsize(out), "loudness_in": li, "gain_db": round(gain, 2),
            "chunks": len(items), "checked": "two listens", "flagged": [q for q in qa if not q["ok"]], "retried": sum(1 for q in qa if q["tries"] > 1),
            "transcript": " ".join(q["heard"] for q in qa), "script": " ".join(it[2] for it in items), "synth_seconds": round(time.time() - t0, 1)}
    json.dump(meta, open(os.path.join(CACHE, h + ".json"), "w"), indent=1, ensure_ascii=False)
    return meta

# ------------------------------------------------------------------ 2b. cutting a cached section into its parts, without the voice
SIL_FRAME, SIL_PEAK, SIL_MIN = 0.01, 100, 0.22      # 10 ms frames; a frame under -50 dBFS peak is silent; runs of 0.22 s or more
PRE_ROLL = 0.25                                      # silence left at the head of the next part; the rest of the gap ends the part before
def decode(mp3):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ar", str(RATE), "-ac", "1", "-f", "s16le", "pipe:1"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16)
def silences(x):
    """Silent runs as [(start, end)] in samples."""
    import numpy as np
    f = int(RATE * SIL_FRAME); n = len(x) // f
    peak = np.abs(x[:n * f].astype(np.int32)).reshape(n, f).max(axis=1); quiet = peak <= SIL_PEAK
    runs = []; i = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) * SIL_FRAME >= SIL_MIN or i == 0 or j == n: runs.append((i * f, len(x) if j == n else j * f))
            i = j
        else: i += 1
    return runs
def align(items, runs, total):
    """Which silent run is the gap before each item (1..n-1). The gaps are known (the build put them there); the speech between
    them should take about its share of characters. A dynamic programme picks the in-order assignment that fits best."""
    import math
    n = len(items)
    if not runs or runs[0][0] > RATE * 0.05 or runs[-1][1] < total - RATE * 0.05: return None
    s0, sN = runs[0][1], runs[-1][0]                   # speech starts after the lead, ends before the tail
    mids = runs[1:-1]; speech = (sN - s0) / RATE - sum(it[0] for it in items[1:])
    chars = [len(it[1]) for it in items]; r = speech / sum(chars)
    exp = [c * r for c in chars]; t_exp = [s0 / RATE]
    for b in range(1, n): t_exp.append(t_exp[-1] + exp[b - 1] + items[b][0])
    INF = float("inf")
    def item_cost(d, e):
        if d <= 0.05: return INF
        return math.log(d / e) ** 2 * (0.4 if e < 2.0 else 1.0)       # a few words vary most
    prev = {-1: (0.0, None)}; back = []
    for b in range(1, n):
        g = items[b][0]; cur = {}; win = max(40.0, 0.08 * t_exp[b])
        for m, (a, z) in enumerate(mids):
            L = (z - a) / RATE
            if L < g - 0.07 or abs(a / RATE - t_exp[b]) > win: continue
            sil = ((L - (g + 0.08)) / 0.2) ** 2 * 0.15
            bestc = INF; bestp = None
            for pm, (pc, _) in prev.items():
                if pm >= m: continue
                st = s0 if pm < 0 else mids[pm][1]
                c = pc + item_cost((a - st) / RATE, exp[b - 1]) + sil
                if c < bestc: bestc, bestp = c, pm
            if bestp is not None or (bestc < INF): cur[m] = (bestc, bestp)
        if not cur: return None
        back.append(cur); prev = cur
    bestc = INF; bm = None
    for m, (pc, _) in prev.items():
        st = s0 if m < 0 else mids[m][1]; c = pc + item_cost((sN - st) / RATE, exp[n - 1])
        if c < bestc: bestc, bm = c, m
    if bm is None: return None
    out = [None] * n; m = bm
    for b in range(n - 1, 0, -1): out[b] = mids[m]; m = back[b - 1][m][1]
    return out
def edge_words(text, n=5, tail=False):
    w = [x for x in words(text) if x != "#"]
    return w[-n:] if tail else w[:n]
def edge_ok(expect, heard, tail=False):
    """The first (or last) words heard are the first (or last) words of the script: no word lost or carried over the cut. A name
    the transcriber spells its own way may miss; a cut a whole item off would miss them all."""
    h = [x for x in words(heard or "") if x != "#"]; h = h[-(len(expect) + 3):] if tail else h[:len(expect) + 3]
    if not expect: return True
    sm = difflib.SequenceMatcher(None, expect, h, autojunk=False); hit = sum(b.size for b in sm.get_matching_blocks())
    endpoint = (expect[-1] in h[-2:] or expect[-2:-1] and expect[-2] in h[-3:]) if tail else (expect[0] in h[:2] or expect[1:2] and expect[1] in h[:3])
    return hit >= max(1, len(expect) - 2) and bool(endpoint)
def encode_part(pcm_bytes, out, title):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0",
                    "-c:a", "libmp3lame", "-b:a", BITRATE, "-ar", str(RATE), "-ac", "1", "-metadata", "title=" + title, "-metadata", "artist=" + CFG["site_name"], out], input=pcm_bytes, check=True)
def slice_parent(parent_hash, parts, want):
    """Cut the cached whole-section file `parent_hash` into `parts` (all parts of that section, in order) and write the ones whose
    hash is in `want`. Every cut is confirmed by transcript (end of the part before, start of the part after). Returns
    ({hash: meta} written, [hashes that could not be cut cleanly])."""
    src = os.path.join(CACHE, parent_hash + ".mp3"); pm = json.load(open(os.path.join(CACHE, parent_hash + ".json")))
    items = parts[0]["parent_items"]; x = decode(src); runs = silences(x); gaps = align(items, runs, len(x))
    if gaps is None: return {}, [p["hash"] for p in parts if p["hash"] in want]
    cuts = [0]
    for p in parts[1:]:
        a, z = gaps[p["range"][0]]; cuts.append(max(a + int(RATE * 0.05), z - int(RATE * PRE_ROLL)))
    cuts.append(len(x))
    tmp = os.path.join(CACHE, f".tmp-slice-{os.getpid()}-{parent_hash}"); edge = {}
    def listen(seg, name):         # a short MP3 sometimes comes back as nothing from the transcriber; 16 kHz WAV does not
        f = tmp + name + ".wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0", "-ar", "16000", f], input=seg.tobytes(), check=True)
        t = ""
        for _ in range(3):
            t = stt(f) or ""
            if t.strip(): break
        os.remove(f); return t
    for k in range(len(parts)):
        seg = x[cuts[k]:cuts[k + 1]]; p = parts[k]; e = {}
        if k > 0:
            want_w = edge_words(" ".join(it[2] for it in p["items"][:3])); e["head_heard"] = listen(seg[:RATE * 8], "h")
            e["head_expect"] = " ".join(want_w); e["head_ok"] = edge_ok(want_w, e["head_heard"])
        if k < len(parts) - 1:
            want_w = edge_words(" ".join(it[2] for it in p["items"][-3:]), tail=True); e["tail_heard"] = listen(seg[-RATE * 8:], "t")
            e["tail_expect"] = " ".join(want_w); e["tail_ok"] = edge_ok(want_w, e["tail_heard"], tail=True)
        edge[k] = e
    done, bad = {}, []
    for k, p in enumerate(parts):
        if p["hash"] not in want: continue
        ok = all(edge[j].get(f, True) for j, f in ((k, "head_ok"), (k, "tail_ok")))
        if not ok: bad.append(p["hash"]); continue
        seg = x[cuts[k]:cuts[k + 1]]; out = os.path.join(CACHE, p["hash"] + ".mp3")
        encode_part(seg.tobytes(), out + ".part.mp3", p["title"]); os.replace(out + ".part.mp3", out)
        heard = stt(out) or listen(seg, "w"); script = " ".join(it[2] for it in p["items"]); r, lost, where = compare(script, heard)
        mine = set(it[2] for it in p["items"])
        meta = {"hash": p["hash"], "title": p["title"], "duration": round(len(seg) / RATE, 2), "bytes": os.path.getsize(out),
                "loudness_in": pm.get("loudness_in"), "gain_db": pm.get("gain_db"), "chunks": len(p["items"]), "checked": "two listens",
                "flagged": [q for q in pm.get("flagged", []) if q.get("script") in mine], "retried": 0, "transcript": heard, "script": script,
                "sliced_from": parent_hash, "cut_seconds": [round(cuts[k] / RATE, 3), round(cuts[k + 1] / RATE, 3)], "edges": edge[k],
                "whole": {"ratio": round(r, 3), "lost": lost, "where": where}}
        json.dump(meta, open(os.path.join(CACHE, p["hash"] + ".json"), "w"), indent=1, ensure_ascii=False); done[p["hash"]] = meta
    return done, bad

# ------------------------------------------------------------------ 3. pages
PLACE = "<!--AUDIO-->"
NO_AUDIO = {"technical.html"}   # pages with no player and not in "Play everything" (see page_order)
def page_order():
    man = json.load(open(os.path.join(BUILD, "manifest.json")))
    data = json.load(open(os.path.join(HERE, "content", "site-data.json")))
    plans = [p["page"][:-3] + ".html" for p in data["plans"]]
    # Reading order, which is also the order "Play everything" reads the site in: home, how we tested,
    # each plan in the order the home page first links to it, what we got wrong, for experts, feedback, and the changelog
    # last (the history is kept apart from the current read, so it is heard after everything else).
    # The technical write-up is left out on purpose: it is long and technical (equations, parameter tables) and is not read aloud.
    seen = []
    for h in re.findall(r'href="(plans/[^"#]+\.html)"', open(os.path.join(BUILD, "index.html")).read()):
        if h in plans and h not in seen: seen.append(h)
    plans = seen + [p for p in plans if p not in seen]
    order = ["index.html", "how-we-tested.html"] + plans + ["what-we-got-wrong.html", "for-experts.html", "feedback.html", "changelog.html"]
    missing = [p for p in man["pages"] if p not in order and p not in NO_AUDIO]
    return [p for p in order if p in man["pages"]] + sorted(missing)
def rel_link(frm, to):
    return os.path.relpath(to, os.path.dirname(frm) or ".").replace(os.sep, "/")
def read_page(rel):
    raw = open(os.path.join(BUILD, rel)).read()
    raw = re.sub(r'<div class="au" data-audio-ui>.*?</noscript></div>', PLACE, raw, flags=re.S)       # wired by an earlier run: start again from the bare page
    raw = re.sub(r' data-au="\d+"', "", raw)
    s = Script(raw); out = []
    for sec in s.secs:
        items = plan_section(sec)
        if not items: continue
        title = sec["title"] or sec["blocks"][0][1].rstrip(".")
        out.append({"kind": sec["kind"], "pos": sec["pos"], "title": title, "collapsed": sec["collapsed"], "items": items, "hash": sec_hash(items)})
    m = re.search(r"<h1[^>]*>(.*?)</h1>", raw, re.S)
    return raw, out, html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else rel
def short_titles():
    """A short name for each page, for the player bar and the list of everything."""
    data = json.load(open(os.path.join(HERE, "content", "site-data.json")))
    out = {"index.html": "The review"}
    for p in data["plans"]:
        n = p.get("short_name") or p["name"]; out[p["page"][:-3] + ".html"] = n[:1].upper() + n[1:]
    return out
def hours_words(sec):
    m = int(round(sec / 60)); h, m = divmod(m, 60)
    return " ".join(x for x in ((f"{h} hour" + ("" if h == 1 else "s")) if h else "", (f"{m} minute" + ("" if m == 1 else "s")) if m else "") if x)
def entry(s, metas):
    """One item of the player's list. A part of a long section also carries g (the index of the section's first part on its
    page) and n (its part number), so the player can show the parts under their section."""
    e = {"t": s["title"], "f": s["hash"] + ".mp3", "d": metas[s["hash"]]["duration"], "k": s["kind"]}
    if s.get("n"): e["g"] = s["g"]; e["n"] = s["n"]
    if s.get("heading"): e["h"] = 1                        # the part starts at a sub-heading: it gets "Listen from here"
    return e
def player_html(rel, secs, metas, title, nxt, short=None, all_total=0):
    """The page's player: a start button (shown by the script), the data, and plain download links for readers without JavaScript."""
    up = "../" * rel.count("/"); base = up + "audio/"
    data = {"page": rel, "title": title, "short": short or title, "site": CFG["site_name"], "base": base, "root": up, "total": round(sum(metas[s["hash"]]["duration"] for s in secs), 2),
            "sections": [entry(s, metas) for s in secs]}
    if nxt: data["next"] = {"href": rel_link(rel, nxt[0]) + "#listen", "title": nxt[1]}
    links = "".join(f'<li><a href="{base}{s["hash"]}.mp3">{html.escape(s["title"])}</a></li>' for s in secs)
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<div class="au" data-audio-ui><button type="button" class="au-start" hidden data-js-only><span class="au-ic" aria-hidden="true"></span><span class="au-l">Listen to this page</span><span class="au-m"></span></button>'
            + (f'<button type="button" class="au-all" hidden><span class="au-ic" aria-hidden="true"></span><span class="au-l">Play everything</span><span class="au-m"></span></button>' if rel == "index.html" and all_total else "") +
            f'<button type="button" class="au-over" hidden>Start over</button>'
            + (f'<p class="au-note" hidden>Or listen to the whole site straight through, one page after another with no tapping in between: {hours_words(all_total)} at normal speed, about {hours_words(all_total / 2)} at double speed.</p>' if rel == "index.html" and all_total else "") +
            f'<script type="application/json" id="au-data">{blob}</script>'
            f'<noscript><details class="au-dl"><summary>Listen to this page: audio files, section by section</summary><ol>{links}</ol></details></noscript></div>'), data
def audio_off():
    """The no-audio build: every page loses the player's place, any player already wired in, the section anchors and the audio
    scripts; build/audio is not written (and removed if an earlier run left it)."""
    n = 0
    for d, _, fs in os.walk(BUILD):
        for f in fs:
            if not f.endswith(".html"): continue
            q = os.path.join(d, f); raw = open(q).read()
            new = re.sub(r'<div class="au" data-audio-ui>.*?</noscript></div>', "", raw, flags=re.S).replace(PLACE, "")
            new = re.sub(r' data-au="\d+"', "", new)
            new = re.sub(r'<script src="(?:\.\./)*(?:assets/audio|audio/everything)\.js(?:\?v=[0-9a-f]+)?" defer></script>', "", new)
            if new != raw: open(q, "w").write(new); n += 1
    if os.path.isdir(os.path.join(BUILD, "audio")): shutil.rmtree(os.path.join(BUILD, "audio"))
    if os.path.exists(os.path.join(BUILD, "assets", "audio.js")): os.remove(os.path.join(BUILD, "assets", "audio.js"))
    print(f"audio: off ({n} pages stripped of the player)")

# ------------------------------------------------------------------ 4. machine safety: free memory is read before every section
PROGRESS = os.path.join(HERE, "review", "REVOICE-PROGRESS.md")
def progress(line):
    os.makedirs(os.path.dirname(PROGRESS), exist_ok=True)
    with open(PROGRESS, "a") as f: f.write(f"- {time.strftime('%Y-%m-%d %H:%M:%S')} {line}\n")
def free_memory():
    """macOS `memory_pressure`: "System-wide memory free percentage: N%". None if it cannot be read."""
    try:
        out = subprocess.run(["memory_pressure"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60).stdout.decode()
        return int(re.search(r"free percentage:\s*(\d+)%", out).group(1))
    except Exception: return None
def memory_guard(k, n, title, elapsed):
    """Under MEM_PAUSE percent free: wait a minute and look again. Under MEM_STOP percent for MEM_STOP_AFTER seconds in a row:
    record where the run stopped and exit (code 3). Everything already made is in the cache, so a rerun picks up here."""
    low_since = None
    while True:
        free = free_memory()
        if free is None: progress("could not read free memory (memory_pressure); going on"); return 100
        if k % 20 == 0: progress(f"free memory {free}% before section {k + 1} of {n} ({elapsed:.0f}s in)")
        if free >= MEM_PAUSE: return free
        if free < MEM_STOP:
            low_since = low_since or time.time()
            if time.time() - low_since >= MEM_STOP_AFTER:
                progress(f"STOPPED: free memory under {MEM_STOP}% for {MEM_STOP_AFTER}s (now {free}%) before section {k + 1} of {n}, "
                         f"{title!r}. {k} section(s) were made this run and are in the cache; run the same command again to resume.")
                print(f"build_audio: stopped, free memory {free}% (see {PROGRESS})", flush=True); sys.exit(3)
        else: low_since = None
        progress(f"free memory {free}% (under {MEM_PAUSE}%): pausing 60s before section {k + 1} of {n}")
        print(f"  free memory {free}%: pausing 60s", flush=True); time.sleep(60)

def main():
    if "--off" in ARGS: return audio_off()
    os.makedirs(CACHE, exist_ok=True)
    if "--recheck" in ARGS: return recheck()
    order = page_order(); pages = {}
    for rel in order:
        raw, secs, title = read_page(rel); parts = []
        for s in secs: parts += expand(s, raw)
        for i, s in enumerate(parts):
            if s.get("n"): s["g"] = i - s["n"] + 1           # the index, in this page's list, of the part that starts the section
        pages[rel] = (raw, parts, title)
    if "--relisten" in ARGS:
        todo = {}
        for rel, (_, secs, _) in pages.items():
            for s in secs:
                jp = os.path.join(CACHE, s["hash"] + ".json")
                if os.path.exists(jp): todo[s["hash"]] = jp
        drop = 0
        for n, (h, jp) in enumerate(sorted(todo.items())):
            m = json.load(open(jp))
            if m.get("checked") == "two listens": continue
            first = suspects(m["script"], m["transcript"])
            if first:
                _, keep = second_listen(os.path.join(CACHE, h + ".mp3"), m["script"], m["transcript"])
            else: keep = []
            if keep:
                drop += 1; print(f"  re-make {h} {m['title'][:50]!r}: {[k[2:] for k in keep][:6]}", flush=True)
                os.remove(jp); os.remove(os.path.join(CACHE, h + ".mp3"))
            else:
                m["checked"] = "two listens"; json.dump(m, open(jp, "w"), indent=1, ensure_ascii=False)
        print(f"relisten: {len(todo)} sections; {drop} will be synthesized again with the finer check"); return
    if "--scripts" in ARGS:
        d = os.path.join(CACHE, "scripts"); os.makedirs(d, exist_ok=True)
        tot = 0
        for rel, (_, secs, title) in pages.items():
            with open(os.path.join(d, rel.replace("/", "__")[:-5] + ".txt"), "w") as f:
                for s in secs:
                    f.write(f"\n=== [{s['kind']}{' collapsed' if s['collapsed'] else ''}] {s['title']}  ({s['hash']})\n")
                    for it in s["items"]: f.write(f"  ({it[0]}) {it[1]}\n")
            n = sum(len(it[1]) for s in secs for it in s["items"]); tot += n
            print(f"{rel}: {len(secs)} sections, {n} characters")
        print("total characters", tot, "| scripts in", d); return
    # what the cache lacks: a part of a long section whose whole is cached is cut out of it; anything else is synthesized
    # (each distinct section once, however many pages carry it)
    have = lambda h: os.path.exists(os.path.join(CACHE, h + ".mp3")) and os.path.exists(os.path.join(CACHE, h + ".json"))
    need = {}; cut = {}
    for rel, (_, secs, _) in pages.items():
        for s in secs:
            if have(s["hash"]): continue
            if s.get("parent") and have(s["parent"]): cut.setdefault(s["parent"], [p for p in secs if p.get("parent") == s["parent"]])
            else: need.setdefault(s["hash"], s)
    sliced = 0
    if (need or cut) and "--no-synth" not in ARGS and not _stt_up():
        raise SystemExit(f"build_audio: no speech-to-text server answers at {STT_URL}, so no clip could be checked. Nothing was synthesized. Start one, or set PLANS_STT_URL.")
    if cut:
        print(f"audio: cutting {sum(1 for ps in cut.values() for p in ps if not have(p['hash']))} part(s) out of {len(cut)} cached long section(s)", flush=True)
        for ph, ps in cut.items():
            want = {p["hash"] for p in ps if not have(p["hash"])}
            done, bad = slice_parent(ph, ps, want); sliced += len(done)
            for p in ps:
                if p["hash"] in done: m = done[p["hash"]]; print(f"  cut  {m['duration']:7.1f}s  {p['title'][:60]}  (heard {m['whole']['ratio']:.2f} of the script)", flush=True)
                elif p["hash"] in bad: print(f"  could not confirm a clean cut for {p['title'][:60]!r}; it will be synthesized", flush=True); need.setdefault(p["hash"], p)
    if need and "--no-synth" in ARGS:
        raise SystemExit(f"build_audio: {len(need)} section(s) are not in site/audio-cache and --no-synth was given. Run `make audio`.")
    if need:
        print(f"audio: {len(need)} section(s) to synthesize ({sum(len(it[1]) for s in need.values() for it in s['items'])} characters); the rest come from the cache", flush=True)
        t0 = time.time(); done = [0]; low = [100]
        def work(s):
            m = synth_section(s["hash"], s["title"], s["items"]); done[0] += 1
            print(f"  [{done[0]}/{len(need)}] {m['duration']:7.1f}s  {s['title'][:60]}" + (f"   FLAGGED x{len(m['flagged'])}" if m["flagged"] else ""), flush=True)
        if AUDIO_WORKERS > 1:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(AUDIO_WORKERS) as ex: list(ex.map(work, need.values()))
        else:                                              # the default: one section at a time, memory checked before each
            for k, s in enumerate(need.values()):
                free = memory_guard(k, len(need), s["title"], time.time() - t0); low[0] = min(low[0], free)
                if k % 20 == 0: print(f"  free memory {free}% before section {k + 1} of {len(need)} (lowest so far {low[0]}%)", flush=True)
                work(s)
            progress(f"finished: {len(need)} section(s) synthesized in {time.time() - t0:.0f}s; lowest free memory {low[0]}%")
        print(f"audio: synthesized in {time.time() - t0:.0f}s", flush=True)
    metas = {}
    for rel, (_, secs, _) in pages.items():
        for s in secs: metas[s["hash"]] = json.load(open(os.path.join(CACHE, s["hash"] + ".json")))
    # wire the pages
    out_audio = os.path.join(BUILD, "audio")
    if os.path.isdir(out_audio): shutil.rmtree(out_audio)
    os.makedirs(out_audio); report = []; used = set()
    shorts = short_titles(); all_total = round(sum(metas[s["hash"]]["duration"] for rel in order for s in pages[rel][1]), 2)
    everything = {"site": CFG["site_name"], "total": all_total, "pages": [
        {"page": rel, "title": pages[rel][2], "short": shorts.get(rel, pages[rel][2]), "total": round(sum(metas[s["hash"]]["duration"] for s in pages[rel][1]), 2),
         "sections": [entry(s, metas) for s in pages[rel][1]]} for rel in order]}
    for k, rel in enumerate(order):
        raw, secs, title = pages[rel]
        nxt = (order[k + 1], pages[order[k + 1]][2]) if k + 1 < len(order) else None
        if PLACE not in raw: raise SystemExit(f"build_audio: {rel} has no place for the player ({PLACE}); was it built by this build_site.py?")
        block, data = player_html(rel, secs, metas, title, nxt, shorts.get(rel), all_total)
        edits = [(raw.index(PLACE), len(PLACE), block)]
        for i, s in enumerate(secs):
            off, tag = s["pos"]
            if raw[off:off + 1 + len(tag)].lower() != "<" + tag: raise SystemExit(f"build_audio: lost track of the heading for section {s['title']!r} in {rel}")
            if any(e[0] == off + 1 + len(tag) for e in edits): raise SystemExit(f"build_audio: two audio sections start at the same place in {rel} ({s['title']!r})")
            edits.append((off + 1 + len(tag), 0, f' data-au="{i}"'))
        for off, ln, text in sorted(edits, reverse=True): raw = raw[:off] + text + raw[off + ln:]
        # the site-wide playlist, loaded (deferred, cached once for every page) just before the player script, so "Play everything"
        # never has to fetch anything between the reader's tap and the first sound
        up = "../" * rel.count("/"); tag = f'<script src="{up}assets/audio.js" defer></script>'
        raw = raw.replace(f'<script src="{up}audio/everything.js" defer></script>', "")
        if tag not in raw: raise SystemExit(f"build_audio: {rel} does not load assets/audio.js")
        raw = raw.replace(tag, f'<script src="{up}audio/everything.js" defer></script>' + tag)
        open(os.path.join(BUILD, rel), "w").write(raw)
        mpath = os.path.join(out_audio, rel[:-5] + ".json"); os.makedirs(os.path.dirname(mpath), exist_ok=True)
        json.dump({"page": rel, "title": title, "total_seconds": data["total"],
                   "sections": [dict({"id": i, "title": s["title"], "file": s["hash"] + ".mp3", "duration": metas[s["hash"]]["duration"], "kind": s["kind"], "collapsed": s["collapsed"]},
                                     **({"part": s["n"], "of": s["parts"], "section_id": s["g"], "section_title": s["parent_title"]} if s.get("n") else {})) for i, s in enumerate(secs)]},
                  open(mpath, "w"), indent=1, ensure_ascii=False)
        size = 0
        for s in secs:
            src = os.path.join(CACHE, s["hash"] + ".mp3"); size += os.path.getsize(src)
            if s["hash"] not in used: shutil.copy(src, os.path.join(out_audio, s["hash"] + ".mp3")); used.add(s["hash"])
        report.append((rel, len(secs), data["total"], size, sum(len(metas[s["hash"]]["flagged"]) for s in secs)))
    blob = json.dumps(everything, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(out_audio, "everything.js"), "w").write("window.__auAll=" + blob + ";\n")
    json.dump(everything, open(os.path.join(out_audio, "everything.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    tot_s = sum(r[2] for r in report); tot_b = sum(os.path.getsize(os.path.join(out_audio, h + ".mp3")) for h in used)
    json.dump({"pages": [{"page": r[0], "sections": r[1], "seconds": r[2], "bytes": r[3], "flagged_chunks": r[4]} for r in report], "total_seconds": round(tot_s, 1), "total_bytes": tot_b, "files": len(used)},
              open(os.path.join(CACHE, "report.json"), "w"), indent=1)
    if "--report" in ARGS:
        for rel, n, secs_, size, fl in report: print(f"  {rel:32s} {n:3d} sections  {secs_/60:6.1f} min  {size/1e6:6.2f} MB" + (f"  flagged chunks: {fl}" if fl else ""))
    build_total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(BUILD) for f in fs)
    nparts = sum(1 for rel in order for s in pages[rel][1] if s.get("n")); longest = max(metas[h]["duration"] for h in used)
    print(f"audio: {len(order)} pages, {len(used)} section files, {tot_s/3600:.2f} hours, {tot_b/1e6:.1f} MB | build/ is now {build_total/1e6:.1f} MB")
    print(f"audio: {sum(1 for rel in order for s in pages[rel][1] if s.get('n') == 1)} long sections heard in {nparts} parts"
          f" ({sum(1 for rel in order for s in pages[rel][1] if s.get('n') and metas[s['hash']].get('sliced_from'))} cut from the whole section, the rest synthesized);"
          f" this run cut {sliced} and synthesized {len(need)}; longest file {longest/60:.1f} min")

if __name__ == "__main__":
    main()
