from lib import *
import lib

TANKS = [(1, '1'), (10, '10'), (100, '100'), (1000, '1,000'), (10000, '10,000'), (100000, '100,000')]
PLACE = ['מאות\nאלפים', 'עשרות\nאלפים', 'אלפים', 'מאות', 'עשרות', 'אחדות']
PCOL = [PURPLE, PINK, ORANGE, TEAL, GREEN, (224, 168, 0)]

def house(d, digits, t0, t, cy=330, show_counts=False, hi=None):
    """place-value house: 6 columns, left (100,000s) to right (ones), as numbers are written"""
    cw = 170; x0 = W / 2 - 3 * cw
    for i in range(6):
        a = seg(t, t0 + i * 0.15, t0 + i * 0.15 + 0.4)
        cx = x0 + cw * (i + 0.5)
        col = PCOL[i]
        d.rounded_rectangle([cx - cw / 2 + 6, cy - 150, cx + cw / 2 - 6, cy + 110], radius=18,
                            fill=rgba(mix(col, (255, 255, 255), 0.82), a), outline=rgba(col, a), width=4)
        lines = PLACE[i].split('\n')
        for j, ln in enumerate(lines):
            text(d, (cx, cy - 118 + j * 34 + (17 if len(lines) == 1 else 0)), ln, 28, col, a)
    for i, dg in enumerate(digits):
        a = seg(t, t0 + 1.2 + i * 0.5, t0 + 1.5 + i * 0.5)
        if a <= 0: continue
        cx = x0 + cw * (i + 0.5)
        k = back(a)
        hl = hi is not None and i in hi
        text(d, (cx, cy + 20), dg, int(110 * k) + 1, PINK if hl else INK, a)

@scene('m2_s1', 6.5, [(0.4, 'whoosh'), (1.2, 'ding')])
def s1(d, t):
    mission_title(d, t, 2, 'מנוע הדלק', 'המספרים עד מיליון')
    for i, (v, lb) in enumerate(TANKS):
        s_ = 0.45 + i * 0.13
        tank(d, 240 + i * 160, 520, 70 * s_ + 30, 120 * s_ + 20, PCOL[5 - i], None, seg(t, 1.6 + i * 0.12, 2.0 + i * 0.12), fill=ease(seg(t, 2.0, 3.5)))

@scene('m2_s2', 13.0, [(0.3, 'whoosh')] + [(1.0 + i * 0.6, 'pop') for i in range(6)] + [(6.0, 'ding')])
def s2(d, t):
    title_bar(d, 'הדלק מגיע במכלים', seg(t, 0, 0.5))
    # largest on the left -> smallest on the right (like writing a number)
    for i, (v, lb) in enumerate(reversed(TANKS)):
        s_ = 1.0 - i * 0.13
        cx = 170 + i * 188
        tank(d, cx, 470, 120 * s_ + 20, 240 * s_ + 20, PCOL[i], lb, seg(t, 1.0 + (5 - i) * 0.6, 1.3 + (5 - i) * 0.6),
             fill=ease(seg(t, 1.2 + (5 - i) * 0.6, 1.9 + (5 - i) * 0.6)))
    if t < 5.8: c = ('יש מכלים של 1, 10, 100… עד 100,000 ליטר', seg(t, 1.0, 1.5))
    else: c = ('כל מכל גדול פי 10 מהמכל שלידו', seg(t, 6.0, 6.5))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)))

@scene('m2_s3', 15.0, [(0.3, 'whoosh')] + [(1.6 + i * 0.5, 'pop') for i in range(6)] + [(5.4, 'ding'), (9.0, 'ding')])
def s3(d, t):
    title_bar(d, 'בית המספרים', seg(t, 0, 0.5))
    house(d, list('345206'), 0.2, t, hi=[0] if 8.8 < t < 12.5 else None)
    text(d, (W / 2, 520), '345,206', 64, INK, seg(t, 5.2, 5.7))
    if t < 5.2: c = ('כל ספרה נכנסת לבית שלה', seg(t, 1.0, 1.5))
    elif t < 8.8: c = ('המנוע צריך 345,206 ליטר דלק', seg(t, 5.4, 5.9))
    else: c = ('הספרה 3 אומרת: 3 מכלים של 100,000', seg(t, 9.0, 9.5))
    caption(d, c[0], c[1] * (1 - seg(t, 14.4, 14.9)))

