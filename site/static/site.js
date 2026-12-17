/* Plans review site: progressive enhancement only. Every page reads fully without this file:
   folds are written open and sections are visible; this script closes the folds, reveals sections as they are reached,
   tracks the section rail and draws the switcher. If it fails, the one-line script in the head puts everything back. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var RM = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function all(sel, base) { return [].slice.call((base || doc).querySelectorAll(sel)); }
  function el(tag, attrs, kids) {
    var n = doc.createElement(tag), k;
    for (k in attrs || {}) { if (k === "text") n.textContent = attrs[k]; else if (k === "cls") n.className = attrs[k]; else n.setAttribute(k, attrs[k]); }
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === "string" ? doc.createTextNode(c) : c); });
    return n;
  }
  function icon(name, cls) {
    var NS = "http://www.w3.org/2000/svg", s = doc.createElementNS(NS, "svg"), u = doc.createElementNS(NS, "use");
    s.setAttribute("class", cls || "ic"); s.setAttribute("aria-hidden", "true"); s.setAttribute("focusable", "false"); u.setAttribute("href", "#i-" + name); s.appendChild(u); return s;
  }
  try {
    all("[data-js-only]").forEach(function (e) { e.hidden = false; });

    /* ---- theme ---- */
    var tb = doc.querySelector(".theme");
    function themeNow() { return root.getAttribute("data-theme") || (window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"); }
    function label() { if (tb) { var t = themeNow(); tb.textContent = t === "dark" ? "Light" : "Dark"; tb.setAttribute("aria-label", "Switch to " + (t === "dark" ? "light" : "dark") + " colors"); } }
    if (tb) { label(); tb.addEventListener("click", function () { var t = themeNow() === "dark" ? "light" : "dark"; root.setAttribute("data-theme", t); store("theme", t); label(); }); }

    /* ---- folds: written open, closed here; a link into a fold opens it ---- */
    var folds = all("details[data-fold]");
    function openFor(node) { for (var d = node && node.closest ? node.closest("details") : null; d; d = d.parentElement ? d.parentElement.closest("details") : null) d.open = true; }
    function hashTarget(h) { if (!h || h.length < 2) return null; try { return doc.getElementById(decodeURIComponent(h.slice(1))); } catch (e) { return null; } }
    folds.forEach(function (d) { d.open = false; d.setAttribute("data-ready", ""); });
    var first = hashTarget(location.hash);
    if (first) { openFor(first); requestAnimationFrame(function () { var pad = parseFloat(getComputedStyle(root).scrollPaddingTop) || 0; window.scrollTo(0, first.getBoundingClientRect().top + window.scrollY - pad); }); }
    window.addEventListener("hashchange", function () { openFor(hashTarget(location.hash)); });
    doc.addEventListener("click", function (e) {
      var a = e.target.closest ? e.target.closest('a[href^="#"]') : null; if (!a) return;
      var t = hashTarget(a.getAttribute("href")); if (!t) return;
      openFor(t);
      var own = t.closest("summary"); if (own && own.parentElement) own.parentElement.open = true;
    });
    var oa = doc.querySelector(".openall"), allOpen = false;
    if (oa) {
      if (!folds.length) oa.hidden = true;
      oa.textContent = "Open all"; oa.setAttribute("aria-pressed", "false");
      oa.addEventListener("click", function () { allOpen = !allOpen; folds.forEach(function (d) { d.open = allOpen; }); oa.textContent = allOpen ? "Close all" : "Open all"; oa.setAttribute("aria-pressed", allOpen ? "true" : "false"); });
    }

    /* ---- reveal on scroll ---- */
    var rv = all(".rv");
    function showAll() { rv.forEach(function (e) { e.classList.add("in"); }); }
    if (RM || !("IntersectionObserver" in window)) showAll();
    else {
      var io = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } }); }, { rootMargin: "0px 0px -7% 0px", threshold: 0.01 });
      rv.forEach(function (e) { io.observe(e); });
    }
    window.addEventListener("beforeprint", function () { showAll(); folds.forEach(function (d) { d.open = true; }); });

    /* ---- section rail and reading progress ---- */
    var railEl = doc.querySelector(".rail"), links = railEl ? all("ol a", railEl) : [], bar = doc.querySelector(".progress i");
    var targets = links.map(function (a) { var t = hashTarget(a.getAttribute("href")); return t ? (t.closest("section") || t) : null; });
    var ticking = false, cur = -2;
    function onScroll() {
      ticking = false;
      var h = root.scrollHeight - window.innerHeight, y = window.scrollY || root.scrollTop;
      if (bar) bar.style.transform = "scaleX(" + (h > 0 ? Math.max(0, Math.min(1, y / h)) : 0) + ")";
      if (!links.length) return;
      var line = window.innerHeight * 0.34, idx = -1;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top <= line) idx = i; });
      if (idx === cur) return;
      cur = idx;
      links.forEach(function (a, i) { if (i === idx) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      var ol = railEl.querySelector("ol");
      if (ol.scrollWidth > ol.clientWidth + 2) {
        var a = links[Math.max(idx, 0)], left = idx < 0 ? 0 : a.offsetLeft - (ol.clientWidth - a.offsetWidth) / 2;
        if (ol.scrollTo && !RM) ol.scrollTo({ left: left, behavior: "smooth" }); else ol.scrollLeft = left;
      }
    }
    function queue() { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }
    window.addEventListener("scroll", queue, { passive: true }); window.addEventListener("resize", queue); onScroll();

    /* ---- figure provenance popover ---- */
    var TAGS = {
      READ: "Read in a saved primary source. The model checks the figure against the saved text on every build.",
      DERIVED: "Computed by the model, or by arithmetic on figures that were read or assumed.",
      ASSUMED: "Our choice, because no source gives a number."
    };
    var pop = null;
    function closePop() { if (pop) { pop.remove(); pop = null; } }
    doc.addEventListener("click", function (e) {
      var f = e.target.closest ? e.target.closest(".fig") : null;
      if (!f) { if (pop && !pop.contains(e.target)) closePop(); return; }
      if (f.closest("summary")) e.preventDefault();
      closePop();
      var tag = f.getAttribute("data-tag");
      pop = el("div", { id: "figpop", role: "status" }, [el("b", { text: tag }), TAGS[tag] || "", el("code", { text: "results.json: " + f.getAttribute("data-key") })]);
      doc.body.appendChild(pop);
      var r = f.getBoundingClientRect(), pw = pop.offsetWidth, vw = root.clientWidth;
      var left = Math.max(12, Math.min(r.left + window.scrollX, window.scrollX + vw - pw - 12));
      pop.style.left = left + "px"; pop.style.top = (r.bottom + window.scrollY + 8) + "px";
    });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape") closePop(); });

    /* ---- tabs (world panels); every group with the same data-tabs key stays in step ---- */
    var groups = all(".tabs");
    function selectTab(key, id, focusGroup) {
      groups.forEach(function (g) {
        if (g.getAttribute("data-tabs") !== key) return;
        [].forEach.call(g.querySelectorAll(":scope > .tabpanel"), function (p) { p.hidden = p.getAttribute("data-tab") !== id; });
        [].forEach.call(g.querySelectorAll(":scope > .tablist button"), function (b) {
          var on = b.getAttribute("data-tab") === id; b.setAttribute("aria-selected", on ? "true" : "false"); b.tabIndex = on ? 0 : -1;
          if (on && g === focusGroup) b.focus();
        });
      });
      try { sessionStorage.setItem("tab:" + key, id); } catch (e) {}
    }
    groups.forEach(function (g, gi) {
      var key = g.getAttribute("data-tabs"), panels = [].slice.call(g.querySelectorAll(":scope > .tabpanel"));
      if (!panels.length) return;
      var list = el("div", { cls: "tablist", role: "tablist", "aria-label": g.getAttribute("data-label") || "Growth world" });
      panels.forEach(function (p, i) {
        var id = p.getAttribute("data-tab"), pid = "tp-" + gi + "-" + id;
        p.id = pid; p.setAttribute("role", "tabpanel"); p.setAttribute("aria-label", p.querySelector(".tab-title").textContent);
        var b = el("button", { type: "button", role: "tab", "data-tab": id, "aria-controls": pid, text: p.querySelector(".tab-title").textContent });
        b.addEventListener("click", function () { selectTab(key, id); });
        b.addEventListener("keydown", function (e) {
          var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (!d) return;
          e.preventDefault(); selectTab(key, panels[(i + d + panels.length) % panels.length].getAttribute("data-tab"), g);
        });
        list.appendChild(b);
      });
      g.insertBefore(list, g.firstChild); g.classList.add("js");
    });
    var seen = {};
    groups.forEach(function (g) {
      var key = g.getAttribute("data-tabs"); if (seen[key]) return; seen[key] = 1;
      var saved = null; try { saved = sessionStorage.getItem("tab:" + key); } catch (e) {}
      var firstPanel = g.querySelector(":scope > .tabpanel");
      if (!firstPanel) return;
      var ok = saved && g.querySelector(':scope > .tabpanel[data-tab="' + saved + '"]');
      selectTab(key, ok ? saved : firstPanel.getAttribute("data-tab"));
    });

    /* ---- contender filter, by family ---- */
    var filt = doc.querySelector(".filter");
    if (filt) {
      filt.addEventListener("click", function (e) {
        var b = e.target.closest("button"); if (!b) return;
        var want = b.getAttribute("data-f");
        all("button", filt).forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        all("#contenders .card").forEach(function (c) { c.hidden = want !== "all" && c.getAttribute("data-fam") !== want; });
      });
    }

    /* ---- the household finder: four answers are scored against the eight example households (income counts
       most, then situation, then age and savings) and the closest household's card is copied up from the "someone like you"
       section. Every figure shown is already on the page, traced. The answers are not sent anywhere and not saved. ---- */
    var fy = doc.getElementById("find-yourself");
    if (fy) {
      var fyOut = doc.getElementById("fy-out"), fySum = doc.getElementById("fy-sum"), fyFb = fy.querySelector("[data-fy-fallback]"), fySel = {}, fyWorld = null;
      if (fyFb) fyFb.hidden = true;
      all("select[data-fy]", fy).forEach(function (s) { fySel[s.getAttribute("data-fy")] = s; s.value = ""; });
      var FY_DIM = { sit: "situation", age: "age", inc: "income", sav: "savings" };
      var FY_ORD = { inc: ["none", "low", "middle", "high", "top1", "top01"], age: ["young", "middle", "older"], sav: ["little", "some", "alot"] };
      var FY_SIT = { working: { working: 0, lost: 1, never: 2, retired: 2 }, lost: { working: 1, lost: 0, never: 1, retired: 2 }, never: { working: 2, lost: 1, never: 0, retired: 2 }, retired: { working: 2, lost: 2, never: 2, retired: 0 } };
      var FY_W = { inc: 3, sit: 2, age: 1, sav: 1 };
      var fyGap = function (d, mine, theirs) {
        if (!mine || theirs === "any") return 0;
        if (d === "sit") return FY_SIT[mine][theirs];
        return Math.abs(FY_ORD[d].indexOf(mine) - FY_ORD[d].indexOf(theirs));
      };
      var fyCards = all(".hh[data-cls]");
      var fyTies = [];
      var fyPick = function (a) {
        var best = null; fyTies = [];
        fyCards.forEach(function (c) {
          var score = 0;
          ["inc", "sit", "age", "sav"].forEach(function (d) { score += FY_W[d] * fyGap(d, a[d], c.getAttribute("data-" + d)); });
          var sitGap = fyGap("sit", a.sit, c.getAttribute("data-sit"));
          if (!best || score < best.score || (score === best.score && sitGap < best.sitGap)) { best = { c: c, score: score, sitGap: sitGap }; fyTies = []; }
          else if (score === best.score && sitGap === best.sitGap) fyTies.push(c);   /* equally close: named and linked, never hidden */
        });
        return best ? best.c : null;
      };
      var fyList = function (xs) { return xs.length < 2 ? xs.join("") : xs.slice(0, -1).join(", ") + " and " + xs[xs.length - 1]; };
      var fyLink = function (cls) { var s = doc.getElementById("hh-" + cls), h = s && s.querySelector(".hh-h"); return el("a", { href: "#hh-" + cls, text: h ? h.textContent : cls }); };
      var fyShow = function () {
        var a = {}; Object.keys(fySel).forEach(function (k) { a[k] = fySel[k].value; });
        fyOut.textContent = "";
        if (!a.sit || !a.inc) { fyOut.appendChild(el("p", { cls: "fy-hint", text: "Choose at least your situation and your income to see the closest example." })); fySum.textContent = ""; return; }
        var src = fyPick(a); if (!src) return;
        var cls = src.getAttribute("data-cls");
        var card = src.cloneNode(true); card.removeAttribute("id"); card.classList.add("fy-card");
        var h = card.querySelector(".hh-h"), label = h ? h.textContent : "";
        var diff = [], blank = [];
        ["sit", "age", "inc", "sav"].forEach(function (d) {
          var p = src.getAttribute("data-" + d);
          if (!a[d]) blank.push(FY_DIM[d]); else if (p !== "any" && fyGap(d, a[d], p) > 0) diff.push(FY_DIM[d]);
        });
        var head = el("h3", { cls: "fy-match" }, [el("span", { cls: "fy-k", text: "Closest example, a rough pointer" }), el("b", { text: label })]);
        if (h) h.parentNode.replaceChild(head, h);
        var notes = [];
        notes.push(diff.length ? "Where it differs from your answers: " + fyList(diff) + ". Read who this example is, below, and allow for the difference." : "On the questions you answered, nothing sets it apart from you, but it is still one example, not you.");
        if (blank.length) notes.push("You left " + fyList(blank) + " blank, so the pointer ignores " + (blank.length > 1 ? "them" : "it") + ".");
        var today = card.querySelector(".hh-today"), at = today;
        notes.forEach(function (t) { var p = el("p", { cls: "fy-diff", text: t }); at.parentNode.insertBefore(p, at.nextSibling); at = p; });
        if (fyTies.length) {
          var tp = el("p", { cls: "fy-diff" }, ["Equally close on your answers: "]);
          fyTies.forEach(function (c, i) { if (i) tp.appendChild(doc.createTextNode(i === fyTies.length - 1 ? " and " : ", ")); tp.appendChild(fyLink(c.getAttribute("data-cls"))); });
          tp.appendChild(doc.createTextNode(". This shows the first."));
          at.parentNode.insertBefore(tp, at.nextSibling); at = tp;
        }
        if (cls === "median_worker" && a.sit === "lost") {   /* no example has lost a mid-wage job: the two job-loss examples bracket it */
          var br = el("p", { cls: "fy-diff" }, ["No example here has lost a job in the middle of the income range. The two examples who lose their jobs bracket that case: ", fyLink("entry_worker"), " and ", fyLink("displaced_professional"), "."]);
          at.parentNode.insertBefore(br, at.nextSibling); at = br;
        }
        if ((cls === "entry_worker" || cls === "displaced_professional") && a.sit === "working") {
          var un = el("p", { cls: "fy-diff", text: "If you keep your job, read these figures as the unlucky case." });
          at.parentNode.insertBefore(un, at.nextSibling);
        }
        var sw = card.querySelector(".hh-sw"); if (sw) sw.parentNode.removeChild(sw);   /* the switcher remembers its household; the finder keeps nothing */
        var worlds = all(".hh-world", card);
        if (!fyWorld) fyWorld = worlds.length ? worlds[0].getAttribute("data-world") : null;
        var chips = el("div", { cls: "chips fy-worlds", role: "radiogroup", "aria-label": "Future" });
        var paint = function (focus) {
          worlds.forEach(function (w) { w.hidden = w.getAttribute("data-world") !== fyWorld; });
          all("button", chips).forEach(function (b) {
            var on = b.getAttribute("data-world") === fyWorld; b.setAttribute("aria-checked", on ? "true" : "false"); b.tabIndex = on ? 0 : -1;
            if (on && focus) b.focus();
          });
        };
        var ids = worlds.map(function (w) { return w.getAttribute("data-world"); });
        worlds.forEach(function (w, i) {
          var t = w.querySelector(".hh-wh"), id = ids[i];
          var b = el("button", { type: "button", cls: "chip", role: "radio", "data-world": id, text: t ? t.textContent : id });
          b.addEventListener("click", function () { fyWorld = id; paint(true); });
          b.addEventListener("keydown", function (e) {
            var d = (e.key === "ArrowRight" || e.key === "ArrowDown") ? 1 : (e.key === "ArrowLeft" || e.key === "ArrowUp") ? -1 : 0; if (!d) return;
            e.preventDefault(); fyWorld = ids[(ids.indexOf(fyWorld) + d + ids.length) % ids.length]; paint(true);
          });
          chips.appendChild(b);
          if (t) t.classList.add("vh");
        });
        if (worlds.length) worlds[0].parentNode.insertBefore(el("div", { cls: "fy-wpick" }, [el("p", { cls: "fy-k", text: "Choose a future" }), chips]), worlds[0]);
        paint(false);
        fyOut.appendChild(card);
        fySum.textContent = "Closest example: " + label + "." + (diff.length ? " It differs on " + fyList(diff) + "." : "") + (fyTies.length ? " " + fyTies.length + " other " + (fyTies.length > 1 ? "examples are" : "example is") + " equally close; the card names " + (fyTies.length > 1 ? "them" : "it") + "." : "");
      };
      Object.keys(fySel).forEach(function (k) { fySel[k].addEventListener("change", fyShow); });
      doc.addEventListener("click", function (e) {
        var lk = e.target.closest ? e.target.closest("a[data-fy-switch]") : null; if (!lk) return;
        var src = doc.getElementById("hh-" + lk.getAttribute("data-fy-switch")), h = src && src.querySelector(".hh-h"), want = h ? h.textContent : "";
        all('#switcher [data-ctl="cls"] button').forEach(function (b) { if (b.textContent === want) b.click(); });
      });
    }

    /* ---- the switcher ---- */
    var sw = doc.getElementById("switcher"), D = window.SWITCHER_DATA;
    if (sw && D) {
      var out = doc.getElementById("sw-out");
      var state = { cls: "median_worker", world: "little_happens", measure: "in_2040", scale: "own_scale", open: { pick: true } };
      try { var s = JSON.parse(store("switcher") || "null"); if (s && D.classes[s.cls] && D.worlds[s.world] && D.measures[s.measure] && D.scales[s.scale]) { state.cls = s.cls; state.world = s.world; state.measure = s.measure; state.scale = s.scale; } } catch (e) {}
      var figSpan = function (disp, key) { return el("span", { cls: "fig", "data-key": key, "data-tag": "DERIVED", title: "DERIVED. results.json: " + key, text: disp }); };
      var cell = function (plan, scale) { var a = D.cells[plan] && D.cells[plan][scale]; return a && a[state.world] ? a[state.world][state.cls][state.measure] : null; };
      var key = function (plan, scale, end) { return "site/outcomes/" + plan + "/" + scale + "/" + state.world + "/classes/" + state.cls + "/" + state.measure + "/" + end; };
      var scaleOf = function (lo, hi) { var span = Math.log(hi) - Math.log(lo); return function (v) { return (Math.log(v) - Math.log(lo)) / span * 100; }; };
      var powers = function (lo, hi) { var o = []; for (var k = Math.ceil(Math.log(lo) / Math.LN10 - 1e-9); Math.pow(10, k) <= hi * (1 + 1e-9); k++) o.push(k); return o; };
      var track = function (c, pos) {
        var t = el("span", { cls: "rc-track", "aria-hidden": "true" });
        var one = el("i", { cls: "rc-one" }); one.style.left = pos(1) + "%"; t.appendChild(one);
        if (c) { var b = el("i", { cls: "rc-bar" }), l = pos(c[2]), w = pos(c[3]) - l; b.style.left = Math.min(l, 99) + "%"; b.style.width = Math.max(w, 0) + "%"; t.appendChild(b); }
        return t;
      };
      var axis = function (lo, hi, pos) {
        var tr = el("span", { cls: "rc-axis-track" });
        powers(lo, hi).forEach(function (k) {
          var v = Math.pow(10, k), txt = (k >= 0 ? Math.round(v).toLocaleString("en-US") : String(parseFloat(v.toPrecision(1)))) + "\u00d7";
          var i = el("i", k === 0 ? { cls: "one" } : {}, [el("b", { "data-axis": "", text: txt })]); i.style.left = pos(v) + "%"; tr.appendChild(i);
        });
        return el("div", { cls: "rc-axis", "aria-hidden": "true" }, [tr, el("span", { cls: "rc-axis-pad" })]);
      };
      var gridlines = function (lo, hi, pos) {
        var g = powers(lo, hi).filter(function (k) { return k !== 0; }).map(function (k) { var p = pos(Math.pow(10, k)).toFixed(2) + "%"; return "linear-gradient(90deg,transparent calc(" + p + " - .5px),var(--grid) calc(" + p + " - .5px),var(--grid) calc(" + p + " + .5px),transparent calc(" + p + " + .5px))"; });
        return g.length ? g.join(",") : "none";
      };
      var radios = function (name, items, cur, onpick) {
        var box = sw.querySelector('[data-ctl="' + name + '"]'); box.textContent = "";
        Object.keys(items).forEach(function (id) {
          var b = el("button", { type: "button", cls: "chip", role: "radio", "aria-checked": id === cur ? "true" : "false", text: items[id].short || items[id].label });
          b.addEventListener("click", function () { onpick(id); var again = box.querySelector('[aria-checked="true"]'); if (again) again.focus(); });
          box.appendChild(b);
        });
      };
      var selects = function (name, items, cur, onpick) {
        var s = sw.querySelector('[data-ctl="' + name + '"]'); s.textContent = "";
        Object.keys(items).forEach(function (id) { var o = el("option", { value: id, text: items[id].label }); if (id === cur) o.selected = true; s.appendChild(o); });
        s.onchange = function () { onpick(s.value); };
      };
      var render = function () {
        store("switcher", JSON.stringify({ cls: state.cls, world: state.world, measure: state.measure, scale: state.scale }));
        radios("cls", D.classes, state.cls, function (v) { state.cls = v; render(); });
        radios("world", D.worlds, state.world, function (v) { state.world = v; render(); });
        selects("measure", D.measures, state.measure, function (v) { state.measure = v; render(); });
        selects("scale", D.scales, state.scale, function (v) { state.scale = v; render(); });
        var W = D.worlds[state.world], C = D.classes[state.cls];
        var lo = 1, hi = 1, rows = [];
        D.plans.forEach(function (p) {
          var sc = state.scale, c = cell(p.id, sc), note = null;
          if (!c && sc === "matched_scale") { note = D.na[p.id] || null; }
          rows.push({ p: p, c: c, sc: sc, note: note });
          if (c) { lo = Math.min(lo, c[2]); hi = Math.max(hi, c[3]); }
        });
        lo = Math.min(lo * 0.8, 0.5); hi = Math.max(hi * 1.25, 2); /* never zoom in closer than half to double */
        var pos = scaleOf(lo, hi);
        out.textContent = "";
        var ctx = el("div", { cls: "sw-ctx" }, [el("h3", { text: C.label + " \u00b7 " + W.short })]);
        ctx.appendChild(el("p", {}, [el("b", { text: "The household. " }), C.definition]));
        if (D.today && D.today[state.cls]) ctx.appendChild(el("p", { cls: "sw-today" }, [el("b", { text: "Today. " }), "About ", el("span", { cls: "fig", "data-key": "site/feels_like_2026/base_2025_income_in_2026_dollars/" + state.cls, "data-tag": "DERIVED", title: "DERIVED. results.json: site/feels_like_2026/base_2025_income_in_2026_dollars/" + state.cls, text: D.today[state.cls] }), " a year, in late-2026 dollars. " + (D.feels_note || "")]));
        var wp = el("p", {}, [el("b", { text: "The world. " }), W.label + ". "]);
        W.facts.forEach(function (f, i) { wp.appendChild(doc.createTextNode(f[0] + " ")); wp.appendChild(el("span", { cls: "fig", "data-key": f[2], "data-tag": "DERIVED", title: "DERIVED. results.json: " + f[2], text: f[1] })); wp.appendChild(doc.createTextNode(f[3] + (i < W.facts.length - 1 ? " " : ""))); });
        ctx.appendChild(wp);
        ctx.appendChild(el("p", {}, [el("b", { text: "The measure. " }), D.measures[state.measure].explain + " " + D.scales[state.scale].explain]));
        out.appendChild(ctx);
        if (D.families) {
          var keyList = el("ul", { cls: "sw-key", "aria-label": "Plan families" });
          Object.keys(D.families).forEach(function (f) { keyList.appendChild(el("li", {}, [el("span", { cls: "fchip fam-" + f }, [icon(f), D.families[f].label])])); });
          out.appendChild(keyList);
        }
        out.appendChild(el("p", { cls: "rc-legend" }, [el("span", {}, [el("i", { cls: "any" }), "Range across every variant we ran"]), el("span", {}, [el("i", { cls: "one" }), "Income in 2025"])]));
        var chart = el("div", { cls: "rc sw-rc" }); chart.style.setProperty("--gridlines", gridlines(lo, hi, pos));
        chart.appendChild(axis(lo, hi, pos));
        var lastTier = null;
        rows.forEach(function (r) {
          var p = r.p;
          if (D.tiers[p.tier] !== lastTier) { lastTier = D.tiers[p.tier]; chart.appendChild(el("p", { cls: "sw-group", text: lastTier })); }
          var row = el("div", { cls: "sw-row fam-" + (p.fam || "none") });
          var nm = el("div", { cls: "rc-name" }, [icon(p.fam || "none"), el("a", { href: p.page, text: p.short })]);
          if (p.fam && D.families && D.families[p.fam]) nm.appendChild(el("span", { cls: "vh", text: " (" + D.families[p.fam].label + ")" }));
          row.appendChild(nm);
          if (r.c) {
            var val = el("span", { cls: "rc-val" }, [figSpan(r.c[0], key(p.id, r.sc, "low")), " to ", figSpan(r.c[1], key(p.id, r.sc, "high"))]);
            var fz = D.feels && D.feels[p.id] && D.feels[p.id][r.sc] && D.feels[p.id][r.sc][state.world] && D.feels[p.id][r.sc][state.world][state.cls] ? D.feels[p.id][r.sc][state.world][state.cls][state.measure] : null;
            if (fz) {
              var fk = function (end) { return "site/feels_like_2026/outcomes/" + p.id + "/" + r.sc + "/" + state.world + "/" + state.cls + "/" + state.measure + "/" + end; };
              row.appendChild(el("p", { cls: "sw-usd" }, fz[0] === fz[1] ? ["Feels like ", figSpan(fz[0], fk("low")), " a year"] : ["Feels like ", figSpan(fz[0], fk("low")), " to ", figSpan(fz[1], fk("high")), " a year"]));
            }
            var bz = state.measure === "in_2040" && D.buys && D.buys[p.id] && D.buys[p.id][r.sc] && D.buys[p.id][r.sc][state.world] ? D.buys[p.id][r.sc][state.world][state.cls] : null;
            if (bz) {
              var bk = function (end, s) { return "site/outcomes/" + p.id + "/" + r.sc + "/" + state.world + "/classes/" + state.cls + "/in_2040/buys_at_" + end + "/" + s; };
              var part = function (lab, i, s) { return bz[0][i] === bz[1][i] ? [lab, figSpan(bz[0][i], bk("low", s)), "\u00d7"] : [lab, figSpan(bz[0][i], bk("low", s)), " to ", figSpan(bz[1][i], bk("high", s)), "\u00d7"]; };
              row.appendChild(el("p", { cls: "sw-buys" }, [].concat(["Buys: "], part("goods and services ", 0, "goods_and_services"), ["; "], part("housing ", 1, "housing"), ["; "], part("ranked things ", 2, "ranked"))));
            }
            row.appendChild(el("div", { cls: "rc-line" }, [track(r.c, pos), val]));
            var open = !!state.open[p.id];
            var btn = el("button", { type: "button", cls: "sw-why", "aria-expanded": open ? "true" : "false", text: open ? "Hide what sets this range" : "What sets this range?" });
            btn.setAttribute("data-plan", p.id);
            btn.addEventListener("click", function () { state.open[p.id] = !state.open[p.id]; render(); var again = out.querySelector('.sw-why[data-plan="' + p.id + '"]'); if (again) again.focus(); });
            row.appendChild(btn);
            if (open) row.appendChild(el("div", { cls: "sw-drv" }, [el("p", {}, [el("b", { text: "Low end: " }), D.whens[r.c[4]] + "."]), el("p", {}, [el("b", { text: "High end: " }), D.whens[r.c[5]] + "."])]));
          } else {
            row.appendChild(el("p", { cls: "sw-na", text: r.note || "Not run at this size." }));
          }
          chart.appendChild(row);
        });
        out.appendChild(chart);
        out.appendChild(el("p", { cls: "rc-note", text: D.note }));
      };
      render();
    }
    window.__siteReady = true;
  } catch (err) {
    root.className = "";   /* anything went wrong: show everything, as if the script had never run */
    all("details[data-fold]").forEach(function (d) { d.open = true; });
    throw err;
  }
})();

