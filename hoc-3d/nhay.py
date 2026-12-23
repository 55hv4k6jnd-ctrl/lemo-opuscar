"""Bài tập: nhảy bắt ngôi sao. after() = áp dụng kỹ thuật, before() = để máy nội suy mặc định.
Mỗi hàm trả về một trạng thái cho mỗi khung; dung_phim.py mới đưa vào Blender."""
from motion import *
END, N = 4.8, int(4.8*FPS)
STAR = V(1.55, -.45, 4.0); LA, LB, LT, LS = .54, .58, .37, .37   # sao; dài tay trên/dưới, đùi/cẳng
TAKE, V0, G, Z0, Z1 = 1.89, 7.2, 28.8, .22, .12
_, _, LAND, VL = jump(0, TAKE, Z0, V0, G, Z1); GRAB = TAKE+V0/G

def skeleton(S):
    """Từ các núm điều khiển -> vị trí khớp trong không gian (tay chân giải bằng IK)."""
    B = rot(*S['body']); S['B'] = B; sx, sz = S['bs']; at = lambda x, y, z: S['hip']+B@V(x*sx, y*sx, z*sz)
    S['neck'] = at(0, -.02, 1.25); S['H'] = rot(*S['head']); S['arm'] = []; S['leg'] = []
    for i, s in enumerate((-1, 1)):
        sh = at(s*.6, 0, .95); r, a, f = S['arms'][i]; w = sh+B@arm_dir(s, a, f)*r
        k = S.get('reach', 0) if i else 0
        if k > 0: w = lerp(w, STAR-norm(STAR-sh)*.36, k)
        e, w = ik(sh, w, LA, LB, B@V(s*.5, .75, -.6)); S['arm'].append((sh, e, w))
        hp = at(s*.31, 0, -.04); x, y, z, roll = S['feet'][i]; kn, an = ik(hp, V(x, y, z), LT, LS, V(s*.18, -1, 0)); S['leg'].append((hp, kn, an, roll))
    return S

