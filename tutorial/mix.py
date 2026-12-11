"""Music, sound effects and voice for a tutorial. python3 mix.py kids|parents -> audio_<which>.wav
Music and effects are the ad's (../ad/mix_el.py); voice clips come from vo/."""
import numpy as np, soundfile as sf, subprocess, os, sys, json
WHICH = sys.argv[1]
sr = 44100
D = json.load(open(f'vo/{WHICH}_D.json'))
S = np.cumsum([0] + D[:-1])
TOTAL = sum(D)
N = int(TOTAL * sr)
rs = np.random.RandomState(7)


def tt(d):
    return np.arange(int(d * sr)) / sr


def put(buf, x, at, g=1.0):
    a = int(at * sr)
    if a < 0 or a >= len(buf):
        return
    b = min(len(buf), a + len(x))
    buf[a:b] += x[:b - a] * g


def lp(x, k):
    c = np.cumsum(np.insert(x, 0, 0))
    return (c[k:] - c[:-k]) / k


# ---------- music: plucked ukulele-style chords, glockenspiel, shaker ----------
def pluck(f, d=1.2, v=0.25, bright=0.5):
    n = int(d * sr)
    p = int(sr / f)
    buf = rs.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = bright * buf[i % p] + (1 - bright) * 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    env = np.minimum(1, np.arange(n) / 40)
    return out * env * v


def glock(f, d=1.0, v=0.12):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 9)) * np.exp(-t * 3.2) * np.minimum(1, t * 800) * v


def shaker(v=0.05):
    t = tt(0.07)
    n = rs.randn(len(t))
    hp = n - np.concatenate([[0], n[:-1]])
    return hp * np.exp(-t * 60) * v


def note(name):
    names = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    o = int(name[-1])
    return 261.63 * 2 ** ((names[name[0]] + 12 * (o - 4)) / 12)


bpm = 112
beat = 60 / bpm
chords = [['C4', 'E4', 'G4', 'C5'], ['G3', 'D4', 'G4', 'B4'], ['A3', 'E4', 'A4', 'C5'], ['F3', 'C4', 'F4', 'A4']]
melody = ['E5', 'G5', 'A5', 'G5', 'D5', 'E5', 'G5', None, 'C5', 'E5', 'G5', 'E5', 'F5', 'E5', 'D5', None]
if os.path.exists(f'music_t_{N}.npy') and len(np.load(f'music_t_{N}.npy')) == N:
    music = np.load(f'music_t_{N}.npy')
else:
    music = np.zeros(N + sr)
    bars = int(TOTAL / (4 * beat)) + 1
    strum = [0, 1, 1.5, 2, 3, 3.5]
    cache = {}
    for b in range(bars):
        ch = chords[b % 4]
        for s in strum:
            at = (b * 4 + s) * beat
            for k, nn in enumerate(ch):
                key = (nn, s % 1 == 0)
                if key not in cache:
                    cache[key] = pluck(note(nn), 1.0, 0.16 if s % 1 == 0 else 0.1)
                put(music, cache[key], at + k * 0.012)
        for e in range(8):
            put(music, shaker(0.045 if e % 2 else 0.03), (b * 4 + e * 0.5) * beat)
        if b >= 1:
            for q in range(4):
                m = melody[(b % 4) * 4 + q]
                if m:
                    put(music, glock(note(m), 0.9), (b * 4 + q) * beat)
    music = music[:N]
    fade = np.ones(N)
    fe = int(1.5 * sr)
    fade[-fe:] = np.linspace(1, 0, fe)
    fade[:int(0.3 * sr)] = np.linspace(0, 1, int(0.3 * sr))
    music *= fade
    music /= np.abs(music).max()
    np.save(f'music_t_{N}.npy', music)


# ---------- sound effects ----------
def pop():
    t = tt(0.1)
    return np.sin(2 * np.pi * (400 * t + 3000 * t * t)) * np.exp(-t * 35) * 0.6


def whoosh():
    t = tt(0.45)
    a = lp(rs.randn(len(t) + 15), 16)
    return a * np.sin(np.pi * t / 0.45) ** 2 * 1.4


def tap():
    t = tt(0.05)
    return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120) * 0.5


def chime(fs, gap=0.09, v=0.3):
    out = np.zeros(int((len(fs) * gap + 1.2) * sr))
    for i, f in enumerate(fs):
        t = tt(1.0)
        x = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 4.5) * v
        put(out, x, i * gap)
    return out


def plink(f):
    t = tt(0.25)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 18) * 0.35


def clunk():
    t = tt(0.3)
    f = 160 * np.exp(-t * 8) + 60
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 14) + 0.3 * lp(rs.randn(len(t) + 9), 10) * np.exp(-t * 40)) * 0.9


