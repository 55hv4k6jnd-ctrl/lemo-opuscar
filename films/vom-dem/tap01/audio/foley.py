"""Foley, voices and bells for every EV event of timeline.mjs. Writes work/sfx.npy, work/key.npy and cues.json."""
from ld import *
B = Bus(); CUES = {}; LOOPS = {}; ENV = {}
P = B.put
def loop(name, ts): LOOPS[name] = [round(float(t), 3) for t in ts]
def envcue(name, kind, t0, x, extra=None):
    """x is a mono array starting at t0 (exactly what is played)"""
    t0q = np.floor(t0 * 24) / 24; y = np.concatenate([np.zeros(int(round((t0 - t0q) * SR))), x]); v = env24(y, 0, np.ceil(len(y) / SR * 24) / 24)
    ENV[name] = dict(kind=kind, t0=round(float(t0q), 4), t1=round(float(t0q + len(v) / 24), 4), fps=24, v=[round(float(a), 3) for a in v], **(extra or {}))

# ————————————————— baby —————————————————
def soften(x): return shelf(shelf(lp(x, 9500, 2), 2600, -4), 5200, -6)
def cry(name, t0, t1, parts, space='kit', level=-19, send=-15, gain=None, aud=None, pan=0., duck=.6, mouth=None):
    """parts = [(film time, file, from s, to s, dB)]: natural stretches of one real newborn's cry, cut only in the pauses.
    gain = overall audible curve in dB (film time); mouth = physical loudness curve (what the face does)"""
    n = int((t1 - t0) * SR); x = np.zeros(n)
    for t, f, a, b, g in parts:
        y = fade(smp(f)[int((a - .02) * SR):int((b + .09) * SR)], .01, .08); s = int((t - .02 - t0) * SR); s0 = max(0, s); e = min(n, s + len(y))
        if e > s0: x[s0:e] += y[s0 - s:e - s] * db(g)
    x = soften(x) / db(-17); T = t0 + np.arange(n) / SR
    env = env24(x * (db(np.interp(T, *zip(*mouth))) if mouth else 1), 0, t1 - t0)
    g = db(np.interp(T, *zip(*gain))) if gain else np.ones(n); y = x * g
    P(t0, y, level, pan, space, send, at='start', raw=True, duck=duck)
    a24 = (g if gain else np.ones(n))[::SR // 24][:len(env)]
    ENV[name] = dict(kind='cry', t0=t0, t1=t1, fps=24, v=[round(float(v), 3) for v in env], audible=[round(float(v), 3) for v in np.clip(a24, 0, 1)])

# ————————————————— synthetic voices —————————————————
def giggle(key, pulses, f0, F, open_=.5, breathy=.5, gap=None):
    """pulses = [(t, dur, amp)]: aspirated 'h' burst then a short falling voiced beat"""
    it = []
    for i, (t, d, a) in enumerate(pulses):
        r = rng(f'{key}{i}'); f = f0 * (1.12 - .22 * i / max(1, len(pulses))) * r.uniform(.96, 1.05); D = d + .14
        h = formants(hp(noise(D, f'{key}h{i}'), 400, 1) * curve(D, [(0, 0), (.03, 1), (.07, .35), (D * .7, .12), (D, 0)]), F)
        v = voice(D, [(0, f * .93), (.06, f * 1.1), (D, f * .8)], [(0, 0), (.045, 0), (.085, 1), (d * .7, .6), (d + .05, .08), (D, 0)], F, breathy * .5, f'{key}v{i}', oq=.68, tilt=2600, vib=None)
        it += [(t - .03, nrm(h), a * breathy * .42), (t - .03, nrm(v), a * (.35 + open_))]
    m = min(t for t, _, _ in it); return mixdown([(t - m, x, g) for t, x, g in it]), m
FW = dict(hi=[(420, 80, 0), (2150, 160, -8), (3050, 200, -13)], hm=[(280, 70, 0), (1150, 220, -20), (2400, 260, -24)], he=[(560, 90, 0), (1850, 150, -7), (2800, 200, -13)])

def mom(name, t0, t1, kind, f0, level, key, open_=.5, breathy=.5, rate=.2, groups=None, space='kit'):
    r = rng(key); ps = []
    for (a, n, amp) in groups:
        for i in range(n): ps.append((a + i * rate * (1 + .05 * i) + (r.normal(0, .008) if i else 0), rate * .62, amp * (1 if i < 2 else .92 ** i) * r.uniform(.85, 1.1)))
    x, m = giggle(key, ps, f0, FW[kind], open_, breathy); x = lp(x, 7000)
    P(ps[0][0], x, level, .12, space, -13, thr=.3, duck=.5)
    envcue(name, 'laugh', m, x, dict(pulses=[[round(t, 3), round(d, 3), round(min(1, a), 3)] for t, d, a in ps]))

def gasp(d, key, bright=1.): return breath(d, [(0, 0), (d * .25, .4), (d * .8, 1), (d * .93, .5), (d, 0)], [(500, 1100, 0), (1600, 2600, -3 + bright), (3500, 6000, -8 + bright)], key)
def exhale(d, key): return breath(d, [(0, 0), (d * .1, 1), (d * .4, .55), (d, 0)], [(350, 900, 0), (1100, 2000, -5), (3000, 6000, -14)], key)
FM = lambda s: [(700 * s, 110, 0), (1120 * s, 130, -4), (2500 * s, 200, -14)]        # open 'a' scaled per character
def crowd(d, key, f0s, amp, slide, breath_=.3, F=FM, vib=None):
    o = 0
    for i, (f, s) in enumerate(f0s):
        r = rng(f'{key}{i}'); dl = r.uniform(0, .02); o = o + nrm(voice(d, [(t, f * k * r.uniform(.985, 1.015)) for t, k in slide], [(min(d, t + dl), a) for t, a in amp], F(s), breath_, f'{key}{i}', tilt=3000, vib=vib)) * r.uniform(.8, 1)
    return o
FAM = [(150, .95), (225, 1.12), (175, 1.), (330, 1.3)]                                  # monkey, dog, rooster, mouse

def gurgle(d, key, pts, bub, rough=1.):
    """belly: resonant cavity gliding between pts [(t, Hz)] excited by bursts of bubbles + CC0 stomach recordings on top"""
    r = rng(key); n = int(d * SR); ex = np.zeros(n); t = 0
    while t < d - .05:
        k = int(t * SR); L = int(.03 * SR); ex[k:k + L] += (r.standard_normal(min(L, n - k)) * np.exp(-np.arange(min(L, n - k)) / (.004 * SR))) * r.uniform(.5, 1)
        t += r.uniform(.6, 1.4) / np.interp(t / d, [0, .5, 1], bub)
    f = curve(d, pts) * (1 + .1 * rough * np.interp(np.arange(n), np.arange(0, n + 2400, 2400), r.standard_normal(len(np.arange(0, n + 2400, 2400)))))
    y = formants(ex, [(f, 45, 0), (f * 2.1, 90, -6), (f * 3.3, 160, -14)]); ph = np.cumsum(f) / SR
    return nrm(np.tanh(nrm(y, .05) * .9)) + .35 * np.sin(2 * np.pi * ph) * np.sqrt(uniform_filter1d(nrm(y) ** 2, int(.02 * SR)))

# ————————————————— objects —————————————————
def cork(f, key): d = .16; return modal(d, [(f, 0, .03), (f * 2.2, -12, .012)]) * curve(d, [(0, 1), (d, .2)]) + .25 * bp(noise(d, key), 900, 3000) * exp_(d, .004)
def pop(f0, f1, d=.12): f = curve(d, [(0, f0), (d, f1)]); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * exp_(d, d * .4), .002, .03)
def rub(i, dur=.45, semi=0): a = [(.32, .85), (1.35, 1.9), (2.52, 3.1), (3.48, 3.78), (4.5, 4.85), (5.02, 5.5), (5.85, 6.15), (6.35, 6.8), (7.12, 7.5), (7.85, 8.35)][i % 10]; return cut('1104', *a, .03, .08, semi)
def flap(i=0, semi=0): f, a, b = [('1787', .15, 1.1), ('1788', .05, .75), ('1789', .25, 1.2), ('1789', 1.2, 2.6)][i % 4]; return cut(f, a, b, .01, .15, semi)
def whoosh(d, f0, f1, key, q=.6, peak=.55): n = noise(d, key); f = curve(d, [(0, f0), (d * peak, f1), (d, f0 * .8)]); return formants(n, [(f, f0 * q, 0), (f * 1.8, f0 * q * 2, -9)]) * curve(d, [(0, 0), (d * peak, 1), (d, 0)]) ** 2
def creak(d, f0, key, reson=(620, 1350, 2500), am=0):
    f = curve(d, f0); g = glottis(f, key, .25, .05, .3); y = formants(g, [(r_, r_ * .09, -4 * i) for i, r_ in enumerate(reson)]); return y * (1 if not am else (.6 + .4 * np.sin(2 * np.pi * am * tt(d))))
