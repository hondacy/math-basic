"""Shared look for part 2 ("מנווטים למטרה!"): deep space, star streaks (forward flight),
a light 'navigation screen' panel for content, moving targets and interception bursts."""
from lib import *
import lib

SPACE = (10, 14, 40)
LIGHT = (200, 225, 255)
lib.BG = SPACE

def space_bg(t):
    img = Image.new('RGB', (W, H), SPACE)
    d = ImageDraw.Draw(img, 'RGBA')
    # glow of the Earth's atmosphere far behind (bottom-right)
    for i in range(8):
        r = 900 + i * 18
        d.ellipse([W - 200 - r, H + 520 - r, W - 200 + r, H + 520 + r], outline=rgba((90, 170, 255), 0.05), width=18)
    # star streaks moving right -> left (we fly to the left)
    for i in range(70):
        sp = 120 + (i * 37) % 260
        x = (W + 60 - ((i * 173 + t * sp) % (W + 120)))
        y = (i * 97) % H
        L = 4 + sp * 0.06
        a = 0.35 + 0.6 * ((i * 13) % 7) / 7
        d.line([x, y, x + L, y], fill=rgba((255, 255, 255), a), width=2)
    return img, d
lib.background = space_bg

def panel(d, a=1.0, y0=110, y1=585):
    if a <= 0: return
    d.rounded_rectangle([50, y0, W - 50, y1], radius=32, fill=rgba((255, 252, 245), 0.95 * a), outline=rgba((120, 210, 255), a), width=5)

def title_bar2(d, s, a=1.0):
    text(d, (W / 2, 60), s, 46, LIGHT, a)

def target(d, cx, cy, r, a=1.0, t=0.0):
    if a <= 0: return
    for i in range(8):
        ang = i * math.pi / 4 + t * 0.8
        d.line([cx + r * 0.9 * math.cos(ang), cy + r * 0.9 * math.sin(ang), cx + r * 1.3 * math.cos(ang), cy + r * 1.3 * math.sin(ang)], fill=rgba((255, 120, 120), a), width=5)
    for k, col in enumerate([(240, 60, 80), (255, 255, 255), (240, 60, 80), (255, 255, 255)]):
        rr = r * (1 - k * 0.24)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(col, a))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba((45, 52, 84), a), width=4)

def title_scene(name, n, mission, sub):
    @scene(name, 6.5, [(0.4, 'whoosh'), (1.2, 'ding')])
    def s(d, t):
        k = back(seg(t, 0.3, 1.2))
        text(d, (W / 2, 130 - (1 - k) * 60), 'מנווטים למטרה!', 92, (255, 226, 138), seg(t, 0.3, 0.9), stroke=6, stroke_color=SPACE)
        text(d, (W / 2, 235), f'מטרה {n}: {mission}', 56, LIGHT, seg(t, 1.1, 1.7))
        stick(d, W / 2 + 200, 420, 360, 64, 1, ORANGE, filled=1, flame=1.0, t=t, a=seg(t, 1.6, 2.2))
        target(d, 200 + 30 * math.sin(t * 1.4), 410 + 40 * math.sin(t * 0.9), 46, seg(t, 2.0, 2.6), t)
        caption(d, sub, seg(t, 2.6, 3.2), y=600, color=TEAL)
    return s

def end_scene(name, n, final=False):
    dur = 11.0 if final else 7.0
    @scene(name, dur, [(0.3, 'whoosh'), (1.6, 'tada'), (1.9, 'tada')] + ([(6.0, 'tada')] if final else []))
    def s(d, t):
        fly = seg(t, 0.2, 1.6)
        tx, ty = 300 + 20 * math.sin(t), 300
        rx = W + 200 - (W + 200 - tx - 80) * ease(fly)
        if t < 1.6:
            target(d, tx, ty, 50, 1.0, t)
            stick(d, rx + 180, ty, 300, 56, 1, ORANGE, filled=1, flame=1.0, t=t)
        burst(d, tx, ty, seg(t, 1.5, 2.5), t)
        k = back(seg(t, 2.4, 3.2))
        text(d, (W / 2 + 180, 470), f'מטרה {n} יורטה!', int(84 * k) + 1, (255, 226, 138), seg(t, 2.4, 2.8), stroke=6, stroke_color=SPACE)
        if final:
            k2 = back(seg(t, 5.8, 6.6))
            text(d, (W / 2, 140), 'כל המטרות יורטו!', int(80 * k2) + 1, (255, 255, 255), seg(t, 5.8, 6.2), stroke=6, stroke_color=SPACE)
            text(d, (W / 2 + 180, 570), 'מנווטים מעולים – כל הכבוד!', 44, LIGHT, seg(t, 7.0, 7.6))
    return s

def countdown_quiz(name, question, hint, answer_fn, answer_caption):
    @scene(name, 13.0, [(0.3, 'whoosh'), (3.0, 'tick'), (4.0, 'tick'), (5.0, 'tick'), (6.0, 'tick'), (7.0, 'tick'), (8.0, 'tada')])
    def s(d, t):
        panel(d, seg(t, 0, 0.4))
        k = back(seg(t, 0.2, 0.9))
        text(d, (W / 2, 175), 'חידה?', int(64 * k) + 1, PINK, seg(t, 0.2, 0.6))
        question(d, t)
        if t < 8.0:
            if t >= 3.0:
                n = 5 - int(clamp(t - 3.0, 0, 4.99))
                ph = (t - 3.0) % 1.0
                r = 46 + 8 * (1 - ease(ph * 3))
                d.ellipse([W / 2 - r, 470 - r, W / 2 + r, 470 + r], fill=rgba(YELLOW, 1), outline=rgba(INK, 1), width=5)
                text(d, (W / 2, 466), str(n), 56, INK)
            caption(d, hint, seg(t, 1.6, 2.2))
        else:
            answer_fn(d, t, seg(t, 8.0, 8.6))
            caption(d, answer_caption, seg(t, 8.3, 8.8) * (1 - seg(t, 12.4, 12.9)), color=GREEN)
    return s
