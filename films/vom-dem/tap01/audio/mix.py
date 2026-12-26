"""Balance, ducking, silences, master. Stems get the same gain curve, so music + sfx + amb == audio."""
from ld import *
from scipy.signal import resample_poly
def peak4(x):   # inter-sample peak envelope at SR (4x oversampled, both channels)
    o = np.zeros(len(x)); B = SR * 30
    for a in range(0, len(x), B):
        s = x[max(0, a - 64):a + B + 64]; y = np.abs(resample_poly(s, 4, 1, axis=0)).max(1)[:len(s) * 4].reshape(-1, 4).max(1); k = a - max(0, a - 64); o[a:a + B] = y[k:k + min(B, len(x) - a)]
    return o
def limgain(pk, ceil, look): n = int(look * SR); g = np.minimum(1, ceil / np.maximum(maximum_filter1d(pk, 2 * n + 1), 1e-9)); return uniform_filter1d(g, n)
def kw(x):  # K weighting (BS.1770, 48 kHz)
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
def lufs(x):
    y = (kw(x) ** 2).sum(1); c = np.concatenate([[0], np.cumsum(y)]); w, h = int(.4 * SR), int(.1 * SR); i = np.arange(0, len(y) - w + 1, h); p = (c[i + w] - c[i]) / w; L = -.691 + 10 * np.log10(p + 1e-12)
    a = p[L > -70]; r = -.691 + 10 * np.log10(a.mean()) - 10; return -.691 + 10 * np.log10(p[(L > -70) & (L > r)].mean()), L
MUS = [(0, 1), (4.8, 1), (5.2, 3), (22, 3), (24, 5), (34, 5), (40, 2), (49, 1), (50.4, 0), (56, 1), (57, 3.5), (110, 3.5), (116, 4), (130, 2.5), (156, 2), (171, 4), (180, 3), (202, 4), (218, 5), (231, 5), (239, 0), (260, 0), (262, 4), (276, 5), (300, 6.5), (326, 5.5), (333, 3), (345, 3.5), (355, 3), (360, 1.5), (384, 2), (398, 2.5), (420, 4), (440, 4.5), (456, 5), (462, 4), (476, 3), (497, 3.5), (508, 2.5), (520, 1.5), (532, 1.5), (545, 3), (559, 4), (561, 2), (570, .5), (604, 1), (607, 3.5), (620, 2.5), (630, 1), (642, -.5), (652, -.5), (660, 1.5), (668, 3), (684, 1), (690, 1), (692.5, 4), (706, 4.5), (709, 3), (720, 3)]
SFX = [(0, 0), (57, 1), (230, 1.5), (262, 1), (300, 2), (326, .5), (400, .5), (456, 1), (500, 1.5), (560, 2), (720, 1)]
AMB = [(0, -1), (6, 3), (50, 1), (110, 3), (218, 1), (231, 0), (263, 2), (355, 0), (420, 3), (560, 1), (670, 4), (720, 4)]
HUSH = [(232.0, 240.3), (259.9, 262.42), (440.05, 456.0)]
def build(target=-14.0, ceil=-1.9):
    T = np.arange(0, DUR + .01, .01); up = lambda c: np.interp(np.arange(N) / SR, T, c).astype(np.float32); au = lambda p: up(db(np.interp(T, *zip(*p))))
    m, s, a = (np.load(os.path.join(HERE, f'work/{k}.npy')) for k in ('music', 'sfx', 'amb'))
    m *= au(MUS)[:, None]; s *= au(SFX)[:, None]; a *= au(AMB)[:, None]
    m *= limgain(np.abs(m).max(1), db(-7), .012)[:, None].astype(np.float32); s *= limgain(np.abs(s).max(1), db(-6), .004)[:, None].astype(np.float32)
    k = np.load(os.path.join(HERE, 'work/key.npy')); k = maximum_filter1d(k, 121); dk = 9 * np.clip(k / db(-19), 0, 1) ** .8
    e = np.zeros(len(dk)); v = 0.                                    # ms steps: quick down, 450 ms back
    for i, q in enumerate(dk): v = q + (v - q) * (.93 if q > v else .9978); e[i] = v
    m *= np.repeat(db(-e), 48)[:N, None].astype(np.float32)
    for t0, t1 in HUSH:                                              # the two real silences: no music, no tails
        g = np.ones(N, np.float32); i, j, f = int(t0 * SR), int(t1 * SR), int(.45 * SR); g[i - f:i] = np.cos(np.linspace(0, np.pi / 2, f)) ** 2; g[i:j] = 0; m *= g[:, None]
        if t0 > 400: s[i:int(451.98 * SR)] *= .5
        elif t0 < 240: h = np.ones(N, np.float32); h[i - f:i] = np.cos(np.linspace(0, np.pi / 2, f)) ** 2; h[i:i + SR * 4] = 0; s *= h[:, None]
    x = m + s + a; p = (kw(x.astype(float)) ** 2).sum(1); q = np.sqrt(uniform_filter1d(p, int(.6 * SR))[::480]); L = 20 * np.log10(q + 1e-9)
    red = -np.clip(L + 24, 0, 30) * (1 - 1 / 1.8); red = np.convolve(np.pad(red, 30, 'edge'), np.hanning(61) / np.hanning(61).sum(), 'valid')    # slow glue
    g = np.interp(np.arange(N), np.arange(len(red)) * 480, db(red)); mk = 1.
    f = np.ones(N); f[:int(.05 * SR)] = np.linspace(0, 1, int(.05 * SR)); z = int(1.6 * SR); f[-z:] = np.cos(np.linspace(0, np.pi / 2, z)) ** 2; g *= f
    base = x * g[:, None]; pk = peak4(base)
    for _ in range(4): G = limgain(pk * mk, db(ceil), .006) * mk; I, _L = lufs(base * G[:, None]); mk *= db(target - I)
    G = limgain(pk * mk, db(ceil), .006) * mk; out = base * G[:, None]; print('LUFS %.2f' % lufs(out)[0], 'makeup %.1f dB' % (20 * np.log10(mk)), 'max limiting %.1f dB' % (20 * np.log10((G / mk).min())), 'true peak %.2f' % (20 * np.log10(peak4(out).max())))
    tot = (g * G)[:, None]
    for n_, y in (('audio', out), ('music', m * tot), ('sfx', s * tot), ('amb', a * tot)): sf.write(os.path.join(HERE, n_ + '.wav'), y, SR, subtype='PCM_24' if n_ == 'audio' else 'PCM_16')
if __name__ == '__main__': build()
