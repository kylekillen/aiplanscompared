#!/usr/bin/env python3
"""Static site generator for the plans review.

Reads   site/content/*.md, site/content/plans/*.md, site/content/site-data.json, site/site.config.json,
        site/static/site.css, site/static/site.js, paper/figures/*.png, paper/TECHNICAL.md (the technical write-up page)
No download is built: the public code repository (code_url in site.config.json) replaces the old code-and-data zip.
Writes  site/build/  (plain HTML, CSS and JS; relative links only; opens from any folder or host)

Rules it keeps:
  * No number is typed here. Every figure on a page comes from a [[displayed||key||TAG]] marker in the content,
    or from a number object in site-data.json formatted with the content generator's own rule, and is written out
    as <span class="fig" data-key=... data-tag=...>, so verify_site_data.py can check the built HTML. The one exception is the
    technical write-up (technical.html), which states parameters and equations with free digits; its markers are rendered the same way.
  * Copy is taken from the content files. Interface labels written here contain no figures and no claims.
Stdlib only.  Usage: python3 site/build_site.py   then   python3 site/verify_site_data.py
"""
import html, json, math, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wording

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
CONTENT = os.path.join(HERE, "content")
PAPER = os.path.join(ROOT, "paper")
TECHNICAL_MD = os.path.join(PAPER, "TECHNICAL.md")
OUT = os.path.join(HERE, "build")
CFG = json.load(open(os.path.join(HERE, "site.config.json")))
DATA = json.load(open(os.path.join(CONTENT, "site-data.json")))
RESJ = json.load(open(os.path.join(PAPER, "results.json")))     # the switcher's "feels like" figures
META = DATA["meta"]
_CL = json.load(open(os.path.join(HERE, "changelog.json")))["entries"][0]
_MONTHS = "January February March April May June July August September October November December".split()
RELEASE = {"version": _CL["version"], "date": _CL["date"], "long_date": f'{_MONTHS[int(_CL["date"][5:7]) - 1]} {int(_CL["date"][8:10])}, {_CL["date"][:4]}'}
PLANS = DATA["plans"]
BY = {p["id"]: p for p in PLANS}
NAMES = DATA["names"]                      # the one naming table: full name, short form and title for every plan
PACES = ["little_happens", "fast", "very_fast", "explosive", "slow_adoption"]      # slow_adoption added in round seven
SHORT_WORLD = {"little_happens": "Little happens", "fast": "Fast", "very_fast": "Very fast", "explosive": "Explosive", "slow_adoption": json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "site.config.json")))["slow_adoption_world"]["short"]}
CLASSES = list(META["classes"].keys())
FAM = CFG["families"]                       # family id -> {label, what, plans}; one color and one glyph each, used everywhere
FAM_OF = {pid: fid for fid, f in FAM.items() for pid in f["plans"]}
for _p in PLANS:
    if _p["id"] not in FAM_OF: raise SystemExit(f"site.config.json: plan {_p['id']} has no family")
esc = lambda s: html.escape(str(s), quote=True)

# ------------------------------------------------------------------ number formatting (same rule as build_content.py)
def _mult(v):
    v = float(f"{v:.2g}")
    if v >= 10: return f"{int(round(v)):,}"
    if v >= 1: return f"{v:.1f}"
    if v >= 0.1: return f"{v:.2f}"
    if v >= 0.01: return f"{v:.3f}"
    if v >= 0.001: return f"{v:.4f}"
    if v <= 0: return "0"
    import math as _m
    return f"{v:.{1 - int(_m.floor(_m.log10(v)))}f}"
def fmt(v, f="x"):
    if v is None: return "none"
    if f == "x": return _mult(v)
    if f == "pct": return f"{100*v:.1f}%" if abs(100 * v) < 10 else f"{100*v:.0f}%"
    raise ValueError(f)
def fig(disp, key, tag):
    return f'<span class="fig" data-key="{esc(key)}" data-tag="{tag}" title="{tag}. results.json: {esc(key)}">{esc(disp)}</span>'
def figo(o, f="x"): return fig(fmt(o["value"], f), o["key"], o["tag"])

# ------------------------------------------------------------------ a small markdown renderer
MARK = re.compile(r"\[\[([^\[\]|]*)\|\|([^\[\]]*?)\|\|(READ|DERIVED|ASSUMED)\]\]")
FIGS = []
def stash_markers(text):
    def rep(m):
        FIGS.append(fig(m.group(1), m.group(2), m.group(3))); return f"\x01{len(FIGS)-1}\x01"
    return MARK.sub(rep, text)
def fix_url(u):
    if re.match(r"^(https?:|mailto:|#)", u): return u
    path, sep, frag = u.partition("#")
    if path.endswith(".md"):
        path = path[:-3] + ".html"
        d, b = os.path.split(path)
        if b == "home.html": path = os.path.join(d, "index.html") if d else "index.html"
    return path + sep + frag
def inline(text):
    st = []
    def keep(s): st.append(s); return f"\x00{len(st)-1}\x00"
    text = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{esc(m.group(1))}</code>"), text)
    def link(m):
        u = fix_url(m.group(2)); ext = ' rel="noopener"' if u.startswith("http") else ""
        return keep(f'<a href="{esc(u)}"{ext}>{inline(m.group(1))}</a>')
    text = re.sub(r"\[([^\]\[]+)\]\(([^)\s]+)\)", link, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\*\w])\*(?!\s)([^*]+?)(?<!\s)\*(?![\*\w])", r"<em>\1</em>", text)
    for _ in range(4):
        text = re.sub(r"\x00(\d+)\x00", lambda m: st[int(m.group(1))], text)
    return re.sub(r"\x01(\d+)\x01", lambda m: FIGS[int(m.group(1))], text)

BLOCK_START = re.compile(r"^(#{1,6}\s|```|>|\s*[-*]\s+|\s*\d+[.)]\s+|\s*\|)")
def blocks(md):
    lines = md.split("\n"); i = 0; out = []
    while i < len(lines):
        l = lines[i]
        if not l.strip(): i += 1; continue
        if l.startswith("```"):
            j = i + 1; buf = []
            while j < len(lines) and not lines[j].startswith("```"): buf.append(lines[j]); j += 1
            out.append({"t": "code", "text": "\n".join(buf)}); i = j + 1; continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", l)
        if m: out.append({"t": "h", "n": len(m.group(1)), "text": m.group(2)}); i += 1; continue
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", l): out.append({"t": "hr"}); i += 1; continue
        if l.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                r = lines[i].strip().strip("|"); rows.append([c.strip() for c in re.split(r"(?<!\\)\|", r)]); i += 1
            head = rows[0]; body = [r for r in rows[1:] if not all(re.fullmatch(r"[\s:\-]*", c) for c in r)]
            out.append({"t": "table", "head": head, "rows": body}); continue
        if l.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"): buf.append(re.sub(r"^>\s?", "", lines[i])); i += 1
            out.append({"t": "quote", "text": " ".join(buf)}); continue
        mb = re.match(r"^\s*([-*]|\d+[.)])\s+", l)
        if mb:
            kind = "ol" if mb.group(1)[0].isdigit() else "ul"; pat = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+(.*)$"); items = []
            while i < len(lines):
                if not lines[i].strip():
                    if i + 1 < len(lines) and pat.match(lines[i + 1]): i += 1; continue
                    break
                mm = pat.match(lines[i])
                if mm: items.append(mm.group(1))
                elif lines[i].startswith(" ") and items: items[-1] += " " + lines[i].strip()
                else: break
                i += 1
            out.append({"t": kind, "items": items}); continue
        buf = [l]; i += 1
        while i < len(lines) and lines[i].strip() and not BLOCK_START.match(lines[i]): buf.append(lines[i]); i += 1
        out.append({"t": "p", "text": " ".join(buf)})
    return out

def slug(s):
    s = re.sub(r"\x01\d+\x01", "", s)
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"[`*\[\]()]", "", s).lower()).strip("-") or "s"
def table_html(b, cls=""):
    h = "".join(f'<th scope="col">{inline(c)}</th>' for c in b["head"])
    plain = [esc(re.sub(r"\x01\d+\x01|[*`]", "", c)) for c in b["head"]]   # column names as plain text: on a phone each cell carries its own label
    rows = "".join("<tr>" + "".join((f'<th scope="row">{inline(c)}</th>' if k == 0 else f'<td data-label="{plain[k] if k < len(plain) else ""}">{inline(c)}</td>') for k, c in enumerate(r)) + "</tr>" for r in b["rows"])
    label = esc(re.sub(r"\x01\d+\x01|[*`]", "", " / ".join(b["head"]))[:90])
    return f'<div class="tbl{(" " + cls) if cls else ""}" role="region" aria-label="Table: {label}" tabindex="0"><table><thead><tr>{h}</tr></thead><tbody>{rows}</tbody></table></div>'
def block_html(b, ids=None, shift=0):
    t = b["t"]
    if t == "p": return f"<p>{inline(b['text'])}</p>"
    if t == "h":
        n = min(6, b["n"] + shift); i = slug(b["text"])
        if ids is not None:
            base = i; k = 2
            while i in ids: i = f"{base}-{k}"; k += 1
            ids.add(i)
        b["id"] = i
        return f'<h{n} id="{i}">{inline(b["text"])}</h{n}>'
    if t in ("ul", "ol"): return f"<{t}>" + "".join(f"<li>{inline(x)}</li>" for x in b["items"]) + f"</{t}>"
    if t == "table": return table_html(b, b.get("cls", ""))
    if t == "quote":
        m = re.match(r"^(Withdrawn):\s*(.*)$", b["text"])
        if m: return f'<blockquote class="withdrawn"><p><span class="wd">{m.group(1)}:</span> {inline(m.group(2))}</p></blockquote>'
        return f"<blockquote><p>{inline(b['text'])}</p></blockquote>"
    if t == "code": return re.sub(r"\x01(\d+)\x01", lambda m: FIGS[int(m.group(1))], f"<pre><code>{esc(b['text'])}</code></pre>")   # markers in a code block (the technical write-up) render as figures too
    if t == "hr": return "<hr>"
    if t == "raw": return b["html"]
    raise ValueError(t)
def render(bs, ids=None, shift=0): return "\n".join(block_html(b, ids, shift) for b in bs)

def load(rel, depth=0):
    """Read a content file, fill the four placeholders from the config, and protect the markers."""
    t = open(os.path.join(CONTENT, rel)).read()
    up = "../" * depth
    fb = f"[{CFG['feedback_inline_text']}]({up}feedback.html){CFG['feedback_inline_note']}"
    t = re.sub(r"(?m)^%%FEEDBACK_CHANNEL%%", fb[0] + fb[1].upper() + fb[2:], t).replace("%%FEEDBACK_CHANNEL%%", fb)
    t = t.replace("%%CODE_LOCATION%%", CFG["code_location_text"])
    t = t.replace("%%SITE_NAME%%", CFG["site_name"]).replace("%%BYLINE%%", CFG["byline"])
    return stash_markers(t)
