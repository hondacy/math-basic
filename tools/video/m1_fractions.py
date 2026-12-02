import math, subprocess, sys, os, json
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf'
_fc = {}
def font(size, weight='Bold'):
    k = (size, weight)
    if k not in _fc:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_name(weight)
        _fc[k] = f
    return _fc[k]

BG = (255, 248, 236)
INK = (45, 52, 84)
ORANGE = (255, 138, 61)
TEAL = (34, 166, 179)
PURPLE = (124, 92, 214)
PINK = (240, 84, 120)
GREEN = (60, 179, 113)
YELLOW = (255, 200, 60)
EMPTY = (255, 255, 255)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def rgba(c, a): return (c[0], c[1], c[2], int(255 * clamp(a)))
def mix(c1, c2, k): return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))

# ---------- drawing primitives ----------
def text(d, xy, s, size, color=INK, a=1.0, weight='Bold', anchor='mm', stroke=0, stroke_color=(255,255,255)):
    if a <= 0: return
    d.text(xy, s, font=font(size, weight), fill=rgba(color, a), anchor=anchor,
           stroke_width=stroke, stroke_fill=rgba(stroke_color, a))

def fraction(d, cx, cy, num, den, size=70, color=INK, a=1.0):
    if a <= 0: return
    f = font(size)
    text(d, (cx, cy - size * 0.62), str(num), size, color, a)
    text(d, (cx, cy + size * 0.62), str(den), size, color, a)
    half = size * 0.45 + (size * 0.25 if max(len(str(num)), len(str(den))) > 1 else 0)
    d.rounded_rectangle([cx - half, cy - size * 0.06, cx + half, cy + size * 0.06], radius=size*0.05, fill=rgba(color, a))

def rocket_parts(d, x0, x1, y0, y1, a, flame=0.0, t=0.0):
    h = y1 - y0
    nose = h * 1.0
    # nose cone (left = forward)
    d.polygon([(x0 + 2, y0), (x0 - nose, (y0 + y1) / 2), (x0 + 2, y1)], fill=rgba(PINK, a), outline=rgba(INK, a))
    d.line([(x0, y0), (x0 - nose, (y0 + y1) / 2), (x0, y1)], fill=rgba(INK, a), width=5, joint='curve')
    # fins at the tail (right)
    fw = h * 0.75
    for sgn, yy in ((-1, y0), (1, y1)):
        pts = [(x1 - fw * 0.9, yy), (x1 + 4, yy), (x1 + fw * 0.45, yy + sgn * h * 0.5), (x1 - fw * 0.35, yy + sgn * h * 0.5)]
        d.polygon(pts, fill=rgba(PURPLE, a))
        d.line(pts + [pts[0]], fill=rgba(INK, a), width=5, joint='curve')
    # nozzle
    d.rectangle([x1, y0 + h * 0.28, x1 + h * 0.22, y1 - h * 0.28], fill=rgba(INK, a))
    if flame > 0:
        L = h * (1.1 + 0.25 * math.sin(t * 40)) * flame
        cy = (y0 + y1) / 2
        nx = x1 + h * 0.22
        d.polygon([(nx, cy - h * 0.25), (nx + L, cy), (nx, cy + h * 0.25)], fill=rgba(ORANGE, a))
        d.polygon([(nx, cy - h * 0.13), (nx + L * 0.6, cy), (nx, cy + h * 0.13)], fill=rgba(YELLOW, a))

