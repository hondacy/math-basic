from lib import *
import lib

def part(d, cx, cy, num, a=1.0, color=TEAL, hl=False, bad=False):
    """a hexagon 'bolt' part with a number"""
    if a <= 0: return
    r = 54
    pts = [(cx + r * math.cos(math.pi / 6 + i * math.pi / 3), cy + r * math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)]
    fill = (231, 247, 238) if hl else (253, 232, 238) if bad else (255, 255, 255)
    d.polygon(pts, fill=rgba(fill, a))
    d.line(pts + [pts[0]], fill=rgba(GREEN if hl else PINK if bad else color, a), width=5, joint='curve')
    text(d, (cx, cy), str(num), 36, INK, a)

def box(d, x0, y0, x1, y1, label, a=1.0, color=PURPLE):
    if a <= 0: return
    d.rounded_rectangle([x0, y0, x1, y1], radius=30, fill=rgba(mix(color, (255, 255, 255), 0.88), a), outline=rgba(color, a), width=5)
    text(d, ((x0 + x1) / 2, y0 + 34), label, 32, color, a)

@scene('m5_s1', 6.5, [(0.4, 'whoosh'), (1.2, 'ding')])
def s1(d, t):
    mission_title(d, t, 5, 'בדיקה לפני שיגור', 'יוצא מן הכלל – קבוצות')
    for i, n in enumerate([14, 27, 30, 41]):
        part(d, W / 2 + 270 - i * 180, 440, n, seg(t, 1.6 + i * 0.15, 2.0 + i * 0.15))

NUMS = [14, 27, 30, 41, 58, 63]

@scene('m5_s2', 14.0, [(0.3, 'whoosh'), (4.0, 'pop'), (5.0, 'pop'), (6.0, 'pop'), (8.0, 'ding')])
def s2(d, t):
    title_bar(d, 'קבוצה = כל מה שעומד בתנאי', seg(t, 0, 0.5))
    box(d, 330, 330, 950, 560, 'מספרים זוגיים', seg(t, 1.5, 2.0))
    evens = [n for n in NUMS if n % 2 == 0]
    for i, n in enumerate(NUMS):
        sx, sy = W / 2 + 450 - i * 180, 190
        if n % 2 == 0:
            j = evens.index(n)
            k = ease(seg(t, 3.6 + j, 4.3 + j))
            tx, ty = W / 2 + 180 - j * 180, 460
            part(d, sx + (tx - sx) * k, sy + (ty - sy) * k, n, seg(t, 0.4, 0.9), hl=k >= 1)
        else:
            part(d, sx, sy, n, seg(t, 0.4, 0.9))
    if t < 3.4: c = ('במחסן יש חלקים. התנאי: מספר זוגי', seg(t, 1.2, 1.7))
    elif t < 7.8: c = ('רק החלקים שעומדים בתנאי נכנסים לקבוצה', seg(t, 3.6, 4.1))
    else: c = ('14, 30, 58 – בקבוצה. 27, 41, 63 – בחוץ', seg(t, 8.0, 8.5))
    caption(d, c[0], c[1] * (1 - seg(t, 13.4, 13.9)), y=655)

@scene('m5_s3', 13.0, [(0.3, 'whoosh'), (3.0, 'pop'), (4.0, 'pop'), (6.0, 'tick'), (8.0, 'ding')])
def s3(d, t):
    title_bar(d, 'שני תנאים ביחד', seg(t, 0, 0.5))
    box(d, 300, 300, 980, 560, 'זוגיים וגם קטנים מ־50', seg(t, 0.8, 1.3), color=TEAL)
    k1 = ease(seg(t, 2.8, 3.4)); k2 = ease(seg(t, 3.8, 4.4))
    part(d, 900 + (760 - 900) * k1, 180 + (460 - 180) * k1, 14, seg(t, 0.4, 0.8), hl=k1 >= 1)
    part(d, 640 + (560 - 640) * k2, 180 + (460 - 180) * k2, 30, seg(t, 0.4, 0.8), hl=k2 >= 1)
    # 58 tries and bounces out
    bk = seg(t, 5.6, 7.0)
    yy = 180 + 230 * math.sin(math.pi * bk) * (1 if bk < 1 else 0)
    shake = 10 * math.sin(t * 40) if 6.0 < t < 6.6 else 0
    part(d, 380 + shake, yy, 58, seg(t, 0.4, 0.8), bad=t > 6.0)
    if t < 5.4: c = ('צריך לעמוד בשני התנאים!', seg(t, 1.2, 1.7))
    else: c = ('58 זוגי – אבל לא קטן מ־50. נשאר בחוץ', seg(t, 6.2, 6.7))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)), y=655)