def after():
    sub = 10; dt = 1/(FPS*sub); out = []
    sp = dict(body=Spring(3.4, .62, .2, V(0, 0, 0)), head=Spring(2.7, .62, 0, V(0, 0, -3)), gaze=Spring(11, 1, 0, V(0, 0)), brow=Spring(6, .7, 0, 0.),
              browx=Spring(4, .8, 0, 0.), aL=Spring(3.3, .62, 0, V(1.02, 16, -4)), aR=Spring(3.6, .66, 0, V(1.02, 16, 8)), st=Spring(7, .55, 0, 0.), hs=Spring(5, .4, 0, 0.),
              hl=Spring(5.5, .42, .3, V(0, 0, -1)), hr=Spring(5.5, .42, .3, V(0, 0, -1)), hipx=Spring(2.5, .9, 0, 0.), hipy=Spring(3, .8, 0, 0.), pop=Spring(5, .4, 0, 0.), curl=Spring(8, .7, 0, .15))
    dr = dict(armz=Drag(2.6, .3, 9, 45), headp=Drag(3., .35, 2.4, 14), neck=Drag(4.2, .35, .35, .1), hair=[Drag(3.4+.35*i, .2, 60+6*i, 22) for i in range(9)],
              sz=[Drag(2.3+.4*i, .16, 75, 70) for i in range(2)], sx=[Drag(1.9+.3*i, .15, 90, 38) for i in range(2)])
    for n in range(-FPS*sub, N*sub):
        t = n*dt; air = TAKE <= t < LAND
        # --- hông: lấy đà -> bung -> parabol -> nén khi chạm đất (vận tốc nối liền ở mọi chỗ)
        if t < TAKE-.164: z = -.34*smooth(1.27, 1.6, t)-.03*smooth(1.6, 1.72, t)
        elif t < TAKE: u = (t-TAKE+.164)/.164; z = -.37+.59*u*u
        elif air: z = jump(t, TAKE, Z0, V0, G, Z1)[0]
        else:
            u = t-LAND; wn = 9.4; ze = .62; wd = wn*math.sqrt(1-ze*ze); z = math.exp(-ze*wn*u)*(Z1*math.cos(wd*u)+(VL+ze*wn*Z1)/wd*math.sin(wd*u))
        for t0, a in((3.42, .035), (3.68, .035), (3.98, .075)):                   # cười: hai nhịp nhỏ, một nhịp to
            u = (t-t0)/.26
            if 0 < u < 1: z -= a*math.sin(math.pi*u)**2
        vz = V0-G*(t-TAKE) if air else 0.; alive = 1-smooth(1.1, 1.3, t)+smooth(2.9, 3.2, t)
        dx = .14*clamp((t-TAKE)/(LAND-TAKE))
        hx = dx+sp['hipx'].step(pose(t, [(-1, .03), (.55, .05), (1.27, -.05), (1.75, .0), (2.9, -.03), (3.2, .02)]), dt); hy = sp['hipy'].step(pose(t, [(-1, 0), (1.27, .15), (1.74, 0), (2.36, .1), (2.6, 0)]), dt)
        body = sp['body'].step(pose(t, [(-1, V(0, 0, 0)), (.66, V(-3, 2, 5)), (1.27, V(25, -3, -13)), (1.74, V(-9, 8, 12)), (2.05, V(-2, 11, 14)), (2.24, V(11, 3, 8)), (2.42, V(20, -1, 5)), (2.56, V(0, -2, 3)), (3.22, V(-3, -3, 0))]), dt)
        body = body+V(.5*noise(t, 1), 1.0*noise(t, 2, .4), 1.2*noise(t, 3, .3))*alive
        st = sp['st'].step(.016*abs(vz) if air else (.09 if TAKE-.12 < t < TAKE else z*.42), dt); br = .013*math.sin(2*math.pi*.42*t)*alive
        P = V(hx, hy, 1+z)
        # --- đầu theo sau mắt 3 khung; quán tính làm đầu gật khi chạm đất
        hd = sp['head'].step(pose(t, [(-1, V(0, 0, -4)), (.60, V(-13, 5, 23), .22), (1.33, V(-7, 2, 18), .3), (1.80, V(-20, 8, 20)), (2.14, V(11, 2, 12), .22), (2.62, V(5, 9, 25), .25), (3.14, V(-3, -8, 2), .25), (3.95, V(-7, 6, -3), .25)]), dt)
        hd = hd+V(dr['headp'].step(P[2], dt)*-1, 0, 0)+V(.9*noise(t, 4, .45), .9*noise(t, 5, .35), 1.1*noise(t, 6, .3))*alive
        gz = sp['gaze'].step(pose(t, [(-1, V(0, 0)), (.17, V(-.02, .01)), (.50, V(.075, .075)), (2.19, V(.01, -.07)), (2.56, V(.075, -.04)), (2.86, V(.05, -.015)), (3.08, V(0, 0))], .03), dt)
        bw = sp['brow'].step(pose(t, [(-1, 0), (.54, .10), (1.27, -.07), (1.78, .11), (2.36, -.04), (2.6, .08), (3.2, .05)]), dt); bx = sp['browx'].step(bw, dt)
        # --- tay: mỗi tay một nhịp, cộng quán tính theo gia tốc thân
        az = dr['armz'].step(P[2], dt); q = V(0, az, 0)
        aL = sp['aL'].step(pose(t, [(-1, V(1.02, 15, -3)), (1.24, V(.95, 38, -48), .3), (1.77, V(.95, 108, 26)), (2.12, V(1.0, 78, 5)), (2.46, V(1., 42, 14)), (2.8, V(1.02, 17, 2)), (3.22, V(.62, 34, 48))]), dt)
        aR = sp['aR'].step(pose(t, [(-1, V(1.02, 16, 6)), (1.20, V(.92, 36, -44), .3), (1.75, V(1.08, 142, 18)), (2.26, V(1.02, 112, 20)), (2.50, V(.74, 74, 38)), (3.18, V(.70, 82, 34))]), dt)
        curl = sp['curl'].step(.95 if t > GRAB-.02 else (.75 if 1.3 < t < 1.75 else .12), dt); pop = sp['pop'].step(1. if t > 3.2 else 0., dt)
        # --- chân: không trượt, bàn chân lăn qua mũi khi bật và khi chạm
        feet = []
        for i, s in enumerate((-1, 1)):
            lag = .018*i; ru = smooth(TAKE-.15, TAKE-.01, t)*35; x = s*.33+dx*(t >= TAKE); y = 0.
            if t < TAKE: roll = ru; za = .3+.40*math.sin(R(roll)); y = -.40*(1-math.cos(R(roll)))
            elif air:
                k = (t-TAKE)/(LAND-TAKE); tuck = math.sin(math.pi*k)**1.3; roll = lerp(35, 17, smooth(.45, 1, k))+18*tuck; leg = .69-(.10+.12*i)*tuck; za = 1+z-.04-leg+.04*(1-k); y = .20*tuck-.05*k
                if k > .8: za = lerp(za, .42, smooth(.8, 1, k))
            else: roll = 17*(1-smooth(LAND+lag, LAND+.075+lag, t)); za = .3+.40*math.sin(R(roll)); y = -.40*(1-math.cos(R(roll)))
            feet.append((x, y, za, roll))
        S = dict(t=t, hip=P, body=body, bs=((1+br)/math.sqrt(1+st), 1+st), head=hd, arms=[aL+q*.9, aR+q*(.9 if t < 1.7 or t > 2.6 else 0)], feet=feet,
                 reach=smooth(1.93, 2.09, t)*(1-smooth(2.15, 2.32, t)), gaze=gz, brow=bw, browx=bx, curl=curl, pop=pop, mb=True)
        S['nz'] = dr['neck'].step(P[2], dt); S['hs'] = sp['hs'].step(st*.55, dt)
        skeleton(S)
        S['hd'] = [norm(sp[k].step(norm(S['arm'][i][2]-S['arm'][i][1]), dt)) for i, k in enumerate(('hl', 'hr'))]
        nk = S['neck']; S['hair'] = [d.step(nk[2], dt) for d in dr['hair']]
        S['str'] = [(dr['sz'][i].step(P[2], dt), dr['sx'][i].step(nk[0], dt)) for i in range(2)]
        S['lid'] = min(blink(t, [.55, 3.06]), blink(t, [1.24], 1, 1, 2), blink(t, [LAND-.02], 1, 3, 4)); S['happy'] = t > 3.33
        S['mouth'] = ('o', .5+.3*smooth(.6, .72, t)) if .6 < t < 1.22 else ('o', 1.15) if 1.80 < t < 2.34 else ('grin', .55+.45*float(pop)+.22*sum(math.sin(math.pi*clamp((t-a)/.26))*b for a, b in((3.42, .5), (3.68, .5), (3.98, 1)))) if t > 3.2 else ('smile', 1)
        if n >= 0 and n % sub == 0: out.append(S)
    return finish(out, GRAB)

