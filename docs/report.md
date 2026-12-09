---
title: "What's New? An Interface for Highlighting Novel Information in Repetitive Content"
author: "Molly Gu · CSE 518 Foundations of Human-Computer Interaction · Fall 2026"
---

# Abstract

People often read documents that largely repeat something they have already
read: updated announcements, follow-up news articles, recurring reports and
revised policies. To find the small part that is new, they must re-read the
whole text, and updates are easy to overlook. We present *What's New?*, a
browser-based reading interface that compares an updated document with an
earlier version at the sentence level. It highlights new sentences, marks
sentences whose details changed and underlines the changed words, and fades
repeated sentences. The full text stays in place. A lightweight matching method
pairs each sentence with its most similar earlier sentence using stemmed
word overlap. A *detail check* then flags matched sentences whose numbers,
times, dates or names differ. We evaluated the method on 30 labeled,
LLM-generated document pairs in three groups: added sentences, reworded text, and changed
details. With update as the positive class, What's New? reached an F1 of 0.92
(precision 0.97, recall 0.88), against 0.64 for exact sentence matching and
0.79 for word overlap without the detail check. Error analysis shows that the
remaining failures are heavy paraphrases and meaning changes that involve no
number or name, such as "in person" becoming "online". We discuss how the
interface design responds to these limits and outline a user study to test
whether the highlighting helps people find updates faster.

# 1 Introduction

Much of what people read is not new to them. A university sends a revised
storm notice; a news site publishes a follow-up on yesterday's story; a team
circulates the same weekly status report with a few lines changed. Typically
most of the text is unchanged. The reader still has to read all of it, because
nothing shows which part is new. This costs time. It is also error-prone:
people are poor at noticing changes between two views they cannot see at the
same time, a phenomenon known as *change blindness* [13]. When an updated
notice changes "8 PM" to "6 PM", the sentence looks familiar, and a reader who
skims it can miss the one fact that matters.

Software developers have long had tools for this problem: `diff` [5, 9] shows
exactly which lines of a file changed. But line-level and character-level
diffs are designed for code and for side-by-side reviewing. They do not suit a
reader who simply wants to read the new version. A document whose sentences
have been lightly reworded produces a wall of red and green, even though
nothing meaningful changed.

This project asks a design question taken from our proposal: **how can readers
find what changed without rereading the whole notice?** Our answer has two
parts:

1. **An interface** that keeps the updated document intact and readable, and
   uses visual emphasis to separate new and changed sentences from repeated
   ones (Figure 1). Repeated text is faded rather than removed, so context is
   never lost. A compact view lists only the updates.
2. **A lightweight, transparent detection method** that labels every sentence
   as *new*, *changed* or *repeated*. It uses word overlap, which tolerates
   rewording, plus a detail check for small factual edits that word overlap
   alone cannot see.

Our contributions are: (a) the What's New? prototype, an open-source web page
that runs entirely in the browser; (b) a three-way labeling scheme that
separates *changed details* from *new sentences*; and (c) an evaluation on a
labeled set of 30 document pairs that compares the method with two baselines
and analyses where and why it fails.

# 2 Related Work

**Text differencing.** Classic diff algorithms compute a minimal edit script
between two sequences of lines or characters [5, 9]. They are exact, which is
their strength for code and their weakness for prose, where an author may
reorder a clause without changing its meaning. Neuwirth et al. built "flexible
diff-ing" for collaborative writing so that authors could choose the
granularity and kinds of changes shown [10]. We share their view that what
counts as a change depends on the reader's task. What's New? compares at the
sentence level and treats rewording as repetition.

**Novelty detection.** Information retrieval research has studied how to find
new information in a stream of related documents. The TREC Novelty Track asked
systems to find relevant sentences, and then those that were new relative to
earlier ones [14]. Allan et al. compared sentence-level novelty measures and
found that simple word-overlap measures are competitive with more complex ones
[1]. Zhang et al. studied redundancy filtering for adaptive filtering systems
[17]. Our detection method is in this tradition, but our goal is different:
we care about how the result is *shown to a reader*, and we add a detail check
for small factual edits, which matter in announcements and notices.