def tick(which, big=True):
    a = [(.17, .42), (1.01, 1.3)][which]; x = nrm(cut('1567', *a, .002, .12)); d = .5; p = 1 if which == 0 else .84
    brass = modal(d, [(523 * p, -8, .06), (1046 * p, -9, .07), (1568 * p, -12, .06), (2637 * p, -14, .045), (4186 * p, -20, .03)], .0003)
    c = nrm(cut('1372', *[(.05, .16), (.36, .46)][which], .002, .04))
    return mixdown([(0, x, .8), (0, brass, .9 if big else .5), (0, c, .5 if big else .7)], .55)
def ltick(w): return lp(tick(w, False), 5200)
def chimes(t0, t1, key, dens, level, pan=0., space='yard', scale=(74, 78, 81, 86, 83, 90), fall=0, maxd=2.4):
    r = rng(key); t = t0; ts = []
    while t < t1:
        m = scale[r.integers(len(scale))] + 0; f = 440 * st(m - 69); v = r.uniform(.45, 1); d = maxd
        x = modal(d, [(f, 0, .75), (f * 1.003, -7, .6), (f * 2.76, -9, .28), (f * 5.4, -18, .1), (f * .5, -26, .4)], .0008)
        P(t, fade(x, 0, .4), level + 20 * np.log10(v), pan + r.uniform(-.35, .35), space, -14, thr=.2); ts.append(t); t += r.exponential(1 / dens) + .05
    return ts
def steps(ts, src, level, key, space='kit', pan0=0, pan1=0, semi=(0, 0), low=None, send=-13):
    h = hits(*src); r = rng(key); ts = list(ts)
    for i, t in enumerate(ts):
        x = h[r.integers(len(h))]; x = warp(x, r.uniform(*semi)) if semi != (0, 0) else x; x = lp(x, low) if low else x
        P(t, x, level + r.uniform(-2.5, 1.5), np.interp(i, [0, max(1, len(ts) - 1)], [pan0, pan1]), space, send, thr=.35)
    return ts
SLIP = ('0373', .55, .32); TILE = ('0179', 1.0, .4); BARE = ('0181', .5, .3); CON = ('0514', .3, .28); PAN_ = ('2956', .2, .28); SPOON = ('1196', .5, .5); BAG = ('0576', .6, .35)
def shh(d, key): n = noise(d, key); return (bp(n, 2300, 5200, 2) + .5 * bp(n, 5200, 8500, 1) + .15 * bp(n, 900, 2000, 1)) * curve(d, [(0, 0), (.05, .9), (d * .55, 1), (d, 0)])
def lens(space='kit', t=0): P(t, nrm(cut('3022', .33, 1.1, .002, .1)), -19, .1, space, -12, duck=.5, thr=.15)
def flash(t, space):
    sh = nrm(cut('2394', .0, .34, .001, .06)); pf = lp(noise(.7, f'fl{t}'), 3800, 1) * exp_(.7, .055); ch = np.sin(2 * np.pi * np.cumsum(curve(1.6, [(0, 5200), (1.6, 8600)])) / SR) * curve(1.6, [(0, 0), (.2, .12), (1.6, 0)])
    P(t, mixdown([(0, sh, 1), (.004, nrm(pf), .75), (.006, modal(.5, [(110, 0, .07), (232, -4, .05)]), .5), (.12, ch, .22)]), -13, 0, space, -10, duck=1, thr=.2)
def bikewheel(t0, t1, level, stop=None):
    d = t1 - t0; x = nrm(fade(seg('0140', 6, d), .5, .15)); r = rng('spoke'); it = [(0, lp(x, 7000), .5)]; t = 0; ts = []; h = hits('2655', .15, .05)
    while t < d - .05: it.append((t, h[r.integers(len(h))], .8 * r.uniform(.6, 1))); ts.append(t0 + t); t += np.interp(t / d, [0, .85, 1], [.105, .1, .13]) * r.uniform(.96, 1.04)
    g = lp(noise(d, 'gravel'), 1400, 1) * (.7 + .3 * np.sin(2 * np.pi * 2.1 * tt(d))); it.append((0, nrm(g), .35))
    y = mixdown(it, d); P(t0, fade(y * curve(d, [(0, .55), (d, 1)]), .12, .05), level, 0, 'yard', -16, at='start'); return ts

