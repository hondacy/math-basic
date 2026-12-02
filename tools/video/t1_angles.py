from p2common import *

def angle(d, cx, cy, deg, rot, L, color, a=1.0, mark=True):
    if a <= 0: return
    p1 = (cx + L * math.cos(math.radians(rot)), cy - L * math.sin(math.radians(rot)))
    p2 = (cx + L * math.cos(math.radians(rot + deg)), cy - L * math.sin(math.radians(rot + deg)))
    d.line([p1, (cx, cy), p2], fill=rgba(INK, a), width=7, joint='curve')
    if mark:
        if deg == 90:
            s = 26
            q1 = (cx + s * math.cos(math.radians(rot)), cy - s * math.sin(math.radians(rot)))
            q3 = (cx + s * math.cos(math.radians(rot + 90)), cy - s * math.sin(math.radians(rot + 90)))
            q2 = (q1[0] + q3[0] - cx, q1[1] + q3[1] - cy)
            d.line([q1, q2, q3], fill=rgba(color, a), width=5)
        else:
            r = 40
            d.arc([cx - r, cy - r, cx + r, cy + r], start=-(rot + deg), end=-rot, fill=rgba(color, a), width=6)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=rgba(color, a))

def clock(d, cx, cy, R, hh, mm, a=1.0, hl=None):
    if a <= 0: return
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=rgba((255, 255, 255), a), outline=rgba(INK, a), width=7)
    for i in range(12):
        ang = math.radians(90 - i * 30)
        text(d, (cx + R * 0.8 * math.cos(ang), cy - R * 0.8 * math.sin(ang)), str(12 if i == 0 else i), int(R * 0.16), INK, a)
    ma = math.radians(90 - mm * 6); ha = math.radians(90 - (hh % 12 + mm / 60) * 30)
    if hl:
        r = R * 0.3
        a1, a2 = sorted([math.degrees(ma), math.degrees(ha)])
        d.pieslice([cx - r, cy - r, cx + r, cy + r], start=-a2, end=-a1, fill=rgba(hl, 0.55 * a))
    d.line([cx, cy, cx + R * 0.72 * math.cos(ma), cy - R * 0.72 * math.sin(ma)], fill=rgba(TEAL, a), width=8)
    d.line([cx, cy, cx + R * 0.48 * math.cos(ha), cy - R * 0.48 * math.sin(ha)], fill=rgba(PINK, a), width=11)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=rgba(INK, a))

title_scene('t1_s1', 1, 'זוויות ושעון', 'זווית ישרה, חדה, קהה ושטוחה')

