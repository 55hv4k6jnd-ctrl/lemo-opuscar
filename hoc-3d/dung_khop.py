"""Đưa trạng thái diễn xuất (numpy) vào khớp Blender thành keyframe từng khung. Dùng chung cho mọi phim."""
from rig import *
import motion; from mathutils import Matrix, Quaternion
from bpy_extras.anim_utils import action_ensure_channelbag_for_slot
last, seen, KB = {}, {}, {}
def put(owner, path, v, f, step=False):
    """Ghi nhớ một keyframe; xa() đổ tất cả vào Blender một lần (nhanh hơn keyframe_insert hàng chục lần)."""
    for i, x in enumerate(v if hasattr(v, '__len__') else (v,)): KB.setdefault(owner, {}).setdefault((path, i, step), []).extend((f, float(x)))
def xa():
    for ow, D in KB.items():
        ad = ow.animation_data_create(); ac = bpy.data.actions.new(ow.name); sl = ac.slots.new(ow.id_type, ow.name); ad.action = ac; ad.action_slot = sl; cb = action_ensure_channelbag_for_slot(ac, sl)
        for (p, i, st), L in D.items(): fc = cb.fcurves.new(p, index=i); n = len(L)//2; fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co', L); fc.keyframe_points.foreach_set('interpolation', [0 if st else 1]*n); fc.update()
    KB.clear()
def key(o, f, loc=None, q=None, sc=None):
    if loc is not None: put(o, 'location', tuple(loc), f)
    if q is not None:
        o.rotation_mode = 'QUATERNION'
        if o in last and last[o].dot(q) < 0: q = -q                     # tránh xoay ngược vòng giữa hai khung
        last[o] = q.copy(); put(o, 'rotation_quaternion', tuple(q), f)
    if sc is not None: put(o, 'scale', tuple(sc) if hasattr(sc, '__len__') else (sc,)*3, f)
def vis(o, f, v):                                                        # ẩn/hiện nhảy bậc, không trôi giữa hai khung
    v = bool(v)
    if seen.get(o) == v: return
    seen[o] = v
    for c in [o]+list(o.children_recursive): put(c, 'hide_render', not v, f, True); put(c, 'hide_viewport', not v, f, True)
def Q(p, r, y): return Matrix(motion.rot(p, r, y).tolist()).to_quaternion()
def along(d, front=(0, -1, 0)):
    z = -Vector(d).normalized(); y = -(Vector(front)-z*Vector(front).dot(z)).normalized(); x = y.cross(z); return Matrix((x, y, z)).transposed().to_quaternion()
for o in [head]+[q for l in legs for q in l]+[q for A in arms for q in(A.sh, A.el, A.ha)]: o.parent = root

def gop(keep):
    """Gộp mọi khối cứng cùng một khớp cha thành một lưới (đã tính sẵn bo góc). Ít vật thể hơn nên mỗi khung đồng bộ nhanh hơn nhiều. keep: những vật có chuyển động hay độ sáng riêng."""
    import bmesh
    keep = set(keep); grp = {}; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); n0 = len(S.objects)
    for o in list(S.objects):
        if o.type in('MESH', 'CURVE', 'FONT') and o not in keep and not o.hide_render: grp.setdefault((o.parent, o.visible_shadow), []).append(o)
    for (p, sh), L in grp.items():
        bm = bmesh.new(); ms = []
        for o in L:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); m = o.data.materials[0]; ms += [] if m in ms else [m]; me.transform(o.matrix_local)
            me.polygons.foreach_set('material_index', [ms.index(m)]*len(me.polygons)); bm.from_mesh(me); bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new('gop'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]
        q = bpy.data.objects.new('gop', me); S.collection.objects.link(q); q.parent = p; q.visible_shadow = sh
        for o in L: bpy.data.objects.remove(o)
    print('GOP', n0, '->', len(S.objects), flush=True)