def sections(bs, level=2):
    """Split a block list at headings of the given level. Returns (preamble, [(heading block, body blocks)])."""
    pre = []; secs = []
    for b in bs:
        if b["t"] == "h" and b["n"] == level: secs.append((b, []))
        elif secs: secs[-1][1].append(b)
        else: pre.append(b)
    return pre, secs

# ------------------------------------------------------------------ charts drawn from site-data.json
def cell(plan, scale, world, cls, measure):
    o = BY[plan]["outcomes"][scale]
    if "not_applicable" in o: return None
    return o[world]["classes"][cls][measure]
def pos(v, dom):
    lo, hi = dom
    return max(0.0, min(100.0, (math.log(v) - math.log(lo)) / (math.log(hi) - math.log(lo)) * 100))
def domain(cells):
    vals = [1.0] + [c[k]["value"] for c in cells if c for k in ("low", "high")]
    return (min(min(vals) * 0.8, 0.5), max(max(vals) * 1.25, 2.0))   # never zoom in closer than half to double, so small gaps do not look large
def ticks(dom):
    """Powers of ten inside the domain. These are scale marks, not results; the verifier allows only powers of ten here."""
    lo, hi = dom; out = []; k = math.ceil(math.log10(lo) - 1e-9)
    while 10.0 ** k <= hi * (1 + 1e-9): out.append(10.0 ** k); k += 1
    return out
def tick_label(v): return (f"{int(round(v)):,}" if v >= 1 else f"{v:g}") + "\u00d7"
def grid_css(dom):
    g = [f"linear-gradient(90deg,transparent calc({pos(t, dom):.2f}% - .5px),var(--grid) calc({pos(t, dom):.2f}% - .5px),var(--grid) calc({pos(t, dom):.2f}% + .5px),transparent calc({pos(t, dom):.2f}% + .5px))" for t in ticks(dom) if t != 1.0]
    return "--gridlines:" + (",".join(g) if g else "none")
def axis(dom):
    marks = "".join(f'<i{" class=one" if t == 1.0 else ""} style="left:{pos(t, dom):.2f}%"><b data-axis>{tick_label(t)}</b></i>' for t in ticks(dom))
    return f'<div class="rc-axis" aria-hidden="true"><span class="rc-axis-track">{marks}</span><span class="rc-axis-pad"></span></div>'
def track(c, dom):
    one = f'<i class="rc-one" style="left:{pos(1.0, dom):.2f}%"></i>'
    if not c: return f'<span class="rc-track" aria-hidden="true">{one}</span>'
    l = pos(c["low"]["value"], dom); w = pos(c["high"]["value"], dom) - l
    return f'<span class="rc-track" aria-hidden="true">{one}<i class="rc-bar" style="left:{min(l, 99):.2f}%;width:{max(w, 0):.2f}%"></i></span>'
def rng(c): return f'{figo(c["low"])} to {figo(c["high"])}'
def ic(name, cls="ic"): return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="#i-{name}"/></svg>'
def fchip(fid): return f'<span class="fchip fam-{fid}">{ic(fid)}{esc(FAM[fid]["label"])}</span>'
def rc_rows(cs, refs, dom, plan_label):
    rows = []
    for i, k in enumerate(CLASSES):
        lines = f'<div class="rc-line"><span class="vh">{esc(plan_label)}: </span>{track(cs[i], dom)}<span class="rc-val">{rng(cs[i])}</span></div>'
        if refs: lines += f'<div class="rc-line ref"><span class="vh">No plan: </span>{track(refs[i], dom)}<span class="rc-val">{rng(refs[i])}</span></div>'
        rows.append(f'<div class="rc-row"><div class="rc-name">{esc(META["classes"][k]["label"])}</div><div class="rc-lines">{lines}</div></div>')
    return f'<div class="rc" style="{grid_css(dom)}">{axis(dom)}{"".join(rows)}</div>'
def legend(plan_label, with_ref):
    return (f'<p class="rc-legend"><span><i></i>{esc(plan_label)}</span>' + ('<span><i class="ref"></i>No plan</span>' if with_ref else "") + '<span><i class="one"></i>Income in 2025</span></p>')
RC_NOTE = '<p class="rc-note">Each bar runs from the lowest to the highest result across every variant we ran, as a multiple of that household\'s income in 2025. The scale is logarithmic, so equal steps are equal multiples.</p>'
def range_tabs(plan, scale, measure, plan_label, with_ref=True):
    if "not_applicable" in BY[plan]["outcomes"][scale]: return ""
    panels = ""
    for w in PACES:
        cs = [cell(plan, scale, w, k, measure) for k in CLASSES]
        refs = [cell("none", "own_scale", w, k, measure) for k in CLASSES] if with_ref else []
        panels += f'<section class="tabpanel" data-tab="{w}"><h4 class="tab-title">{SHORT_WORLD[w]}</h4>{rc_rows(cs, refs, domain(cs + refs), plan_label)}</section>'
    return f'<div class="chart rv fam-{FAM_OF[plan]}">{legend(plan_label, with_ref)}<div class="tabs" data-tabs="world" data-label="Growth world">{panels}</div>{RC_NOTE}</div>'
def fizz_chart(plan, plan_label, with_ref):
    fz = lambda pid: [BY[pid]["if_growth_fizzles"]["jobs_go_no_boom"]["classes"][k] for k in CLASSES]
    cs = fz(plan); refs = fz("none") if with_ref else []
    return f'<div class="chart rv fam-{FAM_OF[plan]}">{legend(plan_label, with_ref)}{rc_rows(cs, refs, domain(cs + refs), plan_label)}</div>'

MINI_DOM = domain([cell(p["id"], "own_scale", w, "median_worker", "in_2040") for p in PLANS for w in PACES])
MINI_H = "The middle adult in 2040, as a multiple of income in 2025"
def mini(plan):
    rows = ""
    for w in PACES:
        c = cell(plan, "own_scale", w, "median_worker", "in_2040")
        rows += f'<div class="mini-row"><span class="w">{SHORT_WORLD[w]}</span>{track(c, MINI_DOM)}<span class="v">{rng(c)}</span></div>'
    return fold(f'<span class="fold-t">{MINI_H}</span>', f'<div class="mini">{rows}</div>', cls="mini-fold")

# ------------------------------------------------------------------ folds: dense blocks one tap away
def fold(title_html, inner, teaser="", cls=""):
    """Rendered open, so everything reads with JavaScript off. site.js closes every [data-fold] when it runs."""
    t = f'<span class="fold-s">{teaser}</span>' if teaser else ""
    return (f'<details class="fold{(" " + cls) if cls else ""}" open data-fold><summary>{title_html}{t}<span class="fold-x" aria-hidden="true"></span></summary>'
            f'<div class="fold-in">{inner}</div></details>')
def leadins(bs, limit=None):
    """The bold lead-ins of a run of list items or paragraphs, as a one-line summary. Copy only; no figures."""
    names = []
    for b in bs:
        for x in (b["items"] if b["t"] in ("ul", "ol") else [b["text"]] if b["t"] == "p" else []):
            m = re.match(r"^\*\*(.+?)\*\*", x)
            if m and "\x01" not in m.group(1): names.append(m.group(1).rstrip(".:"))
    if not names: return ""
    more = limit and len(names) > limit
    return " \u00b7 ".join(esc(n) for n in (names[:limit] if more else names)) + (" and more" if more else "")

# ------------------------------------------------------------------ shared page furniture
NAV = [("index.html", "The review"), ("index.html#contenders", "Every plan"), ("how-we-tested.html", "How we tested"),
       ("what-we-got-wrong.html", "What we got wrong"), ("for-experts.html", "For experts"), ("feedback.html", "Feedback")]
SPRITE = ('<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
          '<symbol id="i-levy" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M8.5 10.2h7M8.5 13.8h7"/></symbol>'
          '<symbol id="i-stakes" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 3.5V12l6 6"/></symbol>'
          '<symbol id="i-cap" viewBox="0 0 24 24"><path d="M4 5h16M12 20V9.5M7.5 14 12 9.5l4.5 4.5"/></symbol>'
          '<symbol id="i-insure" viewBox="0 0 24 24"><path d="M3.5 19h5.5v-5h5.5V9H20"/></symbol>'
          '<symbol id="i-services" viewBox="0 0 24 24"><path d="M4 11.5 12 5l8 6.5M6.5 10v9h11v-9M10.5 19v-5h3v5"/></symbol>'
          '<symbol id="i-none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5" stroke-dasharray="3 3.3"/></symbol>'
          '<symbol id="i-play" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9.5"/><path d="M10 8v8l6.5-4z"/></symbol>'
          '<symbol id="i-warn" viewBox="0 0 24 24"><path d="M12 4.5 21 19.5H3zM12 10.5v4M12 17v.3"/></symbol>'
          '<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>'
          '</defs></svg>')
AUDIO_PLACE = "<!--AUDIO-->"   # build_audio.py puts the listen control here (and does nothing if it has not run)
def ph(flag): return '<span class="ph">placeholder</span>' if CFG.get(flag) else ""
def film(title, fid, compact=True):
    if not CFG.get("films_enabled", True): return ""   # the owner pulled the films until after feedback
    return (f'<figure class="film rv{" compact" if compact else ""}" data-film="{esc(fid)}" aria-label="Film coming: {esc(title)}">{ic("play", "film-ic")}'
            f'<figcaption><span class="film-k">Film coming</span><span class="film-t">{esc(title)}</span></figcaption></figure>')
def feedback_block(up, heading=True):
    h = '<h2 id="feedback">Tell us what we got wrong</h2>' if heading else ""
    return (f'{h}<!-- TODO(owner): choose the feedback channel (a form, an email address, GitHub issues or Substack comments). '
            f'Set "feedback_channel" in site/site.config.json and replace this block. No address or form endpoint has been invented. -->'
            f'<div class="todo" role="note"><span class="todo-k">To do: feedback channel not chosen</span>'
            f'<p>This is where you will be able to send a correction. The channel has not been set up yet, so there is nowhere to send one today.</p>'
            f'<p>Point to a key in the results file if you can. Corrections are logged in <a href="{up}changelog.html">the changelog</a>, with credit if you want it.</p></div>')
