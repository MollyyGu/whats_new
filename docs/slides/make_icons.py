"""Draws the small round icons used in the slides (white line art on a coloured circle).
usage: python3 make_icons.py <out dir>"""
import math
import sys
from PIL import Image, ImageDraw

OUT = sys.argv[1]
S = 1024            # draw big, then downsample for smooth edges
W = 56              # stroke width at draw size


def canvas(color):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S - 1, S - 1), fill=color)
    return im, d


def line(d, pts, w=W):
    d.line(pts, fill="white", width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill="white")


def save(im, name):
    im.resize((256, 256), Image.LANCZOS).save(f"{OUT}/{name}.png")


def page(d, x, y, w, h, fill=None):
    d.rounded_rectangle((x, y, x + w, y + h), radius=40, outline="white", width=W, fill=fill)


# two overlapping pages: "compare"
im, d = canvas("#17303B")
page(d, 250, 230, 330, 430, fill="#17303B")
page(d, 440, 360, 330, 430, fill="#17303B")
for i in range(3):
    line(d, [(510, 480 + i * 90), (700, 480 + i * 90)], w=44)
save(im, "compare")

# magnifier: "detail check"
im, d = canvas("#B5651D")
d.ellipse((260, 240, 620, 600), outline="white", width=W)
line(d, [(585, 565), (760, 740)], w=80)
save(im, "magnifier")

# plus: "new"
im, d = canvas("#16A34A")
line(d, [(512, 300), (512, 724)], w=90)
line(d, [(300, 512), (724, 512)], w=90)
save(im, "new")

# pencil: "changed"
im, d = canvas("#D97706")
a = math.radians(45)
cx, cy, L, T = 512, 512, 520, 150
ux, uy = math.cos(a), -math.sin(a)          # along the pencil
px, py = -uy, ux                            # across
def P(t, s): return (cx + ux * t + px * s, cy + uy * t + py * s)
body = [P(-L / 2 + 120, -T / 2), P(L / 2, -T / 2), P(L / 2, T / 2), P(-L / 2 + 120, T / 2)]
d.polygon(body, outline="white", width=W)
d.polygon([P(-L / 2 + 120, -T / 2), P(-L / 2 + 120, T / 2), P(-L / 2, 0)], fill="white")
line(d, [P(L / 2 - 110, -T / 2), P(L / 2 - 110, T / 2)], w=44)
save(im, "pencil")

# check mark: "already read"
im, d = canvas("#9CA3AF")
line(d, [(300, 530), (450, 680), (730, 380)], w=90)
save(im, "check")

# warning triangle: "still misses"
im, d = canvas("#B5651D")
d.polygon([(512, 250), (790, 750), (234, 750)], outline="white", width=W)
line(d, [(512, 430), (512, 590)], w=70)
d.ellipse((477, 640, 547, 710), fill="white")
save(im, "warning")

# two people: "user study"
im, d = canvas("#16A34A")
for ox, sc in ((150, 0.85), (-120, 1.0)):   # back person first, front person overlaps
    hx, hy, hr = 512 + ox, 400 + (1 - sc) * 120, 105 * sc
    d.ellipse((hx - hr - 22, hy - hr - 22, hx + hr + 22, hy + hr + 22), fill="#16A34A")
    d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill="white")
    bw, top = 200 * sc, hy + hr + 40
    d.pieslice((hx - bw - 22, top - 22, hx + bw + 22, top + 2 * bw + 22), 180, 360, fill="#16A34A")
    d.pieslice((hx - bw, top, hx + bw, top + 2 * bw), 180, 360, fill="white")
save(im, "people")

# sparkle: "what's new"
im, d = canvas("#16A34A")
def star(cx, cy, R, r):
    pts = []
    for k in range(8):
        rad = R if k % 2 == 0 else r
        ang = math.pi / 2 + k * math.pi / 4
        pts.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    d.polygon(pts, fill="white")
star(470, 540, 260, 70)
star(700, 330, 110, 30)
save(im, "sparkle")
print("icons written to", OUT)