def stick(d, cx, cy, w, h, parts, color, filled=0.0, cut=1.0, a=1.0, from_right=True, slide=0.0, glow=None, rocket=True, flame=0.0, t=0.0):
    """filled: float number of parts filled (fractional = part filling). cut: 0..1 how far cut lines are drawn."""
    if a <= 0: return
    if rocket: cx += h * 0.35
    x0, x1 = cx - w / 2 + slide, cx + w / 2 + slide
    y0, y1 = cy - h / 2, cy + h / 2
    if rocket: rocket_parts(d, x0, x1, y0, y1, a, flame, t)
    # shadow
    d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], radius=14, fill=rgba((0, 0, 0), 0.10 * a))
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=rgba(EMPTY, a))
    pw = w / parts
    for i in range(parts):
        k = clamp(filled - i)
        if k <= 0: continue
        if from_right:
            px1 = x1 - i * pw; px0 = px1 - pw
        else:
            px0 = x0 + i * pw; px1 = px0 + pw
        # fill grows from bottom
        fy0 = y1 - (y1 - y0) * k
        right_end = (i == 0) if from_right else (i == parts - 1)
        left_end = (i == parts - 1) if from_right else (i == 0)
        fy0 = int(round(fy0)); r = int(min(14, (y1 - fy0) / 2 - 1))
        corners = (left_end, right_end, right_end, left_end)
        if r >= 7 and (left_end or right_end):
            d.rounded_rectangle([int(px0), fy0, int(px1), int(y1)], radius=r, corners=corners, fill=rgba(color, a))
        elif y1 - 4 > fy0:
            d.rectangle([px0 + (6 if left_end else 0), fy0, px1 - (6 if right_end else 0), y1 - 4], fill=rgba(color, a))
    # re-round corners by redrawing outline
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=rgba(INK, a), width=5)
    if parts > 1:
        for i in range(1, parts):
            x = x0 + i * pw
            L = (y1 - y0) * ease(cut)
            mid = (y0 + y1) / 2
            if L > 1:
                d.line([x, mid - L / 2, x, mid + L / 2], fill=rgba(INK, a), width=4)
    if glow is not None and glow > 0:
        d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], radius=20, outline=rgba(YELLOW, glow * a), width=6)

def caption(d, s, a=1.0, y=640, size=38, color=INK):
    if a <= 0 or not s: return
    f = font(size)
    bb = d.textbbox((0, 0), s, font=f)
    tw = bb[2] - bb[0]
    pad = 30
    yy = y + (1 - ease(a)) * 20
    d.rounded_rectangle([W / 2 - tw / 2 - pad, yy - 38, W / 2 + tw / 2 + pad, yy + 38], radius=38,
                        fill=rgba((255, 255, 255), 0.95 * a), outline=rgba(color, 0.9 * a), width=4)
    text(d, (W / 2, yy), s, size, color, a)

def star(d, cx, cy, r, color, a=1.0, rot=0.0):
    pts = []
    for i in range(10):
        ang = rot + i * math.pi / 5 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=rgba(color, a))

def background(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # soft floating dots
    for i in range(14):
        x = (i * 97 + 40 + 12 * math.sin(t * 0.6 + i)) % W
        y = (i * 53 + 30 + 10 * math.cos(t * 0.5 + i * 1.3)) % 180 + (0 if i % 2 else 520)
        r = 6 + (i % 4) * 3
        col = [ORANGE, TEAL, PURPLE, PINK, YELLOW][i % 5]
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(col, 0.18))
    return img, d

def title_bar(d, s, a=1.0):
    text(d, (W / 2, 62), s, 46, PURPLE, a)

# ---------- scenes ----------
# Each scene: (name, duration, draw(d, t), events [(t, kind)])
scenes = []
def scene(name, dur, events):
    def deco(fn):
        scenes.append((name, dur, fn, events)); return fn
    return deco

SW = 900  # stick width
SH = 110

