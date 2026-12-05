# الجبر والهندسة — numbers are computed in code (answers are right by construction); diagrams are drawn with Pillow.
import sys, math, random, os
from fractions import Fraction
sys.path.insert(0, 'newcats')
from pics import *
R = random.Random(5)
OUT = 'newcats/img/algebra'
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
def sup(n): return ''.join(SUP[int(c)] for c in str(n))
def f(n):
    if isinstance(n, Fraction) and n.denominator != 1:
        return ('−' if n < 0 else '') + f"{abs(n.numerator)}/{n.denominator}"
    n = int(n); return ('−' if n < 0 else '') + str(abs(n))
def sg(n):  # " + 5" / " − 5"
    return (' + ' if n >= 0 else ' − ') + str(abs(n))
def D(ans, cands, fmt=f, unit=''):
    out = [fmt(ans) + unit]
    for c in cands:
        s = fmt(c) + unit
        if s not in out: out.append(s)
        if len(out) == 4: break
    k = 1
    while len(out) < 4:
        for kk in (k, -k):
            s = fmt(ans + kk) + unit
            if s not in out and len(out) < 4: out.append(s)
        k += 1
    return out
def poly2(a, b, c):  # a x² + b x + c with spaced signs (token count is constant)
    s = ('x²' if a == 1 else f'{a}x²')
    s += (' + ' if b >= 0 else ' − ') + (('x' if abs(b) == 1 else f'{abs(b)}x'))
    s += (' + ' if c >= 0 else ' − ') + str(abs(c))
    return s
def fac(p, q): return f"(x{sg(p)})(x{sg(q)})"

EASY, MEDIUM, HARD = [], [], []

