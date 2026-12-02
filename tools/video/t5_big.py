from p2common import *

title_scene('t5_s1', 5, 'מספרים גדולים ממיליון', 'הטיל טס רחוק – המספרים גדלים!')

@scene('t5_s2', 14.0, [(0.3, 'whoosh')] + [(1.5 + i * 0.8, 'pop') for i in range(5)] + [(6.5, 'ding')])
def s2(d, t):
    title_bar2(d, 'קפיצות של 100,000', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    vals = ['800,000', '900,000', '1,000,000', '1,100,000', '1,200,000']
    x0, x1, y = 170, 1110, 380
    d.line([x0, y, x1, y], fill=rgba(INK, 1), width=6)
    for i, v in enumerate(vals):
        x = x0 + (x1 - x0) * i / 4
        a = seg(t, 1.5 + i * 0.8, 1.9 + i * 0.8)
        d.line([x, y - 20, x, y + 20], fill=rgba(INK, 1), width=4)
        text(d, (x, y + 52), v, 30 if i != 2 else 34, PINK if i == 2 else TEAL, a, ltr=True)
        if i:
            xa = x0 + (x1 - x0) * (i - 1) / 4
            d.arc([xa, y - 70, x, y + 10], start=180, end=360, fill=rgba(ORANGE, a), width=4)
    if t < 6.3: c = ('כל קפיצה מוסיפה 100,000', seg(t, 1.0, 1.5))
    else: c = ('אחרי 900,000 בא מיליון – ואז ממשיכים!', seg(t, 6.5, 7.0))
    caption(d, c[0], c[1] * (1 - seg(t, 13.4, 13.9)))

@scene('t5_s3', 13.0, [(0.3, 'whoosh'), (1.5, 'pop'), (6.5, 'ding')])
def s3(d, t):
    title_bar2(d, 'איך קוראים מספר ענק?', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    text(d, (W / 2, 220), '2,500,000', 90, PURPLE, seg(t, 1.3, 1.8), ltr=True)
    text(d, (W / 2, 340), 'שני מיליון וחמש מאות אלף', 54, INK, seg(t, 3.0, 3.5))
    text(d, (W / 2, 460), 'אין מספר שהוא הגדול ביותר!', 46, PINK, seg(t, 6.5, 7.0))
    caption(d, 'תמיד אפשר להוסיף 1 ולקבל מספר גדול יותר', seg(t, 7.0, 7.5) * (1 - seg(t, 12.4, 12.9)))

@scene('t5_s4', 12.0, [(0.3, 'whoosh'), (2.0, 'pop'), (5.5, 'ding')])
def s4(d, t):
    title_bar2(d, 'מי גדול יותר?', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    text(d, (W / 2 + 230, 300), '999,999', 70, INK, seg(t, 0.5, 1.0), ltr=True)
    text(d, (W / 2 - 230, 300), '1,250,000', 70, INK if t < 5.5 else GREEN, seg(t, 0.7, 1.2), ltr=True)
    text(d, (W / 2 + 230, 390), '6 ספרות', 40, TEAL, seg(t, 2.0, 2.5))
    text(d, (W / 2 - 230, 390), '7 ספרות', 40, TEAL, seg(t, 2.2, 2.7))
    caption(d, 'יותר ספרות = מספר גדול יותר', seg(t, 5.5, 6.0) * (1 - seg(t, 11.4, 11.9)))

def q(d, t):
    text(d, (W / 2, 300), 'מה בא אחרי', 52, INK, seg(t, 0.6, 1.1))
    text(d, (W / 2, 375), '1,999,999 ?', 76, PURPLE, seg(t, 0.8, 1.3), ltr=True)
def ans(d, t, a):
    text(d, (W / 2, 475), '2,000,000', int(80 * back(a)) + 1, GREEN, a, ltr=True)
countdown_quiz('t5_s5', q, 'רמז: מוסיפים 1 – והכל מתגלגל', ans, 'נכון! שני מיליון')

end_scene('t5_s6', 5, final=True)

if __name__ == '__main__':
    lib.main('out_t5')
