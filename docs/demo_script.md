# Demo video script (about 3 minutes)

Record the browser window with QuickTime (File → New Screen Recording) or
⌘⇧5. Open `index.html` first. Times are approximate.

---

**0:00–0:25 The problem.** *(the page is open, demo text loaded, not yet compared)*

> "When a notice gets updated, most of it is the same as what I already read.
> Here is a winter storm notice, and on the right is the updated version. Can you
> tell what changed? It's hard: the first sentence was reworded, one time
> changed, and two sentences were added. What's New? is built to make this easy."

**0:25–1:05 Full view.** *(click **Compare**)*

> "I press Compare. New sentences are highlighted in green with a NEW tag.
> This one is orange: it's the same sentence, but a detail changed. The changed
> word, 6, is underlined. Everything I've already read fades to grey, but stays
> in place, so I still have the context."

*(hover the orange sentence)*

> "Hovering shows the earlier wording, 8 PM, so I don't have to switch back."

*(hover the first, faded sentence)*

> "This first sentence was reworded, but the system still recognises it as
> repeated, because it compares words rather than exact strings."

*(point at the summary chips)*

> "At the top I get a summary: 2 new, 1 changed, 5 repeated, 1 removed."

**1:05–1:35 Updates-only view and navigation.** *(tick **Show updates only**)*

> "If I'm in a hurry, Show updates only hides the repeated text and lists just
> the three changes, with the old wording under the changed one. Below,
> I can see the sentence that was removed: the recreation center notice."

*(untick it, press **Next update** two or three times)*

> "In the full view, Next update, or the N key, jumps from one change to the
> next."

**1:35–2:05 Strictness slider.** *(drag **Match strictness** to about 0.85, then back to 0.5)*

> "Match strictness decides how similar a sentence must be to count as
> repeated. If I make it very strict, the reworded sentence is now flagged as
> new, which is a false alarm. The default, 0.5, works well across all my test
> cases."

**2:05–2:40 How it works and evaluation.** *(load example **B06** or **C08** from the menu)*

> "How does it work? Each sentence is matched to the most similar earlier
> sentence by word overlap. If the overlap is low, it's new. If it's high but
> a number, time or name is different, it's changed. I tested this on 30
> LLM-generated, labeled pairs in three groups: added sentences, reworded text, and
> changed details. Exact matching gets an F1 of 0.64, because every reworded
> sentence looks new. My method gets 0.92."

*(C08 shows "in person" → "online" not caught)*

> "It still has limits. Here 'in person' became 'online'. That isn't a number or
> a name, so the system misses it. Heavy paraphrases can also be missed."

**2:40–3:00 Wrap-up.**

> "What's New? shows that a simple, transparent comparison plus careful visual
> design can make updates easy to find without hiding any of the text. The code
> and data are on GitHub. Thanks!"
