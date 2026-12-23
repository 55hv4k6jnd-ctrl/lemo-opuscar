"""Nhân vật + quán phở đêm dựng bằng Blender (bpy). Mỗi khớp là một empty để motion.py điều khiển."""
import bpy, math, sys, os, random
from mathutils import Vector
R=math.radians; HERE=os.path.dirname(os.path.abspath(__file__)); FPS=24; CUT=3.0; END=0
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; random.seed(4)
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
M={}
def mat(h,rough=.55,emit=0,sss=0):
    k=(h,rough,emit,sss)
    if k in M: return M[k]
    m=bpy.data.materials.new(h); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=srgb(h); b.inputs['Roughness'].default_value=rough
    if emit:
        b.inputs['Emission Color'].default_value=srgb(h); nt=m.node_tree; oi=nt.nodes.new('ShaderNodeObjectInfo'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=emit
        nt.links.new(oi.outputs['Color'],mu.inputs[0]); nt.links.new(mu.outputs[0],b.inputs['Emission Strength'])
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.2,.08,.05)
    M[k]=m; return m
def fin(o,m,parent,loc,rot):
    o.data.materials.append(m); o.parent=parent; o.location=loc; o.rotation_euler=[R(a) for a in rot]; return o
def empty(loc=(0,0,0),parent=None):
    o=bpy.data.objects.new('e',None); S.collection.objects.link(o); o.parent=parent; o.location=loc; return o
def box(size,loc,m,parent=None,bev=.08,rot=(0,0,0),taper=1):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object
    for v in o.data.vertices:
        k=taper if v.co.z>0 else 1
        v.co=Vector((v.co.x*size[0]*k,v.co.y*size[1]*k,v.co.z*size[2]))
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(size)*.49); b.segments=5
        bpy.ops.object.shade_smooth()
    return fin(o,m,parent,loc,rot)
def ball(size,loc,m,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=20); o=bpy.context.object
    for v in o.data.vertices: v.co=Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
    bpy.ops.object.shade_smooth(); return fin(o,m,parent,loc,rot)
def cyl(r,h,loc,m,parent=None,rot=(0,0,0),r2=None,bev=.03):
    bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r if r2 is None else r2,depth=h,vertices=40); o=bpy.context.object
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'
    bpy.ops.object.shade_smooth_by_angle(angle=R(40)); return fin(o,m,parent,loc,rot)
def poly(pts,loc,m,parent,th=.02):          # flat shape in XZ, facing -Y
    me=bpy.data.meshes.new('p'); me.from_pydata([(x,0,z) for x,z in pts],[],[list(range(len(pts)))]); o=bpy.data.objects.new('p',me)
    S.collection.objects.link(o); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=0; return fin(o,m,parent,loc,(0,0,0))
def tube(pts,r,m,parent=None,loc=(0,0,0)):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.use_fill_caps=True; c.bevel_resolution=4
    s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('c',c); S.collection.objects.link(o); return fin(o,m,parent,loc,(0,0,0))
F=bpy.data.fonts.load(HERE+'/BeVietnamPro-ExtraBold.ttf')
def text(t,size,loc,m,parent):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=F; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.012
    o=bpy.data.objects.new('t',c); S.collection.objects.link(o); return fin(o,m,parent,loc,(90,0,0))
def ell(rx,rz,n=40,a0=0,a1=360): return [(rx*math.cos(R(a0+(a1-a0)*i/(n-1 if a1-a0<360 else n))),rz*math.sin(R(a0+(a1-a0)*i/(n-1 if a1-a0<360 else n)))) for i in range(n)]

SKIN=mat('F2B083',.5,0,.12); SKIND=mat('E3906A',.5); HAIR=mat('3A2030',.42); HAIR2=mat('4C2B3E',.42)
JK=mat('F26B3A'); JK2=mat('D94F2B'); CREAM=mat('FFF1D6'); NAVY=mat('22264F'); YEL=mat('FFC23D',.4); INK=mat('1E1420',.35)
WHITE=mat('FFFFFF',.35,.12); BROWN=mat('6B3418',.2); CHK=mat('F0705F'); TEAL=mat('1F8A83'); TEALD=mat('14605F'); WOOD=mat('B8643C'); WOODD=mat('7E3D2C'); GREEN=mat('5DAA4A'); GREEND=mat('3C8248')
# ---------- character ----------
root=empty((0,0,0)); body=empty((0,0,1.0),root)
box((1.25,.78,1.25),(0,0,.55),JK,body,.2,taper=.86)
box((1.3,.84,.2),(0,0,-.02),JK2,body,.08)
box((.72,.1,.36),(0,-.40,.24),JK2,body,.06)
box((.9,.72,.22),(0,-.02,1.17),JK2,body,.1)
box((.045,.03,1.0),(0,-.385,.6),CREAM,body,.01,rot=(-3,0,0))
strings=[]
for x in(-.17,.17):
    p=empty((x,-.42,1.1),body); strings.append(p); tube([(0,0,0),(0,-.03,-.15),(0,-.02,-.38)],.022,CREAM,p); ball((.035,.035,.05),(0,-.02,-.4),YEL,p)
