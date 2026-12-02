from lib import *
import lib

ROWS = [
    (list('אבגדהוזחטי'), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], ORANGE, 'אחדות: 1 עד 10'),
    (list('כלמנסעפצ'), [20, 30, 40, 50, 60, 70, 80, 90], TEAL, 'עשרות: 20 עד 90'),
    (list('קרשת'), [100, 200, 300, 400], PURPLE, 'מאות: 100 עד 400'),
]

def tile(d, cx, cy, letter, val, color, a=1.0, size=1.0, hl=False):
    if a <= 0: return
    w, h = 92 * size, 104 * size
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=16 * size,
                        fill=rgba(YELLOW if hl else (255, 255, 255), a), outline=rgba(color, a), width=int(5 * size))
    text(d, (cx, cy - 14 * size), letter, int(50 * size), color, a)
    if val is not None:
        text(d, (cx, cy + 32 * size), str(val), int(26 * size), INK, a)

@scene('m3_s1', 6.5, [(0.4, 'whoosh'), (1.2, 'ding')])
def s1(d, t):
    mission_title(d, t, 3, 'קוד השיגור', 'גימטרייה')
    for i, ch in enumerate('קוד'):
        tile(d, W / 2 + 130 - i * 130, 430, ch, None, PINK, seg(t, 1.8 + i * 0.2, 2.2 + i * 0.2), 1.1)

@scene('m3_s2', 15.0, [(0.3, 'whoosh')] + [(1.0 + i * 0.12, 'pop') for i in range(0, 10, 3)] + [(5.6, 'ding'), (10.2, 'ding')])
def s2(d, t):
    title_bar(d, 'לכל אות יש ערך', seg(t, 0, 0.5))
    starts = [1.0, 5.6, 10.2]
    for r, (letters, vals, col, lab) in enumerate(ROWS):
        n = len(letters)
        for i in range(n):
            cx = W / 2 + (n - 1) * 56 - i * 112
            tile(d, cx, 175 + r * 140, letters[i], vals[i], col, seg(t, starts[r] + i * 0.12, starts[r] + i * 0.12 + 0.3), 0.98)
    if t < 5.4: c = ('עשר האותיות הראשונות: 1 עד 10', seg(t, 1.2, 1.7))
    elif t < 10.0: c = ('אחריהן – עשרות: 20 עד 90', seg(t, 5.7, 6.2))
    else: c = ('ובסוף – מאות: 100 עד 400', seg(t, 10.3, 10.8))
    caption(d, c[0], c[1] * (1 - seg(t, 14.4, 14.9)))

@scene('m3_s3', 13.0, [(0.3, 'whoosh'), (2.0, 'pop'), (3.0, 'pop'), (4.0, 'pop'), (6.0, 'tada')])
def s3(d, t):
    title_bar(d, 'מחברים אותיות', seg(t, 0, 0.5))
    text(d, (W / 2, 160), 'הקוד: 245', 64, INK, seg(t, 0.4, 0.9))
    parts = [('ר', 200, PURPLE), ('מ', 40, TEAL), ('ה', 5, ORANGE)]
    for i, (ch, v, col) in enumerate(parts):
        a = seg(t, 1.8 + i, 2.3 + i)
        tile(d, W / 2 + 160 - i * 160, 330, ch, v, col, a, 1.25)
        if i < 2:
            text(d, (W / 2 + 80 - i * 160, 330), '+', 54, INK, seg(t, 2.6 + i, 3.0 + i))
    ra = seg(t, 5.8, 6.4)
    text(d, (W / 2, 490), '200 + 40 + 5 = 245', int(56 * back(ra)) + 1, GREEN, ra, ltr=True)
    if t < 5.6: c = ('מתחילים מהאות הגדולה ביותר', seg(t, 1.6, 2.1))
    else: c = ('כותבים מהגדול לקטן: רמה = 245', seg(t, 6.0, 6.5))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)))

