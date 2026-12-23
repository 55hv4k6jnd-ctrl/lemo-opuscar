"""ĐÈN CUỐI PHỐ: diễn xuất, ánh sáng theo thời gian và phân cảnh, thuần numpy (chạy file này để soát lỗi trong vài giây)."""
from motion import *
from dien_vien import Walk, simulate, feet_at, step_to, rz
import meo; from may_quay import Shot, solve, soat, project
END = 20.9; ON = 11.92; TT = 15.6                                         # ON: đèn sáng. TT: bước nhảy thời gian, giấu sau cảnh 7
P1, P2, P3, C = V(1.15, -.75), V(.62, -.95), V(.02, -1.02), V(-1.38, -1.0)   # chỗ dừng, chỗ với tay, chỗ ngồi xổm, con mèo
LAMP, KNOB = V(-.64, -.62, 4.75), V(-.64, -.62, 3.06)
walk = Walk(P1, -68, n=9, L=.45, ts=.5, t0=-.6, bounce=.75); STOP = walk.t1
FA = [(*(P1[k]+(-1 if i == 0 else 1)*.25*(math.cos(R(-68)), math.sin(R(-68)))[k] for k in(0, 1)), .3, 0., -68) for i in(0, 1)]; FB = feet_at(*P2, -34); FC = feet_at(*P3, -52, .30)
STEP = 9.72; CR, GO, GRAB, REL = 10.42, 10.72, 11.10, 12.55; PULL = 11.80
def knob(t): return KNOB+V(0, 0, 1)*(.04*smooth(11.62, 11.74, t)-.26*smooth(PULL, ON, t)+.22*smooth(12.05, 12.3, t)+(.05*math.exp(-3*(t-REL))*math.cos(17*(t-REL)) if t > REL else 0))
BL = (3.98, 5.02, 6.0, 8.72, 9.60, 10.40, 12.62, 13.9, 15.1); BLC = (.9, 6.92, 8.2, 9.9, 12.3, 14.2)