star=[]
for i in range(10):
    a=R(90+36*i); r=.12 if i%2==0 else .055; star.append((r*math.cos(a),r*math.sin(a)))
poly(star,(.36,-.375,.8),YEL,body,.05)
legs=[]
for x in(-.31,.31):
    th,sh,ft=empty(),empty(),empty(); legs.append((th,sh,ft))
    box((.46,.48,.52),(0,0,-.17),NAVY,th,.15); box((.43,.45,.50),(0,0,-.17),NAVY,sh,.13)
    box((.52,.72,.2),(0,-.08,-.1),CREAM,ft,.08); box((.48,.62,.16),(0,-.05,.03),YEL,ft,.07)
head=empty((0,-.02,1.25)); tufts=[]; HF=-.80
box((2.0,1.56,1.62),(0,0,.86),SKIN,head,.3)
for s in(-1,1):
    ball((.13,.17,.22),(s*1.03,.05,.78),SKIN,head); ball((.06,.09,.12),(s*1.12,-.04,.78),SKIND,head)
box((2.1,1.3,1.35),(0,.26,1.13),HAIR,head,.26)
box((2.12,1.55,.42),(0,.03,1.72),HAIR,head,.16)
for x,z,w,h,r,m,y in[(.84,1.66,.5,.46,-16,HAIR,-.66),(.5,1.70,.66,.42,-16,HAIR2,-.71),(.1,1.72,.74,.42,-16,HAIR,-.76),(-.34,1.70,.78,.42,-16,HAIR2,-.81),(-.74,1.62,.68,.42,-16,HAIR,-.86)]:
    p=empty((x,y+.25,z+.12),head); tufts.append(p); box((w,.32,h),(0,-.25,-.12),m,p,.1,rot=(0,r,0))
for x,y,z,r in[(-.55,-.2,1.95,-14),(-.05,-.3,2.03,-20),(.42,-.15,1.98,-26),(.1,.3,1.98,-15)]:
    p=empty((x,y+.3,z-.1),head); tufts.append(p); box((.62,.72,.36),(0,-.3,.1),HAIR2 if x<0 else HAIR,p,.11,rot=(8,r,0))
for s in(-1,1): box((.16,.5,.62),(s*1.0,-.42,1.2),HAIR,head,.07)
eyes=[];pup=[];brow=[]
for s in(-1,1):
    e=empty((s*.45,HF+.008,.83),head); eyes.append(e)
    poly(ell(.285,.325),(0,0,0),INK,e,.02); poly(ell(.262,.302),(0,-.012,0),WHITE,e,.02)
    e.empty_display_size=.9; p=empty((0,-.026,0),e); pup.append(p)
    poly(ell(.175,.2),(0,0,0),INK,p,.016); poly(ell(.15,.175),(0,-.008,0),BROWN,p,.016); poly(ell(.09,.11),(0,-.016,0),INK,p,.016)
    poly(ell(.058,.066),(-.06,-.026,.08),WHITE,p,.016); poly(ell(.026,.03),(.06,-.026,-.075),WHITE,p,.016)
    b=box((.4,.09,.1),(s*.46,HF-.02,1.27),HAIR,head,.04); brow.append(b)
    poly(ell(.15,.085),(s*.73,HF+.02,.45),CHK,head,.035)
