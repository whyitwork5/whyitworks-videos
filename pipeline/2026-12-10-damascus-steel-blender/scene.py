# Damascus steel — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'timing.json')))
CUTS = json.load(open(os.path.join(HERE, 'cuts.json')))
def W(i, w): return wt(T, i, w)
def hs(i): x = math.sin(i * 127.1 + 31.7) * 43758.5453; return x - math.floor(x)

env = setup(fps=15, res=(540, 960), samples=int(os.environ.get('SAMPLES', 6)))

M = dict(
    steel=metal((0.72, 0.74, 0.78), 0.2, 'steel'),
    dark=paint((0.03, 0.03, 0.035), 0.35, 0.4, 0.7, 'dark'),
    brass=metal((0.95, 0.68, 0.32), 0.25, 'brass'),
    leather=paint((0.09, 0.045, 0.025), 0.55, 0.0, 0.2, 'leather'),
    clay=paint((0.32, 0.13, 0.06), 0.7, 0.0, 0.1, 'clay'),
    rock=paint((0.10, 0.08, 0.07), 0.8, 0.1, 0.0, 'rock'),
    cake=metal((0.42, 0.42, 0.45), 0.45, 'cake'),
    wood=paint((0.16, 0.09, 0.04), 0.6, 0.0, 0.2, 'wood'),
)