def boy(S, f):
    B = Matrix(S['B'].tolist()); x, y, yaw = S['root']; key(root, f, (x, y, 0), Q(0, 0, yaw)); key(body, f, S['hip'], B.to_quaternion(), (S['bs'][0], S['bs'][0], S['bs'][1]))
    h = S['hs']; key(head, f, Vector(S['neck'])+Vector((0, 0, S['nz'])), Q(*S['head']), (1/math.sqrt(1+h), 1/math.sqrt(1+h), 1+h))
    for i, (th, sh, ft) in enumerate(legs):
        hp, kn, an, roll, fy = S['leg'][i]; fr = Q(0, 0, fy)@Vector((0, -1, 0)); g = lambda d: fr if abs(Vector(d).normalized().dot(fr)) < .93 else Vector((0, 0, 1))
        key(th, f, hp, along(kn-hp, g(kn-hp))); key(sh, f, kn, along(an-kn, g(an-kn))); key(ft, f, an, Q(0, 0, fy)@Quaternion((1, 0, 0), R(roll)))
    for i, A in enumerate(arms):
        a, b, w = S['arm'][i]; d = S['hd'][i]; F0 = B@Vector((0, -1, 0)); U = B@Vector((0, 0, 1))
        def fr(d, k): d = Vector(d).normalized(); u = motion.smooth(k-.12, k+.12, abs(d.dot(F0))); return F0.lerp(U*(1 if d.dot(F0) > 0 else -1), u)      # mặt trước của khớp đổi dần, không lật đột ngột
        key(A.sh, f, a, along(b-a, fr(b-a, .85))); key(A.el, f, b, along(w-b, fr(w-b, .85))); key(A.ha, f, w, along(d, fr(d, .85))); c = float(S['curl'][i])
        for n, q in enumerate(A.f): key(q, f, ((n-1.5)*.088, -.10*c, -.34+.12*c), Quaternion((1, 0, 0), -c*1.5)@Quaternion((0, 1, 0), R((1.5-n)*7*(1-c))))
    for i, p in enumerate(tufts): key(p, f, None, Quaternion((1, 0, 0), R(S['hair'][i]*(1 if i < 5 else -.8))))
    for i, p in enumerate(strings): key(p, f, None, Quaternion((0, 1, 0), R(-S['str'][i][1]))@Quaternion((1, 0, 0), R(-abs(S['str'][i][0])-max(0, float(S['body'][0])))))
    hap, lid = S['happy'], S['lid']
    for e in eyes: key(e, f, None, None, (.88, 1, .88*max(.05, lid))); vis(e, f, not hap and lid > .22)
    for l in lids: vis(l, f, hap)
    for l in shut: vis(l, f, not hap and lid <= .22)
    for p in pup: key(p, f, (S['gaze'][0], -.026, S['gaze'][1]))
    for i, b in enumerate(brow): s = (-1, 1)[i]; key(b, f, (s*(.46+.15*S['browx']), HF-.02, 1.19+S['brow']), Quaternion((0, 1, 0), R(s*S['bang'])))
    m, k = S['mouth']
    for n, o in(('smile', smile), ('o', talk), ('grin', grin), ('frown', frown), ('flat', flat)): vis(o, f, m == n)
    key(talk, f, None, None, (1.1*k, 1, 1.15*k)); key(grin, f, None, None, (.85+.15*k, 1, max(.2, k)))

def meo(O, S, f, C):
    key(O['root'], f, (C[0], C[1], .17+S['z']), Q(0, 0, S['yaw'])); s = 1+S['sq']; b = 1+S['br']; key(O['body'], f, None, None, (b/math.sqrt(s), b/math.sqrt(s), s))
    key(O['head'], f, None, Q(*S['head']), (math.sqrt(s)/b, math.sqrt(s)/b, 1/s))
    for i, e in enumerate(O['ear']): key(e, f, None, Quaternion((0, 1, 0), R((-1, 1)[i]*(9+max(0, S['ear'])*1.3)))@Quaternion((1, 0, 0), R(-S['ear'])))
    op = S['lid'] > .22
    for e in O['eye']: key(e, f, None, None, (1, 1, max(.05, S['lid']))); vis(e, f, op)
    for e in O['shut']: vis(e, f, not op)
    for p in O['pup']: key(p, f, (S['gaze'][0], -.026, S['gaze'][1]), None, (float(S['pupil']), 1, .62+.38*float(S['pupil'])))
    for k, p in enumerate(O['tail']): key(p, f, None, Quaternion((1, 0, 0), R(S['seg'][k][0]))@Quaternion((0, 0, 1), R(S['seg'][k][1]*(.35+.13*k))))
    for i, m in enumerate(O['mouth']): put(m, 'scale', (1-.25*float(S['sad']), 1, 1-1.55*float(S['sad'])*(1-min(1, float(S['meow'])))+1.6*float(S['meow'])), f)
