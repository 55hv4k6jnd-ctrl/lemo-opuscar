"""Con mèo ngồi: dựng khối và diễn (đầu, tai, mắt, đuôi trễ nhịp dần từ gốc ra ngọn)."""
from motion import *
CB = dict(z=0., head=(0, 0, 0), gaze=(0, 0), lid=1., ear=0., pupil=.55, tail=(20, 0), sq=0., glow=0., yaw=0., sad=0., meow=0.)
def simulate(dur, ctl, pre=1.2, sub=10):
    dt = 1/(FPS*sub); out = []; g = lambda t: {**CB, **ctl(t)}; c = g(-pre)
    sp = {k: Spring(f, z, 0, V(*c[k]) if hasattr(c[k], '__len__') else float(c[k])) for k, f, z in(('head', 3.4, .62), ('gaze', 11, 1), ('ear', 6, .4), ('pupil', 5, .8), ('tail', 1.6, .6), ('sq', 6, .45), ('yaw', 2.5, .8), ('sad', 4, .9), ('meow', 14, .9))}; dz = Drag(4, .25, 40, 25); hist = []
    for n in range(-int(FPS*pre)*sub, round(dur*FPS)*sub):
        t = n*dt; c = g(t); S = {k: s.step(c[k], dt) for k, s in sp.items()}; S.update(t=t, z=c['z'], lid=c['lid'], glow=c['glow']); S['head'] = S['head']+V(noise(t, 11, .4), noise(t, 12, .3)*1.2, noise(t, 13, .3)*1.5)
        S['ear'] = float(S['ear'])+dz.step(c['z'], dt)+8*max(0, math.sin(t*2.1+1))**24; S['br'] = .018*math.sin(2*math.pi*.5*t); hist.append(S['tail']+V(9*math.sin(t*2.3), 15*math.sin(t*1.7)))
        S['seg'] = [hist[max(0, len(hist)-1-int(k*.075/dt))] for k in range(6)]
        if n >= 0 and n % sub == 0: out.append(S)
    return out
def build(R_):
    """R_ = module rig. Trả về dict các khớp."""
    r = R_; W, D, P = r.mat('EFE9F4', .6), r.mat('5B4E70', .6), r.mat('F08A8A', .5); eye = r.mat('F2E27A', .3, .9); O = {}
    o = O['root'] = r.empty(); b = O['body'] = r.empty((0, 0, 0), o)
    r.box((.66, .62, .74), (0, .02, .40), W, b, .2, taper=.78); r.box((.5, .1, .4), (0, .32, .55), D, b, .05)
    for s in(-1, 1): r.ball((.19, .28, .22), (s*.29, -.02, .2), W, b); r.box((.17, .24, .34), (s*.13, -.30, .17), W, b, .07); r.box((.18, .2, .1), (s*.13, -.36, .05), W, b, .045)
    h = O['head'] = r.empty((0, -.10, .78), b); r.box((.90, .66, .66), (0, 0, .28), W, h, .2); r.box((.5, .5, .2), (.24, .1, .55), D, h, .09); F = -.335; O['ear'] = []
    for s in(-1, 1):
        e = r.empty((s*.29, .04, .54), h); O['ear'].append(e); r.cyl(.17, .30, (0, 0, .13), D if s > 0 else W, e, r2=.03); r.cyl(.10, .2, (0, -.075, .11), P, e, r2=.015)
        for k in(-1, 0, 1): r.tube([(s*.26, F, .17+k*.045), (s*.56, F-.04, .18+k*.085)], .008, D, h)
    O['eye'] = []; O['pup'] = []; O['shut'] = []; O['iris'] = []
    for s in(-1, 1):
        e = r.empty((s*.205, F, .32), h); O['eye'].append(e); r.poly(r.ell(.135, .15), (0, 0, 0), r.INK, e, .02); O['iris'].append(r.poly(r.ell(.118, .133), (0, -.012, 0), eye, e, .02))
        p = r.empty((0, -.026, 0), e); O['pup'].append(p); r.poly(r.ell(.095, .115), (0, 0, 0), r.INK, p, .014); q = r.empty((0, -.012, 0), e); r.poly(r.ell(.03, .034), (-.04, -.026, .05), r.WHITE, q, .014)
        O['shut'].append(r.tube([(.11*math.cos(R(a)), 0, .05*math.sin(R(a))+.02) for a in range(195, 346, 15)], .016, r.INK, h, (s*.205, F-.01, .30)))
    r.ball((.045, .03, .032), (0, F-.01, .19), P, h); O['mouth'] = [r.tube([(s*.055+.055*math.cos(R(a)), 0, .045*math.sin(R(a))) for a in range(180, 361, 20)], .012, r.INK, h, (0, F-.005, .145)) for s in(-1, 1)]
    par = r.empty((0, .30, .14), b); O['tail'] = [par]; ch = [(par, .16)]
    for k in range(6):
        r.ball((.085-.006*k, .12, .085-.006*k), (0, .08, 0), W if k < 4 else D, par)
        if k < 5: par = r.empty((0, .145, 0), par); O['tail'].append(par)
    return O
