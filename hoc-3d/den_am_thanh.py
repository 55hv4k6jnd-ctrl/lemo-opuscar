"""python den_am_thanh.py <ra.wav>  Âm thanh phim Đèn cuối phố, tổng hợp hoàn toàn bằng numpy (stereo, có không gian vang)."""
import sys, wave, math
import numpy as np, den_kich_ban as K
from motion import smooth, clamp
SR = 44100; L = int(K.END*SR)+SR; BUS = {k: np.zeros((L, 2)) for k in('nen', 'dong', 'nhac', 'vang')}; rng = np.random.default_rng(7); T = np.arange(L)/SR
def tt(d): return np.arange(int(d*SR))/SR
def add(bus, x, t, g=1., pan=0., rev=0.):
    i = int(t*SR); m = min(len(x), L-i); st = np.stack([x*math.cos((pan+1)*math.pi/4), x*math.sin((pan+1)*math.pi/4)], 1)[:m]*g*1.41; BUS[bus][i:i+m] += st
    if rev: BUS['vang'][i:i+m] += st*rev
def noise(n): return rng.normal(size=n)
def band(x, lo, hi):                                                          # lọc dải bằng FFT
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); X *= (1/(1+(lo/np.maximum(f, 1))**4))*(1/(1+(f/hi)**4)); return np.fft.irfft(X, len(x))
def env(t, a, r): return np.minimum(1, t/a)*np.exp(-np.maximum(0, t-a)/r)
def curve(pts): return np.interp(T, [p[0] for p in pts], [p[1] for p in pts])
# ---------- 1. không khí: gió, dế, phố xa. Lặng dần trước tiếng mèo và trước tiếng "tách" ----------
wind = band(noise(L), 120, 520); wind /= abs(wind).max(); wind *= .55+.45*np.sin(2*np.pi*.11*T+1)*np.sin(2*np.pi*.043*T)
gw = curve([(0, .0), (.4, .30), (4.2, .30), (4.7, .10), (5.6, .12), (6.6, .24), (10.6, .22), (11.15, .03), (11.9, .02), (12.4, .07), (22, .06)])
for c, p in((0, 1.), (1, .82)): BUS['nen'][:, c] += np.roll(wind, c*900)*gw*p*.45
gc = curve([(0, 0), (.6, 1), (4.3, 1), (4.75, .12), (5.7, .2), (7, .8), (10.7, .8), (11.2, .0), (13, .0), (15, .35), (22, .35)]); chirp = np.zeros(L)
for t0 in np.arange(.3, K.END, .92):
    for k in range(4): x = np.sin(2*np.pi*4300*tt(.03))*np.sin(np.pi*tt(.03)/.03)**2; i = int((t0+k*.055+rng.uniform(0, .01))*SR); chirp[i:i+len(x)] += x[:L-i]
BUS['nen'] += (chirp*gc)[:, None]*[.018, .034]
city = band(noise(L), 60, 240); city /= abs(city).max(); BUS['nen'] += (city*curve([(0, .035), (11, .025), (11.5, .004), (13.2, .02), (15, .07), (22, .05)]))[:, None]
# ---------- 2. tiếng động khớp hình ----------
def step(t, g=1., pan=0.):
    d = tt(.16); add('dong', np.sin(2*np.pi*(62*d+2.2*np.exp(-d*40)))*np.exp(-d*30), t, .24*g, pan, .25); n = band(noise(len(d)), 700, 3200)*np.exp(-d*45); add('dong', n/abs(n).max(), t, .085*g, pan, .3); n = band(noise(len(d)), 900, 2600)*np.exp(-((d-.055)/.02)**2); add('dong', n/abs(n).max(), t, .04*g, pan, .2)
for n in range(K.walk.n):
    t = K.walk.t0+(n+1)*K.walk.ts
    if t > .05: step(t-.02, .8+.2*(n % 2), .62-.13*n*.7)