def boy1(t):
    w = walk.at(t); c = dict(lid=min(blink(t, BL), pose(t, [(-2, .68), (4.98, 1., .12), (6.2, .95)]))); on = w['on']; P = lambda k, d=.12: pose(t, k, d)
    sigh = math.sin(math.pi*clamp((t-4.0)/.95))**2
    c['root'] = w['root']; c['feet'] = w['feet']; hx = w['hip'][0]; hz = w['hz']-.035*sigh; an = V(*w['aL']), V(*w['aR'])
    if t >= STEP: f, r, yw, hx = step_to(t, FA, FB, STEP, .33, 0); c['feet'] = f; c['root'] = (r[0], r[1], yw); hz = -.05*math.sin(math.pi*clamp((t-STEP)/.66))
    k = P([(-1, 0), (CR, 1, .2), (GO, -.62, .16), (REL+.05, 0, .3)]); hz += -.20*max(0, k)+.10*max(0, -k)/.62; toe = max(0, -k)/.62     # nhún lấy đà rồi kiễng chân
    if toe > 0: c['feet'] = [(x[0], x[1], x[2]+.11*toe, 30*toe, x[4]) for x in c['feet']]
    c['hz'] = hz; c['hip'] = (hx-.06*toe, 0)
    c['body'] = V(*w['body'])+P([(-2, V(9, 0, 0)), (3.95, V(8, 0, 14), .3), (5.15, V(3, -3, 16), .3), (8.95, V(-3, 0, 14), .35), (STEP, V(3, 0, 0), .5), (CR, V(11, 2, 0), .22), (GO, V(-5, -9, -8), .2), (REL, V(-2, 0, 0), .35), (13.1, V(-5, 2, 6), .5), (14.2, V(-4, -2, -8), .6)])+V(5*sigh, 0, 0)
    c['head'] = V(*w['head'])+P([(-2, V(17, 0, 4)), (4.1, V(15, 3, 12), .4), (5.14, V(9, -6, -3), .22), (8.86, V(-19, 2, 6), .3), (9.28, V(-15, 9, 6), .3), (STEP, V(-12, 0, 0), .3), (CR, V(-4, 0, 0), .2), (GO, V(-17, 6, -6), .2), (REL, V(-15, 0, 4), .3), (13.05, V(-20, -7, 50), .5), (14.1, V(-18, 7, -22), .6), (15.2, V(-6, 0, 4), .5)])+V(4*sigh, 0, 0)
    c['gaze'] = P([(-2, V(-.02, -.075)), (4.3, V(.02, -.085), .1), (5.02, V(-.085, -.07), .04), (8.68, V(-.05, .085), .04), (9.28, V(-.075, -.05), .04), (9.55, V(-.05, .085), .04), (12.95, V(.075, .08), .05), (13.98, V(-.075, .075), .05), (14.95, V(-.07, -.05), .05)])
    c['brow'] = P([(-2, -.03), (5.0, .10, .08), (8.7, .08), (9.62, .17, .06), (CR, -.02), (GO, .08), (12.0, .17, .06), (14.0, .13)]); c['bang'] = P([(-2, 17), (5.0, 11), (8.7, 7), (9.62, 2), (CR, -9), (GO, -2), (12.0, 6)])
    c['mouth'] = ('frown', 1) if t < 5.04 else ('o', .42) if t < 5.75 else ('flat', 1) if t < 9.62 else ('smile', 1) if t < CR else ('flat', 1) if t < 11.95 else ('o', .95) if t < 13.0 else ('grin', .75+.25*smooth(13, 13.25, t))
    dl, dr = V(1.03, 11, 2), V(1.03, 11, 4); c['aL'] = an[0]*on+dl*(1-on); c['aR'] = an[1]*on+dr*(1-on)
    q = P([(-1, V(0, 0, 0)), (CR, V(-.05, 8, -34), .25), (GO, V(0, 0, 0), .15), (12.75, V(-.10, 30, 22), .4), (14.4, V(-.05, 12, 10), .5)]); c['aL'] = c['aL']+q*(0 if GO < t < REL else 1); c['aR'] = c['aR']+q*V(1, 1, 1.0)+P([(-1, V(0, 0, 0)), (GO, V(0, 16, -16), .2), (REL, V(0, 0, 0), .3)])
    w8 = smooth(GO, GRAB, t)*(1-smooth(REL, REL+.22, t))
    if w8 > 0: a = smooth(GO, GRAB, t); c['reachL'] = (knob(t)+V(-.10, -.45, -.25)*(1-a)**1.5, w8)                      # bàn tay đi theo cung, không đi đường thẳng
    c['curl'] = P([(-1, V(.35, .35)), (GO, V(.05, .3), .1), (GRAB-.05, V(.95, .3), .08), (REL-.04, V(.1, .15), .08)]); c['st'] = P([(-1, 0.), (CR, -.055, .15), (GO, .07, .1), (GRAB, .02, .15), (REL, 0., .2)]); c['alive'] = w['alive']
    return c

PET = lambda t: (.5-.5*math.cos(2*math.pi*(t-16.35)/1.3))*smooth(16.3, 16.6, t)
def boy2(t):
    p = PET(t); hap = t > 18.05; w8 = smooth(15.74, 16.3, t); hd = V(.22, .16, .95)*(1-w8)+V(C[0]+.13-.24*p, C[1]+.10, 1.50+.02*math.sin(2*math.pi*(t-16.35)/1.3))
    return dict(root=(*P3, -52), feet=FC, hz=-.36+.035*abs(math.sin(math.pi*(t-18.0)/.23))*(18 < t < 18.69), hip=(0, .06), body=V(17+1.5*p, -5, 4), head=pose(t, [(0, V(-4, -8, 6)), (17.5, V(-5, -12, 9), .4), (19.0, V(-9, -5, 13), .5)])+V(1.5*p, 0, 0), gaze=pose(t, [(0, V(-.075, -.075)), (19.0, V(-.04, .01), .05)]), brow=.12, bang=5, lid=blink(t, (17.35,)), happy=hap,
                mouth=('smile', 1) if t < 17.85 else ('grin', .55+.45*smooth(17.85, 18.1, t)), reachL=(hd, 1.), aL=(.9, 20, 60), aR=(.86, 18, 40), curl=(.28, .35), alive=1.)