@scene('t1_s2', 15.0, [(0.3, 'whoosh'), (1.5, 'pop'), (4.5, 'pop'), (7.5, 'pop'), (10.5, 'pop')])
def s2(d, t):
    title_bar2(d, 'ארבעה סוגי זוויות', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    data = [(90, 'ישרה', '90°', TEAL), (45, 'חדה', 'קטנה מ־90°', GREEN), (130, 'קהה', 'גדולה מ־90°', ORANGE), (180, 'שטוחה', '180°', PURPLE)]
    for i, (deg, nm, sub, col) in enumerate(data):
        a = seg(t, 1.3 + i * 3, 1.8 + i * 3)
        cx = W - 220 - i * 280
        angle(d, cx - 40, 400, deg, 0, 120, col, a)
        text(d, (cx, 200), nm, 46, col, a)
        text(d, (cx, 250), sub, 28, INK, a, 'SemiBold')
    caption(d, 'ישרה – כמו פינה של דף. חדה – צרה יותר. קהה – רחבה יותר', seg(t, 1.5, 2.0) * (1 - seg(t, 14.4, 14.9)))

@scene('t1_s3', 11.0, [(0.3, 'whoosh'), (3.0, 'pop'), (6.0, 'ding')])
def s3(d, t):
    title_bar2(d, 'איך בודקים זווית ישרה?', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    angle(d, W / 2 - 60, 450, 90, 25, 230, TEAL, seg(t, 0.6, 1.1), mark=t > 6)
    k = ease(seg(t, 3.0, 4.8))
    rot = 25 * k
    cx, cy = W / 2 - 60, 450
    pts = [(0, 0), (150, 0), (150, -150), (0, -150)]
    rp = [(cx + x * math.cos(math.radians(rot)) + y * math.sin(math.radians(rot)) - (1 - k) * 300, cy - x * math.sin(math.radians(rot)) + y * math.cos(math.radians(rot))) for x, y in pts]
    if t > 2.8:
        d.polygon(rp, fill=rgba((255, 230, 150), 0.75))
        d.line(rp + [rp[0]], fill=rgba(ORANGE, 1), width=4)
    if t < 2.8: c = ('הזווית מסובבת – קשה לדעת אם היא ישרה', seg(t, 0.8, 1.3))
    elif t < 5.8: c = ('מניחים פינה של דף על הזווית', seg(t, 3.0, 3.5))
    else: c = ('מתאים בדיוק – זו זווית ישרה!', seg(t, 6.0, 6.5))
    caption(d, c[0], c[1] * (1 - seg(t, 10.4, 10.9)))

@scene('t1_s4', 15.0, [(0.3, 'whoosh'), (1.5, 'ding'), (6.0, 'ding'), (10.5, 'ding')])
def s4(d, t):
    title_bar2(d, 'זוויות בשעון', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    if t < 5.6:
        clock(d, W / 2 - 220, 350, 180, 3, 0, seg(t, 0.5, 1.0), TEAL if t > 1.5 else None)
        text(d, (W / 2 + 230, 300), '3:00', 70, INK, seg(t, 0.8, 1.3), ltr=True)
        text(d, (W / 2 + 230, 400), 'זווית ישרה', 52, TEAL, seg(t, 1.5, 2.0))
    elif t < 10.2:
        clock(d, W / 2 - 220, 350, 180, 6, 0, seg(t, 5.6, 6.0), PURPLE)
        text(d, (W / 2 + 230, 300), '6:00', 70, INK, seg(t, 5.8, 6.2), ltr=True)
        text(d, (W / 2 + 230, 400), 'זווית שטוחה', 52, PURPLE, seg(t, 6.0, 6.5))
    else:
        clock(d, W / 2 - 220, 350, 180, 4, 35, seg(t, 10.2, 10.6))
        text(d, (W / 2 + 230, 300), '4:35', 70, INK, seg(t, 10.4, 10.8), ltr=True)
        text(d, (W / 2 + 230, 400), 'המחוג הקטן', 44, PINK, seg(t, 10.5, 11.0))
        text(d, (W / 2 + 230, 455), 'בין 4 ל־5!', 44, PINK, seg(t, 10.6, 11.1))
    if t < 10.2: c = ('בודקים את הזווית בין שני המחוגים', seg(t, 1.0, 1.5))
    else: c = ('ב־4:35 המחוג הקטן כבר עבר את ה־4', seg(t, 10.6, 11.1))
    caption(d, c[0], c[1] * (1 - seg(t, 14.4, 14.9)))

def q(d, t):
    clock(d, W / 2 + 250, 370, 150, 2, 0, seg(t, 0.6, 1.0), (255, 200, 60) if t > 8 else None)
    text(d, (W / 2 - 180, 290), 'בשעה 2:00 –', 48, INK, seg(t, 0.8, 1.3))
    text(d, (W / 2 - 180, 350), 'איזו זווית יש', 48, INK, seg(t, 0.8, 1.3))
    text(d, (W / 2 - 180, 410), 'בין המחוגים?', 48, INK, seg(t, 0.8, 1.3))
def ans(d, t, a):
    text(d, (W / 2 - 180, 480), 'חדה!', int(90 * back(a)) + 1, GREEN, a)
countdown_quiz('t1_s5', q, 'רמז: היא קטנה או גדולה מזווית ישרה?', ans, 'נכון! ב־2:00 הזווית קטנה מזווית ישרה – חדה')

end_scene('t1_s6', 1)

if __name__ == '__main__':
    lib.main('out_t1')
