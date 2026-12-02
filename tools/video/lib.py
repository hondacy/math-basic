import math, subprocess, sys, os, json
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf'
_fc = {}
def font(size, weight='Bold'):
    k = (size, weight)
    if k not in _fc:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_name(weight)
        _fc[k] = f
    return _fc[k]

BG = (255, 248, 236)
INK = (45, 52, 84)
ORANGE = (255, 138, 61)
TEAL = (34, 166, 179)
PURPLE = (124, 92, 214)
PINK = (240, 84, 120)
GREEN = (60, 179, 113)
YELLOW = (255, 200, 60)
EMPTY = (255, 255, 255)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def rgba(c, a): return (c[0], c[1], c[2], int(255 * clamp(a)))
def mix(c1, c2, k): return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))

# ---------- drawing primitives ----------
def text(d, xy, s, size, color=INK, a=1.0, weight='Bold', anchor='mm', stroke=0, stroke_color=(255,255,255), ltr=False):
    if a <= 0: return
    d.text(xy, s, font=font(size, weight), fill=rgba(color, a), anchor=anchor,
           stroke_width=stroke, stroke_fill=rgba(stroke_color, a), direction='ltr' if ltr else None)

def fraction(d, cx, cy, num, den, size=70, color=INK, a=1.0):
    if a <= 0: return
    f = font(size)
    text(d, (cx, cy - size * 0.62), str(num), size, color, a)
    text(d, (cx, cy + size * 0.62), str(den), size, color, a)
    half = size * 0.45 + (size * 0.25 if max(len(str(num)), len(str(den))) > 1 else 0)
    d.rounded_rectangle([cx - half, cy - size * 0.06, cx + half, cy + size * 0.06], radius=size*0.05, fill=rgba(color, a))

def rocket_parts(d, x0, x1, y0, y1, a, flame=0.0, t=0.0):
    h = y1 - y0
    nose = h * 1.0
    # nose cone (left = forward)
    d.polygon([(x0 + 2, y0), (x0 - nose, (y0 + y1) / 2), (x0 + 2, y1)], fill=rgba(PINK, a), outline=rgba(INK, a))
    d.line([(x0, y0), (x0 - nose, (y0 + y1) / 2), (x0, y1)], fill=rgba(INK, a), width=5, joint='curve')
    # fins at the tail (right)
    fw = h * 0.75
    for sgn, yy in ((-1, y0), (1, y1)):
        pts = [(x1 - fw * 0.9, yy), (x1 + 4, yy), (x1 + fw * 0.45, yy + sgn * h * 0.5), (x1 - fw * 0.35, yy + sgn * h * 0.5)]
        d.polygon(pts, fill=rgba(PURPLE, a))
        d.line(pts + [pts[0]], fill=rgba(INK, a), width=5, joint='curve')
    # nozzle
    d.rectangle([x1, y0 + h * 0.28, x1 + h * 0.22, y1 - h * 0.28], fill=rgba(INK, a))
    if flame > 0:
        L = h * (1.1 + 0.25 * math.sin(t * 40)) * flame
        cy = (y0 + y1) / 2
        nx = x1 + h * 0.22
        d.polygon([(nx, cy - h * 0.25), (nx + L, cy), (nx, cy + h * 0.25)], fill=rgba(ORANGE, a))
        d.polygon([(nx, cy - h * 0.13), (nx + L * 0.6, cy), (nx, cy + h * 0.13)], fill=rgba(YELLOW, a))