@scene('m2_s4', 10.0, [(0.3, 'whoosh'), (3.0, 'ding')])
def s4(d, t):
    title_bar(d, 'ומה עושה האפס?', seg(t, 0, 0.5))
    house(d, list('506080'), -1.5, t + 0.0, hi=[1, 3, 5] if t > 2.8 else None)
    text(d, (W / 2, 520), '506,080', 64, INK, seg(t, 0.3, 0.8))
    caption(d, 'אפס = אין אף מכל מהסוג הזה', seg(t, 3.0, 3.5) * (1 - seg(t, 9.4, 9.9)))

@scene('m2_s5', 13.0, [(0.3, 'whoosh'), (3.2, 'pop'), (5.0, 'pop'), (6.0, 'pop'), (8.0, 'tada')])
def s5(d, t):
    title_bar(d, 'מוסיפים דלק – בעל פה', seg(t, 0, 0.5))
    text(d, (W / 2, 170), '34,345 + 1,200 = ?', 72, INK, seg(t, 0.4, 0.9), ltr=True)
    # tanks being added
    tank(d, 520, 400, 120, 160, ORANGE, '1,000', seg(t, 3.0, 3.4), fill=1)
    tank(d, 700, 400, 80, 110, TEAL, '100', seg(t, 4.8, 5.2), fill=1)
    tank(d, 820, 400, 80, 110, TEAL, '100', seg(t, 5.8, 6.2), fill=1)
    ra = seg(t, 7.8, 8.4)
    if ra > 0:
        sc = back(ra)
        text(d, (W / 2, 520), '34,345 + 1,200 = 35,545', int(64 * sc) + 1, GREEN, ra, ltr=True)
    if t < 2.9: c = ('לא צריך לחשב במאונך!', seg(t, 1.0, 1.5))
    elif t < 7.7: c = ('מוסיפים מכל של 1,000 ועוד 2 מכלים של 100', seg(t, 3.0, 3.5))
    else: c = ('האלפים גדלו מ־4 ל־5, המאות מ־3 ל־5', seg(t, 7.9, 8.4))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)))

@scene('m2_s6', 13.0, [(0.3, 'whoosh'), (3.0, 'tick'), (4.0, 'tick'), (5.0, 'tick'), (6.0, 'tick'), (7.0, 'tick'), (8.0, 'tada')])
def s6(d, t):
    k = back(seg(t, 0.2, 0.9))
    text(d, (W / 2, 90), 'חידה?', int(70 * k) + 1, PINK, seg(t, 0.2, 0.6))
    text(d, (W / 2, 190), 'מה הערך של הספרה 7 במספר 47,215?', 52, INK, seg(t, 0.8, 1.4))
    if t < 8.0:
        if t >= 3.0:
            n = 5 - int(clamp(t - 3.0, 0, 4.99))
            ph = (t - 3.0) % 1.0
            r = 70 + 12 * (1 - ease(ph * 3))
            d.ellipse([W / 2 - r, 380 - r, W / 2 + r, 380 + r], fill=rgba(YELLOW, 1), outline=rgba(INK, 1), width=5)
            text(d, (W / 2, 376), str(n), 80, INK)
        caption(d, 'רמז: באיזה בית היא גרה?', seg(t, 1.6, 2.2))
    else:
        ea = seg(t, 8.0, 8.6)
        text(d, (W / 2, 360), '7,000', int(130 * back(ea)) + 1, GREEN, ea)
        caption(d, 'נכון! הספרה 7 בבית האלפים = 7,000', seg(t, 8.3, 8.8) * (1 - seg(t, 12.4, 12.9)), color=GREEN)

@scene('m2_s7', 6.5, [(0.3, 'ding'), (1.2, 'whoosh'), (3.0, 'tada')])
def s7(d, t):
    text(d, (W / 2, 120), 'מנוע הדלק מלא!', 80, PURPLE, seg(t, 0.2, 0.7), stroke=5)
    stick(d, W / 2, 330, 620, 90, 6, TEAL, filled=6, flame=seg(t, 1.0, 1.6), t=t)
    k = back(seg(t, 2.8, 3.6))
    text(d, (W / 2, 500), 'משימה 2 הושלמה!', int(84 * k) + 1, GREEN, seg(t, 2.8, 3.2), stroke=6)

if __name__ == '__main__':
    lib.main('out_m2')