**Visual attention and highlighting.** Colour and luminance differences can be
detected pre-attentively. A highlighted item "pops out" without the reader
scanning item by item [15, 4]. Gestalt principles of similarity and
figure–ground [16] suggest that sentences sharing a highlight colour are seen
as one group, the updates, standing out against faded ground text. Read wear
[6] showed that marking a document with its history of use helps readers find
their way. What's New? marks a document with its history of *revision*.

**Usability heuristics.** We used Nielsen's heuristics [11] as design
constraints. They are discussed in Section 3.3.

# 3 The What's New? Interface

## 3.1 Walkthrough

The page has two text areas, *Earlier version* and *Updated version*, and a
*Compare* button (Figure 1, top). The reader can paste text or load any of the
30 dataset pairs or a longer demo notice from a menu. After *Compare*, the
updated document is shown as normal running text with paragraphs preserved,
and with three visual treatments:

- **New** sentences have a green background, a left edge bar and a small *NEW*
  tag.
- **Changed** sentences have an amber background and a *CHANGED* tag. The words
  that differ from the earlier sentence are bold and underlined (the "6" in
  Figure 1). Hovering shows the earlier wording.
- **Repeated** sentences are shown in light grey. They stay readable, and
  hovering returns them to full contrast.

![Figure 1. The full view, after comparing the demo notice. Two new sentences (green) and one changed detail (amber, with "6" underlined) stand out; the reworded first sentence and other repeated text are faded.](img/full_view.jpg){width=72%}

