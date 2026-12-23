"""Bộ công cụ chuyển động dùng lại được cho phim 3D bằng code (chỉ cần numpy).
Mỗi hàm là một kỹ thuật diễn hoạt; lý do và nguồn nằm trong README.md."""
import math
import numpy as np
FPS = 24
V = lambda *a: np.array(a, float)
R = math.radians

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(a, b, t): x = clamp((t-a)/(b-a)); return x*x*(3-2*x)               # vào chậm, ra chậm
def lerp(a, b, k): return a+(b-a)*k
def norm(v): return v/(np.linalg.norm(v)+1e-9)

def pose(t, keys, d=.12):
    """Các tư thế đích [(giờ, giá trị, thời gian chuyển)...]. Đưa kết quả qua Spring để có gia tốc và độ lố."""
    v = keys[0][1]
    for k in keys[1:]:
        if t >= k[0]: v = lerp(v, k[1], smooth(k[0], k[0]+(k[2] if len(k) > 2 else d), t))
    return v

def track(t, keys):
    """Nội suy mặc định của máy (ease đều giữa các key). Dùng cho bản 'trước'."""
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b: return lerp(np.asarray(x, float), np.asarray(y, float), smooth(a, b, t))
    return np.asarray(keys[-1][1], float)

class Spring:
    """Hệ bậc hai. f: nhanh hay chậm (Hz). z: <1 lố rồi về, 1 dừng êm. r<0: tự lùi lấy đà, r>1: bật lố."""
    def __init__(s, f, z=1., r=0., x0=0.):
        w = 2*math.pi*f; s.k1, s.k2, s.k3 = z/(math.pi*f), 1/w**2, r*z/w
        s.y = np.array(x0, float); s.v = s.y*0; s.x = s.y.copy()
    def step(s, x, dt):
        x = np.asarray(x, float); xd = (x-s.x)/dt; s.x = x.copy()
        k2 = max(s.k2, dt*dt/2+dt*s.k1/2, dt*s.k1)                          # luôn ổn định
        s.y = s.y+dt*s.v; s.v = s.v+dt*(x+s.k3*xd-s.y-s.k1*s.v)/k2
        return s.y.copy()

class Drag:
    """Phần mềm gắn vào điểm P (tóc, dây áo, tay buông): bị quán tính kéo trễ, rồi đung đưa tắt dần."""
    def __init__(s, f, z=.25, gain=1., lim=1.):
        s.w, s.z, s.g, s.lim = 2*math.pi*f, z, gain, lim; s.x = s.v = 0.; s.p = None; s.pv = None
    def step(s, p, dt):
        if s.p is None: s.p = p; s.pv = p*0
        pv = (p-s.p)/dt; acc = (pv-s.pv)/dt; s.p, s.pv = p, pv
        s.v = s.v+dt*(-s.w**2*s.x-2*s.z*s.w*s.v-s.g*acc); s.x = s.x+dt*s.v
        return s.lim*np.tanh(s.x/s.lim)

def jump(t, t0, z0, v, g, z1):
    """Đường parabol thật khi rời đất. Trả về (độ cao, còn trên không?, lúc chạm đất, vận tốc chạm)."""
    T = (v+math.sqrt(v*v+2*g*(z0-z1)))/g; u = t-t0
    return z0+v*u-g*u*u/2, 0 <= u < T, t0+T, v-g*T

def blink(t, times, close=2, hold=1, open_=3):
    """Độ mở mí: đóng nhanh, dính lại một khung, mở chậm hơn (tính bằng khung hình)."""
    o = 1.
    for t0 in times:
        f = (t-t0)*FPS
        if 0 <= f < close: o = min(o, 1-f/close)
        elif close <= f < close+hold: o = 0.
        elif close+hold <= f < close+hold+open_: o = min(o, smooth(0, open_, f-close-hold))
    return o

def noise(t, seed=0, f=.5):
    """Nhiễu mượt -1..1 cho 'tư thế giữ mà vẫn sống'."""
    return sum(math.sin(2*math.pi*f*k*t+seed*7.13+k*2.4)*a for k, a in((1, .55), (1.73, .3), (2.9, .15)))

def ik(a, c, l1, l2, pole, stretch=1.12):
    """IK hai khúc: đặt cổ chân/cổ tay đúng chỗ, tự tính gối/khuỷu. Trả về (khớp giữa, đầu mút)."""
    d = c-a; L = np.linalg.norm(d); u = d/(L+1e-9); m = (l1+l2)*.999
    if L > m: k = min(L/m, stretch); l1 *= k; l2 *= k; L = min(L, (l1+l2)*.999); c = a+u*L
    x = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(0, l1*l1-x*x)); p = norm(pole-u*np.dot(pole, u))
    return a+u*x+p*h, c

def rot(pitch, roll, yaw):
    """Độ -> ma trận. pitch+ cúi về phía máy quay, roll+ nghiêng sang phải khung, yaw+ quay sang phải khung."""
    cx, sx, cy, sy, cz, sz = [f(R(a)) for a in(pitch, roll, yaw) for f in(math.cos, math.sin)]
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@Y@X

def arm_dir(s, a, f): a, f = R(a), R(f); return V(s*math.sin(a)*math.cos(f), -math.sin(f), -math.cos(a)*math.cos(f))
def arm_angles(s, d): d = norm(d); return math.degrees(math.atan2(s*d[0], -d[2])), math.degrees(math.asin(clamp(-d[1], -1, 1)))