@scene('s1_title', 7.0, [(0.4, 'whoosh'), (1.4, 'ding'), (2.4, 'whoosh')])
def s1(d, t):
    k = back(seg(t, 0.3, 1.2))
    text(d, (W / 2, 150 - (1 - k) * 60), 'בונים את טיל החץ!', 96, PURPLE, seg(t, 0.3, 0.9), stroke=6)
    text(d, (W / 2, 255), 'משימה 1: גוף הטיל', 56, PINK, seg(t, 1.2, 1.8))
    sl = (1 - ease(seg(t, 2.2, 3.4))) * -1100
    stick(d, W / 2, 400, 560, 80, 1, TEAL, filled=0, slide=sl, flame=seg(t, 2.2, 2.6) * (1 - seg(t, 3.4, 3.9)), t=t)
    for i, (x, y, c) in enumerate([(130, 140, ORANGE), (1150, 150, TEAL), (160, 470, YELLOW), (1120, 480, PINK)]):
        s_ = back(seg(t, 1.4 + i * 0.15, 2.0 + i * 0.15))
        star(d, x, y, 30 * s_, c, 1.0, t * 0.8 + i)
    caption(d, "שלישים ושישיות · כיתה ד'", seg(t, 3.6, 4.2), y=560, color=TEAL)

@scene('s2_thirds', 17.0, [(0.3, 'whoosh'), (3.6, 'cut'), (7.2, 'pop'), (8.0, 'ding'), (11.6, 'pop'), (12.4, 'ding')])
def s2(d, t):
    title_bar(d, 'מחלקים את גוף הטיל לשלושה', seg(t, 0, 0.5))
    sl = (1 - ease(seg(t, 0.2, 1.2))) * 900
    filled = ease(seg(t, 7.0, 7.6)) + ease(seg(t, 11.4, 12.0))
    stick(d, W / 2, 300, SW, SH, 3, ORANGE, filled=filled, cut=seg(t, 3.5, 4.3), slide=sl)
    # label "1" above whole stick before cut
    text(d, (W / 2, 205), 'גוף הטיל = 1 שלם', 52, INK, seg(t, 1.2, 1.7) * (1 - seg(t, 3.2, 3.6)))
    # part labels after cut
    pw = SW / 3
    for i in range(3):
        cx = W / 2 + SH * 0.35 + SW / 2 - pw * (i + 0.5)
        a = seg(t, 4.6 + i * 0.3, 5.0 + i * 0.3)
        text(d, (cx, 445), 'שליש', 38, ORANGE, a)
    # fraction display
    if t < 11.6:
        fraction(d, W / 2, 540, 1, 3, 56, ORANGE, seg(t, 7.8, 8.3))
    else:
        fraction(d, W / 2, 540, 2, 3, 56, ORANGE, 1.0)
    c = None
    if t < 3.3: c = ('זה גוף הטיל. הוא השלם – נקרא לו 1', seg(t, 1.3, 1.8))
    elif t < 6.8: c = ('חילקנו את גוף הטיל ל־3 חלקים שווים באורכם', seg(t, 3.6, 4.1))
    elif t < 11.3: c = ('בנינו חלק אחד: שליש מגוף הטיל', seg(t, 7.0, 7.5))
    else: c = ('בנינו עוד חלק: שני שלישים', seg(t, 11.5, 12.0))
    caption(d, c[0], c[1] * (1 - seg(t, 16.4, 16.9)))

@scene('s3_parts', 13.0, [(0.5, 'ding'), (2.5, 'pop'), (6.5, 'pop')])
def s3(d, t):
    title_bar(d, 'איך קוראים שבר?', seg(t, 0, 0.5))
    stick(d, W / 2, 175, 600, 70, 3, ORANGE, filled=2, a=seg(t, 0, 0.5))
    cx, cy = W / 2, 390
    fraction(d, cx, cy, 2, 3, 120, ORANGE, seg(t, 0.4, 0.9))
    # numerator label (right side, Hebrew)
    a1 = seg(t, 2.4, 2.9)
    d.line([cx + 70, cy - 75, cx + 200, cy - 75], fill=rgba(PINK, a1), width=5)
    text(d, (cx + 215, cy - 95), 'מוֹנֶה', 54, PINK, a1, anchor='lm')
    text(d, (cx + 215, cy - 45), 'כמה חלקים בנינו', 30, INK, a1, 'SemiBold', anchor='lm')
    a2 = seg(t, 6.4, 6.9)
    d.line([cx - 70, cy + 75, cx - 200, cy + 75], fill=rgba(TEAL, a2), width=5)
    text(d, (cx - 215, cy + 55), 'מְכַנֶּה', 54, TEAL, a2, anchor='rm')
    text(d, (cx - 215, cy + 105), 'לכמה חלקים שווים חילקנו', 30, INK, a2, 'SemiBold', anchor='rm')
    if t < 6.2:
        caption(d, 'המספר למעלה – המונה: בנינו 2 חלקים', seg(t, 2.6, 3.1))
    else:
        caption(d, 'המספר למטה – המכנה: חילקנו ל־3', seg(t, 6.5, 7.0) * (1 - seg(t, 12.4, 12.9)))