def rail(items):
    """The section rail: a sticky strip on a phone, a sticky column on a wide screen. Plain links without JavaScript."""
    if not items: return ""
    lis = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in items)
    return (f'<nav class="rail" aria-label="On this page"><p class="rail-h">On this page</p><ol>{lis}</ol>'
            f'<button type="button" class="openall" hidden data-js-only>Open every section</button></nav>')
def fund_paragraph():
    """The short note on the feedback page: what contributions pay for, and that they buy no say. Wording: site.config.json."""
    if not CFG.get("fund_url"): return ""
    return inline(CFG["fund_paragraph"].replace("%%FUND_URL%%", CFG["fund_url"]))
def fund_footer():
    """One quiet footer line on every page, linking to the contribution page. Null fund_url removes it."""
    if not CFG.get("fund_url"): return ""
    return f'<p class="fund"><a href="{esc(CFG["fund_url"])}" rel="noopener">{esc(CFG["fund_footer_text"])}</a></p>'
def shell(title, body, depth=0, current="", desc="", data_js=False, rail_items=None, body_class="", audio=True):
    up = "../" * depth
    full = CFG["site_name"] if not title else f"{title} | {CFG['site_name']}"
    cur = ' aria-current="page"'
    nav = "".join(f'<a href="{up}{h}"{cur if h == current else ""}>{esc(t)}</a>' for h, t in NAV)
    fnav = "".join(f'<a href="{up}{h}">{esc(t)}</a>' for h, t in NAV + [("changelog.html", "Changelog"), ("technical.html", "Technical write-up")])
    rel_ = RELEASE   # the newest entry in site/changelog.json: the version and date of what the reader is looking at
    stamp = f'<p class="stamp">Version {esc(rel_["version"])}, last updated {esc(rel_["long_date"])}. <a href="{up}changelog.html">What changed</a></p>'
    scripts = (f'<script src="{up}assets/switcher-data.js" defer></script><script src="{up}assets/personal-data.js" defer></script><script src="{up}assets/personal.js" defer></script>' if data_js else "") + f'<script src="{up}assets/site.js" defer></script>' + (f'<script src="{up}assets/audio.js" defer></script>' if audio else "")
    r = rail(rail_items)
    return f"""<!doctype html>
<html lang="{CFG['language']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="data:,">
<script>(function(){{var d=document.documentElement;try{{var t=localStorage.getItem("theme");if(t)d.setAttribute("data-theme",t)}}catch(e){{}}d.className="js";setTimeout(function(){{if(!window.__siteReady)d.className=""}},2500)}})()</script>
<link rel="stylesheet" href="{up}assets/site.css">
</head>
<body{(' class="' + body_class + '"') if body_class else ''}>
{SPRITE}
<a class="skip" href="#main">Skip to the content</a>
<div class="progress" hidden data-js-only><i></i></div>
<header class="mast"><div class="mast-in">
<a class="brand" href="{up}index.html">{esc(CFG['site_name'])}</a>
<button class="theme" type="button" hidden data-js-only>Dark</button>
<nav class="nav" aria-label="Site">{nav}</nav>
</div></header>
<div class="layout{' has-rail' if r else ''}">
{r}
<main id="main">
{body}
</main>
</div>
<footer class="foot"><div class="wrap wide">
<p class="brand2">{esc(CFG['site_name'])}{ph('site_name_is_placeholder')}</p>
<p>{esc(CFG['byline'])}{ph('byline_is_placeholder')}</p>
<p>{esc(META['honest_framing'])}</p>
<nav aria-label="Footer">{fnav}</nav>
{fund_footer()}
{stamp}
</div></footer>
{scripts}
</body>
</html>
"""
WRITTEN = []
def write(rel, text):
    path = os.path.join(OUT, rel); os.makedirs(os.path.dirname(path), exist_ok=True)
    if "%%" in text: raise SystemExit(f"{rel}: an unfilled placeholder is left in the page")
    open(path, "w").write(text); WRITTEN.append(rel)

TIER_LABEL = {}   # tier -> the label the content itself uses on the plan page ("Our pick", "Also tested", ...)
PLAN_PAGES = {}
def parse_plan(p):
    bs = blocks(load(p["page"], depth=1))
    h1 = bs[0]; cast = bs[1]; lead = bs[2]
    m = re.match(r"^\*(.+?)\.\*\s+(.*)$", lead["text"]) if lead["t"] == "p" else None
    if not (h1["t"] == "h" and cast["t"] == "ul" and len(cast["items"]) == 5 and m): raise SystemExit(f"{p['page']}: unexpected opening (title, five facts about who proposed it, then the verdict)")
    facts = []
    for it in cast["items"]:
        mm = re.match(r"^\*\*(.+?)\.\*\*\s+(.*)$", it)
        if not mm: raise SystemExit(f"{p['page']}: a fact without a label")
        facts.append((mm.group(1), mm.group(2)))
    TIER_LABEL.setdefault(p["tier"], m.group(1))
    PLAN_PAGES[p["id"]] = {"title": h1["text"], "label": m.group(1), "verdict": m.group(2), "facts": facts, "body": bs[3:]}
for p in PLANS: parse_plan(p)
def href(p, up=""): return up + p["page"][:-3] + ".html"
def short_name(p):
    n = NAMES[p["id"]]["short"]
    return n[0].upper() + n[1:]

# ------------------------------------------------------------------ plan pages (identical structure)
CHART_H3 = {"As we ran it, in 2040": ("own_scale", "in_2040"),
            "As we ran it, the worst year between 2028 and 2040": ("own_scale", "worst_year_2028_40"),
            "Resized to pay what Plan A pays, in 2040": ("matched_scale", "in_2040")}
FOLD_SECTIONS = {"The gap years", "What threatens it"}     # whole section behind its own heading
FIZZLE = "If growth fizzles"
RAIL_SHORT = {"What it looks like for eight households, in five growth worlds": "Eight households, five worlds", "Sources, and plans like it": "Sources", "What it pays, and from what": "What it pays", "What has to happen politically": "The politics",
              "What would change our mind": "What would change our mind"}
PLAN_SECTIONS = None
def plan_page(p, idx):
    global PLAN_SECTIONS
    pp = PLAN_PAGES[p["id"]]; ids = set(); is_none = p["id"] == "none"; fam = FAM_OF[p["id"]]
    pre, secs = sections(pp["body"])
    names = [h["text"] for h, _ in secs]
    if PLAN_SECTIONS is None: PLAN_SECTIONS = names
    elif names != PLAN_SECTIONS: raise SystemExit(f"{p['page']}: sections differ from the first plan page; plan pages must be like for like")
    label = "This plan" if not is_none else "No plan"
    out = []; toc = []
    for h, body in secs:
        hh = block_html(h, ids); toc.append((h["id"], esc(RAIL_SHORT.get(h["text"], h["text"]))))
        groups = [[None, []]]; current = None      # [h3 html or None, parts]
        for b in body:
            if b["t"] == "h" and b["n"] == 3:
                current = CHART_H3.get(b["text"]); groups.append([block_html(b, ids), []]); continue
            if b["t"] == "table" and current:
                chart = range_tabs(p["id"], current[0], current[1], label, with_ref=not is_none)
                groups[-1][1].append(chart + fold('<span class="fold-t">Show these figures as a table</span>', table_html(b), cls="astable"))
                current = None; continue
            if b["t"] == "table" and h["text"] == FIZZLE:
                groups[-1][1].append(fizz_chart(p["id"], label, with_ref=not is_none) + fold('<span class="fold-t">Show these figures as a table</span>', table_html(b), cls="astable")); continue
            groups[-1][1].append(block_html(b, ids))
        parts = []; seen_h3 = 0
        for g_h, g_parts in groups:
            inner = "\n".join(g_parts)
            if g_h is None: parts.append(inner)
            else:
                seen_h3 += 1
                parts.append(g_h + inner if seen_h3 == 1 else fold(g_h, inner, cls="sub-fold"))
        inner = "\n".join(parts)
        if h["text"] in FOLD_SECTIONS: out.append(f'<section class="rv" aria-labelledby="{h["id"]}">{fold(hh, inner, leadins(body), cls="sec-fold")}</section>')
        else: out.append(f'<section class="rv" aria-labelledby="{h["id"]}">{hh}\n{inner}</section>')
    kick = "pick" if p["tier"] == "winner" else "safety" if p["tier"] == "safety_pick" else ""
    prev = PLANS[idx - 1] if idx > 0 else None; nxt = PLANS[idx + 1] if idx + 1 < len(PLANS) else None
    pager = '<nav class="pager" aria-label="Other plans">' + \
        (f'<a class="prev fam-{FAM_OF[prev["id"]]}" href="{href(prev, "../")}"><span>Previous plan</span>{esc(short_name(prev))}</a>' if prev else "<span></span>") + \
        (f'<a class="next fam-{FAM_OF[nxt["id"]]}" href="{href(nxt, "../")}"><span>Next plan</span>{esc(short_name(nxt))}</a>' if nxt else "<span></span>") + "</nav>"
    body = f"""<article class="article plan fam-{fam}">
<header class="page-head"><div class="wrap">
<p class="crumb"><a href="../index.html">The review</a> / <a href="../index.html#contenders">Every plan</a></p>
<p class="tags">{fchip(fam)}{'<span class="cast-flag">Not a published plan</span>' if p["tier"] in ("winner", "safety_pick") else ""}</p>
<h1>{inline(pp['title'])}</h1>
{AUDIO_PLACE}
<dl class="castcard">{"".join(f"<div><dt>{esc(k)}</dt><dd>{inline(v)}</dd></div>" for k, v in pp["facts"])}</dl>
<div class="tested"><span class="kicker {kick}">Where we put it: {esc(pp['label'])}</span>
<p class="verdict">{inline(pp['verdict'])}</p></div>
{film(short_name(p), "plan-" + p["id"])}
</div></header>
<div class="wrap">
{render(pre, ids)}
{"".join(out)}
{pager}
</div></article>"""
    desc = re.sub(r"<[^>]+>", "", inline(pp["verdict"]))
    write(p["page"][:-3] + ".html", shell(re.sub(r"<[^>]+>", "", inline(pp["title"])), body, depth=1, current="index.html#contenders", desc=desc, rail_items=toc))

# ------------------------------------------------------------------ home
def card(p, i=0):
    pp = PLAN_PAGES[p["id"]]; fam = FAM_OF[p["id"]]
    return (f'<li class="card rv t-{p["tier"]} fam-{fam}" data-fam="{fam}" style="--i:{i % 3}"><p class="tags"><span class="kicker">{esc(pp["label"])}</span>{fchip(fam)}</p>'
            f'<h3><a href="{href(p)}">{inline(pp["title"])}</a></h3><p class="card-by">Proposed by: {inline(stash_markers(p["cast"]["by"]))}</p><p>{inline(pp["verdict"])}</p>{mini(p["id"])}'
            f'<a class="go" href="{href(p)}" aria-label="Full review: {esc(short_name(p))}">Full review{ic("arrow", "ic go-ic")}</a></li>')
