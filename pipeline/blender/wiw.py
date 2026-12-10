"""Why It Works — Blender (Cycles) scene library.

Used by a per-video scene.py:   python3 scene.py <from_frame> <to_frame>
Blender coords: X right, Y forward (negative = away from default camera side), Z up.
Renders the 3D layer only (no text). Titles, labels, captions and the end card are drawn later by overlay.html at 1080x1920.
Each rendered frame also writes the screen position of every label anchor to anchors/<frame>.json.
"""
import bpy, math, os, sys, json, time
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

AMBER = (1.0, 0.55, 0.12)
CYAN = (0.12, 0.75, 1.0)
BLUE = (0.18, 0.45, 1.0)
MAG = (1.0, 0.18, 0.55)
VIOLET = (0.45, 0.25, 1.0)
RED = (1.0, 0.12, 0.06)
GREEN = (0.2, 1.0, 0.45)
WHITE = (1, 1, 1)

HERE = os.path.dirname(os.path.abspath(__file__))
_mats = {}


def clamp(x, a, b): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def ease(x):
    x = clamp(x, 0, 1); return 4 * x * x * x if x < .5 else 1 - pow(-2 * x + 2, 3) / 2
def eo(x):
    x = clamp(x, 0, 1); return 1 - pow(1 - x, 3)
def V(x, y, z): return Vector((x, y, z))
def lv(a, b, k): return a.lerp(b, k)


# ---------------------------------------------------------------- materials
def _principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes['Principled BSDF']

def metal(col=(0.6, 0.62, 0.66), rough=0.25, name=None):
    m, b = _principled(name or 'metal')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough; return m

def paint(col=(0.05, 0.055, 0.065), rough=0.4, metallic=0.3, coat=0.6, name=None):
    """Painted / anodized surface with clear coat — the default for housings."""
    m, b = _principled(name or 'paint')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.08; return m

def glass(col=(0.8, 0.9, 1.0), rough=0.05, alpha=1.0, name=None):
    m, b = _principled(name or 'glass')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.45
    b.inputs['Alpha'].default_value = alpha; return m

def glow(col=CYAN, strength=15.0, name=None):
    """Emissive neon. Animate with set_glow(mat, col, strength)."""
    m, b = _principled(name or 'glow')
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = strength
    return m

def set_glow(m, col=None, strength=None):
    b = m.node_tree.nodes['Principled BSDF']
    if col is not None: b.inputs['Emission Color'].default_value = (*col, 1)
    if strength is not None: b.inputs['Emission Strength'].default_value = strength

def set_alpha(m, a):
    """Fade a material (Cycles: alpha via Principled Alpha)."""
    m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a

def mix_col(a, b, k): return tuple(lerp(a[i], b[i], k) for i in range(3))


# ---------------------------------------------------------------- geometry
# Meshes are built with bmesh and CACHED by shape, so identical parts share one mesh (fast to build, fast to render).
# Materials are assigned per object (slot link = OBJECT), so shared meshes can still have different materials.
import bmesh
_mesh_cache = {}

def _bevel_bm(bm, w, segs=3, angle=30):
    if not w: return
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=w, segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)

def _mesh(key, build, bevel=0.0, smooth=True):
    k = (key, round(bevel, 4), smooth)
    if k in _mesh_cache: return _mesh_cache[k]
    bm = bmesh.new(); build(bm); _bevel_bm(bm, bevel)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(str(key)); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    if smooth:
        try: me.set_sharp_from_angle(angle=math.radians(40))
        except Exception: pass
    me.materials.append(None)
    _mesh_cache[k] = me; return me

def _obj(me, mat, loc, rot, parent, name='o'):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if mat is not None:
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    if parent is not None: o.parent = parent
    return o

def box(size=(1, 1, 1), loc=(0, 0, 0), mat=None, bevel=0.03, parent=None, rot=(0, 0, 0)):
    sx, sy, sz = size; bevel = min(bevel, min(size) * 0.45) if bevel else 0
    def b(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts: v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    return _obj(_mesh(('box', round(sx, 4), round(sy, 4), round(sz, 4)), b, bevel, bool(bevel)), mat, loc, rot, parent, 'box')

def cyl(r=0.5, h=1.0, loc=(0, 0, 0), mat=None, bevel=0.02, parent=None, rot=(0, 0, 0), verts=48, cap=True):
    bevel = min(bevel, r * 0.4, h * 0.4) if bevel and cap else 0
    def b(bm): bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=h)
    return _obj(_mesh(('cyl', round(r, 4), round(h, 4), verts, cap), b, bevel, True), mat, loc, rot, parent, 'cyl')

