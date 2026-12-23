"""python ghep.py <thư mục chứa sau/ truoc/> <ra.mp4>  -> tốc độ thật, rồi chậm 2 lần kèm chú thích và tiếng."""
import sys, os, subprocess, wave
import numpy as np; from PIL import Image, ImageDraw, ImageFont
import nhay
I, OUT = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); N = nhay.N; T = os.path.join(I, 'ghep'); os.makedirs(T, exist_ok=True)
F = lambda s: ImageFont.truetype(HERE+'/BeVietnamPro-ExtraBold.ttf', s); f1, f2, f3, f4 = F(46), F(26), F(42), F(28)
CAP = [(0, 'Đứng yên vẫn thở, vẫn đảo trọng tâm'), (.48, 'Mắt đi trước, đầu theo sau'), (1.2, 'Lấy đà: hạ người, tay vung ngược'), (1.74, 'Bật: người giãn ra, chân duỗi hết'), (2.0, 'Trên không: đường parabol thật'),
       (2.38, 'Chạm đất: nén người, có sức nặng'), (2.75, 'Tóc, dây áo đung đưa rồi mới dừng'), (3.33, 'Cười: hai nhịp nhỏ, một nhịp to')]
def frame(i, slow):
    im = Image.new('RGB', (1080, 1290), '#17152E'); d = ImageDraw.Draw(im)
    for k, (n, a, b, c) in enumerate((('truoc', 'TRƯỚC', 'để máy tự nối', '#FF8A75'), ('sau', 'SAU', 'áp dụng kỹ thuật', '#7BE3B5'))):
        im.paste(Image.open(f'{I}/{n}/{i:04d}.png').convert('RGB'), (k*542, 140)); d.text((k*542+269, 48), a, font=f1, fill=c, anchor='mm'); d.text((k*542+269, 104), b, font=f2, fill='#C9C5E6', anchor='mm')
    d.rectangle((538, 0, 541, 1100), fill='#17152E')
    d.text((540, 1150), 'Xem chậm 2 lần' if slow else 'Tốc độ thật', font=f4, fill='#C9C5E6', anchor='mm')
    if slow: d.text((540, 1215), [c for t, c in CAP if i/nhay.FPS >= t][-1], font=f3, fill='#FFE066', anchor='mm')
    return im
n = 0
for slow in(0, 1):
    for i in range(N):
        im = frame(i, slow)
        for _ in range(1+slow): im.save(f'{T}/{n:04d}.png', compress_level=1); n += 1
SR = 44100; L = int(n/nhay.FPS*SR); mix = np.zeros(L); rng = np.random.default_rng(2); D = N/nhay.FPS
def tt(d): return np.arange(int(d*SR))/SR
def add(x, t, g): i = int(t*SR); m = min(len(x), L-i); mix[i:i+m] += x[:max(0, m)]*g
def pluck(m, d=.5, k=8): t = tt(d); f = 440*2**((m-69)/12); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*k)*np.minimum(1, t*300)
def sweep(a, z, d): t = tt(d); return np.sin(2*np.pi*np.cumsum(a+(z-a)*t/d)/SR)*np.sin(np.pi*t/d)
for i in range(int(n/nhay.FPS/.5)):
    add(pluck([48, 45, 41, 43][(i//4) % 4]), i*.5, .10); [add(pluck(m, .4), i*.5+k*.25, .045) for k, m in enumerate(([64, 67], [69, 67], [72, 69], [67, 64])[i % 4])]
for t0, k in((0, 1), (D, 2)):
    at = lambda t: t0+t*k
    add(sweep(420, 260, .3*k), at(1.3), .07); add(sweep(280/k, 980/k, .24*k), at(nhay.TAKE-.08), .16)
    for j, m in enumerate((84, 88, 91, 96)): add(pluck(m, .9, 5), at(nhay.GRAB)+j*.055*k, .12)
    t = tt(.22*k); add(np.sin(2*np.pi*(70*t+5*np.exp(-t*28/k)))*np.exp(-t*18/k), at(nhay.LAND), .5); nz = np.convolve(rng.normal(size=int(.16*k*SR)), np.ones(30)/30, 'same'); add(nz*np.exp(-tt(.16*k)[:len(nz)]*26/k), at(nhay.LAND), .5)
    for a, g in((3.42, .06), (3.68, .06), (3.98, .11)): add(sweep(520/k**.5, 760/k**.5, .16*k), at(a), g)
mix *= np.minimum(1, np.arange(L)[::-1]/(.5*SR)); mix = np.tanh(mix*1.3); mix *= .8/abs(mix).max()
w = wave.open(T+'/a.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(nhay.FPS), '-i', T+'/%04d.png', '-i', T+'/a.wav', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], check=True)