def runner_card(p, i=0):
    pp = PLAN_PAGES[p["id"]]; pol = p["what_must_happen_politically"]; fam = FAM_OF[p["id"]]
    facts = "".join(f"<dt>{t}</dt><dd>{inline(stash_markers(v))}</dd>" for t, v in (("Law", pol["law"]), ("Treaty", pol["treaty"]), ("Safety", p["safety"]["does"])))
    return (f'<li class="card runner rv fam-{fam}" style="--i:{i % 3}"><p class="tags"><span class="kicker">{esc(pp["label"])}</span>{fchip(fam)}</p>'
            f'<h3><a href="{href(p)}">{inline(pp["title"])}</a></h3><p class="card-by">Proposed by: {inline(stash_markers(p["cast"]["by"]))}</p><p>{inline(pp["verdict"])}</p><dl class="facts">{facts}</dl>'
            f'<a class="go" href="{href(p)}" aria-label="Full review: {esc(short_name(p))}">Full review{ic("arrow", "ic go-ic")}</a></li>')
def scoreboard():
    """Every plan on one chart, grouped by family: the median worker in 2040, one panel per growth world."""
    panels = ""
    for w in PACES:
        cells = {p["id"]: cell(p["id"], "own_scale", w, "median_worker", "in_2040") for p in PLANS}
        dom = domain(list(cells.values())); groups = ""
        for fid, f in FAM.items():
            rows = ""
            for p in PLANS:
                if FAM_OF[p["id"]] != fid: continue
                badge = f'<span class="sb-badge">{esc(PLAN_PAGES[p["id"]]["label"])}</span>' if p["tier"] in ("winner", "safety_pick") else ""
                rows += (f'<div class="rc-row"><div class="rc-name"><a href="{href(p)}">{esc(short_name(p))}</a>{badge}</div>'
                         f'<div class="rc-lines"><div class="rc-line">{track(cells[p["id"]], dom)}<span class="rc-val">{rng(cells[p["id"]])}</span></div></div></div>')
            groups += f'<div class="sb-fam fam-{fid}"><p class="sb-fam-h">{ic(fid)}{esc(f["label"])}</p>{rows}</div>'
        panels += f'<section class="tabpanel" data-tab="{w}"><h4 class="tab-title">{SHORT_WORLD[w]}</h4><div class="rc sb" style="{grid_css(dom)}">{axis(dom)}{groups}</div></section>'
    return (f'<div class="chart scoreboard rv"><p class="chart-h">{MINI_H}</p><p class="rc-legend"><span><i class="any"></i>Range across every variant we ran</span><span><i class="one"></i>Income in 2025</span></p>'
            f'<div class="tabs" data-tabs="world" data-label="Growth world">{panels}</div>{RC_NOTE}</div>')
def family_key():
    items = "".join(f'<li class="fam-{fid}">{ic(fid)}<span><b>{esc(f["label"])}</b>{esc(f["what"])}</span></li>' for fid, f in FAM.items())
    return (f'<section class="keysec rv" aria-labelledby="key"><div class="wrap wide"><h2 id="key" class="kicker">{esc(CFG["family_key_heading"])}</h2>'
            f'<p class="small">{esc(CFG["family_key_note"])}</p><ul class="famkey">{items}</ul></div></section>')
def T(s): return inline(stash_markers(s))
def cast_dl(p):
    """Who proposed it, who that is, when, where to read it and what it proposes: the same five facts for every plan, before any judgment."""
    c = p["cast"]
    where = "; ".join(f'<a href="{esc(w["link"])}" rel="noopener">{esc(w["title"])}</a>' for w in c["where"]) or ("The law as it stands." if p["tier"] == "no_plan" else "Not published anywhere as a single plan.")
    return where
def cast_section(intro):
    groups = ""
    for fid, f in FAM.items():
        items = ""
        for pid in f["plans"]:
            p = BY[pid]; c = p["cast"]; n = NAMES[pid]
            flag = '<span class="cast-flag">Not a published plan</span>' if p["tier"] in ("winner", "safety_pick") else ""
            items += (f'<li class="cast-item"><h4><a href="{href(p)}">{esc(n["title"])}</a> {flag}</h4>'
                      f'<p class="cast-by"><b>{T(c["by"])}</b> {T(c["who"])}</p>'
                      f'<p class="cast-says">{T(c["proposes"])}</p>'
                      f'<p class="cast-meta"><span>{T(c["when"])}</span> <span>{cast_dl(p)}</span></p></li>')
        groups += (f'<div class="cast-fam rv fam-{fid}"><h3 class="cast-fam-h">{ic(fid)}<span>{esc(f["label"])}<small>{esc(f["what"])}</small></span></h3>'
                   f'<ul class="cast">{items}</ul></div>')
    return (f'<section class="sec castsec" aria-labelledby="meet-the-plans-and-the-people"><div class="wrap wide">'
            f'<span class="kicker">The plans and the people</span><h2 id="meet-the-plans-and-the-people">Meet the plans and the people</h2>'
            f'<div class="lede">{render(intro)}</div>{groups}</div></section>')
def lead_class(text):
    """Paragraphs in the panels that open with a bold lead-in are set as labelled facts. The words are untouched."""
    return ' class="fact"' if re.match(r"^\*\*[^*]+[.?]\*\*\s", text) else ""
# ------------------------------------------------------------------ the household finder
# The personal finder replaced the earlier four questions at the top of the home page; see finder() below. The eight
# example households keep their cards lower down. From the old finder: every figure the
# finder shows is a traced figure in this page's static HTML (checked by the verifier like any other): the questions' band edges
# (site/find_yourself), and, lower down in the "someone like you" section, one card per household with every plan's 2040 range
# in feels-like dollars (site/feels_like_2026/outcomes) and its lowest ratio to no plan, run for run (site/paired_vs_none). site.js
# only scores the answers against each household and copies the closest household's card up to the finder. With JavaScript off
# the finder is eight links to those cards. Nothing is sent anywhere.
FYR = RESJ["site"].get("find_yourself"); PVN = RESJ["site"].get("paired_vs_none")
FLO = RESJ["site"]["feels_like_2026"]
def _fyfig(sub):
    key = "site/find_yourself/" + sub; v = FYR
    for p_ in sub.split("/"): v = v[p_]
    return fig(f"${v:,.0f}" if ("income" in sub or "savings" in sub) else str(v), key, "ASSUMED")
def _today(k):
    key = "site/feels_like_2026/base_2025_income_in_2026_dollars/" + k
    return fig(f"${FLO['base_2025_income_in_2026_dollars'][k]:,.0f}", key, "DERIVED")
FY_TODAY = {   # how each household's income today reads, digit-free around the traced figure
    "no_assets": ("Today: about ", " a year, from the safety net, in late-2026 dollars. The later figures are what the income would buy of this household's usual mix of things, housing included, so they can differ from what the safety net pays in cash."),
    "never_hired": ("Measured against the first job this person did not get: about ", " a year, in late-2026 dollars."),
}
FY_EXTRA = {   # said in plain view on the card, because the finder may send a reader here who is not like this example
    "median_worker": "This is whoever sits in the middle of the income ladder each year, not one person who keeps a job. In a future where many jobs go, the person in the middle can be someone out of work, and the middle adult with a plan and without one can be different people.",
    "entry_worker": "This example loses the job, looks for work for two years, then moves into the work that remains at a quarter less than its old job would now pay, unless a plan pays it more. Where that work pays almost nothing, as in the very fast future, with no plan it lives on the safety net, so the last column mostly measures what a plan pays on top of the net: read the dollars first. Later figures are what the income would buy of the household's usual mix of things, housing included, so the safety net can feel like less than it pays in cash.",
    "displaced_professional": "This example loses the job, looks for work for two years, then moves into the work that remains at a quarter less than its old job would now pay, unless a plan pays it more.",
    "no_assets": "With no plan this adult lives on the safety net, so the last column mostly measures what a plan pays on top of the net: read the dollars first.",
    "never_hired": "With no plan this person lives on the safety net, so the last column mostly measures what a plan pays on top of the net: read the dollars first. Later figures are what the income would buy of the household's usual mix of things, housing included, so the safety net can feel like less than it pays in cash.",
}
PFR = RESJ["site"].get("personal_finder")
PF_SITS = [("working", "Working, and I keep my job"), ("lost", "I lost my job, or expect to"), ("never", "I have never had a paid job"), ("retired", "Retired")]
PF_START = ("Where the switches start is not a forecast or the likeliest case: we do not know the odds. Two of them start at the hopeful end for most readers: "
            "Congress leaves the plan as passed, and today\u2019s companies keep their share of profits. The tax starts at the middle of our three cases for how much "
            "escapes (every run includes the case where a large share does). Each plan starts in the first version we list for it (Citizens\u2019 Equity at its "
            "middle size; if the plan is cut back, Altman’s fund in the version that stops new share grants); its other versions are shown beside it. Services are spread evenly, "
            "someone who never had a job does not take a guaranteed job, and the slow future follows its middle path; every run covers the rest.")
PF_HOW = ("How to read this. Each figure is what one year of your income in 2040 would feel like: what it would buy, in late-2026 dollars, of the mix of things "
          "households buy now. It is one run of the model for your numbers, with the switches as set: a what-if, not a prediction. Flip a switch to see how much "
          "rests on it. The worst and best of every run we tried cover every variant we ran of that plan in that future, and the slow future\u2019s three paths. "
          "Every plan is listed, ours included, always in the same order.")
PF_YOU = ("What it assumes about you. Age only sets the typical split of your savings; nothing else uses it. Working means you keep your job to 2040, and your pay moves "
          "by the same multiple as all work anyone can move into in that future, which falls far below today\u2019s in some futures and rises far above it in others. Lost a job "
          "means you lose it the year job losses to machines first become noticeable in that future (2035 where they never do), or already have; you look for work for two "
          "years on unemployment insurance and what the plan pays, then move into the work that remains at a quarter less than your old job would now pay, unless what the plan pays people who lost work is more. If you leave home equity blank, your savings are split like "
          "the typical household of your age and income in the Federal Reserve\u2019s 2025 Survey of Consumer Finances, which groups households by household income, "
          "not one person\u2019s pay; if your savings are far from typical for your income, enter your home equity. Each kind then earns what it earns in the run. "
          "Social Security and pensions rise with the prices of ordinary goods, services and housing, as the site assumes for Social Security; most private pensions do not "
          "rise at all, so for them the figure is too high. Where housing and other prices rise faster than that, they buy less of a household\u2019s whole mix. "
          "Every figure uses the prices of what the bottom half of households buys; the site\u2019s middle and top-income examples use costlier mixes of their own, and a reader with an income above the middle is told how much that would change the figure where the change is large. Today\u2019s "
          "safety net, which counts the value of food aid and Medicaid, fills income up to its level for everyone; an income floor a plan pays to every adult tops up a retiree\u2019s "
          "income too. A guaranteed job open to the whole workforce goes to readers who earned at least a full-time year at the federal minimum wage; below that, see the runs in which it is taken. The model has no family size and no other health costs.")