def tick():
    t = tt(0.04)
    return np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 90) * 0.35


def sparkle():
    out = np.zeros(int(1.2 * sr))
    for i, f in enumerate([1568, 2093, 2637, 3136, 2637]):
        put(out, glock(f, 0.6, 0.12), i * 0.06)
    return out


fx = np.zeros(N)
def L(name):
    x, _ = sf.read(f'../ad/sfx/{name}.wav')
    if x.ndim > 1: x = x.mean(axis=1)
    return x / max(1e-9, np.abs(x).max())
LIFT, POP, PRESS, FILL, GROW, JINGLE, CLOSE = L('lift'), L('pop0'), L('press'), L('fill'), L('grow'), L('jingle'), L('close')
PL = [L(f'plink{i}') for i in range(7)]
for s in S[1:]:
    put(fx, LIFT, s - 0.05, 0.22)
def tap_ok(at, notes=(1047, 1319, 1568)):
    put(fx, PRESS, at, 0.5); put(fx, chime(list(notes)), at + 0.12)
if WHICH == 'kids':
    put(fx, GROW, 0.9, 0.35); put(fx, POP, 1.0, 0.4)
    tap_ok(S[1] + 1.5)
    put(fx, chime([1319, 1568]), S[2] + 0.12, 0.8)
    for i in range(7): put(fx, PL[i], S[2] + 1.1 + i * 0.14, 0.35)
    tap_ok(S[3] + 1.5, (1047, 1568, 2093)); put(fx, JINGLE, S[3] + 1.7, 0.35)
    for i in range(4): put(fx, POP, S[3] + 2.0 + i * 0.12, 0.3)
    put(fx, CLOSE, S[4] + 1.8, 0.5)
    for i in range(4): put(fx, tick(), S[4] + 2.0 + i * 0.12, 0.6)
    for i in range(7): put(fx, PL[i], S[5] + 0.5 + i * 0.17, 0.4)
    put(fx, FILL, S[5] + 1.52, 0.45)
    for x in (2.0, 2.4, 2.8): put(fx, GROW, S[5] + x, 0.3)
    put(fx, JINGLE, S[5] + 3.05, 0.45)
    for i in range(9): put(fx, POP, S[5] + 3.6 + i * 0.08, 0.18)
    put(fx, JINGLE, S[6] + 0.4, 0.35)
else:
    put(fx, GROW, 0.9, 0.35); put(fx, POP, 1.2, 0.35)
    for i in range(3): put(fx, tick(), S[1] + 0.75 + i * 0.15, 0.7)
    for i, a in enumerate((1.5, 1.85, 2.2)): put(fx, PL[i * 2], S[1] + a, 0.4)
    put(fx, PRESS, S[1] + 3.0, 0.5)
    put(fx, chime([1047, 1319, 1568, 2093]), S[2] + 2.3); put(fx, POP, S[2] + 2.6, 0.35)
    for i, a in enumerate((1.0, 2.0, 3.0)): put(fx, PL[i * 2 + 1], S[3] + a, 0.45)
    for i in range(4): put(fx, tick(), S[3] + 2.3 + i * 0.17, 0.6)
    put(fx, JINGLE, S[3] + 3.4, 0.35)
    put(fx, POP, S[4] + 0.35, 0.3); tap_ok(S[4] + 2.0)
    put(fx, CLOSE, S[5] + 1.4, 0.5)
    tap_ok(S[5] + 4.6, (1047, 1568, 2093)); put(fx, sparkle(), S[5] + 4.7, 0.8)
    put(fx, JINGLE, S[6] + 0.4, 0.35)

voice = np.zeros(N)
for i in range(len(D)):
    v, vsr = sf.read(f'vo/{WHICH}_{i}.wav')
    if v.ndim > 1: v = v.mean(axis=1)
    n = int(len(v) * sr / vsr)
    v2 = np.interp(np.arange(n) * vsr / sr, np.arange(len(v)), v)
    put(voice, v2 / np.abs(v2).max() * 0.8, S[i] + 0.35)
sf.write(f'voice_raw_{WHICH}.wav', voice, sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'voice_raw_{WHICH}.wav', '-af',
                'highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=5:release=80:makeup=2,bass=g=2:f=160,treble=g=2.5:f=6000',
                f'voice_fx_{WHICH}.wav'], check=True)
vfx, _ = sf.read(f'voice_fx_{WHICH}.wav'); vfx = vfx[:N]
env = np.convolve(np.abs(vfx), np.ones(int(0.25 * sr)) / int(0.25 * sr), mode='same')
duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = vfx + music * 0.28 * duck + fx * 0.5
mix /= max(1.0, np.abs(mix).max() / 0.95)
sf.write(f'audio_{WHICH}.wav', mix, sr)
print('ok', WHICH, round(TOTAL, 2))