@scene('m5_s4', 12.0, [(0.3, 'whoosh'), (4.0, 'tada')])
def s4(d, t):
    title_bar(d, 'מי יוצא דופן?', seg(t, 0, 0.5))
    for i, n in enumerate([20, 40, 60, 75]):
        odd = n == 75
        part(d, W / 2 + 270 - i * 180, 280, n, seg(t, 0.5 + i * 0.2, 0.9 + i * 0.2), bad=odd and t > 3.8)
    if t > 3.8:
        a = seg(t, 3.8, 4.3)
        cx = W / 2 + 270 - 3 * 180
        d.ellipse([cx - 78, 280 - 78, cx + 78, 280 + 78], outline=rgba(PINK, a), width=6)
    if t < 3.6: c = ('3 חלקים דומים, ואחד שונה', seg(t, 1.0, 1.5))
    elif t < 7.6: c = ('75 יוצא דופן – כל השאר עשרות שלמות', seg(t, 4.0, 4.5))
    else: c = ('לפעמים יש יותר מתשובה אחת – העיקר להסביר למה', seg(t, 7.8, 8.3))
    caption(d, c[0], c[1] * (1 - seg(t, 11.4, 11.9)), y=470)

@scene('m5_s5', 13.0, [(0.3, 'whoosh'), (3.0, 'tick'), (4.0, 'tick'), (5.0, 'tick'), (6.0, 'tick'), (7.0, 'tick'), (8.0, 'tada')])
def s5(d, t):
    k = back(seg(t, 0.2, 0.9))
    text(d, (W / 2, 80), 'חידה?', int(70 * k) + 1, PINK, seg(t, 0.2, 0.6))
    text(d, (W / 2, 170), 'איזה חלק יוצא דופן?', 52, INK, seg(t, 0.8, 1.3))
    for i, n in enumerate([12, 18, 24, 31]):
        part(d, W / 2 + 270 - i * 180, 310, n, seg(t, 1.0 + i * 0.15, 1.4 + i * 0.15), bad=(n == 31 and t > 8.0), hl=(n != 31 and t > 8.0))
    if t < 8.0:
        if t >= 3.0:
            n = 5 - int(clamp(t - 3.0, 0, 4.99))
            ph = (t - 3.0) % 1.0
            r = 50 + 8 * (1 - ease(ph * 3))
            d.ellipse([W / 2 - r, 490 - r, W / 2 + r, 490 + r], fill=rgba(YELLOW, 1), outline=rgba(INK, 1), width=5)
            text(d, (W / 2, 486), str(n), 60, INK)
    else:
        caption(d, '31 – הוא היחיד שהוא מספר אי־זוגי!', seg(t, 8.2, 8.7) * (1 - seg(t, 12.4, 12.9)), y=500, color=GREEN)

@scene('m5_s6', 13.0, [(0.3, 'ding'), (2.0, 'tick'), (3.0, 'tick'), (4.0, 'tick'), (5.0, 'whoosh'), (5.4, 'whoosh'), (7.2, 'tada'), (7.6, 'tada')])
def s6(d, t):
    # grand finale: launch and interception in space
    sky = seg(t, 4.8, 7.0)
    if sky > 0:
        d.rectangle([0, 0, W, H], fill=rgba((14, 22, 70), sky))
        for i in range(60):
            x = (i * 211) % W; y = (i * 137) % H
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=rgba((255, 255, 255), sky * (0.4 + 0.6 * ((i * 7) % 5) / 5)))
    text(d, (W / 2, 90), 'הטיל מוכן לשיגור!', 70, PURPLE, seg(t, 0.2, 0.7) * (1 - seg(t, 4.6, 5.0)), stroke=5)
    if 1.8 <= t < 4.8:
        n = 3 - int(clamp(t - 1.8, 0, 2.99))
        text(d, (W / 2, 200), str(n), 120, PINK, 1.0, stroke=6)
    fly = seg(t, 4.8, 7.2)
    sl = -1700 * fly ** 2
    stick(d, W / 2 + 120, 400, 520, 80, 1, ORANGE, filled=1, slide=sl, flame=seg(t, 4.4, 4.8), t=t)
    bk = seg(t, 7.0, 8.0)
    burst(d, 330, 260, bk, t)
    k = back(seg(t, 8.0, 8.8))
    text(d, (W / 2 + 160, 470), 'יירוט מושלם!', int(90 * k) + 1, (255, 226, 138), seg(t, 8.0, 8.4), stroke=6, stroke_color=(14, 22, 70))
    text(d, (W / 2 + 160, 570), 'השלמתם את כל המשימות!', 46, (255, 255, 255), seg(t, 9.0, 9.6))

if __name__ == '__main__':
    lib.main('out_m5')
