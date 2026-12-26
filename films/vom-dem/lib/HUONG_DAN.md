# Series library "Hẹn nhau ở Vòm Đêm": how to use and extend
Everything is code (three.js r160, headless Chromium, CPU rendering). Units metres, y up, characters face **+z**, their LEFT hand is at **+x**. Deterministic only: never Math.random/Date; use `rnd(seed)`.

- `core.js`: renderer, lights (`light('bepsang'|'san'|'binhminh'|'hoanghon'|'mua'|'dem'|'benhvien'|'beptoi'|'womb')`), post (AO, DoF, bloom, grade), `fur(geo,{len,shells,den,droop,root,tip})` shell fur, `blob(f(dir),{n,r,uvs,col,len,comb})` seamless cube-sphere geometry (`uvs`≈radius*.39 keeps hair density metric; `len` 0..1 per-vertex hair length, `col` returns Color), `Tube` (tube along a curve, updatable per frame: `new Tube({n,m,rad:(t,k)=>r|[rx,rz],col,len}).set(curve,up)`), `lathe`, `rbox`, `mesh(geo,mat,x,y,z,{r,s})`, `mat(color,rough,metal,opts)`, `cloth(color,{knit,rep,n,map,side})`, `canvasTex`, `normalTex`, `look(pos,target,fov,roll)`, `sunAt(center,radius)`, `render({focus:Vector3|metres,ap,fade,...})`, `key`/`fill` point lights.
- `rig.js`: `Face`, `Character` (IK limbs, garments as tubes, skirt, tail), `hand`, `headShape`, `onFace`, `track`, `live`, `walk`, `look2`.
- `chars/*.js`: one file per character, exports a function returning a Character. `chars/common.js`: ears, shoes, buttons, whiskers. **Template: `chars/bo.js`** (dad cat, validated), `chars/mo_be.js` (newborn Mỡ, `curl()`, `goatHead()`).
- `sets/*.js`: one file per setting.
- Preview: `node thu.cjs lib/xem thu/<dir> 960 'c=bo' 0 0.6 2 4 10` (t = view angle in 45° steps; 10 = action pose), faces: `'c=bo&cu=1' 0 1 2 3 4 5 6 7`. `h=<height>` sets framing height, `l=dem` light. Run from `films/vom-dem`.

## Pose parameters (all optional, `ch.pose({...})`)
root `x y z yaw pitch roll`; `hip` (vertical, negative = crouch) `hx hz`; `lean` (forward) `side twist sq` (squash/stretch) `breath`; head `hp`(+down) `hy`(+to own left) `hr hsq neck`; shoulders `sh shL shR`; hands `hL hR` = [x,y,z] local to root (or `wL/wR` Vector3 world), elbow poles `pL pR`, palm up-vector `uL uR`, extra rotation `rL rR`, grip `gL gR` 0 open..1 fist; feet `fL fR` [x,y,z], `frL frR` rotation, knee poles `kL kR`; tail `tailS tailC tailL tailW tailPath`; skirt `skl skx skz`.
face: `lid lidL/lidR.. blink happy(with lid 1 = smiling closed eye) wide tilt gx gy pup wet iris`, brows `brow browT browA` (+L/R), mouth `open smile mw round teeth tongue skew wob`, `sniff`, ears `ear earL earR` (droop/raise) `earf`.
Slots: `ch.slots.handL/handR/head`, `ch.chest`, `ch.hipG` for attaching things.

## Look (must match everywhere)
Soft plush 3D chibi, honey sun, luffa green, powder pink, warm wood, terracotta; night = indigo, ink purple, lamp yellow. Big heads, big shiny eyes, short soft fur, tactile cloth. No text anywhere in the picture, no logos, only the 12 Vietnamese zodiac animals as residents (rat, buffalo, tiger, CAT, dragon, snake, horse, goat, monkey, rooster, dog, pig). No humans.

## Set module contract
`export function kitchen(){ return {g:Group, A:{anchorName:Vector3|{p,yaw}}, P:{propName:object}, update(t,st={}), light:'bepsang'} }` `update` takes explicit state only (no hidden memory between frames; frames are rendered out of order by several workers). Lamps: emissive materials + at most the shared `key`/`fill` point lights (never add new lights, each extra light slows every material). Budget per set: < 450 draw calls and < 900k triangles in view; merge static geometry (`BufferGeometryUtils.mergeGeometries` or InstancedMesh). Shadows: `castShadow` only on things that matter. Rough edges must be bevelled (rbox), surfaces textured (canvasTex/normalTex), nothing floating or intersecting.

## Biến thể Tết (`lib/bien_the/tet.js`)
- Tự nạp khi dựng tập 1; xem bản gốc: thêm `tet=0` vào query. `film.js` tắt Tết trước giây 50 và trong hồi tưởng (358–420 s).
- `NV.<khoá>(ch)` và `BC.<khoá>(s)` gắn đồ Tết vào nhân vật / bối cảnh vừa tạo, rồi `ch.tet(0|1)`, `s.tet(0|1)` để tắt / bật.
- Ngoại lệ của luật "không chữ trong hình": câu đối, chữ Phúc, cờ cây nêu.
- Xem thử: `node thu.cjs tap01/xem_tet thu/tet 1280 - 0 1 2 3 4 5 10`. Pháo hoa khớp các mốc tiếng nổ trong `tap01/audio/foley.py`.
