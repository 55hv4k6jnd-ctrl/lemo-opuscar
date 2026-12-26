"""Original score, D-major pentatonic, built around the bicycle bell (A6 flick, D6 dome). Writes work/music.npy"""
from ld import *
from core.audio import sampler as S
S.seed(20); R = rng('score'); B = {}
SECT = 'hall'
#            dB   pan  room hall
MIX = dict(flute=(0, .12, -16, -9), dan_tranh=(2.5, -.25, -14, -12), kalimba=(1, .22, -13, -13), mbira=(-2, .4, -13, -12), marimba=(3.5, -.12, -13, -15), vibraphone=(-2, .15, -15, -9), hand_chimes=(-3, .3, -16, -7),
           glockenspiel=(-9, .35, -16, -8), harp=(1, -.35, -15, -10), contrabass_pizz=(4, 0, -16, -22), cellos_pizz=(1, -.1, -12, -17), violas_pizz=(0, .2, -12, -16), violins_pizz=(0, .35, -12, -15),
           violins=(-1, .3, -18, -8), violas=(-1, -.2, -18, -9), cellos=(-1, -.1, -18, -11), contrabass=(-1, .05, -20, -16), bassoon=(1, .28, -13, -14), bassoon_stac=(2, .28, -12, -15), clarinet=(-2, -.15, -15, -11), horn=(2, -.3, -18, -7),
           woodblock=(-3, .25, -12, -16), toms=(1, -.1, -13, -13), clash=(-5, .2, -14, -11), shaker=(-8, -.3, -13, -18), frame_drum=(0, 0, -14, -12), sus_cymbal=(-9, .1, -18, -8), flute_stac=(0, .15, -13, -13))
def sect(name):
    if name not in B: B[name] = [np.zeros((N, 2), np.float32) for _ in range(3)]
    return B[name]
CUR = ['main']; USED = set(); CHOKE = []; RETUNE = {'mbira', 'contrabass_pizz', 'hand_chimes', 'violas_pizz', 'dan_tranh', 'glockenspiel'}
def place(x, t, inst, vel_db=0, pan=None, align=True):
    USED.add(inst); g, p, rm, hl = MIX[inst]; p = p if pan is None else pan; d, r, h = sect(CUR[0]); x = np.asarray(x, float) * db(g + vel_db)
    k = int(t * SR) - (min(onset(x, .3), int(.03 * SR)) if align else 0); x = x[max(0, -k):]; k = max(0, k); e = min(N, k + len(x)); x = x[:e - k]
    if e <= k: return
    y = np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.414; d[k:e] += y; r[k:e] += y * db(rm); h[k:e] += y * db(hl)
def hum(t, h=.008): return t + float(np.clip(R.normal(0, h), -.018, .018))
def n(inst, t, p, dur, vel=.6, d=0, pan=None, rel=None, att=0, h=.007, cutoff=None):
    x = S.note(inst, p, dur, float(np.clip(vel * R.uniform(.94, 1.05), .05, 1)), release=rel, attack=att)
    if inst in RETUNE:                                    # some CC0 samples sit 20-40 cents off: measure each note, pull it to pitch
        y = np.asarray(x[int(.05 * SR):int(.05 * SR) + 24000], float); y = y * np.hanning(len(y)); X = np.abs(np.fft.rfft(y, 1 << 18)); F = np.fft.rfftfreq(1 << 18, 1 / SR); f = 440 * st(p - 69); k = (F > f * .955) & (F < f * 1.047)
        if X[k].max() > .05 * X.max(): x = warp(np.asarray(x, float), -12 * np.log2(F[k][X[k].argmax()] / f))
    if inst == 'contrabass_pizz': q = np.abs(x).max() + 1e-9; x = np.tanh(2.2 * x / q) * q * .62; x = x + .5 * hp(x, 170, 1)   # harmonics so the bass speaks on a phone
    if cutoff: x = lp(x, cutoff, 1)
    place(x, max(0, hum(t, h)), inst, d, pan, align=att == 0)
def hit(inst, var, t, vel=.5, d=0, pan=None): place(S.hit(inst, var, vel), hum(t, .004), inst, d, pan)
def sao(t, p, dur, vel=.55, d=0, grace=None, fall=False, pan=None, breathy=.5):
    """bamboo flute: flute sample with scooped attack / grace slide (luyen), late vibrato and pitched breath noise"""
    L = dur + .16; x = S.note('flute', p, L + .1, vel, release=.14).astype(float); m = len(x); tm = np.arange(m) / SR
    g = np.interp(tm, [0, .09], [-.8, 0]) if grace is None else np.interp(tm, [0, .06, .14], [grace, grace, 0])
    vb = .16 * np.sin(2 * np.pi * 5.1 * tm + R.uniform(0, 6)) * np.clip((tm - .35) / .5, 0, 1); c = g + vb
    if fall: c = c - np.clip((tm - dur + .12) / .25, 0, 1) * 1.2
    x = warp(x, c); f = 440 * st(p - 69); tm = np.arange(len(x)) / SR
    e = np.sqrt(uniform_filter1d(x ** 2, 1200)); b = bp(R.standard_normal(len(x)), f * .92, f * 1.09, 1) * 1.1 + .22 * bp(R.standard_normal(len(x)), min(9000, 2.2 * f), min(15000, 5 * f), 1)
    chiff = np.exp(-tm / .035) * .9 + .22; x = x + b * e * breathy * chiff
    x = lp(x, 6500, 1) * np.minimum(1, tm / .02); x[-600:] *= np.linspace(1, 0, 600); place(x, hum(t, .006), 'flute', d, pan, align=False)
def tranh(t, p, dur=1.2, vel=.6, d=0, bend=0, pan=None):
    """dan tranh with the left-hand press (nhan) and trembling tail (rung)"""
    x = S.note('dan_tranh', p, dur, vel, release=.5).astype(float); tm = np.arange(len(x)) / SR
    if bend: x = warp(x, np.interp(tm, [0, .05, .17], [-bend, -bend, 0]) + .13 * np.sin(2 * np.pi * 5.6 * tm) * np.clip((tm - .3) / .3, 0, 1))
    place(x, hum(t, .006), 'dan_tranh', d, pan)
PENTA = [50, 52, 54, 57, 59]
def pent(lo, hi, root=0): return [m for m in range(lo, hi + 1) if (m - 2 - root) % 12 in (0, 2, 4, 7, 9)]
def gliss(t, lo, hi, dur, vel=.4, d=-3, inst='dan_tranh', down=False, root=0, ease=1.):
    ns = pent(lo, hi, root); ns = ns[::-1] if down else ns
    for i, m in enumerate(ns): n(inst, t + dur * (i / len(ns)) ** ease, m, .9, vel * (.7 + .4 * i / len(ns)), d, h=.004)
