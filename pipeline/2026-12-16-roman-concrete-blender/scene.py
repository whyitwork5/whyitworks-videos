# Roman concrete — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *
import wiw
from mathutils import noise

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'timing.json')))
CUTS = json.load(open(os.path.join(HERE, 'cuts.json')))
def W(i, w): return wt(T, i, w)
def loc_cut(name, i): return CUTS[name] - T['scenes'][i]['start']
PI = math.pi
env = setup(fps=15, res=(540, 960), samples=int(os.environ.get('SAMPLES', 6)))
for _l in env['lights'].values(): _l.visible_camera = False
env['lights']['key'].visible_glossy = False
_L0 = {k: (l.location.copy(), l.data.energy) for k, l in env['lights'].items()}
def lights(mul=1.0, key=None, dz=0.0):
    for k, l in env['lights'].items():
        l.location = _L0[k][0] + V(0, 0, dz); l.data.energy = _L0[k][1] * (key if (k == 'key' and key is not None) else mul)

_glow, _sg = glow, set_glow
def glow(col=CYAN, strength=15.0, name=None): return _glow(col, 0.62 * strength ** .5, name)
def set_glow(m, col=None, strength=None): _sg(m, col, None if strength is None else 0.62 * max(strength, 0) ** .5)
def vis(g, on):
    for o in [g] + list(g.children_recursive): o.hide_render = not on
def k01(t, a, b): return clamp((t - a) / (b - a), 0, 1)
_n = [0]
def mesh(build, mat, parent, loc=(0, 0, 0), smooth=True, rot=(0, 0, 0)):
    _n[0] += 1; return wiw._obj(wiw._mesh(('custom', _n[0]), build, 0, smooth), mat, loc, rot, parent, 'mesh')
def lamp(parent, loc, col, e, r=.2):
    bpy.ops.object.light_add(type='POINT', location=loc); l = bpy.context.object; l.data.color = col; l.data.energy = e; l.data.shadow_soft_size = r
    l.parent = parent; l.visible_camera = False; return l