def before():
    """Cùng câu chuyện, cùng tư thế chính, nhưng mọi bộ phận chung key và để máy tự nối."""
    out = []; A, B, C, D, E, F = .5, .95, 1.6, 2.12, 2.64, 3.1
    for n in range(N):
        t = n/FPS; T = lambda *v: track(t, list(zip((0, A, B, C, D, E, F, F+.35), v)))
        z = T(0, 0, 0, 0, 1.12, 0, 0, 0)[()]; z0 = V(0, 0, 0)
        S = dict(t=t, hip=V(T(0, 0, 0, 0, .07, .14, .14, .14)[()], 0, 1+z), body=T(z0, z0, z0, z0, V(0, 8, 8), z0, z0, z0), bs=(1, 1), head=T(z0, z0, V(-13, 5, 23), V(-13, 5, 23), V(-13, 5, 20), z0, V(5, 5, 22), V(0, 0, 0)),
                 arms=[T(*[V(1.02, 15, 0)]*8), T(*[V(1.02, 15, 0)]*4, V(1.06, 140, 18), V(.74, 74, 38), V(.74, 74, 38), V(.74, 74, 38))], reach=smooth(C, D, t)*(1-smooth(D, E, t)),
                 feet=[(s*.33+T(0, 0, 0, 0, .07, .14, .14, .14)[()], 0, .3+z, 0) for s in(-1, 1)], gaze=T(V(0, 0), V(0, 0), V(.06, .06), V(.06, .06), V(.06, .06), V(0, 0), V(.06, -.03), V(0, 0)), brow=0., browx=0., curl=.5, pop=1., mb=False, nz=0., hs=0.)
        skeleton(S); S.update(hd=[norm(S['arm'][i][2]-S['arm'][i][1]) for i in(0, 1)], hair=[0]*9, str=[(0, 0)]*2, lid=1., happy=False, mouth=('grin', 1) if t > F+.17 else ('smile', 1)); out.append(S)
    return finish(out, D)

def finish(out, grab):
    for S in out:
        t = S['t']; S['grab'] = t-grab; h = t >= grab
        S['star'] = S['arm'][1][2]+S['hd'][1]*.40 if h else STAR+V(0, 0, .05*math.sin(t*3.4)*(1-smooth(grab-.4, grab, t)))
        S['spin'] = 90*t if not h else 90*grab*(1-smooth(0, .3, t-grab))
    return out