@scene('m3_s4', 10.0, [(0.3, 'whoosh'), (1.5, 'pop'), (4.5, 'pop'), (6.5, 'ding')])
def s4(d, t):
    title_bar(d, 'שני מספרים מיוחדים', seg(t, 0, 0.5))
    for row, (num, a1, a2, v1, v2) in enumerate([(15, 'ט', 'ו', 9, 6), (16, 'ט', 'ז', 9, 7)]):
        y = 230 + row * 190
        a = seg(t, 1.3 + row * 3, 1.8 + row * 3)
        text(d, (W / 2 + 300, y), f'= {num}', 70, INK, a, ltr=True)
        tile(d, W / 2 + 120, y, a1, v1, PINK, a, 1.1)
        tile(d, W / 2 - 10, y, a2, v2, PINK, a, 1.1)
        text(d, (W / 2 - 250, y), f'({v1} + {v2})', 44, INK, a, 'SemiBold', ltr=True)
    caption(d, '15 כותבים טו, ו־16 כותבים טז', seg(t, 6.4, 6.9) * (1 - seg(t, 9.4, 9.9)))

@scene('m3_s5', 13.0, [(0.3, 'whoosh'), (2.0, 'pop'), (3.0, 'pop'), (4.0, 'pop'), (6.0, 'tada')])
def s5(d, t):
    title_bar(d, 'ערך של מילה', seg(t, 0, 0.5))
    text(d, (W / 2, 160), 'מה הערך של המילה "שנה"?', 56, INK, seg(t, 0.4, 0.9))
    parts = [('ש', 300, PURPLE), ('נ', 50, TEAL), ('ה', 5, ORANGE)]
    for i, (ch, v, col) in enumerate(parts):
        tile(d, W / 2 + 160 - i * 160, 330, ch, v, col, seg(t, 1.8 + i, 2.3 + i), 1.25)
    ra = seg(t, 5.8, 6.4)
    text(d, (W / 2, 490), '300 + 50 + 5 = 355', int(60 * back(ra)) + 1, GREEN, ra, ltr=True)
    if t < 5.6: c = ('מחברים את הערכים של כל האותיות', seg(t, 1.6, 2.1))
    else: c = ('355 – בערך מספר הימים בשנה העברית!', seg(t, 6.2, 6.7))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)))

@scene('m3_s6', 13.0, [(0.3, 'whoosh'), (3.0, 'tick'), (4.0, 'tick'), (5.0, 'tick'), (6.0, 'tick'), (7.0, 'tick'), (8.0, 'tada')])
def s6(d, t):
    k = back(seg(t, 0.2, 0.9))
    text(d, (W / 2, 90), 'פענחו את הקוד!', int(70 * k) + 1, PINK, seg(t, 0.2, 0.6))
    tile(d, W / 2 + 70, 230, 'מ', None, TEAL, seg(t, 0.8, 1.2), 1.3)
    tile(d, W / 2 - 70, 230, 'ח', None, ORANGE, seg(t, 0.9, 1.3), 1.3)
    if t < 8.0:
        if t >= 3.0:
            n = 5 - int(clamp(t - 3.0, 0, 4.99))
            ph = (t - 3.0) % 1.0
            r = 60 + 10 * (1 - ease(ph * 3))
            d.ellipse([W / 2 - r, 430 - r, W / 2 + r, 430 + r], fill=rgba(YELLOW, 1), outline=rgba(INK, 1), width=5)
            text(d, (W / 2, 426), str(n), 70, INK)
        caption(d, 'כמה שווה הקוד מח?', seg(t, 1.6, 2.2))
    else:
        ea = seg(t, 8.0, 8.6)
        text(d, (W / 2, 430), '40 + 8 = 48', int(90 * back(ea)) + 1, GREEN, ea, ltr=True)
        caption(d, 'נכון! מ = 40, ח = 8, ביחד 48', seg(t, 8.3, 8.8) * (1 - seg(t, 12.4, 12.9)), color=GREEN)

@scene('m3_s7', 6.5, [(0.3, 'ding'), (1.2, 'whoosh'), (3.0, 'tada')])
def s7(d, t):
    text(d, (W / 2, 120), 'קוד השיגור פוענח!', 80, PURPLE, seg(t, 0.2, 0.7), stroke=5)
    for i, ch in enumerate('אבגד'):
        tile(d, W / 2 + 195 - i * 130, 320, ch, i + 1, [ORANGE, TEAL, PURPLE, PINK][i], seg(t, 0.8 + i * 0.15, 1.2 + i * 0.15), 1.0, hl=t > 2.0)
    k = back(seg(t, 2.8, 3.6))
    text(d, (W / 2, 500), 'משימה 3 הושלמה!', int(84 * k) + 1, GREEN, seg(t, 2.8, 3.2), stroke=6)

if __name__ == '__main__':
    lib.main('out_m3')