def _pf_radio(name, opts):
    out = ""
    for i, (v, t) in enumerate(opts):
        out += f'<label class="pf-opt"><input type="radio" name="{name}" value="{v}"{" checked" if i == 0 else ""}> <span>{esc(t)}</span></label>'
    return out
def _pct(key, tag):
    v = RESJ
    for k in key.split("/"): v = v[k]
    return fig(f"{100 * v:.0f}%", key, tag)
def finder():
    if not PFR: raise SystemExit("results.json: site/personal_finder missing (run the model: paper/code/personal_arm.py)")
    links = "".join(f'<li><a href="#hh-{k}">{esc(META["classes"][k]["label"])}</a></li>' for k in CLASSES)
    sits = '<option value="">Choose</option>' + "".join(f'<option value="{v}">{esc(t)}</option>' for v, t in PF_SITS)
    q = (f'<div class="fy-q pf-wide"><label for="pf-sit">Situation</label><select id="pf-sit" autocomplete="off">{sits}</select></div>'
         f'<div class="fy-q"><label for="pf-age">Age</label><input id="pf-age" type="text" inputmode="numeric" autocomplete="off"></div>'
         f'<div class="fy-q pf-wide"><label for="pf-inc" id="pf-inc-lab">Your own pay a year, before tax</label><input id="pf-inc" type="text" inputmode="numeric" autocomplete="off" placeholder="dollars"></div>'
         f'<div class="fy-q pf-wide"><label for="pf-sav">Savings and home equity, less debts</label><input id="pf-sav" type="text" inputmode="numeric" autocomplete="off" placeholder="dollars">'
         f'<button type="button" id="pf-typ" class="pf-typ">Fill in the median for households of my age and income</button></div>'
         f'<div class="fy-q pf-wide"><label for="pf-home">Of which home equity (optional)</label><input id="pf-home" type="text" inputmode="numeric" autocomplete="off" placeholder="blank: typical for your age and pay"></div>')
    def note(lead, line, more): return f'<div class="pf-subnote"><p><b>{lead}</b> {line}</p><details><summary>What this covers</summary><p>{more}</p></details></div>'
    lv = "site/leakage_used/none/central/"
    sw = (f'<fieldset class="pf-sw"><legend>What the plan pays, and its limit on machines if it has one</legend>{_pf_radio("pf-cut", [("0", "Congress leaves the plan as passed"), ("1", "A later Congress cuts it back from 2036")])}'
          + note("If it is cut back:", "most of what the plan pays each year falls to a third, and any limit on new chips and robots ends.",
                 "Checks, services, guaranteed jobs, income floors and pay that replaces lost wages all fall to a third. We assume payouts on shares that belong to people themselves are left alone, including those of Citizens’ Equity, OpenAI’s Public Wealth Fund and "
                 "Altman’s American Equity Fund. Altman’s fund does stop handing out new shares, and the cash from its land tax falls to a third (its range includes a harsher cut). Some plans limit new chips and robots and sell permits to build them. That limit ends, and so does every payment made from the permit money. "
                 "Growth then speeds up, which can raise or lower what your work and savings bring in. Other taxes stay, except in one version of a services plan, where the charge falls with the services.") + '</fieldset>'
          f'<fieldset class="pf-sw"><legend>The plan’s tax or permit fee, if it has one</legend>{_pf_radio("pf-leak", [("central", "Some of it escapes (our middle case)"), ("none", "All of it is collected")])}'
          + note("If some escapes:", "the plan has less to pay out, and whoever owed the money keeps it.",
                 f"In our middle case a tax on profits or company shares loses from {_pct(lv + '0.05', 'DERIVED')} at a low rate to {_pct(lv + '0.40', 'DERIVED')} at the highest rate any plan here sets, through exemptions, cheating and profits moved abroad. A land tax loses "
                 f"{_pct('site/parameters/LAND_LEAK/central', 'ASSUMED')}, through exemptions and land valued too low. Permit fees lose {_pct('site/permit_leakage_used/central', 'DERIVED')}, through exemptions and machines built in secret, even with most countries taking part. "
                 "Income floors and pay that replaces lost wages do not shrink. Plans with no new tax or fee are not affected.") + '</fieldset>'
          f'<fieldset class="pf-sw"><legend>Who earns company profits</legend>{_pf_radio("pf-take", [("0", "Today’s companies keep their share"), ("1", "New firms take a growing share")])}'
          + note("If new firms take over:", "your stocks, your business and most of your retirement savings earn less than they would have.",
                 "The more work machines can do, the more of today’s companies’ profits go to new firms, up to four fifths. Your home, other property, cash and bonds are not affected. Funds that get their shares just once lose out too, on a schedule of their own. "
                 "That means both of OpenAI’s proposals, and the one we assume buys its shares with borrowed money can end up with nothing to pay out. Taxes on profits, and levies that take shares in companies, reach the new firms as well.") + '</fieldset>')
    return (f'<section class="fy" id="find-yourself" aria-labelledby="fy-h">'
            f'<h2 id="fy-h" class="fy-h">Find yourself, or someone you care about</h2>'
            f'<p class="fy-lede" hidden data-js-only>Type your own numbers, in today\u2019s dollars. The model works out what each plan would give you in 2040, in each of five futures. Your answers stay in this browser.</p>'
            f'<form class="fy-form pf-form" hidden data-js-only onsubmit="return false" autocomplete="off">{q}</form>'
            f'<div class="pf-sws" hidden data-js-only><p class="fy-k">Three things no one can know yet: flip them</p>{sw}<p class="pf-start">{esc(PF_START)}</p></div>'
            f'<p id="pf-sum" class="vh" aria-live="polite"></p><div id="pf-out"></div>'
            f'<details class="pf-notes" hidden data-js-only><summary>How to read this, and what it assumes about you</summary><p>{esc(PF_HOW)}</p><p>{esc(PF_YOU)}</p></details>'
            f'<div class="fy-links" data-fy-fallback><p class="fy-lede">With scripts off the calculator cannot run. Pick the example household closest to yours, or to someone you care about, to see what every plan gives it in each future:</p><ul>{links}</ul></div>'
            f'<p class="fy-note">Your answers are not sent anywhere.</p></section>')
def _usd_fig(pid, w, k, end):
    v = FLO["outcomes"][pid]["own_scale"][w][k]["in_2040"][end]
    key = f"site/feels_like_2026/outcomes/{pid}/own_scale/{w}/{k}/in_2040/{end}"
    return fig("none" if v is None else f"${v:,.0f}", key, "DERIVED")
def _ratio(v):
    """Three significant figures with trailing zeros (0.998, 1.00, 1.47, 10.5), as stored: a stored value below one never shows as one; 1.00 covers true values from 0.9995 to just under 1.005, which the page says."""
    if v >= 100: return f"{int(round(v)):,}"
    return f"{v:#.3g}"
def _pv_fig(pid, w, k, end):
    v = PVN["ratios"][pid][w][k][end]
    return fig(_ratio(v), f"site/paired_vs_none/ratios/{pid}/{w}/{k}/{end}", "DERIVED") + "\u00d7"
FY_HOW = ("How to read this. The dollars are what a year of income in 2040 would feel like: what it would buy, in late-2026 dollars, of the mix of things the household buys now. "
          "The first is the worst run and the second the best: the lowest and highest 2040 result across every variant we ran for that plan in that future. "
          "The sensitivity tests reported separately are not included. "
          "The last column takes each of those runs, divides it by the no-plan run with the same switches in the same future, and shows the lowest of those ratios in 2040, to three figures. "
          "It need not come from the same run as either dollar figure. {below} One point zero zero means somewhere from a twentieth of a percent below doing nothing to half a percent above it. "
          "The plans with a cap (Plan A, Plan G and the composite with a cap) run in the slower economy their cap creates and are set against no plan in the uncapped one.")
FY_POSITION = ("median_worker", "top_1_percent", "top_0_1_percent")   # positions on the income ladder, not people
FY_BELOW = "Below one, at least one run leaves the household worse off than doing nothing."
FY_BELOW_POS = "Below one, at least one run leaves this position on the income ladder lower than it is with no plan; the people in it can differ between the two."
def household_cards():
    """One card per household: for each world, every plan's 2040 range in feels-like dollars (worst run first) and its lowest ratio to no plan, run for run."""
    if not PVN: raise SystemExit("results.json: site/paired_vs_none missing (run the model: paper/code/paired_arm.py)")
    order = [BY["none"]] + [p for p in PLANS if p["id"] != "none"]
    cards = ""
    for k in CLASSES:
        pre, post = FY_TODAY.get(k, ("Today: about ", " a year, in late-2026 dollars."))
        worlds = ""
        for w in PACES:
            rows = ""
            for p in order:
                pv = "the baseline" if p["id"] == "none" else _pv_fig(p["id"], w, k, "lowest")
                rows += (f'<tr class="fam-{FAM_OF[p["id"]]}" data-plan="{p["id"]}"><th scope="row"><a href="{href(p)}">{esc(short_name(p))}</a></th>'
                         f'<td><span class="hh-lab">Feels like in 2040: </span><b>{_usd_fig(p["id"], w, k, "low")}</b> to {_usd_fig(p["id"], w, k, "high")}</td>'
                         f'<td><span class="hh-lab">Against no plan in 2040, lowest ratio: </span>{pv}</td></tr>')
            worlds += (f'<div class="hh-world" data-world="{w}"><h4 class="hh-wh">{esc(SHORT_WORLD[w])}</h4>'
                       f'<table class="hh-t"><thead><tr><th scope="col">Plan</th><th scope="col">Feels like in 2040, a year: worst run to best run</th>'
                       f'<th scope="col">Against no plan in 2040: lowest ratio, run for run</th></tr></thead><tbody>{rows}</tbody></table></div>')
        extra = f'<p class="hh-extra">{FY_EXTRA[k]}</p>' if k in FY_EXTRA else ""
        cards += (f'<div class="hh" id="hh-{k}" data-cls="{k}">'
                  f'<h3 class="hh-h">{esc(META["classes"][k]["label"])}</h3>'
                  f'<p class="hh-today">{pre}{_today(k)}{post}</p>{extra}'
                  f'<p class="hh-def">{esc(META["classes"][k]["definition"])}</p>'
                  f'{worlds}'
                  f'<p class="hh-how">{FY_HOW.format(below=FY_BELOW_POS if k in FY_POSITION else FY_BELOW)}</p>'
                  f'<p class="hh-caveat">Every run means every variant we ran: a set of switches, not odds. Each household is an example, not a forecast for any one person.</p>'
                  f'<p class="hh-more"><a href="#five-futures-eight-households">The five futures and eight households</a><span class="hh-sw"> \u00b7 <a href="#you" data-fy-switch="{k}">This household in the full switcher</a></span></p></div>')
    return cards