def cone(r1=0.5, r2=0.0, h=1.0, loc=(0, 0, 0), mat=None, bevel=0.0, parent=None, rot=(0, 0, 0), verts=48):
    def b(bm): bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r1, radius2=r2, depth=h)
    return _obj(_mesh(('cone', r1, r2, h, verts), b, bevel, True), mat, loc, rot, parent, 'cone')

def sphere(r=0.5, loc=(0, 0, 0), mat=None, parent=None, seg=32):
    def b(bm): bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    return _obj(_mesh(('sph', r, seg), b, 0, True), mat, loc, (0, 0, 0), parent, 'sph')

def torus(R=0.5, r=0.03, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), seg=64, rseg=10):
    def b(bm):
        vs = []
        for i in range(seg):
            a = i / seg * math.tau; c = Vector((math.cos(a), math.sin(a), 0))
            for j in range(rseg):
                q = j / rseg * math.tau; vs.append(bm.verts.new(c * (R + r * math.cos(q)) + Vector((0, 0, r * math.sin(q)))))
        for i in range(seg):
            for j in range(rseg):
                i2, j2 = (i + 1) % seg, (j + 1) % rseg
                bm.faces.new((vs[i * rseg + j], vs[i2 * rseg + j], vs[i2 * rseg + j2], vs[i * rseg + j2]))
    return _obj(_mesh(('tor', R, r, seg, rseg), b, 0, True), mat, loc, rot, parent, 'tor')

def tube(p0, p1, r=0.04, mat=None, parent=None, verts=16):
    """Cylinder from point p0 to p1 (cables, pipes, beams)."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cyl(r, d.length, (p0 + p1) / 2, mat, 0, parent, verts=verts)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o

def extrude(pts2d, depth, mat=None, loc=(0, 0, 0), bevel=0.03, parent=None, plane='XZ', rot=(0, 0, 0)):
    """Extrude a 2D outline (list of (u,v), counter-clockwise) by depth. plane='XZ': outline in X/Z, depth along Y."""
    key = ('ext', tuple((round(u, 4), round(v, 4)) for u, v in pts2d), depth, plane)
    def b(bm):
        n = len(pts2d); vs = []
        for s in (-depth / 2, depth / 2):
            for (u, v) in pts2d: vs.append(bm.verts.new((u, s, v) if plane == 'XZ' else (u, v, s)))
        bm.faces.new(vs[:n]); bm.faces.new(vs[n:])
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((vs[i], vs[j], vs[n + j], vs[n + i]))
    return _obj(_mesh(key, b, bevel, bool(bevel)), mat, loc, rot, parent, 'ext')

def plane(size=(1, 1), loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0)):
    """Flat quad in X/Y (normal +Z) — rotate for screens/decals; UVs 0..1."""
    key = ('plane', size)
    if key not in _mesh_cache:
        me = bpy.data.meshes.new('plane'); w, h = size[0] / 2, size[1] / 2
        me.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(); 
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
        me.materials.append(None); _mesh_cache[key] = me
    return _obj(_mesh_cache[key], mat, loc, rot, parent, 'plane')

def group(loc=(0, 0, 0), parent=None, name='grp'):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc
    if parent is not None: e.parent = parent
    return e

def wpos(o, local=(0, 0, 0)):
    """World position of a point given in o's local space (for label anchors)."""
    bpy.context.view_layer.update(); return o.matrix_world @ Vector(local)


# ---------------------------------------------------------------- shots / collections
class Shot:
    """One scene of the video. build() creates objects inside self.col; update(t, d) animates them and the camera.
    labels: list of dicts {word, text, p (callable → world Vector), dx, dy, from?, until?} (same meaning as the old JS)."""
    def __init__(self, name):
        self.col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(self.col)
        self.cam = None; self.labels = []
    def __enter__(self):
        lc = bpy.context.view_layer.layer_collection.children[self.col.name]
        bpy.context.view_layer.active_layer_collection = lc; return self
    def __exit__(self, *a):
        bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
    def show(self, on):
        self.col.hide_render = not on; self.col.hide_viewport = not on

def camera(shot, lens=30, fstop=2.8):
    with shot:
        bpy.ops.object.camera_add(); c = bpy.context.object
    c.data.lens = lens; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.clip_end = 300
    shot.cam = c; return c

def look(cam, pos, tgt, focus=None):
    """Place camera at pos looking at tgt; focus distance = distance to tgt unless given."""
    pos, tgt = Vector(pos), Vector(tgt); cam.location = pos
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (tgt - pos).to_track_quat('-Z', 'Y')
    cam.data.dof.focus_distance = focus if focus else (tgt - pos).length


