from p2common import *

title_scene('t4_s1', 4, 'כפל וחילוק עד 200', 'חישובים בעל פה')

@scene('t4_s2', 13.0, [(0.3, 'whoosh'), (1.5, 'pop'), (4.0, 'pop'), (6.5, 'pop'), (9.0, 'ding')])
def s2(d, t):
    title_bar2(d, 'כמה דרכים להגיע ל־100?', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    for i, s in enumerate(['25 × 4 = 100', '50 × 2 = 100', '20 × 5 = 100']):
        text(d, (W / 2, 210 + i * 110), s, 64, [TEAL, ORANGE, PURPLE][i], seg(t, 1.3 + i * 2.5, 1.8 + i * 2.5), ltr=True)
    caption(d, 'מספר דו־ספרתי כפול חד־ספרתי – ותמיד 100!', seg(t, 9.0, 9.5) * (1 - seg(t, 12.4, 12.9)))

@scene('t4_s3', 14.0, [(0.3, 'whoosh'), (2.0, 'pop'), (5.0, 'pop'), (8.0, 'tada')])
def s3(d, t):
    title_bar2(d, 'מפרקים כדי לחשב', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    text(d, (W / 2, 190), '16 × 7 = ?', 70, INK, seg(t, 0.4, 0.9), ltr=True)
    text(d, (W / 2, 300), '10 × 7 = 70', 52, TEAL, seg(t, 2.0, 2.5), ltr=True)
    text(d, (W / 2, 380), '6 × 7 = 42', 52, ORANGE, seg(t, 5.0, 5.5), ltr=True)
    a = seg(t, 8.0, 8.6)
    text(d, (W / 2, 480), '70 + 42 = 112', int(64 * back(a)) + 1, GREEN, a, ltr=True)
    if t < 7.8: c = ('16 זה 10 ועוד 6 – כופלים כל חלק ב־7', seg(t, 1.0, 1.5))
    else: c = ('מחברים את החלקים: 16 × 7 = 112', seg(t, 8.0, 8.5))
    caption(d, c[0], c[1] * (1 - seg(t, 13.4, 13.9)))

@scene('t4_s4', 12.0, [(0.3, 'whoosh'), (2.0, 'pop'), (5.0, 'ding')])
def s4(d, t):
    title_bar2(d, 'חילוק – כפל הפוך', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    text(d, (W / 2, 230), '200 : 4 = ?', 70, INK, seg(t, 0.4, 0.9), ltr=True)
    text(d, (W / 2, 350), '4 × 50 = 200', 60, TEAL, seg(t, 2.0, 2.5), ltr=True)
    a = seg(t, 5.0, 5.6)
    text(d, (W / 2, 470), '200 : 4 = 50', int(64 * back(a)) + 1, GREEN, a, ltr=True)
    caption(d, 'שואלים: כמה פעמים 4 נכנס ב־200? – 50 פעמים', seg(t, 2.2, 2.7) * (1 - seg(t, 11.4, 11.9)))

def q(d, t):
    text(d, (W / 2, 330), '15 × 6 = ?', 80, INK, seg(t, 0.6, 1.1), ltr=True)
def ans(d, t, a):
    text(d, (W / 2, 470), '90', int(96 * back(a)) + 1, GREEN, a, ltr=True)
countdown_quiz('t4_s5', q, 'רמז: 10 × 6 ועוד 5 × 6', ans, 'נכון! 60 + 30 = 90')

end_scene('t4_s6', 4)

if __name__ == '__main__':
    lib.main('out_t4')