# ---------------------------------------------------------------- materials
def stone(c1, c2, scale=3.0, bump=.35, rough=.8, name='stone', emis=0.0, speck=None):
    """Procedural mineral surface: two-tone noise, fine grain, bump."""
    m, b = wiw._principled(name); nt = m.node_tree; N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord')
    def nz(s, det): 
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = det; L.new(tc.outputs['Object'], n.inputs['Vector']); return n
    n1, n2 = nz(scale, 5), nz(scale * 9, 3)
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .35; e[0].color = (*c1, 1); e[1].position = .68; e[1].color = (*c2, 1)
    L.new(n1.outputs['Fac'], cr.inputs['Fac']); col = cr.outputs['Color']
    if speck:
        vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale * 7; L.new(tc.outputs['Object'], vo.inputs['Vector'])
        lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .12; L.new(vo.outputs['Distance'], lt.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = (*speck, 1); L.new(lt.outputs[0], mx.inputs['Factor']); L.new(col, mx.inputs['A']); col = mx.outputs['Result']
    L.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .5; L.new(n2.outputs['Fac'], ad.inputs[0]); L.new(n1.outputs['Fac'], ad.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .06; L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    if emis: L.new(col, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis
    return m
def set_emis(m, v): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = v
def puff_mat(col, a=.25, em=.6, name='puff'):
    """Soft volumetric-looking puff: opaque in the middle, transparent at the rim."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = em; e.name = 'em'
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], inv.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5; L.new(inv.outputs[0], pw.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = a; mu.name = 'a'; L.new(pw.outputs[0], mu.inputs[0])
    mx = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m
def set_puff(m, a): m.node_tree.nodes['a'].inputs[1].default_value = a
bpy.context.scene.cycles.transparent_max_bounces = 24

M = dict(
    conc=stone((.20, .17, .145), (.43, .38, .33), 1.6, .4, .85, 'conc'), concD=stone((.11, .095, .085), (.24, .21, .185), 2.2, .5, .9, 'concD'),
    mort=stone((.13, .105, .09), (.30, .245, .20), 2.5, .9, .88, 'mort', speck=(.09, .065, .055)), black=paint((.004, .003, .004), 1, 0, 0, 'black'),
    marble=stone((.55, .53, .50), (.80, .78, .74), 1.2, .08, .35, 'marble'), lead=stone((.16, .17, .19), (.30, .31, .34), 1.5, .2, .45, 'lead'),
    tile=stone((.30, .10, .05), (.50, .19, .09), 3, .3, .7, 'tile'),
    lime=stone((.82, .81, .78), (1, .99, .95), 4, .35, .7, 'lime', emis=.10),
    ash=stone((.22, .09, .06), (.42, .20, .13), 5, .6, .95, 'ash'), rockA=stone((.10, .10, .12), (.24, .25, .28), 3, .5, .7, 'rockA'),
    rockB=stone((.28, .13, .08), (.48, .26, .16), 3, .5, .75, 'rockB'), rockC=stone((.34, .28, .20), (.56, .48, .36), 3, .5, .75, 'rockC'),
    wood=stone((.16, .075, .03), (.34, .17, .075), 2, .3, .55, 'wood'), bronze=metal((.85, .55, .25), .28, 'bronze'), steel=metal((.72, .74, .78), .22, 'steel'),
    dark=paint((.02, .02, .026), .4, .3, .6, 'dark'), clay=stone((.40, .15, .07), (.62, .27, .13), 2, .12, .5, 'clay'),
)
wiw._sg0 = _sg

# ---------------------------------------------------------------- rocks
def _rock(bm, seed, sub=3, amp=.28):
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    off = V(seed * 7.3, seed * 3.1, seed * 5.7)
    for v in bm.verts:
        n = v.co.normalized(); v.co = n * (1 + amp * noise.noise(n * 1.3 + off) * 1.6 + amp * .45 * noise.noise(n * 3.1 + off))
import bmesh
def rock(r, loc, mat, parent, seed=0, rot=(0, 0, 0), sq=(1, 1, 1), sub=3):
    s_ = seed % 9; o = wiw._obj(wiw._mesh(('rock', s_, sub), lambda bm: _rock(bm, s_, sub), 0, True), mat, loc, rot, parent, 'rock')
    o.scale = (r * sq[0], r * sq[1], r * sq[2]); return o

# ---------------------------------------------------------------- the temple (generic domed rotunda)
class Temple:
    def __init__(self, parent, name='tp'):
        g = self.g = group((0, 0, 0), parent, name); self.warm = glow(AMBER, 30, name + 'w'); self.rim = glow(AMBER, 14, name + 'r')
        cyl(2.75, .12, (0, 0, .06), M['marble'], .02, g, verts=96); cyl(2.6, .12, (0, 0, .18), M['marble'], .02, g, verts=96)
        cyl(2.2, 2.3, (0, 0, 1.35), M['conc'], .02, g, verts=128)
        for z, r, h in ((.95, 2.27, .07), (1.75, 2.28, .08), (2.5, 2.34, .10), (2.42, 2.28, .06)): cyl(r, h, (0, 0, z), M['marble'], .015, g, verts=128)
        for k in range(48):
            a = k / 48 * math.tau; box((.07, .10, .07), (2.28 * math.cos(a), 2.28 * math.sin(a), 2.36), M['marble'], .01, g, rot=(0, 0, a + PI / 2))
        for k in range(20):                                                 # relieving arches and dark niches in the drum
            a = k / 20 * math.tau + .16
            for z in (1.35, 2.08):
                q = group((2.2 * math.cos(a), 2.2 * math.sin(a), z), g); q.rotation_euler = (0, 0, a - PI / 2 + PI)
                self._arch(q, .17, .03)
        z = 2.55
        for k in range(7):                                                  # stepped rings
            r = 2.16 - .085 * k; cyl(r, .085, (0, 0, z + .0425), M['conc'], .012, g, verts=128); z += .085
        R = 2.15; zc = z - math.sqrt(R * R - 1.6 ** 2); th0 = math.asin(1.6 / R); th1 = math.asin(.36 / R); self.top = zc + R * math.cos(th1)
        def dm(bm):
            rows = []
            for i in range(19):
                th = lerp(th0, th1, i / 18); rows.append([bm.verts.new((R * math.sin(th) * math.cos(a / 128 * math.tau), R * math.sin(th) * math.sin(a / 128 * math.tau), zc + R * math.cos(th))) for a in range(128)])
            for i in range(18):
                for j in range(128): bm.faces.new((rows[i][j], rows[i][(j + 1) % 128], rows[i + 1][(j + 1) % 128], rows[i + 1][j]))
        mesh(dm, M['lead'], g)
        for k in range(24):
            a0 = k / 24 * math.tau; pts = [V(R * 1.002 * math.sin(th) * math.cos(a0), R * 1.002 * math.sin(th) * math.sin(a0), zc + R * 1.002 * math.cos(th)) for th in [lerp(th0, th1, i / 6) for i in range(7)]]
            for a, b in zip(pts, pts[1:]): tube(a, b, .013, M['lead'], g, 6)
        torus(.38, .05, (0, 0, self.top), M['bronze'], g); cyl(.35, .02, (0, 0, self.top - .03), self.warm, 0, g)
        torus(2.2, .018, (0, 0, 2.585), self.rim, g, seg=128)
        # portico toward -Y
        box((3.1, 1.5, .24), (0, -2.75, .12), M['marble'], .02, g)
        for k in range(4): box((3.3 + .12 * k, .14, .24 - .06 * k), (0, -3.5 - .14 * k, (.24 - .06 * k) / 2), M['marble'], .012, g)
        box((2.5, .9, 2.35), (0, -2.1, 1.4), M['conc'], .02, g); box((.62, .06, 1.35), (0, -2.56, .92), M['bronze'], .02, g); box((.74, .05, 1.48), (0, -2.545, .96), M['marble'], .02, g)
        box((.015, .02, 1.3), (0, -2.60, .92), M['dark'], 0, g)
        for row, y in enumerate((-3.25, -2.8)):
            for k in range(8):
                if row == 1 and k not in (0, 2, 5, 7): continue
                x = -1.365 + k * .39; box((.23, .23, .05), (x, y, .265), M['marble'], .01, g); torus(.085, .022, (x, y, .30), M['marble'], g, seg=24)
                cone(.083, .070, 1.52, (x, y, 1.05), M['marble'], 0, g, verts=24); cone(.07, .12, .14, (x, y, 1.87), M['marble'], 0, g, verts=16); box((.25, .25, .04), (x, y, 1.955), M['marble'], .008, g)
        box((3.05, 1.35, .20), (0, -2.75, 2.07), M['marble'], .015, g); box((3.2, 1.45, .06), (0, -2.77, 2.20), M['marble'], .012, g)
        extrude([(-1.6, 0), (1.6, 0), (0, .68)], 1.3, M['marble'], (0, -2.70, 2.23), .012, g); extrude([(-1.32, .07), (1.32, .07), (0, .62)], .02, M['concD'], (0, -3.352, 2.23), 0, g)
        L = math.hypot(1.72, .74); an = math.atan2(.74, 1.72)
        for sx in (-1, 1): box((L, 1.55, .07), (sx * .85, -2.75, 2.63), M['tile'], .012, g, rot=(0, sx * an, 0))
        for x in (-1.0, 0, 1.0): lamp(g, (x, -2.95, .75), AMBER, 30, .1)
        for k in range(9): box((.06, .04, .03), (-1.365 + .195 + k * .39 - .195, -3.42, .255), self.warm, .005, g)
    def _arch(self, q, r, w):
        pts = [(r * math.cos(a), r * math.sin(a)) for a in [i / 10 * PI for i in range(11)]]; inn = [((r - w) * math.cos(a), (r - w) * math.sin(a)) for a in [PI - i / 10 * PI for i in range(11)]]
        extrude(pts + inn, .03, M['tile'], (0, 0, 0), 0, q); extrude([(-(r - w), -.02)] + [((r - w) * math.cos(a), (r - w) * math.sin(a)) for a in [i / 10 * PI for i in range(11)]][::-1] + [((r - w), -.02)], .012, M['concD'], (0, 0, 0), 0, q)

class Interior:
    """Inside of the rotunda: coffered dome, round opening, light beam."""
    def __init__(self, parent):
        g = self.g = group((0, 0, 0), parent, 'int'); R = 2.0; zc = 2.0; n = 28
        S = lambda th, a, r: V(r * math.sin(th) * math.cos(a), r * math.sin(th) * math.sin(a), zc + r * math.cos(th))
        edges = [PI / 2 - .03, 1.27, 1.03, .81, .61, .43]
        def b(bm):
            def quad(t0, t1, a0, a1, r): return [bm.verts.new(S(t0, a0, r)), bm.verts.new(S(t0, a1, r)), bm.verts.new(S(t1, a1, r)), bm.verts.new(S(t1, a0, r))]
            for i in range(5):
                t0, t1 = edges[i], edges[i + 1]
                for j in range(n):
                    a0, a1 = j / n * math.tau, (j + 1) / n * math.tau; da, dt = a1 - a0, t1 - t0
                    q = [quad(t0 + dt * f, t1 - dt * f, a0 + da * f, a1 - da * f, r) for f, r in ((0, R), (.12, R), (.14, R + .07), (.24, R + .07), (.26, R + .13))]
                    for x, y in zip(q, q[1:]):
                        for k in range(4): bm.faces.new((x[k], x[(k + 1) % 4], y[(k + 1) % 4], y[k]))
                    bm.faces.new(q[-1])
            ths = [lerp(.43, .212, i / 5) for i in range(6)]
            for t0, t1 in zip(ths, ths[1:]):
                for j in range(84): bm.faces.new(quad(t0, t1, j / 84 * math.tau, (j + 1) / 84 * math.tau, R))
        mesh(b, M['conc'], g, smooth=False)
        torus(.425, .035, (0, 0, zc + R * math.cos(.212)), M['bronze'], g)
        cyl(2.02, 2.0, (0, 0, 1.0), M['concD'], 0, g, verts=96, cap=False)
        self.rim = glow(AMBER, 22, 'irim')
        for z, r, h in ((2.0, 2.0, .05), (1.25, 1.99, .04)): torus(r, h, (0, 0, z), M['marble'], g, seg=96)
        torus(1.955, .012, (0, 0, 1.93), self.rim, g, seg=96)
        for k in range(16):
            a = k / 16 * math.tau; x, y = 1.9 * math.cos(a), 1.9 * math.sin(a); cyl(.065, 1.15, (x, y, .62), M['marble'], 0, g, verts=20); box((.18, .18, .06), (x, y, 1.2), M['marble'], .01, g, rot=(0, 0, a)); box((.18, .18, .06), (x, y, .03), M['marble'], .01, g, rot=(0, 0, a))
        sky = cyl(1.2, .02, (0, 0, 4.9), _glow((.62, .82, 1.0), 5.0, 'sky'), 0, g)
        self.beamM = bpy.data.materials.new('beam'); m = self.beamM; m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
        for x in list(N): N.remove(x)
        out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (.85, .9, 1, 1); e.inputs['Strength'].default_value = .9
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; iv = N.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], iv.inputs[1])
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = .38; L.new(iv.outputs[0], mu.inputs[0]); mx = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
        p0, p1 = V(0, 0, 3.96), V(.75, .9, .0); d = p1 - p0; be = cyl(.40, d.length, (p0 + p1) / 2, m, 0, g, verts=64, cap=False); be.rotation_mode = 'QUATERNION'; be.rotation_quaternion = d.to_track_quat('Z', 'Y'); be.visible_shadow = False; self.beam = be
        cyl(.42, .01, (.75, .9, .01), _glow((.85, .9, 1), 2.2, 'spot'), 0, g, verts=64).scale = (1.2, 1.3, 1)
        self.l = [lamp(g, (0, 0, 2.5), (.9, .93, 1), 34, .5), lamp(g, (-1.3, .6, .5), AMBER, 120, .3), lamp(g, (1.3, .6, .5), CYAN, 90, .3), lamp(g, (0, .2, 3.6), (.8, .9, 1), 14, .3)]
        self.dust = [(sphere(.008, (0, 0, 0), _glow((1, .95, .85), 2.5, 'dust') if i == 0 else None, g, 8), i) for i in range(1)]

# ---------------------------------------------------------------- cut concrete slab with aggregate and lime lumps
def scatter(w, h, n, rnd, rr, avoid, z0=0.0):
    """Poisson-ish placement of discs on a w x h face."""
    P = list(avoid); out = []
    for _ in range(9000):
        if len(out) >= n: break
        r = rnd.uniform(*rr) * (1 if len(out) > n * .25 else 1.35); x, z = rnd.uniform(-w / 2 + r * .8, w / 2 - r * .8), z0 + rnd.uniform(r * .8, h - r * .8)
        if all((x - a) ** 2 + (z - b) ** 2 > (r + c) ** 2 * 1.02 for a, b, c in P): P.append((x, z, r)); out.append((x, z, r))
    return out

shots = []
# ================================================================ 0: the dome — outside, then the coffered inside
s = Shot('s0'); shots.append(s)
with s:
    r0 = group(name='r0'); tp0 = Temple(r0, 'tp0'); in0 = Interior(r0); camera(s, 30, 5.6)
cut0 = loc_cut('cut0', 0)
s.labels = [dict(word=1, text='CONCRETE DOME', p=lambda: wpos(tp0.g, (.5, -1.2, 3.55)), dx=60, dy=-230, until=cut0),
            dict(word=4, text='NO STEEL REBAR', p=lambda: wpos(tp0.g, (-1.5, -1.65, 1.9)), dx=-60, dy=330, until=cut0),
            dict(word=10, text='OPEN TO THE SKY', p=lambda: wpos(in0.g, (.30, -.30, 3.96)), dx=60, dy=330, **{'from': cut0})]
def u0(t, d, s=s):
    a = t < cut0; vis(tp0.g, a); vis(in0.g, not a)
    if a:
        lights(1.5, 1.5); k = t / cut0; an = lerp(-.56, -.24, k); D = lerp(16.6, 14.6, ease(k)); s.cam.data.lens = 30
        look(s.cam, (D * math.sin(an), -D * math.cos(an), lerp(6.2, 4.8, ease(k))), (-.12, -1.2, 1.45))
    else:
        lights(.0, .0); k = (t - cut0) / (d - cut0); e = ease(k * .6 + .2); s.cam.data.lens = 17
        look(s.cam, (lerp(-.5, .15, k), lerp(-1.55, -1.25, k), lerp(.35, .85, k)), (lerp(-.1, .05, k), lerp(.45, .15, k), 2.9), focus=2.6)
s.update = u0

# ================================================================ 1: ash + lime + rock → mixed hot
s = Shot('s1'); shots.append(s)
with s:
    r1 = group(name='r1'); tr1 = group((0, 0, 0), r1, 'trough')
    for y in (-.85, .85):
        for k in range(3): box((3.0, .09, .24), (0, y * (1 + .03 * k), .30 + .25 * k), M['wood'], .02, tr1)
    for x in (-1.45, 1.45):
        for k in range(3): box((.09, 1.75, .24), (x, 0, .30 + .25 * k), M['wood'], .02, tr1)
        for y in (-.92, .92): box((.14, .14, .95), (x, y, .475), M['wood'], .02, tr1); 
    for x in (-.7, .7): box((.12, .05, .85), (x, -.93, .52), M['bronze'], .015, tr1); [sphere(.03, (x, -.965, .25 + .25 * k), M['bronze'], tr1, 10) for k in range(3)]
    box((2.9, 1.7, .08), (0, 0, .2), M['wood'], .02, tr1)
    # mix surface with glowing veins
    def mixmat():
        m = stone((.17, .12, .10), (.36, .28, .23), 3.5, .8, .75, 'mix'); nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
        mp = N.new('ShaderNodeMapping'); mp.name = 'mp'; L.new(tc.outputs['Object'], mp.inputs['Vector']); vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 3.2
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; L.new(mp.outputs[0], nz.inputs['Vector']); mxv = N.new('ShaderNodeMix'); mxv.data_type = 'RGBA'; mxv.inputs['Factor'].default_value = .35; L.new(mp.outputs[0], mxv.inputs['A']); L.new(nz.outputs['Color'], mxv.inputs['B']); L.new(mxv.outputs['Result'], vo.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = .13; mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0; L.new(vo.outputs['Distance'], mr.inputs['Value'])
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.name = 'heat'; mu.inputs[1].default_value = 0; L.new(mr.outputs['Result'], mu.inputs[0]); b.inputs['Emission Color'].default_value = (1, .17, .015, 1); L.new(mu.outputs[0], b.inputs['Emission Strength']); return m
    mixM = mixmat()
    def grid(nx, ny, w, h, f):
        def b(bm):
            vs = [[bm.verts.new((w * (i / nx - .5), h * (j / ny - .5), f(w * (i / nx - .5), h * (j / ny - .5)))) for j in range(ny + 1)] for i in range(nx + 1)]
            for i in range(nx):
                for j in range(ny): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        return b
    mix1 = mesh(grid(90, 54, 2.84, 1.66, lambda x, y: .10 * noise.noise(V(x * 2.2, y * 2.2, 3)) + .045 * noise.noise(V(x * 7, y * 7, 1)) + .16 * math.exp(-(x * x + y * y) * 1.6)), mixM, r1, (0, 0, .62))
    rnd = random.Random(5)
    chunks = [rock(rnd.uniform(.05, .11), (rnd.uniform(-1.25, 1.25), rnd.uniform(-.65, .65), .70 + .02 * rnd.random()), [M['rockA'], M['lime'], M['rockB'], M['lime'], M['rockC']][i % 5], r1, i, (rnd.random() * 6, rnd.random() * 6, 0)) for i in range(46)]
    class Bowl:
        def __init__(self, x, y, z, mat, fill, side, seed):
            self.g = group((x, y, z), r1, 'bowl'); self.side = side; self.p = V(x, y, z); rn = random.Random(seed); self.hist = []
            def b(bm):
                prof = [(.0, -.30), (.22, -.30), (.24, -.26), (.40, -.10), (.50, .10), (.53, .22), (.56, .24), (.53, .26), (.48, .22), (.44, .10), (.34, -.08), (.18, -.22), (0, -.23)]
                rows = [[bm.verts.new((max(r, .001) * math.cos(a / 48 * math.tau), max(r, .001) * math.sin(a / 48 * math.tau), z_)) for a in range(48)] for r, z_ in prof]
                for i in range(len(rows) - 1):
                    for j in range(48): bm.faces.new((rows[i][j], rows[i][(j + 1) % 48], rows[i + 1][(j + 1) % 48], rows[i + 1][j]))
            mesh(b, M['clay'], self.g); torus(.545, .014, (0, 0, .19), M['bronze'], self.g); torus(.43, .012, (0, 0, -.06), M['bronze'], self.g)
            if fill == 'ash':
                o = rock(.46, (0, 0, .13), mat, self.g, 2, sq=(1, 1, .42)); sz = (.016, .038); n = 150
            else:
                for i in range(34): a = rn.random() * 6.28; q = .36 * rn.random() ** .5; rock(rn.uniform(.09, .14), (q * math.cos(a), q * math.sin(a), .10 + .18 * (1 - q / .4) + .04 * rn.random()), mat, self.g, i, (rn.random() * 6, rn.random() * 6, 0))
                sz = (.05, .085); n = 42
            self.parts = [(rock(1, (0, 0, -50), mat, r1, i, sub=2 if fill == 'ash' else 3), rn.random(), rn.uniform(*sz), rn.uniform(-1, 1), rn.uniform(-1, 1)) for i in range(n)]
        def set(self, t, t0):
            e = eo(k01(t, t0 - .35, t0 + .1)); tilt = ease(k01(t, t0 - .05, t0 + .45)); bob = .03 * math.sin(t * 2 + self.p.x * 3)
            vis(self.g, e > .01); self.g.location = self.p + V(self.side * 1.6 * (1 - e), 0, .5 * (1 - e) + bob); self.g.rotation_euler = (0, -self.side * .95 * tilt, 0); self.g.scale = (.92,) * 3
            lip = self.g.location + V(-self.side * .50, 0, .10 + .02 - .28 * tilt)
            for o, ph, r, jx, jy in self.parts:
                life = 1.05; age = (t - t0 - .22 - ph * life)
                if age < 0: o.location = (0, 0, -50); continue
                age = age % life; h = lip.z - .75; tf = math.sqrt(h / 2.4); 
                if age > tf: o.location = (0, 0, -50); continue
                o.location = lip + V(-self.side * (.28 * age) + .07 * jx, .12 * jy, -2.4 * age * age); o.scale = (r,) * 3; o.rotation_euler = (age * 6 * jx, age * 5, jy)
    b1 = [Bowl(-1.02, .1, 2.35, M['ash'], 'ash', -1, 1), Bowl(1.02, .1, 2.75, M['lime'], 'r', 1, 2), Bowl(-.95, .15, 3.75, M['rockA'], 'r', -1, 3)]
    hoe = group((0, 0, 0), r1, 'hoe'); tube((0, 0, 0), (0, 0, 3.2), .04, M['wood'], hoe); box((.42, .05, .30), (0, 0, -.05), M['bronze'], .015, hoe); cyl(.06, .16, (0, 0, .12), M['bronze'], .01, hoe, verts=20)
    hl = lamp(r1, (0, -.2, 1.0), (1, .42, .12), 0, .4)
    steamM = [puff_mat((1, .84, .72), .16, 1.0, 'steam%d' % i) for i in range(6)]
    steam = [(sphere(1, (0, 0, -50), steamM[i % 6], r1, 24), rnd.random(), rnd.uniform(-1, 1), rnd.uniform(-.5, .5)) for i in range(42)]
    for o, *_ in steam: o.visible_shadow = False; o.visible_glossy = False
    emb = [(sphere(.013, (0, 0, -50), glow((1, .5, .12), 40, 'emb') if i == 0 else None, r1, 8), rnd.random(), rnd.uniform(-1, 1), rnd.uniform(-.6, .6)) for i in range(30)]
    for o, *_ in emb[1:]: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = emb[0][0].material_slots[0].material
    camera(s, 30, 4.5)
cut1 = loc_cut('cut1', 1)
tb = [W(1, 2) - .05, W(1, 4) - .05, W(1, 6) - .50]
s.labels = [dict(word=2, text='VOLCANIC ASH', p=lambda: wpos(b1[0].g, (-.1, -.5, 0)), dx=-40, dy=240, until=cut1), dict(word=4, text='LIME', p=lambda: wpos(b1[1].g, (.1, -.5, 0)), dx=60, dy=-230, until=cut1),
            dict(word=5, text='ROCK', p=lambda: wpos(b1[2].g, (.2, -.45, .05)), dx=270, dy=-10, until=cut1), dict(word=12, text='QUICKLIME + WATER = HEAT', p=lambda: V(.1, -.1, .85), dx=0, dy=-420, **{'from': cut1})]
def u1(t, d, s=s):
    a = t < cut1
    for b, x in zip(b1, tb):
        b.set(t, x) if a else [vis(b.g, False)] + [setattr(o, 'location', (0, 0, -50)) for o, *_ in b.parts]
    heat = 0 if a else ease(k01(t, cut1 + .5, W(1, 13) + .2)); N = mixM.node_tree.nodes; N['heat'].inputs[1].default_value = heat * (2.6 + .5 * math.sin(t * 7)); N['mp'].inputs['Location'].default_value = (.25 * t, .1 * t, 0)
    hl.data.energy = 42 * heat; vis(hoe, not a)
    th = t * 2.6; hoe.location = (.55 * math.cos(th), .30 * math.sin(th) + .1, .80); hoe.rotation_euler = (-.40 + .1 * math.sin(th), .35 + .12 * math.cos(th), .4)
    for i, (o, ph, x, y) in enumerate(steam):
        q = ((t * .38 + ph) % 1.0); o.location = (x * (.9 + .5 * q), y * .9, .75 + 2.1 * q) if not a else (0, 0, -50); r = .22 + .55 * q; o.scale = (r * (heat if heat > .02 else .001),) * 3
    for m in steamM: set_puff(m, .05)
    for o, ph, x, y in emb:
        q = (t * .7 + ph) % 1; o.location = (x * 1.1 + .1 * math.sin(q * 9 + ph * 6), y, .75 + 1.5 * q) if heat > .15 else (0, 0, -50); o.scale = (1 - q,) * 3
    lights(1.0, 1.3)
    if a: k = ease(t / cut1); look(s.cam, (lerp(1.6, .5, k), lerp(-8.4, -9.4, k), lerp(3.6, 3.2, k)), (0, 0, lerp(1.85, 2.0, k)))
    else: k = (t - cut1) / (d - cut1); lights(.7, .35); look(s.cam, (lerp(-2.0, -.6, k), lerp(-5.6, -4.9, k), lerp(3.2, 3.0, k)), (0, 0, lerp(.95, 1.05, k)))
s.update = u1

# ================================================================ 2: white lumps of lime in a cut block
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='r2'); bl2 = group((0, 0, 0), r2, 'bl2'); BW, BH = 2.5, 3.0; rnd = random.Random(12)
    def blk(bm):                                                            # rough broken block, flat cut front
        bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=23, use_grid_fill=True)
        for v in bm.verts:
            p = V(v.co.x * BW, v.co.y * 1.5, v.co.z * BH); f = clamp((v.co.y + .5) * 6, 0, 1); n_ = noise.noise(p * 1.4) * .22 + noise.noise(p * 4) * .07
            p.x += n_ * f * (1 if v.co.x > 0 else -1); p.z += n_ * f * (1 if v.co.z > 0 else -1) * .7; p.y += n_ * f * .8
            if f == 0: p.x += .06 * noise.noise(p * 3) * (abs(v.co.x) > .49); p.z += .06 * noise.noise(p * 3 + V(9, 0, 0)) * (abs(v.co.z) > .49)
            v.co = p
    mesh(blk, M['mort'], bl2, (0, .75, BH / 2 + .1))
    L2 = [(-.55, 2.35, .17), (.62, 1.95, .22), (-.15, 1.50, .26), (-.80, .95, .15), (.50, .75, .19), (.95, 2.65, .11), (-.95, 1.75, .10)]
    lim2 = []; limM2 = stone((.82, .81, .78), (1, .99, .95), 4, .35, .7, 'lime2', emis=.1)
    for x, z, r, in scatter(BW, BH, 62, rnd, (.06, .17), [(a, b, c + .03) for a, b, c in L2], .1):
        rock(r, (x, .02, z), M[rnd.choice(['rockA', 'rockB', 'rockC', 'rockA', 'ash'])], bl2, rnd.randrange(9), (rnd.random() * 6, 0, rnd.random() * 6), (1, .35, .9))
    for i, (x, z, r) in enumerate(L2):
        rock(r * 1.02, (x, .05, z), M['concD'], bl2, i, (0, i, 0), (1, .18, 1)); lim2.append((rock(r, (x, .0, z), limM2, bl2, i, (0, i, 0), (1, .75, 1)), V(x, 0, z), r))
    halo = glow(CYAN, 6, 'halo2'); rings2 = [torus(r * 1.28, .010, (x, -.11, z), halo, bl2, rot=(PI / 2, 0, 0)) for x, z, r in L2[:5]]
    for k in range(4): box((.9 - .1 * k, 1.4, .05), (0, .7, .05), M['dark'], .02, r2) if k == 0 else None
    l2 = lamp(r2, (-1.6, -2.6, 3.4), (1, .92, .82), 85, .4)
    camera(s, 30, 3.2)
s.labels = [dict(word=3, text='LIME LUMPS', p=lambda: wpos(lim2[1][0]), dx=40, dy=-330, until=W(2, 7)), dict(word=12, text='JUST A MISTAKE?', p=lambda: wpos(lim2[2][0]), dx=20, dy=330)]
def u2(t, d, s=s):
    lights(1.0, 1.4); k = ease(t / d); t7 = W(2, 7)
    for i, (o, p, r) in enumerate(lim2):
        pu = k01(t, W(2, 2) + i * .07, W(2, 2) + i * .07 + .35); e = ease(k01(t, t7 - .1 + i * .09, t7 + .9 + i * .09)) if i < 5 else 0
        o.location = p + V(-.05 * e, -(.75 + .12 * i) * e, .06 * math.sin(t * 2 + i) * e); o.rotation_euler = (1.0 * e * (t - t7) * .7, i + 1.2 * e * (t - t7) * .6, .5 * e); o.scale = (r * (1 + .12 * math.sin(pu * PI)), r * (.75 + .2 * e), r * (1 + .12 * math.sin(pu * PI)))
        if i < 5: rings2[i].scale = (max(pu * (1 - k01(e, 0, .35)), .001),) * 3
    set_emis(limM2, .03 + .10 * k01(t, W(2, 2), W(2, 4))); set_glow(halo, CYAN, 3 + 5 * math.sin(clamp(t * 1.0, 0, 9)) ** 2)
    bl2.rotation_euler = (0, 0, lerp(.30, .02, k)); look(s.cam, (lerp(1.5, .5, k), lerp(-8.6, -5.6, k), lerp(2.6, 1.95, k)), (0, 0, lerp(1.6, 1.52, k)), focus=lerp(8.4, 5.3, k))
s.update = u2

# ================================================================ cracked slab (scenes 3 and 4)
SW, SH, Z0 = 2.5, 3.3, .12
PATH = [(.10, SH), (.02, 3.05), (.16, 2.90), (.10, 2.78), (.10, 2.36), (-.10, 2.22), (-.02, 2.08), (-.22, 1.92), (-.22, 1.42), (-.05, 1.28), (.08, 1.16), (.02, 1.02), (.20, .88), (.20, .52), (.08, .40), (.14, .22), (.06, 0)]
CL = [(.10, 2.57, .24), (-.22, 1.67, .28), (.20, .70, .21)]                   # lumps the crack runs through
def px(z):
    for (x0, z0), (x1, z1) in zip(PATH, PATH[1:]):
        if z1 <= z <= z0: return lerp(x0, x1, (z0 - z) / (z0 - z1))
    return PATH[-1][0]
class Slab:
    def __init__(self, parent, name):
        g = self.g = group((0, 0, Z0), parent, name); self.L, self.R = group((0, 0, 0), g), group((0, 0, 0), g); rnd = random.Random(21); D = 1.0
        Pu = [(x, z) for x, z in PATH][::-1]                                   # bottom → top
        extrude([(-SW / 2, 0)] + Pu + [(-SW / 2, SH)], D, M['mort'], (0, D / 2, 0), .012, self.L); extrude([(SW / 2, SH)] + PATH + [(SW / 2, 0)], D, M['mort'], (0, D / 2, 0), .012, self.R)
        av = [(px(z), z, .07) for z in [i * .06 for i in range(56)]] + [(x, z, r + .03) for x, z, r in CL]; ex = [(-.85, 2.75, .13), (.85, 2.0, .17), (-.88, .65, .15), (.80, .35, .10)]
        for x, z, r in scatter(SW, SH, 66, rnd, (.055, .17), av + [(a, b, c + .02) for a, b, c in ex]):
            rock(r, (x, .02, z), M[rnd.choice(['rockA', 'rockB', 'rockC', 'rockA', 'ash'])], self.L if x < px(z) else self.R, rnd.randrange(9), (rnd.random() * 6, 0, rnd.random() * 6), (1, .35, .9))
        self.limM = stone((.82, .81, .78), (1, .99, .95), 4, .35, .7, name + 'lime', emis=.16)
        for i, (x, z, r) in enumerate(ex): rock(r, (x, 0, z), self.limM, self.L if x < px(z) else self.R, i + 4, (0, i, 0), (1, .5, 1))
        self.halves = []
        for i, (x, z, r) in enumerate(CL):
            for sd, gg in ((-1, self.L), (1, self.R)):
                def b(bm, sd=sd, i=i):
                    _rock(bm, i + 3, 4, .22); geo = bm.verts[:] + bm.edges[:] + bm.faces[:]
                    res = bmesh.ops.bisect_plane(bm, geom=geo, plane_co=(0, 0, 0), plane_no=(sd, 0, 0), clear_inner=True); ed = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]; bmesh.ops.edgeloop_fill(bm, edges=ed)
                o = mesh(b, self.limM, gg, (x, 0, z)); o.scale = (r, r * .55, r); self.halves.append((o, r, sd, V(x, 0, z)))
        box((SW * .5, .02, SH - .06), (0, .55, SH / 2), M['black'], 0, g); box((SW + .3, D + .3, Z0), (0, D / 2, -Z0 / 2), M['dark'], .03, g)
        self.NZ = 110
        def rib(nm, mat, y):
            me = bpy.data.meshes.new(nm); n = self.NZ + 1; me.from_pydata([(0, 0, 0)] * (2 * n), [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]); me.materials.append(mat); o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o); o.parent = g; o.location = (0, y, 0); return o
        self.watM = _glow((.01, .22, .85), .9, name + 'wat'); b_ = self.watM.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (.02, .12, .25, 1); b_.inputs['Roughness'].default_value = .45
        self.wat = rib(name + 'w', self.watM, .05)
        self.ang = 0.0
    def open(self, a):
        """a = half opening angle; the crack is a wedge, widest at the top."""
        self.ang = a; self.L.rotation_euler = (0, -a, 0); self.R.rotation_euler = (0, a, 0)
        self.L.location = (-.012 * min(1, a / .01), 0, 0); self.R.location = (.012 * min(1, a / .01), 0, 0)
    def half(self, z): return self.ang * z + .012 * min(1, self.ang / .01)
    def water(self, level):
        """level 0..1 = how far the water has run down the crack."""
        v = self.wat.data.vertices; zt = SH - .03; zb = lerp(zt, .03, level)
        for i in range(self.NZ + 1):
            z = lerp(zt, zb, i / self.NZ); x = px(z); h = self.half(z) + .01; v[2 * i].co = (x - h, 0, z); v[2 * i + 1].co = (x + h, 0, z)
        self.wat.data.update(); self.wat.hide_render = level < .01

# ================================================================ 3: crack runs through the lumps, water dissolves the lime
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='r3'); sl3 = Slab(r3, 'sl3'); rnd = random.Random(8)
    rainM = _glow((.25, .65, 1.0), 2.2, 'rain'); rain = [(tube((0, 0, -.11), (0, 0, .11), .009, rainM, r3, 6), rnd.random(), rnd.uniform(-1.5, 1.5), rnd.uniform(-.3, 1.0)) for _ in range(60)]
    ionM = _glow((1, .96, .88), 3.0, 'ion'); ion3 = [(sphere(1, (0, 0, -50), ionM, r3, 10), i % 3, rnd.random(), rnd.uniform(-1, 1), rnd.uniform(.012, .026)) for i in range(120)]
    pool3 = box((SW - .1, .9, .05), (0, .5, SH + Z0 + .01), sl3.watM, .02, r3)
    tip = lamp(r3, (0, -.6, 3), (.3, .65, 1), 0, .15); l3 = lamp(r3, (-1.6, -2.8, 3.2), (1, .92, .82), 90, .4)
    camera(s, 30, 4.0)
s.labels = [dict(word=3, text='CRACK', p=lambda: V(px(2.95) - .0, 0, 2.95 + Z0), dx=230, dy=-150, until=W(3, 11)), dict(word=9, text='LIME LUMP', p=lambda: V(CL[1][0] - .18, -.1, CL[1][1] + Z0), dx=-220, dy=170, until=W(3, 11)),
            dict(word=11, text='WATER', p=lambda: V(px(2.15), 0, 2.15 + Z0), dx=240, dy=-150), dict(word=15, text='DISSOLVED LIME', p=lambda: V(CL[1][0] + .1, -.05, CL[1][1] + Z0 - .05), dx=170, dy=270)]
def ions(lst, t, t0, slab, spread, n=1.0):
    for o, li, ph, j, r in lst:
        q = (t - t0 - ph * 1.1) / 1.6
        if q <= 0 or ph > n: o.location = (0, 0, -50); continue
        x, z, R = CL[li]; zz = clamp(z + (ph * 2 - 1) * R * .7 + (j * spread) * eo(q) - .05 * q, .08, SH - .05); h = slab.half(zz) * .8
        o.location = (px(zz) + h * math.sin(ph * 40 + q * 3), -.02 - .03 * abs(j), zz + Z0); o.scale = (r * min(1, q * 4),) * 3
def u3(t, d, s=s):
    lights(1.0, 1.35); op = eo(k01(t, W(3, 3) - .1, W(3, 8))); sl3.open(.034 * op * (1 + .15 * k01(t, W(3, 8), d)))
    lv_ = ease(k01(t, W(3, 11) - .1, W(3, 14) + .2)); sl3.water(lv_); pool3.hide_render = lv_ < .02; tip.location = (px(clamp(SH * (1 - lv_), 0, SH)), -.5, SH * (1 - lv_) + Z0); tip.data.energy = 14 * (lv_ > .01)
    ds = k01(t, W(3, 15) - .1, d)
    for o, r, sd, p in sl3.halves: q = 1 - .20 * ease(ds); o.scale = (r * q, r * .55 * q, r * q); o.location = p
    ions(ion3, t, W(3, 14), sl3, .55)
    set_emis(sl3.limM, .04 + .10 * k01(t, W(3, 8), W(3, 9)))
    for o, ph, x, y in rain:
        q = (t * 1.5 + ph) % 1; on = t > W(3, 11) - .5; o.location = (x, y, lerp(5.6, SH + Z0, q)) if on and abs(x) < SW / 2 else (0, 0, -50)
    k = ease(k01(t, 0, W(3, 11))); k2 = ease(k01(t, W(3, 11), d))
    look(s.cam, (lerp(lerp(-2.2, -.6, k), .7, k2), lerp(lerp(-9.4, -7.6, k), -4.6, k2), lerp(lerp(2.9, 2.4, k), 1.95, k2)), (lerp(0, -.12, k2), 0, lerp(lerp(1.75, 1.85, k), 1.80, k2)))
s.update = u3

# ================================================================ 4: crystals fill the crack → lab test
s = Shot('s4'); shots.append(s)
with s:
    r4 = group(name='r4'); sl4 = Slab(r4, 'sl4'); sl4.open(.039); sl4.water(1); rnd = random.Random(31)
    def cal(col, em, name):
        m = paint(col, .15, 0, 1, name); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = em; return m
    calM = [cal((.85, .70, .48), .12, 'cal0'), cal((.95, .48, .12), .30, 'cal1'), cal((.75, .82, .92), .12, 'cal2')]
    def pris(bm):                                                             # pointed hexagonal prism
        rows = [[bm.verts.new((r * math.cos(a / 6 * math.tau), r * math.sin(a / 6 * math.tau), z)) for a in range(6)] for r, z in ((1, 0), (1, 1.5))]; tp = bm.verts.new((0, 0, 2.2)); bm.faces.new(rows[0])
        for j in range(6): bm.faces.new((rows[0][j], rows[0][(j + 1) % 6], rows[1][(j + 1) % 6], rows[1][j])); bm.faces.new((rows[1][j], rows[1][(j + 1) % 6], tp))
    prisM = wiw._mesh('pris', pris, 0, False); crys = []
    for i in range(620):
        z = .04 + (SH - .08) * (i + rnd.random()) / 620; sd = 1 if i % 2 else -1; h = sl4.half(z); x = px(z) + sd * (h + .01)
        o = wiw._obj(prisM, calM[rnd.choice([0, 0, 1, 2])], (x, rnd.uniform(-.015, .12), z + Z0), (rnd.uniform(-.5, .5), -sd * (PI / 2 + rnd.uniform(-.6, .6)), rnd.uniform(-.35, .35)), r4, 'cr')
        ln = (2 * h + .02) * rnd.uniform(.55, .95) / 2.0; w = rnd.uniform(.016, .030); dm = min(.55, min(abs(z - c[1]) for c in CL)); crys.append((o, w, max(ln, .015), dm, rnd.random()))
    ion4 = [(sphere(1, (0, 0, -50), ionM, r4, 10), i % 3, rnd.random(), rnd.uniform(-1, 1), rnd.uniform(.010, .022)) for i in range(120)]
    l4 = lamp(r4, (-1.4, -2.6, 2.8), (1, .92, .82), 75, .4)
    # ---- lab rig
    lab = group((0, 0, 0), r4, 'lab'); watG = _glow((.01, .18, .75), .38, 'watG'); watG.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.03, .2, .5, 1); watG.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .1
    tubeG = glass((.85, .95, 1), .02, .30, 'tubeG'); tubeG.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.1
    box((3.0, 1.3, .14), (0, 0, .07), M['dark'], .03, lab); box((2.9, .25, .10), (0, .62, 3.1), M['steel'], .02, lab)
    for x in (-1.38, 0, 1.38): cyl(.05, 3.1, (x, .62, 1.6), M['steel'], .01, lab, verts=20)
    class Rig:
        def __init__(self, x, ok):
            g = self.g = group((x, 0, 0), lab, 'rig'); self.ok = ok; self.x = x
            cyl(.46, 1.15, (0, 0, 2.0), M['mort'], .02, g, verts=64)
            rn = random.Random(3 + ok)
            for i in range(42):
                a = -PI / 2 + rn.uniform(-1.5, 1.5); z = rn.uniform(1.5, 2.5)
                if abs(.46 * math.cos(a) - self.cx(z)) < .12: continue
                rock(rn.uniform(.03, .075), (.455 * math.cos(a), .455 * math.sin(a), z), M['lime'] if (ok and i % 4 == 0) else M[rn.choice(['rockA', 'rockB', 'rockC'])], g, i, (0, 0, a), (.35, 1, 1))
            for z in (2.62, 1.38):
                cyl(.56, .09, (0, 0, z), M['steel'], .015, g, verts=64); [cyl(.03, .14, (.51 * math.cos(a), .51 * math.sin(a), z), M['bronze'], .006, g, verts=6) for a in [k / 10 * math.tau for k in range(10)]]
            cyl(.44, 1.0, (0, 0, 3.15), tubeG, 0, g, verts=64, cap=False); torus(.44, .022, (0, 0, 3.66), M['steel'], g); self.col = cyl(.42, .82, (0, 0, 3.08), watG, .01, g, verts=64)
            cone(.12, .46, .26, (0, 0, 1.21), M['steel'], 0, g, verts=48); cyl(.07, .14, (0, 0, 1.03), M['bronze'], .01, g, verts=24)
            cyl(.36, .62, (0, 0, .46), tubeG, 0, g, verts=48, cap=False); torus(.36, .016, (0, 0, .77), M['steel'], g); self.fill = cyl(.34, .5, (0, 0, .40), watG, .005, g, verts=48)
            box((.5, .5, .04), (0, .30, 1.38), M['steel'], .01, g)
            zs = [1.43 + 1.14 * i / 22 for i in range(23)]; self.crM = _glow((.05, .45, 1), 2.2, 'crk%d' % ok); pts = []
            for z in zs: xx = self.cx(z); pts.append(V(xx, -math.sqrt(.46 ** 2 - xx * xx) - .002, z))
            for a, b in zip(pts, pts[1:]): tube(a, b, .020, self.crM, g, 8)
            self.drops = [sphere(1, (0, 0, -50), watG, g, 12) for _ in range(5)]; self.stream = cyl(.022, .55, (0, 0, .70), watG, 0, g, verts=12)
        def cx(self, z): return .10 * math.sin(z * 5.1 + self.ok * 2) + .05 * math.sin(z * 13 + 1) + .02 * math.sin(z * 31)
        def set(self, t, day):
            fl = 1.0 if not self.ok else 1 - ease(clamp(day / .9, 0, 1)); self.stream.scale = (max(fl, .001),) * 2 + (1,); vis(self.stream, fl > .25)
            for i, o in enumerate(self.drops):
                q = (t * 1.5 + i / 5) % 1; on = .03 < fl <= .25 or (fl > .25); o.location = (.0, 0, .96 - .6 * q * q) if on and fl > .03 else (0, 0, -50); r = .034 * max(fl, .5); o.scale = (r, r, r * 1.4)
            f = .16 + .42 * (day if not self.ok else .30 * (1 - (1 - day) ** 2)) * 1.0; self.fill.scale = (1, 1, f / .5); self.fill.location = (0, 0, .15 + f / 2)
            if self.ok: h = ease(clamp(day / .9, 0, 1)); _sg(self.crM, mix_col((.05, .45, 1), (1, .72, .34), h), lerp(2.2, 1.3, h))
    rigs = [Rig(-.68, 0), Rig(.68, 1)]
    camera(s, 30, 3.5)
cut4 = loc_cut('cut4', 4)
s.labels = [dict(word=3, text='NEW CRYSTALS', p=lambda: V(px(1.95), -.05, 1.95 + Z0), dx=200, dy=-230, until=cut4),
            dict(word=8, text='NO QUICKLIME', p=lambda: V(-.68, -.46, 1.9), dx=-135, dy=250, **{'from': cut4}), dict(word=9, text='WITH QUICKLIME', p=lambda: V(.68, -.46, 1.9), dx=70, dy=250, **{'from': cut4})]
def u4(t, d, s=s):
    a = t < cut4; vis(sl4.g, a); vis(lab, not a)
    if a:
        lights(1.0, 1.35); g0 = .25
        for o, w, ln, dm, rn in crys:
            e = eo(k01(t, g0 + dm * 1.6 + rn * .5, g0 + dm * 1.6 + rn * .5 + .8)); o.hide_render = e < .01; o.scale = (w * max(e, .01), w * max(e, .01), ln * max(e, .01))
        ions(ion4, t + 2.2, 0, sl4, .55, 1 - k01(t, .6, 2.2)); e = k01(t, 1.2, 2.6); _sg(sl4.watM, mix_col((.01, .22, .85), (.55, .28, .08), e), lerp(.9, .35, e)); set_emis(sl4.limM, .08)
        for o, r, sd, p in sl4.halves: o.scale = (r * .8, r * .44, r * .8); o.location = p
        k = ease(t / cut4); look(s.cam, (lerp(.7, -.5, k), lerp(-3.9, -4.9, k), lerp(1.9, 1.95, k)), (lerp(-.12, -.04, k), 0, lerp(1.80, 1.72, k)))
    else:
        for o, *_ in crys: o.hide_render = True
        for o, *_ in ion4: o.location = (0, 0, -50)
        lights(1.15, 1.5); day = k01(t, cut4 + .5, W(4, 15) + .1)
        for r_ in rigs: r_.set(t, day)
        k = ease((t - cut4) / (d - cut4)); look(s.cam, (lerp(-1.8, 1.0, k), lerp(-10.0, -9.2, k), lerp(2.9, 2.5, k)), (0, 0, 2.15))
s.update = u4

# ================================================================ 5: harbour pier → interlocking crystals → the dome still standing
s = Shot('s5'); shots.append(s)
with s:
    r5 = group(name='r5'); hb = group((0, 0, 0), r5, 'harbour'); SL = .55
    seaM, _b = wiw._principled('sea'); _b.inputs['Base Color'].default_value = (.004, .05, .11, 1); _b.inputs['Roughness'].default_value = .07; _b.inputs['Coat Weight'].default_value = .5; _b.inputs['Emission Color'].default_value = (.0, .12, .28, 1); _b.inputs['Emission Strength'].default_value = .10
    NX, NY, SXX, SYY = 120, 200, 22, 44
    sea = mesh(grid(NX, NY, SXX, SYY, lambda x, y: 0), seaM, hb, (2, 10, SL)); seaXY = [(v.co.x, v.co.y) for v in sea.data.vertices]
    def wave(x, y, t): return .07 * math.sin(x * 1.3 + t * 1.5 + .4 * math.sin(y * .7)) + .055 * math.sin(y * 1.9 - t * 1.7 + x * .6) + .03 * math.sin(x * 3.7 - y * 2.3 + t * 2.6) + .05 * noise.noise(V(x * 1.4 + t * .4, y * 1.4, t * .5)) + .02 * noise.noise(V(x * 5, y * 5 + t * .7, t))
    pier = group((0, 0, 0), hb, 'pier'); span = 2.6
    def archpoly():
        r = .78; pts = [(-span / 2, 0), (-r, 0), (-r, .75)] + [(-r * math.cos(i / 12 * PI), .75 + r * math.sin(i / 12 * PI)) for i in range(1, 12)] + [(r, .75), (r, 0), (span / 2, 0), (span / 2, 2.15), (-span / 2, 2.15)]
        return pts
    for k in range(7):                                                      # arched mole, running away from camera
        q = group((0, 0, 0), pier); q.location = (0, k * span, .0); q.rotation_euler = (0, 0, PI / 2)
        extrude(archpoly(), 1.5, M['conc'], (0, 0, 0), .03, q); box((span, 1.72, .14), (0, 0, 2.2), M['marble'], .02, q); box((.16, 1.74, .34), (-span / 2, 0, 1.94), M['conc'], .02, q)
        box((.9, 1.9, .9), (-span / 2, 0, .3), M['concD'], .06, q)
        for i in range(13):
            a = i / 12 * PI
            for sy in (-1, 1): box((.11, .05, .22), (-.89 * math.cos(a), sy * .76, .75 + .89 * math.sin(a)), M['tile'], .012, q, rot=(0, a - PI / 2, 0))
        for sy in (-1, 1): cyl(.07, .42, (-span / 2, sy * .62, 2.45), M['marble'], .02, q, verts=20); sphere(.085, (-span / 2, sy * .62, 2.68), M['bronze'], q, 14)
    lanM = glow((1, .38, .05), 14, 'lan'); lan = group((0, -1.0, 2.27), pier, 'lan'); cyl(.22, .12, (0, 0, .06), M['marble'], .02, lan, verts=32); cyl(.06, .7, (0, 0, .45), M['bronze'], .01, lan, verts=20); lan.scale = (.66,) * 3; cone(.07, .24, .2, (0, 0, .88), M['bronze'], 0, lan, verts=32)
    fls = [rock(.13 - .03 * i, (0, 0, 1.05 + .13 * i), lanM, lan, i, sq=(.8, .8, 1.4)) for i in range(3)]; lamp(lan, (-.3, -.3, 1.2), AMBER, 130, .15)
    foamM = puff_mat((.75, .9, 1), .42, .9, 'foam'); rnd = random.Random(77); foam = [(sphere(1, (0, 0, -50), foamM, hb, 14), rnd.random(), rnd.uniform(-1, 1), rnd.uniform(0, 1), rnd.uniform(.015, .055)) for _ in range(190)]
    for o, *_ in foam: o.visible_shadow = False
    # ---- pore with plate crystals
    po = group((0, 0, 0), r5, 'pore'); PC = V(0, 0, 1.9); PX, PZ = 1.0, 1.35
    def wall(bm):                                                             # concrete face with an organic hole that dips back into a cavity
        n = 96; rows = []
        prof = [(3.0, .0), (1.6, .0), (1.12, .0), (1.02, .05), (.98, .25), (.92, .55), (.6, .85), (.02, .95)]
        for r, y in prof: rows.append([bm.verts.new((r * PX * rr_ * math.cos(a), y, r * PZ * rr_ * math.sin(a))) for a, rr_ in [(j / n * math.tau, 1 + (.13 * noise.noise(V(math.cos(j / n * math.tau) * 1.4, math.sin(j / n * math.tau) * 1.4, 4)) + .05 * noise.noise(V(math.cos(j / n * math.tau) * 5, math.sin(j / n * math.tau) * 5, 2)))) for j in range(n)]])
        for i in range(len(rows) - 1):
            for j in range(n): bm.faces.new((rows[i][j], rows[i][(j + 1) % n], rows[i + 1][(j + 1) % n], rows[i + 1][j]))
    mesh(wall, M['mort'], po, PC); rnd = random.Random(40)
    for i in range(110):
        a = rnd.random() * math.tau; q = rnd.uniform(1.22, 2.3); r = rnd.uniform(.07, .22); rock(r, PC + V(q * PX * math.cos(a), .02, q * PZ * math.sin(a)), M[rnd.choice(['rockA', 'rockB', 'rockC', 'rockA', 'ash', 'lime'])], po, i, (rnd.random() * 6, 0, i), (1, .4, .9))
    def platy(col, em, nm):
        m = paint(col, .12, 0, 1, nm); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = em; return m
    plM = [platy((.06, .50, .85), .16, 'pl0'), platy((.50, .74, .88), .08, 'pl1'), platy((.95, .40, .07), .28, 'pl2'), platy((.16, .20, .85), .22, 'pl3')]
    def plate(bm):                                                            # thin elongated hexagonal plate growing along +Z from origin
        o_ = [(-.22, 0), (.22, 0), (.30, .35), (.28, .80), (0, 1.0), (-.28, .80), (-.30, .35)]; a = [bm.verts.new((x, -.028, z)) for x, z in o_]; b = [bm.verts.new((x, .028, z)) for x, z in o_]; bm.faces.new(a); bm.faces.new(b)
        for i in range(7): j = (i + 1) % 7; bm.faces.new((a[i], a[j], b[j], b[i]))
    plm = wiw._mesh('plate', plate, .008, False); plates = []
    for i in range(250):
        a = rnd.random() * math.tau; y = rnd.uniform(.04, .75); rr_ = .98 if y < .4 else .85; P = PC + V(rr_ * PX * math.cos(a), y, rr_ * PZ * math.sin(a)); C = PC + V(rnd.uniform(-.35, .35), rnd.uniform(-.1, .6), rnd.uniform(-.5, .5)); D_ = (C - P).normalized()
        o = wiw._obj(plm, plM[rnd.choice([0, 0, 1, 1, 2, 3])], P, (0, 0, 0), po, 'plate'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = D_.to_track_quat('Z', 'Y') @ Euler((0, 0, rnd.random() * 6.28)).to_quaternion(); plates.append((o, rnd.uniform(.45, 1.05), rnd.random()))
    lp5 = lamp(po, (-.8, -2.0, 3.0), (1, .96, .9), 55, .35); lp6 = lamp(po, (0, .45, 1.9), (.3, .7, 1), 14, .2)
    tp5 = Temple(r5, 'tp5'); camera(s, 30, 4.5)
cut5, cut5b = loc_cut('cut5', 5), loc_cut('cut5b', 5)
s.labels = [dict(word=1, text='ROMAN HARBOR', p=lambda: V(-.75, -.6, 1.95), dx=-60, dy=-330, until=cut5), dict(word=3, text='SEAWATER', p=lambda: V(-1.6, -2.2, SL + .1), dx=40, dy=180, until=cut5),
            dict(word=7, text='INTERLOCKING CRYSTALS', p=lambda: PC + V(.25, .1, .55), dx=40, dy=-380, until=cut5b, **{'from': cut5})]
def u5(t, d, s=s):
    ph = 0 if t < cut5 else 1 if t < cut5b else 2; vis(hb, ph == 0); vis(po, ph == 1); vis(tp5.g, ph == 2)
    if ph == 0:
        lights(1.6, 1.8, 1.0); tt = t + 3
        for v, (x, y) in zip(sea.data.vertices, seaXY): v.co.z = wave(x, y, tt)
        sea.data.update()
        for o, p0, j, y0, r in foam:
            q = (t * .55 + p0) % 1; o.location = (-.98 - .28 * abs(j) * q, -1.6 + y0 * 9, SL + .05 + (1.1 * q - 1.3 * q * q) * (.3 + .7 * abs(j))); o.scale = (r * (1 + 1.2 * q) * (1 - q ** 3),) * 3
        for i, o in enumerate(fls): o.rotation_euler = (0, 0, t * 5 + i); o.scale.z = (.13 - .03 * i) * (1.4 + .3 * math.sin(t * 13 + i))
        k = ease(t / cut5); look(s.cam, (lerp(-5.4, -4.3, k), lerp(-7.2, -6.2, k), lerp(1.9, 1.6, k)), (lerp(-.5, -.35, k), 1.0, 1.55))
    elif ph == 1:
        lights(.9, 1.2); tl = t - cut5; dd = cut5b - cut5
        for o, L_, r in plates: e = eo(k01(tl, r * .9, r * .9 + 1.0)); o.scale = (L_ * (.35 + .65 * e) * max(e, .01), L_ * max(min(e * 3, 1), .01), L_ * max(e, .01)); o.hide_render = e < .01
        k = ease(tl / dd); look(s.cam, (lerp(1.0, -.5, k), lerp(-3.6, -4.8, k), lerp(2.2, 1.95, k)), PC + V(0, .2, -.02))
    else:
        lights(1.5, 1.5); k = (t - cut5b) / (d - cut5b); an = lerp(.60, .22, k); D = lerp(13.2, 15.6, ease(k)); look(s.cam, (D * math.sin(an), -D * math.cos(an), lerp(2.6, 4.6, ease(k))), (.1, -1.1, 1.5))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
