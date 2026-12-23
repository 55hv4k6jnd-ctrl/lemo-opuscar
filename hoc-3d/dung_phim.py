"""python dung_phim.py sau|truoc <thư mục ra> [khung đầu, khung cuối | s:12,45]   -> keyframe hoá vào Blender, lưu .blend, render."""
import sys, os
from rig import *
import nhay; from mathutils import Matrix, Quaternion
which, OUT = sys.argv[1], sys.argv[2]; ST = nhay.after() if which == 'sau' else nhay.before(); os.makedirs(OUT, exist_ok=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
last = {}
def key(o, f, loc=None, q=None, sc=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if q is not None:
        o.rotation_mode = 'QUATERNION'
        if o in last and last[o].dot(q) < 0: q = -q                     # tránh xoay ngược vòng giữa hai khung
        last[o] = q.copy(); o.rotation_quaternion = q; o.keyframe_insert('rotation_quaternion', frame=f)
    if sc is not None: o.scale = sc if hasattr(sc, '__len__') else (sc,)*3; o.keyframe_insert('scale', frame=f)
seen = {}
def vis(o, f, v):
    if seen.get(o) == v: return
    seen[o] = v
    for c in [o]+list(o.children_recursive): c.hide_render = c.hide_viewport = not v; c.keyframe_insert('hide_render', frame=f); c.keyframe_insert('hide_viewport', frame=f)
def Q(p, r, y): return Matrix(nhay.rot(p, r, y).tolist()).to_quaternion()
def along(d, front=(0, -1, 0)):                                          # trục -Z của khớp trỏ theo d, mặt trước giữ hướng front
    z = -Vector(d).normalized(); y = -(Vector(front)-z*Vector(front).dot(z)).normalized(); x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()
rnd = random.Random(3); dirs = [(rnd.uniform(-1, 1), rnd.uniform(-.8, .1), rnd.uniform(-.7, 1), rnd.uniform(.7, 1.2)) for _ in sparks]
for f, S in enumerate(ST):
    t = S['t']; B = Matrix(S['B'].tolist()); g = S['grab']
    key(body, f, S['hip'], B.to_quaternion(), (S['bs'][0], S['bs'][0], S['bs'][1]))
    h = S['hs']; key(head, f, Vector(S['neck'])+Vector((0, 0, S['nz'])), Q(*S['head']), (1/math.sqrt(1+h), 1/math.sqrt(1+h), 1+h))
    for i, (th, sh, ft) in enumerate(legs):
        hp, kn, an, roll = S['leg'][i]; key(th, f, hp, along(kn-hp)); key(sh, f, kn, along(an-kn)); key(ft, f, an, Q(roll, 0, (-1, 1)[i]*7))
    for i, A in enumerate(arms):
        a, b, w = S['arm'][i]; d = S['hd'][i]; out = Vector((A.s, 0, 0)); fr = B@Vector((0, -1, 0)); fr = fr if abs(Vector(b-a).normalized().dot(fr)) < .9 else Vector((0, 0, 1))
        fr2 = B@Vector((0, -1, 0)); fr2 = fr2 if abs(Vector(w-b).normalized().dot(fr2)) < .85 else Vector((0, 0, 1))
        key(A.sh, f, a, along(b-a, fr)); key(A.el, f, b, along(w-b, fr2)); key(A.ha, f, w, along(d, fr2))
        c = float(S['curl'])*(1 if i or which == "truoc" else min(1, .35+.65*max(0, min(1, (t-3.1)/.2))))
        for n, q in enumerate(A.f): key(q, f, ((n-1.5)*.088, -.10*c, -.34+.12*c), Quaternion((1, 0, 0), -c*1.5)@Quaternion((0, 1, 0), R((1.5-n)*7*(1-c))))
    for i, p in enumerate(tufts): key(p, f, None, Quaternion((1, 0, 0), R(S['hair'][i]*(1 if i < 5 else -.8))))
    for i, p in enumerate(strings): key(p, f, None, Quaternion((0, 1, 0), R(-S['str'][i][1]))@Quaternion((1, 0, 0), R(-abs(S['str'][i][0]))))
    hap = S['happy']
    for e in eyes: key(e, f, None, None, (.88, 1, .88*max(.05, S['lid']))); vis(e, f, not hap and S['lid'] > .2)
    for l in lids: vis(l, f, hap)
    for l in shut: vis(l, f, not hap and S['lid'] <= .2)
    for p in pup: key(p, f, (S['gaze'][0], -.026, S['gaze'][1]))
    for i, b in enumerate(brow): s = (-1, 1)[i]; bw = float(S['brow']); key(b, f, (s*(.46+.35*float(S['browx'])), HF-.02, 1.19+bw), Quaternion((0, 1, 0), R(s*(-4+min(0, bw)*170 if bw < 0 else -4+bw*60)*(1 if bw >= 0 else -1))))
    m, k = S['mouth']; vis(smile, f, m == 'smile'); vis(talk, f, m == 'o'); vis(grin, f, m == 'grin'); key(talk, f, None, None, (1.1*k, 1, 1.15*k)); key(grin, f, None, None, (.85+.15*k, 1, max(.2, k)))
    key(star3, f, S['star'], Q(0, 0, S['spin']) if g < 0 else Q(0, 8, S['spin']), 1 if g < 0 or which == 'truoc' else 1+.45*math.exp(-g*9)*math.cos(g*22))
    for p, d in zip(sparks, dirs): u = g/.45; on = 0 <= u < 1 and which == 'sau'; e = 1-(1-max(0, min(1, u)))**3; key(p, f, nhay.STAR+nhay.V(*d[:3])*d[3]*e, None, 1.2*(1-u)**.7 if on else .001); vis(p, f, on)
    for i, p in enumerate(puffs):
        u = (t-nhay.LAND)/.5; on = 0 <= u < 1 and which == 'sau'; e = 1-(1-max(0, min(1, u)))**3; an = R(180+i*22.5); key(p, f, (.14+math.cos(an)*(.55+.75*e), math.sin(an)*(.45+.6*e), .16+.16*e+.05*(i % 2)), None, (.5+.9*e)*(1-u)**.8 if on else .001); vis(p, f, on)
    for i, p in enumerate(lan):
        u = t-nhay.LAND; kick = 7*math.exp(-3*u)*math.sin(11*u) if u > 0 and which == 'sau' else 0
        p.rotation_euler = (R(3*math.sin(t*1.5+i)+kick), R(5*math.sin(t*1.8+i*1.7)), 0); p.keyframe_insert('rotation_euler', frame=f)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, len(ST)-1; sc.render.fps = nhay.FPS
loc = Vector((-.35, -9.9, 1.0)); tgt = Vector((.33, 0, 2.95)); cam.location = loc; cam.rotation_euler = (tgt-loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 44; cd.dof.focus_distance = (loc-Vector((0, -.8, 2.6))).length
sc.render.resolution_x, sc.render.resolution_y = 540, 960; sc.cycles.samples = int(os.environ.get('SPP', 6)); sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'BALANCED'
if which == 'sau': sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .2
if os.environ.get('BLEND'): F.pack(); sc.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['BLEND']), compress=True)
a = sys.argv[3] if len(sys.argv) > 3 else ''
fr = [int(x) for x in a[2:].split(',')] if a.startswith('s:') else range(int(a), int(sys.argv[4])) if a else range(len(ST))
import time
for f in fr:
    p = f'{OUT}/{f:04d}.png'
    if os.path.exists(p) and not a.startswith('s:'): continue
    t0 = time.time(); sc.frame_set(f); sc.render.filepath = os.path.abspath(p); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time()-t0, 1), flush=True)
