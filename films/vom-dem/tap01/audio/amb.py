"""Air and places. Writes work/amb.npy"""
from ld import *
A = np.zeros((N, 2))
def pink(d, key): 
    x = noise(d, key); return lfilter([.049922, -.095993, .050612, -.004408], [1, -2.494956, 2.017265, -.522189], x)
def tile(src, d, a=0., b=None, x=1.5):
    """loop a stretch of a recording with equal-power crossfades"""
    s = smp(src); b = b or len(s) / SR; y = s[int(a * SR):int(b * SR)]; k = int(min(x, (b - a) / 3) * SR); n = int(d * SR); o = np.zeros(n + len(y)); p = 0
    w = np.ones(len(y)); w[:k] = np.sin(np.linspace(0, np.pi / 2, k)); w[-k:] = np.cos(np.linspace(0, np.pi / 2, k))
    while p < n: o[p:p + len(y)] += y * w; p += len(y) - k
    return o[:n]
def bed(xs, t0, t1, level, fin=.6, fout=.6, gain=None, width=.8):
    """xs: mono or (L, R)"""
    l, r = xs if isinstance(xs, tuple) else (xs, xs); n = min(len(l), len(r), int((t1 - t0) * SR)); y = np.stack([l[:n], r[:n]], 1)
    m = y.mean(1); q = np.sqrt(np.mean(m[:n // 4800 * 4800].reshape(-1, 4800) ** 2, 1)); y = y / (max(np.median(q), np.percentile(q, 97) * db(-7)) + 1e-9) * db(level); pk = 4.5 * db(level); y = np.tanh(y / pk) * pk
    y = np.stack([fade(y[:, 0], fin, fout), fade(y[:, 1], fin, fout)], 1)
    if gain: y *= db(np.interp(t0 + np.arange(n) / SR, *zip(*gain)))[:, None]
    k = int(t0 * SR); y = y[:N - k]; A[k:k + len(y)] += y
def two(src, d, a, b, off=7.3, low=None, high=None):
    f = lambda z: (lp(z, low) if low else z); g = lambda z: hp(z, high) if high else z
    return g(f(tile(src, d, a, b))), g(f(np.roll(tile(src, d + off, a, b), -int(off * SR))[:int(d * SR)]))
def air(t0, t1, level, lo=1200, **k): d = t1 - t0; bed((lp(pink(d, f'a{t0}'), lo, 1), lp(pink(d, f'b{t0}'), lo, 1)), t0, t1, level, **k)
def wind(t0, t1, level, **k):
    d = t1 - t0; r = rng(f'w{t0}'); o = []
    for c in 'LR': g = np.interp(tt(d), np.arange(0, d + 2, 2), r.uniform(.3, 1, len(np.arange(0, d + 2, 2)))); o.append(formants(noise(d, f'w{t0}{c}'), [(280 + 260 * g, 200, 0), (900, 900, -13)]) * g)
    bed(tuple(o), t0, t1, level, **k)
def leaves(t0, t1, level, **k):
    d = t1 - t0; r = rng(f'l{t0}'); o = []
    for c in 'LR': g = np.interp(tt(d), np.arange(0, d + 1.5, 1.5), r.uniform(.15, 1, len(np.arange(0, d + 1.5, 1.5)))) ** 2; o.append(bp(noise(d, f'l{t0}{c}'), 1800, 6500, 1) * g)
    bed(tuple(o), t0, t1, level, **k)
def hum(t0, t1, level, **k): bed(two('0680', t1 - t0, 2, 60, 11, 900, 90), t0, t1, level, **k)
def birds(t0, t1, level, src='0999', a=3, b=80, low=None, **k): bed(two(src, t1 - t0, a, b, 9.1, low, 700), t0, t1, level, **k)
def crick(t0, t1, level, low=6500, **k): bed(two('3203', t1 - t0, 2, 80, 17, low, 300), t0, t1, level, **k)
def simmer(t0, t1, level, **k): bed(two('0492', t1 - t0, .5, 13, 5, 2200, 180), t0, t1, level, **k)
def womb(t0, t1):
    d = t1 - t0; bed((lp(pink(d, f'wo{t0}'), 260, 2), lp(pink(d, f'wp{t0}'), 260, 2)), t0, t1, -33, .25, .35); bed(two('3430', d, 3, 55, 6, 520), t0, t1, -36, .3, .3)
    h = nrm(cut('0243', 0, .86, .004, .2), .05); h = h + 1.6 * bp(h, 140, 420, 1); t = t0 + .25
    while t < t1 - .6: k = int(t * SR); y = h * db(-21) * (.8 if t > t1 - 1 else 1); A[k:k + len(y)] += y[:, None]; t += .93
def build():
    womb(0, 5.15); womb(409.7, 420.1)
    air(5, 40.5, -53, 1600); crick(26, 41, -50, 3000, fin=5)
    wind(39.6, 50.6, -39, fin=1, fout=.8); crick(39.8, 50.6, -47, 4000, fin=1, fout=.8)
    dip = [(50, 0), (72.2, 0), (72.5, -14), (77, -9), (86, -6), (93, -9), (103, -14), (108, -14)]
    birds(50, 108.2, -37, gain=dip, fin=1.2, fout=.25); birds(50, 108.2, -43, '1015', 1, 37, gain=dip, fin=1.5, fout=.25); leaves(50, 108.2, -47, fin=1, fout=.25); hum(56, 108.2, -52, gain=dip, fin=3, fout=.25)
    air(108, 180.1, -55, 1500, fin=.2, fout=.2); simmer(108, 180.1, -45, gain=[(108, 0), (124, -3), (136, -8), (180, -8)], fin=.3, fout=.2); birds(108, 180.1, -53, a=20, low=2600, fin=.3, fout=.2)
    birds(180, 202.2, -39, a=30, gain=[(180, 0), (186, -3), (191.2, -3), (191.6, -16), (202, -9)], fin=.2, fout=.2); leaves(180, 202.2, -48, fin=.2, fout=.2)
    air(202, 218.2, -55, 1500, fin=.2, fout=.2); simmer(202, 217, -42, gain=[(202, 0), (212, 0), (216, -3), (216.6, -20)], fin=.2, fout=.4)
    g = [(218, 0), (219, 0), (221.5, -5), (223, -6), (226, -13), (229, -15), (230.5, -30), (231.8, -50)]
    birds(218, 232, -36, a=40, gain=g, fin=.3, fout=.3); hum(218, 232, -40, gain=g, fin=.3, fout=.3); bed(two('1081', 14, 30, 80, 8, 6000), 218, 232, -40, .3, .3, [(218, 0), (222.9, 0), (225, -14), (227, -40), (232, -60)])
    air(231.2, 262.45, -67, 900, fin=.6, fout=.03); air(262.45, 345.5, -57, 1400, fin=.3, fout=1); birds(294, 345.5, -56, a=12, low=2400, fin=4, fout=1)
    # memory
    air(345, 359, -58, 900, fin=1, fout=1)
    crick(357.5, 384.3, -37, 5200, fin=1.2, fout=.4); birds(357.5, 384.2, -47, '1859', 4, 80, 4200, fin=1.2, fout=.3); leaves(358, 398, -50)
    rain = two('1019', 5.6, 8, 70, 13, 8500, 250); bed(rain, 384.0, 389.4, -25.5, .012, .7); bed(two('1289', 5.6, 5, 70, 9, 7000, 400), 384.0, 389.4, -31, .012, .7)
    birds(388.8, 394.3, -41, a=50, low=5000, fin=.6, fout=.4); crick(393.8, 410.2, -38, 5200, fin=.5, fout=.8); bed(two('1020', 16, 1, 36, 6, 5200, 500), 393.8, 409.8, -55, .5, .8)
    air(420, 440.1, -57, 1400, fin=.05, fout=.1); air(440, 452.05, -78, 900, fin=.05, fout=.02); air(452, 465, -60, 1200, fin=.02, fout=.4)
    leaves(464.8, 482.3, -49, fin=.4, fout=.3); birds(464.8, 482.3, -41, a=8, gain=[(464, -14), (477.9, -14), (480, 0), (483, 0)], fin=.4, fout=.3)
    air(482, 561, -57, 1400, fin=.3, fout=2); birds(482, 561, -51, a=25, low=3200, fin=.4, fout=6); birds(523, 532.4, -39, a=44, fin=.4, fout=.5); hum(523, 532.4, -44, fin=.4, fout=.5)
    crick(556, 606, -44, 5000, fin=8, fout=2); hum(566, 624, -42, fin=12, fout=3); crick(604, 624, -39, 5200, fin=2, fout=2)
    hum(620, 662, -39, fin=3, fout=2); wind(622, 671, -43, fin=3, fout=.6); crick(658, 671, -47, 4000, fin=2, fout=.5)
    air(670, 720, -57, 1400, fin=.3, fout=2.5); crick(670, 692.4, -49, 3000, fin=.3, fout=.4); crick(700, 720, -51, 3000, fin=4, fout=3)
if __name__ == '__main__':
    build(); y = A.astype(np.float32); np.save(os.path.join(HERE, 'work/amb.npy'), y); print('amb peak', np.abs(y).max())