lids=[tube([(.24*math.cos(R(a)),0,.13*math.sin(R(a))-.05) for a in range(15,166,10)],.028,INK,head,(s*.45,HF-.01,.8)) for s in(-1,1)]
shut=[tube([(.24*math.cos(R(a)),0,.07*math.sin(R(a))+.03) for a in range(195,346,10)],.028,INK,head,(s*.45,HF-.01,.8)) for s in(-1,1)]
ball((.085,.08,.065),(0,HF-.02,.62),SKIND,head)
# mouths: smile / talk / grin
smile=tube([(.24*math.cos(R(a)),0,.13*math.sin(R(a))) for a in range(200,341,10)],.024,INK,head,(0,HF-.005,.45))
frown=tube([(.17*math.cos(R(a)),0,.10*math.sin(R(a))-.06) for a in range(25,156,10)],.024,INK,head,(0,HF-.005,.42)); flat=tube([(.115*math.cos(R(a)),0,.022*math.sin(R(a))) for a in range(15,166,15)],.020,INK,head,(0,HF-.005,.40))
for o in(frown,flat): o.hide_render=o.hide_viewport=True                # chỉ hiện khi phim gọi tới
talk=empty((0,HF,.36),head); poly(ell(.15,.13),(0,0,0),INK,talk,.02); poly(ell(.09,.05),(0,-.012,-.065),CHK,talk,.02)
grin=empty((0,HF,.45),head); poly(ell(.33,.27,30,180,360),(0,0,0),INK,grin,.02)
poly(ell(.17,.075),(0,-.012,-.175),CHK,grin,.02); poly([(-.295,-.015),(.295,-.015),(.265,-.09),(-.265,-.09)],(0,-.014,0),WHITE,grin,.02)
# arms
class Arm: pass
arms=[]
for s in(-1,1):
    A=Arm(); A.s=s; A.sh=empty(); box((.36,.4,.66),(0,0,-.26),JK,A.sh,.14)
    A.el=empty(); box((.33,.37,.6),(0,0,-.22),JK,A.el,.13); box((.36,.4,.13),(0,0,-.5),JK2,A.el,.05)
    A.ha=empty(); box((.34,.2,.3),(0,0,-.13),SKIN,A.ha,.09)
    A.f=[box((.08,.16,.24),((i-1.5)*.088,0,-.34),SKIN,A.ha,.038) for i in range(4)]
    A.th=box((.09,.15,.22),(-s*.2,0,-.16),SKIN,A.ha,.04,rot=(0,s*35,0)); arms.append(A)
# ---------- night-market set ----------
box((30,30,.2),(0,8,-.0),mat('565B85',.8),None,0)
for i in range(-6,7):
    for j in range(-3,7): box((.96,.96,.06),(i*1.0+(j%2)*.5,j*1.0,.1),mat(random.choice(['7A7FA6','6E7399','868BB0']),.75),None,.03)
# buildings
windows=[]; bulbs=[]; globes=[]
for i,(x,y,w,h,c) in enumerate([(-6.6,12,3,7.5,'4A4E94'),(-3.9,14,2.6,9.5,'3A3F82'),(-1.2,13,2.7,7,'5A5AA0'),(1.8,14.5,2.8,10,'40458C'),(4.6,12.5,2.8,8,'54509A'),(7.4,13,3,9,'353A78')]):
    box((w,2,h),(x,y,h/2),mat(c,.8),None,.08)
    for a in range(3):
        for b in range(int(h/1.2)-1):
            if random.random()<.75: windows.append(box((.42,.1,.55),(x+(a-1)*w*.29,y-1.02,1.2+b*1.15),mat('FFD36B',.5,1.6) if random.random()<.6 else mat('2B2F66',.6),None,.03))
# trees
for x,y,k in[(-3.6,6,1.1),(3.9,6.6,1.2),(-5.4,8,1.3),(5.8,8.5,1.3)]:
    cyl(.16*k,2.4*k,(x,y,1.2*k),WOODD)
    for a in range(9): q=random.uniform(.55,.85)*k; ball((q,q,q),(x+random.uniform(-.8,.8)*k,y+random.uniform(-.5,.5),(2.7+random.uniform(-.5,.8))*k),random.choice([GREEN,GREEND,TEAL]))
# stall behind: posts, back shelf, striped awning, sign
SX,SY=0,3.0
for x in(-2.5,2.5): box((.16,.16,4.4),(x,SY-.6,2.2),WOODD,None,.04)
box((5.0,.7,1.3),(0,SY+.3,.65),TEAL,None,.08); box((5.3,.95,.14),(0,SY+.25,1.36),WOOD,None,.05)
for i in range(11): box((.05,.05,1.05),(-2.3+i*.46,SY-.07,.65),TEALD,None,.015)
for i in range(11):
    c=mat('E8483F') if i%2 else CREAM; x=-2.6+i*.52; box((.52,1.9,.09),(x,SY-.3,4.5),c,None,.02,rot=(20,0,0)); cyl(.26,.09,(x,SY-1.2,4.09),c,rot=(90,0,0),bev=.02)