def cat(t):
    P = lambda k, d=.12: pose(t, k, d); meow = math.sin(math.pi*clamp((t-4.82)/.42))+math.sin(math.pi*clamp((t-7.86)/.34)); lit = t > ON; pet = PET(t) if t > TT else 0; cold = (1-smooth(ON, ON+1, t))*(1+.6*smooth(6.5, 7, t))
    return dict(yaw=P([(-2, 24.), (5, 34., .4), (ON+1, 22., .5), (TT, 44., .1)]), head=P([(-2, V(15, 3, -12)), (4.7, V(-9, 3, 12), .3), (6.6, V(-14, -5, 6), .3), (7.44, V(-27, 5, -14), .28), (8.6, V(-13, 0, 10), .4), (GRAB, V(-26, 4, 0), .4), (13.2, V(-20, -7, -14), .5), (14.6, V(-13, 6, 12), .4), (TT, V(-9, 2, 10), .1), (15.86, V(-15, -3, 4), .3), (16.34, V(3, 6, 5), .22), (16.7, V(-4, 8, 6), .4)])+V(6*pet, 5*pet, 0)+V(-7*meow, 0, 0)+V(.5*math.sin(t*58), 0, .9*math.sin(t*63))*cold*(.5+.5*math.sin(t*2.1))**2,
                sad=P([(-2, 1.), (ON, 0., .4)]), gaze=P([(-2, V(.012, -.036)), (4.7, V(.03, .02), .04), (7.3, V(-.01, .036), .04), (8.5, V(.03, .02), .04), (12.7, V(-.03, .03), .05), (14.5, V(.03, .02), .05), (15.8, V(.012, .036), .05)]), lid=min(blink(t, BLC, 2, 1, 3), P([(-2, .58), (4.8, .80, .1), (7.4, .92), (ON, 1.)]), 1-smooth(16.42, 16.62, t)), ear=P([(-2, 20.), (4.7, 9., .15), (7.4, 4.), (ON, -10., .05), (13, 0.), (16.4, 9., .3)])+7*pet, pupil=P([(-2, 1.0), (ON, .5, .25), (15.5, .72, .4)]),
                tail=P([(-2, V(16, 34)), (ON, V(26, 20), .3), (14, V(24, 0), .8), (TT, V(23, 8), .1)]), sq=P([(-2, -.07), (4.7, -.03), (6.6, -.045), (ON, .03, .1), (13, 0.), (16.4, -.02, .3)])-.025*pet, meow=meow)

# ---------- ánh sáng: 0 tắt, 1 sáng ----------
def lamp(t): return 0. if t < ON else pose(t, [(ON-.01, 1.15), (ON+.07, .06, .02), (ON+.14, .75, .02), (ON+.21, .22, .02), (ON+.30, 1.12, .04), (ON+.55, 1., .2)], .02)
def pop(t, t0): u = t-t0; return 0. if u < 0 else 1+.7*math.exp(-u*9)-math.exp(-u*40)        # bóng đèn loé quá tay một chút rồi dịu
LIT = dict(lan=(12.98, 13.42, 12.80, 13.14), sign=13.62, bulb0=13.0, bulb1=14.3, win0=13.45, win1=14.95)
def warm(t): return .55*lamp(t)+.45*smooth(12.9, 14.6, t)                                    # lượng ấm chung của cả phố

