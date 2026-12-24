/* The home page's personal finder. The reader's numbers never leave the browser.
   PF_CALC is the model's last step (paper/code/personal_arm.py), applied to the per-run numbers in personal-data.js. The build checks
   this file against the model's own samples under node (site/personal.py), so keep PF_CALC free of the page. */
(function (W) {
  "use strict";
  var CLS = ["retirement", "equity", "cash", "home", "other_re", "business"];
  function mix(D, inc, age) {
    var ages = D.scf.ages, ai = ages.length - 1, i;
    for (i = 0; i < ages.length; i++) { if (age <= ages[i][1]) { ai = i; break; } }
    var row = D.scf.cells[ai], xs = row.map(function (c) { return Math.log(Math.max(c[0], 1)); }), x = Math.log(Math.max(inc, 1)), j, f;
    if (x <= xs[0]) { j = 0; f = 0; }
    else if (x >= xs[xs.length - 1]) { j = xs.length - 2; f = 1; }
    else { j = 0; for (i = 0; i < xs.length - 1; i++) { if (xs[i] <= x) j = i; } f = (x - xs[j]) / (xs[j + 1] - xs[j]); }
    var m = {}, tot = 0;
    CLS.forEach(function (k, n) { m[k] = Math.max(row[j][2][n] * (1 - f) + row[j + 1][2][n] * f, 0); tot += m[k]; });
    CLS.forEach(function (k) { m[k] = tot > 0 ? m[k] / tot : (k === "cash" ? 1 : 0); });     /* shares of the typed total */
    return { mix: m, typical: Math.max(row[j][1] * (1 - f) + row[j + 1][1] * f, 0) };
  }
  function hold(D, sav, inc, age, home) {
    var m = mix(D, inc, age).mix, h = {};
    CLS.forEach(function (k) { h[k] = sav * m[k]; });
    if (home !== null && home !== undefined) {
      var tot = Math.max(sav, 0), nh = 0;
      CLS.forEach(function (k) { if (k !== "home") nh += m[k]; });
      home = Math.min(Math.max(home, 0), tot);
      CLS.forEach(function (k) { h[k] = k === "home" ? home : (nh > 0 ? Math.max(tot - home, 0) * m[k] / nh : (k === "cash" ? Math.max(tot - home, 0) : 0)); });
    }
    return h;
  }
  function value(D, cv, sit, wage, h, alt, elig) {      /* elig: the reader's pay, as typed, meets the guaranteed job's earnings line */
    var c = {}, y = D.y, rc = D.rc, a = 0, v;
    D.keys.forEach(function (k, n) { c[k] = cv[n]; });
    function nit(x) { return x + Math.max(c.floor_all - c.taper * x, 0); }
    if (h) {
      var r = h.retirement;
      a = (r * rc + h.equity + h.business) * y.corp * c.corp + (h.home * y.home + h.other_re * y.other_re) * c.land + (r * (1 - rc) + h.cash) * y.cash;
    }
    if ((sit === "working" || sit === "lost") && !(wage > 0)) sit = "never";
    var fw = (wage >= D.jgmin || elig || alt === "jg") ? c.floor_work : 0;      /* the guaranteed job's earnings line, as in the model */
    var e = c.e * ((alt === "target" && (sit === "lost" || sit === "never")) ? c.mult : 1);
    if (sit === "working") v = Math.max(nit(wage * c.widx * (1 - c.wtax) + e + a), fw, c.fl);
    else if (sit === "lost") {
      var tr = c.recent ? Math.min(D.ui[0] * wage, D.ui[1]) : 0;
      if (c.rho > 0 && (c.recent || !c.recent_only)) {
        var pl = c.rho * Math.min(wage, c.cap);
        if (c.net) pl = Math.max(pl - e, 0);
        tr = Math.max(tr, pl);
      }
      v = Math.max(nit(e + a + tr), c.floor_disp, c.fl);
      if (!c.recent && c.widx_re > 0) v = Math.max(v, nit(wage * c.widx_re * (1 - c.wtax) + c.e + a), fw, c.fl);   // moved into the remaining work, if it pays more
    } else if (sit === "never") {
      v = Math.max(nit(e + a), c.fl);
      if (alt === "jg") v = Math.max(v, fw);
    } else v = Math.max(nit(wage * c.bix + a + e), c.fl);
    return v / c.pb;
  }
  function today(D, wage, h) {      /* 2025 dollars: pay (or pension) plus what the savings earn at 2025 yields */
    var y = D.y, rc = D.rc, r = h.retirement;
    return wage + (r * rc + h.equity + h.business) * y.corp + h.home * y.home + h.other_re * y.other_re + (r * (1 - rc) + h.cash) * y.cash;
  }
  /* the finder's figures use the bottom half's prices; for a reader above the middle, how much dearer the basket of the reader's own group is in this run */
  function basket(D, inc, cv) {
    var k = inc >= D.bk[1] ? "pt" : inc >= D.bk[0] ? "pm" : null;
    return k ? { top: k === "pt", over: cv[D.keys.indexOf(k)] / cv[D.keys.indexOf("pb")] } : null;
  }
  /* one number per plan for one future and one set of switches; and every run of that plan in that future */
  function person(D, inp, world, sw) {
    var path = D.start_path[world] || D.paths[world][0], cpi = D.cpi, out = {};
    var wage = inp.sit === "never" ? 0 : inp.inc / cpi, sav = inp.sav / cpi, home = inp.home === null ? null : inp.home / cpi;
    var h = hold(D, sav, inp.sit === "never" ? 0 : wage, inp.age, home);
    var byd = {}, elig = inp.sit !== "never" && inp.inc >= D.jgmin;      /* the federal minimum wage is a dollar figure that has not moved since 2025, so the line is read on the pay typed in */
    D.runs[path].forEach(function (r) {
      var pk = r[0];
      if (r[2] !== sw.cut || r[3] !== sw.take) return;
      var o = (byd[pk] || (byd[pk] = {}))[r[1]] || (byd[pk][r[1]] = {});
      o["leak_" + r[4]] = value(D, r[6], inp.sit, wage, h, "", elig) * cpi;
    });
    Object.keys(byd).forEach(function (pk) {
      var o = out[pk] = { vlo: Infinity, vhi: -Infinity, nv: 0 };
      var pickOne = function (d) { return (d.leak_none !== undefined && !("leak_central" in d)) ? d.leak_none : (sw.leak === "none" ? d.leak_none : d["leak_" + D.start.leak]); };
      var want = (sw.cut && D.start.design_cut[pk] !== undefined) ? D.start.design_cut[pk] : (D.start.design[pk] || 0);
      Object.keys(byd[pk]).forEach(function (di) { var v = pickOne(byd[pk][di]); o.vlo = Math.min(o.vlo, v); o.vhi = Math.max(o.vhi, v); o.nv++; if (+di === want) o.one = v; });
      o.lo = Infinity; o.hi = -Infinity; o.n = 0;
    });
    D.paths[world].forEach(function (p) {
      D.runs[p].forEach(function (r) {
        var o = out[r[0]], alts = r[5] ? ["", r[5]] : [""];
        alts.forEach(function (al) { var v = value(D, r[6], inp.sit, wage, h, al, elig) * cpi; o.lo = Math.min(o.lo, v); o.hi = Math.max(o.hi, v); o.n++; });
      });
    });
    var startRun = D.runs[path].filter(function (r) { return r[0] === "none" && !r[2] && !r[3]; })[0];
    return { plans: out, today: today(D, wage, h) * cpi, jobs: D.jobs[path], widx: startRun[6][D.keys.indexOf("widx")], widxre: startRun[6][D.keys.indexOf("widx_re")], path: path,
      basket: basket(D, today(D, wage, h), startRun[6]) };
  }
  W.PF_CALC = { mix: mix, hold: hold, value: value, today: today, person: person };

  /* ---- the page ---- */
  if (typeof document === "undefined") return;
  var doc = document, sec = doc.getElementById("find-yourself"), D = W.PERSONAL_DATA;
  if (!sec || !D) return;
  function el(tag, attrs, kids) {
    var n = doc.createElement(tag), k;
    for (k in attrs || {}) { if (k === "text") n.textContent = attrs[k]; else if (k === "cls") n.className = attrs[k]; else n.setAttribute(k, attrs[k]); }
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === "string" ? doc.createTextNode(c) : c); });
    return n;
  }
  function sig2(v) { if (!(v > 0)) return 0; var p = Math.pow(10, Math.floor(Math.log(v) / Math.LN10) - 1); return Math.round(v / p) * p; }
  function usd(v) { return "$" + Math.round(sig2(v)).toLocaleString("en-US"); }
  function times(v) { if (!(v > 0)) return "\u2014"; return (v >= 10 ? Math.round(sig2(v)).toLocaleString("en-US") : v.toPrecision(2)) + "\u00d7"; }
  function num(s) { var t = String(s || "").replace(/[$,\s]/g, ""); if (!t) return null; var m = /^(-?)(\d+(?:\.\d+)?)(k|m)?$/i.exec(t); if (!m) return NaN; return (m[1] ? -1 : 1) * parseFloat(m[2]) * (m[3] ? (m[3].toLowerCase() === "k" ? 1e3 : 1e6) : 1); }
  var $ = function (id) { return doc.getElementById(id); };
  /* plan names, links and order, and the futures' names, come from the first example household's card lower down the page */
  var card0 = doc.querySelector(".hh[data-cls]"), w0 = card0 && card0.querySelector(".hh-world"); if (!w0 || !w0.querySelector("tr[data-plan]")) return;
  var fb = sec.querySelector("[data-fy-fallback]"); if (fb) fb.hidden = true;      /* only once the calculator can run (r1-23) */
  var plans = [].slice.call(card0.querySelector(".hh-world").querySelectorAll("tr[data-plan]")).map(function (tr) { var a = tr.querySelector("th a"); return { id: tr.getAttribute("data-plan"), name: a.textContent, href: a.getAttribute("href"), cls: tr.className }; });
  var worlds = [].slice.call(card0.querySelectorAll(".hh-world")).map(function (w) { var h = w.querySelector(".hh-wh"); return { id: w.getAttribute("data-world"), name: h ? h.textContent : w.getAttribute("data-world") }; });
  var out = $("pf-out"), sum = $("pf-sum"), world = worlds.length ? worlds[0].id : "little_happens", showAll = false, said = "", sayT = null;
  var f = { sit: $("pf-sit"), age: $("pf-age"), inc: $("pf-inc"), sav: $("pf-sav"), home: $("pf-home") };
  function sw() {
    var g = function (n) { var x = sec.querySelector('input[name="' + n + '"]:checked'); return x ? x.value : null; };
    return { cut: g("pf-cut") === "1" ? 1 : 0, take: g("pf-take") === "1" ? 1 : 0, leak: g("pf-leak") === "none" ? "none" : "central" };
  }
  function labelInc() {
    var s = f.sit.value, lab = $("pf-inc-lab");
    lab.textContent = s === "retired" ? "Social Security and pensions, a year" : s === "lost" ? "Your pay a year before you lost the job (or now, if you expect to lose it)" : "Your own pay a year, before tax";
    f.inc.disabled = s === "never"; if (s === "never") f.inc.value = "";
  }
  function read() {
    var age = num(f.age.value), inc = f.sit.value === "never" ? 0 : num(f.inc.value), sav = num(f.sav.value), home = num(f.home.value);
    var miss = [];
    if (!f.sit.value) miss.push("your situation");
    if (age === null || isNaN(age) || age < 18 || age > 110) miss.push("your age (eighteen or over)");
    if (inc === null || isNaN(inc)) miss.push(f.sit.value === "retired" ? "your Social Security and pensions" : "your pay");
    if (sav === null || isNaN(sav)) miss.push("your savings (zero is fine; if you owe more than you own, enter zero)");
    if (isNaN(home)) miss.push("your home equity, or leave it blank");
    return { miss: miss, neg: (sav || 0) < 0, capped: home !== null && !isNaN(home) && home > Math.max(sav || 0, 0), v: { sit: f.sit.value, age: age, inc: Math.max(inc || 0, 0), sav: Math.max(sav || 0, 0), home: home === null ? null : Math.max(home, 0) } };
  }
  function show() {
    out.textContent = "";
    var r = read();
    if (r.miss.length) { out.appendChild(el("p", { cls: "fy-hint", text: "To see your figures, fill in " + r.miss.join(", ") + "." })); sum.textContent = ""; return; }
    var s = sw(), P = W.PF_CALC.person(D, r.v, world, s), wname = "";
    worlds.forEach(function (w) { if (w.id === world) wname = w.name; });
    var chips = el("div", { cls: "chips fy-worlds", role: "radiogroup", "aria-label": "Future" });
    worlds.forEach(function (w) {
      var on = w.id === world, b = el("button", { type: "button", cls: "chip", role: "radio", "aria-checked": on ? "true" : "false", tabindex: on ? "0" : "-1", text: w.name });
      b.addEventListener("click", function () { world = w.id; show(); var nb = out.querySelector('.fy-worlds [aria-checked="true"]'); if (nb) nb.focus(); });
      b.addEventListener("keydown", function (e) {
        var d = (e.key === "ArrowRight" || e.key === "ArrowDown") ? 1 : (e.key === "ArrowLeft" || e.key === "ArrowUp") ? -1 : 0; if (!d) return;
        e.preventDefault(); var ids = worlds.map(function (x) { return x.id; }); world = ids[(ids.indexOf(world) + d + ids.length) % ids.length]; show();
        var nb = out.querySelector('.fy-worlds [aria-checked="true"]'); if (nb) nb.focus();
      });
      chips.appendChild(b);
    });
    out.appendChild(el("div", { cls: "fy-wpick" }, [el("p", { cls: "fy-k", text: "Choose a future" }), chips]));
    var jobs = Math.round(P.jobs * 10), ctx = wname + ": with no plan, by 2040 " + (jobs < 1 ? "fewer than one in ten workers has" : "about " + jobs + " in 10 workers have") + " lost the job they had to machines (after two years looking, most move into the work that remains), and pay for work anyone can move into goes to " + times(P.widx) + " today\u2019s, before prices change (one multiple for every such job).";
    if (world === "slow_adoption") ctx += " This future has three paths; the figures follow the middle one, and every run covers all three.";
    out.appendChild(el("p", { cls: "pf-ctx", text: ctx }));
    if (r.v.sit === "working" && P.widx >= 1 / 3 && P.widx <= 10) out.appendChild(el("p", { cls: "pf-ctx", text: "As a worker who keeps the job, your figures assume your job is one of those left and that its pay moves with all the work anyone can move into: a what-if, not a forecast for your job." }));
    if (r.v.sit === "lost") out.appendChild(el("p", { cls: "pf-ctx" }, ["After losing the job, you spend two years between jobs on what the plan and today\u2019s safety net pay, then can move into the work that remains at a quarter less than your old job would now pay (our assumption, set from a study of laid-off workers): about " + times(P.widxre) + " your old pay with no plan, before prices change. Your figure is whichever pays more, that work or what the plan pays people who lost work (", el("a", { href: "how-we-tested.html#what-the-work-that-remains-pays", text: "what the work that remains pays" }), ")."]));
    if (r.v.sit === "working" && (P.widx > 10 || P.widx < 1 / 3)) {
      var why = P.widx < 1 / 3
        ? "with no plan, in this future land, energy and materials take nearly all income, so the model pays almost nothing for any work that remains, by people or machines (" + times(P.widx) + " today\u2019s before prices change). Your figure is mostly what you would get without the job: what a plan pays, today\u2019s safety net and what your savings earn."
        : "with no plan, in this future the model pays work anyone can move into " + times(P.widx) + " today\u2019s before prices change, even with the people who lose their jobs moving into it, because national income grows far faster still and the few tasks left to people hold the rest of the economy back. It assumes your job is one of those left. Jobs few people can enter, behind licenses, long training or rare talent, could pay several times more; the model cannot say which jobs those are.";
      if (P.widx < 1 / 3) out.appendChild(el("p", { cls: "pf-ctx" }, ["If invention makes energy cheaper, as it has before, this future grows more, but in our runs land becomes the bottleneck instead and work still pays almost nothing, even if energy and materials became as plentiful as machines (", el("a", { href: "how-we-tested.html#do-the-bottlenecks-stay-bottlenecks", text: "do the bottlenecks stay bottlenecks?" }), ")."]));
      out.appendChild(el("p", { cls: "pf-warn" }, ["Read with care: " + why + " Plans with a cap on new chips and robots run in a slower economy, where this multiple is different. Your figure as a worker rests heavily on choices and settings nobody has measured well (", el("a", { href: "how-we-tested.html#what-the-work-that-remains-pays", text: "what the work that remains pays" }), "). If your job could go, choose \u201cI lost my job, or expect to\u201d to see the other side."]));
    }
    if (r.neg) out.appendChild(el("p", { cls: "pf-ctx", text: "You owe more than you own: the finder counts your savings as zero." }));
    if (r.capped) out.appendChild(el("p", { cls: "pf-ctx", text: "Your home equity is more than your savings in all: the finder counts all of your savings as home equity." }));
    var hasToday = r.v.sit !== "never" && P.today > 0;
    out.appendChild(el("p", { cls: "pf-today", text: hasToday ? (r.v.sit === "lost" ? "Your income before the job loss" : "Your income today") + ", as the model counts it: about " + usd(P.today) + " a year (your pay or pension plus what your savings earn; a home counts the rent it saves you, after upkeep)." : "You have no pay today, so the comparison with today is left out: read the dollars." }));
    out.appendChild(el("p", { cls: "pf-one", text: "One run of the model for your numbers, with the switches as set above: a what-if, not a prediction. Where a plan has other versions, the range they give with the same switches is shown under its figure." }));
    var thead = el("tr", {}, [el("th", { scope: "col", text: "Plan" }), el("th", { scope: "col", text: "Feels like in 2040, a year" }), el("th", { scope: "col", text: "Against today" }), el("th", { scope: "col", cls: "pf-all", text: "Worst and best of every variant we ran" })]);
    var tb = el("tbody");
    plans.forEach(function (p) {
      var o = P.plans[p.id]; if (!o) return;
      tb.appendChild(el("tr", { cls: p.cls }, [
        el("th", { scope: "row" }, [el("a", { href: p.href, text: p.name })]),
        el("td", {}, [el("span", { cls: "hh-lab", text: "Feels like in 2040: " }), el("b", { text: usd(o.one) }), (o.nv > 1 && usd(o.vlo) !== usd(o.vhi)) ? el("span", { cls: "pf-ver", text: "the first version we list; all its versions: " + usd(o.vlo) + " to " + usd(o.vhi) }) : null]),
        el("td", {}, [el("span", { cls: "hh-lab", text: "Against today: " }), hasToday ? times(o.one / P.today) : "\u2014"]),
        el("td", { cls: "pf-all" }, [el("span", { cls: "hh-lab", text: "Worst and best run we tried: " }), usd(o.lo) + " to " + usd(o.hi)])]));
    });
    var tbl = el("table", { cls: "hh-t pf-t" + (showAll ? " pf-show-all" : "") }, [el("thead", {}, [thead]), tb]);
    var tog = el("label", { cls: "pf-toggle" }, [el("input", { type: "checkbox" }), " Show the worst and best of every run we tried"]);
    tog.firstChild.checked = showAll;
    tog.firstChild.addEventListener("change", function () { showAll = this.checked; tbl.classList.toggle("pf-show-all", showAll); });
    if (P.basket && P.basket.over > 1.1) out.appendChild(el("p", { cls: "pf-ctx" }, ["These figures use the prices of what the bottom half of households buys. Yours is " + (P.basket.top ? "an income in the top 1 percent, and households there spend" : "an income above the middle, and households there spend") + " more on things whose price rises with everyone\u2019s income, such as a house in the most wanted school district. At the prices we use for " + (P.basket.top ? "the top 1 percent" : "all households between the middle and the top 1 percent") + ", your income in this future with no plan would feel like about " + usd(P.plans.none.one / P.basket.over) + " a year, not " + usd(P.plans.none.one) + ". The figure under every plan shrinks too, though not all by the same amount. Whose prices to use is our choice (", el("a", { href: "technical.html", text: "the technical write-up" }), ")."]));
    out.appendChild(tog); out.appendChild(tbl);
    var said2 = wname + ", 2040: no plan " + usd(P.plans.none.one) + " a year, one run, not a prediction. Every plan is in the table below.";
    if (said2 !== said) { said = said2; clearTimeout(sayT); sayT = setTimeout(function () { sum.textContent = said; }, 900); }      /* announced once typing pauses (r1-22) */
  }
  var typ = $("pf-typ");
  if (typ) typ.addEventListener("click", function () {
    var age = num(f.age.value), inc = f.sit.value === "never" ? 0 : num(f.inc.value);
    if (age === null || isNaN(age) || inc === null || isNaN(inc)) { out.textContent = ""; out.appendChild(el("p", { cls: "fy-hint", text: "Fill in your age and pay first; the typical amount depends on both." })); return; }
    var t = mix(D, inc / D.cpi, age).typical * D.cpi;
    f.sav.value = Math.round(sig2(Math.max(t, 0))).toLocaleString("en-US"); f.home.value = ""; show();
  });
  f.sit.addEventListener("change", function () { labelInc(); show(); });
  ["age", "inc", "sav", "home"].forEach(function (k) { f[k].addEventListener("input", show); });
  [].slice.call(sec.querySelectorAll('input[type="radio"]')).forEach(function (x) { x.addEventListener("change", show); });
  f.sit.value = ""; labelInc();
})(typeof window !== "undefined" ? window : this);
