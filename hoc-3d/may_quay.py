"""Máy quay ảo có trọng lượng + bộ soát lỗi dựng (180 độ, 30 độ / 20%, đường mắt, khoảng đầu). Chỉ cần numpy.
Nguồn quy tắc: Arem Kim (Sony Pictures Imageworks), Walter Murch; xem LAM-PHIM.md."""
from motion import *
ASPECT = 9/16; SENSOR = 36.                                               # cảm biến tính theo chiều dọc

class Shot:
    """a..b: giây. loc/tgt/lens: số cố định hoặc hàm theo t. follow: hàm trả điểm cần bám, máy bám TRỄ lag giây. focus: điểm nét. eye: điểm người xem nhìn. size: chiều cao thật của chủ thể."""
    def __init__(s, name, a, b, loc, tgt, lens, focus, eye, who, size, fstop=.6, follow=None, amount=1., lag=.18, hand=.0):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'})
def ev(x, t): return np.asarray(x(t) if callable(x) else x, float)

def solve(shots, dt=1/FPS):
    """Trả về mỗi khung: (loc, tgt, lens, khoảng nét, fstop, tên cảnh)."""
    out = []
    for s in shots:
        n0, n1 = round(s.a*FPS), round(s.b*FPS); sp = Spring(.5/max(s.lag, .02)/math.pi*2, 1., 0, ev(s.follow, s.a-.0) if s.follow else V(0, 0, 0)); base = ev(s.follow, s.a) if s.follow else V(0, 0, 0)
        for k in range(12*4 if s.follow else 0): sp.step(ev(s.follow, s.a-(48-k)*dt/4), dt/4)              # máy đã chạy sẵn trước khi cắt vào
        for n in range(n0, n1):
            t = n*dt; off = V(0, 0, 0)
            if s.follow:
                for k in range(4): y = sp.step(ev(s.follow, t+(k-3)*dt/4), dt/4)
                off = (y-base)*s.amount
            j = V(noise(t, 31, .35), noise(t, 32, .3), noise(t, 33, .4))*s.hand
            L, T = ev(s.loc, t)+off+j, ev(s.tgt, t)+off+j*.4; out.append((L, T, float(ev(s.lens, t)), float(np.linalg.norm(ev(s.focus, t)-L)), s.fstop, s.name))
    return out

def project(p, L, T, lens):
    """Điểm thế giới -> (x, y) trong khung, 0..1, gốc trên trái."""
    f = norm(T-L); r = norm(np.cross(f, V(0, 0, 1))); u = np.cross(r, f); d = p-L; z = d@f; h = SENSOR/2/lens
    return V(.5+(d@r)/z/(2*h*ASPECT), .5-(d@u)/z/(2*h))
def height(size, p, L, T, lens): return size/((p-L)@norm(T-L))/(SENSOR/lens)

def soat(shots, line):
    """In bảng lỗi dựng. line: hai điểm (A, B) của trục nhìn nhau."""
    fr = solve(shots); by = {}
    for n, x in enumerate(fr): by.setdefault(x[5], []).append((n/FPS, x))
    A, B = [V(p[0], p[1], 0) for p in line]; side = lambda L: np.sign(np.cross(B-A, V(L[0], L[1], 0)-A)[2]); ok = True; sd = {side(x[0]) for x in fr}; print('Trục 180°:', 'giữ một bên' if len(sd) == 1 else 'BỊ CẮT QUA')
    ok &= len(sd) == 1
    for s in shots:
        t, x = by[s.name][0]; t2, x2 = by[s.name][-1]; e, e2 = project(ev(s.eye, t), *x[:3]), project(ev(s.eye, t2), *x2[:3]); h = height(s.size, ev(s.eye, t), *x[:3])
        print(f'{s.name:4s} {s.b-s.a:4.1f}s  ống {x[2]:.0f}  chủ thể cao {h*100:3.0f}% khung  điểm nhìn vào ({e[0]:.2f},{e[1]:.2f}) ra ({e2[0]:.2f},{e2[1]:.2f})')
        if not all(.08 < q < .92 for q in (*e, *e2)): print('     ! điểm nhìn sát mép'); ok = False
    for p, q in zip(shots, shots[1:]):
        x, y = by[p.name][-1][1], by[q.name][0][1]; t = p.b; j = np.linalg.norm((project(ev(p.eye, t), *x[:3])-project(ev(q.eye, t), *y[:3]))*V(ASPECT, 1)); msg = f'{p.name}->{q.name}  mắt phải nhảy {j*100:3.0f}% chiều cao khung'
        if set(p.who) & set(q.who):
            a = math.degrees(math.acos(clamp(norm(x[0]-ev(p.eye, t))@norm(y[0]-ev(q.eye, t)), -1, 1))); r = height(1, ev(p.eye, t), *x[:3])/height(1, ev(q.eye, t), *y[:3]); r = max(r, 1/r)-1; good = a >= 30 or r >= .2; ok &= good; msg += f'  góc đổi {a:3.0f}°  cỡ đổi {r*100:4.0f}%  {"ổn" if good else "NHẢY HÌNH"}'
        if j > .34: msg += '  (xa, cần lý do)'
        print(msg)
    print('KẾT LUẬN:', 'đạt' if ok else 'CÓ LỖI'); return ok