# ---------------------------------------------------------------- environment (the channel look)
def _hex_image(path):
    """Tileable hex-line mask (white lines on black), one period = 1 x sqrt(3) units."""
    if os.path.exists(path): return
    import numpy as np
    from PIL import Image
    w, h = 256, int(256 * 1.7320508)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    px = xs / w * 1.0; py = ys / h * 1.7320508
    r = np.array([1.0, 1.7320508]); hh = r / 2
    def m(a, b): return a - b * np.floor(a / b)
    ax = m(px, 1.0) - 0.5; ay = m(py, 1.7320508) - 0.8660254
    bx = m(px - 0.5, 1.0) - 0.5; by = m(py - 0.8660254, 1.7320508) - 0.8660254
    use_a = (ax * ax + ay * ay) < (bx * bx + by * by)
    gx = np.where(use_a, ax, bx); gy = np.where(use_a, ay, by)
    gx, gy = np.abs(gx), np.abs(gy)
    hexd = np.maximum(gx * 0.5 + gy * 0.8660254, gx)
    d = 0.5 - hexd
    line = 1.0 - np.clip(d / 0.035, 0, 1)
    Image.fromarray((line * 255).astype(np.uint8)).save(path)

def setup(fps=15, res=(540, 960), samples=10, out='frames'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 3
    sc.cycles.adaptive_threshold = float(os.environ.get('NOISE', 0.08))
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = bool(int(os.environ.get('PERSIST', '0')))
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.fps = fps; sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.view_settings.exposure = 0.3
    # world: deep violet
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.010, 0.006, 0.028, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
    env = {}
    env['backdrop'] = _backdrop()
    env['floor'] = _floor()
    env['strips'] = _strips()
    env['lights'] = _lights()
    return env

def _backdrop():
    """Huge curved emissive horizon far away: violet sky with amber / cyan / magenta glows."""
    me_o = cyl(160, 120, (0, 0, 40), None, 0, verts=96, cap=False)
    me_o.data = me_o.data.copy(); me_o.data.materials.clear()
    me_o.name = 'backdrop'
    m = bpy.data.materials.new('backdrop'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    # height ramp: horizon bright violet → dark top
    hmap = N.new('ShaderNodeMapRange'); hmap.inputs['From Min'].default_value = -40; hmap.inputs['From Max'].default_value = 25
    L.new(sep.outputs['Z'], hmap.inputs['Value'])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.10, 0.05, 0.22, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.006, 0.004, 0.02, 1)
    L.new(hmap.outputs['Result'], ramp.inputs['Fac'])
    # azimuth glows: use X position around the cylinder
    def glowband(col, x0, width, amp):
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = x0 - width; mr.inputs['From Max'].default_value = x0 + width
        mr.inputs['To Min'].default_value = 0; mr.inputs['To Max'].default_value = 1; L.new(sep.outputs['X'], mr.inputs['Value'])
        # bell: 1 - |2f-1|
        a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 2; a.inputs[2].default_value = -1
        L.new(mr.outputs['Result'], a.inputs[0])
        ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(a.outputs[0], ab.inputs[0])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(ab.outputs[0], inv.inputs[1])
        hb = N.new('ShaderNodeMapRange'); hb.inputs['From Min'].default_value = -30; hb.inputs['From Max'].default_value = 5
        hb.inputs['To Min'].default_value = 1; hb.inputs['To Max'].default_value = 0; L.new(sep.outputs['Z'], hb.inputs['Value'])
        m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(inv.outputs[0], m1.inputs[0]); L.new(hb.outputs['Result'], m1.inputs[1])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'
        mx.inputs['B'].default_value = (col[0] * amp, col[1] * amp, col[2] * amp, 1)
        L.new(m1.outputs[0], mx.inputs['Factor']); return mx
    last = ramp.outputs['Color']
    for col, x0, wd, amp in ((AMBER, 90, 90, 0.55), (CYAN, -90, 90, 0.5), (MAG, 0, 70, 0.35)):
        g = glowband(col, x0, wd, amp); L.new(last, g.inputs['A']); last = g.outputs['Result']
    L.new(last, em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
    L.new(em.outputs[0], out.inputs['Surface'])
    me_o.data.materials.append(m)
    me_o.visible_shadow = False; me_o.visible_diffuse = False
    return me_o

def _floor():
    img_path = os.path.join(HERE, 'hex.png'); _hex_image(img_path)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0)); o = bpy.context.object; o.name = 'floor'
    m = bpy.data.materials.new('floor'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.012, 0.012, 0.02, 1); b.inputs['Metallic'].default_value = 0.6
    b.inputs['Roughness'].default_value = 0.14
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.9, 0.9 / 1.7320508, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    tex = N.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(img_path); tex.interpolation = 'Cubic'
    try: tex.image.colorspace_settings.name = 'Non-Color'
    except Exception: pass
    L.new(mp.outputs[0], tex.inputs['Vector'])
    # distance fade for lines
    dist = N.new('ShaderNodeVectorMath'); dist.operation = 'LENGTH'; L.new(tc.outputs['Object'], dist.inputs[0])
    fade = N.new('ShaderNodeMapRange'); fade.inputs['From Min'].default_value = 6; fade.inputs['From Max'].default_value = 30
    fade.inputs['To Min'].default_value = 1; fade.inputs['To Max'].default_value = 0; L.new(dist.outputs['Value'], fade.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(tex.outputs['Color'], mul.inputs[0]); L.new(fade.outputs['Result'], mul.inputs[1])
    b.inputs['Emission Color'].default_value = (0.25, 0.35, 1.0, 1)
    sm = N.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = 0.9; L.new(mul.outputs[0], sm.inputs[0])
    L.new(sm.outputs[0], b.inputs['Emission Strength'])
    # lines slightly rougher
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.14; rr.inputs['To Max'].default_value = 0.4
    L.new(tex.outputs['Color'], rr.inputs['Value']); L.new(rr.outputs['Result'], b.inputs['Roughness'])
    o.data.materials.append(m); o['emis_node'] = sm.name
    return o

def floor_glow(env, strength):
    """Scale hex-line brightness (e.g. pulse on an impact)."""
    m = env['floor'].data.materials[0]; m.node_tree.nodes[env['floor']['emis_node']].inputs[1].default_value = strength

def _strips():
    out = []
    for x, col in ((-4.2, AMBER), (4.2, BLUE), (-4.9, BLUE), (4.9, AMBER)):
        o = box((0.05, 120, 0.02), (x, -40, 0.01), glow(col, 25), 0); out.append(o)
    return out

def _lights():
    def area(loc, tgt, col, energy, size, name):
        bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.name = name
        l.data.color = col; l.data.energy = energy; l.data.size = size
        l.rotation_mode = 'QUATERNION'; l.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y'); return l
    return {
        'key': area((3, 6, 9), (0, -2, 0), (1, 0.97, 0.92), 1400, 5, 'key'),
        'rimC': area((-8, -10, 4), (0, -2, 1), CYAN, 2400, 5, 'rimC'),
        'rimA': area((8, -10, 4), (0, -2, 1), AMBER, 2200, 5, 'rimA'),
        'back': area((0, -22, 6), (0, -2, 0), MAG, 2600, 8, 'back'),
    }


# ---------------------------------------------------------------- render loop
def render(shots, timing, fps_out=30, fps_render=15, out_dir='frames', anchors_dir='anchors', argv=None):
    """Render frames [from,to) at fps_render. Resumable (skips existing files).
    timing = timing.json content (scenes with start/end/words, total, endStart)."""
    argv = argv if argv is not None else sys.argv
    sc = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True); os.makedirs(anchors_dir, exist_ok=True)
    T = timing; n_total = int(math.ceil(T['endStart'] * fps_render)) + 1
    a = int(argv[-2]) if len(argv) > 2 and argv[-2].lstrip('-').isdigit() else 0
    b = int(argv[-1]) if len(argv) > 1 and argv[-1].lstrip('-').isdigit() else n_total
    b = min(b, n_total)
    print('frames', a, b, 'of', n_total, flush=True)
    flist = [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(a, b)
    for f in flist:
        p = os.path.join(out_dir, f'{f:05d}.png')
        if os.path.exists(p): continue
        t = min(f / fps_render, T['endStart'] - 1e-3)
        i = next((k for k, s in enumerate(T['scenes']) if t < s['end']), len(T['scenes']) - 1)
        s = T['scenes'][i]; lt = t - s['start']; d = s['end'] - s['start']
        for k, sh in enumerate(shots): sh.show(k == i)
        sh = shots[i]; sh.scene_index = i; sh.update(lt, d)
        sc.camera = sh.cam; bpy.context.view_layer.update()
        # label anchors in output pixels (1080x1920)
        an = []
        for L_ in sh.labels:
            try:
                co = world_to_camera_view(sc, sh.cam, L_['p']())
                an.append([co.x * 1080, (1 - co.y) * 1920, co.z])
            except Exception:
                an.append(None)
        sc.render.filepath = p + '.tmp.png'
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        os.replace(p + '.tmp.png', p)
        json.dump({'scene': i, 't': t, 'anchors': an}, open(os.path.join(anchors_dir, f'{f:05d}.json'), 'w'))
        print('frame', f, 'scene', i, round(time.time() - t0, 1), 's', flush=True)

def wt(timing, scene_index, word):
    """Local time (s from scene start) of word #word in scene scene_index."""
    s = timing['scenes'][scene_index]; return s['words'][min(word, len(s['words']) - 1)][1] - s['start']

def export_labels(shots, path='labels.json'):
    """Write the label specs (without anchor functions) for overlay.html."""
    out = []
    for sh in shots:
        out.append([{k: v for k, v in L.items() if k != 'p'} for L in sh.labels])
    json.dump(out, open(path, 'w'), indent=1)
