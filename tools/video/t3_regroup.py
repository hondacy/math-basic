from p2common import *

def vertical(d, cx, top, a_str, b_str, op, res_digits, carries, a=1.0, size=64):
    # right-aligned columns (numbers are written left to right)
    w = size * 0.75
    rows = [a_str, b_str]
    for r, sx in enumerate(rows):
        for i, ch in enumerate(reversed(sx)):
            text(d, (cx - i * w, top + r * size * 1.1), ch, size, INK, a)
    text(d, (cx - 6.2 * w, top + size * 1.1), op, size, INK, a)
    yline = top + size * 1.75
    d.line([cx - 6.6 * w, yline, cx + w * 0.6, yline], fill=rgba(INK, a), width=5)
    for i, (ch, ai) in enumerate(res_digits):
        text(d, (cx - i * w, yline + size * 0.75), ch, size, GREEN, a * ai)
    for i, (ch, ai) in enumerate(carries):
        if ch: text(d, (cx - i * w, top - size * 0.75), ch, int(size * 0.55), PINK, a * ai)

title_scene('t3_s1', 3, 'חיבור וחיסור עם המרה', 'עד 100,000 – בעל פה ובמאונך')

@scene('t3_s2', 15.0, [(0.3, 'whoosh'), (1.5, 'pop'), (5.0, 'ding'), (9.0, 'ding'), (12.0, 'tada')])
def s2(d, t):
    title_bar2(d, 'כמה דלק במכלים?', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    text(d, (W / 2, 180), '8 אלפים, 11 מאות ו־10 עשרות', 54, INK, seg(t, 1.0, 1.5))
    a2 = seg(t, 5.0, 5.5)
    text(d, (W / 2, 290), '10 עשרות הן מאה אחת – עכשיו יש 12 מאות', 42, TEAL, a2)
    a3 = seg(t, 9.0, 9.5)
    text(d, (W / 2, 380), '12 מאות הן אלף ו־2 מאות – ביחד 9 אלפים ו־2 מאות', 38, ORANGE, a3)
    a4 = seg(t, 12.0, 12.5)
    text(d, (W / 2, 480), '= 9,200', int(80 * back(a4)) + 1, GREEN, a4, ltr=True)
    c = ('כשיש 10 או יותר מאותו סוג – ממירים לסוג הבא', seg(t, 1.5, 2.0))
    caption(d, c[0], c[1] * (1 - seg(t, 14.4, 14.9)))

@scene('t3_s3', 15.0, [(0.3, 'whoosh')] + [(2.0 + i * 1.8, 'pop') for i in range(5)] + [(11.5, 'tada')])
def s3(d, t):
    title_bar2(d, 'חיבור במאונך', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    res = '33224'[::-1]; car = ['', '1', '1', '1', '1']
    rd = [(res[i], seg(t, 2.0 + i * 1.8, 2.4 + i * 1.8)) for i in range(5)]
    cr = [(car[i], seg(t, 2.6 + (i - 1) * 1.8, 3.0 + (i - 1) * 1.8)) for i in range(5)]
    vertical(d, W / 2 + 200, 230, '27,486'.replace(',', ''), '5738', '+', rd, cr, seg(t, 0.4, 0.9))
    text(d, (W / 2 - 330, 340), '27,486 + 5,738', 40, INK, seg(t, 0.6, 1.1), ltr=True)
    if t < 11.3: c = ('מתחילים מהאחדות. יותר מ־10? מעבירים 1 לעמודה הבאה', seg(t, 1.0, 1.5))
    else: c = ('27,486 + 5,738 = 33,224', seg(t, 11.5, 12.0))
    caption(d, c[0], c[1] * (1 - seg(t, 14.4, 14.9)))

@scene('t3_s4', 13.0, [(0.3, 'whoosh'), (2.5, 'pop'), (5.0, 'pop'), (8.0, 'tada')])
def s4(d, t):
    title_bar2(d, 'חיסור עם פריטה', seg(t, 0, 0.5)); panel(d, seg(t, 0, 0.4))
    res = '21678'[::-1]
    rd = [(res[i], seg(t, 2.5 + i * 0.9, 2.9 + i * 0.9)) for i in range(5)]
    cr = [('', 0), ('0', seg(t, 2.0, 2.4)), ('6', seg(t, 2.0, 2.4)), ('', 0), ('', 0)]
    vertical(d, W / 2 + 200, 230, '21714', '36', '−', rd, cr, seg(t, 0.4, 0.9))
    if t < 7.8: c = ('4 פחות 6? פורטים עשרת אחת: 14 − 6 = 8', seg(t, 1.0, 1.5))
    else: c = ('21,714 − 36 = 21,678', seg(t, 8.0, 8.5))
    caption(d, c[0], c[1] * (1 - seg(t, 12.4, 12.9)))

def q(d, t):
    text(d, (W / 2, 330), '40,000 − 1 = ?', 76, INK, seg(t, 0.6, 1.1), ltr=True)
def ans(d, t, a):
    text(d, (W / 2, 470), '39,999', int(84 * back(a)) + 1, GREEN, a, ltr=True)
countdown_quiz('t3_s5', q, 'רמז: איזה מספר בא לפני 40,000?', ans, 'נכון! אפשר בעל פה – המספר שלפני 40,000')

end_scene('t3_s6', 3)

if __name__ == '__main__':
    lib.main('out_t3')
