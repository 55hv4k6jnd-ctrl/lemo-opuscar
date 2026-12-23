"""python den_dung.py <thư mục ra> [đầu cuối | s:12,45]   PCT, SPP, THR, BLEND qua biến môi trường. Render phim Đèn cuối phố."""
import sys, time
import den_kich_ban as K; from dung_khop import *; import dung_khop as D, meo as MEO
ARG = sys.argv[2] if len(sys.argv) > 2 else ''; T0 = time.time()
K.prep(); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); sc = S; N = round(K.END*FPS)
for o in [star3]+sparks+puffs: o.hide_render = True; [setattr(c, 'hide_render', True) for c in o.children]
# ---------- sân khấu: nối thêm nền gạch, cây đèn, mèo ----------
random.seed(9); box((60, 60, .2), (0, 0, -.03), mat('4A4F78', .8), None, 0)
for i in range(-7, 9):
    for j in range(-11, -3): box((.96, .96, .06), (i*1.0+(j % 2)*.5, j*1.0, .1), mat(random.choice(['7A7FA6', '6E7399', '868BB0']), .75), None, .03)
for h in('7A7FA6', '6E7399', '868BB0'): b = mat(h, .75).node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .38; b.inputs['Base Color'].default_value = [x*.62 for x in srgb(h)[:3]]+[1]       # mặt gạch ẩm: bắt bóng đèn
IRON = mat('2C3557', .45); X, Y, Z = K.LAMP
cyl(.24, .16, (-2.12, .35, .2), IRON, bev=.05); cyl(.17, .5, (-2.12, .35, .45), IRON, r2=.10); cyl(.085, 5.3, (-2.12, .35, 2.8), IRON); ball((.13, .13, .13), (-2.12, .35, 5.5), IRON)
arc = [(-2.12+(X+2.12)*(1-math.cos(R(a))), .35+(Y-.35)*(1-math.cos(R(a))), 5.1+.55*math.sin(R(a))) for a in range(0, 91, 6)]; tube(arc, .06, IRON); tube([(-2.12, .35, 4.6)]+[(-2.12+(X+2.12)*u, .35+(Y-.35)*u, 4.6+.95*u**.6) for u in(.15, .3, .45, .6)], .03, IRON)
hang = empty((X, Y, 5.62)); cyl(.015, .5, (0, 0, -.25), INK, hang, bev=0); GL = mat('FFC766', .5, 3.2); GL.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('8C93A8')
globe = ball((.36, .36, .36), (0, 0, Z-5.62), GL, hang); globe.visible_shadow = False
cyl(.46, .20, (0, 0, Z-5.62+.36), IRON, hang, r2=.12); cyl(.17, .07, (0, 0, Z-5.62-.35), IRON, hang, bev=.015)
L0 = K.KNOB[2]; pull = empty((X, Y, Z-.36)); cordo = cyl(.013, 1, (0, 0, -.5), CREAM, pull, bev=0); nob = empty((X, Y, L0)); ball((.085, .085, .11), (0, 0, 0), mat('E8B24A', .35), nob); cyl(.05, .06, (0, 0, .1), IRON, nob, bev=.01)
for q, h in((mat('FFD36B', .5, 1.6), '1B2150'), (mat('FFD36B', .5, 3), '39406E')): q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb(h)      # đèn tắt không được ánh vàng: màu ấm để dành cho khoảnh khắc bật
for q in windows: q.data.materials[0] = mat('FFD36B', .5, 1.6)
for h in('FFE08A', 'FF8F6B', '8FE3D0'): mat(h, .4, 5).node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('6A7090')
STAR = mat('DCE6FF', .5, 2.4); [ball((q, q, q), (random.uniform(-22, 22), 40, random.uniform(19, 36)), STAR) for q in [random.uniform(.035, .085) for _ in range(46)]]
MO = mat('F2F0DC', .6, .9); nt_ = MO.node_tree; lw = nt_.nodes.new('ShaderNodeLayerWeight'); mr = nt_.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .93; mr.inputs['From Max'].default_value = .45; mr.inputs['To Max'].default_value = .9; lw.inputs[0].default_value = .5      # viền trăng mờ dần: không răng cưa ở ít mẫu
nt_.links.new(lw.outputs['Facing'], mr.inputs[0]); nt_.links.new(mr.outputs[0], nt_.nodes['Principled BSDF'].inputs['Emission Strength']); nt_.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1)
mo = ball((1.15, 1.15, 1.15), (4.7, 39, 22.0), MO)
O = MEO.build(sys.modules['rig'])
gop(windows+bulbs+globes+[globe, signtxt, cordo]+brow+lids+shut+[smile, frown, flat]+[q for A in arms for q in A.f]+O['shut']+O['mouth'])
# ---------- ánh sáng: nguồn nào cũng có lý do trong cảnh ----------
def light(kind, loc, h, to=None, size=1.):
    l = bpy.data.lights.new('l', kind); l.color = srgb(h)[:3]; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    if kind == 'AREA': l.size = size; o.rotation_euler = (Vector(to)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    else: l.shadow_soft_size = size
    return l
moon = light('AREA', (3.6, 3.4, 8.2), '7FA6FF', (0, -1, 1.5), 1.6); key_ = light('AREA', (-6.4, -3.6, 5.6), 'A9BCFF', (.4, -1, 2.4), 1.7); fill = light('AREA', (5.5, -8, 2.2), '5C6BC4', (0, -1, 2), 4)
bounce = light('AREA', (5.8, -7.0, 3.0), 'FFB48A', (0, -1, 2), 4)       # tấm hắt ấm: khi phố đã sáng, vùng tối cũng phải ấm lên
bulb = light('POINT', (X, Y, Z-.05), 'FFB45E', size=.34); bulb2 = light('AREA', (-2.6, -6.2, 3.6), 'FFC48A', (-.2, -1, 2), 2.4)
def val(o, p, v, f): put(o, p, v, f)
def glow(o, v, f): put(o, 'color', (v, v, v, 1), f)
bx = [abs(b.location.x) for b in bulbs]; rnd = random.Random(5); wt = [K.LIT['win0']+(K.LIT['win1']-K.LIT['win0'])*(.75*(abs(w.location.x)/8)+.25*rnd.random()) for w in windows]; wl = [rnd.random() < .86 for w in windows]
rp.color_ramp.elements[0].color = srgb('3B3F86'); rp.color_ramp.elements[1].color = srgb('2A2F70'); rp.color_ramp.elements[2].color = srgb('121A4A')
prev = {}; near = {q for x in ARG[2:].split(',') for q in range(int(x)-2, int(x)+3)} if ARG.startswith('s:') else None    # chụp thử: chỉ ghi key quanh khung cần chụp
def g(o, v, f):                                                           # chỉ ghi key khi độ sáng đổi
    v = round(v, 3)
    if prev.get(o) != v: 
        if o in prev and f: glow(o, prev[o], f-1)
        glow(o, v, f); prev[o] = v
for f in range(N):
    if near and f not in near: continue
    t = f/FPS; A, C = K.st(t); boy(A, f); D.meo(O, C, f, K.C); a = K.lamp(t); w = K.warm(t); kz = K.knob(t)
    sway = 2.2*math.sin(t*1.3)*.5+(5*math.exp(-1.6*(t-K.ON))*math.sin(8*(t-K.ON)) if t > K.ON else 0); key(hang, f, None, Q(0, sway, 0))
    key(nob, f, Vector(kz)); top = Vector((X, Y, Z-.36)); d = Vector(kz)-top; key(pull, f, top, along(d), (1, 1, d.length))
    g(globe, .004+a, f); val(bulb, 'energy', 900*a, f); val(bulb2, 'energy', 230*a*(.55+.45*w), f); val(bounce, 'energy', 150*w, f); val(moon, 'energy', 700-330*w, f); val(key_, 'energy', 500*(1-.80*w), f); val(fill, 'energy', 112-60*w, f)
    for i, q in enumerate(globes): g(q, .01+1.5*K.pop(t, K.LIT['lan'][i]), f)
    g(signtxt, .002+K.pop(t, K.LIT['sign']), f)
    for i, q in enumerate(bulbs): g(q, .002+K.pop(t, K.LIT['bulb0']+(K.LIT['bulb1']-K.LIT['bulb0'])*bx[i]/5), f)
    for i, q in enumerate(windows): g(q, .002+(K.pop(t, wt[i]) if wl[i] else 0), f)
    pl = [K.pop(t, x) for x in K.LIT['lan']]; vis_ = (0, 0, 95*pl[1], 70*pl[0], 210*min(1.3, K.pop(t, 12.95)), 260*K.e(13.6, 15.2, t))
    for l, v in zip(LAMPS, vis_): val(l, 'energy', v, f)
    put(W.node_tree, 'nodes["Background"].inputs[1].default_value', .30+.16*w, f)
    for i, p in enumerate(lan): put(p, 'rotation_euler', (R(3*math.sin(t*1.5+i)), R(4*math.sin(t*1.8+i*1.7)), 0), f)
cams = K.solve(K.SH); names = {}
for f, (loc, tgt, lens, foc, fs, nm) in enumerate(cams):
    if near and f not in near: continue
    if nm not in names:                                                   # mỗi cảnh một máy riêng: nhoè chuyển động không dính qua chỗ cắt
        c = bpy.data.cameras.new(nm); o = bpy.data.objects.new('cam'+nm, c); sc.collection.objects.link(o); c.dof.use_dof = True; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_end = 200; names[nm] = o
        m = sc.timeline_markers.new('c'+nm, frame=f); m.camera = o
    o = names[nm]; key(o, f, Vector(loc), (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y')); put(o.data, 'lens', lens, f); put(o.data, 'dof.focus_distance', foc, f); o.data.dof.aperture_fstop = fs
xa(); sc.frame_start, sc.frame_end = 0, N-1; sc.render.fps = FPS; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .3; sc.cycles.samples = int(os.environ.get('SPP', 6)); sc.cycles.use_light_tree = False; sc.cycles.max_bounces = 3; sc.cycles.sample_clamp_indirect = 2; sc.cycles.sample_clamp_direct = 8
sc.view_settings.view_transform = os.environ.get('VT', 'AgX'); sc.view_settings.look = os.environ.get('LOOK', 'AgX - Medium High Contrast') if sc.view_settings.view_transform == 'AgX' else 'None'; sc.view_settings.exposure = float(os.environ.get('EXP', .55))
if os.environ.get('BLEND'): F.pack(); sc.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['BLEND']), compress=True)
print('BAKE', round(time.time()-T0, 1), flush=True); a = ARG
for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'          # bóng đèn, cửa sổ vẫn phát sáng nhưng không bị lấy mẫu như nguồn sáng: nhanh hơn ~30%
fr = [int(x) for x in a[2:].split(',')] if a.startswith('s:') else range(int(a), int(sys.argv[3])) if a else range(N)
for f in fr[::int(os.environ.get('EVERY', 1))]:
    p = f'{OUT}/{f:04d}.png'
    if os.path.exists(p) and not a.startswith('s:'): continue
    t0 = time.time(); sc.camera = names[cams[f][5]]; sc.frame_set(f); sc.render.filepath = os.path.abspath(p); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time()-t0, 1), flush=True)