@scene('s4_sixths', 15.0, [(0.3, 'whoosh'), (2.2, 'cut'), (5.0, 'pop'), (5.6, 'ding')] +
       [(8.4 + i * 0.7, 'pop') for i in range(4)] + [(11.6, 'ding')])
def s4(d, t):
    title_bar(d, 'טיל חדש – שישה חלקים', seg(t, 0, 0.5))
    sl = (1 - ease(seg(t, 0.2, 1.2))) * -900
    filled = ease(seg(t, 4.8, 5.3))
    for i in range(4):
        filled += ease(seg(t, 8.2 + i * 0.7, 8.7 + i * 0.7))
    stick(d, W / 2, 300, SW, SH, 6, TEAL, filled=filled, cut=seg(t, 2.1, 2.9), slide=sl)
    pw = SW / 6
    for i in range(6):
        cx = W / 2 + SH * 0.35 + SW / 2 - pw * (i + 0.5)
        text(d, (cx, 445), 'שישית', 30, TEAL, seg(t, 3.0 + i * 0.15, 3.4 + i * 0.15))
    n = 1 if t < 11.4 else 5
    fraction(d, W / 2, 540, n, 6, 56, TEAL, seg(t, 5.4, 5.9))
    if t < 4.6: c = ('את הטיל הזה חילקנו ל־6 חלקים שווים', seg(t, 2.2, 2.7))
    elif t < 8.0: c = ('כל חלק נקרא שישית', seg(t, 4.8, 5.3))
    else: c = ('בנינו 5 חלקים: חמש שישיות', seg(t, 11.4, 11.9))
    caption(d, c[0], c[1] * (1 - seg(t, 14.4, 14.9)))

@scene('s5_equal', 18.0, [(0.3, 'whoosh'), (2.0, 'pop'), (3.6, 'pop'), (4.2, 'pop'), (5.4, 'tada'),
                          (10.0, 'pop'), (11.0, 'pop'), (11.6, 'pop'), (12.8, 'tada')])