# —— theme "Hen nhau": two repeated notes (the taps) then the leap to D (the bell) ——; (unit in eighths, midi, length)
P1 = [(-2, 69, 1), (-1, 69, 1), (0, 74, 3), (3, 76, 2), (5, 74, 1), (6, 71, 3), (9, 69, 2), (11, 66, 1), (12, 69, 2), (14, 66, 1), (15, 64, 2), (17, 66, 1), (18, 69, 4)]
P2 = [(-2, 69, 1), (-1, 69, 1), (0, 74, 3), (3, 78, 2), (5, 76, 1), (6, 74, 2), (8, 71, 1), (9, 69, 3), (12, 71, 2), (14, 69, 1), (15, 66, 2), (17, 64, 1), (18, 62, 5)]
B1 = [(0, 71, 3), (3, 74, 2), (5, 71, 1), (6, 69, 3), (9, 66, 3), (12, 71, 3), (15, 74, 2), (17, 76, 1), (18, 78, 5)]
B2 = [(0, 76, 2), (2, 78, 1), (3, 76, 2), (5, 74, 1), (6, 71, 3), (9, 69, 3), (12, 74, 2), (14, 71, 1), (15, 69, 2), (17, 64, 1), (18, 62, 6)]
CH = dict(D=(38, [50, 57, 62, 66]), G=(43, [50, 55, 59, 62]), Gm7=(43, [54, 59, 62, 67]), DF=(42, [50, 57, 62, 66]), A=(45, [52, 57, 62, 64]), A7=(45, [55, 57, 61, 64]), Bm=(47, [50, 54, 59, 62]), Em=(40, [52, 55, 59, 62]), DA=(45, [50, 57, 62, 66]))
H = dict(P1=['D', 'G', 'DF', 'A'], P2=['D', 'Bm', ('Em', 'A'), 'D'], B1=['G', 'DF', 'Em', 'DA'], B2=['Bm', 'G', ('Em', 'A'), 'D'])
U = 1 / 3
MEL = dict(P1=P1, P2=P2, B1=B1, B2=B2)
def mel(t0, ph, play, tr=0, skip=(), upto=99):
    for u, m, l in MEL[ph]:
        if u in skip or u >= upto: continue
        play(t0 + u * U, m + tr, l * U, u)
def halves(ph):
    for i, c in enumerate(H[ph]):
        for j in range(2): yield i * 2 + j, CH[c if isinstance(c, str) else c[j]]
def bassline(t0, ph, vel=.5, tr=0, d=0, every=1):
    prev = None
    for b, (r, v) in halves(ph):
        r = r + tr; r = r if r >= 38 else r + 12
        if b % 2 == 0 or prev != r: n('contrabass_pizz', t0 + b, r if r < 50 else r - 12, .95, vel, d)
        elif every == 1: n('contrabass_pizz', t0 + b, (r + 7) if r + 7 < 52 else r - 5, .8, vel * .7, d - 2)
        prev = r
def arp(inst, t0, ph, vel=.4, d=0, tr=0, up=12, pat=(0, 2, 1, 3, 2, 1), mask=None):
    for b, (r, v) in halves(ph):
        for k in range(3):
            i = (b % 2) * 3 + k
            if mask and not mask[i]: continue
            m = v[pat[i]] + up + tr; n(inst, t0 + b + k * U, m, .9, vel * (1.12 if k == 0 else .85), d)
def pad(t0, ph, vel=.4, d=0, tr=0, insts=('violas', 'cellos', 'violins'), att=.45, up=0, bars=4):
    i = 0
    for c in H[ph][:bars]:
        seq = [(c, 2.)] if isinstance(c, str) else [(c[0], 1.), (c[1], 1.)]
        for cc, L in seq:
            r, v = CH[cc]; t = t0 + i; i += L
            for q, inst in enumerate(insts):
                if inst == 'cellos': n(inst, t - .08, v[0] + tr, L + .12, vel, d, att=att, rel=.7)
                elif inst == 'contrabass': n(inst, t - .05, (r if r > 40 else r + 12) - 0 + tr, L + .1, vel, d, att=.2, rel=.5)
                elif inst == 'violas': [n(inst, t - .08, m + tr + up, L + .12, vel * .9, d - 2, att=att, rel=.7, pan=p) for m, p in ((v[1], -.35), (v[2], -.05))]
                elif inst == 'violins': [n(inst, t - .08, m + tr + 12 + up, L + .12, vel * .8, d - 3, att=att, rel=.8, pan=p) for m, p in ((v[2] - 0, .2), (v[3], .5))]
                elif inst == 'horn': n(inst, t - .05, v[1] + tr, L + .1, vel, d, att=.25, rel=.7)
def chord(t, ms, dur, inst='violas', vel=.35, d=0, att=.6, rel=.8, spread=.5):
    for i, m in enumerate(ms): n(inst, t, m, dur, vel, d, pan=spread * (2 * i / max(1, len(ms) - 1) - 1), att=att, rel=rel)
