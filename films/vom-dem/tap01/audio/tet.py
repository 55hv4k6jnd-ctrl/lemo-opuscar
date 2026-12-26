"""Tet colour: festival drums, rim, wooden fish (mo), small cymbals, dan tranh and flute tunes. All melodies original, D-E-G-A-B mode."""
import json, os, numpy as np
from ld import HERE, db, rng
# two-bar tunes at 120 bpm: (beat in s, midi, length); J1 asks, J2 answers, J3 tumbles home
J1 = [(0, 74, .2), (.25, 74, .2), (.5, 69, .25), (.75, 71, .25), (1, 74, .45), (1.5, 76, .2), (1.75, 74, .2), (2, 71, .25), (2.25, 69, .2), (2.5, 67, .25), (2.75, 69, .2), (3, 71, .45), (3.5, 69, .45)]
J2 = [(0, 76, .2), (.25, 76, .2), (.5, 74, .25), (.75, 71, .25), (1, 69, .45), (1.5, 71, .2), (1.75, 74, .2), (2, 76, .25), (2.25, 79, .25), (2.5, 76, .2), (2.75, 74, .2), (3, 74, .8)]
J3 = [(0, 79, .25), (.25, 76, .2), (.5, 79, .25), (.75, 81, .25), (1, 79, .2), (1.25, 76, .2), (1.5, 74, .45), (2, 76, .2), (2.25, 74, .2), (2.5, 71, .2), (2.75, 69, .2), (3, 74, .3), (3.5, 74, .3)]
BASS = dict(J1=[50, 57, 50, 57, 43, 50, 45, 52], J2=[45, 52, 45, 52, 43, 50, 50, 45], J3=[43, 50, 43, 50, 45, 52, 50, 50])
TUNES = dict(J1=J1, J2=J2, J3=J3)
#       T = big drum, t = soft drum, k = rim/mo high, m = mo low, x = small cymbal, . = rest   (16 steps = 2 s at 120 bpm)
G1 = 'T.kTt.k.T.kkt.x.'; G2 = 'T.TkT.k.tkTkT.x.'; FILL = 'T.T.TTT.tttTTTx.'; SOFT = 'm..k..m...k.m.k.'
def add(s):
    n, hit, pz, tranh, sao, gliss, CUR = s.n, s.hit, s.pz, s.tranh, s.sao, s.gliss, s.CUR; CUR[0] = 'tet'
    def stroke(c, t, v, d):
        if c == 'T': hit('frame_drum', 'large', t, v, d); hit('toms', 'low_mallet', t, v * .8, d - 1)
        if c == 't': hit('frame_drum', 'small', t, v * .6, d - 2)
        if c == 'k': hit('woodblock', 'a', t, v * .7, d + 1)
        if c == 'm': hit('woodblock', 'c', t, v * .7, d + 1)
        if c == 'x': hit('clash', 'short', t, v * .6, d); hit('frame_drum', 'small', t, v * .5, d - 3)
    def drums(t0, t1, pats, v=.5, d=0, step=.125, cres=0.):
        i = 0; t = t0; seq = ''.join(pats)
        while t < t1 - .02: stroke(seq[i % len(seq)], t, v * (1 + cres * (t - t0) / (t1 - t0)), d); i += 1; t = t0 + i * step
    def tune(t0, name, d=0, k=1., tr=0, by=('dan_tranh', 'marimba'), t1=1e9, v=.55, bass=True, flute=False):
        for i, (b, m, l) in enumerate(TUNES[name]):
            t = t0 + b * k
            if t > t1 - .06: break
            L = l * k; a = v * (1.12 if b % 1 == 0 else .92)
            if 'dan_tranh' in by: tranh(t, m + tr, L + .25, a, d + 1.5, bend=2 if L > .4 * k and i else 0)
            if 'marimba' in by: n('marimba', t, m + tr, L, a * .8, d - 1)
            if 'mbira' in by: n('mbira', t, m + tr + 12 if m + tr < 78 else m + tr, L + .1, a * .8, d)
            if 'flute_stac' in by: n('flute_stac', t, m + tr + 12, .2, a * .75, d - 3)
            if flute and L > .1: sao(t, m + tr + (12 if m + tr < 72 else 0), L, v * .95, d, grace=-2 if L > .4 * k else None, breathy=.6)
        for i, r in enumerate(BASS[name] if bass else []):
            t = t0 + i * .5 * k
            if t > t1 - .06: break
            pz(t, r, v * .85, d - 1); t + .25 * k < t1 - .06 and pz(t + .25 * k, r + 12 if r < 52 else r + 7, v * .5, d - 4)
    def six(t0, t1, d=0, v=.45, cym=True, big=True):      # rocking 6/8 festival beat, 2 s bars
        for j, t in enumerate(np.arange(t0, t1 - .02, 1 / 6)):
            c = ('T..k.kt.k.kk' if (j // 12) % 2 == 0 else 'T.k.TkT.k.x.')[j % 12]
            if c == 'x' and not cym: c = 'k'
            if c == 'T' and not big: c = 't'
            stroke(c, t, v, d)
    # title and the ride home
    six(50.4, 56.9, 0, .5); gliss(50.4, 62, 86, .3, .5, -1); stroke('x', 50.4, .8, 0)
    for i in range(12): tranh(50.4 + 2 * (i // 3) + 1.33 + (i % 3) / 6, (81, 83, 86)[i % 3] - (2 if i // 3 == 1 else 0), .5, .36, -1)
    drums(57, 64.95, [G1, G1, G2, FILL], .5, 0); tune(57, 'J1', -2, by=('flute_stac',), bass=False, v=.5); tune(61, 'J2', -2, by=('flute_stac', 'dan_tranh'), t1=64.9, bass=False, v=.5)
    # the hush: mo answers the pizzicato
    for i, t in enumerate((67.5, 68., 68.25, 70.5, 71., 71.25)): stroke('mkk'[i % 3], t, .32, -3)
    for a, b, p in ((78, 85, SOFT),): drums(a, b, [p], .45, 0)
    for i, (t, m) in enumerate(((79.25, 81), (79.5, 79), (79.75, 76), (81.25, 81), (81.5, 83), (81.75, 86), (83., 79), (83.25, 81), (83.5, 83), (84.5, 86), (84.75, 88))): n('flute_stac', t, m, .15, .42, -2); tranh(t, m - 12, .3, .4, -2)
    drums(93.5, 101, ['m...k...m.k.k...', 'm...k...m...kkk.'], .4, 0)
    for t, ms in ((94.5, (74, 76, 79)), (96.5, (81, 79, 76)), (98.5, (74, 76, 81))): [tranh(t + i * .125, m, .3, .42, -1) for i, m in enumerate(ms)]
    for i, (t, m) in enumerate(((101.5, 62), (102., 64), (102.5, 67))): pz(t, m, .4, -2); stroke('m', t, .3, -2)
    # the cheer: drum roll, burst, cut dead with the shout
    i = 0; t = 108.0
    while t < 110.15: stroke('t' if i % 3 else 'T', t, .22 + .3 * (t - 108) / 2.1, -1); t += .125 if t < 109.3 else .0833; i += 1
    s.CHOKE.append((110.2, 110.56)); stroke('x', 110.2, .9, 2); stroke('T', 110.2, .8, 1); [tranh(110.2, m, .5, .7, 1) for m in (62, 69, 74, 81)]
    for t, c in ((114.6, 'm'), (115.1, 'k'), (115.35, 'k'), (115.6, 'm')): stroke(c, t, .3, -2)
    for t0, p in ((116, 'T.kkt.kkT.kkt...'), (118, 'kkkkmkkkkkkkm...'), (120, 'T...t...T.t.T...'), (122, 'k.kkk.kkm.kkk...')): drums(t0, t0 + 1.9, [p], .42, -1)
    # each grandparent has a party going; it stops when they stop
    drums(130, 135.95, [G1, G2, FILL], .55, 0); tune(130, 'J1', 0, flute=True); tune(134, 'J2', 0, t1=135.9, flute=True)
    for i, t in enumerate(np.arange(138, 142.4, .5)): stroke('mk'[i % 2], t, .24, -4)
    for i in range(7): stroke('t', 144.5 + i * .5, .3 + .04 * i, -1)
    stroke('T', 148.0, .6, 0); drums(152.2, 155.9, [SOFT], .42, 0); tune(152.2, 'J2', -2, t1=155.9, by=('dan_tranh',), bass=False, v=.42)
    drums(156, 158.95, [G2], .5, 0); tune(156, 'J3', 1, t1=158.95, bass=False, flute=True)
    for i in range(12): stroke('kkm'[i % 3], 162.6 + i * .24, .3, -2)
    six(172, 179.6, -2, .36, False, False); [tranh(173.33 + 2 * i + j / 6, (81, 83, 86)[j], .5, .34, -2) for i in range(3) for j in range(3)]
    drums(180, 183.95, [G1, G2], .5, -.5); tune(180, 'J1', -.5, t1=183.95, flute=True)
    drums(186.5, 190.95, ['T.t.T.tkT.t.Tkkk', 'T.tkT.tkTttTTtTt', 'TtTt'], .5, 0, cres=.5)
    for i, (t, c) in enumerate(((193.2, 'T'), (193.9, 'T'), (194.6, 'T'), (200.0, 'x'), (200.6, 'm'), (201.0, 'm'), (201.4, 'T'))): stroke(c, t, .42, -1)
    drums(202.5, 211.95, [SOFT, 'm.kkm.k.m.kkmkk.'], .45, 0); tune(202.5, 'J3', 0, by=('mbira', 'dan_tranh'), bass=False); tune(206.5, 'J1', 0, by=('mbira', 'dan_tranh'), bass=False, tr=0); tune(210.5, 'J3', 1, k=.75, t1=211.95, by=('mbira', 'dan_tranh'), bass=False)
    [stroke('t', 213.5 + i * .125, .16 + .012 * i, -2) for i in range(20)]; stroke('x', 216., .35, -2)
    # 240-257: father sneaks; each foot gets a pluck, the mo giggles behind him. Then nobody dares.
    st = json.load(open(os.path.join(HERE, 'cues.json')))['loops']['tiptoe_soft@240.5']; q = [50, 57, 55, 59, 52, 59, 57, 61, 54, 62, 57, 64, 50]
    for i, t in enumerate(st):
        pz(t, q[i % 13], .42, -2); stroke('m', t, .26, -3); nx = st[i + 1] - t if i + 1 < len(st) else 1.4
        if 250.8 < t < 251.8: continue                                    # the floorboard has the word
        for j, m in enumerate(((74, 76), (79, 76), (71, 69), (74, 81))[i % 4]): tranh(t + nx * (.5 + .25 * j), m, .25, .3, -3)
        i % 2 and stroke('k', t + nx * .75, .24, -3)
    for i, m in enumerate((69, 71, 69, 71, 69, 71)): n('violas_pizz', 258.05 + i * .28, m, .15, .24, -4)
    # after the bell: the feast
    drums(465, 474, [SOFT, G1], .4, -2)
    CUR[0] = 'feast'
    gliss(479.6, 62, 88, .4, .5, 0); tune(480, 'J1', 1, flute=True); drums(480, 489.9, [G1, G2, G1, G2, 'T.TkT.k.'], .55, 0); tune(484, 'J2', 1, flute=True); tune(488, 'J3', 1, t1=489.6, flute=True); stroke('x', 480, .7, 0); stroke('T', 489.5, .7, 1); stroke('x', 489.5, .7, 1)
    six(497, 499, -2, .36, False)
    six(500, 508, -3, .38, False, False); six(508, 516, -1.5, .42, False); six(516, 524, 0, .48); six(524, 540, 1.5, .56); six(540, 545.9, -2, .4, False, False)
    for t in (516, 524, 532): stroke('x', t, .75, 1); gliss(t - .4, 62, 90, .4, .5, 0)
    for k, t0 in enumerate(np.arange(509, 540, 2.)):                       # dan tranh and flute skip in the gaps of the lullaby
        a = ((78, 81, 83, 86, 83, 81), (86, 83, 81, 78, 81, 83), (83, 86, 88, 86, 83, 81), (81, 78, 76, 78, 81, 86))[k % 4]; d = -2 if t0 < 516 else 0
        for j, m in enumerate(a): tranh(t0 + j / 6, m, .35, .4, d); t0 > 523 and n('flute_stac', t0 + j / 6, m + (12 if m < 80 else 0), .14, .34, -4)
    CUR[0] = 'tet'
    # the family photograph: the tune gets faster with the timer
    t = 672.0
    for name, k in (('J1', 1.), ('J2', .95), ('J3', .85), ('J1', .72), ('J3', .6), ('J2', .5)):
        tune(t, name, 0, k=k, t1=689.95, flute=name != 'J1', v=.5 + .1 * (t - 672) / 18); drums(t, min(689.95, t + 4 * k), [G1, G2], .46 + .12 * (t - 672) / 18, 0, step=.125 * k); t += 4 * k
    stroke('x', 690., .9, 1); stroke('T', 690., .8, 1)
    # last title: bell, theme, then a small lion-dance goodbye under far fireworks
    tune(713.4, 'J1', 0, t1=715.35, flute=False, v=.46); tune(715.4, 'J3', 0, k=.75, v=.46, flute=True); drums(713.4, 718.3, [G1, G2, 'T.kTt.k.'], .4, -1)
    stroke('T', 718.4, .5, 0); stroke('x', 718.4, .5, -1); [tranh(718.4 + i * .03, m, 1.4, .5, 0) for i, m in enumerate((50, 57, 62, 69, 74))]
    CUR[0] = 'main'
