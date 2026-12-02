from lib import *
import lib

BLUE = (58, 111, 196)
PAT = [BLUE, BLUE, ORANGE]  # beads 3, 6, 9... are orange

def bead(d, cx, cy, r, color, num, a=1.0, glow=0.0):
    if a <= 0: return
    if glow > 0:
        d.ellipse([cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 12], fill=rgba(YELLOW, 0.45 * glow * a))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(color, a), outline=rgba(INK, a), width=4)
    d.ellipse([cx - r * 0.45, cy - r * 0.6, cx - r * 0.05, cy - r * 0.25], fill=rgba((255, 255, 255), 0.45 * a))
    if num is not None:
        text(d, (cx, cy + r + 24), str(num), 26, INK, a)

def strip(d, t, t0, n=12, y=260, hi_orange=False):
    # bead 1 on the right (Hebrew reading order)
    for i in range(n):
        cx = W / 2 + (n - 1) * 46 - i * 92
        col = PAT[i % 3]
        g = 1.0 if (hi_orange and col == ORANGE) else 0.0
        bead(d, cx, y, 30, col, i + 1, seg(t, t0 + i * 0.12, t0 + i * 0.12 + 0.3), g)

@scene('m4_s1', 6.5, [(0.4, 'whoosh'), (1.2, 'ding')])
def s1(d, t):
    mission_title(d, t, 4, 'מערכת הניווט', 'מושית הבלשית – חוקיות')
    for i in range(6):
        bead(d, W / 2 + 250 - i * 100, 430, 28, PAT[i % 3], None, seg(t, 1.6 + i * 0.12, 2.0 + i * 0.12))

@scene('m4_s2', 14.0, [(0.3, 'whoosh')] + [(1.0 + i * 0.36, 'pop') for i in range(0, 12, 3)] + [(6.0, 'ding'), (9.5, 'ding')])
def s2(d, t):
    title_bar(d, 'נורות הניווט נדלקות בדגם', seg(t, 0, 0.5))
    strip(d, t, 1.0, hi_orange=t > 9.3)
    if t > 6.0:
        a = seg(t, 6.0, 6.5)
        for k in range(3):
            cx = W / 2 + 90 - k * 90
            bead(d, cx, 440, 26, PAT[k], None, a)
        d.rounded_rectangle([W / 2 - 160, 395, W / 2 + 160, 485], radius=24, outline=rgba(PINK, a), width=4)
    if t < 5.8: c = ('כחול, כחול, כתום… ושוב מההתחלה', seg(t, 1.2, 1.7))
    elif t < 9.3: c = ('הדגם החוזר: 3 נורות', seg(t, 6.2, 6.7))
    else: c = ('הנורות הכתומות: 3, 6, 9, 12 – כפולות של 3!', seg(t, 9.5, 10.0))
    caption(d, c[0], c[1] * (1 - seg(t, 13.4, 13.9)))

@scene('m4_s3', 13.0, [(0.3, 'whoosh'), (4.0, 'tada'), (8.5, 'tada')])
def s3(d, t):
    title_bar(d, 'הבלשית מושית חוקרת', seg(t, 0, 0.5))
    text(d, (W / 2, 160), 'איזה צבע תהיה נורה 30?', 56, INK, seg(t, 0.4, 0.9))
    a1 = seg(t, 3.8, 4.3)
    bead(d, W / 2 + 160, 330, 50, ORANGE, None, a1, glow=a1)
    text(d, (W / 2 + 160, 330), '30', 34, (255, 255, 255), a1)
    text(d, (W / 2 - 120, 300), '30 = 3 × 10', 46, INK, a1, ltr=True)
    text(d, (W / 2 - 120, 360), 'כפולה של 3 – כתומה!', 36, ORANGE, a1)
    a2 = seg(t, 7.3, 7.8)
    text(d, (W / 2, 460), 'ונורה 31?', 46, INK, a2)
    a3 = seg(t, 8.3, 8.8)
    bead(d, W / 2 - 150, 460, 34, BLUE, None, a3)
    if t < 3.7: c = ('לא צריך לספור עד 30!', seg(t, 1.2, 1.7))
    elif t < 8.2: c = ('30 היא כפולה של 3, כמו 3, 6, 9…', seg(t, 4.0, 4.5))
    else: c = ('אחרי כתום – הדגם מתחיל מחדש: כחולה', seg(t, 8.5, 9.0))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)))