def pz(t, m, vel=.55, d=0, inst=None, dur=.4): inst = inst or ('contrabass_pizz' if m < 43 else 'cellos_pizz' if m < 57 else 'violas_pizz' if m < 69 else 'violins_pizz'); n(inst, t, m, dur, vel, d, rel=.12)
# —— the four grandparents ——
def monkey(t0, t1, vel=.5, d=0, stop=True):     # train: long-short-short on marimba + brushed shaker
    t = t0; i = 0
    while t < t1 - .01:
        b = i % 16; lo = [38, 38, 45, 45, 43, 43, 45, 45][(i // 4) % 8] + 12
        m = [lo, None, lo + 12, lo + 12][i % 4]
        if m: n('marimba', t, m, .22, vel * (1 if i % 4 == 0 else .72), d, rel=.08)
        if i % 4 != 1: hit('shaker', 'down' if i % 4 == 0 else 'up', t, .5 if i % 4 == 0 else .3, d - 4)
        if i % 8 == 4: hit('woodblock', 'a', t, .4, d - 2)
        t += .125; i += 1
def dog(t0, t1, vel=.5, d=0, step=1 / 6):       # sewing machine: tireless little stitch figure
    f = [74, 69, 71, 69, 74, 69, 76, 69, 74, 69, 71, 69]; t = t0; i = 0
    while t < t1 - .01: n('dan_tranh', t, f[i % 12], .16, vel * (1 if i % 3 == 0 else .7), d, rel=.05); (i % 3 == 0) and n('kalimba', t, f[i % 12] - 12, .3, vel * .7, d); t += step; i += 1
def rooster(t0, seq, vel=.6, d=0):              # pompous little parade
    for b, m, l in seq: n('bassoon_stac' if l < .4 else 'bassoon', t0 + b, m, l, vel, d, rel=.08); n('contrabass_pizz', t0 + b, max(38, m - 12), .4, vel * .6, d - 3)
def mouse(t0, t1, vel=.45, d=0, step=.125, acc=1.):   # quick high thumb piano
    f = [81, 83, 86, 83, 88, 86, 83, 81, 78, 81, 83, 86, 90, 88, 86, 83]; t = t0; i = 0
    while t < t1 - .01: n('mbira', t, f[i % 16], .3, vel * (1 if i % 4 == 0 else .75), d); t += step; step *= acc; i += 1

def build():
    CUR[0] = 'womb'                                        # heard through water
    chord(.4, (62, 69, 74), 4.2, 'violas', .35, 0, 1.5, .8)
    CUR[0] = 'main'
    # 5-50 birth, wonder
    for t, m in ((5.5, 81), (6.5, 86), (7.5, 83), (8.0, 74), (8.6, 81), (9.4, 78), (10.0, 86), (10.6, 81)): n('hand_chimes', t, m, 2, .35, 0); n('kalimba', t + .02, m - 12, 1, .4, -3)
    chord(5.2, (62, 69), 5.8, 'violins', .22, -5, 1.6, .8)
    for i, (t, m) in enumerate(((15.0, 50), (15.5, 54), (16., 57), (16.5, 54), (17., 50), (17.5, 57), (18., 59), (18.5, 57), (19., 52), (19.5, 56), (20., 59), (20.5, 62), (21.0, 64), (21.25, 66), (21.5, 68), (21.75, 69), (22.0, 71), (22.25, 73))): pz(t, m, .42 + i * .012, -2); (i % 2 and i < 12) and pz(t, m + 12, .3, -5)
    for i, m in enumerate((62, 66, 69)): pz(22.5, m, .6, -2)
    mel(25., 'P1', lambda t, m, l, u: tranh(t, m, l + .6, .42, 0, bend=(2 if u in (0, 6) else 0)), upto=18); pad(25., 'P1', .26, -5, insts=('violas', 'cellos')); n('kalimba', 31.0, 81, 1.5, .4)
    for b, (r, v) in enumerate([CH['D'], CH['G'], CH['DF'], CH['A']]): n('harp', 25. + 2 * b, v[0], 2, .35, -3); n('harp', 25.67 + 2 * b, v[2], 1.6, .3, -4)
    # moon, tower: slow glass and high strings
    for i, t in enumerate(np.arange(34, 49.9, 1 / 3)): m = [74, 81, 86, 78, 83, 90, 76, 81, 88][i % 9]; n('vibraphone', t, m, 1.5, .24 + .1 * np.sin(i * .35), -4 + min(0, (i - 6) * .7), pan=.5 * np.sin(i))
    chord(34, (59, 66, 73), 6.2, 'violas', .28, -4, 1.5); chord(34, (47,), 6, 'cellos', .3, -5, 1.5); chord(40, (55, 62, 71), 4.8, 'violas', .3, -3, 1.2); chord(40, (43,), 5, 'cellos', .32, -4, 1.); chord(45.2, (57, 64, 69, 74), 5., 'violins', .34, -3, 1.6); chord(45.2, (45, 52), 5., 'cellos', .34, -3, 1.5)
    sao(41.0, 78, 1.8, .4, -2, grace=-2); sao(43, 76, .8, .38, -2); sao(43.8, 71, 1.4, .4, -2, fall=True); gliss(48.6, 62, 93, 1.7, .34, -3, 'harp')
    # 50-57 title: the theme, open
    mel(50.4 - 0, 'P1', lambda t, m, l, u: (sao(t, m, l, .6, 1.5, grace=-2 if u in (0, 12) else None), n('glockenspiel', t, m + 12, 1.5, .3)), upto=18); pad(50.4, 'P1', .4, -1, insts=('violas', 'cellos', 'violins'), att=.25); arp('harp', 50.4, 'P1', .42, 0); bassline(50.4, 'P1', .5)
    # 57-65 walking home (120 bpm)
    t0 = 57.; W = [(0, 69), (.25, 69), (.5, 74), (1, 76), (1.25, 74), (1.5, 71), (2, 69), (2.5, 66), (3, 69), (3.5, 71), (4, 69), (4.25, 69), (4.5, 74), (5, 78), (5.25, 76), (5.5, 74), (6, 76), (6.25, 74), (6.5, 71), (6.75, 69), (7, 71), (7.25, 73), (7.5, 74), (7.75, 76)]
    for b, m in W: n('marimba', t0 + b, m, .3, .55, -1); n('flute_stac', t0 + b, m + 12, .2, .4, -5) if b % 1 == 0 else None
    for i in range(16): r = [50, 57, 47, 54, 43, 50, 45, 52, 50, 57, 47, 54, 52, 57, 45, 57][i]; pz(t0 + i * .5, r, .5, -1); i % 1 == 0 and pz(t0 + i * .5 + .25, r + 12, .32, -5); hit('shaker', 'up', t0 + i * .5 + .25, .35, -4)
    # 67-86 the hush spreads: held note, freeze, wrapping up the bell
    sao(66.8, 81, 2.6, .28, -5, breathy=.8); sao(69.6, 78, 2.6, .26, -5, breathy=.8)
    for i, (t, m) in enumerate(((72.4, 57), (72.42, 58), (74.5, 50), (75., 49), (75.5, 48), (76.25, 47))): pz(t, m, .5, -1)
    n('bassoon_stac', 76.75, 47, .25, .4, -3)
    SN = [(0, 50), (.5, 57), (.75, 56), (1, 57), (1.5, 50), (2, 52), (2.5, 59), (2.75, 58), (3, 59), (3.5, 52), (4, 54), (4.5, 61), (4.75, 60), (5, 61), (5.5, 54), (6, 55), (6.25, 57), (6.5, 59), (6.75, 61)]
    for b, m in SN: pz(78. + b, m, .5, -1.5); b % 1 == 0 and pz(78. + b, m - 12, .42, -2)
    for t in (80.5, 82.2, 83.8): pz(t, 69, .45, -2); pz(t + .08, 74, .45, -2)
    pz(85.0, 62, .6); n('woodblock' if 0 else 'marimba', 85.42, 74, .2, .5, -2)
    for t, m in ((88.2, 38), (88.7, 45), (89.2, 41), (89.7, 38), (90.6, 38)): n('contrabass_pizz', t, m, .6, .6, 0); n('bassoon_stac', t, m + 12, .3, .5, -2)
    n('bassoon', 91.3, 50, .5, .35, -4); n('bassoon', 91.9, 49, .9, .3, -5)
    # 93-103 tiptoe: B minor pentatonic, one step per half second
    T = [47, 54, 59, 54, 50, 57, 62, 57, 52, 59, 57, 54, 47, 54]
    for i, m in enumerate(T): pz(93.5 + i * .5, m, .5 if i % 2 == 0 else .4, -1); i % 2 and pz(93.75 + i * .5, m + 19 if m + 19 < 80 else m + 12, .28, -4)
    for t, m, l in ((95.25, 62, .15), (95.5, 61, .15), (95.75, 62, .4), (99.25, 59, .15), (99.5, 57, .15), (99.75, 54, .5)): n('bassoon_stac', t, m, l, .42, -3)
    pz(100.5, 47, .5); [n('violins', 100.6, m, 2.2, .16, -7, att=.8, rel=.25) for m in (78, 83)]
    for i, m in enumerate((62, 64, 66, 69, 71, 74)): tranh(105.6 + i * .3, m, .8, .3 + .03 * i, -2)
    gliss(107.7, 62, 86, 1., .35, -4, 'harp')
    # 116-128 the ring of faces: every grandparent for two seconds
    monkey(116, 117.9, .42, -2); dog(118, 119.9, .42, -2, .125); rooster(120, [(0, 50, .2), (.5, 57, .2), (1., 62, .2), (1.25, 61, .2), (1.5, 62, .35)], .5, -2); mouse(122, 123.9, .42, -2)
    pad(126.2, 'P1', .36, -2, insts=('violas', 'cellos', 'violins'), att=.35, bars=0); [n(i, 126.3, m, 1.62, .4, -2, att=.35, rel=.08, pan=p) for i, m, p in (('cellos', 50, -.2), ('violas', 57, -.4), ('violas', 66, 0), ('violins', 74, .4), ('violins', 76, .2))]; n('harp', 126.4, 62, 1.5, .4)
    # 130-155 grandpa Monkey
    monkey(130, 135.99, .6, 0)
    for i, (b, m) in enumerate(((0, 62), (.5, 64), (.75, 66), (1, 69), (2, 71), (2.5, 69), (2.75, 66), (3, 64), (4, 62), (4.5, 66), (4.75, 69), (5, 74))): n('kalimba', 130 + b, m, .4, .45, -1)
    for i, t in enumerate(np.arange(138, 142.9, .5)): n('marimba', t, (50, 57)[i % 2], .15, .2, -6)
    for i, m in enumerate((50, 51, 52, 53, 54, 55, 56, 57)): pz(144.5 + i * .44, m, .4 + .02 * i, -2); i % 2 and n('bassoon_stac', 144.5 + i * .44, m - 12 + 12, .2, .4, -4)
    for m in (50, 57, 66): pz(148., m, .65, 0)
    for t, m, l in ((151.3, 57, .2), (151.6, 59, .2), (151.9, 61, .2), (152.2, 62, .9)): n('bassoon', t, m, l, .42, -2)
    for t, m in ((152.2, 50), (152.95, 57), (153.7, 50), (154.45, 38)): pz(t, m, .42, -2)
    for i, m in enumerate((69, 71, 74, 78)): n('marimba', 153. + i * .25, m, .3, .35, -3)
    # 156-180 grandma Dog
    dog(156, 158.99, .6, 1); [pz(156 + k, (50, 45, 43)[k], .5, -1) for k in range(3)]
    q = 0; t = 162.6
    for i, m in enumerate((86, 83, 81, 78, 83, 81, 78, 76, 81, 78, 76, 74, 78, 76, 74, 71)): n('marimba', t, m, .2, .4, -2); t += .17 + .003 * i
    for i, m in enumerate((90, 88, 86, 83, 81, 78, 76, 74, 71, 69)): n('harp', 165.5 + i * .235, m, 1.5, .34 - .012 * i, -2)
    n('hand_chimes', 168.0, 74, 1.6, .4, 0); pz(168.0, 50, .5)
    mel(172., 'P1', lambda t, m, l, u: (n('kalimba', t, m if m < 76 else m, l + .5, .5, 1), sao(t, m, l, .4, -3, grace=-2 if u == 0 else None)), upto=18); pad(172., 'P1', .32, -3, insts=('violas', 'cellos')); [n('harp', 172 + 2 * b, CH[c][1][0], 2, .36, -2) for b, c in enumerate(('D', 'G', 'DF', 'A'))]
    # 180-202 grandpa Rooster
    for i, t in enumerate(np.arange(180.25, 183.9, .5)): pz(t, (50, 57)[i % 2], .36, -4)
    for i, (b, m, l) in enumerate(((0, 50, .22), (.5, 50, .1), (.75, 50, .1), (1, 57, .22), (1.5, 54, .22), (2, 62, .22), (2.5, 57, .1), (2.75, 57, .1), (3, 66, .22), (3.25, 64, .1), (3.5, 66, .22), (3.75, 67, .1), (4, 69, .45))): rooster(186.5, [(b, m, l)], .45 + .03 * i, -2 + .25 * i); sao(186.5 + b, m + 12, max(.12, l), .45 + .02 * i, -4)
    n('bassoon', 193.2, 50, .5, .4, -3); n('bassoon', 193.9, 52, .5, .42, -3); n('bassoon', 194.6, 54, .5, .45, -2); n('bassoon', 195.3, 57, 2.5, .5, -2, rel=.05); [pz(195.3 + i * .25, 57, .2 + .025 * i, -3) for i in range(10)]
    pz(200.0, 50, .6); pz(200.0, 62, .5); rooster(200.6, [(0, 57, .2), (.4, 54, .2), (.8, 50, .4)], .32, -4)
    # 202-218 grandma Mouse
    mouse(202.5, 208, .5, 0); [pz(202.5 + .5 * i, (50, 57, 47, 54, 43, 50, 45, 52, 50, 57, 47)[i], .36, -3) for i in range(11)]; mouse(208, 211.99, .5, 1, .125, .985)
    for i in range(10): n('mbira', 213.5 + i * .25, (81, 82)[i % 2], .2, .25 + .02 * i, -4)
    pz(216.0, 50, .6); pz(216.02, 38, .6)
    # 218-232 the city switches itself off, voice by voice
    n('cellos', 217.6, 50, 1.6, .34, -2, att=.8, rel=.8); n('violas', 217.6, 57, 5.5, .32, -2, att=.8, rel=.8); n('violas', 217.6, 66, 9., .3, -3, att=.8, rel=1.2); n('violins', 217.6, 74, 11.5, .26, -4, att=.8, rel=1.2)
    for t, m in ((218.5, 74), (219.5, 71), (220.7, 69), (222.2, 66), (224., 64), (226.2, 62)): n('kalimba', t, m, 1.5, .42 - .03 * (t - 218.5), -1)
    sao(227.5, 74, 3.4, .22, -6, breathy=1.)
    # 262-328 glances; held laughter; light breaks in
    for t, i, m in ((268., 'marimba', 50), (269.6, 'kalimba', 66), (271.2, 'bassoon_stac', 45), (272.8, 'mbira', 86)): n(i, t + .3, m, .3, .45, -1)
    for m in (50, 57, 62, 66): pz(275.1, m, .5, -1)
    for t, m in ((277., 62), (277.2, 57), (278.6, 64), (278.8, 59), (280.2, 50)): n('marimba', t, m, .25, .42, -1)
    ps = [p[0] for p in json.load(open(os.path.join(HERE, 'cues.json')))['env']['mom_hold_laugh@285']['pulses']]
    for i, t in enumerate(ps): pz(t, (74, 71, 69, 66)[i % 4], .26, -5)
    for m, p in ((74, .1), (81, .5)): n('violins', 295., m, 6., .2, -5, att=1., rel=1., pan=p)
    mel(303., 'P1', lambda t, m, l, u: n('kalimba', t, m, l + .7, .5, 1.5), skip=(-2, -1), upto=20); pad(303., 'P1', .28, -4, insts=('violas', 'cellos')); arp('harp', 303, 'P1', .28, -4, mask=(1, 0, 1, 1, 0, 1))
    n('kalimba', 312.2, 69, 1, .35); n('kalimba', 313.4, 69, 1, .28); chord(311.5, (55, 62), 5.3, 'violas', .22, -6, .8)
    for t, m, l in ((317., 74, 1), (318, 76, .66), (318.67, 74, .33), (319., 71, 1.)): n('kalimba', t, m, l + .6, .46, 1)
    chord(317., (54, 62, 69), 3., 'violas', .28, -4, .3); chord(320.2, (52, 59, 67), 7.6, 'violas', .24, -5, 1.2, .5); sao(322., 76, 3.2, .26, -4, breathy=.9); n('violins', 325., 78, 3., .18, -6, att=1.2, rel=.3)
    # 332-345 a circus nobody dares to play aloud
    CIR = [50, 57, 53, 57, 50, 57, 54, 57, 49, 57, 52, 57, 45, 57, 52, 55]
    for i in range(24): pz(332.5 + i * .5, CIR[i % 16], .4, -4); i % 2 and pz(332.75 + i * .5, CIR[i % 16] + 12, .25, -7)
    for b, m in ((0, 74), (.5, 73), (.75, 74), (1, 69), (2, 74), (2.5, 73), (2.75, 74), (3, 66), (4, 73), (4.5, 72), (4.75, 73), (5, 67), (6, 73), (6.5, 72), (6.75, 73), (7, 64), (8, 74), (8.5, 73), (8.75, 74), (9, 69), (10, 71), (10.5, 69), (10.75, 66), (11, 62)): n('clarinet' if b % 1 == 0 else 'bassoon_stac', 332.5 + b, m if b % 1 == 0 else m - 12, .18, .34, -6)
    chord(345., (54, 59, 66), 4.4, 'violas', .3, -4, 1.5); chord(345., (47,), 4.4, 'cellos', .32, -4, 1.5); chord(349.2, (55, 62, 71), 5., 'violas', .3, -4, 1.); chord(349.2, (43,), 5., 'cellos', .34, -4, 1.)
    # ———— 354-420 memory (filtered tape of an evening) ————
    CUR[0] = 'mem'
    chord(354.6, (57, 62, 66), 6., 'violas', .34, -2, 1.2, 1.5); n('hand_chimes', 355.3, 86, 3, .3); n('hand_chimes', 356.0, 81, 3, .25)
    mel(360., 'P1', lambda t, m, l, u: sao(t, m, l, .52, 1, grace=-2 if u in (0, 6, 12) else None, fall=u == 18), upto=99); arp('dan_tranh', 360, 'P1', .4, -1, pat=(0, 1, 2, 3, 2, 1), up=0); pad(360, 'P1', .32, -2, insts=('violas', 'cellos')); bassline(360, 'P1', .42)
    chord(368., (55, 59, 67), 3.6, 'violas', .3, -3, .5, .8); chord(371.5, (54, 62, 69), 4.6, 'violas', .34, -2, .1, 1.2); n('harp', 371.5, 50, 3, .45); n('harp', 371.8, 66, 2, .35); n('harp', 372.1, 74, 2, .35)
    for t, m in ((376.5, 62), (376.7, 69), (377.2, 74), (378.2, 71), (378.5, 74), (379.0, 78)): n('kalimba', t, m, .8, .42)
    mel(380., 'P2', lambda t, m, l, u: tranh(t, m, l + .5, .48, 1, bend=2 if u in (0, 6) else 0), upto=12); pad(380., 'P2', .3, -3, insts=('violas', 'cellos'), bars=2)
    for t0, c, up, v in ((384., 'G', 12, .36), (389., 'Em', 12, .4), (394., 'D', 12, .42)):            # three seasons, always answered by the same D
        r, vv = CH[c]; L = 5 if t0 < 394 else 4
        for k in range(L * 3): n('harp', t0 + k * U, vv[(0, 2, 1, 3, 2, 1)[k % 6]] + up, 1, v * (1.1 if k % 3 == 0 else .8), -2)
        chord(t0, vv[1:], L + .1, 'violas', .34, -2, .3, .8); n('cellos', t0, vv[0] if c != 'G' else 43, L, .36, -2, att=.3, rel=.8); n('contrabass_pizz', t0, r if r > 38 else 38, 1.5, .5)
    for t, m, l in ((384.67, 71, 1.), (386.2, 74, .8), (387.9, 71, 1.), (389.67, 76, .8), (391.2, 71, .8), (392.7, 74, 1.2), (394.33, 78, .8), (396.0, 76, .55), (397.0, 74, 1.9)): sao(t, m, l, .42, -1)
    chord(398.2, (57, 62, 69), 5.6, 'violas', .26, -4, .6, .25); n('contrabass_pizz', 404., 38, .6, .7); pz(404.3, 57, .5); pz(404.32, 58, .5)
    for i, (t, m) in enumerate(((405.6, 62), (405.85, 66), (406.1, 69), (406.35, 74), (407.3, 71), (407.55, 74), (407.8, 78), (408.05, 81))): n('kalimba', t, m, .6, .42)
    CUR[0] = 'womb'; chord(409.6, (62, 66, 69), 6., 'violas', .4, 1, 1.4, 1.); chord(415., (62, 69, 74, 78), 5., 'violins', .4, 0, .2, .4); [n('vibraphone', 410.5 + i, m, 2, .4, -2) for i, m in enumerate((69, 74, 71, 69, 0, 74, 78, 76, 74)) if m]
    CUR[0] = 'main'
    # 426-440 understanding: a slow climb that is cut before it resolves
    for t, L, v, c, vel in ((426.2, 4., (57, 62, 66), 50, .24), (430., 4., (59, 62, 67), 43, .3), (434., 3., (59, 64, 67), 40, .36), (437., 2.9, (57, 62, 64, 69), 45, .42)): chord(t, v, L, 'violas', vel, -3, .8, .35); n('cellos', t, c, L, vel, -3, att=.8, rel=.35); t > 433 and n('violins', t, v[-1] + 12, L, vel * .8, -5, att=.8, rel=.35)
    sao(430.5, 71, 1.4, .34, -3); sao(432., 74, 1.8, .36, -3); sao(434.3, 76, 2.4, .4, -3, grace=-2)
    # 456-498 the answer
    for m, p in ((74, -.2), (81, .4)): n('violins', 456.6, m, 5., .2, -5, att=1.6, rel=.8, pan=p)
    for i in range(26):
        t = 462.5 + i * .5
        if t > 474.6: break
        r = [50, 57, 62, 57, 43, 50, 59, 50, 45, 52, 57, 64][(i // 1) % 12]; pz(t, r, .42 + .006 * i, -2); pz(t + .25, r + 12, .3 + .006 * i, -5)
    for i, (t, m) in enumerate(((463., 69), (463.25, 69), (463.5, 74), (465., 69), (465.25, 69), (465.5, 76), (467., 69), (467.25, 69), (467.5, 78), (469, 76), (469.5, 74), (470., 71), (471, 74), (471.5, 76), (472, 78), (473, 81), (473.5, 83), (474, 81))): n('marimba', t, m, .3, .45, -1)
    chord(470., (57, 62, 64), 7.7, 'violas', .28, -4, 2.5, .6); n('violins', 474.2, 76, 3.6, .2, -5, att=1., rel=.5)
    chord(478.1, (50, 57, 62), 4.5, 'cellos', .3, -4, .5, 1.); chord(478.1, (66, 69, 74), 4.5, 'violins', .26, -4, .6, 1.); [n('harp', 478.4 + i * .16, m, 2.5, .34, -1) for i, m in enumerate((50, 57, 62, 66, 69, 74, 78))]
    chord(490.2, (55, 59, 62), 3.9, 'violas', .26, -5, .8, .5); chord(494.05, (54, 62, 69), 4.4, 'violas', .34, -2, .15, 1.2); n('cellos', 494., 50, 4.4, .36, -2, att=.15, rel=1.); n('violins', 494., 78, 4., .24, -4, att=.4, rel=1.2)
    [n('kalimba', 494.33 + i * U, m, 1, .44, 0) for i, m in enumerate((62, 66, 69, 74, 69, 66, 62, 66, 69, 74, 78))]
    # ———— 498-560 the house becomes the lullaby ————
    fd = lambda t: float(np.interp(t, [498, 508, 524, 532, 540, 548, 556], [-3, -1, 1, 1, -1, -3, -6]))
    # grandma Dog: the stitch figure, now in rocking eighths
    ST = dict(D=(74, 69, 66), G=(74, 71, 67), Gm7=(74, 71, 67), DF=(74, 69, 66), A=(76, 69, 64), Bm=(74, 71, 66), Em=(74, 71, 67), DA=(74, 69, 66))
    order = ['P1', 'P1', 'P2', 'B1', 'B2', 'P1', 'P2']; 
    for k in range(3): n('dan_tranh', 499 + k * U, (69, 71, 69)[k], .4, .38, -1)
    for s, ph in enumerate(order):
        t0 = 500 + 8 * s
        for b, c in enumerate(H[ph]):
            for j in range(2):
                q = ST[c if isinstance(c, str) else c[j]]
                for k in range(3):
                    t = t0 + 2 * b + j + k * U
                    if t < 555.9: n('dan_tranh' if s < 5 else 'kalimba', t, q[k] - (0 if s < 5 else 0), .5, (.42 if k == 0 else .3), fd(t) - 1)
        if s >= 1 and s < 6: bassline(t0, ph, .5, 0, fd(t0) + .5, every=1 if s in (2, 3) else 2)
    bassline(504 - 4, 'P1', .4, 0, -2, every=2)
    # grandma Mouse from 506: high thumb-piano drops after each ladle
    for t in np.arange(506, 556, 2.):
        ph = order[int((t - 500) // 8)]; c = H[ph][int((t - 500) % 8 // 2)]; v = CH[c if isinstance(c, str) else c[0]][1]
        for k, i in ((1, 2), (2, 3), (4, 1)): n('mbira', t + k * U, v[i] + 24 - (12 if v[i] + 24 > 90 else 0), .6, .33, fd(t) - 2)
    # grandpa Monkey from 512: the train, slowed to a rocking chair
    for t in np.arange(512, 556, 1.):
        ph = order[int((t - 500) // 8)]; c = H[ph][int((t - 500) % 8 // 2)]; c = c if isinstance(c, str) else c[int(t) % 2]; r = CH[c][0] + 12; r = r if r < 60 else r - 12
        n('marimba', t, r, .5, .46, fd(t)); n('marimba', t + 2 * U, r + 12, .3, .3, fd(t) - 1)
        if t < 548: hit('shaker', 'up', t + U, .28, fd(t) - 5); hit('shaker', 'up', t + 2 * U, .22, fd(t) - 5)
    # grandpa Rooster from 518: his bassoon, humble at last, a low second voice
    for t, m, l in ((518., 59, 1.9), (520, 55, 1), (521, 57, .95), (522, 57, 1.9), (524, 55, 1.9), (526, 57, 1.9), (528, 55, 1.9), (530, 57, 1.9), (532, 54, 1.9), (534, 55, 1.9), (536, 55, 1), (537, 52, .95), (538, 54, 1.9)): n('bassoon', t, m, l, .36, fd(t) - 2, att=.08, rel=.3)
    mel(508, 'P1', lambda t, m, l, u: sao(t, m, l, .52, 1, grace=-2 if u in (0, 6, 12) else None)); mel(516, 'P2', lambda t, m, l, u: (sao(t, m, l, .56, 1.5, grace=-2 if u in (0, 12) else None), n('kalimba', t, m, l + .4, .4, -1)))
    mel(524, 'B1', lambda t, m, l, u: (sao(t, m + 12 if m < 74 else m, l, .56, 1.0, grace=-2 if u in (0, 12) else None), n('violins', t - .05, m, l + .15, .44, -1, att=.12, rel=.3)))
    mel(532, 'B2', lambda t, m, l, u: (sao(t, m, l, .5, 1, grace=-2 if u in (0, 6) else None, fall=u == 18), n('violins', t - .05, m - 12 if m > 66 else m, l + .15, .34, -3, att=.15, rel=.4)))
    mel(540, 'P1', lambda t, m, l, u: (n('kalimba', t, m, l + .8, .46, 1), n('hand_chimes', t, m + 12, l + 1, .22, -3))); mel(548, 'P2', lambda t, m, l, u: (n('kalimba', t, m, l + .9, .42 - .006 * max(0, u), .5), n('hand_chimes', t, m + 12, l + 1.2, .2, -4)), upto=17)
    pad(516, 'P2', .26, -4, insts=('violas',)); pad(524, 'B1', .42, 0, insts=('violas', 'cellos', 'violins', 'contrabass')); pad(532, 'B2', .36, -1.5, insts=('violas', 'cellos')); pad(540, 'P1', .28, -3, insts=('violas', 'cellos')); pad(548, 'P2', .24, -5, insts=('violas', 'cellos'), bars=3)
    n('kalimba', 554.05, 71, 1, .34); n('kalimba', 555.2, 64, 1, .3); n('kalimba', 556.3, 62, 3, .32); n('hand_chimes', 556.35, 74, 3, .2, -3); chord(555.9, (50, 57, 62), 5., 'cellos', .24, -5, .8, 1.); chord(555.9, (66, 69), 5., 'violas', .22, -5, .9, 1.)
    # ———— 560-670 the kitchen is a city ————
    CUR[0] = 'wide'
    def full(t0, ph, lv, tr=0, drum=True, hi=False, stitch=True, solo='both'):
        d = lv
        mel(t0, ph, lambda t, m, l, u: (sao(t, m + tr + (12 if hi and m + tr < 76 else 0), l, .6, d + .5, grace=-2 if u in (0, 12) else None), solo == 'both' and n('violins', t - .05, m + tr, l + .15, .55, d, att=.1, rel=.35), n('glockenspiel', t, m + tr + 12, l + 1, .3, d)))
        pad(t0, ph, .5, d, tr, ('violas', 'cellos', 'violins', 'contrabass', 'horn'), att=.25); bassline(t0, ph, .6, tr, d); arp('harp', t0, ph, .45, d - 1, tr); stitch and arp('marimba', t0, ph, .4, d - 1, tr, up=0, pat=(1, 2, 3, 2, 3, 2)); stitch and arp('dan_tranh', t0, ph, .36, d - 2, tr, pat=(3, 2, 1, 3, 1, 2))
        if drum:
            for b in range(8): hit('frame_drum', 'large' if b % 2 == 0 else 'hand', t0 + b, .5 if b % 2 == 0 else .35, d - 2); [hit('shaker', 'up', t0 + b + k * U, .4 if k else .5, d - 4) for k in range(3)]
    mel(560, 'P1', lambda t, m, l, u: (n('kalimba', t, m, l + .8, .5, 1), sao(t, m, l, .42, -1)), skip=(-2, -1)); arp('dan_tranh', 560, 'P1', .34, -2, pat=(3, 2, 1, 3, 1, 2)); pad(560, 'P1', .3, -3); bassline(560, 'P1', .42, every=2)
    full(568, 'P2', -2, drum=False, solo='both')
    chord(576, (57, 62, 64, 69), 3.95, 'violins', .5, -1, .8, .4); n('cellos', 576, 45, 3.95, .5, 0, att=.5, rel=.4); n('contrabass', 576, 45, 3.95, .45, 0, att=.5, rel=.4); [n('marimba', 576 + i * U / 1, (57, 62, 64, 69, 64, 62)[i % 6], .4, .4 + .015 * i, -1) for i in range(12)]; gliss(578.3, 57, 93, 1.65, .5, -1, 'harp', ease=.9); hit('sus_cymbal', 'cresc', 576.6, .4, 0)
    full(580, 'P1', .5, tr=5); full(588, 'P2', .5, tr=5); full(596, 'B1', -.5, tr=5, drum=False)
    # G major settles: neighbours, one lamp = one note
    chord(604, (59, 62, 67), 2.6, 'violas', .36, -2, .4, 1.2); n('cellos', 604, 43, 2.6, .4, -2, att=.4, rel=1.)
    lr = rng('lamps')
    for i, t in enumerate(np.arange(605.33, 621.5, 2 / 3)): n('hand_chimes', t, (86, 81, 90, 83, 78, 88, 86, 93, 81)[i % 9], 2.5, .3 + lr.uniform(-.05, .05), -1, pan=lr.uniform(-.7, .7))
    mel(606, 'P1', lambda t, m, l, u: (sao(t, m, l, .46, 0, grace=-2 if u in (0, 6) else None), n('clarinet', t, m - 12, l, .34, -4, att=.05)), skip=(-2, -1)); mel(614, 'P2', lambda t, m, l, u: (sao(t, m, l, .46, 0), n('clarinet', t, m - 12, l, .34, -4, att=.05))); pad(606, 'P1', .32, -3); pad(614, 'P2', .34, -3); arp('harp', 606, 'P1', .32, -2, mask=(1, 0, 1, 1, 0, 1)); arp('harp', 614, 'P2', .34, -2)
    # Vom Dem: deep blue, the gate opens
    n('contrabass_pizz', 622, 47, 2, .6); hit('frame_drum', 'large', 622, .45, 0)
    mel(622, 'B1', lambda t, m, l, u: (n('violins', t - .05, m, l + .2, .5, 0, att=.12, rel=.4), n('horn', t - .04, m - 12, l + .1, .5, -1, att=.08, rel=.4))); mel(630, 'B2', lambda t, m, l, u: (sao(t, m + (12 if m < 74 else 0), l, .58, .5, grace=-2 if u in (0, 6) else None), n('violins', t - .05, m, l + .2, .52, 0, att=.12, rel=.4)))
    for t0, ph in ((622, 'B1'), (630, 'B2')): pad(t0, ph, .46, -.5, 0, ('violas', 'cellos', 'violins', 'contrabass')); arp('vibraphone', t0, ph, .4, -1, up=12, pat=(0, 2, 3, 1, 3, 2)); arp('marimba', t0, ph, .36, -2, up=0, pat=(1, 2, 3, 2, 3, 2)); bassline(t0, ph, .55); [hit('frame_drum', 'large', t0 + b, .42, -3) for b in range(0, 8, 2)]
    for t, v, c, L in ((638, (55, 59, 62, 67), 43, 2), (640, (57, 62, 64, 69), 45, 2), (642, (57, 61, 64, 69), 45, 3)): chord(t, v, L + .1, 'violas', .52, 0, .3, .5); chord(t, [m + 12 for m in v[1:]], L + .1, 'violins', .48, -1, .3, .5); n('cellos', t, c, L + .1, .55, 0, att=.2, rel=.4); n('contrabass', t, c, L + .1, .5, 0, att=.2, rel=.4); n('horn', t, v[0], L + .1, .55, 0, att=.2, rel=.4)
    for i in range(21): n('marimba', 638 + i * U, (62, 67, 69, 74, 69, 67)[i % 6], .3, .36 + .012 * i, -1); n('harp', 638 + i * U, (74, 79, 81, 86, 81, 79)[i % 6], .8, .34 + .012 * i, -1)
    sao(638, 71, 1.9, .5, 1); sao(640, 74, 1.9, .54, 1); sao(642, 76, 1.6, .58, 1); sao(643.6, 78, .6, .58, 1); hit('sus_cymbal', 'cresc', 641.7, .55, 1); gliss(643.4, 57, 95, 1.55, .55, 0, 'harp', ease=.85)
    hit('sus_cymbal', 'hit', 645, .4, 0); hit('frame_drum', 'large', 645, .7, 1); full(645, 'P1', 2, hi=False); full(653, 'P2', 1, drum=True)
    chord(661, (54, 57, 62, 69), 6., 'violas', .34, -2, .5, 2.); chord(661, (74, 78), 6., 'violins', .28, -4, .8, 2.); n('cellos', 661, 50, 6., .36, -2, att=.5, rel=2.); [n('hand_chimes', 664.6 + i * .5, m, 3, .26, -2) for i, m in enumerate((81, 86, 90))]
    # 670-690 one last scramble; the pizzicato runs with the timer
    CUR[0] = 'main'
    for m in (50, 57, 62, 66): pz(690., m, .7, 0)
    # 692-720 the photograph: theme, stopped one bar before home; the taps and the bell finish it
    mel(692.67, 'P1', lambda t, m, l, u: (n('kalimba', t, m, l + .9, .5, 1.5), sao(t, m, l, .36, -3, grace=-2 if u == 0 else None))); mel(700.0, 'P2', lambda t, m, l, u: (n('kalimba', t, m, l + .9, .46, 1.5), sao(t, m, l, .34, -3)), skip=(-2, -1), upto=17)
    arp('harp', 692.67, 'P1', .3, -2, mask=(1, 0, 1, 1, 0, 1)); pad(692.67, 'P1', .28, -3, insts=('violas', 'cellos')); pad(700., 'P2', .26, -4, insts=('violas', 'cellos'), bars=3); arp('harp', 700., 'P2', .26, -3, mask=(1, 0, 0, 1, 0, 0)) if 0 else None
    chord(705.9, (57, 62, 64), 3., 'violas', .26, -4, .5, .25)
    chord(709.03, (54, 57, 62), 6.5, 'violas', .36, -1, .12, 3.); n('cellos', 709., 50, 6.5, .4, -1, att=.12, rel=3.); chord(709.1, (69, 74, 78), 6., 'violins', .28, -3, .5, 3.); [n('harp', 709.35 + i * .17, m, 3, .34, -1) for i, m in enumerate((50, 57, 62, 66, 69, 74))]
    n('kalimba', 712.4 - 0, 69, 1.2, .46, 1); n('kalimba', 712.73, 69, 1.2, .42, 1); n('kalimba', 713.07, 74, 4, .5, 1.5); n('hand_chimes', 713.07, 86, 5, .3, 0); n('contrabass_pizz', 713.07, 38, 3, .5); sao(713.07, 74, 3.4, .32, -3); n('glockenspiel', 715.0, 93, 4, .2); n('hand_chimes', 714.4, 90, 4, .22, -2)
def finish():
    out = np.zeros((N, 2)); room, hall = ir(.5, .012, 4200, 21), ir(2.1, .035, 4200, 22); wide = ir(2.9, .05, 3800, 23)
    for name, (d, r, h) in B.items():
        y = d.astype(float); nz = np.nonzero(np.abs(d).max(1) > 1e-7)[0]
        if not len(nz): continue
        a, e = nz[0], nz[-1] + 1
        for b, i in ((r, room), (h, wide if name == 'wide' else hall)): w = oaconvolve(b[a:e].astype(float), i, axes=0); k = min(N, a + len(w)); y[a:k] += w[:k - a] * (1 if name != 'mem' or b is r else 1.5)
        if name == 'womb': y = lp(lp(y, 620, 2), 900, 1) * 1.5
        if name == 'mem': y = shelf(lp(hp(y, 90, 1), 5200, 1), 2500, -2)
        out += y
    for t0, t1 in CHOKE: i, j = int(t0 * SR), int(t1 * SR); k = int(.05 * SR); out[j - k:j] *= np.linspace(1, 0, k)[:, None]; out[j:int(112.6 * SR)] = 0
    out = hp(out, 42, 2); low = lp(out, 150, 1); out = shelf(out - low * .28, 4200, 3); return out
if __name__ == '__main__':
    import types, tet; build(); tet.add(types.SimpleNamespace(**globals())); y = finish().astype(np.float32); np.save(os.path.join(HERE, 'work/music.npy'), y); json.dump(sorted(USED), open(os.path.join(HERE, 'work/insts.json'), 'w')); print('music peak', np.abs(y).max())
