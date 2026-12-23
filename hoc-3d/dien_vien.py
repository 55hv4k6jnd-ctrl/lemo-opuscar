"""Bộ máy diễn xuất: đưa kịch bản tư thế ctl(t) -> mọi khớp ở từng khung, tự thêm lò xo, trễ nhịp, thở, IK chân tay.
ctl(t) trả về dict, thiếu mục nào dùng mặc định. Góc tính bằng độ, trong hệ của nhân vật (mặt nhìn về -Y)."""
from motion import *
LA, LB, LT, LS = .54, .58, .37, .37
BASE = dict(root=(0, 0, 0), hz=0., hip=(0, 0), body=(0, 0, 0), head=(0, 0, 0), gaze=(0, 0), brow=0., bang=2., lid=1., happy=False, mouth=('smile', 1),
            aL=(1.02, 15, -3), aR=(1.02, 16, 6), curl=(.15, .15), feet=None, alive=1., st=0., reachR=None, reachL=None, pop=0.)

def rz(yaw): return rot(0, 0, yaw)

class Walk:
    """Dáng đi: tiếp đất - lún - lướt qua - vươn. ts: giây mỗi bước (10-12 khung là tự nhiên), L: sải chân, n: số lần đưa chân."""
    def __init__(s, end, yaw, n=5, L=.62, ts=.42, t0=0., bounce=1.):
        s.yaw, s.n, s.L, s.ts, s.t0, s.b = yaw, n, L, ts, t0, bounce
        s.d = V(math.sin(R(yaw)), -math.cos(R(yaw)), 0); s.o = V(end[0], end[1], 0)-s.d*L*(n-1); s.t1 = t0+n*ts
        s.pl = [[(0, 0.)], [(0, 0.)]]                                          # các điểm đặt chân: (bước kết thúc, quãng đường)
        for k in range(n): s.pl[k % 2].append((k+1, min(k+1, n-1)*L))
    def foot(s, i, p):
        a = s.pl[i][0]; q = a[1]; u = -1.
        for e, x in s.pl[i][1:]:
            if p >= e: q = x; a = (e, x)
            elif p > e-1: u = p-(e-1); u = clamp((u-.10)/.86); return a[1]+(x-a[1])*smooth(0, 1, u)*1., u, x > a[1]
            else: break
        return q, None, False
    def prog(s, p): return sum((s.foot(0, p+w)[0]+s.foot(1, p+w)[0])/2 for w in np.linspace(-.5, .5, 11))/11
    def at(s, t):
        p = (t-s.t0)/s.ts; on = smooth(-.3, .5, p)*(1-smooth(s.n-.9, s.n+.1, p)); root = s.o+s.d*s.prog(p); side = rz(s.yaw)@V(1, 0, 0); feet = []
        for i, sg in enumerate((-1, 1)):
            q, u, mv = s.foot(i, p); z = .3; roll = 0.
            if u is not None and mv:
                z += .15*math.sin(math.pi*u)**.8*s.b+.05*(1-u)*smooth(0, .15, u); roll = 38*(1-smooth(.12, .55, u))*smooth(0, .12, u)-20*smooth(.6, .92, u)*(1-smooth(.96, 1., u))
            w = s.o+s.d*q+side*sg*.25; feet.append((w[0], w[1], z, roll, s.yaw))
        c = math.cos(2*math.pi*(p-.62)); sw = math.sin(math.pi*(p+.5)); swl = math.sin(math.pi*(p+.38))     # tay trễ hơn chân
        lean = math.sin(math.pi*(p))                                                                       # đổ trọng tâm sang chân trụ
        k = 1 if int(math.floor(p)) % 2 == 0 else 1
        return dict(root=(root[0], root[1], s.yaw), feet=feet, hz=(-.055+.05*c*s.b)*on, hip=(.05*lean*on, 0), body=(4*on, 2.6*lean*on, -7*sw*on), head=(-2*on+1.6*c*on, -1.6*lean*on, 5*sw*on),
                    aL=(1.0, 15, -3-30*swl*on), aR=(1.0, 15, -3+30*swl*on), alive=1-on, on=on)