# ---------- phân cảnh ----------
S1 = None
def prep(): global S1; S1 = (simulate(TT+1.2, boy1), simulate(END-TT+.2, lambda u: boy2(u+TT)), meo.simulate(END+.2, cat))
def st(t): f = min(int(round(t*FPS)), round(END*FPS)-1); n = round(TT*FPS); return (S1[0][f] if f < n else S1[1][f-n]), S1[2][f]
def face(t): S = st(t)[0]; return rz(S['root'][2])@(S['neck']+rot(*S['head'])@V(0, -.75, .80))+V(S['root'][0], S['root'][1], 0)
def hips(t): x = walk.at(t)['root']; return V(x[0], x[1], 2.9)
CF = lambda t: V(C[0]+.12, C[1]-.4, 1.06); mid = lambda a, b, k: a+(b-a)*k; e = lambda a, b, t: smooth(a, b, t)
SH = [
 Shot('1', 0, 3.4, V(1.6, -14.2, 4.0), V(1.25, 0, 3.3), 36, lambda t: hips(t), lambda t: hips(t), 'boy', 4.2, fstop=2.0, follow=lambda t: V(hips(t)[0], 0, 0), amount=.22, lag=.35),
 Shot('2', 3.4, 6.4, V(-1.55, -6.9, 2.75), V(.44, -.95, 3.06), 56, face, face, 'boy', 4.2, fstop=.5, follow=lambda t: V(hips(t)[0], hips(t)[1], 0), amount=.8, lag=.17, hand=.012),
 Shot('3', 6.4, 8.5, V(.05, -4.5, 3.35), V(-1.34, -1.1, .98), 68, CF, CF, 'cat', 1.5, fstop=.7),
 Shot('4', 8.5, 11.6, V(-1.75, -8.5, 1.0), lambda t: V(.04, -.8, 2.72+.22*e(10.5, 11.4, t)), 34, face, face, 'boy', 4.2, fstop=1.0, hand=.008),
 Shot('5', 11.6, 12.5, V(-1.9, -4.7, 3.0), V(-.50, -.62, 3.93), 58, KNOB+V(0, -.1, .5), lambda t: KNOB+V(0, 0, .75), 'tay', 1.6, fstop=.7),
 Shot('6', 12.5, 15.6, lambda t: mid(V(1.2, -14.2, 4.0), V(.5, -16.6, 6.3), e(12.6, 16.2, t)), lambda t: mid(V(.55, 0, 3.3), V(.1, 0, 4.7), e(12.6, 16.2, t)), 36, face, face, 'boy', 4.2, fstop=2.0),
 Shot('7', 15.6, 16.9, V(-.35, -5.6, 1.05), V(-1.22, -1.1, 1.0), 74, CF, CF, 'cat', 1.5, fstop=.6),
 Shot('8', 16.9, END, lambda t: mid(V(-1.5, -9.9, 1.9), V(-1.25, -8.5, 2.05), e(17.1, 21.5, t)), lambda t: mid(V(-.6, -.9, 2.0), V(-.55, -.9, 2.02), e(17.1, 21.5, t)), 54, face, face, 'boy', 3.2, fstop=.7, hand=.008)]

if __name__ == '__main__':
    prep(); A, B2, K = S1; ok = soat(SH, (P2, C))
    W = lambda S, p: rz(S['root'][2])@p+V(S['root'][0], S['root'][1], 0); f = lambda k: np.array([k(S) for S in A])
    for i in(0, 1):
        p = f(lambda S: W(S, S['leg'][i][2])); g = p[1:, 2] < .305; g &= p[:-1, 2] < .305; v = np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1); print('chân', i, 'trượt lớn nhất khi chạm đất', round(v[g].max(), 3))
    hand = lambda S, i: W(S, S['arm'][i][2]+S['hd'][i]*.36); d = [np.linalg.norm(hand(S, 0)-knob(S['t'])) for S in A if GRAB+.04 < S['t'] < REL-.05]; print('tay lệch núm kéo: lớn nhất', round(max(d), 3))
    d = [np.linalg.norm(hand(S, 0)-V(C[0], C[1]+.1, 1.5)) for S in B2 if S['t']+TT > 16.9]; print('tay cách đỉnh đầu mèo', round(min(d), 2), round(max(d), 2))
    for n, x in(('đầu', lambda S: S['head']), ('thân', lambda S: S['body']), ('hông', lambda S: S['hip']*50)): q = f(x); j = np.abs(np.diff(q, 2, axis=0)).max(1); print(n, 'gia tốc lớn nhất', round(j.max(), 1), 'tại', round((j.argmax()+1)/FPS, 2), 's; vận tốc lớn nhất', round(np.abs(np.diff(q, axis=0)).max(), 1))