INTRO = [("Why ask now", "why"), ("What has been proposed", "proposed"), ("What this site does", "does"), ("Who did the work, and how much to trust it", "trust"), ("How to read this site", "read")]
def home():
    bs = blocks(load("home.md"))
    pre, secs = sections(bs)
    S = {h["text"]: body for h, body in secs}
    need = ["The question"] + [n for n, _ in INTRO] + ["Words we use", "Meet the plans and the people", "Five futures, eight households", CFG["findings_heading"], CFG["cap_heading"], "Every plan, side by side", "What we do not know"]
    for n in need:
        if n not in S: raise SystemExit(f"home.md: section missing: {n}")
    q = [b for b in S["The question"] if b["t"] == "p"]
    if len(q) != 2: raise SystemExit("home.md: The question must be the question and one paragraph")
    best_short = NAMES["pick"]["short"]; cap_short = NAMES["safety_pick"]["short"]; cap1 = lambda s: s[0].upper() + s[1:]
    hero = f"""<section class="hero" aria-label="The question"><div class="wrap wide"><div class="hero-grid{'' if CFG.get('films_enabled', True) else ' solo'}">
<div class="hero-txt"><p class="byline">{esc(CFG['byline'])}{ph('byline_is_placeholder')}</p><h1>{inline(q[0]['text'])}</h1>{finder()}{AUDIO_PLACE}<p class="standfirst">{inline(q[1]['text'])}</p></div>
{('<div>' + film("The whole review, start to finish", "overview", compact=False) + '</div>') if CFG.get('films_enabled', True) else ''}
</div></div></section>"""
    # the answer first (are you better off, and by how much; why our choice), then the introduction
    def _sec(name, sid, kicker, cls="sec rv", wide=False, fold_tables=False):
        if name not in S: raise SystemExit(f"home.md: section missing: {name}")
        bl = S[name]; body = ""
        for k, b in enumerate(bl):
            nxt = bl[k + 1] if k + 1 < len(bl) else None
            if fold_tables and b["t"] == "p" and nxt is not None and nxt["t"] == "table" and b["text"].rstrip().endswith(":"): continue   # becomes the fold's title
            if fold_tables and b["t"] == "table":
                prev = bl[k - 1] if k else None
                title = inline(prev["text"].rstrip().rstrip(":")) if prev is not None and prev["t"] == "p" and prev["text"].rstrip().endswith(":") else "Show the table"
                body += fold(f'<span class="fold-t">{title}</span>', table_html(b), cls="astable"); continue
            body += (f'<p{lead_class(b["text"])}>{inline(b["text"])}</p>' if b["t"] == "p" else block_html(b))
        return (f'<section class="{cls}" aria-labelledby="{sid}"><div class="wrap{" wide" if wide else ""}"><span class="kicker">{esc(kicker)}</span>'
                f'<h2 id="{sid}">{inline(name)}</h2>{body}</div></section>')
    better = _sec("Are you better off? By how much?", "better-off", "The short answer") + _sec(f"Why {best_short} is our choice", "why-our-choice", "Our choice, in one paragraph")
    rank = _sec("Better off, but no higher: why no plan moves anyone up", "better-off-but-no-higher-why-no-plan-moves-anyone-up", "Where you stand", fold_tables=True)
    parts = ""
    for name, iid in INTRO:
        parts += f'<div class="intro-part rv"><h2 id="{iid}">{esc(name)}</h2>{render(S[name])}</div>'
    words = S["Words we use"][0]
    if words["t"] != "ul": raise SystemExit("home.md: Words we use must be a list")
    dl = ""
    for item in words["items"]:
        m = re.match(r"^\*\*(.+?)\.\*\*\s+(.*)$", item)
        if not m: raise SystemExit("home.md: a word without a definition")
        dl += f"<div><dt>{inline(m.group(1))}</dt><dd>{inline(m.group(2))}</dd></div>"
    intro = (f'<section class="sec intro" aria-labelledby="why"><div class="wrap"><span class="kicker">Start here</span>{parts}'
             f'<div class="words rv"><h3 id="words">Words we use</h3><dl>{dl}</dl></div></div></section>')
    cast = cast_section([b for b in S["Meet the plans and the people"] if b["t"] == "p" and not b["text"].startswith(("**", "*"))])
    fut = (f'<section class="sec futures rv" aria-labelledby="five-futures-eight-households"><div class="wrap"><span class="kicker">Before the charts</span>'
           f'<h2 id="five-futures-eight-households">Five futures, eight households</h2>{render(S["Five futures, eight households"])}</div></section>')

    # what tested best: statement, the sentence as a pull quote, whose idea it is, reasons, chart (with both tables kept underneath), then the plain answers
    pb = S[CFG["findings_heading"]]; parts = []; i = 0; first = True; charted = False
    while i < len(pb):
        b = pb[i]
        if first and b["t"] == "p" and b["text"].startswith("**"):
            parts.append(f'<p class="statement">{inline(b["text"])}</p>'); first = False; i += 1; continue
        m = re.match(r"^(In a sentence:)\s+(.*)$", b["text"]) if b["t"] == "p" else None
        if m:
            parts.append(f'<figure class="pull rv"><figcaption>{esc(m.group(1))}</figcaption><blockquote><p>{inline(m.group(2))}</p></blockquote></figure>'); i += 1; continue
        if b["t"] == "p" and b["text"].startswith("**Whose idea is it?**"):
            nxt = pb[i + 1]
            if not nxt["text"].startswith("**The closest published plan.**"): raise SystemExit("home.md: the closest published plan must follow whose idea it is")
            parts.append(f'<div class="whose rv" id="whose-idea-is-it"><p class="fact">{inline(b["text"])}</p><p class="fact">{inline(nxt["text"])}</p></div>'); i += 2; continue
        if b["t"] == "p" and b["text"].startswith("**Who it does not rescue.**"):
            parts.append(f'<div class="caution rv">{ic("warn", "ic caution-ic")}<p class="fact">{inline(b["text"])}</p></div>'); i += 1; continue
        if b["t"] == "table" and not charted:      # only the first table (the composite's 2040 figures) becomes the chart; later tables stay tables
            charted = True
            inner = table_html(b); j = i + 1
            while j < len(pb) and not (pb[j]["t"] == "p" and pb[j]["text"].startswith("These are ranges")):
                inner += block_html(pb[j]); j += 1
            parts.append(range_tabs("pick", "own_scale", "in_2040", cap1(best_short)) + fold('<span class="fold-t">Show these figures as tables</span>', inner, cls="astable"))
            i = j; continue
        if b["t"] == "h" and b["n"] == 3:
            parts.append(f'<h3 id="{slug(b["text"])}">{inline(b["text"])}</h3>'); i += 1; continue
        parts.append(f'<p{lead_class(b["text"])}>{inline(b["text"])}</p>' if b["t"] == "p" else block_html(b)); i += 1
    pick = f"""<section class="sec rv" aria-labelledby="pick"><div class="wrap">
<span class="kicker">The findings</span><h2 id="pick">{esc(CFG["findings_heading"])}</h2>
<div class="panel fam-{FAM_OF['pick']}"><p class="tags"><span class="kicker pick">{esc(TIER_LABEL['winner'])}</span>{fchip(FAM_OF['pick'])}<span class="cast-flag">Not a published plan</span></p>
{"".join(parts)}
<a class="more" href="{href(BY['pick'])}">Read the full review of {esc(best_short)}{ic("arrow", "ic go-ic")}</a></div>
{film(cap1(best_short), "pick")}
</div></section>"""
    sb = S[CFG["cap_heading"]]
    sparts = "".join((f'<p class="statement">{inline(b["text"])}</p>' if k == 0 else block_html(b)) for k, b in enumerate(sb))
    safety = f"""<section class="sec rv" aria-labelledby="safety"><div class="wrap">
<h2 id="safety">{esc(CFG["cap_heading"])}</h2>
<div class="panel safety fam-{FAM_OF['safety_pick']}"><p class="tags"><span class="kicker safety">{esc(TIER_LABEL['safety_pick'])}</span>{fchip(FAM_OF['safety_pick'])}<span class="cast-flag">Not a published plan</span></p>
{sparts}
<a class="more" href="{href(BY['safety_pick'])}">Read the full review of {esc(cap_short)}{ic("arrow", "ic go-ic")}</a></div>
{film(cap1(cap_short), "safety-pick")}
</div></section>"""
    switch = f"""<section class="sec rv" aria-labelledby="you"><div class="wrap wide">
<span class="kicker">Try it</span><h2 id="you">What it means for someone like you</h2>
<p class="lede">Choose the household closest to yours and a growth world. For every plan you get what a year of income would feel like in today's dollars, and the multiple of today's income behind it: always a range, never a single number, with what sets each end of it.</p>
<div class="sw" id="switcher">
<fieldset><legend>Household</legend><div class="chips" role="radiogroup" aria-label="Household" data-ctl="cls"></div></fieldset>
<fieldset><legend>Growth world</legend><div class="chips" role="radiogroup" aria-label="Growth world" data-ctl="world"></div></fieldset>
<div class="sw-more"><div><label for="sw-measure">When</label><select id="sw-measure" data-ctl="measure"></select></div>
<div><label for="sw-scale">Size of each plan</label><select id="sw-scale" data-ctl="scale"></select></div></div>
<div id="sw-out" aria-live="polite"><noscript><p class="small">The switcher needs JavaScript. Every figure it shows is also on each plan's own page, in the same order.</p></noscript></div>
</div>
{fold('<span class="fold-t">Each household, every plan, every future, as tables</span>', household_cards(), cls="astable hh-fold")}
{film("What it means for someone like you", "switcher")}
</div></section>"""
    ru = [p for p in PLANS if p["tier"] == "runner_up"]
    runners = f"""<section class="sec rv" aria-labelledby="runners"><div class="wrap wide">
<span class="kicker">Close to our choice</span><h2 id="runners">Close alternatives</h2>
<ul class="cards">{"".join(runner_card(p, k) for k, p in enumerate(ru))}</ul>
{film("The runners-up", "runners-up")}
</div></section>"""
    chips = '<button type="button" class="chip" data-f="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" class="chip fam-{fid}" data-f="{fid}" aria-pressed="false">{ic(fid)}{esc(f["label"])}</button>' for fid, f in FAM.items())
    looked = [b for b in S["Every plan, side by side"] if b["t"] == "p" and b["text"].startswith("**Looked at")]
    contenders = f"""<section class="sec rv" id="contenders" aria-labelledby="rest"><div class="wrap wide">
<span class="kicker">Every plan</span><h2 id="rest">Every plan, side by side</h2>
<p>Every plan we tested, on one chart, and then one by one with the same facts for each.</p>
{scoreboard()}
<div class="filter" role="group" aria-label="Show" hidden data-js-only>{chips}</div>
<ul class="cards">{"".join(card(p, k) for k, p in enumerate(PLANS))}</ul>
<div class="looked">{render(looked)}</div>
{film("Every plan, and where it falls short", "contenders")}
</div></section>"""
    unknown = f"""<section class="sec rv" aria-labelledby="unknown"><div class="wrap">
<span class="kicker">The limits</span><h2 id="unknown">What we do not know</h2>
<div class="openq">{render(S["What we do not know"])}</div>
{film("What we do not know", "unknowns")}
</div></section>"""
    wb = blocks(load("what-we-got-wrong.md"))
    wpre, wsecs = sections(wb)
    first_p = [b for b in wpre if b["t"] == "p"][0]["text"]
    fs = re.split(r"(?<=[.?!])\s+", first_p.strip())
    keep = " ".join(s for s in fs if "below" not in s)   # the sentence pointing "below" belongs to the full page
    never = dict((h["text"], body) for h, body in wsecs).get("What has never been checked", [])
    wrong = f"""<section class="sec rv" aria-labelledby="wrong"><div class="wrap">
<span class="kicker">The corrections</span><h2 id="wrong">What we got wrong</h2>
<p>{inline(keep)}</p>
{('<h3>What has never been checked</h3>' + render(never)) if never else ''}
<a class="more" href="what-we-got-wrong.html">Read every correction{ic("arrow", "ic go-ic")}</a>
<a class="more" href="changelog.html">Every change, dated{ic("arrow", "ic go-ic")}</a>
{film("What we got wrong", "corrections")}
</div></section>"""
    fb = f'<section class="sec rv" aria-labelledby="feedback"><div class="wrap">{feedback_block("")}</div></section>'
    desc = re.sub(r"<[^>]+>", "", inline(q[0]["text"] + " " + "Every published plan, run through one model and held to one standard."))
    items = [("better-off", "Better off?"), ("why-our-choice", "Why our choice"), ("why", "Start here"), ("meet-the-plans-and-the-people", "The plans and the people"), ("five-futures-eight-households", "Futures and households"),
             ("better-off-but-no-higher-why-no-plan-moves-anyone-up", "Where you stand"), ("pick", "Our choice"), ("safety", "With a cap"),
             ("you", "Someone like you"), ("runners", "Close alternatives"), ("rest", "Every plan"), ("unknown", "What we do not know"), ("wrong", "What we got wrong"), ("feedback", "Feedback")]
    write("index.html", shell("", hero + better + intro + cast + fut + rank + pick + safety + switch + runners + contenders + unknown + wrong + fb, current="index.html", desc=desc, data_js=True, rail_items=items, body_class="home"))