A sticky toolbar summarises the result ("2 new · 1 changed · 5 repeated ·
1 removed"). It also has three controls. *Show updates only* switches to the
compact view (Figure 2): each update appears on its own line, the earlier
wording is shown under each changed sentence, and runs of repeated sentences
collapse into a marker such as "· 2 repeated sentences hidden ·". *Next update*
(key `N`) scrolls to each update in turn. *Match strictness* is a slider for
the similarity threshold, and the view updates as the reader drags it. Earlier
sentences with no counterpart in the update appear at the bottom, struck
through, under "No longer in the updated version".

![Figure 2. The updates-only view of the same comparison. Repeated text collapses to counts; the earlier wording appears under the changed sentence; a removed sentence is listed at the bottom.](img/updates_only.jpg){width=72%}

## 3.2 Design rationale

**Fade, don't hide.** The proposal's core idea is that the full text remains
available. Repeated sentences are context: "Campus buses will stop running at
5 PM" means more next to "Dining halls will operate on a weekend schedule".
Fading makes the updates the figure and the repeated text the ground [16]. The
reader can still read everything, and nothing depends on trusting the
algorithm completely.

**Two kinds of update, two colours.** A new sentence and a changed detail ask
the reader to do different things. A new sentence is read in full. A changed
sentence is mostly familiar, so the reader only needs to see *what* changed
and *what it was*. Separate colours and tags make the difference visible at a
glance. The underlined words and the "Earlier:" text give the answer without
forcing the reader to recall the old version.

**Redundant coding.** Each category is shown with colour, a text tag, and (for
new and changed) a left edge bar. The labels therefore remain readable for
colour-blind readers and in greyscale printouts.

**Explain every decision.** Hovering any sentence shows why it was labeled
that way: its overlap score, the closest earlier sentence, and for changed
sentences the detail that differs. A similarity method will make mistakes
(Section 5). We prefer to show the reader how each decision was made rather
than present the labels as certain.

## 3.3 Mapping to usability heuristics

| Heuristic [11] | How the design addresses it |
|---|---|
| Visibility of system status | Summary chips; the view updates live while the slider moves |
| Match between system and real world | Plain labels ("New", "Changed", "Earlier:", "No longer in the updated version"), no diff notation |
| User control and freedom | Nothing is deleted; compact view and threshold can be toggled at any time; Swap button |
| Recognition rather than recall | Earlier wording is shown in the tooltip and under each changed sentence |
| Flexibility and efficiency | Keyboard shortcuts `N`, `U`, ⌘/Ctrl+Enter for expert use |
| Aesthetic and minimalist design | Two highlight colours only; repeated text recedes |
| Help users recognise errors | Hover explanations expose mismatches; removed sentences are listed, so missed matches are visible |

## 3.4 Implementation

The prototype is a static web page (HTML, CSS and about 340 lines of plain
JavaScript) with no server or dependencies. All text stays on the reader's
machine. The detection method is in `js/compare.js`. An identical Python copy
(`eval/whatsnew.py`) is used for the evaluation. A test page checks that the
two produce the same label for all 138 sentences of the dataset; they do.

# 4 Detection Method

Both versions are split into sentences at `.`, `!` or `?` followed by a space
and a capital letter or digit, and at line breaks. Times like "7:30" and
decimals stay whole. Then, for each sentence *s* of the updated version:

1. **Tokenise.** Lowercase *s*, extract word and number tokens, drop about 120
   common English stop words, and strip the suffixes *-ing, -ed, -es, -s, -ly*
   from words longer than four letters. This is a much simpler stemmer than
   Porter's [12], but it is enough to match "renewed"/"renew" and
   "classes"/"class". The result is a set of content tokens *T(s)*.
2. **Match.** For each earlier sentence *o*, compute the Dice coefficient [3]
   *D(s, o) = 2|T(s) ∩ T(o)| / (|T(s)| + |T(o)|)*. Let *o\** be the earlier
   sentence with the highest score.
3. **Label.**
   - If *D(s, o\*)* < θ, *s* is **new**.
   - Otherwise, compute the *detail tokens* of *s* and *o\**. These are
     tokens containing a digit, capitalised weekday and month names, and
     capitalised words other than the first word of the sentence (usually
     names of places, buildings, organisations or people). If *s* has a detail
     token that *o\** lacks, *s* is **changed**. Otherwise it is **repeated**.
4. Earlier sentences that no updated sentence was matched to are reported as
   **removed**.

We chose Dice over Jaccard [7] because it scores partial overlap more generously.
This suits paraphrases, which keep most content words but add a few. The
default threshold θ = 0.5 was fixed before the evaluation. Section 5.4 shows
that results change little across a wide range.

The detail check exists because word overlap is, by design, insensitive to
small edits. "The main library will remain open until 6 PM" shares all but one
token with the "8 PM" version, so it scores about 0.86 and would be labeled
repeated. Yet in an announcement, the changed time is exactly the update a
reader must not miss.

For changed sentences, the interface also computes a word-level longest common
subsequence between *s* and *o\** to underline the differing words. This step
only affects the display, not the labels.

# 5 Evaluation

The proposal separates two questions: is the *detection* accurate, and does
the *interface* help people read? This section answers the first. The second
needs a user study, which we outline in Section 6.

## 5.1 Dataset

The 30 document pairs were generated with a large language model (Claude),
10 in each of the three groups planned in the proposal (Table 1). The model was
prompted with the group definitions and asked to write short, realistic pairs
and to label each sentence. They cover campus notices, news follow-ups, course
announcements, recurring reports, policies, health advisories, building
notices and product release notes. Each earlier version has three to four
sentences. Every sentence of each updated version carries a label,
*repeated*, *new* or *changed*, for 138 labeled sentences. The labels were then
checked against the group definitions.

| Group | Pairs | Sentences | Repeated | New | Changed |
|---|---|---|---|---|---|
| A: new sentence added | 10 | 50 | 38 | 12 | 0 |
| B: reworded text + new sentence | 10 | 48 | 38 | 10 | 0 |
| C: changed detail | 10 | 40 | 28 | 0 | 12 |
| **Total** | **30** | **138** | **104** | **22** | **12** |

: Table 1. The evaluation dataset.

In group A, the new sentences are on the same topic as the rest of the
document, so they share some vocabulary with it ("Bottled water will be handed
out in each hall lobby" in a water-shutoff notice). In group B, every repeated
sentence is paraphrased: clauses are reordered, synonyms swapped ("signed up"
for "registered"), and voice changed. In group C, eight of the twelve changed
sentences differ in a number, time, date, weekday or place name. The other four
were deliberately made to differ in other ways ("in person" → "online",
"all students" → "graduate students only", "delayed" → "postponed", and a
rewritten instruction to fans). These four test the limits of the detail check.

## 5.2 Metrics and baselines

The interface's main job is to separate updates from repeated text, so we
treat **update** (new or changed) as the positive class. We report precision
(how many highlighted sentences really are updates), recall (how many updates
are highlighted), and F1. We also report three-way accuracy, which also
requires new and changed to be told apart. We compare three methods:

- **Exact match** (the baseline named in the proposal): a sentence is repeated
  only if the identical sentence, ignoring case and spacing, appears in the
  earlier version.
- **Overlap only**: steps 1 to 3 above without the detail check.
- **What's New?**: the full method.

## 5.3 Results

| Method | Group A F1 | Group B F1 | Group C F1 | All P | All R | All F1 | 3-way acc. |
|---|---|---|---|---|---|---|---|
| Exact match | 1.00 | 0.34 | 1.00 | 0.47 | **1.00** | 0.64 | 0.64 |
| Overlap only | 1.00 | **0.95** | 0.15 | 0.96 | 0.68 | 0.79 | 0.91 |
| What's New? | 1.00 | **0.95** | **0.80** | **0.97** | 0.88 | **0.92** | **0.96** |

: Table 2. Results at θ = 0.5, update as the positive class. P = precision, R = recall.

**Exact match** never misses an update, because any edit at all makes a
sentence look new. But in group B it highlights all 38 reworded sentences as
new: 38 false alarms against 10 real updates (precision 0.21). A reader using
it would be told that almost the whole document changed. This is the failure
the proposal predicted.

**Overlap only** handles rewording well: in group B it misses no updates and
raises one false alarm. However, it labels 11 of the 12 changed details in
group C as repeated (recall 0.08). Without some sensitivity to details, word
overlap hides exactly the small factual edits that matter most in notices.

**What's New?** keeps the strength of overlap matching on groups A and B and
recovers 8 of the 12 changed details in group C. All 8 that were caught are
the number, time, date and name changes. Overall it highlights 31 sentences, 30
of which are real updates, and misses 4. It also labels 96% of sentences with
the correct three-way category.

A rough way to see what this means for reading is to count how many sentences
a reader would have to read carefully. Without any tool it is all 138. With
exact match it is 72, of which 38 are false alarms. With What's New? it is 31,
about a fifth of the text, and the reader would still miss 4 of the 34
updates if they read *only* the highlights. This count is not a measure of
reading time, but it shows why precision matters for this kind of interface.

## 5.4 Sensitivity to the threshold

Figure 3 sweeps θ from 0.1 to 0.9. Overall F1 for What's New? stays between
0.90 and 0.94 for any θ from 0.2 to 0.65, so the result does not depend on
choosing the threshold carefully. The per-group curves show the trade-off the
slider exposes. A low θ (below 0.2) lets unrelated new sentences "match"
something old (group A drops). A high θ (above 0.65) makes paraphrases look new
(group B drops). Group C *rises* with θ, but for the wrong reason: at a
high θ the changed sentences stop matching anything and are labeled *new*
instead of *changed*. They still count as updates, but the reader loses the
"Earlier:" comparison.

![Figure 3. Overall F1 (left) and per-group F1 for What's New? (right) as the similarity threshold varies. The vertical line marks the default θ = 0.5.](../results/threshold_sweep.png){width=92%}

## 5.5 Error analysis

At θ = 0.5 What's New? makes six three-way errors (Table 3). One of them (C02)
does not affect the binary result, because the sentence is still highlighted.

| Pair | Updated sentence | Earlier sentence | Score | Gold → predicted |
|---|---|---|---|---|
| B06 | Navigation now uses less battery. | This release improves battery usage during navigation. | 0.36 | repeated → new |
| C02 | The exam will be held in Javits Lecture Center 100. | The exam will be held in Frey Hall 102. | 0.36 | changed → new |
| C08 | Thursday's lecture will be held online. | Thursday's lecture will be held in person. | 0.80 | changed → repeated |
| C09 | The resume workshop on Wednesday is open to graduate students only. | …is open to all students. | 0.91 | changed → repeated |
| C10 | Saturday's football game has been postponed because of lightning. | …has been delayed because of lightning. | 0.86 | changed → repeated |
| C10 | Fans are asked to leave the stadium and return to their cars. | Fans are asked to wait inside the stadium concourse. | 0.50 | changed → repeated |

: Table 3. All errors at θ = 0.5.

The errors fall into three types:

1. **Short, heavy paraphrase (B06).** The reworded sentence keeps only two of
   its content words, "battery" and "navigation". This is the false alarm the
   proposal predicted for rewording. Synonym knowledge or sentence embeddings
   would be needed to catch it.
2. **Change too large to match (C02).** When both the building and the room
   number change, too few words remain shared, and the sentence is labeled
   *new*. For the reader this is a mild error: it is still highlighted. But the
   interface cannot show the earlier wording.
3. **Meaning change without a detail token (C08, C09, C10).** These are the
   four group C items written to probe the detail check, and it misses all of
   them. "Online" vs. "in person", "graduate students only" vs. "all students",
   and "postponed" vs. "delayed" change the meaning of a highly similar sentence
   without involving a number or a name. These are the most serious errors,
   because the interface fades them as repeated.

During this analysis we also found and fixed one bug. In an early version,
the lowercase verb "may" was treated as the month *May*, so "You may renew a
book online two times" was wrongly labeled *changed*. Weekday and month names
now count as details only when capitalised. All numbers reported here are
from the corrected version. We report the fix because it was found on the
evaluation data.

## 5.6 Limitations of this evaluation

The dataset is small and synthetic: the documents and their labels were
generated with an LLM, not collected from real notices, and there was no
independent human annotator, so we cannot report agreement. Generated text
may also be cleaner and more regular than real writing. The documents
are short (three to four sentences in each earlier version) and clean. Real
notices are longer, contain lists, headings and formatting, and may change
many sentences at once. The groups were designed to isolate one kind of change
each, which makes the results easy to interpret but less realistic. The
results should therefore be read as a test of the method's *behaviour* on
known kinds of change, not as an estimate of its accuracy in real use. Finally,
detection accuracy is not reading benefit. None of these numbers show that
people read faster or more accurately with the interface.

# 6 Discussion and Future Work

**A simple method goes a long way, if it is designed for the reader's task.**
The gap between exact match (F1 0.64) and What's New? (0.92) comes from two
simple ideas: compare content words rather than strings, and treat changed
details separately. Neither needs machine learning, and both are easy to
explain in a tooltip. This matters for a reading aid: readers can learn when
to trust it.

**The interface absorbs some detection errors.** Two error types are
softened by design choices. A changed sentence wrongly labeled *new* (C02) is
still highlighted. A sentence wrongly faded as *repeated* (C08 to C10) is still
on the page, still readable, and shows its closest earlier match on hover. A
system that *removed* repeated sentences would lose these updates completely.
Fading is safer.

**Closing the remaining gaps.** The misses in type 3 suggest two extensions.
First, a small list of high-stakes words for announcements, such as negations
and status words (*canceled, postponed, online, only, not, closed*). A
difference in these words would trigger the detail check, as numbers do.
Second, a sentence-embedding model could improve paraphrase matching (B06).
Either could be compared with the current method on this dataset and on a
larger set of real announcement revisions collected from university and city
websites.

**User study.** The proposal noted that a separate study is needed to test
whether highlighting helps readers find updates faster. We plan a
within-subjects study [2, 8] with three conditions: (1) the updated document
as plain text, (2) a conventional side-by-side diff, and (3) What's New?.
Condition order would be counterbalanced with a Latin square to control for
learning effects. Each participant would read 9 pairs of real notices (3 per
condition) and mark every update they find. Measures would be time to finish,
recall and precision of the marked updates, and NASA-TLX workload. A follow-up
question would check whether faded context hurts comprehension of the
document as a whole. We expect What's New? to reduce time and missed updates
compared with plain reading. Whether it beats a diff view should depend on how
much rewording the documents contain.

# 7 Conclusion

What's New? is a reading interface for documents we have mostly read before.
It compares sentences by content-word overlap, flags changed numbers, times,
dates and names, and presents the result as highlights over faded context
rather than as a diff. On 30 labeled, LLM-generated document pairs it reached an F1 of 0.92,
against 0.64 for exact matching. Unlike exact matching, it stays accurate when
text is reworded, and unlike plain overlap, it still catches small factual
edits. Its remaining failures are meaning changes that involve no number or
name. A user study is the next step to show whether better detection
translates into faster and more reliable reading.

**Code and data:** the prototype, dataset and evaluation scripts are available
at <https://github.com/MollyyGu/whats_new> (see the README for the code
structure).

# References

[1] James Allan, Courtney Wade, and Alvaro Bolivar. 2003. Retrieval and novelty detection at the sentence level. In *Proceedings of SIGIR '03*, 314–321.

[2] Stuart K. Card, Thomas P. Moran, and Allen Newell. 1983. *The Psychology of Human-Computer Interaction*. Lawrence Erlbaum Associates.

[3] Lee R. Dice. 1945. Measures of the amount of ecologic association between species. *Ecology* 26, 3, 297–302.

[4] Christopher G. Healey and James T. Enns. 2012. Attention and visual memory in visualization and computer graphics. *IEEE Transactions on Visualization and Computer Graphics* 18, 7, 1170–1188.

[5] James W. Hunt and M. Douglas McIlroy. 1976. *An Algorithm for Differential File Comparison*. Computing Science Technical Report 41, Bell Laboratories.

[6] William C. Hill, James D. Hollan, Dave Wroblewski, and Tim McCandless. 1992. Edit wear and read wear. In *Proceedings of CHI '92*, 3–9.

[7] Paul Jaccard. 1912. The distribution of the flora in the alpine zone. *New Phytologist* 11, 2, 37–50.

[8] David W. Martin. 2008. *Doing Psychology Experiments* (7th ed.). Wadsworth.

[9] Eugene W. Myers. 1986. An O(ND) difference algorithm and its variations. *Algorithmica* 1, 1–4, 251–266.

[10] Christine M. Neuwirth, Ravinder Chandhok, David S. Kaufer, Paul Erion, James Morris, and Dale Miller. 1992. Flexible diff-ing in a collaborative writing system. In *Proceedings of CSCW '92*, 147–154.

[11] Jakob Nielsen. 1994. Enhancing the explanatory power of usability heuristics. In *Proceedings of CHI '94*, 152–158.

[12] Martin F. Porter. 1980. An algorithm for suffix stripping. *Program* 14, 3, 130–137.

[13] Daniel J. Simons and Daniel T. Levin. 1997. Change blindness. *Trends in Cognitive Sciences* 1, 7, 261–267.

[14] Ian Soboroff and Donna Harman. 2003. Overview of the TREC 2003 Novelty Track. In *Proceedings of the Twelfth Text REtrieval Conference (TREC 2003)*.

[15] Anne M. Treisman and Garry Gelade. 1980. A feature-integration theory of attention. *Cognitive Psychology* 12, 1, 97–136.

[16] Johan Wagemans, James H. Elder, Michael Kubovy, Stephen E. Palmer, Mary A. Peterson, Manish Singh, and Rüdiger von der Heydt. 2012. A century of Gestalt psychology in visual perception: I. Perceptual grouping and figure–ground organization. *Psychological Bulletin* 138, 6, 1172–1217.

[17] Yi Zhang, Jamie Callan, and Thomas Minka. 2002. Novelty and redundancy detection in adaptive filtering. In *Proceedings of SIGIR '02*, 81–88.
