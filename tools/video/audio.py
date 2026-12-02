import json, numpy as np, wave
SR = 44100
import sys
ev = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'events.json'))
T = ev['total']
N = int(T * SR)
out = np.zeros(N)
t_all = np.arange(N) / SR

def env(n, a=0.005, r=0.3):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * np.exp(-t / r)
    return e

def tone(freq, dur, amp=0.3, r=0.3, harm=(1, 0.3, 0.1)):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(h * np.sin(2 * np.pi * freq * (k + 1) * t) for k, h in enumerate(harm))
    return amp * s * env(n, 0.004, r)

def add(sig, at):
    i = int(at * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[:j - i]

def note(m): return 440 * 2 ** ((m - 69) / 12)

# --- background music: soft marimba-ish arpeggio, C - Am - F - G, 96 bpm
beat = 60 / 96
prog = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
pattern = [0, 1, 2, 3, 2, 1, 2, 1]
music = np.zeros(N)
t = 0.0; bar = 0
while t < T:
    ch = prog[bar % 4]
    for k, p in enumerate(pattern):
        at = t + k * beat / 2
        if at >= T: break
        s = tone(note(ch[p]), 0.9, 0.09, 0.28, (1, 0.15, 0.05))
        i = int(at * SR); j = min(N, i + len(s)); music[i:j] += s[:j - i]
    # bass
    s = tone(note(ch[0] - 12), 2.2, 0.10, 0.9, (1, 0.2))
    i = int(t * SR); j = min(N, i + len(s)); music[i:j] += s[:j - i]
    t += 4 * beat; bar += 1
# fade music in/out
fade = np.minimum(1, t_all / 1.5) * np.minimum(1, (T - t_all) / 2.5)
out += music * fade

# --- effects
rng = np.random.default_rng(1)
def pop():
    n = int(0.15 * SR); t = np.arange(n) / SR
    f = 500 + 900 * np.exp(-t / 0.03)
    return 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.05)
def ding():
    a = tone(note(84), 1.0, 0.18, 0.4, (1, 0.4, 0.15))
    b = tone(note(88), 0.9, 0.14, 0.4, (1, 0.3))
    o = int(0.08 * SR); a[o:o + len(b)] += b[:len(a) - o]
    return a
def whoosh():
    n = int(0.5 * SR); t = np.arange(n) / SR
    w = rng.standard_normal(n)
    # crude lowpass sweep via moving average of varying width
    k = 30
    w = np.convolve(w, np.ones(k) / k, mode='same')
    e = np.sin(np.pi * t / 0.5) ** 2
    return 0.5 * w * e
def cut():
    s = np.zeros(int(0.5 * SR))
    for i in range(3):
        c = pop() * 0.8
        o = int(i * 0.12 * SR); s[o:o + len(c)] += c
    return s
def tick():
    return tone(note(79), 0.12, 0.25, 0.03, (1,))
def tada():
    s = np.zeros(int(1.4 * SR))
    for i, m in enumerate([72, 76, 79, 84]):
        c = tone(note(m), 1.2 - i * 0.1, 0.16, 0.45, (1, 0.35, 0.1))
        o = int(i * 0.09 * SR); s[o:o + len(c)] += c[:len(s) - o]
    return s
fx = {'pop': pop, 'ding': ding, 'whoosh': whoosh, 'cut': cut, 'tick': tick, 'tada': tada}
for at, kind in ev['events']:
    add(fx[kind](), at)

out = out / max(1e-9, np.abs(out).max()) * 0.8
stereo = np.stack([out, out], 1)
with wave.open(sys.argv[2] if len(sys.argv) > 2 else 'audio.wav', 'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((stereo * 32767).astype(np.int16).tobytes())
print('ok', T)