# ------------------------------------------------------------------ switcher data (checked by the verifier)
def switcher_data():
    whens = []; widx = {}
    def w(s):
        if s not in widx: widx[s] = len(whens); whens.append(s)
        return widx[s]
    cells = {}; feels = {}; buys = {}
    usd = lambda v: f"${v:,.0f}"
    for p in PLANS:
        cells[p["id"]] = {}
        for sc in ("own_scale", "matched_scale"):
            o = p["outcomes"][sc]
            if "not_applicable" in o: continue
            cells[p["id"]][sc] = {}
            for wd in PACES:
                cells[p["id"]][sc][wd] = {}
                for k in CLASSES:
                    cells[p["id"]][sc][wd][k] = {}
                    for ms in ("in_2035", "in_2040", "worst_year_2028_40"):
                        c = o[wd]["classes"][k][ms]
                        base = f"site/outcomes/{p['id']}/{sc}/{wd}/classes/{k}/{ms}"
                        if c["low"]["key"] != base + "/low" or c["high"]["key"] != base + "/high": raise SystemExit(f"key pattern broken at {base}")
                        cells[p["id"]][sc][wd][k][ms] = [fmt(c["low"]["value"]), fmt(c["high"]["value"]), c["low"]["value"], c["high"]["value"], w(c["low_when"]), w(c["high_when"])]
                        fl = c.get("feels_like_dollars_a_year_2026")      # the same range in late-2026 dollars a year
                        if fl and fl["low"]["value"] is not None:
                            feels.setdefault(p["id"], {}).setdefault(sc, {}).setdefault(wd, {}).setdefault(k, {})[ms] = [usd(fl["low"]["value"]), usd(fl["high"]["value"])]
                        wb = c.get("what_it_buys_vs_2025")                  # and what it buys, shelf by shelf, at each end (2040 only)
                        if wb: buys.setdefault(p["id"], {}).setdefault(sc, {}).setdefault(wd, {})[k] = [[fmt(wb[e][s]["value"]) for s in ("goods_and_services", "housing", "ranked")] for e in ("low", "high")]
    worlds = {}
    for wd in PACES:
        m = META["worlds"][wd]
        worlds[wd] = {"label": m["label"], "short": SHORT_WORLD[wd], "facts": [
            ["Growth of about", fmt(m["growth_2030_40"]["value"], "pct"), m["growth_2030_40"]["key"], " a year from 2030 to 2040."],
            ["By 2040 about", fmt(m["displaced_share_of_workforce_2040"]["value"], "pct"), m["displaced_share_of_workforce_2040"]["key"], " of today's workforce has been displaced."]]}
    unit = "Each figure is real income as a multiple of that same household's income in 2025. One means no change."
    D = {"classes": {k: {"label": v["label"], "definition": v["definition"]} for k, v in META["classes"].items()},
         "worlds": worlds,
         "measures": {"in_2040": {"label": "In 2040", "explain": unit}, "in_2035": {"label": "In 2035", "explain": unit},
                      "worst_year_2028_40": {"label": "The worst year between 2028 and 2040", "explain": unit}},
         "scales": {"own_scale": {"label": "As we ran it", "explain": ""}, "matched_scale": {"label": "Resized to pay what Plan A pays", "explain": META["matched_scale"]["rule"]}},
         "tiers": {"winner": TIER_LABEL["winner"], "safety_pick": TIER_LABEL["safety_pick"], "runner_up": "Close alternatives", "also_ran": TIER_LABEL["also_ran"], "no_plan": TIER_LABEL["no_plan"]},
         "families": {fid: {"label": f["label"]} for fid, f in FAM.items()},
         "plans": [{"id": p["id"], "tier": p["tier"], "fam": FAM_OF[p["id"]], "short": short_name(p), "page": href(p)} for p in PLANS],
         "na": {p["id"]: p["outcomes"]["matched_scale"]["not_applicable"] for p in PLANS if "not_applicable" in p["outcomes"]["matched_scale"]},
         "whens": whens, "cells": cells, "feels": feels, "buys": buys,
         "buys_note": "What it buys in 2040, against what the 2025 income bought: goods and services, ordinary housing, and ranked things (the house in the good school district), at the low and the high end.",
         "today": {k: usd(RESJ["site"]["feels_like_2026"]["base_2025_income_in_2026_dollars"][k]) for k in CLASSES if k in RESJ["site"]["feels_like_2026"]["base_2025_income_in_2026_dollars"]},
         "today_text": {k: list(FY_TODAY[k]) for k in CLASSES if k in FY_TODAY},      # the household cards' wording, where "today" is not this person's own pay
         "feels_note": "Feels like: what a year's income would buy, in late-2026 dollars, of the mix of things the household buys now.",
         "note": "Each bar runs from the lowest to the highest result across every variant we ran. We do not report a middle, because we do not know the odds. The scale is logarithmic, so equal steps are equal multiples."}
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    open(os.path.join(OUT, "assets", "switcher-data.js"), "w").write("window.SWITCHER_DATA=" + json.dumps(D, separators=(",", ":"), ensure_ascii=False) + ";\n")

# ------------------------------------------------------------------ the other pages
# Dense blocks that sit behind a fold on the article pages: section heading -> rules.
#   ("all",)                      the whole section, behind its own heading
#   ("list", title)               the first list in the section
#   ("boldparas", title)          the longest run of paragraphs that each open with a bold name
ARTICLE_FOLDS = {
    "how-we-tested.html": {"What we looked at and did not enter": [("list", "The families we searched again"), ("boldparas", "Every proposal we looked at and did not test, and why")]},
    "for-experts.html": {"Where each claim lives": [("all",)], "Shortcuts taken for this site's figures": [("all",)], "Figures": [("all",)]},
}
def apply_folds(body, rules, ids):
    """Returns (html, fold_all). Blocks keep their order; a fold only wraps them."""
    kinds = {r[0]: r for r in rules}
    run = []
    if "boldparas" in kinds:
        best = []; cur = []
        for k, b in enumerate(body):
            if b["t"] == "p" and b["text"].startswith("**"): cur.append(k)
            else:
                if len(cur) > len(best): best = cur
                cur = []
        if len(cur) > len(best): best = cur
        run = best if len(best) >= 4 else []
    out = []; done_list = False; k = 0
    while k < len(body):
        b = body[k]
        if run and k == run[0]:
            seg = body[run[0]:run[-1] + 1]
            out.append(fold(f'<span class="fold-t">{esc(kinds["boldparas"][1])}</span>', render(seg, ids), leadins(seg, limit=3))); k = run[-1] + 1; continue
        if "list" in kinds and not done_list and b["t"] in ("ul", "ol"):
            out.append(fold(f'<span class="fold-t">{esc(kinds["list"][1])}</span>', block_html(b, ids))); done_list = True; k += 1; continue
        out.append(block_html(b, ids)); k += 1
    return "\n".join(out), "all" in kinds