def simulate(dur, ctl, pre=1.2, sub=10, seed=0):
    dt = 1/(FPS*sub); out = []; get = lambda t: {**BASE, **ctl(t)}; c = get(-pre); W = lambda k: V(*c[k]) if hasattr(c[k], '__len__') else float(c[k])
    sp = dict(body=Spring(3.4, .62, .2, W('body')), head=Spring(2.7, .62, 0, W('head')), gaze=Spring(11, 1, 0, W('gaze')), brow=Spring(6, .7, 0, W('brow')), browx=Spring(4, .8, 0, W('brow')), bang=Spring(5, .8, 0, W('bang')),
              aL=Spring(3.3, .62, 0, W('aL')), aR=Spring(3.6, .66, 0, W('aR')), st=Spring(7, .55, 0, W('st')), hs=Spring(5, .4, 0, 0.), hl=Spring(5.5, .42, .3, V(0, 0, -1)), hr=Spring(5.5, .42, .3, V(0, 0, -1)), hip=Spring(3, .85, 0, W('hip')), curl=Spring(8, .7, 0, W('curl')), pop=Spring(5, .4, 0, W('pop')))
    dr = dict(armz=Drag(2.6, .3, 9, 45), headp=Drag(3., .35, 2.4, 14), neck=Drag(4.2, .35, .35, .1), hair=[Drag(3.4+.35*i, .2, 60+6*i, 22) for i in range(9)], sz=[Drag(2.3+.4*i, .16, 75, 70) for i in range(2)], sx=[Drag(1.9+.3*i, .15, 90, 38) for i in range(2)])
    for n in range(-int(FPS*pre)*sub, round(dur*FPS)*sub):
        t = n*dt; c = get(t); al = c['alive']; x, y, yaw = c['root']; RZ = rz(yaw); T = V(x, y, 0); loc = lambda p: RZ.T@(np.asarray(p, float)-T); N = lambda k, f: noise(t, k+seed, f)
        hip = sp['hip'].step(c['hip'], dt); P = V(hip[0], hip[1], 1+c['hz']); body = sp['body'].step(c['body'], dt)+V(.5*N(1, .5), 1.*N(2, .4), 1.2*N(3, .3))*al
        st = float(sp['st'].step(c['st'], dt)); br = .013*math.sin(2*math.pi*.42*t+seed)*al; az = dr['armz'].step(P[2], dt)
        hd = sp['head'].step(c['head'], dt)+V(-dr['headp'].step(P[2], dt), 0, 0)+V(.9*N(4, .45), .9*N(5, .35), 1.1*N(6, .3))*al
        S = dict(t=t, root=(x, y, yaw), hip=P, body=body, bs=((1+br)/math.sqrt(1+st), 1+st), head=hd, gaze=sp['gaze'].step(c['gaze'], dt), brow=float(sp['brow'].step(c['brow'], dt)), bang=float(sp['bang'].step(c['bang'], dt)), lid=c['lid'], happy=c['happy'], curl=sp['curl'].step(c['curl'], dt), pop=float(sp['pop'].step(c['pop'], dt)))
        S['browx'] = float(sp['browx'].step(S['brow'], dt)); S['mouth'] = c['mouth']; S['aL'] = sp['aL'].step(c['aL'], dt)+V(0, az*.9, 0); S['aR'] = sp['aR'].step(c['aR'], dt)+V(0, az*(.9 if not c['reachR'] else 0), 0)
        B = rot(*body); S['B'] = B; sx, sz = S['bs']; at = lambda X, Y, Z: P+B@V(X*sx, Y*sx, Z*sz); S['neck'] = at(0, -.02, 1.25); S['arm'] = []; S['leg'] = []; feet = c['feet'] or [(None,)*5]*2
        for i, s in enumerate((-1, 1)):
            sh = at(s*.6, 0, .95); r, a, f = S[('aL', 'aR')[i]]; w = sh+B@arm_dir(s, a, f)*r; q = c[('reachL', 'reachR')[i]]
            pl = B@V(s*.5, .75, -.6); w0 = w
            if q:                                                                                                # lòng bàn tay (không phải cổ tay) phải chạm đích
                g = loc(q[0]); w = g-norm(g-sh)*.36
                for _ in range(8): e, u = ik(sh, w, LA, LB, pl); w = g-norm(u-e)*.36
                w = lerp(w0, w, q[1])
            e, w = ik(sh, w, LA, LB, pl); S['arm'].append((sh, e, w)); hp = at(s*.31, 0, -.04)
            if feet[i][0] is None: g = V(s*.33, 0, .3); ro, fy = 0., s*7.
            elif len(feet[i]) == 4: g = V(*feet[i][:3]); ro, fy = feet[i][3], s*7.                              # toạ độ theo nhân vật
            else: g = loc(feet[i][:3]); ro, fy = feet[i][3], feet[i][4]-yaw+s*5
            kn, an = ik(hp, g, LT, LS, V(s*.18, -1, 0)); S['leg'].append((hp, kn, an, ro, fy))
        S['nz'] = dr['neck'].step(P[2], dt); S['hs'] = float(sp['hs'].step(st*.55, dt)); S['hd'] = [norm(sp[k].step(norm(S['arm'][i][2]-S['arm'][i][1]), dt)) for i, k in enumerate(('hl', 'hr'))]
        wx = (RZ@S['neck']+T); lx = RZ.T@wx; S['hair'] = [d.step(S['neck'][2], dt) for d in dr['hair']]; S['str'] = [(dr['sz'][i].step(P[2], dt), dr['sx'][i].step(lx[0], dt)) for i in range(2)]
        S['handR'] = RZ@(S['arm'][1][2]+S['hd'][1]*.40)+T
        if n >= 0 and n % sub == 0: out.append(S)
    return out

def feet_at(x, y, yaw, w=.27): return [(*(V(x, y, .3)+rz(yaw)@V(s*w, 0, 0)), 0., yaw) for s in(-1, 1)]
def step_to(t, a, b, t0, ts=.36, first=0, h=.12):
    """Bước tại chỗ từ thế chân a sang b, từng chân một; hông dồn sang chân trụ TRƯỚC khi chân kia nhấc. Trả về (feet, root xy, yaw, nghiêng hông)."""
    f = [None, None]; k = [0, 0]; hipx = 0.
    for n in(0, 1):
        i = first if n == 0 else 1-first; u = clamp((t-t0-n*ts)/ts); e = smooth(.05, .95, u); k[i] = e
        f[i] = (lerp(a[i][0], b[i][0], e), lerp(a[i][1], b[i][1], e), .3+h*math.sin(math.pi*u)**.9, 24*math.sin(math.pi*clamp(u*2)) if u < .5 else -12*math.sin(math.pi*clamp(u*2-1)), lerp(a[i][4], b[i][4], e))
        hipx += (1 if i == 0 else -1)*.08*math.sin(math.pi*clamp((t-t0-n*ts+.1)/(ts+.1)))
    m = sum(k)/2; A = (V(*a[0][:2])+V(*a[1][:2]))/2; B = (V(*b[0][:2])+V(*b[1][:2]))/2
    return f, lerp(A, B, m), lerp(a[0][4], b[0][4], m), hipx
