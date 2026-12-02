from p2common import *

def numline(d, x0, x1, y, a0, a1, ticks, t, appear, labels=None, color=TEAL, a=1.0):
    if a <= 0: return
    d.line([x0, y, x1, y], fill=rgba(INK, a), width=6)
    for i in range(ticks + 1):
        x = x0 + (x1 - x0) * i / ticks
        big = labels is not None and i in labels
        d.line([x, y - (22 if big else 13), x, y + (22 if big else 13)], fill=rgba(INK, a), width=4 if big else 3)
        if big:
            text(d, (x, y + 48), labels[i], 30, color, a * seg(t, appear + i * 0.05, appear + i * 0.05 + 0.3), ltr=True)

def jumps(d, x0, x1, y, n, k, a=1.0):
    for i in range(min(n, int(k))):
        xa = x0 + (x1 - x0) * i / n; xb = x0 + (x1 - x0) * (i + 1) / n
        d.arc([xa, y - 40, xb, y + 10], start=180, end=360, fill=rgba(ORANGE, a), width=4)

title_scene('t2_s1', 2, 'עיגול ואומדן', 'ישר המספרים, אמצע ועיגול')

@scene('t2_s2', 13.0, [(0.3, 'whoosh')] + [(2.0 + i * 0.35, 'pop') for i in range(10)] + [(6.5, 'ding')])
def s2(d, t):
    title_bar2(d, 'מה גודל הקפיצה?', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    labs = {0: '22,200', 10: '22,300'}
    if t > 6.5: labs.update({3: '22,230', 7: '22,270'})
    numline(d, 160, 1120, 380, 22200, 22300, 10, t, 0.5, labs)
    jumps(d, 160, 1120, 368, 10, (t - 2.0) / 0.35 if t > 2 else 0)
    if t < 6.3: c = ('מ־22,200 עד 22,300 יש 10 קפיצות', seg(t, 1.0, 1.5))
    else: c = ('100 חלקי 10 = כל קפיצה היא 10', seg(t, 6.5, 7.0))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)))

@scene('t2_s3', 11.0, [(0.3, 'whoosh'), (3.0, 'ding')])
def s3(d, t):
    title_bar2(d, 'המספר שבאמצע', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    labs = {0: '32,000', 10: '33,000'}
    if t > 3.0: labs[5] = '32,500'
    numline(d, 160, 1120, 380, 0, 0, 10, t, 0.5, labs, PINK if t > 3 else TEAL)
    if t > 3.0:
        a = seg(t, 3.0, 3.5)
        d.polygon([(640, 300), (620, 270), (660, 270)], fill=rgba(PINK, a))
    caption(d, 'בדיוק באמצע בין 32,000 ל־33,000 נמצא 32,500', seg(t, 3.2, 3.7) * (1 - seg(t, 10.4, 10.9)))

@scene('t2_s4', 14.0, [(0.3, 'whoosh'), (2.5, 'pop'), (5.5, 'ding'), (9.5, 'tada')])
def s4(d, t):
    title_bar2(d, 'מעגלים לאלפים', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    text(d, (W / 2, 175), 'עגלו לאלפים: 30,982', 56, INK, seg(t, 0.3, 0.8))
    labs = {0: '30,000', 5: '30,500', 10: '31,000'}
    numline(d, 160, 1120, 400, 0, 0, 10, t, 0.6, labs)
    px = 160 + 960 * 0.982 * ease(seg(t, 2.5, 4.0)) if t > 2.5 else None
    if px:
        stick(d, px + 30, 330, 70, 22, 1, ORANGE, filled=1, rocket=True)
        d.line([px, 350, px, 390], fill=rgba(ORANGE, 1), width=4)
    if t > 9.3:
        a = seg(t, 9.3, 9.8)
        d.ellipse([1120 - 70, 400 - 70, 1120 + 70, 400 + 70], outline=rgba(GREEN, a), width=6)
    if t < 5.3: c = ('בין איזה אלפים שלמים הוא נמצא?', seg(t, 1.0, 1.5))
    elif t < 9.3: c = ('30,982 אחרי האמצע (30,500) – קרוב ל־31,000', seg(t, 5.5, 6.0))
    else: c = ('30,982 מתעגל ל־31,000. בדיוק באמצע? מעגלים למעלה', seg(t, 9.5, 10.0))
    caption(d, c[0], c[1] * (1 - seg(t, 13.4, 13.9)))

def q(d, t):
    text(d, (W / 2, 290), 'עגלו לאלפים:', 52, INK, seg(t, 0.6, 1.1))
    text(d, (W / 2, 370), '45,499', 80, PURPLE, seg(t, 0.8, 1.3), ltr=True)
def ans(d, t, a):
    text(d, (W / 2, 470), '45,000', int(84 * back(a)) + 1, GREEN, a, ltr=True)
countdown_quiz('t2_s5', q, 'רמז: האמצע הוא 45,500', ans, 'נכון! 45,499 עוד לא הגיע לאמצע – לכן 45,000')

end_scene('t2_s6', 2)

if __name__ == '__main__':
    lib.main('out_t2')