# ================================================================= the film
def build():
    # ---- 0-50 birth
    lpw = lambda x: lp(lp(x, 900, 1), 1500, 2)
    for t0, k in ((1.8, 0), (412.5, 1)):
        for j in (0, .4): P(t0 + j, lpw(tap(j > 0) + 0), -19, -.2, 'womb', -6, duck=.5, thr=.25)
    for t0 in (3.4, 415.0): P(t0, lpw(bell(key='w')) + .0, -17, .2, 'womb', -5, duck=.6, thr=.12)
    sn = hits('0784', 1.0, .3)
    for t, i, g in ((6.2, 0, -25), (7.1, 2, -24), (7.32, 1, -30)): P(t, warp(sn[i], 7), g, -.05, 'hosp', -14)
    for t, f in ((8.0, 587.3), (8.6, 880)): P(t, cork(f, f'ear{t}'), -19, -.3 if t < 8.3 else .3, 'hosp', -14); P(t + .03, rub(3, semi=6), -36, 0, 'hosp', -14)
    cry('cry_1', 11.6, 30.0, [(11.6, '0962', 1.87, 7.96, 0), (18.0, '0962', 9.43, 11.41, -3), (20.55, '0963', 15.71, 17.0, 5), (22.75, '0963', 18.0, 18.35, 9), (24.0, '0963', 83.52, 84.62, 5), (26.0, '0963', 86.71, 88.72, 5), (28.7, '0881', 11.86, 12.0, 14)],
        'hosp', -19, -13, gain=[(11.6, 0), (17.5, -1), (19, -6), (22, -11), (26, -16), (30, -22)])
    dj = mixdown([(0, nrm(cut('3051', .2, .8, .004, .2)), .45), (.0, nrm(rub(1)), .5), (.02, nrm(gasp(.28, 'dj')), .5), (.42, hits(*BAG)[2], .9), (.55, hits(*SLIP)[3], .5)])
    P(12.4, dj, -21, .3, 'hosp', -12, at='start')
    for i, t in enumerate((15.6, 16.0, 16.35, 17.1, 17.5, 18.3)): P(t, [nrm(cut('2817', .0, .15)), hits('1674', 1.2, .5)[0], nrm(cut('0445', 1.0, 1.5)), hits('1674', 1.2, .5)[2], nrm(cut('0445', 3.65, 3.95)), nrm(cut('3022', .85, 1.1))][i], -23 + (i == 0) * 2, .25, 'hosp', -13)
    steps((18.8, 19.35, 19.9, 20.4, 20.8, 21.15, 21.45), TILE, -29, 'back', 'hosp', .2, .5)
    P(21.7, nrm(cut('2817', .55, .8)), -24, .2, 'hosp', -12); flash(22.5, 'hosp')
    P(24.3, nrm(cut('0785', 1.3, 1.95, .01, .15)), -26, 0, 'hosp', -14); P(24.62, nrm(cut('0164', .05, .5)), -28, .1, 'hosp', -14)
    mom('mom_giggle@25.5', 25.5, 27, 'hi', 345, -21, 'g1', .55, .5, .185, [(25.5, 5, .9), (26.75, 3, .55)], 'hosp')
    P(30.5, mixdown([(0, pop(520, 900, .09), .5), (.0, nrm(cut('2196', .04, .2)), .35), (.02, modal(1.2, [(1760, -8, .3), (2637, -14, .2)]), .5)]), -23, 0, 'hosp', -10)
    for k in range(3): P(31.6 + k * .8, rub(k, semi=-3), -38, 0, 'hosp', -14)
    # tower
    P(41.0, creak(.7, [(0, 60), (.7, 85)], 'tw1', (420, 900, 1700)), -36, -.3, 'hall', -10)
    P(45.0, whoosh(1.1, 420, 1500, 'wh', .5, .4), -21, 0, 'hall', -12, thr=.35); P(45.0, whoosh(.6, 1800, 4200, 'wh2', .4, .3), -30, .2, 'hall', -12, thr=.35)
    P(50.4, mixdown([(0, modal(5, [(587.3, 0, 1.6), (589, -6, 1.4), (1174.7, -5, 1.1), (1762, -12, .7), (2820, -18, .4)]), 1), (0, bell(.45), .7)]), -20, 0, 'hall', -7, thr=.1, duck=.4)
    # ---- 57-108 coming home
    loop('bike_wheel_loop@57.5', bikewheel(57.5, 65.0, -25)); loop('bike_ticks_settle', [])
    P(65.0, mixdown([(0, hits(*BAG)[0], .8), (0, modal(.3, [(98, 0, .05), (196, -3, .06), (410, -6, .03)]), .9), (.05, nrm(cut('0445', 6.2, 6.7)), .3), (.16, hits(*BAG)[3], .45)]), -18, 0, 'yard', -14, duck=.6, thr=.25)
    P(65.2, bell(1.), -13.5, .12, 'yard', -10, duck=1, thr=.06); P(65.0 + .9, nrm(cut('0445', 12.4, 12.9)), -36, .1, 'yard', -14)
    bab = nrm(fade(soften(smp('0889'))[int(43.55 * SR):int(44.2 * SR)], .02, .1)); P(69.5, bab, -27, 0, 'yard', -14, thr=.2); envcue('baby_stir@69.5', 'coo', 69.5 - onset(bab, .2) / SR, bab); P(69.9, rub(6), -34, 0, 'yard', -14)
    P(72.4, mixdown([(0, modal(1.4, [(392, 0, .3), (415, -4, .28), (784, -8, .2)]) + 0, .5), (0, hits(*BAG)[5], .4)]), -23, 0, 'yard', -10)
    P(79.0, mixdown([(0, flap(0, 4), 1 / lev(flap(0, 4))), (.0, nrm(whoosh(.35, 900, 2600, 'cw')), .5)]), -19, .1, 'yard', -14, at='start' if 0 else 'onset', thr=.25)
    for i, t in enumerate((80.5, 82.2, 83.8)): P(t, mixdown([(0, nrm(rub(i)), .9), (.05, nrm(flap(1, 2)), .5), (.4, nrm(rub(i + 4)), .5)]), -22, -.15 + .15 * i, 'yard', -14, thr=.3)
    P(85.0, mixdown([(0, nrm(creak(.32, [(0, 260), (.2, 420), (.32, 380)], 'kn', (900, 1900, 3200))), .55), (.02, nrm(cut('0865', 5.42, 5.7)), .6), (.42, nrm(creak(.2, [(0, 330), (.2, 520)], 'kn2', (1000, 2100, 3400))), .4)]), -22, .1, 'yard', -14, thr=.2)
    def church(t, level, muf=None, space='city', send=-8, soft=0):
        x = nrm(warp(smp('0830')[int(0 * SR):int(9 * SR)], 0), .05); y = modal(6, [(293.7, -4, 2.2), (587.3, 0, 1.7), (698.5, -9, 1.2), (881, -6, 1.1), (1174.7, -5, .9), (1760, -14, .5), (2349, -16, .35), (146.8, -10, 2.8)], .002) / 2
        y = lp(y, muf, 2) if muf else lp(y, 3800 - 1200 * soft, 1); P(t, fade(y, .0, 1.), level, -.1, space, send, duck=.6, thr=.1)
    church(87.2, -18, space='yard', send=-6)
    P(88.2, mixdown([(0, nrm(flap(2, -5)), 1), (.35, nrm(flap(3, -4)), .8), (.2, nrm(lp(rub(2, semi=-7), 2500)), .8), (1.2, nrm(rub(9, semi=-6)), .6)]), -19, 0, 'yard', -11, thr=.25)
    church(90.6, -22, muf=420, space='yard', send=-10); P(90.62, lp(hits(*BAG)[4], 500), -26, 0, 'yard', -12)
    # tiptoe: 4 grandparents + parents on brick, on the music grid (0.5 s)
    ts = steps(np.arange(93.5, 100.01, .5), ('0514', .3, .22), -27, 'tip', 'yard', -.4, .4, (1, 5), 4200); loop('tiptoe_loop@93.5', ts)
    steps(np.arange(93.75, 100.0, 1.0), ('0179', 1.0, .3), -34, 'tip2', 'yard', -.3, .5, (4, 8))
    P(103.0, nrm(cut('3207', .12, 2.35, .004, .2)), -18, .2, 'yard', -12, duck=.6, thr=.2)
    P(105.5, mixdown([(0, nrm(cut('3205', .12, 1.0, .004, .2)), .5), (0, nrm(cut('0538', 3.3, 3.6)), .6), (.75, nrm(gasp(.4, 'dl')), .35), (1.35, hits(*BAG)[6], .4)]), -24, .2, 'yard', -13, thr=.15)
    # ---- 108-130 kitchen welcome
    inh = sum(nrm(gasp(.9, f'inh{i}', i - 1)) for i in range(4)); P(108.8, inh, -24, 0, 'kit', -12, thr=.12)
    y = crowd(.36, 'yell', FAM, [(0, 0), (.02, 1), (.31, 1), (.335, 0), (.36, 0)], [(0, .92), (.1, 1.12), (.36, 1.2)], .3); P(110.2, lp(y, 6500), -15.5, 0, 'kit', -10, thr=.2, duck=.8); envcue('family_yell_cut@110.2', 'yell', 110.2, y)
    P(110.55, sum(nrm(rub(i)) for i in (3, 6)), -36, 0, 'kit', -13)
    P(112.0, shh(1.05, 'shh'), -20, .05, 'kit', -13, thr=.3); loop('shh', [112.0])
    P(114.0, modal(.5, [(2093, 0, .03), (3520, -6, .05), (5900, -10, .03)], .0004), -31, -.2, 'kit', -8); P(114.35, nrm(cut('0785', 6.3, 6.45)), -44, -.2)
    ya = voice(1.7, [(0, 430), (.35, 560), (.8, 520), (1.7, 330)], [(0, 0), (.3, .35), (.6, 1), (1.05, .7), (1.7, 0)], [([(0, 500), (.6, 1050), (1.1, 900), (1.7, 420)], 130, 0), ([(0, 1900), (.6, 1900), (1.7, 1500)], 200, -7), (3900, 300, -14)], .55, 'yawn', .7, 2600, (5.5, .12))
    yx = mixdown([(0, nrm(gasp(.8, 'yin', 2)), .3), (.62, nrm(ya), 1), (2.3, nrm(cut('0231', 2.72, 3.25, .02, .2)) if 0 else pop(420, 300, .06), .12)])
    P(124.6, yx, -22, 0, 'kit', -13, thr=.1, duck=.6); envcue('baby_yawn@124.6', 'yawn', 124.6, yx)
    aw = crowd(1.5, 'aww', FAM, [(0, 0), (.15, .8), (.5, 1), (1.5, 0)], [(0, 1.02), (.3, 1.12), (1.5, .8)], .75, lambda s: [(560 * s, 110, 0), (900 * s, 120, -5), (2500 * s, 260, -20)]); P(126.4, lp(aw, 3600), -23, 0, 'kit', -11, thr=.15); envcue('aww_breath@126.4', 'breath', 126.4, aw)
    P(128.0, tick(0), -12, -.05, 'kit', -7, duck=1, thr=.2); P(129.0, tick(1), -12, .05, 'kit', -7, duck=1, thr=.2)
    for i in range(6): P(130 + i, tick(i % 2), -14.5 + (i < 4), 0, 'kit', -9, duck=.8, thr=.2)
    loop('clock_loop_loud@130', range(128, 136))
    P(136.0, mixdown([(0, hits(*BAG)[1], .5), (0, nrm(lp(tick(0), 900)), .7), (0, modal(.8, [(523, -3, .06), (1046, -8, .12), (1570, -14, .08)]), .5), (.03, nrm(cut('0865', 2.0, 2.2)), .3)]), -18, .05, 'kit', -9, duck=.6, thr=.2)
    P(136.6, sum(nrm(exhale(.7, f'phew{i}')) for i in range(2)), -34)
    ch = [138.0 + k * 1. + o for k in range(5) for o in (0, .25, .5, .75)]; r = rng('chuff')
    for i, t in enumerate(ch): P(t, bp(noise(.13, f'ch{i}'), 700 + 200 * (i % 4 == 0), 3200) * curve(.13, [(0, 0), (.012, 1), (.13, 0)]), -29 - (0, 6, 3, 6)[i % 4], .25, 'kit', -14)
    loop('conduct_chuff@138', ch); P(142.3, nrm(shh(.3, 'cf')), -40)
    P(144.5, mixdown([(0, nrm(cut('3207', 2.75, 5.8, .01, .15)), .9), (0, nrm(cut('0538', 3.3, 3.5)), .35)]), -21, .15, 'kit', -11, at='onset', duck=.5, thr=.15)
    steps((146.8, 147.05, 147.3, 147.55, 147.8), SLIP, -22, 'rush', 'kit', -.5, .1)
    P(148.0, mixdown([(0, hits(*BAG)[4], .9), (0, nrm(rub(4)), .5), (.01, modal(1.2, [(220, -4, .12), (523, -7, .25), (784, -11, .2), (1175, -14, .2)]), .6), (.18, nrm(cut('3205', 1.75, 2.1)), .3)]), -17, .1, 'kit', -10, duck=.7, thr=.2)
    P(151.0, mixdown([(0, pop(440, 660, .07), .7), (.13, pop(587, 880, .09), .8)]), -26, .1, 'kit', -11, thr=.2)
    # sewing machine rebuilt stitch by stitch from a real one
    def stitch(i): h = hits('1115', .19, .17, -12); return h[(i * 7) % len(h)]
    def sew(ts, level, soft=False, pan=-.35, bed=-14):
        ts = list(ts)
        for i, t in enumerate(ts): x = hp(stitch(i), 350); x = lp(x, 3800) if soft else x; P(t, x, level - (0 if i % 3 == 0 else 2.5), pan, 'kit', -14, thr=.3)
        return ts
    s1 = sew(np.arange(156.0, 158.95, 1 / 6), -20); loop('sewing_loop@156', s1); m = nrm(cut('1116', 2, 5.05, .15, .05)); P(156.0, lp(m, 1200), -31, -.35, 'kit', -16, at='start')
    P(159.0, mixdown([(0, stitch(3), .9), (0, hits(*BAG)[2], .5), (.02, nrm(cut('1116', 9.9, 10.5, .01, .2)), .45), (.05, modal(.5, [(880, -8, .08), (1320, -12, .06)]), .4)]), -19, -.35, 'kit', -10, duck=.6, thr=.25)
    P(161.0, pop(700, 1100, .05), -34, -.3)
    # button: rolling (rate falls), slow fall, needle-tip catch
    d = 2.9; rt = curve(d, [(0, 11), (2.2, 7), (2.9, 3.5)]); ph = np.cumsum(rt) / SR; w = bp(noise(d, 'roll'), 900, 3600) * (.35 + .65 * np.maximum(0, np.sin(2 * np.pi * ph)) ** 2) * curve(d, [(0, 0), (.02, 1), (2, .7), (d, .35)])
    it = [(0, nrm(w), .55), (0, modal(.2, [(1800, 0, .02), (3150, -4, .018), (5200, -9, .01)]), .9)]; rr = rng('rt')
    for k in range(1, int(ph[-1] * 2)): it.append((np.searchsorted(ph, k / 2) / SR, modal(.08, [(1750 * rr.uniform(.97, 1.03), 0, .012), (3100, -5, .01), (4900, -10, .006)], .0003), .28))
    P(162.6, mixdown(it), -24, -.3, 'kit', -13, at='start'); loop('button_roll@162.6', [162.6 + t for t, _, _ in it[2:]])
    P(165.5, whoosh(2.3, 1500, 700, 'fall', .35, .12) + .0, -31, -.1, 'hall', -10, thr=.3); P(165.5, modal(1.5, [(2093, -3, .35), (3136, -8, .3)]), -33, -.1, 'hall', -6)
    P(168.0, mixdown([(0, cork(660, 'nc'), .8), (0, modal(.8, [(2637, -8, .16), (3951, -14, .1)]), .35), (.01, nrm(rub(8)), .3)]), -20, .05, 'kit', -11, duck=.5, thr=.25)
    ex = sum(nrm(exhale(2.2, f'ex{i}')) * .8 for i in range(4)) + lp(crowd(2.2, 'exv', FAM, [(0, 0), (.2, 1), (1.3, .3), (2.2, 0)], [(0, 1), (2.2, .72)], .8, lambda s: [(480 * s, 110, 0), (860 * s, 130, -6)]), 2200) * .3
    P(171.0, ex, -23, 0, 'kit', -11, thr=.25); envcue('group_exhale@171', 'breath', 171.0, ex)
    for k in range(4): P(173.6 + k * .75, rub(k, semi=3), -36, -.2, 'kit', -14)
    # ---- 180-232 the rooster, the mouse, the city
    ts = chimes(180.0, 183.95, 'ch1', 4.2, -21, .2); P(180.0, modal(2, [(1174.7, 0, .7), (3240, -9, .3)]), -21, .1, 'yard', -13); loop('chimes_loop@180', [180.0] + ts)
    P(184.0, mixdown([(0, lp(nrm(cut('2687', 5.15, 5.7, .002, .1)), 2500), .6), (0, nrm(flap(2, 2)), .8), (0, hits(*BAG)[0], .6), (.15, nrm(rub(2)), .5)]), -19, .2, 'yard', -13, duck=.6, thr=.2)
    P(186.5, mixdown([(0, nrm(gasp(1.9, 'chest', -1)), 1), (.2, nrm(rub(9, semi=-3)), .35), (1.1, nrm(creak(.9, [(0, 120), (.9, 210)], 'chc', (500, 1100, 2100))), .22)]), -22, .1, 'yard', -14, at='start')
    cw = np.concatenate([smp('0440')[int(.19 * SR):int(.46 * SR)]]); ck = warp(smp('0955')[int(.26 * SR):int(.9 * SR)], curve(.55, [(0, 1), (.14, 3), (.22, 9), (.34, 2), (.55, -9)]))
    ck = mixdown([(0, nrm(fade(cw, .003, .03)), .75), (.26, nrm(fade(ck[:int(.42 * SR)], .006, .12)) * curve(.42, [(0, 1), (.16, 1), (.24, .35), (.42, .1)]), .8), (.56, nrm(cork(300, 'gl')), .5)])
    P(191.0, lp(ck, 6000), -17, .1, 'yard', -13, duck=.9, thr=.2); envcue('crow_choke@191', 'voice', 191.0, ck)
    P(193.0, nrm(gasp(2.4, 'ch3', -1)), -30, .1, 'yard', -14); P(194.6, creak(1.2, [(0, 140), (1.2, 330)], 'chc2', (600, 1300, 2300)), -33, .1, 'yard', -14)
    d = 1.75; sq = voice(d, [(0, 620), (.12, 980), (.5, 860), (.8, 1180), (1.2, 760), (d, 420)], [(0, 0), (.02, 1), (.9, .75), (1.3, .5), (d, 0)], [(1500, 400, 0), (2900, 600, -4)], .5, 'ball', .35, 3800, (17, .7)); air = nrm(fade(seg('1486', 3, d), .02, .5)) * curve(d, [(0, .4), (.8, .7), (d, .1)])
    P(198.0, mixdown([(0, nrm(sq), .8), (0, shelf(air, 4000, -8), .45), (1.62, nrm(flap(1, 5)), .3)]), -21, .1, 'yard', -14, duck=.7, thr=.25); envcue('balloon_squeak@198', 'voice', 198.0, sq)
    P(200.0, mixdown([(0, hits('0538', .6, .3)[0], .7), (0, cork(440, 'sg'), .8), (.03, creak(.25, [(0, 200), (.25, 160)], 'sgc'), .3)]), -19, .15, 'yard', -14, thr=.2)
    pt = [202.5 + i * .125 for i in range(44) if i % 16 not in (13, 14, 15)]; steps(pt, BARE, -27, 'pat', 'kit', -.5, .5, (6, 10), None, -15); loop('patter_steps@202.5', pt)
    P(212.0, mixdown([(0, warp(hits(*PAN_)[2], 3), .25), (0, nrm(whoosh(.2, 1500, 800, 'ld')), .5), (.0, modal(.5, [(1174.7, -4, .12), (2990, -9, .08)]), .5)]), -25, .3, 'kit', -10, thr=.2)
    P(208.2, warp(hits(*PAN_)[1], 2), -27, .3); steps((209.2, 209.45, 209.7, 210.2), BARE, -30, 'pat2', 'kit', .2, .3, (6, 10))
    lid = lambda v: nrm(cut('0379', .012, .45, .001, .15)); rl = rng('lid'); t = 213.5; ts = []
    while t < 215.95: ts.append(t); P(t, warp(lid(0), rl.uniform(-1.2, 1.2)), -22 + 3 * np.sin((t - 213.5) * 2) + rl.uniform(-4, 0), .3 + rl.uniform(-.1, .1), 'kit', -13, thr=.3); t += rl.uniform(.075, .15) * (1.25 - .3 * np.sin((t - 213.5) * 2.2))
    loop('lid_rattle@213.5', ts); st_ = nrm(cut('0492', 1, 3.6, .1, .1)); P(213.5, st_, -33, .3, at='start')
    P(216.0, mixdown([(0, lp(lid(0), 1500), .7), (0, hits(*BAG)[7], .7), (.0, modal(.3, [(180, 0, .05), (360, -5, .04)]), .5), (.25, nrm(exhale(.6, 'ls')), .12)]), -18, .3, 'kit', -11, duck=.5, thr=.2)
    tr = nrm(seg('3539', 9, 4.2), .2); P(219.0, fade(lp(tr * curve(4.2, [(0, 1), (1.5, .5), (4.2, 0)]), 2600), .08, 1), -25, -.4, 'city', -12, at='start'); P(219.0, bell(.3, 2.0) + 0, -36, -.4, 'city', -8, thr=.05); steps((219.9, 220.4, 220.9, 221.4), ('1515', .7, .3), -33, 'tramfeet', 'city', -.4, -.1)
    fo = seg('1081', 5, 4.2); P(223.0, fade(nrm(fo, .2) * curve(4.2, [(0, 1), (.7, .75), (1.6, .25), (4.2, .0)]), .05, .8), -26, .3, 'city', -13, at='start')
    for k, t in enumerate((225.2, 226.1, 227.4)): P(t, pop(900 - 80 * k, 1500 - 100 * k, .05), -34 - 2 * k, .3, 'city', -8)
    P(229.0, mixdown([(0, nrm(cut('0840', .05, .7, .005, .3)), 1), (.75, nrm(cut('0840', .05, .3, .005, .1)), .4)]), -25, 0, 'city', -11, thr=.25)
    # ---- 232-262 SILENCE: only tiptoes, a floorboard, a wobble
    ts = [240.5, 241.6, 242.7, 243.8, 244.9, 246.2, 247.5, 248.8, 250.2, 251.4, 252.9, 254.3, 255.7]; steps(ts, ('0181', .5, .3), -45, 'soft', 'kit', -.5, .2, (-1, 2), 2600, -18); loop('tiptoe_soft@240.5', ts)
    P(251.5, nrm(cut('3055', .1, .85, .01, .12)), -40, 0, 'kit', -13, thr=.25)
    P(258.0, mixdown([(0, nrm(rub(1, semi=-2)), .9), (.9, nrm(rub(5)), .7), (1.9, nrm(rub(7, semi=1)), .6), (.3, nrm(gasp(.5, 'wb')), .25), (2.9, nrm(rub(3)), .4)]), -42, .1, 'kit', -17, thr=.25)
    # ---- the belly
    g1 = mixdown([(0, nrm(gurgle(1.0, 'b1', [(0, 210), (.12, 330), (.3, 520), (.5, 260), (.75, 390), (1., 180)], [24, 34, 16])) * curve(1., [(0, 1), (.7, .8), (1, 0)]), 1), (0, nrm(warp(cut('1281', .0, .74, .003, .1), -2)), .8), (.62, nrm(cut('1280', .15, 1.6, .02, .4)), .35)])
    P(262.5, g1, -12.5, .1, 'kit', -11, duck=1, thr=.2); envcue('belly@262.5', 'belly', 262.5, g1)
    for t, f, p in ((268., 523.3, .3), (269.6, 440, -.3), (271.2, 349.2, .1), (272.8, 659.3, .35)): P(t, mixdown([(0, cork(f, f'eb{t}'), 1), (.09, cork(f * 1.335, f'eb2{t}'), .7)]), -25, p, 'kit', -11, thr=.25)
    P(274.6, mixdown([(k * .012, cork(f, f'ea{f}'), .7) for k, f in enumerate((349.2, 440, 523.3, 659.3))] + [(.1, nrm(rub(4)), .3)]), -21, 0, 'kit', -11, thr=.25)
    P(276.6, rub(3), -34); P(278.4, rub(6), -35)
    g2 = mixdown([(0, nrm(gurgle(2.9, 'b2', [(0, 180), (.4, 300), (.8, 210), (1.3, 420), (1.7, 250), (2.2, 330), (2.6, 560), (2.9, 700)], [18, 30, 13])) * curve(2.9, [(0, .8), (.4, 1), (2.5, .8), (2.9, 0)]), 1), (0, nrm(warp(cut('3177', .16, 3.3, .005, .4), 4)), .75), (1.2, nrm(cut('1280', .15, 1.9, .05, .4)), .4)])
    P(281.0, g2, -14, .1, 'kit', -11, duck=1, thr=.2); envcue('belly@281', 'belly', 281.0, g2)
    # mother holds her laugh, then the real soft one
    mom('mom_hold_laugh@285', 285, 293, 'hm', 285, -25, 'h1', .55, .75, .21, [(285.0, 3, .6), (286.6, 4, .75), (288.5, 5, .9), (290.5, 6, 1.), (292.2, 3, .55)])
    for t in (286.35, 288.2, 290.15): P(t, gasp(.22, f'sn{t}', 2), -36, .1)
    P(295.0, mixdown([(0, modal(1.6, [(1760, 0, .35), (1766, -6, .3), (3520, -12, .15)]), .8), (0, pop(700, 1300, .06), .3)]), -24, 0, 'kit', -8, thr=.2)
    P(295.25, sum(nrm(rub(i)) for i in (3, 6)), -38)
    mom('mom_soft_laugh@303.5', 303.5, 309, 'hm', 300, -21, 'l1', .7, .5, .23, [(303.5, 4, .8), (305.2, 5, 1.), (307.3, 4, .7)])
    mom('mom_soft_laugh@317', 317, 320, 'hm', 295, -22, 'l2', .7, .5, .23, [(317.0, 4, .85), (318.6, 4, .7)])
    for t in (313.5, 321.0): P(t, rub(int(t) % 5, semi=5), -37, 0)
    w = np.concatenate([nrm(soften(cut('0963', 16.52, 17.08, .03, .1))) * .7, np.zeros(int(.5 * SR)), nrm(soften(cut('0963', 17.55, 18.42, .05, .1))), np.zeros(int(.35 * SR)), nrm(soften(cut('0963', 83.48, 84.0, .03, .1))) * .9]); P(325.0, w, -25, 0, 'kit', -14, thr=.2, duck=.4); envcue('baby_whimper@325', 'whimper', 325.0, w)
    cry('cry_2', 328.0, 358.0, [(328.0, '0963', 18.78, 21.97, 2), (332.2, '0963', 22.36, 23.62, 2), (334.3, '0963', 28.85, 30.3, 1), (336.4, '0962', 15.61, 17.11, -2), (338.4, '0963', .89, 4.29, 0), (342.5, '0963', 7.7, 8.91, 0), (344.5, '0963', 10.3, 12.76, 0), (347.7, '0962', 16.57, 19.77, -1), (351.7, '0962', 20.2, 22.53, 0), (354.95, '0962', 27.35, 29.47, -2)],
        'kit', -18.5, -14, gain=[(328, -7), (332, -4), (338, -3), (339, 0), (345, -1), (350, -4), (354, -10), (356, -18), (358, -36)])
    # silly mime: tiny props under the cry
    MM = [(333.0, 'rattle'), (334.6, 'pop'), (335.6, 'spoon'), (336.8, 'boing'), (338.0, 'rattle'), (339.4, 'flap'), (340.5, 'pop'), (341.5, 'spoon'), (342.3, 'boing'), (343.4, 'fall')]
    for i, (t, k) in enumerate(MM):
        x = dict(rattle=lambda: mixdown([(j * .11, hits('0082', .2, .12)[j], .7) for j in range(5)]), pop=lambda: mixdown([(0, pop(300, 900, .1), 1), (.16, pop(380, 1100, .09), .8)]), spoon=lambda: mixdown([(0, hits(*SPOON)[0], .8), (.14, warp(hits(*SPOON)[1], 3), .7), (.28, warp(hits(*SPOON)[2], 5), .8)]),
                 boing=lambda: fade(np.sin(2 * np.pi * np.cumsum(190 * (1 + .25 * np.sin(2 * np.pi * 9 * tt(.6)) * exp_(.6, .25)))/SR) * exp_(.6, .16) + .4 * np.sin(2 * np.pi * np.cumsum(570 * (1 + .25 * np.sin(2 * np.pi * 9 * tt(.6)) * exp_(.6, .25)))/SR) * exp_(.6, .1), .002, .1), flap=lambda: nrm(flap(0, 6)), fall=lambda: mixdown([(0, warp(hits(*PAN_)[3], 2), .6), (.12, hits(*SPOON)[3], .5), (.2, warp(hits(*PAN_)[5], 5), .4)]))[k]()
        P(t, x, -25, (-.4, .3, .45, -.2)[i % 4], 'kit', -13, thr=.25)
    loop('silly_mime@333', [t for t, _ in MM])
    P(348.0, mixdown([(0, modal(1.5, [(3520, 0, .3), (4699, -5, .25), (7040, -9, .15)]), .5), (.09, modal(1.2, [(4699, -2, .3), (5920, -8, .2)]), .4)]), -28, .1, 'mem', -8, thr=.2)
    def taps(t, level=-15, space='kit', send=-11, low=None, pan=0., key='tap', dk=1):
        for j, o in enumerate((0, .4)): x = tap(j, key); P(t + o, lp(x, low, 1) if low else x, level - .6 * j, pan, space, send, duck=dk, thr=.2)
    taps(354.5, -14, 'mem', -3)
    # ---- 358-420 memory
    r = rng('walk'); wt = np.arange(359.0, 365.01, .5); steps(wt, ('1318', .4, .3), -30, 'mw', 'porch', -.6, .0, (0, 2), 3000); loop('clasp_rattle_walk@359', wt)
    for i, t in enumerate(wt): P(t + .0, [nrm(cut('0445', a, a + .32, .004, .12)) for a in (1.02, 3.68, 4.6, 12.45, 14.05)][i % 5], -30 + r.uniform(-3, 1), -.5 + i * .04, 'porch', -12, thr=.25)
    for t in (369.0, 385.5, 390.5, 395.2): taps(t, -15, 'porch', -7, 5200, -.1)
    for t, l in ((371.5, -15), (387.0, -15), (392.0, -15), (396.6, -16)): P(t, lp(bell(1, key=f'm{t}'), 7000, 1), l, .35, 'porch', -5, duck=1, thr=.06)
    kick = lambda k: mixdown([(0, modal(.5, [(82, 0, .09), (164, -3, .07), (330, -8, .035)], .004), 1), (0, lp(hits(*BAG)[k], 900), .4)])
    P(376.0, kick(1), -18, 0, 'mem', -10, duck=.5, thr=.25); P(376.45, kick(1), -23, 0, 'mem', -10); P(377.0, gasp(.5, 'two'), -32, .1, 'porch', -10)
    P(404.0, kick(2), -14, .1, 'mem', -12, duck=.8, thr=.25)
    of = voice(.38, [(0, 210), (.05, 250), (.38, 120)], [(0, 0), (.012, 1), (.12, .8), (.38, 0)], [(480, 110, 0), (930, 140, -5), (2400, 260, -16)], .6, 'oof', .6, 2600); P(404.3, of, -18, .15, 'porch', -10, duck=.6); envcue('dad_oof@404.3', 'voice', 404.3, of)
    P(405.0, exhale(.8, 'oo2'), -34, .1, 'porch', -10); P(407.3, mixdown([(i * .19, nrm(exhale(.15, f'dl{i}')), .8 * .9 ** i) for i in range(5)]), -32, .1, 'porch', -10)
    # ---- 420-456 the cry returns; 440-452 it recedes to almost nothing
    cry('cry_3', 420.0, 456.0, [(420.0, '0962', 15.61, 19.77, 0), (425.0, '0962', 23.82, 26.21, -1), (428.4, '0962', 26.56, 28.62, -1), (431.6, '0962', 30.67, 33.6, 1), (435.6, '0962', 34.75, 37.67, 1), (439.4, '0962', 38.03, 41.87, 1), (444.2, '0962', 42.21, 45.97, 1), (448.9, '0962', 39.7, 41.87, 1), (452.95, '0963', 83.52, 85.42, 6), (455.12, '0963', 87.48, 87.93, 9)],
        'kit', -19.5, -14, gain=[(420, -14), (420.6, -3), (424, 0), (426, -3), (432, -5), (438, -10), (439.8, -26), (440, -60), (452.6, -60), (452.9, -6), (456, -10)], mouth=[(420, 0), (440, 0), (452, -2), (456, -7)])
    P(455.78, gasp(.2, 'hic', 3), -31, 0, 'kit', -14)
    P(426.0, mixdown([(i * .09, modal(2.2, [(f, 0, .5), (f * 2.01, -12, .25)]), .5 * .93 ** i) for i, f in enumerate((587.3, 740, 880, 1174.7, 1480))]), -29, .1, 'mem', -5, thr=.15)
    P(434.0, mixdown([(0, nrm(cut('0865', .05, .6)), .5), (0, nrm(rub(2, semi=-4)), .8), (.45, nrm(cut('0445', .25, .6)), .3), (.7, nrm(rub(9, semi=-3)), .7)]), -23, .1, 'kit', -13, thr=.2)
    taps(452.0, -13.5, 'kit', -8)
    # ---- 456-498 the bell answers
    P(457.5, mixdown([(0, pop(500, 1000, .06), .6), (0, nrm(rub(3, semi=7)), .4)]), -30, 0, 'kit', -11, thr=.2)
    P(462.0, gasp(.55, 'dg', 1), -22, .2, 'kit', -12, thr=.12)
    ts = steps(np.arange(465.0, 468.6, .25), SLIP, -23, 'run', 'kit', .2, .7, (0, 2)); loop('dad_run@465', ts); P(465.0, rub(6), -30, .3)
    for t in (469.5, 471.2, 472.7): P(t, mixdown([(0, nrm(rub(int(t) % 7)), .9), (.25, nrm(cut('0865', 8.2, 8.45)), .3)]), -23, .1, 'yard', -14, thr=.3)
    P(474.0, mixdown([(0, nrm(flap(2, -1)), 1), (.32, lp(hits(*BAG)[5], 1200), .6)]), -21, .1, 'yard', -14, thr=.25)
    P(478.0, bell(1., 5.5, soft=True), -14.5, .15, 'porch', -8, duck=1, thr=.06)
    c1 = nrm(fade(soften(smp('0231'))[int(2.68 * SR):int(3.32 * SR)], .03, .15)); P(485.0, c1, -24, 0, 'kit', -13, thr=.2, duck=.5); envcue('baby_coo@485', 'coo', 485.0 - onset(c1, .2) / SR, c1)
    taps(491.0, -14, 'kit', -9); P(494.0, bell(1., 5.5, soft=True), -14, .1, 'porch', -8, duck=1, thr=.06)
    c2 = nrm(fade(soften(smp('0231'))[int(17.38 * SR):int(19.35 * SR)], .02, .2)); P(495.5, c2, -23, 0, 'kit', -13, thr=.2, duck=.5); envcue('baby_coo@495.5', 'coo', 495.5 - onset(c2, .2) / SR, c2)
    # ---- 498-560 the house becomes the lullaby (6/8, dotted quarter = 1 s)
    fadeb = lambda t: np.interp(t, [499, 503, 530, 546, 556, 560], [0, 0, -2, -6, -11, -18])
    sg = [t for t in np.arange(499.0, 559.9, 1 / 3)]
    for i, t in enumerate(sg): P(t, lp(hp(stitch(i), 350), 3600), -29 - (0, 5, 4)[i % 3] + fadeb(t) + (3 if t < 506 else 0), -.4, 'kit', -13, thr=.3)
    loop('sewing_soft@499', sg)
    lg = [506.0] + [t for t in np.arange(508, 559, 2.)]
    for i, t in enumerate(lg): P(t, mixdown([(0, warp(hits(*PAN_)[i % 5], 12 * np.log2(1174.7 / 990) - (0 if i % 2 == 0 else 5)), .5), (0, modal(.7, [(1174.7 if i % 2 == 0 else 880, 0, .13), (587, -8, .08)]), .5)]), -26 + fadeb(t) + (3 if i == 0 else 0), .4, 'kit', -11, thr=.25)
    loop('ladle_tap@506', lg)
    P(512.0, nrm(rub(5)), -36, .2); cg = [t for t in np.arange(512.0, 560, 1.)]
    for i, t in enumerate(cg): P(t, ltick(i % 2), -23.5 + fadeb(t) + (3 if i < 2 else 0), .15, 'kit', -11, thr=.2)
    loop('clock_release@512', cg)
    P(518.0, modal(2.2, [(1174.7, 0, .8), (3240, -10, .3)]), -24, .5, 'yard', -11); cs = [518.0] + chimes(518.4, 523, 'cs', 2.6, -28, .4) + chimes(524, 556, 'cs2', .8, -33, .4); loop('chimes_soft@518', cs)
    x = fade(seg('3538', 1, 8), .3, 2.5) * curve(8, [(0, .5), (3, 1), (8, .3)]); P(524.0, lp(nrm(x, .2), 3500), -30, -.3, 'city', -13, at='start'); P(524.0, modal(2, [(1568, 0, .4), (1570, -4, .35), (3900, -12, .15)]), -27, -.4, 'city', -8); P(524.3, modal(2, [(1568, 0, .4), (3900, -12, .15)]), -30, -.4, 'city', -8)
    fo = nrm(seg('1081', 20, 7), .2); P(525.5, fade(fo * curve(7, [(0, .9), (1, 1), (4, .6), (7, 0)]), .03, 2), -28, .4, 'city', -14, at='start')
    P(527.0, mixdown([(0, nrm(flap(2, -5)), 1), (.4, nrm(flap(3, -4)), .7), (.1, nrm(lp(rub(2, semi=-7), 2500)), .7)]), -24, 0, 'city', -12, thr=.25); church(529.0, -20, soft=1)
    P(538.0, mixdown([(0, pop(420, 640, .09), .5), (0, nrm(rub(3, semi=6)), .6), (.03, modal(1.5, [(1480, -4, .35), (2217, -12, .2)]), .4)]), -26, 0, 'kit', -9, thr=.2)
    ss = mixdown([(0, nrm(breath(.7, [(0, 0), (.5, 1), (.7, 0)], [(900, 2200, 0), (3000, 5500, -6)], 'si')), .35), (.72, nrm(voice(1.5, [(0, 470), (.3, 430), (1.5, 300)], [(0, 0), (.12, 1), (.5, .4), (1.5, 0)], [(520, 120, 0), (1500, 200, -12), (3600, 300, -20)], .8, 'sl', .75, 1800)), .8), (.7, nrm(exhale(1.6, 'sx')), .4)])
    P(556.0, ss, -25, 0, 'kit', -11, thr=.08, duck=.4); envcue('baby_sleep_sigh@556', 'sigh', 556.0, ss)
    for i, t in enumerate((558.6,)): P(t, breath(1.4, [(0, 0), (.6, .8), (1.4, 0)], [(700, 2000, 0)], f'sb{i}'), -42)
    # ---- 560-670 the city opens
    tp = nrm(seg('3539', 5, 13), .2); P(590.0, fade(tp * curve(13, [(0, .6), (4, 1), (13, 0)]), .06, 3), -25, -.2, 'city', -13, at='start'); P(590.0, modal(2, [(1568, 0, .4), (1570, -4, .35), (3900, -12, .15)]), -26, -.3, 'city', -8)
    for i, a in enumerate((0.0, 2.9, 5.45)): P(598.0 + i * 2.4, cut('1514', a, a + 1.5, .01, .4), -25, .35, 'city', -11, at='onset', thr=.12)
    P(626.0, mixdown([(0, modal(3, [(587.3, 0, .8), (1175, -8, .5)]), .8), (.5, modal(3, [(740, 0, .8), (1480, -8, .5)]), .7), (1.0, modal(3, [(880, 0, 1.), (1760, -8, .5)]), .8)]), -29, -.2, 'dome', -4, thr=.15); steps(np.arange(627.5, 641, .37), CON, -38, 'far', 'dome', -.3, .3, (0, 3), 3000, -6)
    d = 8; bz = lp(brown(d, 'bus'), 420, 1) + .25 * bp(noise(d, 'bus2'), 500, 1800, 1); en = sum(a * np.sin(2 * np.pi * np.cumsum(curve(d, [(0, 74), (3, 82), (8, 60)]) * k) / SR) for k, a in ((1, .5), (2, .5), (3, .35), (4, .2), (6, .12))); bu = (nrm(bz, .2) * .6 + nrm(en, .2) * .5) * curve(d, [(0, .35), (3, 1), (8, 0)]); P(632.0, fade(hp(bu, 110), .12, 2), -25, 0, 'dome', -12, at='start'); P(638.4, lp(cut('1486', 5, 5.7, .02, .4), 5000), -34, .4, 'dome', -8)
    gt = list(np.arange(648.0, 660, .5))
    for i, t in enumerate(gt): P(t, mixdown([(0, ltick(i % 2), .8), (.06, hits('1674', 1.2, .4)[i % 5], .25), (0, modal(.6, [(196 * (1 if i % 2 == 0 else .89), 0, .09), (587, -10, .06)]), .5)]), -28 + (3 if i == 0 else 0) - max(0, t - 655) * .8, .1, 'hall', -8, thr=.25)
    loop('tower_gears@648', gt)
    P(664.0, lp(bell(1, 5, True), 3000, 1), -22, -.1, 'dome', 0, duck=.8, thr=.06)
    for j, o in enumerate((0, .4)): P(667.0 + o, mixdown([(0, modal(.6, [(392 * (1 - .04 * j), 0, .045), (612, -3, .035), (1046, -7, .03), (1750, -12, .018)], .0004), 1), (0, hp(noise(.02, f'ts{j}'), 1800) * exp_(.02, .002), .2), (0, modal(1.6, [(1174.7, -20, .5)]), 1)]), -16, 0, 'hall', -6, duck=.8, thr=.25)
    # ---- 670-720 the photograph
    P(672.0, mixdown([(0, hits(*BAG)[3], .5), (0, nrm(cut('2817', .0, .15)), .7), (.35, hits('1674', 1.2, .5)[1], .5), (.95, hits('1674', 1.2, .5)[3], .5)]), -21, .3, 'kit', -12, thr=.25)
    t = 674.0; ts = []
    while t < 689.95: ts.append(t); P(t, hp(hits('0082', .2, .12)[len(ts) % 20], 250), -23 + 3 * (t > 686), .3, 'kit', -12, thr=.3); t += np.interp(t, [674, 680, 686, 690], [.5, .34, .2, .09])
    loop('timer_loop@674', ts)
    ts = steps(np.arange(679.0, 682.6, .2), SLIP, -22, 'run2', 'kit', .5, -.1, (0, 2)); loop('dad_run@679', ts)
    P(683.0, mixdown([(0, nrm(flap(0, 4)), 1), (0, nrm(whoosh(.35, 900, 2600, 'cw2')), .5), (.35, nrm(rub(5)), .6), (.8, nrm(rub(1)), .5)]), -20, 0, 'kit', -13, thr=.25)
    sh_ = steps((687.0, 687.2, 687.35, 687.6, 687.75, 688.0, 688.2, 688.45, 688.7), SLIP, -26, 'shuf', 'kit', -.5, .5, (0, 5)); [P(t, rub(i, semi=i - 2), -30, (-.4, .4, 0)[i % 3]) for i, t in enumerate((687.0, 687.4, 687.9, 688.4))]; loop('family_shuffle@687', sh_)
    lg = []; pls = []
    for i, (f, s) in enumerate(FAM + [(300, 1.15), (165, 1.)]):
        ps = [(689.2 + .012 * i + k * (.15 + .012 * i), .1, .9 * .95 ** k) for k in range(5 if i % 2 else 6)]; x, m = giggle(f'fl{i}', ps, f * 1.25, [(650 * s, 110, 0), (1250 * s, 140, -5), (2600 * s, 220, -13)], .6, .5); lg.append((m - 689.1, nrm(x), .8)); pls += ps if i == 0 else []
    x = mixdown(lg, 1.6); P(689.2, x, -17, 0, 'kit', -11, thr=.25, duck=.5); envcue('family_laugh@689.2', 'laugh', 689.1, x, dict(pulses=[[round(t, 3), .1, round(a, 3)] for t, d_, a in pls])); flash(690.0, 'kit')
    P(693.0, nrm(cut('0785', 1.3, 1.95, .01, .15)), -26, 0, 'kit', -13); P(693.35, nrm(cut('0164', .05, .5)), -29, .1, 'kit', -13)
    taps(707.0, -14, 'kit', -8); P(709.0, bell(1., 6, soft=True), -13.5, .1, 'hall', -9, duck=1, thr=.06)
    P(712.4, mixdown([(0, modal(6, [(587.3, 0, 1.9), (588.6, -6, 1.6), (880, -7, 1.4), (1174.7, -6, 1.2), (1762, -14, .7)]), 1)]), -22, 0, 'hall', -6, thr=.1, duck=.3)
