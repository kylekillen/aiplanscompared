"""Write paper/TECHNICAL.md (the technical write-up) from paper/TECHNICAL.template.md and paper/results.json.

Edit the template, never TECHNICAL.md. In the template, a figure is written {{key|fmt|TAG}}; this script replaces it with the
site's traced marker [[displayed||key||TAG]], the displayed value computed from results.json, so the write-up can never drift
from the model. fmt: r (ratio, default), p (percent, auto decimals), p0/p1/p2 (percent, fixed decimals), $ (dollars),
i (integer), d0..d4 (fixed decimals), P / Pd (value already in percent units). TAG defaults to READ under site/sources_read and
DERIVED elsewhere. Lines '@@PLANTABLE <class> <metric> <scale>@@' and '@@CLASSTABLE <plan> <metric> <scale>@@' expand to tables.
Usage: python3 site/render_technical.py   (run by `make site` before the pages are built; stdlib only)"""
import json, os, re, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); PAPER = os.path.join(HERE, "..", "paper")
with open(os.path.join(PAPER, "results.json")) as _f:
    R = json.load(_f)
def get(key):
    x = R
    for p in key.split("/"): x = x[int(p)] if isinstance(x, list) else x[p]
    return x
def sig(v, n=2):
    if v == 0: return "0"
    d = n - 1 - int(math.floor(math.log10(abs(v))))
    d = max(d, 0)
    s = f"{round(v, d):.{d}f}"
    return s
def fmt_ratio(v):
    a = abs(v)
    if a >= 100: return f"{int(round(v, -int(math.floor(math.log10(a))) + 1)):,}".replace(",", ",")
    if a >= 10: return f"{v:.0f}"
    return sig(v, 2)
def fmt_pct(v):
    x = v * 100; a = abs(x)
    if a >= 10: return f"{x:.0f}%"
    if a == 0: return "0.0%"
    if a >= 1: return f"{x:.1f}%"
    return f"{x:.1f}%" if a >= 0.1 else f"{sig(x, 2)}%"
def disp(v, f):
    if f in ("", "r"): return fmt_ratio(v)
    if f == "p": return fmt_pct(v)
    if f.startswith("p") and f[1:].isdigit(): return f"{v*100:.{int(f[1:])}f}%"
    if f == "$": return f"${v:,.0f}"
    if f == "i": return f"{int(round(v)):,}" if abs(v) >= 10000 else f"{int(round(v))}"
    if f.startswith("d"): return f"{v:.{int(f[1:])}f}"
    if f == "P": return f"{v:.0f}%" if v >= 10 else f"{v:.1f}%"      # value already in percent units
    if f == "Pd": return f"{v}%"
    raise ValueError(f)
PH = re.compile(r"\{\{([^{}|]+)(?:\|([^{}|]*))?(?:\|([A-Z]+))?\}\}")
def rep(m):
    key, f, tag = m.group(1).strip(), (m.group(2) or "").strip(), m.group(3)
    v = get(key)
    if v is None: raise SystemExit(f"null at {key}")
    if isinstance(v, bool) or not isinstance(v, (int, float)): raise SystemExit(f"not number at {key}: {v!r}")
    if tag is None: tag = "READ" if key.startswith("site/sources_read") else "DERIVED"
    return f"[[{disp(v, f)}||{key}||{tag}]]"
PLANS = [("none", "No plan (today's law)"), ("pick", "The composite design"), ("safety_pick", "The composite with a cap"),
         ("altman", "Altman's American Equity Fund"), ("planA", "Plan A (AI Futures Project)"), ("planG", "Plan G (Progress and Poverty)"),
         ("land_tax", "A land and resource tax alone"), ("citizens_equity", "Garman's Citizens' Equity"), ("sanders", "Sanders' AI Sovereign Wealth Fund Act"),
         ("wealth_fund", "OpenAI's Public Wealth Fund"), ("openai_gift", "OpenAI's reported five percent equity proposal"),
         ("tiers", "The triggered tiers (Anthropic; Jacobs and Imas)"), ("ubs", "Universal Basic Services (UCL Institute for Global Prosperity)"),
         ("falc", "Bastani's Fully Automated Luxury Communism"), ("nit", "The negative income tax (Jacobs and Imas; Schreiber and Shapira)"),
         ("job_guarantee", "Pressley's federal job guarantee")]