/* ---- the map of where the work comes from: a family filter, a step through time, and a panel for the place you choose.
   Without this script the map is a still image, each mark links to its place in the list below, and the list is open. ---- */
(function () {
  "use strict";
  var doc = document;
  try {
    [].forEach.call(doc.querySelectorAll("[data-map]"), function (root) {
      var scope = root.parentElement, fam = "all", step = -1;
      var marks = [].slice.call(root.querySelectorAll("a.mk")), detail = root.querySelector(".map-detail"), shown = null;
      var chips = [].slice.call(root.querySelectorAll("[data-mf]")), steps = [].slice.call(root.querySelectorAll(".map-step"));
      function count(m) { var c = {}; try { c = JSON.parse(m.getAttribute("data-c")); } catch (e) {} var a = c[fam] || []; return a.length ? (a[step < 0 ? a.length - 1 : step] || 0) : 0; }
      function famOk(li) { return fam === "all" || li.getAttribute("data-fam") === fam; }
      function fill() {
        if (!detail) return;
        var src = shown && doc.getElementById("from-" + shown);
        if (!src) { detail.innerHTML = '<p class="small">Choose a place on the map to see who is there.</p>'; return; }
        var c = src.cloneNode(true), tmp = doc.createElement("div"); c.removeAttribute("id");
        [].forEach.call(c.querySelectorAll("li[data-fam]"), function (li) { if (!famOk(li)) li.parentNode.removeChild(li); });
        while (c.firstChild) tmp.appendChild(c.firstChild);
        detail.innerHTML = ""; while (tmp.firstChild) detail.appendChild(tmp.firstChild);
      }
      function draw() {
        root.className = root.className.replace(/\s*fam-\w+/g, "") + (fam === "all" ? "" : " fam-" + fam);
        marks.forEach(function (m) {
          var n = count(m), base = +m.ownerSVGElement.getAttribute("data-base") || 12;
          m.style.display = n ? "" : "none";
          if (n) m.querySelector(".mk-halo").setAttribute("r", (base * (0.75 + 0.62 * Math.sqrt(n))).toFixed(1));
          if (m.getAttribute("data-p") === shown) m.classList.add("on"); else m.classList.remove("on");
        });
        [].forEach.call(scope.querySelectorAll(".map-list li[data-fam], .map-unplaced li[data-fam]"), function (li) { li.hidden = !famOk(li); });
        [].forEach.call(scope.querySelectorAll(".map-place"), function (p) { p.hidden = !p.querySelector("li[data-fam]:not([hidden]), li.others"); });
        fill();
      }
      chips.forEach(function (b) { b.addEventListener("click", function () { fam = b.getAttribute("data-mf"); chips.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); }); draw(); }); });
      steps.forEach(function (b) { b.addEventListener("click", function () { step = +b.getAttribute("data-step"); steps.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); }); draw(); }); });
      marks.forEach(function (m) {
        m.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); shown = m.getAttribute("data-p"); draw(); });
        m.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); shown = m.getAttribute("data-p"); draw(); } });
      });
    });
  } catch (e) { /* the still map and the list remain */ }
})();
