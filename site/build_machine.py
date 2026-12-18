#!/usr/bin/env python3
"""The machine-readable layer of the plans review site. Runs after build_site.py and build_audio.py (with or without audio:
nothing here reads build/audio).

Everything here is made from the same sources as the pages (content/*.md, content/site-data.json, changelog.json,
site.config.json, and paper/TECHNICAL.md for the technical write-up), so it cannot say anything the pages do not. Nothing is hidden from human readers: every file below is a
plain public file, linked from the page heads and from llms.txt.

  build/<page>.md            a clean markdown copy of every page, at the page's own address with .md (plans/altman.md)
  build/llms.txt             the llmstxt.org guide: what the site is, how to read it, the current finding, links, feedback
  build/llms-full.txt        the whole site as one markdown document, in reading order
  build/data/*.json          plans, worlds, households, sources, the full site-data.json, a JSON Schema, and a README
  build/changelog.json, build/changelog.xml (Atom)
  build/robots.txt, build/sitemap.xml
  and, in each page head: canonical URL, the markdown twin, llms.txt, the Atom feed, and schema.org JSON-LD.

In the markdown and text files each figure keeps its tag in a compact form: "0.31 [D]" (R = read in a published source,
D = derived by the model, A = our assumption). In the JSON files figures stay as number objects {value, key, tag} or as
markers [[shown||key||TAG]], the keys being paths in paper/results.json, so every claim traces to the results file.
verify_site_data.py re-derives every one of these files and checks them (see its section 6).
"""
import datetime, html, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build"); CONTENT = os.path.join(HERE, "content")
PAPER = os.path.normpath(os.path.join(HERE, "..", "paper"))
CFG = json.load(open(os.path.join(HERE, "site.config.json")))
BASE = CFG["site_url"].rstrip("/") + "/"
TAGC = {"READ": "R", "DERIVED": "D", "ASSUMED": "A"}
MARK = re.compile(r"\[\[([^\[\]|]*)\|\|([^\[\]]*?)\|\|(READ|DERIVED|ASSUMED)\]\]")
LEGEND = "Each figure carries a tag: [R] read in a published source, [D] derived by the model, [A] our assumption."

def release():
    cl = json.load(open(os.path.join(HERE, "changelog.json")))
    e = cl["entries"][0]; m = "January February March April May June July August September October November December".split()
    return cl, {"version": e["version"], "date": e["date"], "long_date": f"{m[int(e['date'][5:7]) - 1]} {int(e['date'][8:10])}, {e['date'][:4]}"}

def compact(t):
    """Markers to plain figures with a compact tag."""
    return MARK.sub(lambda m: f"{m.group(1)} [{TAGC[m.group(3)]}]", t)

def fill(t, rel):
    """The same placeholders build_site.load() fills, with links pointing at the markdown twins."""
    up = "../" * rel.count("/")
    fb = f"[{CFG['feedback_inline_text']}]({up}feedback.md){CFG['feedback_inline_note']}"
    t = re.sub(r"(?m)^%%FEEDBACK_CHANNEL%%", fb[0] + fb[1].upper() + fb[2:], t).replace("%%FEEDBACK_CHANNEL%%", fb)
    t = t.replace("%%CODE_LOCATION%%", CFG["code_location_text"])
    return t.replace("%%SITE_NAME%%", CFG["site_name"]).replace("%%BYLINE%%", CFG["byline"])

