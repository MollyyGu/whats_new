"""Builds the final presentation deck (python-pptx).

usage: python3 docs/slides/build_slides.py <img dir> <output.pptx>
<img dir> holds doc.png (app screenshot crop, captured with headless Chrome from
index.html?run=1), icons/ (from make_icons.py) and photos/ (Unsplash, see CREDITS.md).
"""
import os
import sys
import tempfile
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml.ns import qn

IMG, OUT = sys.argv[1], sys.argv[2]
TMP = tempfile.mkdtemp()

def rgb(h): return RGBColor.from_string(h)
BG, INK, MUTED, ACCENT, LINE = "F7F6F2", "17303B", "5B6770", "B5651D", "DAD8D0"
NEW_MARK, CHG_MARK, CHG_INK, REP = "16A34A", "D97706", "7C4A03", "9CA3AF"
FONT = "Arial"
SW, SH = 13.333, 7.5

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
BLANK = prs.slide_layouts[6]


def bg(slide, color):
    f = slide.background.fill
    f.solid(); f.fore_color.rgb = rgb(color)


def text(slide, x, y, w, h, runs, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=None, name=None):
    """runs: str, or list of paragraphs; each paragraph a str or list of (text, {opts})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: tb.name = name
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, p in enumerate(runs if isinstance(runs, list) else [runs]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if spacing: para.space_after = Pt(spacing)
        for t, o in ([(p, {})] if isinstance(p, str) else p):
            r = para.add_run(); r.text = t
            f = r.font; f.name = FONT
            f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold)
            f.underline = o.get("underline", False)
            f.color.rgb = rgb(o.get("color", color))
    return tb


def box(slide, x, y, w, h, fill, line=None, radius=0.08, name=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if name: s.name = name
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line: s.line.color.rgb = rgb(line); s.line.width = Pt(1)
    else: s.line.fill.background()
    s.shadow.inherit = False
    s.adjustments[0] = radius
    return s


def chip(slide, x, y, label, fill, w, size=13):
    s = box(slide, x, y, w, 0.36, fill, radius=0.25)
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label
    r.font.name = FONT; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = rgb("FFFFFF")


def arrow(slide, x1, y1, x2, y2, color=MUTED):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(2)
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))


def icon(slide, name, x, y, d=0.62):
    p = slide.shapes.add_picture(f"{IMG}/icons/{name}.png", Inches(x), Inches(y), Inches(d), Inches(d))
    p.name = f"Icon {name}"


def photo(slide, name, x, y, w, h, focus=(0.5, 0.5), alt=""):
    """Crop a photo to exactly w x h (inches) around a focus point, then place it."""
    im = Image.open(f"{IMG}/photos/{name}.jpg")
    tr = w / h
    iw, ih = im.size
    if iw / ih > tr:
        cw, ch = int(ih * tr), ih
    else:
        cw, ch = iw, int(iw / tr)
    cx = min(max(int(iw * focus[0] - cw / 2), 0), iw - cw)
    cy = min(max(int(ih * focus[1] - ch / 2), 0), ih - ch)
    path = os.path.join(TMP, f"{name}_{w:.2f}x{h:.2f}.jpg")
    im.crop((cx, cy, cx + cw, cy + ch)).save(path, quality=90)
    p = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    p.name = f"Photo {name}"
    if alt:
        p._element.nvPicPr.cNvPr.set("descr", alt)
    return p


def screenshot(slide, x, y, w, name="App screenshot"):
    p = slide.shapes.add_picture(f"{IMG}/doc.png", Inches(x), Inches(y), Inches(w))
    p.name = name
    p.line.color.rgb = rgb(LINE); p.line.width = Pt(0.75)
    return p


def kicker(slide, x, color=MUTED):
    text(slide, x, 0.42, 5, 0.3, "CSE 518  ·  What's New?", size=12, color=color, bold=True)


def title(slide, t, x=0.6, w=12.1, color=INK):
    text(slide, x, 0.78, w, 0.9, t, size=34, bold=True, color=color, name="Title")


def notes(slide, t): slide.notes_slide.notes_text_frame.text = t


# ---------------------------------------------------------------- 1 title
s = prs.slides.add_slide(BLANK); bg(s, INK)
photo(s, "snow", 6.9, 0, SW - 6.9, SH, focus=(0.35, 0.5), alt="A snowy university campus with a clock tower")
text(s, 0.75, 0.6, 5, 0.3, "CSE 518 FINAL PROJECT", size=13, color="C9D3D8", bold=True)
text(s, 0.75, 1.9, 6.0, 1.2, "What's New?", size=60, color="FFFFFF", bold=True, name="Title")
text(s, 0.75, 3.15, 5.6, 1.2, "Showing what changed in a notice you've already read", size=22, color="E3E8EB")
screenshot(s, 0.75, 4.25, 5.6, name="App preview")
text(s, 0.75, 6.75, 5, 0.4, "Molly Gu", size=16, color="FFFFFF", bold=True)
notes(s, "Hi, I'm Molly. My project is What's New?, a reading tool for documents that are mostly "
         "the same as something you've already read, like an updated storm notice.")

# ---------------------------------------------------------------- 2 problem
s = prs.slides.add_slide(BLANK); bg(s, BG)
photo(s, "board", 0, 0, 5.4, SH, focus=(0.45, 0.45), alt="A corkboard covered with flyers and notices")
kicker(s, 6.0)
title(s, "Updates hide in text you already know", x=6.0, w=6.8)
for i, (day, before, digit, after, col) in enumerate([
        ("Monday", "The library is open until ", "8", " PM.", INK),
        ("Tuesday", "The library is open until ", "6", " PM.", ACCENT)]):
    y = 2.75 + i * 1.15
    box(s, 6.0, y, 6.7, 0.9, "FFFFFF", line=LINE, radius=0.12)
    text(s, 6.3, y, 1.4, 0.9, day.upper(), size=12, color=MUTED, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 7.7, y, 4.9, 0.9, [[(before, {}), (digit, {"bold": True, "color": col, "size": 22}), (after, {})]],
         size=19, anchor=MSO_ANCHOR.MIDDLE)
text(s, 6.0, 5.25, 6.7, 1.4,
     "One digit changed. Everything around it looks familiar, so it's easy to skim right past it.",
     size=18, color=INK)
notes(s, "Notices get updated all the time, but most of the new version is stuff you've already read. "
         "Here only one digit changed: the library now closes at 6, not 8. Because the sentence looks familiar, "
         "it's easy to skim past it. So people end up re-reading the whole thing, or missing the change.")

# ---------------------------------------------------------------- 3 interface
s = prs.slides.add_slide(BLANK); bg(s, BG)
kicker(s, 0.6)
title(s, "New text pops out, old text fades")
screenshot(s, 0.6, 2.0, 8.3)
rows = [("sparkle", "New", "highlighted in green"),
        ("pencil", "Changed", "the changed word is underlined"),
        ("check", "Already read", "faded, but never hidden")]
for i, (ic, head, desc) in enumerate(rows):
    y = 2.2 + i * 1.3
    icon(s, ic, 9.4, y)
    text(s, 10.25, y - 0.02, 2.6, 0.4, head, size=18, bold=True)
    text(s, 10.25, y + 0.36, 2.6, 0.6, desc, size=14, color=MUTED)
text(s, 0.6, 5.55, 8.3, 0.4, "The prototype: paste two versions, press Compare.", size=13, color=MUTED)
notes(s, "This is the prototype. You paste the old and new versions and press Compare. New sentences are green. "
         "The changed time is orange, with the 6 underlined, and hovering shows it used to say 8. "
         "Everything you've already read fades, but stays on the page, so you keep the context.")

# ---------------------------------------------------------------- 4 method
s = prs.slides.add_slide(BLANK); bg(s, BG)
kicker(s, 0.6)
title(s, "Two simple checks")
steps = [("compare", "1", "Compare the words", "Is this sentence mostly the same as one in the old version?"),
         ("magnifier", "2", "Check the details", "Did a number, time or name change?")]
for i, (ic, n, head, desc) in enumerate(steps):
    x = 0.6 + i * 4.35
    box(s, x, 2.1, 3.85, 2.9, "FFFFFF", line=LINE, radius=0.06)
    icon(s, ic, x + 0.35, 2.4, d=0.8)
    text(s, x + 0.35, 3.4, 3.2, 0.45, head, size=20, bold=True)
    text(s, x + 0.35, 3.9, 3.2, 1.0, desc, size=15, color=MUTED)
arrow(s, 4.5, 3.55, 4.9, 3.55)
arrow(s, 8.85, 3.55, 9.3, 3.55)
for i, (lab, col) in enumerate([("NEW", NEW_MARK), ("CHANGED", CHG_MARK), ("REPEATED", REP)]):
    chip(s, 9.45, 2.5 + i * 0.75, lab, col, w=2.0)
text(s, 0.6, 5.6, 12.1, 0.9, [[
    ("“Open until 6 PM” matches the old sentence, but the 6 is new, so it's marked ", {}),
    ("changed", {"bold": True, "color": CHG_INK}), (".", {})]], size=17)
box(s, 0.6, 6.45, 12.1, 0.02, LINE, radius=0)
text(s, 0.6, 6.55, 12.1, 0.45, [[("Test data: ", {"bold": True, "color": INK}),
    ("30 pairs of old and new documents generated with an LLM (Claude), with every sentence labeled "
     "new, changed or repeated.", {})]], size=13, color=MUTED)
notes(s, "How does it work? Two simple checks. First, compare the words: if a sentence is mostly the same as one "
         "in the old version, it's not new, even if it was reworded. Second, check the details: did a number, time "
         "or name change? The library sentence matches the old one, but the 6 is new, so it's marked changed. "
         "No machine learning, so it's easy to explain and runs right in the browser. To test it, I used 30 pairs of old and new documents that were generated with an LLM, with every sentence labeled.")

# ---------------------------------------------------------------- 5 results
s = prs.slides.add_slide(BLANK); bg(s, BG)
kicker(s, 0.6)
title(s, "More accurate than exact matching")
cd = CategoryChartData()
cd.categories = ["Exact sentence match", "Word overlap only", "What's New?"]
cd.add_series("F1", (0.64, 0.79, 0.92))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.5), Inches(2.0), Inches(8.0), Inches(3.9), cd)
gf.name = "F1 chart"
ch = gf.chart
ch.has_legend = False; ch.has_title = False
plot = ch.plots[0]; plot.gap_width = 55; plot.vary_by_categories = False
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format = "0.00"; dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size = Pt(16); dl.font.bold = True; dl.font.name = FONT; dl.font.color.rgb = rgb(INK)
ser = plot.series[0]
ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb("C3CAD1")
pt = ser.points[2]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(INK)
va = ch.value_axis
va.maximum_scale = 1.0; va.minimum_scale = 0; va.has_major_gridlines = False; va.visible = False
ca = ch.category_axis
ca.tick_labels.font.size = Pt(15); ca.tick_labels.font.name = FONT; ca.tick_labels.font.color.rgb = rgb(INK)
ca.format.line.fill.background()
text(s, 0.6, 6.05, 8.0, 0.4, "F1 score (higher is better) on 30 LLM-generated document pairs",
     size=13, color=MUTED)
icon(s, "sparkle", 9.4, 2.2, d=0.7)
text(s, 9.4, 3.05, 3.5, 1.2, "0.92", size=66, bold=True, color=INK)
text(s, 9.4, 4.2, 3.4, 1.4, "Handles reworded sentences and still catches small changes like a new time.",
     size=16, color=MUTED)
notes(s, "I tested it on the 30 LLM-generated document pairs. Exact matching gets confused whenever a sentence "
         "is reworded, and plain word overlap misses small changes like a new time. Combining the two checks, "
         "What's New? reaches an F1 of 0.92, against 0.64 for exact matching.")

# ---------------------------------------------------------------- 6 next + thanks
s = prs.slides.add_slide(BLANK); bg(s, INK)
photo(s, "library", 7.6, 0, SW - 7.6, SH, focus=(0.6, 0.55), alt="Students reading at tables in a library")
kicker(s, 0.6, color="9FB0B8")
title(s, "What's next", w=6.5, color="FFFFFF")
icon(s, "warning", 0.6, 2.15, d=0.7)
text(s, 1.55, 2.12, 5.6, 0.45, "It still misses some changes", size=19, bold=True, color="FFFFFF")
text(s, 1.55, 2.6, 5.6, 0.9, "Like “in person” becoming “online”: no number or name changed.",
     size=15, color="AFC0C8")
icon(s, "people", 0.6, 3.9, d=0.7)
text(s, 1.55, 3.87, 5.6, 0.45, "Test it with real readers", size=19, bold=True, color="FFFFFF")
text(s, 1.55, 4.35, 5.6, 0.9, "A user study: do people find every update faster with it?",
     size=15, color="AFC0C8")
text(s, 0.6, 6.2, 6.5, 0.6, "Thank you!", size=30, bold=True, color="FFFFFF")
notes(s, "It's not perfect: if 'in person' becomes 'online', no number or name changed, so it gets faded. "
         "But nothing is ever hidden, so the reader can still see it. The next step is a user study, to check that "
         "people actually find updates faster with it. Thank you!")

prs.save(OUT)
print("saved", OUT)