WORLDS = ["little_happens", "fast", "very_fast", "explosive", "slow_adoption"]
def table(cls, metric, scale):
    out = ["| Plan | Little happens | Fast | Very fast | Explosive | Slow adoption |", "|---|---|---|---|---|---|"]
    for pk, nm in PLANS:
        sc = get(f"site/outcomes/{pk}/{scale}") if True else None
        if sc is None: continue
        cells = []
        for w in WORLDS:
            b = f"site/outcomes/{pk}/{scale}/{w}/classes/{cls}/{metric}"
            cells.append(f"{{{{{b}/low}}}} to {{{{{b}/high}}}}")
        out.append(f"| {nm} | " + " | ".join(cells) + " |")
    return "\n".join(out)
def stable(cls):
    """Task-elasticity sensitivity: central run in 2040, with the plan's rank among all plans in that world and setting."""
    TS = "site/task_elasticity_sensitivity"; ws = ("fast", "very_fast", "explosive"); ss = ("central", "middle", "low")
    wn = {"fast": "Fast", "very_fast": "Very fast", "explosive": "Explosive"}; sn = {"central": "calibrated", "middle": "{{" + TS + "/sigma_T/middle|d1|ASSUMED}}", "low": "{{site/sources_read/clancy_appendix3_elasticity/value|d1}}"}
    out = ["| Plan | " + " | ".join(f"{wn[w]}, {sn[s]}" for w in ws for s in ss) + " |", "|---|" + "---|" * 9]
    def rk(pk, w, s):     # the composite with a cap is not ranked on this site
        return f"({{{{{TS}/rank_2040_central_run/{w}/{s}/{cls}/{pk}|i}}}})" if pk in get(f"{TS}/rank_2040_central_run/{w}/{s}/{cls}") else "(not ranked)"
    for pk, nm in PLANS:
        cells = [f"{{{{{TS}/plans/{pk}/{w}/{s}/central_run_2040/{cls}}}}} {rk(pk, w, s)}" for w in ws for s in ss]
        out.append(f"| {nm} | " + " | ".join(cells) + " |")
    return "\n".join(out)
CLASSES = [("entry_worker", "22-year-old who loses a first job"), ("median_worker", "The middle adult"), ("no_assets", "Adult with no assets"),
           ("displaced_professional", "Professional who loses the job"), ("retiree", "Retiree with modest savings"), ("top_1_percent", "Top 1 percent"),
           ("top_0_1_percent", "Top 0.1 percent"), ("never_hired", "22-year-old who never gets a first job")]
def ctable(pk, metric, scale):
    out = ["| Household | Little happens | Fast | Very fast | Explosive | Slow adoption |", "|---|---|---|---|---|---|"]
    for c, nm in CLASSES:
        cells = []
        for w in WORLDS:
            b = f"site/outcomes/{pk}/{scale}/{w}/classes/{c}/{metric}"
            cells.append(f"{{{{{b}/low}}}} to {{{{{b}/high}}}}")
        out.append(f"| {nm} | " + " | ".join(cells) + " |")
    return "\n".join(out)
with open(os.path.join(PAPER, "TECHNICAL.template.md")) as _f:
    src = _f.read()
# The repository's status follows code_url in site/site.config.json, as the home page and the For-experts page do: while it is
# null the write-up says the repository is not public yet and the license will apply; once it is set, the same words become present tense.
with open(os.path.join(HERE, "site.config.json")) as _f:
    _CFG = json.load(_f)
_URL = _CFG.get("code_url")
src = src.replace("%%REPO_STATUS%%", (f"The repository is public at <{_URL}>. " if _URL else
                  "The repository is not public yet. It will be published when the site launches, and this section describes it as it will be then. "))
src = src.replace("%%LICENSE_LINE%%", ("Code is released under the MIT license; text and results under CC BY 4.0." if _URL else
                  "When the repository is published, its code will be released under the MIT license and its text and results under CC BY 4.0."))
if "%%" in re.sub(r"\{\{[^{}]*\}\}", "", src): raise SystemExit("unreplaced %% token in TECHNICAL.template.md")
src = re.sub(r"@@CLASSTABLE (\S+) (\S+) (\S+)@@", lambda m: ctable(m.group(1), m.group(2), m.group(3)), src)
src = re.sub(r"@@SIGMATABLE (\S+)@@", lambda m: stable(m.group(1)), src)
src = re.sub(r"@@PLANTABLE (\S+) (\S+) (\S+)@@", lambda m: table(m.group(1), m.group(2), m.group(3)), src)
out = PH.sub(rep, src)
with open(os.path.join(PAPER, "TECHNICAL.md"), "w") as _f:
    _f.write(out)
print("technical write-up: words", len(re.sub(r"\[\[[^\]]*\]\]", "N", out).split()), "markers", len(re.findall(r"\[\[", out)))
