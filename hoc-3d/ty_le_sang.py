"""python ty_le_sang.py <thư mục ảnh render với VT=Standard EXP=-1.5> 140,226   -> tỉ lệ sáng thật trên mặt nhân vật.
Chiếu các điểm trên mặt 3D ra khung hình rồi lấy mẫu, nên không bị tóc, mắt hay áo làm sai số."""
import sys; import numpy as np; from PIL import Image
import den_kich_ban as K; from motion import *; from dien_vien import rz
from may_quay import project
K.prep(); cams = K.solve(K.SH); PT = {'giữa trán': (0, -.79, 1.12), 'thái dương phải': (1.0, -.50, .62), 'hàm phải': (1.0, -.30, .30), 'hàm phải sau': (1.0, .10, .30)}      # mặt trước (đèn chính) so với mặt bên (đèn phụ)
for f in map(int, sys.argv[2].split(',')):
    im = Image.open(f'{sys.argv[1]}/{f:04d}.png').convert('RGB'); x = np.asarray(im, float)/255; x = np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4); l = x@[.2126, .7152, .0722]; h, w = l.shape; S = K.st(f/FPS)[0]; v = {}
    for n, p in PT.items():
        q = rz(S['root'][2])@(S['neck']+rot(*S['head'])@V(*p))+V(S['root'][0], S['root'][1], 0); u = project(q, *cams[f][:3])*V(w, h)
        if 3 < u[0] < w-3 and 3 < u[1] < h-3: a, b = int(u[0]), int(u[1]); v[n] = float(np.median(l[b-2:b+3, a-2:a+3]))
    r = max(v.values())/min(v.values()); print(f'{f/24:5.1f}s  {r:4.1f}:1  ({math.log2(r):.1f} nấc)  ', {k: round(z, 3) for k, z in v.items()}, ' cháy sáng' if max(v.values()) > .95 else '')
