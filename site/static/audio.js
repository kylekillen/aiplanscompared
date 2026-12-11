/* Plans review site: the listen player. Progressive enhancement only.
   The page carries its own section list in #au-data (written by build_audio.py), and audio/everything.js carries the list for the
   whole site in reading order. No audio is requested until the reader asks for it. One <audio> element plays a queue section by
   section, which is what lets it keep going with the phone locked or the tab in the background. The queue is either this page
   ("This page") or every page in reading order ("Everything"). In "Everything" the player never navigates: it stays on the page
   the reader started on and reads the next page's sections from the site-wide list, because a phone will not let a freshly loaded
   page start sound without a tap. Speed is remembered across pages and visits; position is remembered per page and for the whole. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var host = doc.querySelector(".au"), dataEl = doc.getElementById("au-data");
  if (!host || !dataEl || !window.Audio) return;
  var M; try { M = JSON.parse(dataEl.textContent); } catch (e) { return; }
  /* A long section is heard in parts of two to four minutes: a part carries g (the index, on its page, of the section's first
     part) and n (its number); h marks a part that starts at a sub-heading. */
  var OWN = (M.sections || []).map(function (s, i) { return { t: s.t, f: s.f, d: s.d, k: s.k, g: s.g, n: s.n, h: s.h, p: M.page, pt: M.short || M.title, pf: M.title, j: i, own: true }; });
  if (!OWN.length) return;
  var ownStarts = [], ownTotal = 0; OWN.forEach(function (s) { ownStarts.push(ownTotal); ownTotal += s.d; });
  /* the whole site, in reading order */
  var A = window.__auAll && window.__auAll.pages && window.__auAll.pages.length ? window.__auAll : null, ALL = [], PAGES = [], ownP = -1, allStarts = [], allTotal = 0;
  if (A) A.pages.forEach(function (pg, pi) {
    var own = pg.page === M.page; if (own) ownP = pi;
    PAGES.push({ page: pg.page, title: pg.short || pg.title, first: ALL.length, n: pg.sections.length, d: pg.total });
    pg.sections.forEach(function (s, j) { allStarts.push(allTotal); allTotal += s.d; ALL.push({ t: s.t, f: s.f, d: s.d, k: s.k, g: s.g, n: s.n, h: s.h, p: pg.page, pt: pg.short || pg.title, pf: pg.title, j: j, own: own, pi: pi }); });
  });
  if (!ALL.length) A = null;
  var RM = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);
  var SPEEDS = [0.75, 1, 1.25, 1.5, 1.75, 2];
  var NS = "http://www.w3.org/2000/svg";
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { return null; } }
  function read(k) { try { return JSON.parse(store(k) || "null"); } catch (e) { return null; } }
  function el(tag, attrs, kids) {
    var n = doc.createElement(tag), k;
    for (k in attrs || {}) { if (k === "text") n.textContent = attrs[k]; else if (k === "cls") n.className = attrs[k]; else n.setAttribute(k, attrs[k]); }
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === "string" ? doc.createTextNode(c) : c); });
    return n;
  }
  var PATHS = {
    play: "M8 5.5v13l11-6.5z", pause: "M7 5h3.6v14H7zM13.4 5H17v14h-3.6z",
    back: "M12 5a7.5 7.5 0 1 1-7.2 5.4M12 5l3.2-2.8M12 5l3.2 2.8", fwd: "M12 5a7.5 7.5 0 1 0 7.2 5.4M12 5 8.8 2.2M12 5 8.8 7.8",
    list: "M9 7h11M9 12h11M9 17h11M4.5 7h.5M4.5 12h.5M4.5 17h.5", x: "M6 6l12 12M18 6 6 18"
  };
  function svg(name, solid) {
    var s = doc.createElementNS(NS, "svg"), p = doc.createElementNS(NS, "path");
    s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "au-svg" + (solid ? " solid" : "")); s.setAttribute("aria-hidden", "true"); s.setAttribute("focusable", "false");
    p.setAttribute("d", PATHS[name]); s.appendChild(p); return s;
  }
  function setIcon(node, name, solid) { node.textContent = ""; node.appendChild(svg(name, solid)); }
  function clock(t) {
    t = Math.max(0, Math.floor(t)); var h = Math.floor(t / 3600), m = Math.floor(t % 3600 / 60), s = t % 60;
    return (h ? h + ":" + (m < 10 ? "0" : "") : "") + m + ":" + (s < 10 ? "0" : "") + s;
  }
  function spoken(t) {
    t = Math.max(0, Math.round(t)); var h = Math.floor(t / 3600), m = Math.floor(t % 3600 / 60), s = t % 60, out = [];
    if (h) out.push(h + (h === 1 ? " hour" : " hours")); if (m) out.push(m + (m === 1 ? " minute" : " minutes")); if (!h && (s || !m)) out.push(s + (s === 1 ? " second" : " seconds"));
    return out.join(" ");
  }
  function dur(t) { var m = Math.round(Math.max(0, t) / 60); return m < 1 ? "under 1 min" : m < 60 ? m + " min" : Math.floor(m / 60) + " h" + (m % 60 ? " " + (m % 60) + " min" : ""); }
  function rateLabel(v) { return String(v) + "\u00d7"; }

  /* ---- state ---- */
  var speed = parseFloat(store("au:speed")); if (SPEEDS.indexOf(speed) < 0) speed = 1;
  var POS = "au:pos:" + M.page;
  var mode = "page", S = OWN, N = OWN.length, starts = ownStarts, total = ownTotal, cur = 0, pending = 0;
  var ownPos = { i: 0, t: 0 }, allPos = null;   /* where the reader is on this page, and in the whole site */
  var audio = null, loaded = -1, wantPlay = false, ended = false, dragging = false, lastSave = 0, warmed = "", warmEl = null, bar = null, ui = {}, lastAnchor = null, resume = false;
  function setQueue(m) {
    mode = m; S = m === "all" ? ALL : OWN; N = S.length;
    starts = m === "all" ? allStarts : ownStarts; total = m === "all" ? allTotal : ownTotal;
  }
  function find(page, j, f) {   /* a place in the whole-site queue: the same section if it still exists, otherwise the top of its page */
    for (var i = 0; i < PAGES.length; i++) if (PAGES[i].page === page) {
      var k = PAGES[i].first + j;
      return j >= 0 && j < PAGES[i].n && (!f || ALL[k].f === f) ? { k: k, exact: true } : { k: PAGES[i].first, exact: false };
    }
    return null;
  }
  function readOwn() {
    var s = read(POS); ownPos = { i: 0, t: 0 };
    if (s && OWN[s.i]) ownPos = { i: s.i, t: s.f === OWN[s.i].f ? Math.max(0, Math.min(OWN[s.i].d - 1, +s.t || 0)) : 0 };
  }
  function readAll() {
    var s = A ? read("au:all") : null, at = s ? find(s.p, s.i, s.f) : null; allPos = null;
    if (at) allPos = { k: at.k, t: at.exact ? Math.max(0, Math.min(ALL[at.k].d - 1, +s.t || 0)) : 0 };
  }
  readOwn(); readAll(); cur = ownPos.i; pending = ownPos.t;
  function now() { return audio && loaded === cur && !isNaN(audio.currentTime) && !pending ? audio.currentTime : pending; }
  function pageTime() { return starts[cur] + now(); }

  /* ---- the anchors on the page ---- */
  function anchor(i) { return doc.querySelector('[data-au="' + i + '"]'); }
  function mark(node) { return node && node.tagName === "DETAILS" ? (node.querySelector("summary") || node) : node; }
  function openFor(node) {
    if (!node) return;
    if (node.tagName === "DETAILS") node.open = true;
    for (var d = node.closest ? node.closest("details") : null; d; d = d.parentElement ? d.parentElement.closest("details") : null) d.open = true;
  }
  function reading(prev, next) {
    /* The reader is "with" the voice if the part just read, or anything between it and the next part, is on screen. */
    if (!prev) return true;
    var a = prev.getBoundingClientRect(), b = next ? next.getBoundingClientRect() : a, top = Math.min(a.top, b.top), bottom = Math.max(a.bottom, b.bottom);
    return bottom > 0 && top < window.innerHeight;
  }
  function scrollToNode(node) {
    var pad = (parseFloat(getComputedStyle(root).scrollPaddingTop) || 64) + 34;   /* clear of the sticky rail, with room for the mark around the heading */
    var y = node.getBoundingClientRect().top + window.scrollY - pad;
    if (!RM && window.scrollTo && Math.abs(y - window.scrollY) < 3 * window.innerHeight) window.scrollTo({ top: y, behavior: "smooth" });
    else { root.style.scrollBehavior = "auto"; window.scrollTo(0, y); root.style.scrollBehavior = ""; }
  }
  function unmark() { if (lastAnchor) { lastAnchor.classList.remove("au-now"); lastAnchor = null; } }
  function highlight(i, follow) {
    var a = anchor(i), m = mark(a), prev = lastAnchor;
    var go = !!m && (follow === true || (follow !== false && reading(prev, m)));
    if (prev && prev !== m) prev.classList.remove("au-now");
    if (!m) { lastAnchor = null; return; }
    if (go) openFor(a);
    m.classList.add("au-now"); lastAnchor = m;
    if (go) { for (var r = m.closest(".rv"); r; r = r.parentElement ? r.parentElement.closest(".rv") : null) r.classList.add("in"); scrollToNode(m); }
  }

  /* ---- the audio element ---- */
  function applyRate() {
    if (!audio) return;
    try { audio.preservesPitch = true; audio.mozPreservesPitch = true; audio.webkitPreservesPitch = true; } catch (e) {}
    if (audio.defaultPlaybackRate !== speed) audio.defaultPlaybackRate = speed;
    if (audio.playbackRate !== speed) audio.playbackRate = speed;
  }
  function tryPlay() {
    wantPlay = true; if (mode === "all") store("au:open", "1");
    var p = audio.play(); if (p && p.catch) p.catch(function () { wantPlay = false; sync(); });
  }
  var tries = 0, lastT = 0, retryTimer = null, retryNow = null, wantResume = false;
  function ensure() {
    if (audio) return;
    audio = new Audio(); audio.preload = "auto";
    audio.addEventListener("loadedmetadata", function () { if (pending > 0) { try { audio.currentTime = pending; } catch (e) {} } pending = 0; applyRate(); position(); tick(); });
    audio.addEventListener("play", function () { ended = false; resume = false; if (ui.resume && !ui.resume.hidden) { ui.resume.hidden = true; room(); } applyRate(); sync(); });
    audio.addEventListener("playing", function () { tries = 0; wantResume = false; say(""); applyRate(); sync(); });
    audio.addEventListener("pause", function () { save(true); sync(); });
    audio.addEventListener("ratechange", function () { applyRate(); position(); });
    audio.addEventListener("timeupdate", function () {
      if (loaded === cur && audio.currentTime > 0) lastT = audio.currentTime;
      tick(); save(false);
      /* warm the next section only, well before it is needed (45 s of audio ahead, so a slow phone connection has time and the
         step from one part of a long section to the next is seamless): never the whole queue. The element is kept, so the
         browser does not drop the fetch half way. */
      if (cur + 1 < N && warmed !== S[cur + 1].f && audio.duration && audio.duration - audio.currentTime < 45) { warmed = S[cur + 1].f; warmEl = new Audio(); warmEl.preload = "auto"; warmEl.muted = true; warmEl.src = M.base + warmed; }
    });
    audio.addEventListener("ended", function () {
      if (loaded !== cur) return;
      if (cur + 1 < N) { if (S[cur + 1].p !== S[cur].p) store("au:pos:" + S[cur].p, null); load(cur + 1, 0, true); }   /* straight on, into the next page too */
      else {
        ended = true; wantPlay = false; store("au:pos:" + S[cur].p, null); if (S[cur].own) ownPos = { i: 0, t: 0 };
        if (mode === "all") { store("au:all", null); store("au:open", null); allPos = null; }
        sync(); finish();
      }
    });
    /* A phone on the move drops its connection mid-section all the time. Do not stop: remember the spot, wait, reload the
       same section at that spot and carry on, backing off up to six tries; try at once when the phone says it is online again. */
    audio.addEventListener("error", function () {
      if (!audio.getAttribute("src")) return;
      var was = wantPlay || wantResume, at = lastT || pending || 0, i = cur;
      loaded = -1; pending = at;
      if (was && tries < 6) {
        wantResume = true;
        var wait = [1, 2, 4, 8, 15, 30][tries] * 1000; tries++;
        say("Connection dropped. Reconnecting\u2026");
        clearTimeout(retryTimer);
        retryNow = function () { clearTimeout(retryTimer); retryNow = null; if (wantResume && cur === i && loaded === -1) load(i, at, true, false); };
        retryTimer = setTimeout(retryNow, wait);
        return;
      }
      wantPlay = false; wantResume = false; sync();
      say("The audio for this section could not be loaded. Check the connection and press play to pick up where it stopped.");
    });
    window.addEventListener("online", function () { if (retryNow) retryNow(); });
  }
  function load(i, t, play, follow) {
    ensure();
    cur = i; pending = t || 0; lastT = pending; ended = false;
    if (ui.end) ui.end.hidden = true;
    if (loaded !== i) { loaded = i; audio.src = M.base + S[i].f + (tries ? "?r=" + Date.now() : ""); applyRate(); audio.load(); }   /* on a retry, a fresh address: a bad copy held by the browser or the network must not be served again */
    else { try { audio.currentTime = pending; pending = 0; } catch (e) {} }
    if (play) tryPlay();
    section(follow); tick(); position(); sync();
  }
  function toggle() {
    ensure();
    if (ended) { load(0, 0, true, S[0].own ? true : false); return; }
    if (loaded !== cur) { load(cur, pending, true, false); return; }
    if (audio.paused) tryPlay(); else { wantPlay = false; wantResume = false; audio.pause(); }
    sync();
  }
  function seekPage(T, follow) {   /* T is a time in the queue: it may land in another section, or on another page */
    T = Math.max(0, Math.min(total - 0.25, T));
    var i = N - 1; while (i > 0 && starts[i] > T) i--;
    var playing = (audio && !audio.paused) || wantPlay;
    if (audio && loaded === i && i === cur && audio.readyState > 0) { ended = false; if (ui.end) ui.end.hidden = true; try { audio.currentTime = T - starts[i]; } catch (e) {} tick(); position(); save(true); }
    else { var was = cur; load(i, T - starts[i], playing, follow === undefined ? (i !== was ? undefined : false) : follow); }
  }
  function skip(d) { seekPage(pageTime() + d); }
  function setSpeed(v) { speed = v; store("au:speed", String(v)); applyRate(); showSpeed(); position(); tick(); say("Speed " + v + " times"); }
  function save(force) {
    var t = Date.now(); if (!force && t - lastSave < 2000) return; lastSave = t;
    if (ended || !audio || loaded !== cur || pending) return;
    var it = S[cur], at = Math.floor(audio.currentTime || 0);
    store("au:pos:" + it.p, JSON.stringify({ i: it.j, t: at, f: it.f }));
    if (it.own) ownPos = { i: it.j, t: at };
    if (mode === "all") { store("au:all", JSON.stringify({ p: it.p, i: it.j, t: at, f: it.f })); allPos = { k: cur, t: at }; }
  }
  /* ---- this page, or everything ---- */
  function setMode(m) {
    if (m === "all" && !A) m = "page";
    if (m === mode) { paint(); return; }
    save(true);
    var it = S[cur], was = loaded === cur, at;
    if (m === "all") {
      at = find(it.p, it.j, it.f); setQueue("all");
      if (at && at.exact) { cur = at.k; loaded = was ? cur : -1; }   /* the same audio keeps playing; only the queue around it changes */
      else { cur = at ? at.k : 0; pending = 0; loaded = -1; if (audio) { wantPlay = false; audio.pause(); } }
      if (wantPlay || (audio && !audio.paused)) store("au:open", "1");
    } else {
      setQueue("page"); store("au:open", null);
      if (it.own) { cur = it.j; loaded = was ? cur : -1; }
      else { if (audio) { wantPlay = false; audio.pause(); } readOwn(); cur = ownPos.i; pending = ownPos.t; loaded = -1; }   /* it was reading another page: back to this one, paused */
    }
    store("au:mode", m); ended = false; resume = false;
    if (bar) { ui.end.hidden = true; ui.resume.hidden = true; buildList(); paint(); section(false); tick(); position(); room(); }
    sync(); say(m === "all" ? "Everything: the whole site, in reading order" : "This page only");
  }
  function enterAll(k, t, follow) {   /* jump straight to a place in the whole-site queue and play */
    save(true); if (mode !== "all") { setQueue("all"); store("au:mode", "all"); if (bar) { buildList(); paint(); } }
    cur = k; loaded = -1; show(); load(k, t, true, follow);
  }

  /* ---- lock-screen controls ---- */
  var MS = navigator.mediaSession;
  function media() {
    if (!MS || !window.MediaMetadata) return;
    try { MS.metadata = new MediaMetadata({ title: S[cur].t, artist: S[cur].pt, album: M.site }); } catch (e) {}
  }
  function position() {
    if (!MS || !MS.setPositionState || !audio || !audio.duration || !isFinite(audio.duration)) return;
    try { MS.setPositionState({ duration: audio.duration, playbackRate: speed, position: Math.min(audio.currentTime, audio.duration) }); } catch (e) {}
  }
  function toggleTo(on) { ensure(); if (on === (!audio.paused && loaded === cur)) return; toggle(); }
  if (MS) {
    [["play", function () { toggleTo(true); }], ["pause", function () { toggleTo(false); }],
     ["seekbackward", function (d) { skip(-((d && d.seekOffset) || 15)); }], ["seekforward", function (d) { skip((d && d.seekOffset) || 30); }],
     ["previoustrack", function () { if ((audio && audio.currentTime > 4) || cur === 0) seekPage(starts[cur]); else seekPage(starts[cur - 1]); }],
     ["nexttrack", function () { if (cur + 1 < N) seekPage(starts[cur + 1]); }],
     ["seekto", function (d) { if (d && typeof d.seekTime === "number") seekPage(starts[cur] + d.seekTime); }]
    ].forEach(function (h) { try { MS.setActionHandler(h[0], h[1]); } catch (e) {} });
  }

  /* ---- the bar ---- */
  function say(text) { if (ui.live) ui.live.textContent = text; if (ui.note) { var quiet = !text || /^(Speed |Everything: |This page only)/.test(text); ui.note.textContent = quiet ? "" : text; ui.note.hidden = quiet; room(); } }
  function showSpeed() {
    if (!ui.speed) return;
    ui.speed.textContent = rateLabel(speed); ui.speed.setAttribute("aria-label", "Playback speed: " + speed + " times. Change speed");
    [].forEach.call(ui.speeds.children, function (b) { var on = parseFloat(b.getAttribute("data-v")) === speed; b.setAttribute("aria-checked", on ? "true" : "false"); b.tabIndex = on ? 0 : -1; });
  }
  function modeSwitch() {
    var box = el("div", { cls: "aumode", role: "group", "aria-label": "What to play" });
    [["page", "This page"], ["all", "Everything"]].forEach(function (m) {
      var b = el("button", { type: "button", "data-m": m[0], "aria-pressed": "false", text: m[1] });
      b.addEventListener("click", function () { setMode(m[0]); });
      box.appendChild(b);
    });
    return box;
  }
  function paint() {   /* everything in the bar that depends on the mode */
    if (!bar) return;
    [].forEach.call(bar.querySelectorAll(".aumode button"), function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-m") === mode ? "true" : "false"); });
    ui.seek.max = String(Math.floor(total)); ui.seek.setAttribute("aria-label", mode === "all" ? "Position in the whole site" : "Position in this page");
    ui.list.setAttribute("aria-label", mode === "all" ? "Every page and section" : "Sections of this page");
    bar.classList.toggle("is-all", mode === "all");
  }
  function sectionButton(s, i, label) {
    var b = el("button", { type: "button", "data-i": String(i) }, [el("span", { cls: "aup-t", text: label || s.t }), s.k === "detail" && !label ? el("span", { cls: "aup-k", text: "Detail" }) : null, el("span", { cls: "aup-d", text: clock(s.d) })]);
    if (label) b.setAttribute("aria-label", s.t + ", " + clock(s.d));
    b.addEventListener("click", function () { closePop(ui.panel, ui.list, true); load(i, 0, true, S[i].own ? true : false); });
    return el("li", {}, [b]);
  }
  function inGroup(k, i) { return !!S[k] && S[k].n && S[k].p === S[i].p && S[k].g === S[i].g; }
  function listInto(ol, from, to) {   /* sections from..to-1; a section heard in parts is one line with its whole length, its parts under it */
    for (var i = from; i < to; i++) {
      var s = S[i];
      if (!s.n) { ol.appendChild(sectionButton(s, i)); continue; }
      var end = i, sum = 0; while (end < to && inGroup(end, i)) { sum += S[end].d; end++; }
      var top = el("button", { type: "button", cls: "aup-sec", "data-g": String(i), "aria-label": s.t + ", " + clock(sum) + ", in " + (end - i) + " parts" },
        [el("span", { cls: "aup-t", text: s.t }), s.k === "detail" ? el("span", { cls: "aup-k", text: "Detail" }) : null, el("span", { cls: "aup-d", text: clock(sum) })]);
      (function (k) { top.addEventListener("click", function () { closePop(ui.panel, ui.list, true); load(k, 0, true, S[k].own ? true : false); }); })(i);
      var sub = el("ol", { cls: "aup-parts", "aria-label": "Parts of " + s.t });
      for (var k = i; k < end; k++) sub.appendChild(sectionButton(S[k], k, S[k].n === 1 ? "Part 1" : S[k].h ? S[k].t : "Part " + S[k].n));
      ol.appendChild(el("li", { cls: "aup-group" }, [top, sub]));
      i = end - 1;
    }
  }
  function buildList() {
    var body = ui.body; body.textContent = "";
    if (mode !== "all") {
      ui.head.textContent = "Sections of this page \u00b7 " + dur(total);
      var ol = el("ol", { "aria-label": "Sections of this page" }); listInto(ol, 0, N); body.appendChild(ol); return;
    }
    ui.head.textContent = "Everything, in reading order \u00b7 " + dur(total);
    PAGES.forEach(function (pg, pi) {
      var ol = el("ol", { "aria-label": pg.title });
      listInto(ol, pg.first, pg.first + pg.n);
      body.appendChild(el("details", { cls: "aupg", "data-p": String(pi) }, [
        el("summary", {}, [el("span", { cls: "aupg-t", text: pg.title }), pi === ownP ? el("span", { cls: "aup-k", text: "This page" }) : null, el("span", { cls: "aup-d", text: dur(pg.d) })]), ol]));
    });
  }
  function build() {
    if (bar) return;
    ui.kick = el("span", { cls: "aubar-k", text: "Reading" });
    ui.title = el("span", { cls: "aubar-t" });
    ui.close = el("button", { type: "button", cls: "aubar-b aubar-close", "aria-label": "Close the player" }, [svg("x")]);
    ui.seek = el("input", { type: "range", cls: "aubar-seek", min: "0", max: String(Math.floor(total)), step: "1", value: "0", "aria-label": "Position in this page" });
    ui.back = el("button", { type: "button", cls: "aubar-b aubar-skip", "aria-label": "Back 15 seconds" }, [svg("back"), el("span", { "aria-hidden": "true", text: "15" })]);
    ui.play = el("button", { type: "button", cls: "aubar-b aubar-play", "aria-label": "Play" }, [svg("play", true)]);
    ui.fwd = el("button", { type: "button", cls: "aubar-b aubar-skip", "aria-label": "Forward 30 seconds" }, [svg("fwd"), el("span", { "aria-hidden": "true", text: "30" })]);
    ui.time = el("span", { cls: "aubar-time" });
    ui.leftA = el("span", {}); ui.leftB = el("span", {});
    ui.left = el("span", { cls: "aubar-left" }, [ui.leftA, " ", ui.leftB]);   /* the whole length, then what is left at this speed */
    ui.speed = el("button", { type: "button", cls: "aubar-b aubar-speed", "aria-haspopup": "true", "aria-expanded": "false", "aria-controls": "au-speeds" });
    ui.list = el("button", { type: "button", cls: "aubar-b aubar-list", "aria-haspopup": "true", "aria-expanded": "false", "aria-controls": "au-sections", "aria-label": "Sections of this page" }, [svg("list"), el("span", { cls: "aubar-list-l", text: "Sections" })]);
    ui.note = el("p", { cls: "aubar-note", hidden: "" });
    ui.live = el("p", { cls: "vh", role: "status", "aria-live": "polite" });
    ui.end = el("div", { cls: "aubar-end", hidden: "" });
    ui.go = el("button", { type: "button", cls: "aubar-go", text: "Continue listening" });
    ui.resumeT = el("span", {});
    ui.resume = el("div", { cls: "aubar-end aubar-resume", hidden: "" }, [ui.resumeT, ui.go]);
    ui.speeds = el("div", { cls: "aupop", id: "au-speeds", role: "radiogroup", "aria-label": "Playback speed", hidden: "" });
    SPEEDS.forEach(function (v) {
      var b = el("button", { type: "button", role: "radio", "aria-checked": "false", "data-v": String(v), text: rateLabel(v) });
      b.addEventListener("click", function () { setSpeed(v); closePop(ui.speeds, ui.speed, true); });
      ui.speeds.appendChild(b);
    });
    ui.head = el("p", { cls: "aupanel-h" }); ui.body = el("div", { cls: "aupanel-body" });
    ui.panel = el("div", { cls: "aupanel", id: "au-sections", hidden: "" }, [el("div", { cls: "aupanel-top" }, [A ? modeSwitch() : null, ui.head]), ui.body]);
    bar = el("section", { cls: "aubar", "aria-label": "Audio player", hidden: "" }, [
      ui.speeds, ui.panel,
      el("div", { cls: "aubar-in" }, [
        el("div", { cls: "aubar-top" }, [el("p", { cls: "aubar-title" }, [ui.kick, ui.title]), ui.time, ui.close]),
        ui.end, ui.resume, ui.note, ui.seek,
        el("div", { cls: "aubar-meta" }, [A ? modeSwitch() : null, ui.left]),
        el("div", { cls: "aubar-row" }, [ui.back, ui.play, ui.fwd, ui.speed, ui.list])
      ]), ui.live]);
    doc.body.appendChild(bar);
    buildList(); paint();
    ui.close.addEventListener("click", function () { if (audio) { wantPlay = false; audio.pause(); } save(true); store("au:open", null); hide(); });
    ui.play.addEventListener("click", toggle);
    ui.go.addEventListener("click", function () { ensure(); ui.play.focus({ preventScroll: true }); if (audio.paused || loaded !== cur) load(cur, now(), true, S[cur].own ? true : false); });
    ui.back.addEventListener("click", function () { skip(-15); });
    ui.fwd.addEventListener("click", function () { skip(30); });
    ui.seek.addEventListener("input", function () { dragging = true; label(+ui.seek.value); ui.seek.style.setProperty("--p", (total ? +ui.seek.value / total * 100 : 0) + "%"); });
    ui.seek.addEventListener("change", function () { dragging = false; seekPage(+ui.seek.value); });
    ui.speed.addEventListener("click", function () { togglePop(ui.speeds, ui.speed, ui.panel, ui.list); });
    ui.list.addEventListener("click", function () { togglePop(ui.panel, ui.list, ui.speeds, ui.speed); });
    [ui.speeds, ui.body].forEach(function (box) {
      box.addEventListener("keydown", function (e) {
        var both = box === ui.speeds, d = e.key === "ArrowDown" || (both && e.key === "ArrowRight") ? 1 : e.key === "ArrowUp" || (both && e.key === "ArrowLeft") ? -1 : 0; if (!d) return;
        var bs = [].filter.call(box.querySelectorAll("button,summary"), function (b) { return b.offsetParent !== null; }), k = bs.indexOf(doc.activeElement); if (k < 0) return;
        e.preventDefault(); bs[(k + d + bs.length) % bs.length].focus();
      });
    });
    doc.addEventListener("keydown", function (e) { if (e.key !== "Escape") return; if (!ui.speeds.hidden) closePop(ui.speeds, ui.speed, true); if (!ui.panel.hidden) closePop(ui.panel, ui.list, true); });
    doc.addEventListener("click", function (e) {
      if (!bar || bar.contains(e.target)) return;
      if (!ui.speeds.hidden) closePop(ui.speeds, ui.speed); if (!ui.panel.hidden) closePop(ui.panel, ui.list);
    });
    window.addEventListener("resize", room);
    showSpeed();
  }
  function togglePop(box, btn, other, otherBtn) {
    if (!other.hidden) closePop(other, otherBtn);
    if (!box.hidden) { closePop(box, btn, true); return; }
    box.hidden = false; btn.setAttribute("aria-expanded", "true");
    if (box === ui.panel && mode === "all") [].forEach.call(ui.body.querySelectorAll("details"), function (d) { d.open = +d.getAttribute("data-p") === S[cur].pi; });
    var f = box.querySelector('[aria-checked="true"],[aria-current="true"]') || box.querySelector("button");
    if (f) {
      if (box === ui.panel) { var r = f.getBoundingClientRect(), q = box.getBoundingClientRect(); box.scrollTop = Math.max(0, box.scrollTop + r.top - q.top - box.clientHeight / 2 + r.height / 2); }
      f.focus({ preventScroll: true });
    }
  }
  function closePop(box, btn, refocus) { box.hidden = true; btn.setAttribute("aria-expanded", "false"); if (refocus) btn.focus({ preventScroll: true }); }
  function room() { if (bar && !bar.hidden) root.style.setProperty("--aubar-h", bar.querySelector(".aubar-in").offsetHeight + "px"); }
  function show() { build(); if (bar.hidden) { bar.hidden = false; root.classList.add("au-on"); } section(false); tick(); sync(); room(); }
  function hide() { if (!bar) return; bar.hidden = true; root.classList.remove("au-on"); unmark(); resting(); if (startBtn) startBtn.focus({ preventScroll: true }); }
  function label(T) {
    if (!ui.time) return;
    ui.time.textContent = clock(T) + " / " + clock(total);
    var whole = dur(total) + " \u00b7", rest = dur((total - T) / speed) + " left" + (speed !== 1 ? " at " + rateLabel(speed) : "");
    if (ui.leftA.textContent !== whole) ui.leftA.textContent = whole; if (ui.leftB.textContent !== rest) ui.leftB.textContent = rest;
    ui.seek.setAttribute("aria-valuetext", spoken(T) + " of " + spoken(total) + (mode === "all" ? ", " + S[cur].pt : ""));
  }
  function tick() { if (!bar || dragging) return; var T = pageTime(); ui.seek.value = String(Math.floor(T)); ui.seek.style.setProperty("--p", (total ? T / total * 100 : 0) + "%"); label(T); }
  function section(follow) {
    if (!bar) return;
    var it = S[cur];
    ui.title.textContent = "";
    if (it.own) { ui.kick.textContent = "Reading"; ui.title.appendChild(doc.createTextNode(it.t)); }
    else {   /* the voice has moved on to another page: say which, and link to it */
      ui.kick.textContent = "Now reading";
      var a = el("a", { href: (M.root || "") + it.p, text: it.pt, title: "Open this page. Tap Continue listening there to pick up at the same spot." });
      a.addEventListener("click", function () { save(true); if (mode === "all") store("au:open", "1"); });
      ui.title.appendChild(a); if (it.j > 0 || it.t !== it.pf) ui.title.appendChild(doc.createTextNode(" \u2014 " + it.t));
    }
    [].forEach.call(ui.body.querySelectorAll("button[data-i]"), function (b) { if (+b.getAttribute("data-i") === cur) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
    [].forEach.call(ui.body.querySelectorAll("button[data-g]"), function (b) { b.classList.toggle("on", !!it.n && +b.getAttribute("data-g") === cur - it.n + 1); });   /* the section line over the part being read */
    if (mode === "all") [].forEach.call(ui.body.querySelectorAll("details"), function (d) { d.classList.toggle("on", +d.getAttribute("data-p") === it.pi); });
    if (!bar.hidden && it.own) highlight(it.j, follow); else unmark();   /* mark the page only when the words being read are on it */
    media();
  }
  function sync() {
    var playing = !!audio && !audio.paused && !ended;
    if (bar) {
      if (ui.play.getAttribute("data-s") !== String(playing)) { ui.play.setAttribute("data-s", String(playing)); setIcon(ui.play, playing ? "pause" : "play", true); ui.play.setAttribute("aria-label", playing ? "Pause" : "Play"); }
      bar.classList.toggle("is-playing", playing);
    }
    if (MS) { try { MS.playbackState = playing ? "playing" : "paused"; } catch (e) {} }
    resting();
  }
  function finish() {
    if (!bar) return;
    var box = ui.end, text, at = A && mode === "page" && ownP >= 0 && ownP + 1 < PAGES.length ? PAGES[ownP + 1] : null;
    box.textContent = "";
    if (mode === "all") { text = "That is the end of the whole site."; box.appendChild(el("span", { text: text })); }
    else {
      text = "That is the end of this page."; box.appendChild(el("span", { text: text }));
      if (at) {   /* one tap carries on into the next page without leaving this one */
        var keep = el("button", { type: "button", cls: "aubar-go aubar-keep", text: "Keep listening: " + at.title });
        keep.addEventListener("click", function () { ui.play.focus({ preventScroll: true }); enterAll(at.first, 0, false); });
        box.appendChild(keep);
        if (M.next) box.appendChild(el("a", { cls: "aubar-next quiet", href: M.next.href, text: "Open that page" }));
        text += " Next: " + at.title;
      } else if (M.next) { box.appendChild(el("a", { cls: "aubar-next", href: M.next.href }, ["Next: " + M.next.title])); text += " Next: " + M.next.title; }
    }
    box.hidden = false; if (ui.live) ui.live.textContent = text; room();
  }

  /* ---- the controls at the top of the page, and "listen from here" on each heading ---- */
  var startBtn = host.querySelector(".au-start"), overBtn = host.querySelector(".au-over"), sIc = host.querySelector(".au-start .au-ic"), sLab = host.querySelector(".au-start .au-l"), sMeta = host.querySelector(".au-start .au-m"), sState = "";
  var allBtn = A ? host.querySelector(".au-all") : null, aIc = allBtn && allBtn.querySelector(".au-ic"), aLab = allBtn && allBtn.querySelector(".au-l"), aMeta = allBtn && allBtn.querySelector(".au-m"), aState = "", noteP = host.querySelector(".au-note");
  function ownTime() { return S[cur].own ? ownStarts[S[cur].j] + now() : ownStarts[ownPos.i] + ownPos.t; }
  function resting() {
    if (!startBtn) return;
    var playing = !!audio && !audio.paused && !ended, open = !!bar && !bar.hidden, it = S[cur];
    var T = ownTime(), mid = !(ended && it.own) && T > 5, st = playing && open && it.own && (mode === "page" || !allBtn) ? "pause" : "play";
    if (st !== sState) { sState = st; setIcon(sIc, st, true); }
    sLab.textContent = st === "pause" ? "Pause" : mid ? "Continue listening" : "Listen to this page";
    sMeta.textContent = mid ? clock(T) + " of " + clock(ownTotal) : dur(ownTotal);
    if (overBtn) overBtn.hidden = !mid || st === "pause";
    if (!allBtn) return;
    var aT = mode === "all" ? pageTime() : allPos ? allStarts[allPos.k] + allPos.t : 0, aMid = !(ended && mode === "all") && aT > 5;
    st = playing && open && mode === "all" ? "pause" : "play";
    if (st !== aState) { aState = st; setIcon(aIc, st, true); }
    aLab.textContent = st === "pause" ? "Pause" : aMid ? "Continue everything" : "Play everything";
    aMeta.textContent = aMid ? clock(aT) + " of " + clock(allTotal) : dur(allTotal);
  }
  if (startBtn) {
    startBtn.hidden = false;
    startBtn.addEventListener("click", function () {
      var open = !!bar && !bar.hidden; show();
      if (mode === "all" && (allBtn || !S[cur].own)) {   /* this button means this page */
        var going = open && S[cur].own && audio && !audio.paused; setMode("page"); if (going) return;
      } else if (open) { toggle(); return; }
      if (ended) load(0, 0, true, false);
      else if (!audio || audio.paused || loaded !== cur) load(cur, now(), true, cur > 0);   /* picking up mid-page: go to the part being read */
    });
    if (overBtn) overBtn.addEventListener("click", function () { store(POS, null); ownPos = { i: 0, t: 0 }; show(); if (mode === "all") setMode("page"); load(0, 0, true, true); });
    resting();
  }
  if (allBtn) {
    allBtn.hidden = false; if (noteP) noteP.hidden = false;
    allBtn.addEventListener("click", function () {
      if (mode === "all" && bar && !bar.hidden) { toggle(); return; }
      readAll();
      if (allPos && allStarts[allPos.k] + allPos.t > 5) enterAll(allPos.k, allPos.t, ALL[allPos.k].own ? true : false);
      else enterAll(0, 0, false);
    });
    resting();
  }
  OWN.forEach(function (s, i) {
    if (s.k === "cont" || i === 0 || (s.n > 1 && !s.h)) return;   /* a part that starts mid-section without a heading gets no button */
    var a = anchor(i); if (!a) return;
    var b = el("button", { type: "button", cls: "au-here", "aria-label": "Listen from here: " + s.t }, [svg("play", true), "Listen from here"]);
    b.addEventListener("click", function (e) {
      e.preventDefault(); e.stopPropagation(); show();
      var k = i; if (mode === "all") { var at = find(M.page, i, s.f); if (at && at.exact) k = at.k; else setMode("page"); }   /* stays in "Everything" if that is what is playing */
      load(k, 0, true, true);
    });
    if (a.tagName === "DETAILS") { var sum = a.querySelector("summary"); if (sum) sum.appendChild(b); }
    else if (a.parentElement && a.parentElement.tagName === "SUMMARY") a.parentElement.appendChild(b);
    else if (/^H[1-6]$/.test(a.tagName)) a.parentNode.insertBefore(b, a.nextSibling);
  });
  window.addEventListener("pagehide", function () { save(true); });
  doc.addEventListener("visibilitychange", function () { if (doc.hidden) save(true); });

  /* arriving from the end of the page before: open the player and start, if the browser allows it without a tap */
  if (location.hash === "#listen") {
    try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {}
    show(); load(cur, pending, true, false);
  } else if (A && allPos && store("au:mode") === "all" && store("au:open") === "1") {
    /* the reader was listening to everything and opened this page (or reloaded): the queue is waiting at the same spot. A browser
       will not start sound on a new page without a tap, so offer one clear button. */
    setQueue("all"); cur = allPos.k; pending = allPos.t; loaded = -1; resume = true;
    show(); ui.resumeT.textContent = "Paused in " + S[cur].pt + ", " + clock(pageTime()) + " into everything."; ui.resume.hidden = false; room();
  }
  window.__auState = function () {   /* read-only, for site/audio_check.py and site/audio_everything_check.py */
    return { cur: cur, loaded: loaded, time: audio ? audio.currentTime : 0, page: pageTime(), rate: audio ? audio.playbackRate : null, speed: speed,
             paused: audio ? audio.paused : true, ended: ended, pitch: audio ? audio.preservesPitch !== false : null, total: total,
             mode: mode, reading: S[cur].p, own: S[cur].own, j: S[cur].j, n: N, src: audio ? audio.currentSrc : "", resume: resume };
  };
  window.__auReady = true;
})();