def stick(d, cx, cy, w, h, parts, color, filled=0.0, cut=1.0, a=1.0, from_right=True, slide=0.0, glow=None, rocket=True, flame=0.0, t=0.0):
    """filled: float number of parts filled (fractional = part filling). cut: 0..1 how far cut lines are drawn."""
    if a <= 0: return
    if rocket: cx += h * 0.35
    x0, x1 = cx - w / 2 + slide, cx + w / 2 + slide
    y0, y1 = cy - h / 2, cy + h / 2
    if rocket: rocket_parts(d, x0, x1, y0, y1, a, flame, t)
    # shadow
    d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], radius=14, fill=rgba((0, 0, 0), 0.10 * a))
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=rgba(EMPTY, a))
    pw = w / parts
    for i in range(parts):
        k = clamp(filled - i)
        if k <= 0: continue
        if from_right:
            px1 = x1 - i * pw; px0 = px1 - pw
        else:
            px0 = x0 + i * pw; px1 = px0 + pw
        # fill grows from bottom
        fy0 = y1 - (y1 - y0) * k
        right_end = (i == 0) if from_right else (i == parts - 1)
        left_end = (i == parts - 1) if from_right else (i == 0)
        fy0 = int(round(fy0)); r = int(min(14, (y1 - fy0) / 2 - 1))
        corners = (left_end, right_end, right_end, left_end)
        if r >= 7 and (left_end or right_end):
            d.rounded_rectangle([int(px0), fy0, int(px1), int(y1)], radius=r, corners=corners, fill=rgba(color, a))
        elif y1 - 4 > fy0:
            d.rectangle([px0 + (6 if left_end else 0), fy0, px1 - (6 if right_end else 0), y1 - 4], fill=rgba(color, a))
    # re-round corners by redrawing outline
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=rgba(INK, a), width=5)
    if parts > 1:
        for i in range(1, parts):
            x = x0 + i * pw
            L = (y1 - y0) * ease(cut)
            mid = (y0 + y1) / 2
            if L > 1:
                d.line([x, mid - L / 2, x, mid + L / 2], fill=rgba(INK, a), width=4)
    if glow is not None and glow > 0:
        d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], radius=20, outline=rgba(YELLOW, glow * a), width=6)

def caption(d, s, a=1.0, y=640, size=38, color=INK):
    if a <= 0 or not s: return
    f = font(size)
    bb = d.textbbox((0, 0), s, font=f)
    tw = bb[2] - bb[0]
    pad = 30
    yy = y + (1 - ease(a)) * 20
    d.rounded_rectangle([W / 2 - tw / 2 - pad, yy - 38, W / 2 + tw / 2 + pad, yy + 38], radius=38,
                        fill=rgba((255, 255, 255), 0.95 * a), outline=rgba(color, 0.9 * a), width=4)
    text(d, (W / 2, yy), s, size, color, a)

def star(d, cx, cy, r, color, a=1.0, rot=0.0):
    pts = []
    for i in range(10):
        ang = rot + i * math.pi / 5 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=rgba(color, a))

def background(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # soft floating dots
    for i in range(14):
        x = (i * 97 + 40 + 12 * math.sin(t * 0.6 + i)) % W
        y = (i * 53 + 30 + 10 * math.cos(t * 0.5 + i * 1.3)) % 180 + (0 if i % 2 else 520)
        r = 6 + (i % 4) * 3
        col = [ORANGE, TEAL, PURPLE, PINK, YELLOW][i % 5]
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(col, 0.18))
    return img, d

def title_bar(d, s, a=1.0):
    text(d, (W / 2, 62), s, 46, PURPLE, a)

# ---------- scene registry ----------
scenes = []
def scene(name, dur, events):
    def deco(fn):
        scenes.append((name, dur, fn, events)); return fn
    return deco

SW = 900
SH = 110

def burst(d, cx, cy, k, t, a=1.0):
    """interception burst; k = 0..1 growth"""
    if k <= 0: return
    R = 150 * ease(k)
    for i in range(6, 0, -1):
        rr = R * (0.35 + i * 0.13)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(mix(YELLOW, ORANGE, i / 6), 0.10 * a))
    for i in range(18):
        ang = i * math.pi / 9 + 0.15 * math.sin(t * 2 + i)
        L = R * (0.9 + 0.35 * ((i * 7) % 5) / 5)
        w = 0.06
        pts = [(cx + 14 * math.cos(ang - w * 3), cy + 14 * math.sin(ang - w * 3)),
               (cx + L * math.cos(ang), cy + L * math.sin(ang)),
               (cx + 14 * math.cos(ang + w * 3), cy + 14 * math.sin(ang + w * 3))]
        d.polygon(pts, fill=rgba((255, 243, 176) if i % 2 else (255, 255, 255), 0.9 * a))
    for j, col in enumerate([ORANGE, (255, 179, 71), (255, 106, 61)]):
        for q in range(3):
            ang = (j * 3 + q) * 0.7 + t
            dd = R * 0.18
            rr = R * 0.22
            x, y = cx + dd * math.cos(ang), cy + dd * math.sin(ang)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rgba(col, a))
    d.ellipse([cx - R * .16, cy - R * .16, cx + R * .16, cy + R * .16], fill=rgba((255, 226, 138), a))
    d.ellipse([cx - R * .09, cy - R * .09, cx + R * .09, cy + R * .09], fill=rgba((255, 255, 255), a))
    sr = R * (0.6 + 0.8 * ((t * 0.8) % 1))
    d.ellipse([cx - sr, cy - sr, cx + sr, cy + sr], outline=rgba((191, 233, 255), (1 - (t * 0.8) % 1) * a), width=5)

