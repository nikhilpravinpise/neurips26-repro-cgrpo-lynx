/* LYNX explainer (E5). Plain JS, no dependencies. All text is inserted with textContent, never innerHTML. */
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var COL = {
    ink: "#17202c", muted: "#475264", slate: "#5a6a82", blue: "#1a54ad", blueSoft: "#e4edfb", teal: "#0a6a66",
    tealSoft: "#dff2f0", verm: "#a9340c", vermSoft: "#fbe9e2", line: "#ccd4de", violet: "#5632a3",
  };
  var PILL = {
    wait: { fill: "#fff1c9", stroke: "#85560a", short: "Wait", full: "Wait" },
    hmm: { fill: "#dfeafc", stroke: "#1a54ad", short: "Hmm", full: "Hmm" },
    alternatively: { fill: "#ece4fb", stroke: "#5632a3", short: "Alt.", full: "Alternatively" },
  };

  var state = { data: null, ci: 0, ii: 0, cue: 0 };

  // ---------- tiny DOM helpers ----------
  function S(tag, attrs, kids) {
    var e = document.createElementNS(SVGNS, tag);
    setAttrs(e, attrs);
    addKids(e, kids);
    return e;
  }
  function H(tag, attrs, kids) {
    var e = document.createElement(tag);
    setAttrs(e, attrs);
    addKids(e, kids);
    return e;
  }
  function setAttrs(e, attrs) {
    if (!attrs) return;
    Object.keys(attrs).forEach(function (k) {
      if (attrs[k] !== null && attrs[k] !== undefined && attrs[k] !== false) e.setAttribute(k, attrs[k]);
    });
  }
  function addKids(e, kids) {
    if (kids === undefined || kids === null) return;
    (Array.isArray(kids) ? kids : [kids]).forEach(function (k) {
      if (k === null || k === undefined || k === false) return;
      e.appendChild(typeof k === "object" ? k : document.createTextNode(String(k)));
    });
  }
  function B(text) { return H("b", null, text); }
  function clear(e) { while (e.firstChild) e.removeChild(e.firstChild); }
  function $(id) { return document.getElementById(id); }

  function sigmoid(x) { return 1 / (1 + Math.exp(-x)); }
  function fmtInt(n) { return Math.round(n).toLocaleString("en-US"); }
  function fmtC(c) { return c.toFixed(2); }
  function pct(x, nd) { return x.toFixed(nd === undefined ? 1 : nd) + "%"; }
  function pTxt(p, short) {
    if (p >= 0.995) return "1.0";
    var s = p.toFixed(2);
    return short ? s.replace(/^0/, "") : s;
  }

  function icon(kind, size, color) {
    var s = size || 14;
    var svg = S("svg", { width: s, height: s, viewBox: "-8 -8 16 16", "aria-hidden": "true", focusable: "false" });
    var c = color || (kind === "ok" ? COL.teal : kind === "bad" ? COL.verm : COL.muted);
    var common = { fill: "none", stroke: c, "stroke-width": 2.6, "stroke-linecap": "round", "stroke-linejoin": "round" };
    if (kind === "ok") svg.appendChild(S("path", Object.assign({ d: "M-5 0.5 L-1.5 4 L5.5 -4" }, common)));
    else if (kind === "bad") svg.appendChild(S("path", Object.assign({ d: "M-4.5 -4.5 L4.5 4.5 M4.5 -4.5 L-4.5 4.5" }, common)));
    else {
      [-5, 0, 5].forEach(function (x) { svg.appendChild(S("circle", { cx: x, cy: 0, r: 1.8, fill: c })); });
    }
    return svg;
  }

  // ---------- derived values ----------
  function cs() { return state.data.c_grid; }
  function cur() { return cs()[state.ci]; }
  function ckey(c) { return String(c); }
  function item() { return state.data.items[state.ii]; }
  function thrLg(c) { var v = state.data.calib.thr_lg[ckey(c)]; return v === null || v === undefined ? null : v; }
  function exitIdx(it, c) { var v = it.exit[ckey(c)]; return v === null || v === undefined ? null : v; }

  function outcome(it, c) {
    var e = exitIdx(it, c), l = it.lynx[ckey(c)];
    if (e === null) return { cls: "t-none", ico: "dots", text: "Never stops: full trace" };
    if (l.correct && it.cot.correct) return { cls: "t-ok", ico: "ok", text: "Stops early, still right" };
    if (!l.correct && it.cot.correct) return { cls: "t-bad", ico: "bad", text: "Stops early, now wrong" };
    if (l.correct) return { cls: "t-ok", ico: "ok", text: "Stops early, fixes error" };
    return { cls: "t-bad", ico: "bad", text: "Wrong either way" };
  }

  // ---------- load ----------
  function load() {
    function get(url) {
      return fetch(url).then(function (r) {
        if (!r.ok) throw new Error(url + " " + r.status);
        return r.json();
      });
    }
    return get("data.json").catch(function () { return get("data.sample.json"); });
  }

  function init(data) {
    state.data = data;
    var def = data.source && data.source.default_c;
    var di = cs().indexOf(def);
    state.ci = di >= 0 ? di : Math.floor(cs().length / 2);
    state.ii = 0;
    buildChrome();
    buildPicker();
    selectItem(0, true);
    var rs = null;
    var again = function () {
      if (rs) return;
      rs = requestAnimationFrame(function () { rs = null; renderAll(); });
    };
    window.addEventListener("resize", again);
    if (window.ResizeObserver) {
      var ro = new ResizeObserver(again);
      [$("plotScroll"), $("calib"), $("chAcc"), $("chTok")].forEach(function (e) { ro.observe(e); });
    }
  }

  function buildChrome() {
    var d = state.data;
    $("chipIllus").hidden = !d.illustrative;
    $("chipScale").textContent = d.scale_label;
    $("chipScale").hidden = !!d.illustrative;
    $("chipRule").textContent = d.rule_label;
    var src = d.source || {};
    var runTxt = d.illustrative ? "sample data, not a run" : "run " + (src.run_id || "?") + (src.probe_seed !== undefined ? ", probe seed " + src.probe_seed : "");
    $("chipRun").textContent = runTxt;
    $("legOk").appendChild(icon("ok", 14));
    $("legBad").appendChild(icon("bad", 14));
    var slider = $("cslider");
    slider.max = String(cs().length - 1);
    slider.value = String(state.ci);
    var ticks = $("cticks");
    cs().forEach(function (c, i) { ticks.appendChild(H("span", { "data-i": i }, fmtC(c))); });
    slider.addEventListener("input", function () { setC(parseInt(slider.value, 10)); });
  }

  function buildPicker() {
    var box = $("items");
    state.data.items.forEach(function (it, i) {
      var id = "it" + i;
      var inp = H("input", { type: "radio", name: "item", id: id, value: i });
      inp.addEventListener("change", function () { if (inp.checked) selectItem(i); });
      var lab = H("label", { for: id });
      lab.appendChild(H("span", { class: "badge" }));
      lab.appendChild(H("span", { class: "nm" }, "Problem #" + it.n));
      lab.appendChild(H("span", { class: "tg" }));
      box.appendChild(H("div", { class: "item" }, [inp, lab]));
    });
  }

  function refreshPicker() {
    var c = cur();
    state.data.items.forEach(function (it, i) {
      var inp = $("it" + i);
      var lab = inp.nextSibling;
      var o = outcome(it, c);
      lab.className = o.cls;
      var badge = lab.querySelector(".badge");
      clear(badge);
      badge.appendChild(icon(o.ico, 18));
      lab.querySelector(".tg").textContent = o.text;
      inp.checked = i === state.ii;
    });
    $("pickNote").textContent = "Labels are for c = " + fmtC(c) + " and follow the slider.";
  }

  // ---------- state changes ----------
  function setC(ci) {
    var it = item();
    var prevExit = exitIdx(it, cur());
    var followed = state.cue === prevExit || prevExit === null;
    state.ci = ci;
    var e = exitIdx(it, cur());
    if (followed && e !== null) state.cue = e;
    else if (followed) state.cue = Math.min(state.cue, Math.max(0, it.events.length - 1));
    renderAll();
  }

  function selectItem(i, first) {
    state.ii = i;
    var it = item();
    var e = exitIdx(it, cur());
    state.cue = e !== null ? e : 0;
    renderAll();
    if (first) $("it0").checked = true;
  }

  function selectCue(i, focus) {
    state.cue = i;
    renderPlot(focus);
    renderDetail();
  }

  // ---------- render ----------
  function renderAll() {
    var c = cur();
    var slider = $("cslider");
    slider.value = String(state.ci);
    slider.setAttribute("aria-valuetext", "c = " + fmtC(c));
    Array.prototype.forEach.call($("cticks").children, function (s, i) { s.className = i === state.ci ? "on" : ""; });
    var note = state.data.source && state.data.source.default_c === c ? " (the paper's headline setting)" : "";
    var cr = $("cread");
    clear(cr);
    cr.appendChild(document.createTextNode("c = " + fmtC(c)));
    if (note) cr.appendChild(H("small", null, note));
    refreshPicker();
    renderQuestion();
    renderPlot(false);
    renderResults();
    renderDetail();
    renderCalib();
    renderAgg();
  }

  function renderQuestion() {
    var it = item(), q = $("question");
    clear(q);
    q.appendChild(B("Problem #" + it.n + ". "));
    q.appendChild(document.createTextNode(it.question || "(question text was not saved with the run; this is GSM8K test item #" + it.n + ")"));
    q.title = it.question || "";
  }

  function renderPlot(focus) {
    var svg = $("plot"), scroll = $("plotScroll");
    var hadFocus = focus || svg.contains(document.activeElement);
    clear(svg);
    var it = item(), c = cur(), evs = it.events, n = evs.length;
    var tl = thrLg(c), tp = tl === null ? null : sigmoid(tl), ex = exitIdx(it, c);
    var ml = 34, mr = 10, H_ = 210, BT = 96, BH = 80;
    var avail = Math.max(280, scroll.clientWidth);
    var W = Math.max(avail, ml + mr + Math.max(n, 1) * 26);
    var pw = W - ml - mr;
    svg.setAttribute("width", W);
    svg.setAttribute("height", H_);
    svg.setAttribute("viewBox", "0 0 " + W + " " + H_);
    var defs = S("defs");
    var pat = S("pattern", { id: "hatch", width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
    pat.appendChild(S("rect", { width: 6, height: 6, fill: "#eef1f6" }));
    pat.appendChild(S("rect", { width: 2.5, height: 6, fill: "#b3bfd0" }));
    defs.appendChild(pat);
    svg.appendChild(defs);

    var N = Math.max(1, it.cot.n_think);
    if (n === 0) {
      svg.appendChild(S("text", { x: W / 2, y: 90, "text-anchor": "middle", "font-size": 13 }, "This trace has no cue token (Wait / Hmm / Alternatively), so LYNX never gets a chance to exit."));
      return;
    }
    var colW = pw / n;
    function cx(i) { return ml + colW * (i + 0.5); }
    function tx(tok) { return ml + (Math.min(tok, N) / N) * pw; }

    // column tints: exit column and the part LYNX never generates
    for (var i = 0; i < n; i++) {
      if (ex !== null && i === ex) svg.appendChild(S("rect", { x: ml + colW * i, y: 38, width: colW, height: BT + BH + 30 - 38, fill: COL.blueSoft }));
      else if (ex !== null && i > ex) svg.appendChild(S("rect", { x: ml + colW * i, y: 38, width: colW, height: BT + BH + 30 - 38, fill: "#f1f3f7" }));
    }

    // ruler
    var readEnd = ex === null ? ml + pw : tx(evs[ex].tok);
    svg.appendChild(S("text", { x: ml, y: 11, "font-size": 11.5, style: "fill:" + COL.muted }, "Reasoning trace, " + fmtInt(N) + " tokens" + (ex === null ? "" : ": solid = read by LYNX, hatched = skipped")));
    svg.appendChild(S("rect", { x: ml, y: 17, width: pw, height: 9, rx: 2, fill: "url(#hatch)", stroke: "#b3bfd0" }));
    svg.appendChild(S("rect", { x: ml, y: 17, width: Math.max(1, readEnd - ml), height: 9, rx: 2, fill: COL.blue }));
    for (var j = 0; j < n; j++) {
      var dim = ex !== null && j > ex;
      svg.appendChild(S("line", { x1: tx(evs[j].tok), y1: 26, x2: cx(j), y2: 40, stroke: dim ? "#cfd6e0" : "#8795ab", "stroke-width": 1 }));
      svg.appendChild(S("rect", { x: tx(evs[j].tok) - 1, y: 15, width: 2, height: 13, fill: dim ? "#8f9bb0" : COL.ink }));
    }

    // y axis + grid
    [0, 0.5, 1].forEach(function (v) {
      var y = BT + BH * (1 - v);
      svg.appendChild(S("line", { x1: ml, y1: y, x2: ml + pw, y2: y, stroke: v === 0 ? "#8795ab" : "#dde3ec", "stroke-width": 1 }));
      if (tp === null || Math.abs(y - (BT + BH * (1 - tp))) > 9) svg.appendChild(S("text", { x: ml - 5, y: y + 3.5, "text-anchor": "end", "font-size": 10.5, style: "fill:" + COL.muted }, v === 0 ? "0" : v === 1 ? "1.0" : "0.5"));
    });
    svg.appendChild(S("text", { x: 2, y: BT - 4, "font-size": 11, "font-weight": 700 }, "p"));

    // bars
    var bwid = Math.max(8, Math.min(34, colW * 0.62));
    for (var k = 0; k < n; k++) {
      var p = sigmoid(evs[k].lg), h = Math.max(1.5, p * BH);
      var above = ex === k || (tl !== null && evs[k].lg > tl);
      var post = ex !== null && k > ex;
      var g = S("g", { opacity: post ? 0.4 : 1 });
      g.appendChild(S("rect", {
        x: cx(k) - bwid / 2, y: BT + BH - h, width: bwid, height: h, rx: 2,
        fill: above ? COL.blue : COL.slate, stroke: ex === k ? COL.ink : "none", "stroke-width": 2.5,
      }));
      if (colW >= 26) g.appendChild(S("text", { x: cx(k), y: BT + BH - h - 3, "text-anchor": "middle", "font-size": 10, "font-weight": ex === k ? 700 : 400 }, pTxt(p, colW < 40)));
      svg.appendChild(g);
      var idx = S("text", { x: cx(k), y: BT + BH + 13, "text-anchor": "middle", "font-size": 10.5, style: "fill:" + COL.muted, opacity: post ? 0.5 : 1 }, String(k + 1));
      svg.appendChild(idx);
    }
    svg.appendChild(S("text", { x: ml - 5, y: BT + BH + 13, "text-anchor": "end", "font-size": 10, style: "fill:" + COL.muted }, "cue"));
    if (ex !== null) {
      svg.appendChild(S("text", { x: cx(ex), y: BT + BH + 26, "text-anchor": "middle", "font-size": 11, "font-weight": 800, style: "fill:" + COL.blue }, "STOP"));
    }

    // threshold
    if (tp !== null) {
      var ty = BT + BH * (1 - tp);
      svg.appendChild(S("line", { x1: ml, y1: ty, x2: ml + pw, y2: ty, stroke: COL.ink, "stroke-width": 2, "stroke-dasharray": "6 4" }));
      svg.appendChild(S("rect", { x: 0.5, y: ty - 8, width: ml - 3, height: 16, rx: 3, fill: COL.ink }));
      svg.appendChild(S("text", { x: (ml - 3) / 2 + 0.5, y: ty + 4, "text-anchor": "middle", "font-size": 11, "font-weight": 700, style: "fill:#fff" }, tp.toFixed(2)));
    } else {
      var msg = "At c = " + fmtC(c) + " the threshold is above every possible score: LYNX never exits";
      var mw = msg.length * 6.1 + 12;
      svg.appendChild(S("rect", { x: ml + pw / 2 - mw / 2, y: BT + 4, width: mw, height: 17, rx: 3, fill: "#fff", stroke: COL.ink }));
      svg.appendChild(S("text", { x: ml + pw / 2, y: BT + 16, "text-anchor": "middle", "font-size": 11.5, "font-weight": 600 }, msg));
    }

    // pills + forced-exit glyphs (drawn last so they sit on top)
    var full = colW >= 92;
    var grp = S("g", { role: "radiogroup", "aria-label": "Cue tokens in the trace. Use left and right arrow keys." });
    var pwid = Math.min(full ? 90 : colW - 3, full ? 90 : 46);
    for (var m = 0; m < n; m++) {
      (function (m) {
        var ev = evs[m], st = PILL[ev.word] || PILL.wait, post2 = ex !== null && m > ex, sel = m === state.cue;
        var label = full ? st.full : st.short;
        var gp = S("g", {
          class: "pill" + (sel ? " sel" : ""), role: "radio", "aria-checked": sel ? "true" : "false", tabindex: sel ? 0 : -1, "data-i": m,
          "aria-label": "Cue " + (m + 1) + " of " + n + ", " + (PILL[ev.word] ? PILL[ev.word].full : ev.word) + ", probe confidence " + pTxt(sigmoid(ev.lg)) +
            ", stopping here gives a " + (ev.ec ? "right" : "wrong") + " answer" + (ex === m ? ", LYNX stops here" : ""),
        });
        var px = cx(m) - pwid / 2;
        if (sel) gp.appendChild(S("rect", { x: px - 3, y: 39, width: pwid + 6, height: 26, rx: 13, fill: "none", stroke: COL.ink, "stroke-width": 2 }));
        gp.appendChild(S("rect", { class: "pillbox", x: px, y: 42, width: pwid, height: 20, rx: 10, fill: st.fill, stroke: st.stroke, "stroke-width": sel ? 2.2 : 1.5, opacity: post2 ? 0.55 : 1 }));
        gp.appendChild(S("text", { x: cx(m), y: 56, "text-anchor": "middle", "font-size": full ? 12 : colW < 28 ? 9 : colW < 36 ? 10 : 11, "font-weight": 700, opacity: post2 ? 0.7 : 1 }, label));
        var gl = S("g", { transform: "translate(" + cx(m) + " 74)", opacity: post2 ? 0.45 : 1 });
        gl.appendChild(S("rect", { x: -8, y: -8, width: 16, height: 16, rx: 4, fill: ev.ec ? COL.tealSoft : COL.vermSoft }));
        gl.appendChild(glyphPath(ev.ec));
        gp.appendChild(gl);
        gp.addEventListener("click", function () { selectCue(m, true); });
        gp.addEventListener("keydown", function (e) {
          var t = null;
          if (e.key === "ArrowRight" || e.key === "ArrowDown") t = Math.min(n - 1, m + 1);
          else if (e.key === "ArrowLeft" || e.key === "ArrowUp") t = Math.max(0, m - 1);
          else if (e.key === "Home") t = 0;
          else if (e.key === "End") t = n - 1;
          else if (e.key === " " || e.key === "Enter") t = m;
          if (t !== null) { e.preventDefault(); selectCue(t, true); }
        });
        grp.appendChild(gp);
      })(m);
    }
    svg.appendChild(grp);
    if (hadFocus) {
      var f = svg.querySelector('.pill[tabindex="0"]');
      if (f) f.focus({ preventScroll: false });
    }
  }

  function glyphPath(ok) {
    var c = ok ? COL.teal : COL.verm;
    return S("path", {
      d: ok ? "M-4.5 0.5 L-1.5 3.5 L4.5 -3.5" : "M-3.5 -3.5 L3.5 3.5 M3.5 -3.5 L-3.5 3.5",
      fill: "none", stroke: c, "stroke-width": 2.4, "stroke-linecap": "round", "stroke-linejoin": "round",
    });
  }

  function renderResults() {
    var it = item(), c = cur(), box = $("results"), n = it.events.length;
    var ex = exitIdx(it, c), l = it.lynx[ckey(c)], cot = it.cot;
    clear(box);
    // card 1: where
    var c1 = H("div", { class: "card" });
    c1.appendChild(H("h3", null, "LYNX stops"));
    if (ex !== null) {
      c1.appendChild(H("div", { class: "big" }, "At cue " + (ex + 1) + " of " + n));
      var w = PILL[it.events[ex].word] ? PILL[it.events[ex].word].full : it.events[ex].word;
      c1.appendChild(H("div", { class: "sm" }, "“" + w + "” at token " + fmtInt(it.events[ex].tok) + " of " + fmtInt(cot.n_think)));
    } else {
      c1.appendChild(H("div", { class: "big" }, "Never"));
      c1.appendChild(H("div", { class: "sm" }, n === 0 ? "No cue token in this trace" : "No cue clears the threshold; full trace runs"));
    }
    // card 2: tokens
    var saved = cot.tokens - l.tokens, c2 = H("div", { class: "card" });
    c2.appendChild(H("h3", null, "Tokens vs full CoT"));
    c2.appendChild(H("div", { class: "big" }, saved > 0 ? fmtInt(saved) + " saved (" + pct((100 * saved) / cot.tokens, 0) + ")" : "0 saved"));
    c2.appendChild(H("div", { class: "sm" }, fmtInt(l.tokens) + " vs " + fmtInt(cot.tokens) + " (incl. forced answer)"));
    var tb = H("div", { class: "tokbar", "aria-hidden": "true" });
    tb.appendChild(H("i", { style: "width:" + (100 * l.tokens) / cot.tokens + "%" }));
    tb.appendChild(H("i", { style: "width:" + (100 * Math.max(0, saved)) / cot.tokens + "%" }));
    c2.appendChild(tb);
    // card 3: answer
    var premature = ex !== null && cot.correct && !l.correct;
    var c3 = H("div", { class: "card " + (ex === null ? "" : l.correct ? "good" : "bad") });
    c3.appendChild(H("h3", null, ex === null ? "Answer (no exit)" : "Answer at the exit"));
    var big = H("div", { class: "big" });
    var okNow = ex === null ? cot.correct : l.correct;
    big.appendChild(H("span", { class: "ico" }, icon(okNow ? "ok" : "bad", 18)));
    big.appendChild(document.createTextNode(okNow ? "Right" : "Wrong"));
    c3.appendChild(big);
    var sm = "Full trace: " + (cot.correct ? "right" : "wrong") + " (answered " + (cot.answer || "nothing") + ", gold " + it.gold + ")";
    c3.appendChild(H("div", { class: "sm" }, premature ? "Premature exit: the full trace was right. " + sm : sm));
    [c1, c2, c3].forEach(function (x) { box.appendChild(x); });
  }

  function renderDetail() {
    var it = item(), c = cur(), box = $("cueDetail"), n = it.events.length;
    clear(box);
    if (n === 0) {
      box.appendChild(H("div", { class: "meta" }, "Select a problem with cues to see the text around each one."));
      return;
    }
    var i = Math.min(state.cue, n - 1), ev = it.events[i], ex = exitIdx(it, c), tl = thrLg(c);
    var w = PILL[ev.word] ? PILL[ev.word].full : ev.word;
    var status;
    if (ex === i) status = "LYNX stops here";
    else if (ex !== null && i > ex) status = "after the stop: LYNX never generates this";
    else if (tl === null) status = "threshold above every score: keeps thinking";
    else status = "below the threshold: keeps thinking";
    var meta = H("div", { class: "meta" });
    meta.appendChild(H("span", null, [B("Cue " + (i + 1) + " of " + n + ": “" + w + "”"), " at token " + fmtInt(ev.tok)]));
    meta.appendChild(H("span", null, ["probe p = ", B(pTxt(sigmoid(ev.lg))), tl === null ? "" : " (threshold " + sigmoid(tl).toFixed(2) + ")"]));
    meta.appendChild(H("span", null, B(status)));
    var ans = H("span", null);
    ans.appendChild(H("span", { class: "ico" }, icon(ev.ec ? "ok" : "bad", 14)));
    ans.appendChild(document.createTextNode("stopping here would give a " + (ev.ec ? "right" : "wrong") + " answer"));
    meta.appendChild(ans);
    box.appendChild(meta);
    var ex2 = H("div", { class: "ex" });
    ex2.appendChild(document.createTextNode(ev.ctx.pre + " "));
    ex2.appendChild(H("mark", null, ev.ctx.w));
    ex2.appendChild(document.createTextNode(" " + ev.ctx.post));
    box.appendChild(ex2);
  }

  // ---------- concept panel: calibration histogram ----------
  function renderCalib() {
    var d = state.data, cal = d.calib, c = cur(), svg = $("calib");
    clear(svg);
    var W = Math.max(200, svg.clientWidth), Hh = 148, ml = 6, mr = 6, top = 22, bot = 112;
    var pw = W - ml - mr;
    svg.setAttribute("viewBox", "0 0 " + W + " " + Hh);
    var tl = thrLg(c), tp = tl === null ? null : sigmoid(tl);
    var NB = 20;
    function hist(arr) {
      var h = new Array(NB).fill(0);
      arr.forEach(function (lg) { var b = Math.min(NB - 1, Math.floor(sigmoid(lg) * NB)); h[b] += 1; });
      return h.map(function (x) { return x / Math.max(1, arr.length); });
    }
    var hw = hist(cal.wrong_lg), hr = hist(cal.right_lg);
    var ymax = Math.max.apply(null, hw.concat(hr)) || 1;
    var bwd = pw / NB;
    var defs = S("defs");
    var tx = tp === null ? ml + pw + 1 : ml + tp * pw;
    defs.appendChild(S("clipPath", { id: "clipL" }, S("rect", { x: 0, y: 0, width: Math.max(0, tx), height: Hh })));
    defs.appendChild(S("clipPath", { id: "clipR" }, S("rect", { x: tx, y: 0, width: Math.max(0, W - tx), height: Hh })));
    svg.appendChild(defs);
    function bars(arr, kind, clip, strong) {
      var g = S("g", { "clip-path": "url(#" + clip + ")" });
      arr.forEach(function (v, b) {
        var h = (v / ymax) * (bot - top);
        if (kind === "wrong") g.appendChild(S("rect", { x: ml + b * bwd + 1, y: bot - h, width: bwd - 2, height: h, fill: COL.verm, opacity: strong ? 0.95 : 0.3 }));
        else g.appendChild(S("rect", { x: ml + b * bwd + 1.5, y: bot - h, width: bwd - 3, height: h, fill: strong ? "#bfe3df" : COL.tealSoft, stroke: COL.teal, "stroke-width": 1.4, opacity: strong ? 1 : 0.55 }));
      });
      return g;
    }
    svg.appendChild(bars(hr, "right", "clipL", false));
    svg.appendChild(bars(hr, "right", "clipR", true));
    svg.appendChild(bars(hw, "wrong", "clipL", false));
    svg.appendChild(bars(hw, "wrong", "clipR", true));
    svg.appendChild(S("line", { x1: ml, y1: bot, x2: ml + pw, y2: bot, stroke: "#8795ab" }));
    [0, 0.25, 0.5, 0.75, 1].forEach(function (v) {
      svg.appendChild(S("text", { x: ml + v * pw, y: bot + 13, "text-anchor": v === 0 ? "start" : v === 1 ? "end" : "middle", "font-size": 10.5, style: "fill:" + COL.muted }, String(v)));
    });
    svg.appendChild(S("text", { x: ml + pw / 2, y: Hh - 6, "text-anchor": "middle", "font-size": 11, style: "fill:" + COL.muted }, "probe confidence p, on calibration cues"));
    if (tp !== null) {
      svg.appendChild(S("line", { x1: tx, y1: top - 4, x2: tx, y2: bot, stroke: COL.ink, "stroke-width": 2, "stroke-dasharray": "5 3" }));
    }
    // legend
    svg.appendChild(S("rect", { x: ml, y: 3, width: 10, height: 10, fill: COL.verm }));
    svg.appendChild(S("text", { x: ml + 14, y: 12, "font-size": 11 }, "stopping would be wrong"));
    svg.appendChild(S("rect", { x: ml + 142, y: 3.5, width: 10, height: 9, fill: "#bfe3df", stroke: COL.teal, "stroke-width": 1.4 }));
    svg.appendChild(S("text", { x: ml + 156, y: 12, "font-size": 11 }, "stopping would be right"));

    var m0 = cal.m0, k = cal.k[ckey(c)];
    function frac(arr) { if (tl === null) return 0; return (100 * arr.filter(function (v) { return v > tl; }).length) / Math.max(1, arr.length); }
    var wAbove = frac(cal.wrong_lg), rAbove = frac(cal.right_lg);
    var nominal = 100 * (1 - c);
    var gs = d.aggregate.lynx[ckey(c)];
    var cap = $("calibCap");
    clear(cap);
    cap.appendChild(document.createTextNode("Right of the dashed line LYNX exits. Wrong-stop cues there: "));
    cap.appendChild(B(pct(wAbove) + " (promise: at most " + pct(nominal, 0) + ")"));
    cap.appendChild(document.createTextNode("; right-stop cues kept: "));
    cap.appendChild(B(pct(rAbove)));
    cap.appendChild(document.createTextNode(". On GSM8K (after the MATH to GSM8K shift) the measured wrong-cue rate is "));
    cap.appendChild(B(pct(100 * gs.wrong_event_above_thr)));
    cap.appendChild(document.createTextNode(gs.wrong_event_above_thr * 100 > nominal + 0.05 ? ", above the nominal level." : "."));

    var ex = $("explain");
    clear(ex);
    ex.appendChild(H("li", null, [B("Set the threshold. "), "Take the " + fmtInt(m0) + " calibration cues where stopping would be wrong and sort their scores. The threshold is the k-th lowest, k = " + fmtInt(k) + " at c = " + fmtC(c) + (k > m0 ? " (more than m0, so no threshold: never exit)." : ".")]));
    ex.appendChild(H("li", null, [B("What that buys. "), "If a new wrong cue is exchangeable with those, it clears the threshold with chance at most 1 - c = " + pct(nominal, 0) + ". It is a rate over wrong cues, fixed before any question is seen."]));
  }

  // ---------- aggregate strip ----------
  function renderAgg() {
    var d = state.data, a = d.aggregate, c = cur(), grid = cs();
    $("aggTitle").textContent = "All " + fmtInt(a.n_items) + " GSM8K problems, not just the one above. Ours: " + d.scale_label + ". Paper: Table 2, n = " + fmtInt(d.paper.n) + ", full probe scale.";
    var g = a.lynx[ckey(c)];
    var pi = grid.indexOf(d.paper.c);
    lineChart($("chAcc"), {
      vals: grid.map(function (x) { return a.lynx[ckey(x)].acc; }), cot: a.cot.acc, paper: d.paper.lynx.acc, paperIdx: pi, unit: "%", nd: 1,
      cotLabel: "full CoT",
    });
    lineChart($("chTok"), {
      vals: grid.map(function (x) { return a.lynx[ckey(x)].mean_tokens; }), cot: a.cot.mean_tokens, paper: d.paper.lynx.mean_tokens, paperIdx: pi, unit: "", nd: 0,
      cotLabel: "full CoT",
    });
    var ca = $("capAcc"), ct = $("capTok");
    clear(ca); clear(ct);
    ca.appendChild(document.createTextNode("Accuracy vs c. At c = " + fmtC(c) + ": "));
    ca.appendChild(B(pct(g.acc) + " vs " + pct(a.cot.acc) + " full CoT"));
    ct.appendChild(document.createTextNode("Mean tokens vs c. At c = " + fmtC(c) + ": "));
    ct.appendChild(B(fmtInt(g.mean_tokens) + " vs " + fmtInt(a.cot.mean_tokens) + " (" + pct(g.savings_pp, 0) + " saved)"));
    renderCmp();
  }

  function lineChart(svg, o) {
    clear(svg);
    var d = state.data, grid = cs(), W = Math.max(200, svg.clientWidth), Hh = svg.clientHeight || 104;
    var ml = 38, mr = 74, mt = 10, mb = 20;
    var all = o.vals.concat([o.cot, o.paper]);
    var lo = Math.min.apply(null, all), hi = Math.max.apply(null, all);
    if (o.unit === "") lo = 0;
    var pad = (hi - lo) * 0.12 || 1;
    lo = o.unit === "" ? 0 : lo - pad;
    hi = hi + pad;
    var pw = W - ml - mr, ph = Hh - mt - mb;
    function X(i) { return ml + (grid.length === 1 ? pw / 2 : (i * pw) / (grid.length - 1)); }
    function Y(v) { return mt + ph * (1 - (v - lo) / (hi - lo)); }
    function fmt(v) { return o.nd === 0 ? fmtInt(v) : v.toFixed(o.nd); }
    svg.setAttribute("viewBox", "0 0 " + W + " " + Hh);
    [lo, (lo + hi) / 2, hi].forEach(function (v, i) {
      if (i === 0 && o.unit === "") v = 0;
      svg.appendChild(S("line", { x1: ml, y1: Y(v), x2: ml + pw, y2: Y(v), stroke: i === 0 ? "#8795ab" : "#e1e6ee" }));
      svg.appendChild(S("text", { x: ml - 4, y: Y(v) + 3.5, "text-anchor": "end", "font-size": 10.5, style: "fill:" + COL.muted }, fmt(v)));
    });
    grid.forEach(function (c, i) {
      svg.appendChild(S("text", { x: X(i), y: Hh - 5, "text-anchor": "middle", "font-size": 10.5, "font-weight": i === state.ci ? 800 : 400 }, fmtC(c)));
    });
    // CoT baseline
    svg.appendChild(S("line", { x1: ml, y1: Y(o.cot), x2: ml + pw, y2: Y(o.cot), stroke: COL.ink, "stroke-width": 1.5, "stroke-dasharray": "5 3" }));
    // LYNX line
    svg.appendChild(S("polyline", { points: o.vals.map(function (v, i) { return X(i) + "," + Y(v); }).join(" "), fill: "none", stroke: COL.blue, "stroke-width": 2.2 }));
    o.vals.forEach(function (v, i) {
      var sel = i === state.ci;
      svg.appendChild(S("circle", { cx: X(i), cy: Y(v), r: sel ? 5.5 : 3.2, fill: sel ? "#fff" : COL.blue, stroke: COL.blue, "stroke-width": sel ? 3 : 0 }));
    });
    var si = state.ci;
    var yCot = Y(o.cot) + 3.5, yOurs = Y(o.vals[si]) + 3.5;
    if (Math.abs(yCot - yOurs) < 12) {
      if (yOurs <= yCot) { yOurs = yCot - 12; } else { yOurs = yCot + 12; }
    }
    svg.appendChild(S("text", { x: ml + pw + 6, y: yCot, "font-size": 10.5 }, o.cotLabel));
    svg.appendChild(S("text", { x: ml + pw + 6, y: yOurs, "font-size": 10.5, "font-weight": 700, style: "fill:" + COL.blue }, "ours " + fmt(o.vals[si])));
    // paper marker at its c
    if (o.paperIdx >= 0) {
      var px = X(o.paperIdx), py = Y(o.paper), r = 5;
      svg.appendChild(S("path", { d: "M" + px + " " + (py - r) + " L" + (px + r) + " " + py + " L" + px + " " + (py + r) + " L" + (px - r) + " " + py + " Z", fill: "#fff", stroke: COL.violet, "stroke-width": 2 }));
      var below = py - 8 < mt + 6;
      svg.appendChild(S("text", { x: px, y: below ? py + 17 : py - 8, "text-anchor": "middle", "font-size": 10.5, "font-weight": 700, style: "fill:" + COL.violet + ";paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-linejoin:round" }, "paper " + fmt(o.paper)));
    }
  }

  function renderCmp() {
    var d = state.data, a = d.aggregate, p = d.paper, box = $("cmp");
    clear(box);
    var key = ckey(p.c), g = a.lynx[key];
    var t = H("table");
    t.appendChild(H("caption", null, "At c = " + fmtC(p.c) + " (the paper's headline setting), ours vs paper"));
    t.appendChild(H("thead", null, H("tr", null, [H("th", { scope: "col" }, "Metric"), H("th", { scope: "col" }, d.illustrative ? "Ours (synthetic)" : "Ours (reduced)"), H("th", { scope: "col" }, "Paper")])));
    var body = H("tbody");
    function row(name, ours, paper) {
      body.appendChild(H("tr", null, [H("th", { scope: "row", style: "font-weight:500;color:inherit;font-size:12.5px" }, name), ours === null ? H("td", { class: "na" }, "not run") : H("td", null, ours), H("td", { class: "pap" }, paper === null ? "-" : paper)]));
    }
    row("LYNX accuracy", g ? pct(g.acc, 1) : null, pct(p.lynx.acc, 2));
    row("LYNX mean tokens", g ? fmtInt(g.mean_tokens) : null, p.lynx.mean_tokens.toFixed(0));
    row("LYNX savings vs CoT", g ? pct(g.savings_pp, 1) : null, pct(p.lynx.savings_pp, 1));
    row("CoT accuracy", pct(a.cot.acc, 1), pct(p.cot.acc, 2));
    row("CoT mean tokens", fmtInt(a.cot.mean_tokens), p.cot.mean_tokens.toFixed(0));
    row("DEER accuracy", a.deer ? pct(a.deer.acc, 1) : null, pct(p.deer.acc, 2));
    t.appendChild(body);
    box.appendChild(t);
  }

  // ---------- go ----------
  load().then(init).catch(function (err) {
    var e = $("loadError");
    e.hidden = false;
    e.textContent = "Could not load data.json (" + err.message + "). If you opened index.html from disk, serve the folder over http (python -m http.server) because browsers block fetch() on file:// URLs.";
  });
})();