def article(rel_md, out, title_kicker, film_title, fid, current, inject=None, extra_class=""):
    ids = set(); bs = blocks(load(rel_md)); h1 = bs[0]; pre, secs = sections(bs[1:])
    rules = ARTICLE_FOLDS.get(out, {})
    toc = []; out_secs = []
    for h, body in secs:
        hh = block_html(h, ids); toc.append((h["id"], inline(h["text"])))
        for b in body:
            if b["t"] == "table": b["cls"] = "prose-table"
        inner, all_ = apply_folds(body, rules.get(h["text"], []), ids)
        out_secs.append(f'<section class="rv" aria-labelledby="{h["id"]}">' + (fold(hh, inner, leadins(body, limit=4), cls="sec-fold") if all_ else f"{hh}\n{inner}") + "</section>")
        if inject and h["text"] in inject:
            for iid, ititle, ihtml in inject[h["text"]]:
                toc.append((iid, esc(ititle))); hh2 = f'<h2 id="{iid}">{esc(ititle)}</h2>'
                all2 = any(r[0] == "all" for r in rules.get(ititle, []))
                out_secs.append(f'<section class="rv" aria-labelledby="{iid}">' + (fold(hh2, ihtml, cls="sec-fold") if all2 else hh2 + ihtml) + "</section>")
    lead = "".join((f'<p class="verdict">{inline(b["text"])}</p>' if k == 0 and b["t"] == "p" else block_html(b, ids)) for k, b in enumerate(pre))
    body = f"""<article class="article {extra_class}">
<header class="page-head"><div class="wrap">
<p class="crumb"><a href="index.html">The review</a></p>
<span class="kicker">{esc(title_kicker)}</span>
<h1>{inline(h1['text'])}</h1>
{AUDIO_PLACE}
{lead}
{film(film_title, fid)}
</div></header>
<div class="wrap">{"".join(out_secs)}</div></article>"""
    first_p = next((b["text"] for b in bs[1:] if b["t"] == "p"), "")
    write(out, shell(h1["text"], body, current=current, desc=re.sub(r"<[^>]+>", "", inline(first_p))[:300], rail_items=toc))

# The model's figures that show only what the site reviews. Three more exist (regret by plan, the displaced worker under
# every plan, the bottom half's share under every plan); they are not shown on the site.
FIGURES = [  # file, caption, alt text (no figures quoted: the numbers live in the technical write-up)
    ("fig1_growth.png", "Growth. United States output in three worlds beside the authors' own model, and output growth on the machine path of Plan A (AI Futures Project) at different substitution elasticities.", "Two line charts: output over time in three worlds, and yearly output growth for several elasticities."),
    ("fig2_permits.png", "Permits. Permit revenue as a share of output at three build lags beside the authors' model, and revenue against the tightness of the cap.", "Two line charts: permit revenue as a share of output by year, and revenue plotted against the cap on machine growth."),
    ("fig3_inequality_history.png", "History. The income shares of the top 0.1 percent, the top 1 percent and the bottom half in the measured record, with the model's Plan A outcomes marked.", "Three line charts of historical income shares, each with a cluster of marked model outcomes at the right-hand end."),
    ("fig4_fiscal.png", "Fiscal. The Plan A budget on the authors' numbers, and the yearly cost of a wage bridge against the permit money available.", "Two line charts: the components of the Plan A budget over time, and the yearly cost of a wage bridge at several replacement rates."),
    ("fig5_robustness.png", "Robustness. Which assumptions move the check in the explosive growth world, which is taken from the Plan A authors' model, and the spread across random draws of all of them. Drawn in dollars, which the site no longer quotes.", "A bar chart ranking assumptions by how far each moves the result, and a histogram of results across random draws."),
    ("fig9_price_paid.png", "What a stake costs its owners, bought early and bought once the world is known.", "Two bar charts comparing the cost of an ownership stake taken early with the cost of the same stake taken late, in each world."),
    ("fig10_leakage_curves.png", "How much escapes: the share of a tax left uncollected as the rate rises, and the share of new machines built off the books as permits get dearer.", "Three line charts of leakage in low, central and high cases, rising with the tax rate or the permit price."),
    ("fig11_offbook_fleet.png", "The off-book share of the machine stock over time, at three speeds of uncapped growth.", "Three line charts of the share of machines hidden from the cap, rising over time in low, central and high cases."),
    ("fig12_break_even.png", "Break-even: how much of a tax on capital income can go uncollected before Plan A draws level with a tax of the same size.", "Two grouped bar charts of the share of a tax that could go uncollected before Plan A draws level, under four combinations of assumptions."),
]
def png_size(f):
    import struct
    with open(os.path.join(PAPER, "figures", f), "rb") as fh: head = fh.read(24)
    return struct.unpack(">II", head[16:24])
def code_block():
    """The Code link: code_url from site.config.json, or its placeholder with a visible note while the repository is not public."""
    url = CFG.get("code_url"); href_ = url or CFG["code_url_placeholder"]
    note = "" if url else ' <span class="small">(repository not public yet)</span>'
    return (f'<div class="dl"><p><a class="btn" href="{esc(href_)}" rel="noopener">Code</a>{note}</p>'
            f'<p>The model, the results file, this site\'s generator and its verifier, in one repository. Instructions are in &ldquo;Run it&rdquo; above.</p>'
            f'<p><a class="more" href="technical.html">Read the technical write-up{ic("arrow", "ic go-ic")}</a></p></div>')
def experts():
    figs = '<ul class="figs">' + "".join(f'<li><figure><a href="figures/{f}"><img src="figures/{f}" alt="{esc(alt)}" loading="lazy" width="{png_size(f)[0]}" height="{png_size(f)[1]}"></a><figcaption>{esc(cap)}</figcaption></figure></li>' for f, cap, alt in FIGURES) + "</ul>" + \
        '<p class="small">These are the model\'s figures, drawn by the model code. Some are drawn in dollars or come from earlier rounds of work, and the site no longer quotes those figures; read them with the corrections page open.</p>'
    inject = {"Run it": [("code", "Code and technical write-up", code_block()), ("figures", "Figures", figs)]}
    article("for-experts.md", "for-experts.html", "The weeds", "For experts", "experts", "for-experts.html", inject=inject)

def technical_page():
    """The technical write-up, from paper/TECHNICAL.md: contents from its h2s, a crumb to For experts, no listen player
    (it is long and technical; build_audio.py leaves it out). Markers render as on every other page."""
    md = open(TECHNICAL_MD).read()
    md = md.replace("%%SITE_NAME%%", CFG["site_name"]).replace("%%BYLINE%%", CFG["byline"])
    ids = set(); bs = blocks(stash_markers(md))
    k = next((i for i, b in enumerate(bs) if b["t"] == "h" and b["n"] == 1), None)   # the first h1 is the title
    if k is not None: h1 = bs[k]["text"]; rest = bs[:k] + bs[k + 1:]
    else: h1 = "The technical write-up"; rest = bs
    toc = []; parts = []
    for b in rest:
        if b["t"] == "table": b["cls"] = "prose-table"
        parts.append(block_html(b, ids))
        if b["t"] == "h" and b["n"] == 2: toc.append((b["id"], inline(b["text"])))
    tochtml = '<ul class="toc">' + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc) + "</ul>"
    body = f"""<article class="article paper">
<header class="page-head"><div class="wrap">
<p class="crumb"><a href="index.html">The review</a> / <a href="for-experts.html">For experts</a></p>
<span class="kicker">The technical write-up</span>
<h1>{inline(h1)}</h1>
<p class="small">This states the model as it is now. Its history is in the changelog (<code>CHANGELOG.md</code> in the repository; changes to these pages are on <a href="changelog.html">the changelog page</a>).</p>
{('<nav aria-label="Sections of the write-up">' + tochtml + '</nav>') if toc else ''}
</div></header>
<div class="wrap">{"".join(parts)}</div></article>"""
    title = re.sub(r"<[^>]+>", "", inline(h1))
    write("technical.html", shell(title, body, current="for-experts.html", desc="The technical write-up behind the review: the model, its equations and its parameters, as they are now.", rail_items=None, audio=False))

def feedback_page():
    t = load("for-experts.md"); t = t[t.index("## What we most want attacked"):]
    wb = blocks(wording.apply_first_mentions(t, NAMES)); _, secs = sections(wb)   # this page shows one section alone, so each plan gets its full name again
    S = {h["text"]: body for h, body in secs}
    attacked = render(S.get("What we most want attacked", []))
    fp = fund_paragraph()
    fund = f'<section class="rv fund-sec" aria-labelledby="fund"><h2 id="fund">{esc(CFG["fund_heading"])}</h2><p>{fp}</p></section>' if fp else ""
    body = f"""<article class="article">
<header class="page-head"><div class="wrap">
<p class="crumb"><a href="index.html">The review</a></p>
<span class="kicker">Feedback</span>
<h1>Tell us what we got wrong</h1>
{AUDIO_PLACE}
<p class="verdict">We would rather be corrected than believed.</p>
</div></header>
<div class="wrap">
<section aria-label="How to send a correction">{feedback_block("", heading=False)}</section>
<section class="rv" aria-labelledby="attack"><h2 id="attack">What we most want attacked</h2><div class="openq">{attacked}</div></section>
{fund}
</div></article>"""
    write("feedback.html", shell("Feedback", body, current="feedback.html", desc="How to send a correction, and what we most want attacked."))

def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))
    for f in ("site.css", "site.js", "audio.js", "personal.js"): shutil.copy(os.path.join(HERE, "static", f), os.path.join(OUT, "assets", f))
    os.makedirs(os.path.join(OUT, "figures"))
    for f, _, _ in FIGURES: shutil.copy(os.path.join(PAPER, "figures", f), os.path.join(OUT, "figures", f))
    switcher_data()
    home()
    for i, p in enumerate(PLANS): plan_page(p, i)
    article("how-we-tested.md", "how-we-tested.html", "The method", "How we tested", "method", "how-we-tested.html")
    article("what-we-got-wrong.md", "what-we-got-wrong.html", "The corrections", "What we got wrong", "corrections", "what-we-got-wrong.html")
    article("changelog.md", "changelog.html", "The record", "Changelog", "changelog", "changelog.html")
    experts()
    technical_page()
    feedback_page()
    manifest = {"pages": sorted(WRITTEN), "content_source": {"index.html": "home.md", "how-we-tested.html": "how-we-tested.md", "what-we-got-wrong.html": "what-we-got-wrong.md", "changelog.html": "changelog.md", "for-experts.html": "for-experts.md",
                "technical.html": os.path.relpath(TECHNICAL_MD, CONTENT), **{p["page"][:-3] + ".html": p["page"] for p in PLANS}},
                "not_number_checked": [], "no_audio": ["technical.html"],
                "digits_allowed": {"technical.html": "the technical write-up states parameters and equations with free digits; its markers are still checked"}}
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
    total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
    print(f"built {len(WRITTEN)} pages into {OUT} | total {total/1e6:.2f} MB")

if __name__ == "__main__":
    main()
