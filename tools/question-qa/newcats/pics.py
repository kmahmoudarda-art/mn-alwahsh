"""Tiny drawing helpers (Pillow) for the quiz diagrams. Everything is drawn from scratch, so there is
nothing to license or attribute. Math angles are in degrees, counter-clockwise from the +x axis."""
import math, os
from PIL import Image, ImageDraw, ImageFont
W, H = 640, 420
BG = (255, 252, 244); INK = (30, 30, 30); RED = (192, 57, 43); BLUE = (41, 98, 163)
GREEN = (39, 140, 80); GREY = (170, 170, 170); LIGHT = (225, 232, 245); ORANGE = (230, 126, 34)
FP = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def font(sz, bold=True): return ImageFont.truetype(FB if bold else FP, sz)
def canvas():
    im = Image.new('RGB', (W, H), BG); return im, ImageDraw.Draw(im)
def text(d, xy, s, sz=26, fill=INK, bold=True, anchor='mm', bg=None):
    fo = font(sz, bold)
    if bg:
        x0, y0, x1, y1 = d.textbbox(tuple(xy), s, font=fo, anchor=anchor); d.rectangle([x0 - 4, y0 - 2, x1 + 4, y1 + 2], fill=bg)
    d.text(tuple(xy), s, font=fo, fill=fill, anchor=anchor)
def pol(c, r, deg): return (c[0] + r * math.cos(math.radians(deg)), c[1] - r * math.sin(math.radians(deg)))
def line(d, a, b, w=4, fill=INK): d.line([tuple(a), tuple(b)], fill=fill, width=w)
def poly(d, pts, w=4, fill=INK, close=True, shade=None):
    pts = [tuple(p) for p in pts]
    if shade: d.polygon(pts, fill=shade)
    d.line(pts + ([pts[0]] if close else []), fill=fill, width=w, joint='curve')
def arc(d, c, r, a1, a2, w=4, fill=RED):
    d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], start=-a2, end=-a1, fill=fill, width=w)
def dot(d, p, r=6, fill=INK): d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)
def right_mark(d, v, a1, a2, s=24, fill=INK):
    p1 = pol(v, s, a1); p2 = pol(v, s, a2); p3 = (p1[0] + p2[0] - v[0], p1[1] + p2[1] - v[1])
    d.line([p1, p3, p2], fill=fill, width=3)
def arrow(d, a, b, w=5, fill=INK, head=16):
    line(d, a, b, w, fill)
    ang = math.atan2(a[1] - b[1], b[0] - a[0])  # math angle of a->b (y flipped)
    for s in (+1, -1):
        t = ang + math.pi + s * math.radians(25)
        d.line([tuple(b), (b[0] + head * math.cos(t), b[1] - head * math.sin(t))], fill=fill, width=w)
def tick(d, a, b, n=1, size=12, fill=INK):
    """equal-length tick marks on segment a-b"""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); nx, ny = -math.sin(ang), math.cos(ang)
    for i in range(n):
        off = (i - (n - 1) / 2) * 8
        cx, cy = mx + off * math.cos(ang), my + off * math.sin(ang)
        d.line([(cx - nx * size, cy - ny * size), (cx + nx * size, cy + ny * size)], fill=fill, width=3)
def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, optimize=True)