for t in(K.STEP+.31, K.STEP+.64): step(t, .8, .2)
def cloth(t, d, g): x = tt(d); n = band(noise(len(x)), 500, 2400)*np.sin(np.pi*x/d)**2; add('dong', n/abs(n).max(), t, g, .1, .1)
for t, d, g in((4.0, .5, .05), (5.1, .22, .04), (8.85, .3, .035), (K.CR, .3, .07), (K.GO, .28, .09), (K.REL, .35, .05), (13.0, .4, .03)): cloth(t, d, g)
x = tt(.75); n = band(noise(len(x)), 350, 1500)*np.sin(np.pi*np.minimum(1, x/.75))**1.5; add('dong', n/abs(n).max(), 4.05, .075, .25, .1)       # tiếng thở dài
def meow(t, d, f0, g, pan, rev=.5):
    x = tt(d); u = x/d; f = f0*(1+.34*np.sin(np.pi*u**.75)-.10*u); ph = 2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*6.5*x)))/SR; o = np.zeros(len(x)); fo = 750+850*np.sin(np.pi*u)**1.2
    for h in range(1, 14): o += np.sin(h*ph)*(np.exp(-((h*f-fo)/420)**2)+.42*np.exp(-((h*f-2700)/600)**2)+.10/h)
    add('dong', o/abs(o).max()*np.minimum(1, u/.10)*np.minimum(1, (1-u)/.35)**1.3, t, g, pan, rev)
meow(4.80, .50, 610, .17, -.75, .8); meow(7.84, .36, 700, .14, -.15, .4); meow(15.92, .22, 780, .06, -.1, .3)
def click(t, g=1.):
    d = tt(.05)
    for f, a, k in((2400, .5, 220), (5200, .35, 300), (900, .6, 150)): add('dong', np.sin(2*np.pi*f*d)*np.exp(-d*k), t, a*g*.32, -.1, .35)
    add('dong', np.sin(2*np.pi*1500*d)*np.exp(-d*260), t-.06, .10*g, -.1, .2)
click(K.ON-.005, 1.15); click(12.08, .35)
hum = tt(1.6); add('dong', (np.sin(2*np.pi*100*hum)+.5*np.sin(2*np.pi*200*hum)+.25*np.sin(2*np.pi*300*hum))*np.minimum(1, hum*20)*np.exp(-hum*2.2)*np.array([K.lamp(K.ON+z) for z in hum[::441]]).repeat(441)[:len(hum)], K.ON, .045, -.1)
cr = tt(.3); add('dong', np.sin(2*np.pi*(520*cr+26*np.sin(2*np.pi*19*cr)))*np.sin(np.pi*cr/.3)*.6, 11.62, .018, -.1, .2)                      # dây kéo kêu cót két
def pop(t, m, g, pan): d = tt(1.3); f = 440*2**((m-69)/12); add('nhac', (np.sin(2*np.pi*f*d)+.35*np.sin(2*np.pi*2.756*f*d)*np.exp(-d*9)+.18*np.sin(2*np.pi*5.4*f*d)*np.exp(-d*18))*np.exp(-d*4.2)*np.minimum(1, d*500), t, g, pan, .7)
sc = [74, 76, 78, 81, 83, 86, 88, 90, 93, 95, 98]                                                                                             # Rê trưởng ngũ cung: mỗi cụm đèn một nốt
ev = [(t, sc[i], .075) for i, t in enumerate(sorted(K.LIT['lan']))]+[(K.LIT['sign'], 74, .10), (K.LIT['sign']+.02, 81, .08)]+[(K.LIT['bulb0']+k*.105, sc[(k*2+3) % 11], .036) for k in range(13)]+[(K.LIT['win0']+k*.13+rng.uniform(0, .05), sc[int(rng.integers(5, 11))], .022) for k in range(12)]
for i, (t, m, g) in enumerate(ev): pop(t, m, g, .7*math.sin(i*2.4))
pur0 = tt(K.END-16.3); pr = band(noise(len(pur0)), 60, 620); pr /= abs(pr).max(); br = .5+.5*np.sin(2*np.pi*pur0/1.3-1.2); add('dong', pr*(.55+.45*np.tanh(2.2*np.sin(2*np.pi*25*pur0)))*(.35+.65*br)*np.minimum(1, pur0/.5), 16.35, .16, -.35)    # mèo gừ gừ theo nhịp vuốt
for t in(18.02, 18.24): x = tt(.13); f = 330*(1+.12*np.sin(np.pi*x/.13)); o = sum(np.sin(h*2*np.pi*np.cumsum(f)/SR)*np.exp(-((h*330-900)/500)**2) for h in range(1, 9)); add('dong', o/abs(o).max()*np.sin(np.pi*x/.13), t, .045, .25, .3)
# ---------- 3. nhạc: vài nốt cô đơn (Si thứ) -> im -> nở ra Rê trưởng ----------
def piano(m, t, g, d=2.6, pan=0., soft=1.):
    x = tt(d); f = 440*2**((m-69)/12); o = sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*x)*a*np.exp(-x*(1.1+.75*h)*soft) for h, a in((1, 1), (2, .42), (3, .2), (4, .1), (5, .05)))
    add('nhac', o*np.minimum(1, x*260)*np.minimum(1, (d-x)*8), t, g, pan, .55)