box((2.6,.12,.6),(0,SY-1.0,5.35),NAVY,None,.06); e=empty((0,SY-1.08,5.35)); signtxt=text('PHỞ ĐÊM',.4,(0,0,0),mat('FFD36B',.5,3),e)
# pots, bowls on the shelf
cyl(.42,.6,(-1.75,SY+.2,1.75),mat('C8D0D4',.25),r2=.42); cyl(.45,.07,(-1.75,SY+.2,2.08),mat('E4EAEC',.25)); ball((.07,.07,.07),(-1.75,SY+.2,2.16),INK)
for i in range(5): cyl(.18,.13,(1.55,SY+.1,1.5+i*.1),CREAM if i%2 else TEAL,r2=.32,bev=.015)
for x,c in[(2.1,'E8483F'),(2.3,'FFC23D')]: cyl(.08,.36,(x,SY,1.6),mat(c,.3)); cyl(.03,.12,(x,SY,1.83),CREAM)
# potted plants at the sides
for x,y in[(-2.15,.9),(2.2,1.1)]:
    cyl(.28,.5,(x,y,.4),mat('D9603F'),r2=.38)
    for a in range(9): t=a*40; ball((.09,.05,.42),(x+.2*math.cos(R(t)),y+.2*math.sin(R(t)),1.0),GREEN if a%2 else GREEND,None,rot=(28*math.sin(R(t))*-1,28*math.cos(R(t)),0))
# lanterns on a cord + string bulbs
lan=[]
for x,y,z,c in[(-1.9,1.6,3.75,'F0453A'),(2.75,1.9,3.75,'F0453A'),(-1.15,2.3,3.85,'FFB02E'),(.1,2.4,4.0,'F0453A')]:
    p=empty((x,y,z+.75)); lan.append(p); cyl(.012,.6,(0,0,-.3),INK,p,bev=0); g=ball((.33,.33,.29),(0,0,-.78),mat(c,.5,1.3),p); globes.append(g)
    for z2 in(-.5,-1.06): cyl(.14,.07,(0,0,z2),YEL,p,bev=.015)
    cyl(.03,.25,(0,0,-1.2),YEL,p,r2=.015,bev=0)
def cord(a,b,sag,n):
    a,b=Vector(a),Vector(b); pt=[a.lerp(b,i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]; tube([tuple(p) for p in pt],.012,INK)
    for i,p in enumerate(pt[1:-1]): bulbs.append(ball((.06,.06,.075),p-Vector((0,0,.08)),mat(['FFE08A','FF8F6B','8FE3D0'][i%3],.4,5)))
cord((-5,5.2,5.6),(0,4.6,6.0),.6,14); cord((0,4.6,6.0),(5,5.4,5.5),.6,14)
# ---------- đạo cụ của bài nhảy ----------
sp5=[((.3 if i%2==0 else .15)*math.cos(R(90+36*i)),(.3 if i%2==0 else .15)*math.sin(R(90+36*i))) for i in range(10)]
star3=empty(); q=poly(sp5,(0,0,0),mat('FFC93A',.35,.55),star3,.16); bv=q.modifiers.new('b','BEVEL'); bv.width=.035; bv.segments=3
sparks=[empty() for _ in range(10)]; [ball((.055,.055,.055),(0,0,0),mat(['FFE58A','FF8F6B','FFFFFF'][i%3],.4,2.5),p) for i,p in enumerate(sparks)]
puffs=[empty() for _ in range(9)]; [ball((.13,.13,.11),(0,0,0),mat('C9C3DA',.9),p) for p in puffs]
# ---------- light ----------
LAMPS=[]
def area(loc,to,e,size,h):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=srgb(h)[:3]; o=bpy.data.objects.new('a',l); S.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); LAMPS.append(l); return o
area((-3.6,-5,5.2),(0,0,2),520,1.8,'FFE2BC'); area((4.5,-3,2.6),(0,0,2),130,3,'9FB4FF'); area((2.8,2.2,4.6),(0,0,2.4),420,1.2,'FF9A5A'); area((-2.8,2,4.2),(0,0,2.4),260,1.2,'FF7FA8')
area((0,1.0,3.9),(0,3.2,1.2),130,2,'FFC27A'); area((0,3,9),(0,13,3),900,5,'8FA0FF')
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; nt=W.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0])
rp.color_ramp.elements[0].color=srgb('FFA27A'); rp.color_ramp.elements[1].color=srgb('232A6B'); rp.color_ramp.elements[1].position=.62; q=rp.color_ramp.elements.new(.28); q.color=srgb('8E5BA8'); bg.inputs[1].default_value=.62
# ---------- camera / render ----------
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); S.collection.objects.link(cam); S.camera=cam; cd.dof.use_dof=True; cd.dof.aperture_fstop=.55; cd.sensor_fit='VERTICAL'; cd.sensor_height=36
for q in (WHITE,INK,BROWN): q.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.05
if os.environ.get('THR'): S.render.threads_mode='FIXED'; S.render.threads=int(os.environ['THR'])
S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=int(os.environ.get('SPP',28)); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.sample_clamp_indirect=3; c.use_animated_seed=False; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
S.render.use_persistent_data=True; S.render.resolution_x=720; S.render.resolution_y=1280; S.render.resolution_percentage=int(os.environ.get('PCT',100))
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=float(os.environ.get('EXP',0)); S.render.image_settings.file_format='PNG'