def fireworks():
    """very far, warm: soft low bump, then a dusting of light"""
    T = (597., 600.5, 603., 648., 651., 713.5, 715.5, 717.); loop('fireworks', T)
    for i, t in enumerate(T):
        p = 1 + .08 * ((i * 3) % 5 - 2); r = rng(f'fw{i}'); b = modal(1.4, [(62 * p, -3, .22), (118 * p, 0, .2), (205 * p, -4, .13), (330 * p, -9, .08)], .012) + .5 * nrm(lp(noise(1.4, f'fw{i}'), 420, 2) * exp_(1.4, .16)) * .5
        it = [(0, b * curve(1.4, [(0, 1), (1., 1), (1.4, 0)]), 1.)]
        for k in range(26): u = .16 + r.gamma(2, .22); f = r.uniform(1800, 4200); it.append((u, modal(.12, [(f, 0, .02), (f * 1.5, -8, .012)], .001), .09 * r.uniform(.3, 1) * np.exp(-u / .9)))
        P(t, mixdown(it), (-17, -16, -17, -18, -18, -23, -23, -24)[i], (-.4, .35, -.1, .45, -.35, .4, -.4, .1)[i], 'dome', -9, thr=.3)
def brown(d, key): w = np.cumsum(noise(d, key)); w = hp(w, 30); return w / np.abs(w).max()