@scene('m4_s4', 14.0, [(0.3, 'whoosh'), (5.0, 'ding'), (9.0, 'tada')])
def s4(d, t):
    title_bar(d, 'מושבים בתא הצוות', seg(t, 0, 0.5))
    # rows of 3, numbers increase to the right; right column is by the window
    x0 = W / 2 - 150
    for r in range(5):
        for c_ in range(3):
            num = r * 3 + c_ + 1
            cx = x0 + c_ * 150
            cy = 150 + r * 82
            a = seg(t, 0.6 + num * 0.12, 1.0 + num * 0.12)
            win = c_ == 2
            hl = win and t > 4.8
            d.rounded_rectangle([cx - 52, cy - 32, cx + 52, cy + 32], radius=14,
                                fill=rgba(YELLOW if hl else (255, 255, 255), a), outline=rgba(TEAL, a), width=4)
            text(d, (cx, cy), str(num), 34, INK, a)
    wa = seg(t, 2.5, 3.0)
    d.rounded_rectangle([x0 + 2 * 150 + 75, 110, x0 + 2 * 150 + 95, 480], radius=10, fill=rgba((143, 211, 244), wa))
    text(d, (x0 + 2 * 150 + 200, 300), 'חלון', 36, TEAL, wa)
    text(d, (x0 - 170, 300), 'מעבר', 36, INK, wa)
    if t < 4.8: c = ('בכל שורה 3 מושבים', seg(t, 1.0, 1.5))
    elif t < 8.8: c = ('ליד החלון: 3, 6, 9, 12, 15 – כפולות של 3', seg(t, 5.0, 5.5))
    else: c = ('אז מושב 60? כפולה של 3 – ליד החלון!', seg(t, 9.0, 9.5))
    caption(d, c[0], c[1] * (1 - seg(t, 13.4, 13.9)))

@scene('m4_s5', 13.0, [(0.3, 'whoosh'), (3.0, 'tick'), (4.0, 'tick'), (5.0, 'tick'), (6.0, 'tick'), (7.0, 'tick'), (8.0, 'tada')])
def s5(d, t):
    k = back(seg(t, 0.2, 0.9))
    text(d, (W / 2, 80), 'חידה?', int(70 * k) + 1, PINK, seg(t, 0.2, 0.6))
    pat4 = [PINK, YELLOW, GREEN, BLUE]
    for i in range(8):
        bead(d, W / 2 + 7 * 46 - i * 92, 200, 28, pat4[i % 4], i + 1, seg(t, 0.6 + i * 0.1, 0.9 + i * 0.1))
    text(d, (W / 2, 310), 'איזה צבע תהיה נורה 40?', 50, INK, seg(t, 1.0, 1.5))
    if t < 8.0:
        if t >= 3.0:
            n = 5 - int(clamp(t - 3.0, 0, 4.99))
            ph = (t - 3.0) % 1.0
            r = 54 + 10 * (1 - ease(ph * 3))
            d.ellipse([W / 2 - r, 450 - r, W / 2 + r, 450 + r], fill=rgba(YELLOW, 1), outline=rgba(INK, 1), width=5)
            text(d, (W / 2, 446), str(n), 64, INK)
        caption(d, 'רמז: איזו נורה היא כפולה של 4?', seg(t, 1.6, 2.2))
    else:
        ea = seg(t, 8.0, 8.6)
        bead(d, W / 2, 450, 50 * back(ea) + 1, BLUE, None, ea, glow=ea)
        caption(d, 'כחולה! 40 היא כפולה של 4, כמו 4 ו־8', seg(t, 8.3, 8.8) * (1 - seg(t, 12.4, 12.9)), color=GREEN)

@scene('m4_s6', 6.5, [(0.3, 'ding'), (3.0, 'tada')])
def s6(d, t):
    text(d, (W / 2, 120), 'מערכת הניווט מוכנה!', 80, PURPLE, seg(t, 0.2, 0.7), stroke=5)
    strip(d, t, 0.6, n=9, y=300, hi_orange=t > 2.0)
    k = back(seg(t, 2.8, 3.6))
    text(d, (W / 2, 500), 'משימה 4 הושלמה!', int(84 * k) + 1, GREEN, seg(t, 2.8, 3.2), stroke=6)

if __name__ == '__main__':
    lib.main('out_m4')