def mission_title(d, t, n, name, sub):
    k = back(seg(t, 0.3, 1.2))
    text(d, (W / 2, 140 - (1 - k) * 60), 'בונים את טיל החץ!', 90, PURPLE, seg(t, 0.3, 0.9), stroke=6)
    text(d, (W / 2, 245), f'משימה {n}: {name}', 58, PINK, seg(t, 1.1, 1.7))
    caption(d, sub, seg(t, 2.6, 3.2), y=600, color=TEAL)

def tank(d, cx, by, w, h, color, label, a=1.0, fill=1.0):
    """fuel tank standing on baseline by"""
    if a <= 0: return
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, by - h, by
    r = min(w, h) * 0.25
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=rgba((255, 255, 255), a), outline=rgba(INK, a), width=4)
    if fill > 0:
        fy = int(y1 - (h - 8) * fill)
        hh = (y1 - 4) - fy
        if hh >= 4:
            d.rounded_rectangle([int(x0 + 4), fy, int(x1 - 4), int(y1 - 4)], radius=int(max(1, min(r - 4, hh / 2 - 1))), fill=rgba(color, a))
    d.rectangle([cx - w * 0.15, y0 - 10, cx + w * 0.15, y0], fill=rgba(INK, a))
    if label:
        text(d, (cx, by + 26), label, 26, INK, a)

FADE = 0.4
def frame(fn, t, dur):
    img, d = background(t)
    fn(d, t)
    # fade from / to background at scene edges
    k = min(seg(t, 0, FADE), 1 - seg(t, dur - FADE, dur))
    if k < 1:
        img = Image.blend(Image.new('RGB', (W, H), BG), img, ease(k))
    return img

def render(name, dur, fn, out):
    tmp = out[:-4] + '.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20',
                          '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    for i in range(n):
        p.stdin.write(frame(fn, i / FPS, dur).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
    else:
        sys.exit('ffmpeg failed ' + name)

def main(OUT_DIR):
    global OUT
    OUT = OUT_DIR
    os.makedirs(f'{OUT}/parts', exist_ok=True); os.makedirs(f'{OUT}/stills', exist_ok=True)
    if True:
        mode = sys.argv[1]
        if mode == 'stills':
            # name:time pairs
            for spec in sys.argv[2:]:
                nm, tt = spec.split(':')
                for s in scenes:
                    if s[0] == nm:
                        frame(s[2], float(tt), s[1]).save(f'{OUT}/stills/{nm}_{tt}.png')
        elif mode == 'render':
            only = sys.argv[2:]
            for nm, dur, fn, ev in scenes:
                if only and nm not in only: continue
                render(nm, dur, fn, f'{OUT}/parts/{nm}.mp4')
                print('done', nm, flush=True)
        elif mode == 'events':
            out, off = [], 0.0
            for nm, dur, fn, ev in scenes:
                out += [(off + t, k) for t, k in ev]; off += dur
            json.dump({'total': off, 'events': out}, open(f'{OUT}/events.json', 'w'))
            with open(f'{OUT}/list.txt', 'w') as f:
                for nm, *_ in scenes: f.write(f"file 'parts/{nm}.mp4'\n")
            print(off)