for t, m, g in((.35, 66, .085), (1.35, 62, .075), (2.1, 59, .085), (2.12, 47, .06), (3.5, 61, .07), (4.05, 59, .065)): piano(m, t, g, 3., .1)
for t, m, g in((6.45, 71, .045), (7.45, 74, .05), (8.75, 66, .05), (9.62, 69, .06), (9.95, 73, .06)): piano(m, t, g, 2., -.1)
def pad(ms, a, b, g, at=.8, rl=1.2):
    x = tt(b-a+rl); e = np.minimum(1, x/at)*np.minimum(1, (b-a+rl-x)/rl); 
    for i, m in enumerate(ms):
        f = 440*2**((m-69)/12)
        for dt, p in((-.0022, -.7), (.0022, .7)): add('nhac', sum(np.sin(2*np.pi*f*(1+dt)*h*x+i)*q for h, q in((1, 1), (2, .3), (3, .12)))*e*(1+.08*np.sin(2*np.pi*.7*x+i)), a, g, p, .5)
pad((38, 50, 57, 62, 66), 12.75, 14.75, .021, 1.2); pad((43, 55, 59, 62, 69), 14.75, 16.6, .020, .5); pad((45, 57, 61, 64, 69), 16.6, 18.1, .016, .5); pad((38, 50, 57, 62, 66, 74), 18.1, 20.4, .020, .5, 1.4)
mel = [(12.95, 74), (13.45, 78), (13.95, 81), (14.75, 83), (15.1, 81), (15.45, 78), (16.6, 76), (16.95, 78), (17.3, 81), (18.1, 78), (18.5, 74), (19.1, 78), (19.5, 86)]
for t, m in mel: piano(m, t, .085, 2.2, .1, .8); piano(m-12, t, .035, 2., -.1)
for t, m in((12.75, 38), (14.75, 43), (16.6, 45), (18.1, 38)): piano(m, t, .11, 3., 0); piano(m+12, t+.02, .05, 3., 0)
# ---------- vang và trộn ----------
n = int(1.9*SR); ir = rng.normal(size=(n, 2))*np.exp(-np.arange(n)/SR*3.6)[:, None]; ir[:int(.018*SR)] = 0; ir = np.stack([band(ir[:, c], 220, 4200) for c in(0, 1)], 1); ir /= np.sqrt((ir**2).sum(0)); N = L+n
wet = np.stack([np.fft.irfft(np.fft.rfft(BUS['vang'][:, c], N)*np.fft.rfft(ir[:, c], N), N)[:L] for c in(0, 1)], 1)
key = np.abs(BUS['dong']).max(1); k = int(.03*SR); key = np.convolve(key, np.ones(k)/k, 'same'); duck = 1-.35*np.clip(key/.12, 0, 1); duck = np.convolve(duck, np.ones(k*4)/(k*4), 'same')      # nhạc nhường tiếng động chính
mix = BUS['nen']+BUS['dong']+(BUS['nhac']*1.0)*duck[:, None]+wet*.34; mix = mix[:int(K.END*SR)]; f = np.ones(len(mix)); q = int(.9*SR); f[-q:] = np.cos(np.linspace(0, np.pi/2, q))**1.3; mix *= f[:, None]
mix = np.tanh(mix*2.3); mix *= .84/abs(mix).max(); w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
r = lambda a, b: 20*math.log10(np.sqrt((mix[int(a*SR):int(b*SR)]**2).mean())+1e-9)
print('RMS dB:', {n: round(r(a, b), 1) for n, a, b in(('đi bộ', .5, 3.4), ('lặng 1', 4.72, 4.8), ('meo', 4.85, 5.2), ('nghĩ', 8.6, 10.4), ('LẶNG trước tách', 11.3, 11.6), ('tách', 11.91, 11.96), ('đèn lan', 12.9, 15.5), ('kết', 17, 20))}, 'đỉnh', round(20*math.log10(abs(mix).max()), 1))
