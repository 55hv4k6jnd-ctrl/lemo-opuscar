"""python verify.py [audio.wav|work/sfx.npy]: is every EV event heard at its time? + levels, silence, clicks"""
from ld import *
def onsets(x, ev, quiet=False):
    m = x.mean(1); H = 48; L = 480; bands = [(80, 300), (300, 900), (900, 2500), (2500, 6000), (6000, 14000)]; out = []
    for t, name, *_ in ev:
        if name == 'SILENCE': continue
        a = max(0, int((t - .5) * SR)); y = m[a:int((t + .7) * SR)]; best = None
        for lo, hi in bands:
            e = np.sqrt(uniform_filter1d(sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), y) ** 2, L))[::H]; T = a / SR + np.arange(len(e)) * H / SR
            d = 20 * np.log10(e + 3e-6); r = d[12:] - np.minimum.reduce([d[:-12], np.roll(d, -4)[:-12]]); TT = T[12:]           # rise over 12 ms
            k = (TT > t - .045) & (TT < t + .055); j = np.flatnonzero(k)[np.argmax(r[k])]; up = e[(T >= t) & (T < t + .12)].max() / (e[(T > t - .15) & (T < t - .045)].mean() + 3e-6)
            s = min(r[j], 20 * np.log10(up + 1e-9)); 
            if best is None or s > best[0]: best = (s, TT[j] - t - .005, 20 * np.log10(e[(T >= t) & (T < t + .15)].max() + 1e-9), f'{lo}-{hi}')
        out.append((t, name, *best))
    return out
if __name__ == '__main__':
    f = sys.argv[1]; x = np.load(f).astype(float) if f.endswith('npy') else sf.read(f)[0]
    r = onsets(x, timeline()['EV']); bad = [q for q in r if q[2] < 3]
    print('events', len(r), 'weak onset (<3 dB rise):', len(bad))
    for t, n, s, d, l, b in (r if '-v' in sys.argv else bad): print(f'  {t:6.1f} {n:22s} rise {s:5.1f} dB  at {d*1000:+4.0f} ms  level {l:5.1f}  band {b}')
    if '-m' in sys.argv:                      # masking: best band of the sfx stem against music + ambience at each event
        s, o = sf.read(os.path.join(HERE, 'sfx.wav'))[0].mean(1), sum(sf.read(os.path.join(HERE, k + '.wav'))[0].mean(1) for k in ('music', 'amb'))
        for t, n, *_ in timeline()['EV'] + [[t, 'firework'] for t in json.load(open(os.path.join(HERE, 'cues.json')))['loops']['fireworks']]:
            a, b = int((t - .03) * SR), int((t + .3) * SR); w = np.hanning(b - a); S_, O_ = (np.abs(np.fft.rfft(y[a:b] * w)) ** 2 for y in (s, o)); F = np.fft.rfftfreq(b - a, 1 / SR)
            q = max(10 * np.log10((S_[(F >= l) & (F < 1.5 * l)].sum() + 1e-9) / (O_[(F >= l) & (F < 1.5 * l)].sum() + 1e-9)) for l in 100 * 1.5 ** np.arange(11))
            if q < 3: print(f'  masked? {t:6.1f} {n:20s} best band {q:+.1f} dB')