def damascus_mat(name='damascus'):
    """Wavy banded steel: Wave texture (bands, distorted) → two steel tones + roughness. 'reveal' value node 0..1 fades the etch in."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']; b.inputs['Metallic'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 6.0, 1.0)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 3.2; wv.inputs['Distortion'].default_value = 9.0
    wv.inputs['Detail'].default_value = 3.0; wv.inputs['Detail Scale'].default_value = 1.4
    L.new(mp.outputs[0], wv.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); r = cr.color_ramp
    r.elements[0].position = 0.35; r.elements[0].color = (0.16, 0.17, 0.2, 1)
    r.elements[1].position = 0.65; r.elements[1].color = (0.92, 0.93, 0.96, 1)
    L.new(wv.outputs['Fac'], cr.inputs['Fac'])
    rev = N.new('ShaderNodeValue'); rev.name = 'reveal'; rev.outputs[0].default_value = 1.0
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (0.7, 0.72, 0.76, 1)
    L.new(rev.outputs[0], mx.inputs['Factor']); L.new(cr.outputs['Color'], mx.inputs['B'])
    L.new(mx.outputs['Result'], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.32; rr.inputs['To Max'].default_value = 0.12
    L.new(wv.outputs['Fac'], rr.inputs['Value'])
    mr = N.new('ShaderNodeMix'); mr.data_type = 'FLOAT'; mr.inputs['A'].default_value = 0.18
    L.new(rev.outputs[0], mr.inputs['Factor']); L.new(rr.outputs['Result'], mr.inputs['B']); L.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m
def set_reveal(m, v): m.node_tree.nodes['reveal'].outputs[0].default_value = v

class Sword:
    """Generic curved sabre: banded blade (X = length, Z = width, thin in Y), brass guard, leather grip, pommel. Origin at the guard."""
    def __init__(self, loc, parent=None, mat=None):
        self.g = group(loc, parent, 'sword'); g = self.g; self.bm = mat or damascus_mat()
        pts = []; n = 26; Lb = 3.4
        for i in range(n + 1):                                   # back (spine) edge, gentle curve
            u = i / n; x = u * Lb; z = 0.11 + 0.28 * u * u - 0.0 * u; pts.append((x, z + 0.06))
        for i in range(n, -1, -1):                               # cutting edge
            u = i / n; x = u * Lb; w = 0.17 * (1 - u ** 3) + 0.01
            pts.append((x, 0.28 * u * u + 0.06 - w))
        pts[n] = (Lb + 0.05, 0.28 + 0.02); pts[n + 1] = (Lb - 0.02, 0.28 - 0.05)
        self.blade = extrude(pts, 0.035, self.bm, (0.05, 0, 0), 0.012, g)
        self.fuller = None
        box((0.07, 0.16, 0.52), (0.0, 0, 0.1), M['brass'], 0.02, g)
        for sz in (-1, 1): sphere(0.045, (0.0, 0, 0.1 + sz * 0.27), M['brass'], g, 16)
        cyl(0.055, 0.85, (-0.47, 0, 0.1), M['leather'], 0.01, g, rot=(0, math.pi / 2, 0), verts=24)
        for k in range(7): torus(0.058, 0.008, (-0.12 - k * 0.11, 0, 0.1), M['brass'], g, rot=(0, math.pi / 2, 0))
        sphere(0.085, (-0.95, 0, 0.1), M['brass'], g, 20)
    def edge(self, u):
        """World point on the cutting edge at fraction u of the blade."""
        x = u * 3.4 + 0.05; w = 0.17 * (1 - u ** 3) + 0.01; return wpos(self.g, (x, 0, 0.28 * u * u + 0.06 - w))

shots = []

# ---------------------------------------------------------------- 0: hook — blade, falling hair cut in slow motion
s = Shot('s0'); shots.append(s)
with s:
    r0 = group(name='r0'); sw0 = Sword((-0.9, 0, 0.9), r0); sw0.g.rotation_euler = (math.pi, -0.75, 0)
    hairM = glow((1.0, 0.92, 0.8), 14, 'hair')
    hA = group((0, 0, 0), r0, 'hairA'); hB = group((0, 0, 0), r0, 'hairB')
    tube((0, 0, 0), (0, 0, 0.7), 0.016, hairM, hA, verts=8); tube((0, 0, 0), (0, 0, -0.7), 0.016, hairM, hB, verts=8)
    spark = sphere(0.05, (0, 0, -9), glow(AMBER, 60, 'spark'), r0, 12)
    stand = box((1.4, 0.5, 0.12), (-1.0, 0, 0.06), M['wood'], 0.03, r0)
    camera(s, 34, 2.0)
s.labels = [dict(word=0, text='LEGEND', p=lambda: hA.location.copy(), dx=150, dy=-300, until=W(0, 9)),
            dict(word=2, text='DAMASCUS STEEL', p=lambda: sw0.edge(0.55), dx=-40, dy=330)]
def u0(t, d, s=s):
    k = t / d; hit = W(0, 5) + 0.15
    ex = sw0.edge(0.62)
    fall = lambda tt: 2.1 - 0.12 * tt - 0.02 * tt * tt
    if t < hit:
        y = ex.z + 0.45 * (hit - t); hA.location = (ex.x, 0, y); hB.location = (ex.x, 0, y)
        hA.rotation_euler = hB.rotation_euler = (0, 0.15 * math.sin(t * 1.3), 0); spark.location = (0, 0, -9)
    else:
        dt = t - hit; zc = ex.z
        hA.location = (ex.x - 0.05 * dt, 0.02, zc + 0.02 + 0.05 * dt - 0.06 * dt * dt); hA.rotation_euler = (0, 0.5 * dt + 0.15, 0)
        hB.location = (ex.x + 0.04 * dt, -0.02, zc - 0.02 - 0.12 * dt - 0.08 * dt * dt); hB.rotation_euler = (0, -0.6 * dt, 0)
        spark.location = ex + V(0, 0, 0.0) if dt < 0.5 else V(0, 0, -9); sc_ = 1 + dt * 3; spark.scale = (sc_, sc_, sc_)
        set_glow(spark.material_slots[0].material, AMBER, 60 * max(0, 1 - dt * 2))
    ex0 = sw0.edge(0.62); look(s.cam, ex0 + V(lerp(1.4, 0.8, ease(k)), lerp(-6.4, -5.0, ease(k)), lerp(0.6, 0.3, ease(k))), ex0 + V(-0.3, 0, lerp(0.4, 0.1, k)))
s.update = u0

# ---------------------------------------------------------------- 1: wootz — sealed crucible, then steel cakes
s = Shot('s1'); shots.append(s)
with s:
    r1 = group(name='r1')
    cru = group((0, 0, 0), r1, 'crucible')
    cyl(0.62, 1.3, (0, 0, 0.65), M['clay'], 0.06, cru, verts=48)
    cyl(0.66, 0.1, (0, 0, 0.05), M['clay'], 0.03, cru, verts=48)
    melt = cyl(0.55, 0.05, (0, 0, 1.28), glow((1.0, 0.45, 0.08), 25, 'melt'), 0, cru, verts=48)
    lid = group((0, 0, 1.33), cru, 'lid'); cyl(0.68, 0.12, (0, 0, 0), M['clay'], 0.04, lid, verts=48); cyl(0.12, 0.12, (0, 0, 0.12), M['clay'], 0.03, lid, verts=24)
    sealM = glow((1.0, 0.5, 0.1), 12, 'seal'); torus(0.64, 0.03, (0, 0, 1.3), sealM, cru)
    coals = [box((0.25 + 0.1 * hs(i), 0.22, 0.14), (1.3 * math.cos(i * 0.7), 1.3 * math.sin(i * 0.7), 0.07), glow((1.0, 0.3 + 0.2 * hs(i), 0.05), 3 + 4 * hs(i), 'coal'), 0.04, r1, rot=(0, 0, i)) for i in range(9)]
    cakes = []
    for i in range(3):
        c = group((3.0 + i * 0.05, -0.2 + i * 0.9 - 0.9, 0), r1, 'cake')
        cyl(0.42, 0.16, (0, 0, 0.08), M['cake'], 0.06, c, verts=40); cakes.append(c)
    cdot = [sphere(0.045, (3.0 + (hs(i) - 0.5) * 0.6, (hs(i + 9) - 0.5) * 0.6, 0.2), glow(CYAN, 20, 'cdot'), r1, 10) for i in range(14)]
    camera(s, 32, 2.4)
cut1 = W(1, 13) - 0.1
s.labels = [dict(word=3, text='INDIA', p=lambda: V(-0.9, 0, 0.3), dx=-60, dy=320, until=cut1),
            dict(word=5, text='WOOTZ', p=lambda: wpos(cakes[1], (0, 0, 0.16)), dx=60, dy=-330, until=cut1),
            dict(word=11, text='SEALED CRUCIBLE', p=lambda: wpos(lid, (0, 0, 0.2)), dx=-40, dy=-330, until=cut1),
            dict(word=14, text='≈1.5% CARBON', p=lambda: V(3.0, 0, 0.3), dx=0, dy=-330, **{'from': cut1})]
def u1(t, d, s=s):
    lid_up = eo((t - W(1, 8)) / 0.8) * (1 - eo((t - W(1, 11)) / 0.6))
    lid.location = (0, 0, 1.33 + 0.9 * lid_up); lid.rotation_euler = (0.25 * lid_up, 0, 0)
    set_glow(sealM, (1.0, 0.5, 0.1), 2 + 20 * clamp((t - W(1, 11)) / 0.4, 0, 1))
    for i, c in enumerate(coals): set_glow(c.material_slots[0].material, None, 3 + 4 * (0.5 + 0.5 * math.sin(t * 3 + i * 1.7)))
    for i, c in enumerate(cakes):
        e = eo((t - 0.6 - i * 0.18) / 0.7); c.location.z = (1 - e) * 1.5; c.rotation_euler = (0, 0, t * 0.15 + i)
    for i, p in enumerate(cdot):
        e = eo((t - cut1 - 0.2 - i * 0.04) / 0.4) if t > cut1 else 0
        p.location.z = 0.2 + 0.0 * e if e > 0 else -9
        p.scale = (e, e, e)
    if t < cut1:
        k = ease(t / cut1); look(s.cam, (lerp(-2.2, 0.2, k), lerp(-4.8, -5.4, k), lerp(2.6, 2.4, k)), (lerp(0.6, 1.2, k), 0, 0.8))
    else:
        k = ease((t - cut1) / (d - cut1)); look(s.cam, (lerp(4.2, 3.9, k), lerp(-2.4, -2.0, k), lerp(1.7, 1.5, k)), (3.0, -0.2, 0.15))
s.update = u1

# ---------------------------------------------------------------- shared micro-block (scenes 2 and 3)
def micro_block(parent, n=110, seed=3):
    """A cut-away cube of steel (glass) with hard carbide particles inside. Returns (group, particles, random pos, band pos)."""
    g = group((0, 0, 1.3), parent, 'block')
    box((2.2, 2.2, 2.2), (0, 0, 0), glass((0.75, 0.8, 0.9), 0.18, name='matrix'), 0.06, g)
    edgeM = glow(BLUE, 4, 'blockedge')
    for (a, b) in [((-1.1, -1.1, -1.1), (1.1, -1.1, -1.1)), ((-1.1, -1.1, 1.1), (1.1, -1.1, 1.1)), ((-1.1, -1.1, -1.1), (-1.1, -1.1, 1.1)), ((1.1, -1.1, -1.1), (1.1, -1.1, 1.1))]:
        tube(a, b, 0.012, edgeM, g, verts=8)
    carbM = glow(CYAN, 6, 'carbide'); rnd = random.Random(seed)
    parts, P0, P1 = [], [], []
    bands = [-0.7, -0.23, 0.23, 0.7]
    for i in range(n):
        p0 = V(rnd.uniform(-0.95, 0.95), rnd.uniform(-0.95, 0.95), rnd.uniform(-0.95, 0.95))
        bz = bands[i % 4] + 0.08 * math.sin(p0.x * 3.0 + i) + rnd.uniform(-0.05, 0.05)
        p1 = V(p0.x, p0.y, bz)
        o = box((0.08, 0.08, 0.08), p0, carbM, 0.01, g, rot=(rnd.random() * 3, rnd.random() * 3, rnd.random() * 3))
        parts.append(o); P0.append(p0); P1.append(p1)
    return g, parts, P0, P1, carbM

# ---------------------------------------------------------------- 2: carbide — hard particles inside the steel
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='r2'); blk2, parts2, P02, P12, carb2 = micro_block(r2)
    camera(s, 34, 4.0)
s.labels = [dict(word=7, text='IRON CARBIDE', p=lambda: wpos(parts2[5]), dx=-60, dy=-330),
            dict(word=5, text='VERY HARD', p=lambda: wpos(parts2[17]), dx=40, dy=330)]
def u2(t, d, s=s):
    k = ease(t / d)
    for i, o in enumerate(parts2):
        e = eo((t - 0.2 - (i % 30) * 0.03) / 0.5); o.scale = (e, e, e); o.rotation_euler.z = t * 0.6 + i
    set_glow(carb2, CYAN, 6 + 10 * clamp((t - W(2, 6)) / 0.3, 0, 1) * (1 - clamp((t - W(2, 6) - 0.6) / 0.6, 0, 1) * 0.5))
    blk2.rotation_euler = (0, 0, 0.25 * t / d - 0.1)
    look(s.cam, (lerp(4.0, 3.4, k), lerp(-6.8, -6.0, k), lerp(1.9, 1.6, k)), (0, 0, 1.3))
s.update = u2

# ---------------------------------------------------------------- 3: bands — vanadium traces, heat + hammer cycles
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='r3'); blk3, parts3, P03, P13, carb3 = micro_block(r3)
    vanM = glow(MAG, 14, 'vanadium'); rnd = random.Random(9)
    van = [sphere(0.05, V(rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9)), vanM, blk3, 12) for _ in range(16)]
    hammer = group((0, 0, 6), r3, 'hammer')
    box((0.9, 0.7, 0.6), (0, 0, 0), M['steel'], 0.06, hammer); box((0.95, 0.75, 0.08), (0, 0, -0.32), M['dark'], 0.03, hammer)
    tube((0, 0, 0.3), (0, 0, 2.6), 0.07, M['wood'], hammer);
    heatM = glow((1.0, 0.35, 0.05), 0, 'heat'); heat = box((2.8, 2.8, 0.16), (0, 0, 0.08), heatM, 0.04, r3)
    bpy.ops.object.light_add(type='POINT', location=(0, -1.8, 0.6)); hl = bpy.context.object; hl.data.color = (1.0, 0.4, 0.1); hl.data.energy = 0
    camera(s, 34, 4.0)
cut3 = CUTS['cut3'] - T['scenes'][3]['start']
s.labels = [dict(word=2, text='VANADIUM TRACES', p=lambda: wpos(van[3]), dx=-60, dy=-330, until=cut3),
            dict(word=8, text='BANDS', p=lambda: wpos(blk3, (1.1, -1.1, 0.23)), dx=80, dy=300, until=cut3),
            dict(word=12, text='HEAT', p=lambda: wpos(blk3, (-1.1, -1.1, -0.6)), dx=-40, dy=320, **{'from': cut3}),
            dict(word=14, text='HAMMER', p=lambda: wpos(hammer, (0, 0, 0.3)), dx=60, dy=-330, **{'from': cut3})]
def u3(t, d, s=s):
    align = ease((t - W(3, 3)) / max(0.5, (W(3, 8) - W(3, 3)))) * 0.75
    cyc = []
    if t >= cut3:
        # heating / hammer cycles push the alignment to complete
        n = 3; per = (d - cut3) / n; ph = (t - cut3) / per; ci = min(int(ph), n - 1); f = ph - ci
        align = 0.75 + 0.25 * eo((t - cut3) / (d - cut3))
        h = max(0.0, math.sin(min(1, f) * math.pi)); set_glow(heatM, (1.0, 0.35, 0.05), 0.0)
        heat.hide_render = False
        set_glow(heatM, (1.0, 0.3 + 0.2 * h, 0.05), 3 + 14 * h); hl.data.energy = 900 * h
        # hammer strike at f ~ 0.55 (slow motion feel: hold near impact)
        fz = 2.4 * (1 - eo(f / 0.55)) if f < 0.55 else 2.4 * ease((f - 0.6) / 0.4) if f > 0.6 else 0
        hammer.location = (0.1, 0, 1.3 + 1.1 + 0.32 + fz); blk3.scale = (1 + 0.03 * (f > 0.55 and f < 0.65), 1, 1 - 0.04 * (f > 0.55 and f < 0.65))
    else:
        hammer.location = (0, 0, 9); heat.hide_render = True; hl.data.energy = 0; blk3.scale = (1, 1, 1)
    for i, o in enumerate(parts3):
        a = clamp(align * 1.15 - (i % 20) * 0.01, 0, 1); o.location = lv(P03[i], P13[i], a); o.rotation_euler.z = t * 0.6 + i
    set_glow(vanM, MAG, 14 * clamp((t - W(3, 2) + 0.2) / 0.4, 0, 1))
    for i, v in enumerate(van): v.location.z += 0.0
    if t < cut3:
        k = ease(t / cut3); blk3.rotation_euler = (0, 0, -0.15 + 0.1 * k)
        look(s.cam, (lerp(3.6, 3.2, k), lerp(-6.6, -6.2, k), lerp(1.5, 1.4, k)), (0, 0, 1.3))
    else:
        k = ease((t - cut3) / (d - cut3)); blk3.rotation_euler = (0, 0, -0.05)
        look(s.cam, (lerp(-4.4, -4.0, k), lerp(-7.4, -7.0, k), lerp(1.7, 1.9, k)), (0, 0, 1.9))
s.update = u3

# ---------------------------------------------------------------- 4: pattern — etch reveal along the blade, then "lost"
s = Shot('s4'); shots.append(s)
with s:
    r4 = group(name='r4'); sw4 = Sword((-1.7, 0, 1.2), r4); sw4.g.rotation_euler = (0, -0.18, 0)
    glintM = glow((1, 1, 1), 0, 'glint'); glint = box((0.06, 0.2, 0.9), (0, -0.05, 0), glintM, 0, r4)
    ped = group((0, 0, 0), r4, 'ped'); box((1.6, 0.9, 0.5), (-0.4, 0, 0.25), M['dark'], 0.05, ped); box((1.7, 1.0, 0.06), (-0.4, 0, 0.53), M['brass'], 0.02, ped)
    sw4b_root = group(name='r4b'); fog = None
    camera(s, 34, 2.2)
cut4 = CUTS['cut5'] - T['scenes'][4]['start']
s.labels = [dict(word=0, text='ETCHED', p=lambda: sw4.edge(0.3), dx=-60, dy=330, until=cut4),
            dict(word=7, text='WAVY PATTERN', p=lambda: sw4.edge(0.7), dx=-80, dy=-330, until=cut4),
            dict(word=11, text='LOST ≈1750', p=lambda: wpos(sw4.g, (1.6, 0, 0.3)), dx=0, dy=-360, **{'from': cut4})]
def u4(t, d, s=s):
    rv = ease((t - 0.2) / max(0.6, W(4, 4) - 0.2)); set_reveal(sw4.bm, rv)
    u = clamp((t - 0.2) / max(0.6, W(4, 4) - 0.2), 0, 1); gp = sw4.edge(u) + V(0, -0.03, 0.12)
    glint.location = gp; glint.rotation_euler = (0, -0.18, 0); set_glow(glintM, (1, 1, 1), 8 * math.sin(math.pi * u) if t < W(4, 5) else 0)
    if t < cut4:
        k = ease(t / cut4); look(s.cam, (lerp(-1.4, 1.6, k), lerp(-2.4, -2.2, k), lerp(1.9, 1.8, k)), sw4.edge(lerp(0.25, 0.75, k)) + V(0, 0, 0.1), focus=None)
    else:
        k = ease((t - cut4) / (d - cut4))
        set_reveal(sw4.bm, 1.0)
        look(s.cam, (lerp(0.2, 0.0, k), lerp(-6.5, -7.6, k), lerp(1.6, 1.9, k)), (0.0, 0, 1.25))
s.update = u4

# ---------------------------------------------------------------- 5: recap — ore, carbide bands, the blade; hero shot
s = Shot('s5'); shots.append(s)
with s:
    r5 = group(name='r5')
    ore = group((-2.2, 0.6, 0), r5, 'ore')
    rnd = random.Random(5)
    for i in range(7): box((0.35 + rnd.random() * 0.3, 0.3 + rnd.random() * 0.3, 0.25 + rnd.random() * 0.2), (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0.15), M['rock'], 0.08, ore, rot=(rnd.random(), rnd.random(), rnd.random()))
    for i in range(5): sphere(0.04, (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.45, -0.2), rnd.uniform(0.2, 0.4)), glow(MAG, 18, 'oreV'), ore, 10)
    blk5, parts5, P05, P15, carb5 = micro_block(r5, 60, 11); blk5.location = (0.2, 1.0, 0.9); blk5.scale = (0.55, 0.55, 0.55)
    for i, o in enumerate(parts5): o.location = P15[i]
    sw5 = Sword((-0.8, -0.6, 2.4), r5); sw5.g.rotation_euler = (0, -0.25, 0.15)
    camera(s, 30, 2.8)
cut5 = CUTS['cut6'] - T['scenes'][5]['start']
s.labels = [dict(word=0, text='RARE ORE', p=lambda: wpos(ore, (0, 0, 0.4)), dx=-20, dy=-330, until=cut5),
            dict(word=3, text='CARBIDE BANDS', p=lambda: wpos(blk5, (0, -1.1, 1.1)), dx=40, dy=-420, until=cut5),
            dict(word=5, text='PATIENT FORGING', p=lambda: sw5.edge(0.6), dx=-40, dy=330, until=cut5)]
def u5(t, d, s=s):
    set_reveal(sw5.bm, 1.0)
    if t < cut5:
        k = ease(t / cut5); sw5.g.location = (-0.8, -0.6, 2.4); sw5.g.rotation_euler = (0, -0.25, 0.15)
        look(s.cam, (lerp(1.6, 1.0, k), lerp(-7.2, -6.6, k), lerp(3.0, 2.8, k)), (0.0, 0.3, 1.4))
    else:
        k = ease((t - cut5) / (d - cut5))
        sw5.g.location = (0, -0.6, 0.9); sw5.g.rotation_euler = (0, -math.pi / 2 + 0.06, 0.6 + 0.5 * k)
        look(s.cam, (lerp(1.2, 0.8, k), lerp(-6.6, -5.8, k), lerp(1.5, 1.8, k)), (-0.2, -0.6, 2.6))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
if os.environ.get('BUILD_ONLY'): sys.exit(0)
render(shots, T, out_dir=os.path.join(HERE, 'frames'), anchors_dir=os.path.join(HERE, 'anchors'))
