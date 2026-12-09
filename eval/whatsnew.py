"""Reference implementation of the What's New? sentence-comparison method.

This file mirrors js/compare.js exactly; the web interface uses the JS version
and the evaluation scripts use this one. tests in eval/check_parity.html confirm
that both produce the same labels on the whole dataset.

Pipeline for every sentence in the updated document:
  1. tokenize -> lowercase word tokens; numbers and times (6:30) kept whole
  2. drop stop words, apply a light suffix-stripping stemmer
  3. find the earlier-version sentence with the highest Dice overlap
  4. best score <  threshold            -> "new"
     best score >= threshold and the
     sentence carries a detail token
     (number, time, weekday, month,
     capitalised name) that the matched
     earlier sentence lacks             -> "changed"
     otherwise                          -> "repeated"
"""
import re

DEFAULT_THRESHOLD = 0.5

STOPWORDS = set("""
a an the and or but if of to in on at by for with from as is are was were be been
being am do does did has have had this that these those it its they them their
there here we us our you your he she his her i me my will would shall should can
could may might must so than then too very not no nor also just only about into
over after before up down out off again further once all any both each few more
most other some such own same which who whom what when where why how while
""".split())

WEEKDAYS = {"monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"}
MONTHS = {"january", "february", "march", "april", "may", "june", "july", "august",
          "september", "october", "november", "december"}

TOKEN_RE = re.compile(r"[a-z0-9]+(?:[:.][0-9]+)*")
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:[:.'][A-Za-z0-9]+)*")


def split_sentences(text):
    """Split on ., !, ? followed by whitespace and an upper-case letter or digit,
    and on line breaks. Keeps decimals (3.5) and times (6:30) intact."""
    parts = []
    for line in re.split(r"\n+", text):
        line = line.strip()
        if not line:
            continue
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", line):
            s = s.strip()
            if s:
                parts.append(s)
    return parts


def stem(w):
    if w.isdigit() or len(w) <= 4:
        return w
    for suf in ("ing", "ed", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def content_tokens(sentence):
    toks = TOKEN_RE.findall(sentence.lower())
    return {stem(t) for t in toks if t not in STOPWORDS}


def detail_tokens(sentence):
    """Tokens that carry specific facts: numbers, times, weekdays, months, and
    capitalised words that are not the first word of the sentence."""
    out = set()
    words = WORD_RE.findall(sentence)
    for i, w in enumerate(words):
        lw = w.lower()
        if any(c.isdigit() for c in w):
            out.add(lw)
        elif (lw in WEEKDAYS or lw in MONTHS) and w[0].isupper():
            # capitalised only, so the verb "may" is not read as the month May
            out.add(lw)
        elif i > 0 and w[0].isupper() and lw not in STOPWORDS:
            out.add(lw)
    return out


def dice(a, b):
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return 2 * len(a & b) / (len(a) + len(b))


def compare(old_sentences, new_sentences, threshold=DEFAULT_THRESHOLD, detail_check=True):
    """Return one dict per new sentence: label, score, matched old index, and
    the detail tokens that differ."""
    old_tok = [content_tokens(s) for s in old_sentences]
    old_det = [detail_tokens(s) for s in old_sentences]
    results = []
    for s in new_sentences:
        t = content_tokens(s)
        best, best_i = 0.0, -1
        for i, ot in enumerate(old_tok):
            d = dice(t, ot)
            if d > best:
                best, best_i = d, i
        if best < threshold:
            label, diff = "new", []
        else:
            diff = sorted(detail_tokens(s) - old_det[best_i]) if detail_check else []
            label = "changed" if diff else "repeated"
        results.append({"text": s, "label": label, "score": round(best, 4),
                        "match": best_i, "detail_diff": diff})
    return results


def exact_match_baseline(old_sentences, new_sentences):
    """A sentence is repeated only if the identical string (whitespace and case
    normalised) appears in the earlier version."""
    norm = lambda s: " ".join(s.lower().split())
    old = {norm(s) for s in old_sentences}
    return [{"text": s, "label": "repeated" if norm(s) in old else "new"} for s in new_sentences]