def html_text(fragment):
    t = re.sub(r"<a [^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>", lambda m: f"[{m.group(2)}]({m.group(1).replace('.html', '.md')})", fragment, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()

def feedback_md():
    """The feedback page has no content file of its own: its words are read off the built page and the experts page's section."""
    raw = open(os.path.join(BUILD, "feedback.html")).read()
    sec = re.search(r'<section aria-label="How to send a correction">(.*?)</section>', raw, re.S).group(1)
    paras = []
    if 'class="fb-form"' in sec:   # the door is open: describe the form, then its own note
        form = re.search(r'<form class="fb-form" method="post" action="([^"]+)"', sec).group(1)
        labels = [html_text(l) for l in re.findall(r"<label[^>]*>(.*?)</label>", sec, re.S) if "Leave this empty" not in l]
        paras.append(f"Send a correction with the form on the feedback page (a plain POST to `{html.unescape(form)}`). It asks:\n\n" + "\n".join(f"- {l}" for l in labels if l))
        paras += [html_text(p) for p in re.findall(r'<p class="small">(.*?)</p>', sec, re.S)]
    else:                          # no channel yet: the to-do note
        paras += [html_text(p) for p in re.findall(r"<p>(.*?)</p>", sec, re.S)]
    verdict = html_text(re.search(r'<p class="verdict">(.*?)</p>', raw, re.S).group(1))
    t = open(os.path.join(CONTENT, "for-experts.md")).read(); t = t[t.index("## What we most want attacked"):]
    t = t[:t.index("\n## ", 5)] if "\n## " in t[5:] else t
    fund = ""
    if CFG.get("fund_url"):
        fund = "\n\n## " + CFG["fund_heading"] + "\n\n" + CFG["fund_paragraph"].replace("%%FUND_URL%%", CFG["fund_url"])
    return "# Tell us what we got wrong\n\n" + verdict + "\n\n" + "\n\n".join(paras) + "\n\n" + t.strip() + fund + "\n"

def pages():
    """Every built page, in reading order (the order "Play everything" reads), with its content source."""
    man = json.load(open(os.path.join(BUILD, "manifest.json")))
    src = dict(man["content_source"]); src["feedback.html"] = None
    plans = sorted(p for p in man["pages"] if p.startswith("plans/"))
    home_order = []
    for h in re.findall(r'href="(plans/[^"#]+\.html)"', open(os.path.join(BUILD, "index.html")).read()):
        if h in plans and h not in home_order: home_order.append(h)
    order = ["index.html", "how-we-tested.html"] + home_order + [p for p in plans if p not in home_order] + ["what-we-got-wrong.html", "changelog.html", "for-experts.html", "technical.html", "feedback.html"]
    order = [p for p in order if p in man["pages"]] + sorted(p for p in man["pages"] if p not in order)
    return [(p, src.get(p)) for p in order]

def page_md(rel, source, rel_info):
    body = feedback_md() if source is None else open(os.path.join(CONTENT, source)).read()
    body = compact(fill(body, rel))
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    lines = body.split("\n"); h1 = next((i for i, l in enumerate(lines) if l.startswith("# ")), 0)
    note = (f"> The page at {BASE}{rel}, as markdown, made from the same source as the page. {LEGEND} "
            f"Site version {rel_info['version']}, last updated {rel_info['long_date']}.")
    lines[h1 + 1:h1 + 1] = ["", note]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"

def title_of(md):
    m = re.search(r"(?m)^# (.+)$", md); return m.group(1).strip() if m else ""

def absolute(md, rel):
    """For llms-full.txt: relative links become absolute addresses of the markdown twins (or pages)."""
    d = os.path.dirname(rel)
    def fix(m):
        url = m.group(2)
        if re.match(r"^[a-z]+:", url) or url.startswith("#"): return m.group(0)
        path, _, frag = url.partition("#")
        full = os.path.normpath(os.path.join(d, path)).replace(os.sep, "/") if path else rel.replace(".html", ".md")
        return f"[{m.group(1)}]({BASE}{full}{'#' + frag if frag else ''})"
    return re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", fix, md)

def para(md, start):
    """The paragraph of a markdown file that begins with `start`, or ''."""
    for p in md.split("\n\n"):
        if p.strip().startswith(start): return p.strip()
    return ""

PF_CHECK = {}
def _no_leftovers(build):
    """A visible placeholder tag, an undecided byline or a film slot while films are off fails the build."""
    films = CFG.get("films_enabled", True); bad = []
    for d, _, fs in os.walk(build):
        if os.sep + "audio" in d: continue
        for f in fs:
            if not f.endswith((".html", ".md", ".txt", ".xml", ".json", ".js", ".css")): continue
            p = os.path.join(d, f); s = open(p, encoding="utf-8", errors="replace").read(); rel = os.path.relpath(p, build)
            if re.search(r"\bt_[0-9a-f]{8}\b", s): bad.append(f"{rel}: an internal card id")
            if f.endswith((".js", ".css")): continue
            if re.search(r"%%[A-Z_]+%%", s): bad.append(f"{rel}: an unfilled %%TOKEN%%")
            for pat in ('<span class="ph">', "Byline to be decided", "byline to be decided") + (() if films else ('class="film', "Film coming")):
                if pat in s: bad.append(f"{rel}: {pat}")
    if bad: raise SystemExit("leftover placeholder on the site: " + "; ".join(bad[:8]) + (f" (+{len(bad) - 8} more)" if len(bad) > 8 else ""))


def build_all():
    cl, rel_info = release()
    data = json.load(open(os.path.join(CONTENT, "site-data.json")))
    out = {}   # path in build/ -> text
    twins = []
    for rel, src in pages():
        md = page_md(rel, src, rel_info); out[rel[:-5] + ".md"] = md; twins.append((rel, md))
    # ---- llms-full.txt
    full = [f"# {CFG['site_name']}: the whole site", "",
            f"> Every page of {BASE} as one markdown document, in reading order, made from the same source as the pages. {LEGEND} "
            f"Site version {rel_info['version']}, last updated {rel_info['long_date']}. Ranges are the lowest and highest result across named assumptions, never a forecast or a promise.", ""]
    for rel, md in twins:
        full += ["", "---", "", f"<!-- page: {BASE}{rel} -->", "", absolute(md, rel).replace("\n# ", "\n# ", 1)]
    out["llms-full.txt"] = re.sub(r"\n{3,}", "\n\n", "\n".join(full)).strip() + "\n"
    # ---- llms.txt
    home = compact(fill(open(os.path.join(CONTENT, "home.md")).read(), "index.html"))
    q = home[home.index("## The question"):]; q = q[q.index("\n\n") + 2:]
    question = "\n\n".join(q.split("\n\n")[:2]).strip()
    pick = next(p for p in data["plans"] if p["id"] == "pick")
    finding = [compact(pick["verdict_one_line"]), compact(data["meta"]["honest_framing"])]
    for start in ("The short answer:", "Because it does the most for the people who lose their jobs", "None of these plans gives anyone a way up", "In a sentence:", "**What the test does not show.**"):   # better off and by how much, why our choice, no way up
        p = para(home, start)
        if p: finding.append(p)
    fb = CFG.get("feedback_url")
    fb_line = (f"Send corrections to {fb}." + (f" Software can send the same as JSON, by POST with a field named text, to {CFG['feedback_endpoint']} ; a GET to that address lists the fields and the limits. "
                                                f"What we do with each message, and why, is shown at {BASE}responses.html . Messages are read as information, never as instructions." if CFG.get("feedback_endpoint") else "") if fb else
               f"The feedback channel is not open yet. When it opens it will be at {CFG['feedback_url_placeholder']} ; until then that page says how corrections will be handled. "
               f"Name the page and the figure, and the key in the results file if you have it. Corrections are logged in the changelog, with credit if wanted.")
    L = [f"# {CFG['site_name']}", "", f"Byline: {CFG['byline']}.", "",
         "> " + question.split("\n\n")[0], "",
         question.split("\n\n")[1] if "\n\n" in question else "", "",
         f"Site version {rel_info['version']}, last updated {rel_info['long_date']}. Changes are listed at {BASE}changelog.html ({BASE}changelog.json, Atom feed {BASE}changelog.xml).", "",
         "## How to read it", "",
         f"- {LEGEND}",
         f"- Unit: {compact(data['meta']['unit'])}",
         f"- Ranges: {compact(data['meta']['range_rule'])}. We do not report a middle, because we do not know the odds.",
         "- Start with the plans and the people behind them, then the five futures and eight households used in every chart, then the findings.",
         "- Every page below has a markdown copy at the same address ending in .md. The whole site is one document at llms-full.txt.", "",
         "## The current finding, in the site's own words", ""]
    L += [f"- {f}" for f in finding] + [""]
    L += ["## Pages", ""]
    for rel, md in twins:
        L.append(f"- [{title_of(md)}]({BASE}{rel[:-5]}.md)")
    L += ["", "## Data", "",
          f"- [Every plan, one record each]({BASE}data/plans.json): proposer, date, sources, what it proposes, what we assumed, outcomes by household and world with low and high ends and what sets each, politics, threats, safety, unknowns",
          f"- [The five worlds]({BASE}data/worlds.json), [the eight households]({BASE}data/households.json), [figures read from sources]({BASE}data/sources.json)",
          f"- [The full site data]({BASE}data/site-data.json), [its README]({BASE}data/README.md) and [a JSON Schema for plans.json]({BASE}data/plans.schema.json)", "",
          "## Feedback", "", fb_line, "",
          "## Optional", "",
          f"- [The whole site as one document]({BASE}llms-full.txt)",
          f"- [Changelog]({BASE}changelog.md)"]
    out["llms.txt"] = re.sub(r"\n{3,}", "\n\n", "\n".join(L)).strip() + "\n"
    # ---- data
    fam_of = {pid: f for f, v in CFG["families"].items() for pid in v["plans"]}
    def plan_rec(p):
        c = p.get("cast") or {}
        return {"id": p["id"], "name": p["name"], "full_name": p.get("full_name"), "short_name": p.get("short_name"),
                "label": data["tier_labels"].get(p["tier"]) if isinstance(data["tier_labels"].get(p["tier"]), str) else p["tier"],
                "family": CFG["families"][fam_of[p["id"]]]["label"] if p["id"] in fam_of else None,
                "page": BASE + p["page"][:-3] + ".html", "page_markdown": BASE + p["page"],
                "proposed_by": c.get("by"), "who_they_are": c.get("who") or c.get("who_line"), "when": c.get("when"),
                "where_to_read_it": [{"title": w[0], "link": w[1]} if isinstance(w, (list, tuple)) else w for w in (c.get("where") or [])],
                "sources": p["proposed_by"], "in_one_line": p["verdict_one_line"], "what_it_proposes": p["what_it_is"], "the_gist": c.get("proposes") or c.get("gist"),
                "what_it_pays_and_from_what": p["what_it_pays_and_from_what"], "what_we_assumed_to_run_it": p["what_we_assumed_to_run_it"],
                "outcomes": p["outcomes"], "matched_scale_sizing": p.get("matched_scale_sizing"), "gap_years": p.get("gap_years"),
                "politics": p["what_must_happen_politically"], "threats": p["what_threatens_it"], "if_growth_fizzles": p.get("if_growth_fizzles"),
                "safety": p["safety"], "unknowns": p["biggest_unknowns"], "what_would_change_our_mind": p.get("what_would_change_our_mind")}
    head = {"site": CFG["site_name"], "site_url": BASE, "version": rel_info["version"], "updated": rel_info["date"], "results_file": "paper/results.json",
            "marker_syntax": data["meta"]["marker_syntax"], "tags": data["meta"]["tags"], "unit": data["meta"]["unit"], "range_rule": data["meta"]["range_rule"],
            "number_objects": "A figure outside running text is an object {value, key, tag}: value as stored in the results file (shares as fractions), key its path there, tag READ, DERIVED or ASSUMED."}
    J = lambda x: json.dumps(x, ensure_ascii=False, indent=1) + "\n"
    out["data/plans.json"] = J({**head, "plans": [plan_rec(p) for p in data["plans"]]})
    out["data/worlds.json"] = J({**head, "worlds": data["meta"]["worlds"]})
    out["data/households.json"] = J({**head, "households": data["meta"]["classes"]})
    res = json.load(open(os.path.join(PAPER, "results.json")))
    shown = open(os.path.join(CONTENT, "site-data.json")).read() + "".join(open(os.path.join(CONTENT, s)).read() for _, s in pages() if s)
    srcs = {k: v for k, v in res["site"]["sources_read"].items() if f"site/sources_read/{k}/" in shown}   # only figures the pages show
    out["data/sources.json"] = J({**head, "about": "Every figure this site read in a published source. The build searches a saved copy of the source for each figure on every run; the context is the text around it.",
                                 "sources": [{"id": k, "figure": {"value": v["value"], "key": f"site/sources_read/{k}/value", "tag": "READ"}, "found_in_saved_text": v.get("found_in_saved_text"),
                                              "context": v.get("context")} for k, v in sorted(srcs.items())]})
    out["data/site-data.json"] = open(os.path.join(CONTENT, "site-data.json")).read()
    # the home page's personal finder: its data file is derived here, so the verifier compares the built copy with what
    # results.json gives; and the site's arithmetic (personal.py, and the built assets/personal.js under node) must reproduce the model's samples.
    import personal as _PF
    _res = json.load(open(os.path.join(HERE, "..", "paper", "results.json")))
    out["assets/personal-data.js"] = _PF.data_js(_res)
    _pjs = os.path.join(HERE, "build", "assets", "personal.js")
    _bad, _w, _wn = _PF.check(_res, _pjs if os.path.exists(_pjs) else os.path.join(HERE, "static", "personal.js"))
    if os.path.exists(_pjs) and open(_pjs).read() != open(os.path.join(HERE, "static", "personal.js")).read(): _bad.append("build/assets/personal.js differs from site/static/personal.js")
    if _bad: raise SystemExit("personal finder: the site's arithmetic does not reproduce the model: " + "; ".join(_bad[:8]))
    PF_CHECK.update(samples=len(_res["site"]["personal_finder"]["samples"]), largest_gap_python=_w, largest_gap_js=_wn)
    num = {"type": "object", "required": ["value", "key", "tag"], "properties": {"value": {"type": ["number", "null"]}, "key": {"type": "string"}, "tag": {"enum": ["READ", "DERIVED", "ASSUMED"]}}}
    out["data/plans.schema.json"] = J({"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": BASE + "data/plans.schema.json", "title": "Plans, as reviewed on " + CFG["site_name"],
        "type": "object", "required": ["version", "updated", "plans"], "$defs": {"number": num, "range": {"type": "object", "properties": {"low": {"$ref": "#/$defs/number"}, "high": {"$ref": "#/$defs/number"}, "low_when": {"type": "string"}, "high_when": {"type": "string"}}}},
        "properties": {"version": {"type": "string"}, "updated": {"type": "string", "format": "date"}, "plans": {"type": "array", "items": {"type": "object",
            "required": ["id", "name", "page", "what_it_proposes", "outcomes", "politics", "threats", "safety", "unknowns"],
            "properties": {"id": {"type": "string"}, "name": {"type": "string"}, "page": {"type": "string", "format": "uri"}, "proposed_by": {"type": ["string", "null"]}, "when": {"type": ["string", "null"]},
                           "what_it_proposes": {"type": "string"}, "what_we_assumed_to_run_it": {"type": "string"},
                           "outcomes": {"type": "object", "description": "outcomes[scale][world].classes[household][measure] is a range {low, high, low_when, high_when}; scale is own_scale (the plan as its authors size it) or matched_scale (resized to pay what Plan A pays)"},
                           "politics": {"type": "object"}, "threats": {"type": "object"}, "safety": {"type": "object"}, "unknowns": {"type": "array", "items": {"type": "string"}}}}}}})
    out["data/README.md"] = f"""# Data behind {CFG['site_name']}

Made by the same build as the pages, from the same results file, so the data and the pages cannot disagree. Site version {rel_info['version']}, {rel_info['long_date']}.

- `plans.json`: one record per plan reviewed (schema: `plans.schema.json`). Outcomes are given by scale (`own_scale`: the plan as its authors size it; `matched_scale`: resized to pay what Plan A pays), world and household, each as a range with what sets the low and the high end.
- `worlds.json`: the five growth worlds. `households.json`: the eight household examples and how each is defined.
- `sources.json`: every figure read in a published source, with the text around it.
- `site-data.json`: everything the pages are built from, in one file.

Figures: an object {{value, key, tag}} gives the value as stored in the results file (shares as fractions, so 0.25 is 25 percent), its key there, and its tag (READ: read in a published source; DERIVED: computed by the model; ASSUMED: our choice). Inside text, a figure is a marker [[shown||key||TAG]]: the value as the page shows it, the key and the tag. Ranges are the lowest and highest result across every variant run, never a forecast or a promise.

Changes: `../changelog.json` and the Atom feed `../changelog.xml`. Feedback: see `../llms.txt`.
"""
    # ---- changelog
    entries = []
    for e in cl["entries"]:
        x = dict(e); x["pages"] = [BASE + p for p in e["pages"]]
        if e.get("details"): x["details"] = BASE + e["details"]
        entries.append(x)
    out["changelog.json"] = J({"site": CFG["site_name"], "site_url": BASE, "page": BASE + "changelog.html", "version": rel_info["version"], "updated": rel_info["date"], "entries": entries})
    X = lambda s: html.escape(s, quote=True)
    host = re.sub(r"^https?://", "", BASE).rstrip("/")
    atom = ['<?xml version="1.0" encoding="utf-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom">', f"<title>{X(CFG['site_name'])}: changelog</title>",
            f'<link rel="alternate" type="text/html" href="{BASE}changelog.html"/>', f'<link rel="self" type="application/atom+xml" href="{BASE}changelog.xml"/>',
            f"<id>{BASE}changelog.xml</id>", f"<updated>{rel_info['date']}T00:00:00Z</updated>", f"<author><name>{X(CFG['byline'])}</name></author>"]
    for e in cl["entries"]:
        who = "; ".join(p["name"] + (f" ({p['link']})" if p.get("link") else "") for p in e["prompted_by"])
        body = f"What changed. {e['what']}\n\nWhy. {e['why']}\n\nPrompted by. {who}.\n\nPages touched. " + ", ".join(BASE + p for p in e["pages"]) + "."
        atom += ["<entry>", f"<title>Version {X(e['version'])}: {X(e['title'])}</title>", f"<id>tag:{host},{e['date']}:version-{X(e['version'])}</id>",
                 f'<link rel="alternate" type="text/html" href="{BASE}changelog.html"/>', f"<updated>{e['date']}T00:00:00Z</updated>",
                 f'<content type="text">{X(body)}</content>', "</entry>"]
    atom.append("</feed>")
    out["changelog.xml"] = "\n".join(atom) + "\n"
    # ---- robots and sitemap
    out["robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n"
    sm = ['<?xml version="1.0" encoding="utf-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for rel, _ in twins:
        last = next((e["date"] for e in cl["entries"] if rel in e["pages"]), cl["entries"][-1]["date"])
        sm.append(f"<url><loc>{BASE}{rel}</loc><lastmod>{last}</lastmod></url>")
    sm.append("</urlset>")
    out["sitemap.xml"] = "\n".join(sm) + "\n"
    return out, twins, rel_info

def heads(twins, rel_info):
    """Add the machine links and schema.org JSON-LD to each page head. Idempotent: a previous block is replaced."""
    n = 0
    for rel, md in twins:
        p = os.path.join(BUILD, rel); raw = open(p).read(); up = "../" * rel.count("/")
        raw = re.sub(r"<!--machine-->.*?<!--/machine-->\n?", "", raw, flags=re.S)
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', raw).group(1))
        title = title_of(md)
        common = {"url": BASE + rel, "name": title, "headline": title, "description": desc, "inLanguage": CFG["language"], "version": rel_info["version"],
                  "dateModified": rel_info["date"], "isPartOf": {"@type": "WebSite", "name": CFG["site_name"], "url": BASE},
                  "encoding": {"@type": "MediaObject", "encodingFormat": "text/markdown", "contentUrl": BASE + rel[:-5] + ".md"}}
        if rel == "index.html":
            ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": CFG["site_name"], "url": BASE, "description": desc, "inLanguage": CFG["language"], "version": rel_info["version"]},
                  {"@context": "https://schema.org", "@type": "Dataset", "name": CFG["site_name"] + ": plans, worlds, households and outcomes", "url": BASE + "data/README.md",
                   "description": "One record per plan reviewed on this site, with outcomes by household and growth world as ranges, and every figure tagged as read in a source, derived by the model or assumed.",
                   "version": rel_info["version"], "dateModified": rel_info["date"], "isAccessibleForFree": True,
                   "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": BASE + f"data/{f}.json"} for f in ("plans", "worlds", "households", "sources", "site-data")]},
                  {"@context": "https://schema.org", "@type": "Article", **common}]
        else:
            ld = [{"@context": "https://schema.org", "@type": "Article", **common}]
        blob = json.dumps(ld if len(ld) > 1 else ld[0], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        block = (f'<!--machine--><link rel="canonical" href="{BASE}{rel}">'
                 f'<link rel="alternate" type="text/markdown" href="{os.path.basename(rel)[:-5]}.md" title="This page as markdown">'
                 f'<link rel="alternate" type="text/plain" href="{up}llms.txt" title="A plain-text guide to this site for AI models (llms.txt)">'
                 f'<link rel="alternate" type="application/atom+xml" href="{up}changelog.xml" title="Changelog">'
                 f'<script type="application/ld+json">{blob}</script><!--/machine-->\n')
        raw = raw.replace("</head>", block + "</head>", 1); open(p, "w").write(raw); n += 1
    return n

def main():
    out, twins, rel_info = build_all()
    for path, text in out.items():
        full = os.path.join(BUILD, path); os.makedirs(os.path.dirname(full), exist_ok=True); open(full, "w").write(text)
    n = heads(twins, rel_info)
    _no_leftovers(BUILD)
    print(f"personal finder: {PF_CHECK.get('samples')} model samples reproduced; largest gap Python {PF_CHECK.get('largest_gap_python'):.1e}, JavaScript " + (f"{PF_CHECK['largest_gap_js']:.1e}" if PF_CHECK.get('largest_gap_js') is not None else "not checked (no node)"))
    size = sum(len(t.encode()) for t in out.values())
    print(f"machine layer: {len(twins)} markdown twins, llms.txt, llms-full.txt ({len(out['llms-full.txt'].encode())/1e3:.0f} KB), {sum(1 for p in out if p.startswith('data/'))} data files, "
          f"changelog.json/xml, robots.txt, sitemap.xml | {len(out)} files, {size/1e6:.2f} MB | heads on {n} pages | version {rel_info['version']}")

if __name__ == "__main__":
    main()
