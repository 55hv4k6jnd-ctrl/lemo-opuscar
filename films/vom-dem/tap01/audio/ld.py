"""DSP toolbox for episode 1: sample access, spaces, modal bells, glottal voices. Deterministic."""
import os, sys, zlib, json, subprocess
import numpy as np, soundfile as sf, soxr
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, oaconvolve
from scipy.ndimage import uniform_filter1d as _uf, maximum_filter1d
def uniform_filter1d(x, n, **k): return np.maximum(_uf(x, n, **k), 0)   # running sums can dip below 0
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, ROOT)
SR = 48000; DUR = 720; N = SR * DUR

def rng(key): return np.random.default_rng(zlib.crc32(str(key).encode()))
def tt(d): return np.arange(int(round(d * SR))) / SR
def db(x): return 10 ** (x / 20)
def st(x): return 2 ** (x / 12)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return filt(x, 'low', f, o)
def hp(x, f, o=2): return filt(x, 'high', f, o)
def bp(x, a, b, o=2): return filt(x, 'band', [a, b], o)
def shelf(x, f, g):  # high shelf by g dB above f (1st order split)
    l = lp(x, f, 1); return l + (x - l) * db(g)
def noise(d, key): return rng(key).standard_normal(int(round(d * SR)))
def exp_(d, tau): return np.exp(-tt(d) / tau)
def curve(d, pts):
    """piecewise-linear curve sampled at SR over d seconds"""
    t, v = zip(*pts); return np.interp(tt(d), t, v)