# ───────────────────────── text questions ─────────────────────────
# EASY
for a, b in [(3, 10), (5, 12), (8, 15), (7, 20), (12, 30), (9, 14), (6, 25), (15, 40)]:
    x = b - a; EASY.append((f"حل المعادلة: x + {a} = {b}", D(x, [x + 1, x - 1, a + b, b * a // a + 2])))
for a, b in [(4, 9), (7, 3), (10, 12), (6, 8), (3, 17), (9, 9)]:
    x = a + b; EASY.append((f"حل المعادلة: x − {a} = {b}", D(x, [x + 1, x - 1, b - a, a * b])))
for a, k in [(3, 4), (5, 6), (7, 3), (4, 9), (6, 7), (8, 5)]:
    EASY.append((f"حل المعادلة: {a}x = {a * k}", D(k, [k + 1, k - 1, a * k, a + k])))
for a, b in [(4, 5), (3, 9), (6, 4), (5, 8)]:
    EASY.append((f"حل المعادلة: x ÷ {a} = {b}", D(a * b, [a + b, a * b + a, b, a * b - 1])))
for a, b, c in [(3, 4, 2), (5, 2, 6), (7, 3, 3), (10, 4, 5), (8, 6, 2), (9, 2, 7)]:
    EASY.append((f"ما ناتج: {a} + {b} × {c}؟", D(a + b * c, [(a + b) * c, a * b + c, a + b + c, a * b * c])))
for k, m, n in [(4, 3, 2), (5, 2, 7), (3, 4, 1), (6, 5, 3), (2, 8, 4), (7, 3, 5)]:
    EASY.append((f"إذا كانت x = {k} فما قيمة {m}x + {n}؟", D(m * k + n, [m + k + n, m * (k + n), m * k - n, k + n])))
for a, b in [(3, 5), (2, 7), (4, 6), (9, 3), (5, 5)]:
    EASY.append((f"بسّط المقدار: {a}x + {b}x", [f"{a + b}x", f"{a * b}x", f"{a + b}x²", f"{abs(a - b)}x"]))
for a, b in [(-6, -4), (-9, 5), (7, -12), (-8, -3), (-5, 11), (10, -4)]:
    EASY.append((f"ما ناتج: ({a}) + ({b})؟", D(a + b, [a - b, abs(a) + abs(b), -(a + b), a * b])))
for base, e in [(2, 5), (3, 4), (5, 3), (2, 7), (4, 3), (10, 3)]:
    EASY.append((f"ما قيمة {base}{sup(e)}؟", D(base ** e, [base * e, base ** (e - 1), base ** e + base, (base + 1) ** e // (base + 1) + 1])))
for a in [3, 7, 12, 9]:
    EASY.append((f"ما قيمة المقدار |−{a}| + |{a}|؟", D(2 * a, [0, a, -2 * a])))

# MEDIUM
for x, a, b in [(4, 3, 5), (6, 2, 7), (5, 4, 3), (7, 5, 1), (3, 6, 4), (9, 2, 5), (8, 3, 2), (2, 7, 9), (10, 4, 6), (5, 8, 1)]:
    c = a * x + b
    MEDIUM.append((f"حل المعادلة: {a}x + {b} = {c}", D(x, [x + 1, x - 1, (c + b) // a if (c + b) % a == 0 else x + 2, c - b])))
for x, a, c, b in [(5, 5, 2, 4), (4, 7, 3, 2), (6, 6, 4, 1), (3, 8, 5, 6), (7, 9, 5, 2), (2, 10, 4, 3)]:
    d = b + (a - c) * x
    MEDIUM.append((f"حل المعادلة: {a}x + {b} = {c}x + {d}", D(x, [x + 1, x - 1, x + 2, d - b])))
for p, q in [(2, 3), (1, 4), (5, 2), (3, 3), (4, 1), (6, 2)]:
    s, pr = p + q, p * q
    MEDIUM.append((f"ما ناتج: (x + {p})(x + {q})؟", [poly2(1, s, pr), poly2(1, pr, s), poly2(1, s, s), poly2(1, s, pr + 1)]))
for p, q in [(2, 3), (1, 5), (4, 2), (3, 6), (2, 7), (1, 3)]:
    MEDIUM.append((f"حلّل المقدار: {poly2(1, p + q, p * q)}", [fac(p, q), fac(-p, -q), fac(p + q, 1), fac(p, p * q)]))
for (x1, y1), (x2, y2) in [((1, 2), (3, 8)), ((0, 1), (4, 9)), ((2, 5), (5, 14)), ((1, 7), (3, 3)), ((2, 2), (6, 10)), ((0, 4), (2, 10))]:
    m = Fraction(y2 - y1, x2 - x1)
    MEDIUM.append((f"ما ميل المستقيم المار بالنقطتين ({x1}، {y1}) و ({x2}، {y2})؟", D(m, [-m, Fraction(x2 - x1, y2 - y1), m + 1, m - 1])))
for a, b, c in [(2, 3, 7), (3, 4, 5), (5, 2, 8), (4, 1, 9), (2, 6, 4), (3, 1, 11)]:
    k = (c + b) // a + (1 if (c + b) % a else 0)
    xx = Fraction(c + b, a); n = math.floor(xx)
    if xx.denominator == 1:
        MEDIUM.append((f"حل المتباينة: {a}x − {b} > {c}", [f"x > {n}", f"x < {n}", f"x > {n + b}", f"x < {n + b}"]))
for a, b, k in [(2, 3, 4), (3, 1, 5), (5, 2, 3), (4, 7, 2), (6, 5, 3), (2, 9, 6)]:
    MEDIUM.append((f"إذا كانت f(x) = {a}x + {b} فما قيمة f({k})؟", D(a * k + b, [a + k + b, a * (k + b), a * k - b, (a + b) * k])))
for x, y in [(7, 3), (9, 2), (6, 4), (10, 5), (8, 1), (11, 4)]:
    MEDIUM.append((f"إذا كان x + y = {x + y} و x − y = {x - y} فما قيمة x؟", D(x, [y, x + 1, x - 1, x + y])))
for a, b in [(3, 4), (2, 5), (6, 2), (4, 4), (5, 3)]:
    MEDIUM.append((f"بسّط: x{sup(a)} · x{sup(b)}", [f"x{sup(a + b)}", f"x{sup(a * b)}", f"x{sup(abs(a - b) or 1)}", f"{a + b}x"]))
for a, b in [(2, 3), (3, 2), (4, 2), (2, 5)]:
    MEDIUM.append((f"بسّط: (x{sup(a)}){sup(b)}", [f"x{sup(a * b)}", f"x{sup(a + b)}", f"x{sup(a ** b)}", f"{a * b}x"]))
for c, k in [(3, 5), (2, 7), (4, 6), (1, 9)]:
    MEDIUM.append((f"حل المعادلة: |x − {c}| = {k}", [f"{c + k} أو {f(c - k)}", f"{k} أو {f(-k)}", f"{c + k} أو {f(k - c)}", f"{c} أو {f(-c)}"]))
for a1, d in [(3, 4), (5, 3), (2, 6), (7, 2), (1, 5)]:
    seq = ', '.join(str(a1 + i * d) for i in range(3))
    MEDIUM.append((f"في المتتالية {seq}، ... ما قيمة الحد العاشر؟", D(a1 + 9 * d, [a1 + 10 * d, a1 + 8 * d, a1 * 10, a1 + 9 * d + d // 2 + 1])))

# HARD
for p, q in [(2, 3), (1, 6), (4, 5), (-2, 7), (-3, -4), (3, 8), (-1, 9), (5, 6)]:
    b, c = -(p + q), p * q
    eq = poly2(1, b, c) + ' = 0'
    HARD.append((f"ما جذرا المعادلة {eq}؟", [f"{f(p)} و {f(q)}", f"{f(-p)} و {f(-q)}", f"{f(p)} و {f(-q)}", f"{f(-p)} و {f(q)}"]))
for a, b, c in [(1, 6, 5), (2, 3, 1), (1, -4, 4), (3, 2, -1), (1, 2, 5), (2, -5, 2), (1, 8, 12)]:
    disc = b * b - 4 * a * c
    HARD.append((f"ما قيمة المميز (Δ) للمعادلة {poly2(a, b, c)} = 0؟", D(disc, [b * b + 4 * a * c, b * b - 2 * a * c, 4 * a * c - b * b, b * b])))
for h, k in [(3, 2), (-1, 5), (4, -3), (2, 7), (-3, -2), (5, 1)]:
    HARD.append((f"ما إحداثيات رأس القطع المكافئ y = (x{sg(-h)}){sup(2)}{sg(k)}؟", [f"({f(h)}, {f(k)})", f"({f(-h)}, {f(k)})", f"({f(h)}, {f(-k)})", f"({f(k)}, {f(h)})"]))
for p, q in [(3, 4), (2, 5), (1, 6), (2, 9)]:
    HARD.append((f"ما مجموع جذري المعادلة {poly2(1, -(p + q), p * q)} = 0؟", D(p + q, [p * q, -(p + q), p + q + 1, q - p])))
for x, y in [(4, 3), (3, 5), (5, 2), (2, 7), (6, 1), (4, 1)]:
    HARD.append((f"إذا كان 2x + y = {2 * x + y} و x − y = {x - y} فما قيمة x + y؟", D(x + y, [x * y, x, y, x - y])))
for r in [7, 5, 9, 4, 11]:
    HARD.append((f"حلّل المقدار: x² − {r * r}", [f"(x − {r})(x + {r})", f"(x − {r})(x − {r})", f"(x + {r})(x + {r})", f"(x − {r * r})(x + 1)"]))
for base, e in [(2, 5), (3, 4), (2, 6), (5, 3), (10, 3), (7, 2)]:
    HARD.append((f"ما قيمة log{''.join('₀₁₂₃₄₅₆₇₈₉'[int(c)] for c in str(base))} {base ** e}؟", D(e, [e + 1, e - 1, base, base * e])))
for a, b, k in [(2, 1, 3), (3, 2, 4), (4, -1, 2), (5, 3, 2), (2, 5, 6)]:
    HARD.append((f"إذا كانت f(x) = {a}x{sg(b)} و g(x) = x² فما قيمة f(g({k}))؟", D(a * k * k + b, [a * k + b, (a * k + b) ** 2, a + k * k + b, k * k + b])))
for a, r in [(2, 3), (3, 2), (1, 4), (5, 2)]:
    HARD.append((f"في المتتالية الهندسية {a}, {a * r}, {a * r * r}, ... ما الحد الخامس؟", D(a * r ** 4, [a * r ** 5, a * r * 4, a + 4 * r, a * r ** 3])))
for n in [10, 20, 30, 50]:
    HARD.append((f"ما ناتج 1 + 2 + 3 + ... + {n}؟", D(n * (n + 1) // 2, [n * n // 2, n * (n + 1), n * (n - 1) // 2, n * (n + 2) // 2])))
for r, x in [(3, 4), (5, 20), (4, 12), (6, 11), (2, 5)]:
    HARD.append((f"حل المعادلة: √(x + {r * r - x}) = {r}", D(x, [r * r, x + 1, x - 1, r + x])))
for b in [6, 8, 10, 4, 12]:
    HARD.append((f"ما قيمة k التي تجعل x² + {b}x + k مربعاً كاملاً؟", D((b // 2) ** 2, [b, b // 2, b * b, (b // 2) ** 2 + b // 2])))
for den1, den2, tot in [(3, 6, 9), (2, 4, 6), (4, 12, 8), (5, 10, 3)]:
    x = tot * den1 * den2 // (den1 + den2)
    if (tot * den1 * den2) % (den1 + den2) == 0:
        HARD.append((f"حل المعادلة: x/{den1} + x/{den2} = {tot}", D(x, [x + den1, x - den2, tot * (den1 + den2), x // 2 + 1])))

# ───────────────────────── diagrams ─────────────────────────
def fit(pts, box=(70, 50, 570, 370)):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    w, h = max(xs) - min(xs) or 1, max(ys) - min(ys) or 1
    s = min((box[2] - box[0]) / w, (box[3] - box[1]) / h)
    ox = (box[0] + box[2]) / 2 - s * (min(xs) + max(xs)) / 2; oy = (box[1] + box[3]) / 2 - s * (min(ys) + max(ys)) / 2
    return [(s * x + ox, s * y + oy) for x, y in pts]
def adeg(v, p):  # math angle of direction v -> p
    return math.degrees(math.atan2(-(p[1] - v[1]), p[0] - v[0])) % 360
def vertex_arc(d, v, p1, p2, r=30, col=RED, w=4):
    a1, a2 = adeg(v, p1), adeg(v, p2); diff = (a2 - a1) % 360
    if diff > 180: a1, diff = a2, 360 - diff
    arc(d, v, r, a1, a1 + diff, w, col); return a1 + diff / 2
def vlabel(d, v, mid, s, r=58, col=RED, sz=26): text(d, pol(v, r, mid), s, sz, col)
def deg(n): return f"{n}°"
def ang_opts(ans, extra):
    return D(ans, extra, f, '°')
def save_img(im, name):
    p = f"{OUT}/{name}.png"; save(im, p); return p
def tri_with_angles(a, b):
    A, B = (0, 0), (1, 0)
    ac = math.sin(math.radians(b)) / math.sin(math.radians(a + b))
    C = (ac * math.cos(math.radians(a)), -ac * math.sin(math.radians(a)))
    return fit([A, B, C], (110, 60, 530, 360))

def region_marks(d, c, bounds, label, col, r=46, lr=84, sz=24, bg=None):
    a1, a2 = bounds; arc(d, c, r, a1, a2, 4, col); text(d, pol(c, lr, (a1 + a2) / 2), label, sz, col, bg=bg)
def regions(alpha): return {'NE': (0, alpha), 'NW': (alpha, 180), 'SW': (180, 180 + alpha), 'SE': (180 + alpha, 360)}

# --- angle type
def img_angle_type(th):
    im, d = canvas(); x0 = 140 + 260 * th / 180; v = (x0, 330)
    L1 = min(300, 600 - x0); line(d, v, (v[0] + L1, v[1]), 5); line(d, v, pol(v, 250, th), 5)
    if th == 90: right_mark(d, v, 0, 90, 30)
    else: arc(d, v, 55, 0, th, 4, RED)
    text(d, pol(v, 100, th / 2 if th > 40 else 22), deg(th), 26, RED)
    dot(d, v)
    return save_img(im, f"angtype_{th}")
names = {30: 'حادة', 45: 'حادة', 60: 'حادة', 80: 'حادة', 90: 'قائمة', 110: 'منفرجة', 135: 'منفرجة', 150: 'منفرجة', 180: 'مستقيمة'}
for th in [30, 45, 60, 80, 90, 110, 135, 150, 180]:
    right = names[th]; others = [n for n in ['حادة', 'قائمة', 'منفرجة', 'مستقيمة'] if n != right]
    EASY.append(("ما نوع هذه الزاوية؟", [right] + others, img_angle_type(th)))

# --- complementary / supplementary
def img_comp(th):
    im, d = canvas(); v = (150, 340)
    line(d, v, (v[0] + 400, v[1]), 5); line(d, v, (v[0], v[1] - 280), 5); line(d, v, pol(v, 330, th), 5, BLUE)
    arc(d, v, 70, 0, th, 4, GREEN); text(d, pol(v, 105, th / 2), deg(th), 24, GREEN)
    arc(d, v, 120, th, 90, 4, RED); text(d, pol(v, 158, (th + 90) / 2), "x", 28, RED); right_mark(d, v, 0, 90, 22)
    return save_img(im, f"comp_{th}")
def img_supp(th):
    im, d = canvas(); v = (320, 340)
    line(d, (50, 340), (590, 340), 5); line(d, v, pol(v, 280, th), 5, BLUE)
    arc(d, v, 70, 0, th, 4, GREEN); text(d, pol(v, 108, th / 2), deg(th), 24, GREEN)
    arc(d, v, 125, th, 180, 4, RED); text(d, pol(v, 162, (th + 180) / 2), "x", 28, RED)
    return save_img(im, f"supp_{th}")
for th in [20, 35, 50, 65, 25, 70]:
    EASY.append(("زاويتان متتامّتان مجموعهما 90° كما في الرسم. ما قيمة x؟", ang_opts(90 - th, [th, 180 - th, 90 + th, 80 - th]), img_comp(th)))
for th in [40, 70, 100, 125, 55, 110]:
    EASY.append(("زاويتان على مستقيم واحد (مجموعهما 180°). ما قيمة x؟", ang_opts(180 - th, [th, 90 - th if th < 90 else th - 90, 360 - th, 180 + th]), img_supp(th)))

# --- shape names
def img_shape(kind):
    im, d = canvas(); c = (320, 210)
    if kind == 'circle': d.ellipse([c[0] - 150, c[1] - 150, c[0] + 150, c[1] + 150], fill=LIGHT, outline=INK, width=5)
    elif kind.startswith('poly'):
        n = int(kind[4:]); poly(d, [pol(c, 150, 90 + i * 360 / n) for i in range(n)], 5, INK, True, LIGHT)
    elif kind == 'square': poly(d, [(170, 60), (470, 60), (470, 360), (170, 360)], 5, INK, True, LIGHT)
    elif kind == 'rect': poly(d, [(110, 100), (530, 100), (530, 320), (110, 320)], 5, INK, True, LIGHT)
    elif kind == 'rhombus': poly(d, [(320, 40), (500, 210), (320, 380), (140, 210)], 5, INK, True, LIGHT)
    elif kind == 'trap': poly(d, [(190, 90), (450, 90), (560, 330), (80, 330)], 5, INK, True, LIGHT)
    elif kind == 'para': poly(d, [(200, 90), (560, 90), (440, 330), (80, 330)], 5, INK, True, LIGHT)
    return save_img(im, f"shape_{kind}")
SH = {'poly3': 'مثلث', 'square': 'مربع', 'rect': 'مستطيل', 'circle': 'دائرة', 'rhombus': 'معين', 'poly5': 'خماسي', 'poly6': 'سداسي', 'poly8': 'ثماني', 'trap': 'شبه منحرف', 'para': 'متوازي أضلاع'}
ONE = ['مثلث', 'مربع', 'مستطيل', 'دائرة', 'معين', 'خماسي', 'سداسي', 'ثماني']
for k, nm in SH.items():
    pool = [x for x in (['شبه منحرف', 'متوازي أضلاع'] if len(nm.split()) == 2 else ONE) if x != nm]
    R2 = random.Random(k); R2.shuffle(pool)
    wrong = pool[:3]
    if len(nm.split()) == 2: wrong = [p for p in ['شبه منحرف', 'متوازي أضلاع'] if p != nm] + R2.sample([x for x in ONE if x != nm], 2)
    EASY.append(("ما اسم هذا الشكل؟", [nm] + wrong[:3], img_shape(k)))

# --- rectangle area / perimeter
def img_rect(w, h):
    im, d = canvas(); x0, y0 = 120, 90; ww = min(380, w * 38); hh = min(230, h * 30)
    poly(d, [(x0, y0), (x0 + ww, y0), (x0 + ww, y0 + hh), (x0, y0 + hh)], 5, INK, True, LIGHT)
    text(d, (x0 + ww / 2, y0 - 26), str(w), 30, RED); text(d, (x0 + ww + 36, y0 + hh / 2), str(h), 30, BLUE)
    return save_img(im, f"rect_{w}x{h}")
for w, h in [(8, 5), (9, 4), (12, 6), (7, 7), (10, 3), (6, 9)]:
    ar, pe = w * h, 2 * (w + h)
    img = img_rect(w, h)
    EASY.append(("ما مساحة هذا المستطيل (الأبعاد بالسنتيمتر)؟", D(ar, [pe, w + h, ar + w, ar - h]), img))
    EASY.append(("ما محيط هذا المستطيل (الأبعاد بالسنتيمتر)؟", D(pe, [ar, w + h, 2 * w * h // 2 + h, pe - 2]), img))

# --- coordinates
def grid(d, c=(320, 210), u=38, rng=5, labels=True):
    for i in range(-rng, rng + 1):
        col = (205, 205, 205) if i else INK
        line(d, (c[0] + i * u, c[1] - rng * u), (c[0] + i * u, c[1] + rng * u), 2 if i else 4, col)
        line(d, (c[0] - rng * u, c[1] + i * u), (c[0] + rng * u, c[1] + i * u), 2 if i else 4, col)
    if labels:
        for i in range(-rng, rng + 1):
            if i and i % 1 == 0:
                text(d, (c[0] + i * u, c[1] + 14), f(i), 12, (90, 90, 90), False); text(d, (c[0] - 16, c[1] + i * -u), f(i), 12, (90, 90, 90), False)
def img_point(x, y):
    im, d = canvas(); c = (320, 210); u = 38; grid(d); p = (c[0] + x * u, c[1] - y * u)
    dot(d, p, 9, RED); text(d, (p[0] + 18, p[1] - 18), "A", 28, RED)
    return save_img(im, f"pt_{x}_{y}")
for x, y in [(3, 2), (-2, 4), (4, -3), (-3, -1), (1, 5), (-4, 2)]:
    EASY.append(("ما إحداثيات النقطة A في المستوى؟", [f"({f(x)}, {f(y)})", f"({f(y)}, {f(x)})", f"({f(-x)}, {f(y)})", f"({f(x)}, {f(-y)})"], img_point(x, y)))

# ───────── MEDIUM diagrams
def img_tri(a, b):
    im, d = canvas(); A, B, C = tri_with_angles(a, b); poly(d, [A, B, C], 5, INK, True, LIGHT)
    for v, p, q, s in [(A, B, C, deg(a)), (B, C, A, deg(b)), (C, A, B, 'x')]:
        mid = vertex_arc(d, v, p, q, 30, RED if s == 'x' else GREEN); vlabel(d, v, mid, s, 62, RED if s == 'x' else GREEN)
    return save_img(im, f"tri_{a}_{b}")
for a, b in [(50, 60), (40, 75), (35, 65), (55, 45), (30, 100), (70, 50), (25, 110), (80, 40)]:
    x = 180 - a - b
    MEDIUM.append(("ما قيمة x في هذا المثلث؟", ang_opts(x, [a + b, 180 - a, 90 - a, x + 10]), img_tri(a, b)))

def img_vert(al, given, ask):
    im, d = canvas(); c = (320, 210); rg = regions(al)
    line(d, pol(c, 270, 0), pol(c, 270, 180), 5); line(d, pol(c, 200, al), pol(c, 200, al + 180), 5, BLUE)
    th = rg[given][1] - rg[given][0]
    region_marks(d, c, rg[given], deg(th), GREEN); region_marks(d, c, rg[ask], 'x', RED, 62, 104)
    dot(d, c); return save_img(im, f"vert_{al}_{given}_{ask}"), rg[ask][1] - rg[ask][0]
for al, given, ask in [(50, 'NE', 'SW'), (65, 'NE', 'NW'), (40, 'SW', 'NE'), (70, 'NW', 'SE'), (55, 'SE', 'NW'), (35, 'NE', 'SE'), (60, 'SW', 'NW'), (75, 'NW', 'SW')]:
    img, ans = img_vert(al, given, ask); gv = regions(al)[given][1] - regions(al)[given][0]
    MEDIUM.append(("يتقاطع مستقيمان كما في الرسم. ما قيمة x؟", ang_opts(ans, [gv, 180 - ans, 90 - ans if ans < 90 else ans - 90, 360 - gv - ans]), img))

def img_par(al, r1, r2, l1, l2, name):
    im, d = canvas(); y1, y2 = 130, 290; s = (y2 - y1) / math.sin(math.radians(al)); Px = 320 + 0.5 * s * math.cos(math.radians(al))
    P = (Px, y1); Q = (Px - s * math.cos(math.radians(al)), y2); rg = regions(al)
    line(d, (40, y1), (600, y1), 4); line(d, (40, y2), (600, y2), 4)
    for yy in (y1, y2):
        for dx in (0, 14): d.line([(560 + dx, yy - 9), (572 + dx, yy), (560 + dx, yy + 9)], fill=INK, width=3)
    line(d, pol(P, 75, al), pol(Q, 75, al + 180), 5, BLUE)
    region_marks(d, P, rg[r1], l1, GREEN, 36, 92, 20, BG); region_marks(d, Q, rg[r2], l2, RED, 36, 92, 20, BG)
    dot(d, P, 5); dot(d, Q, 5); return save_img(im, name)
PAR = [(55, 'NE', 'NE'), (65, 'SE', 'NW'), (50, 'NW', 'NW'), (70, 'SW', 'SW'), (40, 'NE', 'SW'), (60, 'SE', 'SE'), (45, 'NW', 'SE'), (75, 'NE', 'NW'), (35, 'SW', 'NE'), (55, 'SE', 'NE')]
for al, r1, r2 in PAR:
    rg = regions(al); v1 = rg[r1][1] - rg[r1][0]; v2 = rg[r2][1] - rg[r2][0]
    MEDIUM.append(("المستقيمان الأفقيان متوازيان ويقطعهما مستقيم ثالث. ما قيمة x؟", ang_opts(v2, [v1, 180 - v2, 90, 180 - v1 + 10]), img_par(al, r1, r2, deg(v1), 'x', f"par_{al}_{r1}_{r2}")))

def img_iso(a):
    im, d = canvas(); A, B, C = fit([(-1, 0), (1, 0), (0, -math.tan(math.radians(a)))], (110, 60, 530, 360)); poly(d, [A, B, C], 5, INK, True, LIGHT)
    tick(d, A, C, 1); tick(d, B, C, 1)
    m = vertex_arc(d, A, B, C, 36, GREEN); vlabel(d, A, m, deg(a), 70, GREEN)
    m = vertex_arc(d, C, A, B, 36, RED); vlabel(d, C, m, 'x', 66, RED)
    return save_img(im, f"iso_{a}")
for a in [50, 65, 40, 70, 55, 35]:
    MEDIUM.append(("المثلث متساوي الساقين (الضلعان المتعلّم عليهما متساويان). ما قيمة x؟", ang_opts(180 - 2 * a, [a, 180 - a, 90 - a, 2 * a]), img_iso(a)))

def img_tarea(b, h, off):
    im, d = canvas(); A, B, C = (90, 350), (90 + b * 38, 350), (90 + off * 38, 350 - h * 30)
    poly(d, [A, B, C], 5, INK, True, LIGHT); F = (C[0], 350)
    d.line([C, F], fill=RED, width=3); right_mark(d, F, 180, 90, 18, RED)
    text(d, ((A[0] + B[0]) / 2, 385), f"{b}", 28, BLUE); text(d, (C[0] + 26, (C[1] + 350) / 2), f"{h}", 28, RED)
    return save_img(im, f"tarea_{b}_{h}_{off}")
for b, h, off in [(10, 6, 3), (8, 7, 5), (12, 5, 6), (9, 8, 2), (14, 4, 7), (6, 9, 4)]:
    ar = b * h // 2
    MEDIUM.append(("ما مساحة هذا المثلث (الأبعاد بالسنتيمتر)؟", D(ar, [b * h, b + h, ar + b, (b + h) * 2]), img_tarea(b, h, off)))

def img_circ(kind, r):
    im, d = canvas(); c = (320, 210); R_ = 140
    d.ellipse([c[0] - R_, c[1] - R_, c[0] + R_, c[1] + R_], fill=LIGHT, outline=INK, width=5); dot(d, c, 6)
    if kind == 'r': line(d, c, pol(c, R_, 35), 5, RED); text(d, pol(c, R_ / 2 + 4, 35 + 18), f"r = {r}", 26, RED)
    else: line(d, pol(c, R_, 180), pol(c, R_, 0), 5, RED); text(d, (c[0], c[1] + 28), f"d = {r}", 26, RED)
    return save_img(im, f"circ_{kind}_{r}")
for kind, r in [('r', 6), ('r', 5), ('r', 9), ('d', 10), ('d', 14), ('r', 4)]:
    rad = r if kind == 'r' else r // 2; img = img_circ(kind, r)
    MEDIUM.append(("ما محيط هذه الدائرة بدلالة π؟", [f"{2 * rad}π", f"{rad}π", f"{rad * rad}π", f"{4 * rad}π"], img))
for kind, r in [('r', 3), ('r', 7), ('d', 8), ('d', 12), ('r', 10)]:
    rad = r if kind == 'r' else r // 2; img = img_circ(kind, r)
    MEDIUM.append(("ما مساحة هذه الدائرة بدلالة π؟", [f"{rad * rad}π", f"{2 * rad}π", f"{rad}π", f"{rad * rad * 2}π"], img))

def img_line(x1, y1, x2, y2):
    im, d = canvas(); c = (320, 210); u = 38; grid(d, labels=False)
    m = Fraction(y2 - y1, x2 - x1); pts = []
    for xx in (-5, 5):
        yy = y1 + m * (xx - x1); pts.append((c[0] + xx * u, c[1] - float(yy) * u))
    xs = [p for p in pts]; d.line(pts, fill=BLUE, width=5)
    for (x, y), nm in (((x1, y1), 'P'), ((x2, y2), 'Q')):
        p = (c[0] + x * u, c[1] - y * u); dot(d, p, 8, RED); text(d, (p[0] + 22, p[1] - 14), f"({f(x)}, {f(y)})", 18, RED)
    return save_img(im, f"line_{x1}_{y1}_{x2}_{y2}")
for (x1, y1), (x2, y2) in [((0, 1), (2, 5)), ((-2, -1), (2, 1)), ((-1, 3), (2, 0)), ((0, -2), (3, 1)), ((-3, 2), (1, -2)), ((-2, 0), (2, 4)), ((-4, -3), (0, 1)), ((1, 4), (4, -2))]:
    m = Fraction(y2 - y1, x2 - x1)
    MEDIUM.append(("ما ميل المستقيم المرسوم عبر النقطتين المعلّمتين؟", D(m, [-m, 1 / m if m else 2, m + 1, m * 2]), img_line(x1, y1, x2, y2)))

def img_ineq(k, closed, right):
    im, d = canvas(); y = 210; line(d, (40, y), (600, y), 5)
    for i in range(-6, 7):
        x = 320 + i * 40; line(d, (x, y - 10), (x, y + 10), 3); text(d, (x, y + 30), f(i), 18, (70, 70, 70), False)
    x = 320 + k * 40
    line(d, (x, y), (590 if right else 50, y), 10, RED); arrow(d, (x, y), (598 if right else 42, y), 10, RED, 20)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=RED if closed else BG, outline=RED, width=5)
    return save_img(im, f"ineq_{k}_{int(closed)}_{int(right)}")
for k, closed, right in [(2, False, True), (-1, True, True), (3, True, False), (-3, False, False), (1, True, True), (4, False, False)]:
    sign = ('≥' if closed else '>') if right else ('≤' if closed else '<')
    wrong = [f"x {s} {f(k)}" for s in ['>', '≥', '<', '≤'] if s != sign]
    MEDIUM.append(("أي متباينة يمثلها هذا الرسم على خط الأعداد؟", [f"x {sign} {f(k)}"] + wrong, img_ineq(k, closed, right)))

# ───────── HARD diagrams
def img_pyth(a, b, c, hide):
    im, d = canvas(); A, B, C = fit([(0, 0), (a, 0), (0, -b)], (100, 60, 540, 350)); poly(d, [A, B, C], 5, INK, True, LIGHT); right_mark(d, A, 0, 90, 24)
    la, lb, lc = f"{a}", f"{b}", f"{c}"
    vals = {'a': la, 'b': lb, 'c': lc}; vals[hide] = '?'
    text(d, ((A[0] + B[0]) / 2, A[1] + 28), vals['a'], 28, BLUE); text(d, (A[0] - 30, (A[1] + C[1]) / 2), vals['b'], 28, GREEN)
    text(d, ((B[0] + C[0]) / 2 + 30, (B[1] + C[1]) / 2 - 18), vals['c'], 28, RED)
    return save_img(im, f"pyth_{a}_{b}_{c}_{hide}")
for a, b, c, hide in [(3, 4, 5, 'c'), (5, 12, 13, 'c'), (8, 15, 17, 'c'), (6, 8, 10, 'c'), (7, 24, 25, 'c'), (9, 12, 15, 'c'), (12, 5, 13, 'a'), (8, 6, 10, 'a'), (15, 8, 17, 'b'), (24, 7, 25, 'b')]:
    ans = {'a': a, 'b': b, 'c': c}[hide]; other = [a, b, c]
    HARD.append(("المثلث قائم الزاوية (بالسنتيمتر). ما طول الضلع المجهول؟", D(ans, [a + b if hide == 'c' else c - a + 1, ans + 1, ans - 1, a * b if hide == 'c' else ans + 2]), img_pyth(a, b, c, hide)))

def img_poly(n):
    im, d = canvas(); c = (320, 210); poly(d, [pol(c, 160, 90 + i * 360 / n) for i in range(n)], 5, INK, True, LIGHT)
    text(d, c, f"n = {n}", 34, RED); return save_img(im, f"npoly_{n}")
for n in [5, 6, 8, 9, 10, 12]:
    tot = (n - 2) * 180; each = tot // n; img = img_poly(n)
    HARD.append(("ما مجموع الزوايا الداخلية لهذا المضلع المنتظم؟", ang_opts(tot, [tot + 180, tot - 180, n * 180, 360]), img))
    if tot % n == 0: HARD.append(("ما قياس كل زاوية داخلية في هذا المضلع المنتظم؟", ang_opts(each, [360 // n if 360 % n == 0 else each - 10, 180 - each, each + 12, each - 12]), img))

def img_insc(th):
    im, d = canvas(); c = (320, 215); r = 150; d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=INK, width=5, fill=LIGHT)
    A = pol(c, r, 270 - th / 2); B = pol(c, r, 270 + th / 2); C = pol(c, r, 90)
    line(d, c, A, 5, RED); line(d, c, B, 5, RED); line(d, C, A, 5, BLUE); line(d, C, B, 5, BLUE)
    for p, s in ((A, 'A'), (B, 'B'), (C, 'C'), (c, 'O')): dot(d, p, 6); text(d, (p[0] + (0 if s != 'O' else 14), p[1] + (22 if s in 'AB' else -22 if s == 'C' else -16)), s, 22, INK)
    vertex_arc(d, c, A, B, 28, RED); text(d, (c[0], c[1] + 64), deg(th), 22, RED)
    m = vertex_arc(d, C, A, B, 40, GREEN); vlabel(d, C, m, 'x', 70, GREEN)
    return save_img(im, f"insc_{th}")
for th in [60, 80, 100, 120, 140, 160, 70, 110]:
    HARD.append(("O مركز الدائرة، والزاوية AOB مركزية. ما قيمة الزاوية المحيطية x؟", ang_opts(th // 2, [th, 2 * th, 180 - th, th // 2 + 10]), img_insc(th)))

def img_sim(a, b, k):
    im, d = canvas()
    T1 = fit([(0, 0), (a, 0), (0, -b)], (40, 80, 270, 340)); T2 = fit([(0, 0), (a * k, 0), (0, -b * k)], (350, 50, 600, 340))
    poly(d, T1, 5, INK, True, LIGHT); poly(d, T2, 5, INK, True, LIGHT); right_mark(d, T1[0], 0, 90, 18); right_mark(d, T2[0], 0, 90, 18)
    text(d, ((T1[0][0] + T1[1][0]) / 2, T1[0][1] + 26), f"{a}", 26, BLUE); text(d, (T1[0][0] - 24, (T1[0][1] + T1[2][1]) / 2), f"{b}", 26, GREEN)
    text(d, ((T2[0][0] + T2[1][0]) / 2, T2[0][1] + 26), f"{a * k}", 26, BLUE); text(d, (T2[0][0] - 26, (T2[0][1] + T2[2][1]) / 2), "x", 30, RED)
    return save_img(im, f"sim_{a}_{b}_{k}")
for a, b, k in [(3, 4, 2), (4, 5, 3), (2, 7, 4), (5, 6, 2), (3, 8, 3), (6, 5, 2)]:
    HARD.append(("المثلثان قائما الزاوية ومتشابهان. ما قيمة x؟", D(b * k, [b + k, b * k + a, a * k, b * k - 1]), img_sim(a, b, k)))

def img_ext(a, b):
    im, d = canvas()
    A0, B0 = (0, 0), (1, 0); ac = math.sin(math.radians(b)) / math.sin(math.radians(a + b))
    C0 = (ac * math.cos(math.radians(a)), -ac * math.sin(math.radians(a)))
    A, B, C = fit([A0, B0, C0, (1.7, 0)], (60, 60, 580, 360))[:3]; E = (B[0] + 170, B[1])
    poly(d, [A, B, C], 5, INK, True, LIGHT); line(d, B, E, 5)
    m = vertex_arc(d, A, B, C, 34, GREEN); vlabel(d, A, m, deg(a), 66, GREEN)
    m = vertex_arc(d, C, A, B, 34, GREEN); vlabel(d, C, m, deg(b), 66, GREEN)
    a1, a2 = adeg(B, E), adeg(B, C)
    arc(d, B, 46, a1, a2, 4, RED); text(d, pol(B, 84, (a1 + a2) / 2), 'x', 28, RED)
    return save_img(im, f"ext_{a}_{b}")
for a, b in [(50, 60), (40, 70), (35, 55), (65, 45), (30, 80), (55, 75)]:
    HARD.append(("x هي الزاوية الخارجية للمثلث عند الرأس B. ما قيمتها؟", ang_opts(a + b, [180 - a - b, a, b, 180 - a]), img_ext(a, b)))

def lab(a, b): return f"({a}x{sg(b)})°" if a != 1 else f"(x{sg(b)})°"
HARDPAR = [(60, 'NE', 'NE'), (50, 'SE', 'NW'), (65, 'NW', 'SE'), (55, 'NE', 'NW'), (70, 'SW', 'NE'), (40, 'SE', 'SE'), (75, 'NW', 'NW'), (45, 'NE', 'SE')]
for i, (al, r1, r2) in enumerate(HARDPAR):
    rg = regions(al); v1 = rg[r1][1] - rg[r1][0]; v2 = rg[r2][1] - rg[r2][0]
    a1, a2 = [(2, 3), (3, 2), (2, 4), (3, 4), (2, 5), (4, 3), (3, 5), (2, 6)][i]
    # choose integer x so that a1*x + b1 = v1  and  a2*x + b2 = v2 with small constants
    for x in range(8, 40):
        b1, b2 = v1 - a1 * x, v2 - a2 * x
        if abs(b1) <= 40 and abs(b2) <= 40 and b1 != 0 and b2 != 0: break
    HARD.append(("المستقيمان الأفقيان متوازيان. ما قيمة x؟", D(x, [x + 5, x - 5, x + 10, x - 3]), img_par(al, r1, r2, lab(a1, b1), lab(a2, b2), f"parx_{al}_{r1}_{r2}")))