def s5(d, t):
    title_bar(d, 'שברים שווים', seg(t, 0, 0.5))
    a = seg(t, 0.1, 0.8)
    ft = ease(seg(t, 1.8, 2.3)) + ease(seg(t, 9.8, 10.3))
    fs = ease(seg(t, 3.4, 3.9)) + ease(seg(t, 4.0, 4.5)) + ease(seg(t, 10.8, 11.3)) + ease(seg(t, 11.4, 11.9))
    stick(d, W / 2, 180, SW, 76, 3, ORANGE, filled=ft, a=a)
    stick(d, W / 2, 355, SW, 76, 6, TEAL, filled=fs, a=a)
    # guide line showing equal length
    filled_k = 1 if t < 9.8 else 2
    gx = W / 2 + 76 * 0.35 + SW / 2 - SW / 3 * filled_k
    ga = seg(t, 4.8, 5.3) * (1 - seg(t, 9.0, 9.5)) + seg(t, 12.3, 12.8)
    if ga > 0:
        for yy in range(130, 405, 18):
            d.line([gx, yy, gx, yy + 9], fill=rgba(PINK, ga), width=5)
    # equation (LTR math)
    ea = seg(t, 5.3, 5.9) * (1 - seg(t, 9.0, 9.5))
    eb = seg(t, 12.7, 13.3)
    for (n1, n2, ac) in [(1, 2, ea), (2, 4, eb)]:
        if ac <= 0: continue
        sc = back(ac)
        fraction(d, W / 2 - 110, 505, n1, 3, int(56 * sc) + 1, ORANGE, ac)
        text(d, (W / 2, 505), '=', int(70 * sc) + 1, INK, ac)
        fraction(d, W / 2 + 110, 505, n2, 6, int(56 * sc) + 1, TEAL, ac)
    if t < 5.2: c = ('שני טילים באותו אורך: שלישים מול שישיות', seg(t, 0.6, 1.1))
    elif t < 9.6: c = ('שליש אחד שווה בדיוק לשתי שישיות!', seg(t, 5.4, 5.9))
    elif t < 12.6: c = ('ומה עם שני שלישים?', seg(t, 9.8, 10.3))
    else: c = ('שני שלישים = ארבע שישיות', seg(t, 12.8, 13.3))
    caption(d, c[0], c[1] * (1 - seg(t, 17.4, 17.9)))

@scene('s6_mixed', 13.0, [(0.3, 'whoosh'), (1.2, 'pop'), (3.0, 'pop'), (5.0, 'ding')])
def s6(d, t):
    title_bar(d, 'מספר מעורב', seg(t, 0, 0.5))
    a = seg(t, 0.1, 0.7)
    stick(d, W / 2, 180, SW, 76, 1, PURPLE, filled=ease(seg(t, 1.0, 1.5)), a=a)
    stick(d, W / 2, 355, SW, 76, 3, ORANGE, filled=ease(seg(t, 2.8, 3.3)), a=a)
    ma = seg(t, 4.9, 5.5)
    if ma > 0:
        sc = back(ma)
        # LTR: whole number on the left, fraction on the right
        text(d, (W / 2 - 40, 505), '1', int(110 * sc) + 1, PURPLE, ma)
        fraction(d, W / 2 + 40, 505, 1, 3, int(52 * sc) + 1, ORANGE, ma)
    text(d, (W / 2 + 330, 505), 'אחד ושליש', 48, INK, seg(t, 6.0, 6.5))
    if t < 4.6: c = ('טיל שלם אחד, ועוד שליש של טיל שני', seg(t, 1.2, 1.7))
    else: c = ('שלם + שבר = מספר מעורב', seg(t, 6.2, 6.7))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)))

@scene('s7_quiz', 16.0, [(0.3, 'whoosh'), (3.0, 'tick'), (4.0, 'tick'), (5.0, 'tick'), (6.0, 'tick'), (7.0, 'tick'),
                         (8.0, 'tada')] + [(8.6 + i * 0.35, 'pop') for i in range(6)])
def s7(d, t):
    k = back(seg(t, 0.2, 0.9))
    text(d, (W / 2, 90), 'חידה?', int(70 * k) + 1, PINK, seg(t, 0.2, 0.6))
    text(d, (W / 2, 190), 'כמה שישיות יש בגוף טיל שלם?', 54, INK, seg(t, 0.8, 1.4))
    if t < 8.0:
        n = 5 - int(clamp(t - 3.0, 0, 4.99))
        if t >= 3.0:
            ph = (t - 3.0) % 1.0
            r = 70 + 12 * (1 - ease(ph * 3))
            d.ellipse([W / 2 - r, 380 - r, W / 2 + r, 380 + r], fill=rgba(YELLOW, 1), outline=rgba(INK, 1), width=5)
            text(d, (W / 2, 376), str(n), 80, INK)
        caption(d, 'חִשבו… התשובה עוד רגע', seg(t, 1.6, 2.2))
    else:
        filled = 0
        for i in range(6):
            filled += ease(seg(t, 8.4 + i * 0.35, 8.8 + i * 0.35))
        stick(d, W / 2, 350, SW, 96, 6, TEAL, filled=filled, a=seg(t, 8.0, 8.3), glow=seg(t, 10.8, 11.3))
        ea = seg(t, 10.8, 11.4)
        if ea > 0:
            sc = back(ea)
            fraction(d, W / 2 - 70, 525, 6, 6, int(56 * sc) + 1, TEAL, ea)
            text(d, (W / 2 + 10, 525), '=', int(70 * sc) + 1, INK, ea)
            text(d, (W / 2 + 80, 525), '1', int(90 * sc) + 1, PURPLE, ea)
        caption(d, 'נכון! 6 שישיות = טיל שלם', seg(t, 8.1, 8.6) * (1 - seg(t, 15.4, 15.9)), y=640, color=GREEN)

