/* What's New? sentence comparison.
 * Same method as eval/whatsnew.py (the evaluation uses the Python copy;
 * eval/check_parity.html confirms that the two agree on every sentence).
 */
(function (root) {
  "use strict";

  var DEFAULT_THRESHOLD = 0.5;

  var STOPWORDS = new Set((
    "a an the and or but if of to in on at by for with from as is are was were be been " +
    "being am do does did has have had this that these those it its they them their " +
    "there here we us our you your he she his her i me my will would shall should can " +
    "could may might must so than then too very not no nor also just only about into " +
    "over after before up down out off again further once all any both each few more " +
    "most other some such own same which who whom what when where why how while"
  ).split(/\s+/));

  var WEEKDAYS = new Set(["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]);
  var MONTHS = new Set(["january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december"]);

  var TOKEN_RE = /[a-z0-9]+(?:[:.][0-9]+)*/g;
  var WORD_RE = /[A-Za-z0-9]+(?:[:.'][A-Za-z0-9]+)*/g;

  function splitSentences(text) {
    var out = [];
    text.split(/\n+/).forEach(function (line) {
      line = line.trim();
      if (!line) return;
      line.split(/(?<=[.!?])\s+(?=[A-Z0-9"'(])/).forEach(function (s) {
        s = s.trim();
        if (s) out.push(s);
      });
    });
    return out;
  }

  function stem(w) {
    if (/^[0-9]+$/.test(w) || w.length <= 4) return w;
    var sufs = ["ing", "ed", "es", "s", "ly"];
    for (var i = 0; i < sufs.length; i++) {
      var s = sufs[i];
      if (w.endsWith(s) && w.length - s.length >= 3) return w.slice(0, -s.length);
    }
    return w;
  }

  function contentTokens(sentence) {
    var toks = sentence.toLowerCase().match(TOKEN_RE) || [];
    var set = new Set();
    toks.forEach(function (t) { if (!STOPWORDS.has(t)) set.add(stem(t)); });
    return set;
  }

  function detailTokens(sentence) {
    var out = new Set();
    var words = sentence.match(WORD_RE) || [];
    words.forEach(function (w, i) {
      var lw = w.toLowerCase();
      var upper = w[0] >= "A" && w[0] <= "Z";
      if (/[0-9]/.test(w)) out.add(lw);
      else if ((WEEKDAYS.has(lw) || MONTHS.has(lw)) && upper) out.add(lw);
      else if (i > 0 && upper && !STOPWORDS.has(lw)) out.add(lw);
    });
    return out;
  }

  function dice(a, b) {
    if (a.size === 0 && b.size === 0) return 1;
    if (a.size === 0 || b.size === 0) return 0;
    var inter = 0;
    a.forEach(function (x) { if (b.has(x)) inter++; });
    return (2 * inter) / (a.size + b.size);
  }

  function compare(oldSentences, newSentences, threshold, detailCheck) {
    if (threshold === undefined) threshold = DEFAULT_THRESHOLD;
    if (detailCheck === undefined) detailCheck = true;
    var oldTok = oldSentences.map(contentTokens);
    var oldDet = oldSentences.map(detailTokens);
    return newSentences.map(function (s) {
      var t = contentTokens(s);
      var best = 0, bestI = -1;
      oldTok.forEach(function (ot, i) {
        var d = dice(t, ot);
        if (d > best) { best = d; bestI = i; }
      });
      var label, diff = [];
      if (best < threshold) {
        label = "new";
      } else {
        if (detailCheck) {
          var od = oldDet[bestI];
          detailTokens(s).forEach(function (x) { if (!od.has(x)) diff.push(x); });
          diff.sort();
        }
        label = diff.length ? "changed" : "repeated";
      }
      return { text: s, label: label, score: Math.round(best * 1e4) / 1e4, match: bestI, detailDiff: diff };
    });
  }

  /* Word-level diff (LCS) used only by the interface, to mark which words of a
   * "changed" sentence differ from the earlier sentence it was matched to. */
  function wordDiff(oldS, newS) {
    var a = oldS.split(/(\s+)/), b = newS.split(/(\s+)/);
    var norm = function (w) { return w.toLowerCase().replace(/[^a-z0-9:]/g, ""); };
    var n = a.length, m = b.length, i, j;
    var L = [];
    for (i = 0; i <= n; i++) { L.push(new Array(m + 1).fill(0)); }
    for (i = n - 1; i >= 0; i--)
      for (j = m - 1; j >= 0; j--)
        L[i][j] = norm(a[i]) === norm(b[j]) ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    var out = [];
    i = 0; j = 0;
    while (j < m) {
      if (i < n && norm(a[i]) === norm(b[j])) { out.push({ w: b[j], same: true }); i++; j++; }
      else if (i < n && L[i + 1][j] >= L[i][j + 1]) { i++; }
      else { out.push({ w: b[j], same: /^\s+$/.test(b[j]) }); j++; }
    }
    return out;
  }

  /* Earlier sentences that no updated sentence was matched to. */
  function removedSentences(oldSentences, results) {
    var used = new Set();
    results.forEach(function (r) { if (r.label !== "new") used.add(r.match); });
    return oldSentences.filter(function (_, i) { return !used.has(i); });
  }

  root.WhatsNew = {
    DEFAULT_THRESHOLD: DEFAULT_THRESHOLD,
    splitSentences: splitSentences,
    contentTokens: contentTokens,
    detailTokens: detailTokens,
    dice: dice,
    compare: compare,
    wordDiff: wordDiff,
    removedSentences: removedSentences
  };
})(typeof window !== "undefined" ? window : this);