def cues(ev):
    beats = [float(t) for t in range(498, 561)]
    CUES.update(version=1, fps=24, dur=720,
        about='times in absolute film seconds. env[*].v = loudness/openness 0..1 at 24 fps from t0 (frame k is time t0+k/24). For cries, v = how hard the baby cries (mouth), audible = mix gain (0 in 440-452: cry seen, not heard). laughs also have pulses [t, dur, amp].',
        tempo=dict(from_=498, to=560, bpm=60, meter='6/8', beat=1.0, eighth=round(1 / 3, 6), bar=2.0, first_bar=500, beats=beats, bars=[float(t) for t in range(500, 561, 2)],
            layers=dict(grandma_dog_sewing=dict(start=499, hits=LOOPS['sewing_soft@499']), grandma_mouse_ladle=dict(start=506, hits=LOOPS['ladle_tap@506']), grandpa_monkey_clock=dict(start=512, hits=LOOPS['clock_release@512']), grandpa_rooster_chimes=dict(start=518, hits=LOOPS['chimes_soft@518']), city=dict(start=524, hits=[524, 525.5, 527, 529])),
            phrases=[dict(t=500, what='ostinato'), dict(t=508, what='theme phrase 1 (flute)'), dict(t=516, what='theme phrase 2'), dict(t=524, what='bridge, strings'), dict(t=532, what='bridge 2, tender'), dict(t=540, what='theme 1, music-box soft'), dict(t=548, what='theme 2, falling asleep'), dict(t=556, what='last chord')]),
        env=ENV, loops=LOOPS, other_tempo=[dict(from_=57, to=65, bpm=120), dict(from_=93.5, to=100, bpm=120, note='tiptoe every 0.5 s'), dict(from_=462, to=474, bpm=120), dict(from_=560, to=660, bpm=60, meter='6/8'), dict(from_=692, to=704, bpm=60, meter='6/8')])
    json.dump(CUES, open(os.path.join(HERE, 'cues.json'), 'w'), ensure_ascii=False)
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'work'), exist_ok=True); build(); fireworks(); cues(None)
    x = B.mix().astype(np.float32); np.save(os.path.join(HERE, 'work/sfx.npy'), x); np.save(os.path.join(HERE, 'work/key.npy'), B.key[::48])
    print('sfx peak', np.abs(x).max(), 'env', list(ENV))
