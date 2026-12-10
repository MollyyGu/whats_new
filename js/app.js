// UI for What's New?. The comparison logic is in js/compare.js,
// and the example documents come from data/pairs.js.
(function () {
  "use strict";
  var WN = window.WhatsNew;
  var $ = function (id) { return document.getElementById(id); };

  // Default example shown when the page opens. It has new, changed and
// repeated sentences, and is separate from the 30 test pairs.
  var DEMO = {
    title: "Demo: winter storm notice (all update types)",
    old:
      "Due to the winter storm, all classes are canceled on Tuesday. Faculty will post any changes to assignments on Brightspace.\n" +
      "The main library will remain open until 8 PM. The recreation center will be closed all day. Dining halls will operate on a weekend schedule.\n" +
      "Students who live off campus should avoid driving if possible. Students should check their email for further updates.",
    neu:
      "Because of the winter storm, all classes on Tuesday are canceled. Faculty will post any changes to assignments on Brightspace.\n" +
      "The main library will remain open until 6 PM. Dining halls will operate on a weekend schedule. Campus buses will stop running at 5 PM.\n" +
      "Students who live off campus should avoid driving if possible. Warming centers are open in the Student Union and Roth Cafe. Students should check their email for further updates."
  };

  var state = { oldS: [], paras: [], results: [], focus: -1 };

  // Example menu
  function fillExamples() {
    var sel = $("example");
    var o = document.createElement("option");
    o.value = "demo"; o.textContent = DEMO.title;
    sel.appendChild(o);
    var names = { added: "Dataset: new sentence added", reworded: "Dataset: reworded text + new sentence", detail: "Dataset: changed detail" };
    var groups = {};
    (window.WN_PAIRS || []).forEach(function (p, i) {
      if (!groups[p.group]) {
        groups[p.group] = document.createElement("optgroup");
        groups[p.group].label = names[p.group] || p.group;
        sel.appendChild(groups[p.group]);
      }
      var op = document.createElement("option");
      op.value = String(i);
      op.textContent = p.id + " · " + p.title;
      groups[p.group].appendChild(op);
    });
  }

  function loadExample(v) {
    if (v === "demo") { $("old").value = DEMO.old; $("new").value = DEMO.neu; }
    else if (v !== "") {
      var p = window.WN_PAIRS[+v];
      $("old").value = p.old.join(" ");
      $("new").value = p.new.map(function (x) { return x[0]; }).join(" ");
    }
  }

  // Run the comparison and show the result
  function run() {
    var oldText = $("old").value, newText = $("new").value;
    state.oldS = WN.splitSentences(oldText);
    // split by paragraph first so the output keeps the original layout
    state.paras = newText.split(/\n+/).map(function (l) { return WN.splitSentences(l); })
      .filter(function (p) { return p.length; });
    var flat = [].concat.apply([], state.paras);
    var th = parseFloat($("threshold").value);
    state.results = WN.compare(state.oldS, flat, th, true);
    state.focus = -1;
    render();
  }

  function esc(s) {
    return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  function sentenceHTML(r, idx) {
    var cls = "s " + r.label;
    var body;
    if (r.label === "changed") {
      body = WN.wordDiff(state.oldS[r.match], r.text).map(function (t) {
        return t.same ? esc(t.w) : '<span class="w">' + esc(t.w) + "</span>";
      }).join("");
    } else {
      body = esc(r.text);
    }
    var badge = r.label === "new" ? '<span class="badge new">NEW</span>' :
      r.label === "changed" ? '<span class="badge changed">CHANGED</span>' : "";
    return '<span class="' + cls + '" data-i="' + idx + '">' + badge + body + "</span>";
  }

  function render() {
    var compact = $("onlyUpdates").checked;
    var doc = $("doc");
    var res = state.results;
    var counts = { new: 0, changed: 0, repeated: 0 };
    res.forEach(function (r) { counts[r.label]++; });
    var removed = WN.removedSentences(state.oldS, res);

  // counts shown above the text
    var chips = [];
    if (counts.new) chips.push('<span class="chip new"><b>' + counts.new + "</b> new</span>");
    if (counts.changed) chips.push('<span class="chip changed"><b>' + counts.changed + "</b> changed</span>");
    chips.push('<span class="chip"><b>' + counts.repeated + "</b> repeated</span>");
    if (removed.length) chips.push('<span class="chip"><b>' + removed.length + "</b> removed</span>");
    if (!counts.new && !counts.changed) chips.unshift('<span class="chip none">No updates found</span>');
    $("summary").innerHTML = chips.join("");

    var html = "";
    var k = 0;
    if (!compact) {
      state.paras.forEach(function (p) {
        var parts = p.map(function () { var h = sentenceHTML(res[k], k); k++; return h; });
        html += "<p>" + parts.join(" ") + "</p>";
      });
    } else {
      // compact view: show only new/changed sentences and replace each run
// of repeated ones with a short "N hidden" line
      var run = 0;
      var flush = function () {
        if (run) html += '<span class="gap" style="display:block">· ' + run + " repeated sentence" + (run > 1 ? "s" : "") + " hidden ·</span>";
        run = 0;
      };
      res.forEach(function (r, i) {
        if (r.label === "repeated") { run++; return; }
        flush();
        html += '<div style="margin:0 0 10px">' + sentenceHTML(r, i) + "</div>";
        if (r.label === "changed") html += '<span class="was">' + esc(state.oldS[r.match]) + "</span>";
      });
      flush();
      if (!counts.new && !counts.changed) html += '<p class="empty">Nothing new: every sentence matches the earlier version.</p>';
    }
    doc.className = "doc" + (compact ? " compact" : "");
    doc.innerHTML = html || '<p class="empty">The updated version is empty.</p>';

    $("removed").innerHTML = removed.map(function (s) { return "<li>" + esc(s) + "</li>"; }).join("");
    $("removedBox").hidden = removed.length === 0;
    $("next").disabled = !(counts.new || counts.changed);
    $("results").hidden = false;
  }

 // Hover text that explains each label
  function tipFor(r) {
    var pct = function (x) { return Math.round(x * 100) + "%"; };
    if (r.label === "new") {
      return "<b>New</b>: no earlier sentence is similar enough." +
        (r.match >= 0 ? '<br><span class="k">Closest earlier sentence (' + pct(r.score) + " word overlap):</span><br>" + esc(state.oldS[r.match]) : "");
    }
    if (r.label === "changed") {
      return "<b>Changed</b>: new detail " + r.detailDiff.map(function (d) { return "“" + esc(d) + "”"; }).join(", ") +
        '<br><span class="k">Earlier wording (' + pct(r.score) + " overlap):</span><br>" + esc(state.oldS[r.match]);
    }
    return '<span class="k">Repeated (' + pct(r.score) + " overlap) from the earlier version:</span><br>" + esc(state.oldS[r.match]);
  }

  function onMove(e) {
    var el = e.target.closest ? e.target.closest(".s") : null;
    var tip = $("tip");
    if (!el) { tip.hidden = true; return; }
    tip.innerHTML = tipFor(state.results[+el.dataset.i]);
    tip.hidden = false;
    var x = Math.min(e.clientX + 14, window.innerWidth - tip.offsetWidth - 10);
    var y = e.clientY + 18;
    if (y + tip.offsetHeight > window.innerHeight - 10) y = e.clientY - tip.offsetHeight - 12;
    tip.style.left = x + "px"; tip.style.top = y + "px";
  }

  function nextUpdate() {
    var els = Array.prototype.slice.call(document.querySelectorAll("#doc .s.new, #doc .s.changed"));
    if (!els.length) return;
    els.forEach(function (e) { e.classList.remove("focus"); });
    state.focus = (state.focus + 1) % els.length;
    var el = els[state.focus];
    el.classList.add("focus");
    el.scrollIntoView({ behavior: "smooth", block: "center" });
  }

 // Set up the page and connect the buttons
  fillExamples();
  loadExample("demo");
  // URL options: ?run=1 runs the comparison right away,
// &view=updates opens the compact view
  var qs = new URLSearchParams(location.search);
  if (qs.get("run")) {
    if (qs.get("view") === "updates") $("onlyUpdates").checked = true;
    setTimeout(run, 0);
  }
  $("example").addEventListener("change", function (e) { loadExample(e.target.value); if (e.target.value !== "") run(); });
  $("compare").addEventListener("click", run);
  $("swap").addEventListener("click", function () {
    var t = $("old").value; $("old").value = $("new").value; $("new").value = t;
    if (!$("results").hidden) run();
  });
  $("onlyUpdates").addEventListener("change", function () { if (state.results.length) render(); });
  $("threshold").addEventListener("input", function (e) {
    $("thresholdOut").textContent = parseFloat(e.target.value).toFixed(2);
    if (!$("results").hidden) run();
  });
  $("next").addEventListener("click", nextUpdate);
  $("doc").addEventListener("mousemove", onMove);
  $("doc").addEventListener("mouseleave", function () { $("tip").hidden = true; });
  document.addEventListener("keydown", function (e) {
    var t = e.target.tagName;
    if (t === "TEXTAREA" || t === "INPUT" || t === "SELECT") {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") run();
      return;
    }
    if (e.key === "n" || e.key === "N") nextUpdate();
    if (e.key === "u" || e.key === "U") { $("onlyUpdates").click(); }
  });
})();