@scene('s8_end', 8.0, [(0.3, 'ding'), (1.6, 'whoosh'), (2.2, 'whoosh'), (4.2, 'tada')])
def s8(d, t):
    text(d, (W / 2, 110), 'גוף הטיל מוכן!', 80, PURPLE, seg(t, 0.2, 0.7), stroke=5)
    # countdown 3-2-1 then launch to the left
    if 0.8 <= t < 1.8:
        text(d, (W / 2, 220), '3… 2… 1…', 60, PINK, seg(t, 0.8, 1.0))
    fly = seg(t, 1.8, 3.6)
    sl = -1500 * fly ** 2
    stick(d, W / 2, 330, 620, 90, 6, TEAL, filled=6, slide=sl, flame=seg(t, 1.5, 1.9), t=t)
    k = back(seg(t, 3.8, 4.6))
    text(d, (W / 2, 330), 'משימה 1 הושלמה!', int(96 * k) + 1, GREEN, seg(t, 3.8, 4.2), stroke=6)
    text(d, (W / 2, 450), 'המשימה הבאה: מנוע הדלק', 46, INK, seg(t, 4.8, 5.4), 'SemiBold')
    for i in range(8):
        ang = i * math.pi / 4 + t * 0.5
        R = 330 * ease(seg(t, 4.0, 5.0))
        star(d, W / 2 + R * math.cos(ang) * 1.4, 330 + R * math.sin(ang) * 0.75, 24,
             [ORANGE, TEAL, PINK, YELLOW][i % 4], seg(t, 4.0, 4.4), t + i)

FADE = 0.4
def frame(fn, t, dur):
    img, d = background(t)
    fn(d, t)
    # fade from / to background at scene edges
    k = min(seg(t, 0, FADE), 1 - seg(t, dur - FADE, dur))
    if k < 1:
        img = Image.blend(Image.new('RGB', (W, H), BG), img, ease(k))
    return img

def render(name, dur, fn, out):
    tmp = out[:-4] + '.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20',
                          '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    for i in range(n):
        p.stdin.write(frame(fn, i / FPS, dur).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
    else:
        sys.exit('ffmpeg failed ' + name)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        # name:time pairs
        for spec in sys.argv[2:]:
            nm, tt = spec.split(':')
            for s in scenes:
                if s[0] == nm:
                    frame(s[2], float(tt), s[1]).save(f'stills2/{nm}_{tt}.png')
    elif mode == 'render':
        only = sys.argv[2:]
        for nm, dur, fn, ev in scenes:
            if only and nm not in only: continue
            render(nm, dur, fn, f'parts2/{nm}.mp4')
            print('done', nm, flush=True)
    elif mode == 'events':
        out, off = [], 0.0
        for nm, dur, fn, ev in scenes:
            out += [(off + t, k) for t, k in ev]; off += dur
        json.dump({'total': off, 'events': out}, open('events.json', 'w'))
        with open('list.txt', 'w') as f:
            for nm, *_ in scenes: f.write(f"file 'parts2/{nm}.mp4'\n")
        print(off)