def fade(x, a=.004, b=.02):
    x = np.array(x, dtype=np.float64); n = len(x); i, j = min(n // 2, int(a * SR)), min(n // 2, int(b * SR))
    if i: x[:i] *= np.sin(np.linspace(0, np.pi / 2, i)) ** 2
    if j: x[-j:] *= np.cos(np.linspace(0, np.pi / 2, j)) ** 2
    return x
def lev(x, w=.02):
    """loudest w-second RMS"""
    n = max(1, int(w * SR)); return float(np.sqrt(uniform_filter1d(np.asarray(x, float) ** 2, n, mode='constant').max() + 1e-14))
def nrm(x, w=.02): return x / lev(x, w)
def mixdown(items, d=None):
    """[(t, x, gain)] -> mono"""
    n = max(int(t * SR) + len(x) for t, x, g in items) if d is None else int(d * SR); o = np.zeros(n)
    for t, x, g in items:
        s = int(round(t * SR)); e = min(n, s + len(x))
        if e > s: o[s:e] += x[:e - s] * g
    return o
def onset(x, thr=.3):
    e = np.sqrt(uniform_filter1d(np.asarray(x, float) ** 2, int(.003 * SR), mode='constant')); return int(np.argmax(e > thr * e.max()))
def warp(x, semis):
    """time-varying resample; semis = curve (len = output length) or constant"""
    if np.isscalar(semis): semis = np.full(int(len(x) / st(semis)), float(semis))
    pos = np.cumsum(2 ** (semis / 12)) - 1; pos = pos[pos < len(x) - 2]; i = pos.astype(int); f = pos - i
    return x[i] * (1 - f) + x[i + 1] * f

_C = {}
def smp(i):
    if i not in _C:
        x, r = sf.read(os.path.join(HERE, 'samples', f'{i}.flac')); assert r == SR
        x = x.mean(1) if x.ndim > 1 else x; _C[i] = hp(x, 45, 2)
    return _C[i]
def seg(i, a, d):
    k = int(a * SR); return smp(i)[k:k + int(round(d * SR))].copy()
def smp2(i):
    k = i + 's'
    if k not in _C:
        x, r = sf.read(os.path.join(HERE, 'samples', f'{i}.flac'), always_2d=True); _C[k] = hp(np.repeat(x, 2, 1) if x.shape[1] == 1 else x, 45, 2)
    return _C[k]
def cut(i, a, b, fa=.004, fb=.03, semi=0):
    x = smp(i)[int(a * SR):int(b * SR)]
    return fade(warp(x, semi) if semi else x, fa, fb)
def hits(i, gap=.3, d=.35, thr=-18, pre=.004):
    """isolated one-shots found in a recording"""
    k = (i, gap, d, thr)
    if k in _C: return _C[k]
    x = smp(i); e = np.sqrt(uniform_filter1d(x ** 2, int(.008 * SR))); m = np.percentile(e, 99.7) * db(thr); o = []; j = 0
    while j < len(x):
        w = np.nonzero(e[j:] > m)[0]
        if not len(w): break
        j += w[0]; a = max(0, j - int(pre * SR)); y = fade(x[a:a + int(d * SR)], .002, .06)
        if lev(y) > 1.6 * m or thr <= -30: o.append(nrm(y))
        j += int(gap * SR)
    _C[k] = o; return o

# —— spaces ——
def ir(rt, size=.02, damp=4000, seed=0, bright=1.0):
    n = int(rt * 1.3 * SR); r = rng(f'ir{seed}'); t = np.arange(n) / SR; o = np.zeros((n, 2))
    for c in range(2):
        w = r.standard_normal(n); lo = lp(w, damp, 1) * np.exp(-6.9 * t / rt); hi = (w - lp(w, damp, 1)) * np.exp(-6.9 * t / (rt * .45)) * bright
        y = lo + hi; k = int(size * SR); y[:k] *= np.linspace(0, 1, k) ** 1.5
        for _ in range(9):
            j = int(r.uniform(.003, size * 2.2) * SR); y[j] += r.choice([-1, 1]) * r.uniform(2, 6)
        o[:, c] = y
    return hp(o, 180) / np.sqrt((o ** 2).sum(0).mean())
SPACES = dict(kit=(.42, .012, 3500, 1), hosp=(.6, .016, 5000, 2), yard=(.28, .03, 2600, 3), porch=(.8, .02, 2800, 4), city=(2.0, .06, 2600, 5), dome=(3.0, .07, 2400, 6), womb=(1.6, .03, 500, 7), hall=(2.3, .035, 4200, 8), mem=(2.6, .04, 2600, 9))
def space_ir(s): rt, sz, dm, sd = SPACES[s]; return ir(rt, sz, dm, sd)

class Bus:
    """dry stereo bus + one send per space; levels are given as target short-term dBFS"""
    def __init__(s): s.dry = np.zeros((N, 2), np.float32); s.snd = {}; s.key = np.zeros(N, np.float32); s.log = []
    def put(s, t, x, level=-24, pan=0., space='kit', send=-14, at='onset', duck=0, raw=False, thr=.3, env=None):
        x = np.asarray(x, float); st2 = x.ndim > 1; m = x.mean(1) if st2 else x
        g = db(level) if raw else db(level) / lev(m)
        k = int(round(t * SR)) - (onset(m, thr) if at == 'onset' else 0); a = max(0, -k); k = max(0, k); e = min(N, k + len(x) - a)
        if e <= k: return
        c = 5 * g * lev(m) if not raw else 9; x = np.tanh(x * g / c) * c / g; m = x.mean(1) if st2 else x     # tame needle-sharp transients
        y = x[a:a + e - k] * g; l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
        ym = m[a:a + e - k] * g
        s.dry[k:e] += np.stack([y[:, 0] * l, y[:, 1] * r] if st2 else [y * l, y * r], 1)
        if space:
            if space not in s.snd: s.snd[space] = np.zeros((N, 2), np.float32)
            s.snd[space][k:e] += np.stack([ym * (.6 + .4 * l), ym * (.6 + .4 * r)], 1) * db(send)
        if duck: s.key[k:e] = np.maximum(s.key[k:e], np.sqrt(uniform_filter1d(ym ** 2, int(.03 * SR))) * duck)
        return k / SR
    def mix(s):
        o = s.dry.astype(np.float64)
        for sp, b in s.snd.items():
            h = space_ir(sp); nz = np.nonzero(np.abs(b).max(1) > 1e-7)[0]
            if not len(nz): continue
            a, e = nz[0], min(N, nz[-1] + 1); w = oaconvolve(b[a:e], h, axes=0); e2 = min(N, a + len(w)); o[a:e2] += w[:e2 - a]
        return o

# —— modal objects ——
def modal(d, parts, atk=.0006):
    """parts: (Hz, amp dB, tau s)"""
    t = tt(d); o = np.zeros(len(t))
    for i, (f, a, tau) in enumerate(parts):
        if f < 20000: o += db(a) * np.sin(2 * np.pi * f * t + i * 1.3) * np.exp(-t / tau)
    return o * np.minimum(1, t / atk)

D6 = 1174.66
def bell(v=1., d=4.5, soft=False, key='bell'):
    """The family bicycle bell: a flick (A6, 'kinh') then the dome (D6, 'coong'), doublet beating, one real CC0 bell strike tuned to D7."""
    c = st(.05)                       # a few cents sharp: slightly imperfect
    dome = [(D6 * .5, -13, 1.5), (D6 * c - .75, -3.5, 1.35), (D6 * c + .75, -4.5, 1.15), (D6 * 2.005, -13 - 3 * soft, .7), (D6 * 2.41, -17 - 4 * soft, .42), (D6 * 3.02, -23 - 4 * soft, .3), (D6 * 3.97, -25 - 6 * soft, .2)]
    kin = [(1760 * c, -9 - 2 * soft, .5), (1760 * 2.4, -22 - 4 * soft, .16), (1760 * .5, -24, .3)]
    r = warp(smp('1042')[int(.165 * SR):int(1.9 * SR)], 12 * np.log2(2349.3 / 2635)); r = fade(shelf(r, 5000, -6), .001, .2) / np.abs(r).max()
    lever = bp(noise(.03, key + 'l'), 1800, 6000) * exp_(.03, .005) * .05
    x = mixdown([(0, modal(d, kin, .001), .9), (.0, lever, 1), (.115, modal(d - .2, dome, .0012), 1.), (.112, r, .16 if soft else .24), (0, r, .10)], d)
    return fade(x, 0, .5) * v
def tap(i=0, key='tap', v=1.):
    """Two knuckle taps on the spa-bag clasp: wooden body tuned D5/A5, small brass ring, fingernail."""
    p = [1., .965][i % 2]; k = f'{key}{i}'
    wood = [(293.7 * p, -5, .03), (587.3 * p, 0, .034), (881 * p, -4, .024), (1420 * p, -9, .014), (2230 * p, -14, .008)]
    brass = [(2349 * p, -21, .10), (3730 * p, -25, .07), (5480 * p, -29, .045)]
    nail = hp(noise(.02, k), 2500) * exp_(.02, .0016)
    ring = nrm(cut('0445', 3.72, 3.98, .01, .15)) * .018
    return mixdown([(0, modal(.35, wood, .0004), 1), (0, modal(.5, brass, .0005), 1), (0, nail, .16), (.012, ring, 1)], .6) * v

# —— voices: jittered glottal pulse -> moving formants + breath ——
def formants(x, F):
    """parallel 2nd-order resonators; F = [(freq curve|const, bw, gain dB)], 4 ms blocks"""
    n = len(x); B = int(.004 * SR); out = np.zeros(n)
    for fc, bw, g in F:
        zi = np.zeros(2); f = np.full(n, float(fc)) if np.isscalar(fc) else fc; R = np.exp(-np.pi * bw / SR); y = np.zeros(n)
        for a in range(0, n, B):
            w = 2 * np.pi * f[min(n - 1, a + B // 2)] / SR
            y[a:a + B], zi = lfilter([(1 - R), 0, -(1 - R) * R], [1, -2 * R * np.cos(w), R * R], x[a:a + B], zi=zi)
        out += y * db(g)
    return out
def glottis(f0, key, oq=.6, jit=.012, shim=.08):
    n = len(f0); r = rng(key); j = np.interp(np.arange(n), np.arange(0, n + 600, 600), 1 + jit * r.standard_normal(len(np.arange(0, n + 600, 600))))
    ph = np.cumsum(f0 * j) / SR; c = ph.astype(int); q = ph - c; am = (1 + shim * r.standard_normal(c.max() + 2))[c]
    g = np.where(q < oq, .5 - .5 * np.cos(np.pi * q / oq), np.where(q < oq + .16, np.cos(np.pi / 2 * (q - oq) / .16), 0)) * am
    d = np.diff(g, prepend=g[0]); return d / (np.abs(d).max() + 1e-9)
def voice(d, f0, amp, F, breath=.15, key='v', oq=.6, tilt=5000, vib=None):
    f = curve(d, f0); a = curve(d, amp); t = tt(d)
    if vib: f = f * 2 ** (vib[1] / 12 * np.sin(2 * np.pi * vib[0] * t))
    b = noise(d, key + 'b'); src = lp(glottis(f, key, oq), tilt, 1) + breath * .35 * hp(b, 500, 1) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(f) / SR))
    return formants(src * a, [(curve(d, q) if isinstance(q, list) else q, bw, g) for q, bw, g in F])
def breath(d, amp, bands, key):
    a = curve(d, amp); n = noise(d, key); return sum(db(g) * bp(n, lo, hi, 1) for lo, hi, g in bands) * a

def env24(x, t0, t1, ref=None):
    """0..1 loudness at 24 fps of a mono float array that starts at t0"""
    h = SR // 24; k = int(round((t1 - t0) * 24)); x = np.pad(np.asarray(x, float), (0, max(0, k * h - len(x))))[:k * h]
    e = np.sqrt((x.reshape(k, h) ** 2).mean(1)); m = ref or e.max() or 1; v = np.clip(e / m, 0, 1) ** .6; v[v < .06] = 0; return v
def timeline():
    js = "import('file://%s').then(m=>console.log(JSON.stringify({EV:m.EV,SHOTS:m.SHOTS})))" % os.path.join(HERE, '../timeline.mjs')
    return json.loads(subprocess.check_output(['node', '-e', js]))
