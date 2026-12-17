# Parachute — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *
import wiw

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
    """Light rig multiplier; dz raises it so airborne objects stay lit."""
    for k, l in env['lights'].items():
        l.location = _L0[k][0] + V(0, 0, dz); l.data.energy = _L0[k][1] * (key if (k == 'key' and key is not None) else mul)

_glow, _sg = glow, set_glow
def glow(col=CYAN, strength=15.0, name=None): return _glow(col, 0.62 * strength ** .5, name)
def set_glow(m, col=None, strength=None): _sg(m, col, None if strength is None else 0.62 * max(strength, 0) ** .5)
def vis(g, on):
    for o in [g] + list(g.children_recursive): o.hide_render = not on
def k01(t, a, b): return clamp((t - a) / (b - a), 0, 1)
def ss(x): x = clamp(x, 0, 1); return x * x * (3 - 2 * x)
def place_tube(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (o.scale.x, o.scale.x, max(d.length, 1e-3))
def utube(r, mat, parent, v=6): return cyl(r, 1.0, (0, 0, -60), mat, 0, parent, verts=v)          # unit tube for place_tube
def limb(a, b, r1, r2, mat, parent):
    a, b = Vector(a), Vector(b); d = b - a
    o = cone(r1, r2, d.length, (a + b) / 2, mat, 0, parent, verts=28); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    sphere(r1 * 1.01, a, mat, parent, 24); sphere(r2 * 1.01, b, mat, parent, 24); return o
def ell(r, loc, mat, parent, seg=32): o = sphere(1.0, loc, mat, parent, seg); o.scale = r; return o

# ---------------------------------------------------------------- materials
def cloth(col, em, name, rough=.6):
    m = paint(col, rough, 0.0, 0.0, name); wiw.set_glow(m, col, em); return m
M = dict(
    steel=metal((.72, .74, .78), .22, 'steel'), chrome=metal((.9, .9, .92), .08, 'chrome'), dark=paint((.02, .02, .026), .35, .3, .7, 'dark'),
    suit=paint((.70, .035, .10), .55, 0, .15, 'suit'), suitB=paint((.035, .045, .07), .6, 0, .1, 'suitB'), suitW=paint((.75, .77, .82), .55, 0, .1, 'suitW'),
    helmet=paint((.85, .87, .90), .16, 0, 1, 'helmet'), visor=metal((.25, .65, 1.0), .05, 'visor'), pack=paint((.03, .05, .09), .45, .1, .4, 'pack'), packP=paint((.07, .11, .18), .5, .1, .3, 'packP'),
    strap=paint((.48, .53, .62), .6, 0, 0, 'strap'), line=cloth((.75, .80, .90), .25, 'line'), red=paint((.85, .05, .03), .3, 0, 1, 'red'),
    teal=cloth((.015, .36, .62), .42, 'teal'), white=cloth((.84, .87, .93), .30, 'whitec'), amb=cloth((1.0, .40, .05), .50, 'ambc'), seam=cloth((.55, .75, .95), .22, 'seam'),
    cloud=cloth((.80, .78, .95), .16, 'cloud', 1.0),
)

# ---------------------------------------------------------------- skydiver (generic); hips at origin, torso up +Z, chest toward +X, pack on the back (-X)
class Diver:
    def __init__(self, parent, pose='fall', name='dv', pack=True):
        self.g = g = group((0, 0, 0), parent, name); S, B, Wt = M['suit'], M['suitB'], M['suitW']
        box((.25, .35, .24), (0, 0, .05), B, .09, g); box((.27, .41, .50), (0, 0, .35), S, .11, g)
        box((.285, .15, .46), (0, 0, .36), Wt, .05, g); box((.28, .37, .05), (0, 0, .13), M['strap'], .015, g)
        for sy in (-1, 1):
            box((.32, .05, .44), (-.005, sy * .125, .38), M['strap'], .015, g); box((.03, .07, .06), (.15, sy * .125, .42), M['chrome'], .01, g); box((.03, .07, .05), (.15, sy * .125, .22), M['chrome'], .01, g)
        box((.03, .25, .045), (.152, 0, .37), M['strap'], .01, g); box((.035, .06, .06), (.16, 0, .37), M['chrome'], .01, g)
        cyl(.03, .10, (.17, -.15, .30), M['red'], .01, g, verts=20); cyl(.03, .10, (.17, .15, .30), M['chrome'], .01, g, verts=20)
        cyl(.075, .12, (0, 0, .64), B, .01, g, verts=24); hd = group((0, 0, .66), g, 'hd'); self.head = hd
        ell((.165, .145, .172), (.01, 0, .15), M['helmet'], hd, 48); ell((.125, .128, .080), (.065, 0, .165), M['visor'], hd, 40); ell((.10, .10, .07), (.085, 0, .05), M['helmet'], hd, 32)
        box((.30, .03, .02), (-.01, 0, .315), M['red'], .008, hd)
        for sy in (-1, 1): cyl(.035, .025, (.02, sy * .142, .15), M['steel'], .008, hd, rot=(PI / 2, 0, 0), verts=24); box((.02, .012, .05), (.13, sy * .05, .04), M['dark'], .004, hd)
        wr = cyl(.052, .035, (0, 0, 0), M['dark'], .008, g, verts=24); self.alt = glow(CYAN, 14, name + 'alt')
        for sy in (-1, 1):
            sh = (-.01, sy * .20, .53)
            if pose == 'fall': el, ha, kn, an, tip = (-.09, sy * .50, .58), (.0, sy * .56, .90), (.04, sy * .20, -.40), (-.28, sy * .25, -.72), (-.16, 0, -.10)
            else: el, ha, kn, an, tip = (.07, sy * .31, .78), (.03, sy * .17, 1.02), (.15, sy * .12, -.38), (.02, sy * .13, -.78), (.16, 0, -.03)
            hip = (.02, sy * .10, .03)
            limb(sh, el, .080, .058, S, g); limb(el, ha, .057, .042, Wt if 0 else S, g); ell((.055, .048, .055), ha, M['dark'], g, 20)
            q = Vector(el).lerp(Vector(ha), .30); o = cyl(.060, .05, q, Wt, .01, g, verts=24); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(ha) - Vector(el)).to_track_quat('Z', 'Y')
            if sy < 0:
                q = Vector(el).lerp(Vector(ha), .78); wr.location = q; wr.rotation_mode = 'QUATERNION'; wr.rotation_quaternion = (Vector(ha) - Vector(el)).to_track_quat('Z', 'Y')
                cyl(.04, .03, q + V(-.05, 0, 0), self.alt, .006, g, rot=(0, PI / 2, 0), verts=24)
            limb(hip, kn, .100, .072, B, g); limb(kn, an, .072, .052, S, g); c = Vector(hip).lerp(Vector(kn), .30); o = torus(.098, .016, c, M['strap'], g, seg=32, rseg=8); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(kn) - Vector(hip)).to_track_quat('Z', 'Y')
            ell((.085, .075, .085), Vector(kn) + V(.02, 0, 0), Wt, g, 24)
            f = limb(an, Vector(an) + Vector(tip) , .062, .048, M['dark'], g)
        # container (the parachute pack)
        self.pk = pk = group((-.23, 0, .34), g, 'pk'); self.flaps = []
        if pack:
            box((.17, .35, .60), (0, 0, 0), M['pack'], .06, pk); self.pip = glow(AMBER, 12, name + 'pip')
            for sy in (-1, 1): box((.012, .012, .50), (-.083, sy * .135, 0), self.pip, .004, pk); box((.05, .05, .56), (.03, sy * .17, 0), M['packP'], .02, pk)
            for z, h in ((.15, .24), (-.14, .26)): box((.05, .25, h), (-.075, 0, z), M['packP'], .022, pk)
            for z in (.27, .01, -.27): box((.012, .20, .018), (-.105, 0, z * .9), M['steel'], .004, pk)
            cyl(.028, .02, (-.105, 0, .14), M['chrome'], .006, pk, rot=(0, PI / 2, 0), verts=24)
    def at(self, x, y=0, z=0): return wpos(self.g, (x, y, z))
    def shoulders(self): return [self.at(-.10, sy * .15, .58) for sy in (-1, 1)]

# ---------------------------------------------------------------- parachute: gored canopy recomputed every frame (crown fills first); lines meet at origin, apex up +Z
class Canopy:
    def __init__(self, parent, R=2.3, L=3.5, H=None, n=24, vent=.075, name='cp', mats=None, hem=AMBER, lr=.006, keep=None, rows=18, sub=6):
        self.R, self.L, self.H, self.n, self.vent, self.rows, self.sub = R, L, H or .60 * R, n, vent, rows, sub; self.keep = keep or (lambda k: True)
        self.Ls = math.hypot(L, R); self.g = g = group((0, 0, 0), parent, name); mats = mats or [M['teal'], M['white']]; self.parts = []
        self.hemM = glow(hem, 5, name + 'hem'); self.ventM = glow(CYAN, 10, name + 'vent')
        self.gk = [k for k in range(n) if self.keep(k)]
        def add(quads, mat):                                            # quads: list of (a-grid, q-grid, offset) parameter patches
            co, fa = [], []
            for As, Qs, off in quads:
                b = len(co); na = len(As)
                for q in Qs: co += [(a, q, off) for a in As]
                for i in range(len(Qs) - 1):
                    for j in range(na - 1): fa.append((b + i * na + j, b + i * na + j + 1, b + (i + 1) * na + j + 1, b + (i + 1) * na + j))
            me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)] * len(co), [], fa); me.materials.append(None)
            for p in me.polygons: p.use_smooth = True
            self.parts.append((me, co, wiw._obj(me, mat, (0, 0, 0), (0, 0, 0), g, 'cloth')))
        da = math.tau / n; A = lambda k: [(k + j / sub) * da for j in range(sub + 1)]; Q = lambda a, b, m: [lerp(a, b, i / m) for i in range(m + 1)]
        for c, mt in enumerate(mats): add([(A(k), Q(vent, .95, rows), 0) for k in self.gk if k % len(mats) == c], mt)
        add([(A(k), Q(.95, 1.0, 2), 0) for k in self.gk], self.hemM); add([(A(k), Q(vent, vent + .018, 1), .008) for k in self.gk], self.ventM)
        sk = sorted(set(self.gk + [(k + 1) % n for k in self.gk])); self.sk = sk
        add([([k * da - w, k * da, k * da + w], Q(vent, 1.0, rows), .007) for k in sk for w in (.010,)], M['seam'])
        add([(A(k), Q(q, q + .012, 1), .006) for k in self.gk for q in (.36, .66)], M['seam'])
        self.lines = [utube(lr, M['line'], g) for _ in sk]; self.da = da; self.set_shape(1)
    def pt(self, a, q, e0, off=0.0, flut=0.0):
        R, L, H, n = self.R, self.L, self.H, self.n; e = ss(e0 * 1.7 - q * .7) if e0 < 1 else 1.0
        th = q * 1.65; b = abs(math.sin(a * n / 2)); r = R * math.sin(min(th, PI / 2)) * (1 + .075 * b * q) + off; z = L + H * math.cos(th) + .06 * H * b * q + .05 * H * b * max(0, q - .8) / .2 + off
        if e0 > 1: r *= 1 + (e0 - 1) * q; z -= (e0 - 1) * H * .5
        if flut: z += flut * q * q * math.sin(a * 3 + self.ph) ; r += flut * .6 * q * q * math.sin(a * 5 - self.ph * 1.3)
        if e < 1:
            f = .5 + .5 * math.cos(a * n / 2); r0 = R * (.045 + .05 * q * (1 - q) * 4 * .5) * (1 + .5 * f) + off; z0 = self.Ls + (1 - q) * 1.30 * R + .0 * b
            r, z = lerp(r0, r, e), lerp(z0, z, e)
        return (r * math.cos(a), r * math.sin(a), z)
    def set_shape(self, e0, flut=0.0, ph=0.0):
        self.ph = ph; self.e0 = e0
        for me, co, _ in self.parts:
            buf = [c for a, q, off in co for c in self.pt(a, q, e0, off, flut)]; me.vertices.foreach_set('co', buf); me.update()
        for o, k in zip(self.lines, self.sk): place_tube(o, (0, 0, 0), self.pt(k * self.da, 1.0, e0, 0, flut))
    def place(self, loc, d, s=1.0, sz=1.0):
        self.g.location = loc; self.g.rotation_mode = 'QUATERNION'; self.g.rotation_quaternion = V(0, 0, 1).rotation_difference(Vector(d).normalized()); self.g.scale = (s, s, s * sz)
    def at(self, a, q): return wpos(self.g, self.pt(a, q, self.e0))

class Rig:
    """Diver + canopy + risers kept together."""
    def __init__(self, parent, pose='hang', **kw):
        self.g = group((0, 0, 0), parent, 'rig'); self.d = Diver(self.g, pose, kw.get('name', 'r') + 'd'); self.c = Canopy(parent, **kw)
        self.ris = [utube(.016, M['strap'], parent, 10) for _ in range(2)]
    def set(self, P, rot, D, e0, s=1.0, sz=1.0, flut=0, ph=0):
        self.g.location = P; self.g.rotation_euler = rot; bpy.context.view_layer.update(); D = Vector(D).normalized()
        a, b = self.d.shoulders(); J = (a + b) / 2 + D * .55
        for o, x in zip(self.ris, (a, b)): place_tube(o, x, J)
        self.c.set_shape(e0, flut, ph); self.c.place(J, D, s, sz)

AC, AM = (.0, .42, 1.0), (1.0, .03, .22)
class Arrow:
    def __init__(self, parent, col, r=.055, name='ar'):
        self.g = group((0, 0, 0), parent, name); self.m = glow(col, 5, name); self.r = r
        self.s = cyl(r, 1, (0, 0, .5), self.m, 0, self.g, verts=24); self.h = cone(r * 2.8, 0, r * 5.5, (0, 0, 1), self.m, 0, self.g, verts=32); self.h.visible_shadow = self.s.visible_shadow = False
    def set(self, p, d, L, k=1.0):
        on = k > .02 and L > .02; vis(self.g, on)
        if not on: return
        self.g.location = p; self.g.rotation_mode = 'QUATERNION'; self.g.rotation_quaternion = Vector(d).normalized().to_track_quat('Z', 'Y'); self.g.scale = (k,) * 3
        hh = min(self.r * 5.5, L * .6); sh = max(L - hh, .01); self.s.scale = (1, 1, sh); self.s.location = (0, 0, sh / 2); self.h.scale = (1, 1, hh / (self.r * 5.5)); self.h.location = (0, 0, sh + hh / 2)
    def mid(self, k=.5): return wpos(self.g, (0, 0, self.s.scale.z * k))

class Flow:
    """Air particles: dashes that travel along path(q, rnd) for q 0..1."""
    def __init__(self, parent, n, path, seed=1, r=.009, cols=(CYAN, (.6, .78, 1), BLUE), st=7, name='fw'):
        rnd = random.Random(seed); self.path = path; ms = [glow(c, st, name + str(i)) for i, c in enumerate(cols)]
        self.p = [(utube(r, ms[i % len(ms)], parent), [rnd.random() for _ in range(5)]) for i in range(n)]
        for o, _ in self.p: o.visible_shadow = False
    def set(self, phase, ln, k=1.0):
        for o, u in self.p:
            q = (u[0] + phase * (.85 + .3 * u[4])) % 1.0; a, b = self.path(max(0, q - ln), u), self.path(q, u); f = k * min(1, q / .08, (1 - q) / .08)
            o.scale.x = max(f, .001); place_tube(o, a, b)
            if f < .02: o.location = (0, 0, -60)

def cloud(parent, loc, r, seed):
    rn = random.Random(seed); g = group(loc, parent, 'cl'); n = 44
    for i in range(n):
        x = rn.uniform(-1, 1); env_ = (1 - x * x) ** .5 * (.75 + .25 * math.sin(x * 7 + seed)); h = rn.random() ** .7 * env_; q = r * (.10 + .15 * env_) * rn.uniform(.7, 1.15) * (1.15 - .45 * h)
        o = sphere(1, (x * r, rn.uniform(-.32, .20) * r, h * r * .52), M['cloud'], g, 24); o.scale = (q * 1.12, q, q * .9); o.visible_shadow = False
    return g
class Clouds:
    def __init__(self, parent, spec): self.c = [(cloud(parent, (0, 0, 0), r, i + 3), V(x, y, z)) for i, (x, y, z, r) in enumerate(spec)]
    def set(self, up, lo, hi):
        for g, p in self.c: z = lo + (p.z - lo + up) % (hi - lo); g.location = (p.x, p.y, z); vis(g, True)

ZA = 16.0                                                                   # altitude of the free-fall scenes
def box_path(x, y, z):
    def p(q, u): return V(lerp(*x, u[1]), lerp(*y, u[2]), lerp(*z, q))
    return p
shots = []
# ================================================================ 0: free fall → the folded canopy in its pack
s = Shot('s0'); shots.append(s)
with s:
    a0 = group(name='a0'); dg0 = group((0, 0, ZA), a0, 'dg0'); dv0 = Diver(dg0, 'fall', 'dv0')
    f0 = Flow(a0, 60, box_path((-5, 5), (-3, 8), (ZA - 6, ZA + 7)), 3); cl0 = Clouds(a0, [(-6, 9, 4, 3.6), (7, 14, 8, 4.2), (-1, 20, 1, 5), (8, 12, 1, 2.6), (-10, 18, 11, 4.5)])
    # exploded pack on a pedestal
    b0 = group((0, 0, 0), None, 'b0'); GA, GC = glow(AMBER, 18, 'ped'), glow(CYAN, 14, 'ped2')
    cyl(1.35, .12, (0, 0, .06), M['dark'], .03, b0, verts=96); torus(1.35, .016, (0, 0, .12), GA, b0, seg=96); torus(1.12, .010, (0, 0, .125), GC, b0, seg=96)
    pk0 = group((0, 0, .12), b0, 'pk0'); box((1.15, 1.5, .34), (0, 0, .25), M['pack'], .10, pk0); box((.98, 1.32, .06), (0, 0, .415), M['dark'], .02, pk0)
    for sx in (-1, 1):
        box((.06, 1.5, .05), (sx * .55, 0, .41), GA, .02, pk0)
        for y in (-.5, 0, .5): box((.03, .10, .10), (sx * .585, y, .25), M['steel'], .01, pk0)
        box((.16, .9, .05), (sx * .30, -1.0, .10), M['strap'], .02, pk0, rot=(.12, 0, sx * .12)); box((.20, .08, .06), (sx * .33, -1.15, .12), M['chrome'], .015, pk0)
    box((1.0, .05, .05), (0, -.73, .41), GA, .02, pk0)
    fl0 = []
    for (x, y, rx, sx, sy) in ((-.56, 0, 0, .46, 1.2), (.56, 0, 0, .46, 1.2), (0, -.74, 1, .9, .44), (0, .74, 1, .9, .44)):
        h = group((x, y, .44), pk0, 'fl'); sg = 1 if (x + y) < 0 else -1
        box((sx, sy, .04), (sg * sx / 2 if not rx else 0, sg * sy / 2 if rx else 0, 0), M['packP'], .018, h); cyl(.035, .05, ((sg * sx * .85) if not rx else 0, (sg * sy * .85) if rx else 0, 0), M['chrome'], .008, h, verts=24); fl0.append((h, rx, sg))
    fold = []                                                             # accordion-folded canopy
    for k in range(13):
        o = box((.88 - .02 * (k % 3), 1.2 - .03 * (k % 2), .050), (0, 0, 0), [M['teal'], M['white']][k % 2], .024, pk0); fold.append(o)
    lin0 = [torus(.16 + .035 * (i % 4), .012, (0, 0, 0), M['line'], pk0, seg=48, rseg=6) for i in range(12)]
    pc0 = Canopy(b0, .42, .55, .28, 12, .10, 'pc0', [M['amb'], M['white']], lr=.005, rows=8, sub=4); br0 = utube(.014, M['amb'], b0, 8)
    camera(s, 30, 4.0)
for o in [b0]: pass
cut0 = loc_cut('cut0', 0)
s.labels = [dict(word=12, text='FOLDED CANOPY', p=lambda: wpos(fold[8], (.42, -.5, 0)), dx=150, dy=300, **{'from': cut0}), dict(word=13, text='PILOT CHUTE', p=lambda: pc0.at(2.7, .8), dx=-240, dy=110, **{'from': cut0})]
def u0(t, d, s=s):
    a = t < cut0; vis(a0, a); vis(b0, not a)
    if a:
        lights(1.15, 1.4, ZA - 1); k = t / cut0; f0.set(t * 1.5, .085); cl0.set(t * 2.6, ZA - 13, ZA + 5)
        dg0.location = V(0, 0, ZA + .05 * math.sin(t * 5)); dg0.rotation_euler = (.10 * math.sin(t * 2.1), PI / 2 + .06 * math.sin(t * 2.7) - .10, 0)
        an = lerp(.95, .45, ease(k)); D = lerp(6.6, 5.2, ease(k)); tg = V(.12, 0, ZA + .0); look(s.cam, tg + V(D * math.sin(an), -D * math.cos(an), lerp(2.6, 1.0, ease(k))), tg)
    else:
        lights(1.0, 1.3, 0); q = t - cut0; k = q / (d - cut0); op = eo(k01(q, .05, .7)); ex = ease(k01(q, .25, 1.5))
        for h, rx, sg in fl0: an = 2.35 * op; h.rotation_euler = (sg * an, 0, 0) if rx else (0, -sg * an, 0)
        for i, o in enumerate(fold): o.location = (.03 * math.sin(i * 2.2) * ex, .03 * math.cos(i * 1.7) * ex, .46 + .012 * i + (.045 + .075 * ex) * i * (.25 + .75 * ex) + .10 * ex + .012 * ex * math.sin(t * 3 + i * .5)); o.rotation_euler = (.03 * ex * math.sin(i * 1.3), .04 * ex * math.cos(i), .06 * ex * math.sin(i * 2.1))
        top = fold[-1].location.z
        for i, o in enumerate(lin0): o.location = (.05 * math.sin(i * 1.9), .05 * math.cos(i * 2.3) - .0, top + .08 + .022 * i + .30 * ex); o.rotation_euler = (.12 * math.sin(i * 2), .12 * math.cos(i * 3), 0)
        zc = top + .12 + .78 * ex + .03 * math.sin(t * 3); pc0.set_shape(max(.02, ex)); pc0.place((0, 0, zc), (.06 * math.sin(t * 2), 0, 1), 1.15 * max(ex, .05)); place_tube(br0, (0, 0, top + .12), (0, 0, zc)); vis(pc0.g, ex > .03)
        b0.rotation_euler = (0, 0, .45 + .28 * q); look(s.cam, (lerp(1.2, .6, k), lerp(-8.4, -7.9, k), lerp(4.0, 3.3, k)), (0, 0, lerp(1.45, 2.0, ease(k))))
s.update = u0

# ================================================================ 1: drag grows until it balances weight
def body_path(zc, hx=1.15, hy=.8):
    def p(q, u):
        x0, y0 = (u[1] - .5) * 3.6, (u[2] - .5) * 3.2; z = lerp(zc - 3.4, zc + 4.0, q); r = math.hypot(x0 / hx, y0 / hy) + .05; b = math.exp(-((z - zc + .1) / .85) ** 2); w = math.exp(-((z - zc - 1.0) / 1.3) ** 2)
        f = 1 + max(0, 1.25 - r) / r * max(b, .55 * w); return V(x0 * f, y0 * f, z)
    return p
s = Shot('s1'); shots.append(s)
with s:
    r1 = group(name='r1'); dg1 = group((0, 0, ZA), r1, 'dg1'); dv1 = Diver(dg1, 'fall', 'dv1'); f1 = Flow(r1, 110, body_path(ZA), 8, .010)
    cl1 = Clouds(r1, [(-7, 12, 3, 3.6), (7, 16, 9, 4.2), (1, 22, 1, 5), (-9, 20, 12, 4.5)]); up1, dn1 = Arrow(r1, AC, .075, 'up1'), Arrow(r1, AM, .075, 'dn1'); camera(s, 30, 4.5)
t9 = W(1, 9)
def v1(t): return lerp(.38, 1.0, ss(k01(t, .0, t9 + .35)))
s.labels = [dict(word=3, text='AIR PUSHES BACK', p=lambda: up1.mid(.8), dx=170, dy=-60, until=W(1, 6)), dict(word=8, text='DRAG', p=lambda: up1.mid(.75), dx=200, dy=-40), dict(word=10, text='WEIGHT', p=lambda: dn1.mid(.75), dx=200, dy=60)]
_ph1 = {}
def u1(t, d, s=s):
    lights(1.15, 1.4, ZA - 1); k = ease(t / d); n = max(1, int(t * 30)); ph = sum(v1(i * t / n) for i in range(n)) * t / n; v = v1(t)
    f1.set(ph * 1.25, .03 + .06 * v); cl1.set(ph * 3, ZA - 13, ZA + 5); C = V(0, 0, ZA + .04 * math.sin(t * 5)); dg1.location = C; dg1.rotation_euler = (.07 * math.sin(t * 2.1), PI / 2 + .05 * math.sin(t * 2.7), 0)
    WL = 1.10; up1.set(C + V(.30, 0, .42), (0, 0, 1), WL * v * v, eo(k01(t, W(1, 3) - .1, W(1, 3) + .3))); dn1.set(C + V(.30, 0, -.30), (0, 0, -1), WL, eo(k01(t, .15, .55)))
    pu = 1 + 1.3 * math.exp(-max(0, t - t9 - .35) * 2.2) * (t > t9 + .35); set_glow(up1.m, None, 5 * pu); set_glow(dn1.m, None, 5 * pu)
    an = lerp(-.42, .30, k); D = 7.2; look(s.cam, (D * math.sin(an) + .1, -D * math.cos(an), ZA + lerp(1.3, .5, k)), (.12, 0, ZA - .12))
s.update = u1

# ================================================================ 2: pilot chute out → canopy pulled from the pack
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='r2'); g2 = Rig(r2, 'fall', name='c2', R=2.3, L=3.2, hem=AMBER, lr=.007); pc2 = Canopy(r2, .46, .62, .30, 14, .10, 'pc2', [M['amb'], M['white']], lr=.006, rows=8, sub=4)
    br2 = utube(.014, M['amb'], r2, 8); f2 = Flow(r2, 70, box_path((-4, 4), (-2.5, 7), (ZA - 6, ZA + 12)), 13); cl2 = Clouds(r2, [(-7, 12, 3, 3.6), (7, 16, 9, 4.2), (1, 22, 1, 5), (-9, 20, 12, 4.5)]); camera(s, 30, 4.0)
cut2 = loc_cut('cut2', 2); tP = W(2, 2) + .05; BAG = []
s.labels = [dict(word=3, text='PILOT CHUTE', p=lambda: pc2.at(-.4, .9), dx=200, dy=150, until=cut2), dict(word=11, text='MAIN CANOPY', p=lambda: wpos(g2.c.g, (0, -.2, g2.c.Ls + 1.3)), dx=-230, dy=80, **{'from': cut2}), dict(word=12, text='SUSPENSION LINES', p=lambda: wpos(g2.c.g, (0, -.05, 1.6)), dx=240, dy=120, **{'from': cut2})]
def u2(t, d, s=s):
    lights(1.15, 1.4, ZA); f2.set(t * 1.2, .07); cl2.set(t * 2.6, ZA - 13, ZA + 5); a = t < cut2
    out = eo(k01(t, tP - .15, tP + .55)); op = eo(k01(t, tP + .1, tP + .6)); pay = ease(k01(t, cut2 - .05, d - .1)); up = ease(k01(t, cut2 + .35, d + .35))
    P = V(0, 0, ZA + .04 * math.sin(t * 5)); rot = (.06 * math.sin(t * 2.3), lerp(PI / 2, .42, up), 0); D = V(.05 * math.sin(t * 3), .03 * math.sin(t * 2.3), 1)
    g2.set(P, rot, D, .0, .9, max(pay, .01)); vis(g2.c.g, pay > .02); [setattr(o, 'hide_render', pay < .02) for o in g2.ris]
    src = wpos(g2.d.pk, (-.09, 0, .12)); D2 = V(.10 * math.sin(t * 6), .08 * math.sin(t * 4.6), 1).normalized()
    base = wpos(g2.c.g, (0, 0, g2.c.Ls + 1.30 * 2.3)) if pay > .02 else src
    J = base + D2 * lerp(1.02 * out, .60, pay); pc2.set_shape(max(op, .02), .03, t * 14); pc2.place(J, D2, 1.15 * max(op, .12)); vis(pc2.g, out > .02); place_tube(br2, base, J); br2.hide_render = out < .02
    if a: k = ease(t / cut2); look(s.cam, (lerp(2.6, 1.9, k), lerp(-5.8, -6.8, k), ZA + lerp(1.9, 2.2, k)), (.1, 0, ZA + lerp(.35, 1.05, k)))
    else: k = ease((t - cut2) / (d - cut2)); look(s.cam, (lerp(-3.4, -2.6, k), lerp(-9.5, -16.6, k), ZA + lerp(1.2, 3.2, k)), (0, 0, ZA + lerp(1.5, 4.5, k)))
s.update = u2

# ================================================================ 3: inflation → drag beats weight
def into_path(zc, R, zt):
    def p(q, u):
        a = u[1] * math.tau; r0 = R * 1.25 * u[2] ** .5; z = lerp(zc - 2.5, zc + zt, min(1, q * 1.15)); k = k01(z, zc + zt - 2.4, zc + zt); x = r0 * (1 + (.55 * ss(k) if r0 > R * .55 else .1 * k)); return V(x * math.cos(a), x * math.sin(a), z - (.9 * ss(k) if r0 > R * .55 else 0) + .0)
    return p
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='r3'); g3 = Rig(r3, 'hang', name='c3', R=2.3, L=3.2, lr=.007); f3 = Flow(r3, 100, into_path(ZA, 2.0, 5.3), 17, .011); fs3 = Flow(r3, 50, box_path((-6, 6), (-2.5, 8), (ZA - 6, ZA + 12)), 14)
    cl3 = Clouds(r3, [(-7, 14, 3, 3.6), (8, 18, 9, 4.2), (1, 24, 1, 5), (-10, 22, 14, 4.5)]); up3, dn3 = Arrow(r3, AC, .13, 'up3'), Arrow(r3, AM, .12, 'dn3'); camera(s, 30, 5.6)
cut3 = loc_cut('cut3', 3)
def sp3(t): return lerp(120, 32, eo(k01(t, cut3 - .6, T['scenes'][3]['end'] - T['scenes'][3]['start'])))
s.labels = [dict(word=3, text='HUGE AREA OF AIR', p=lambda: g3.c.at(-1.9, .75), dx=-120, dy=420, until=cut3), dict(word=9, text='DRAG', p=lambda: up3.mid(.6), dx=250, dy=-30, **{'from': cut3}), dict(word=11, text='WEIGHT', p=lambda: dn3.mid(.6), dx=230, dy=-20, **{'from': cut3})]
def u3(t, d, s=s):
    lights(1.15, 1.4, ZA + 1); a = t < cut3; v = sp3(t) / 120; P0 = W(3, 1); e = k01(t, P0 - .25, P0 + 1.5); e = e if e < 1 else 1 + .07 * math.sin(min((t - P0 - 1.5) * 4, PI)); sw = .05 * math.sin(t * 2)
    ph = t * 1.0 if a else cut3 + (t - cut3) * .55; f3.set(ph * .9, .035, k01(t, P0 + .3, P0 + .9)); fs3.set(ph * .9, .02 + .05 * v); cl3.set(ph * 2.2, ZA - 13, ZA + 5)
    g3.set(V(0, 0, ZA), (0, lerp(.42, -.05, ss(e)) + sw, .35 if a else PI / 2 * -1 + .5), V(sw, 0, 1), e, 1, 1, .05 * (1 - k01(e, 0, 1)) + .012, t * 11)
    if a:
        up3.set((0, 0, -50), (0, 0, 1), 0, 0); dn3.set((0, 0, -50), (0, 0, 1), 0, 0); k = ease(t / cut3); an = lerp(-.5, -.15, k); look(s.cam, (14.2 * math.sin(an), -lerp(13.2, 12.0, k) * math.cos(an), ZA + lerp(1.0, -2.6, k)), (0, 0, ZA + lerp(3.9, 2.95, k)), focus=13)
    else:
        q = t - cut3; k = ease(q / (d - cut3)); g = eo(k01(q, .0, .45)); C = wpos(g3.c.g, (0, 0, 4.75)); look(s.cam, (lerp(3.4, 1.2, k), lerp(-14.6, -15.6, k), ZA + lerp(3.2, 2.6, k)), (.0, 0, ZA + 2.75), focus=14.5)
        B = V(0, -2.0, ZA); up3.set(V(.82, -1.6, ZA + 1.35), (0, 0, 1), lerp(2.6, 2.1, k), g); dn3.set(V(.82, -1.6, ZA + 1.15), (0, 0, -1), .95, eo(k01(t, W(3, 11) - .35, W(3, 11) + .05)))
        set_glow(up3.m, None, 5 + 6 * math.exp(-q * 3))
s.update = u3

# ================================================================ 4: drag fades → balance at low speed
s = Shot('s4'); shots.append(s)
with s:
    r4 = group(name='r4'); g4 = Rig(r4, 'hang', name='c4', R=2.3, L=3.2, lr=.007); fs4 = Flow(r4, 60, box_path((-5, 5), (-3, 9), (3, 17)), 24)
    cl4 = Clouds(r4, [(-8, 16, 3, 3.4), (9, 20, 6, 4.0), (-2, 28, 9, 5)]); up4, dn4 = Arrow(r4, AC, .12, 'up4'), Arrow(r4, AM, .12, 'dn4'); camera(s, 30, 5.6)
def sp4(t): return lerp(32, 12, eo(k01(t, 0, W(4, 12))))
s.labels = [dict(word=1, text='DRAG', p=lambda: up4.mid(.7), dx=220, dy=-20), dict(word=8, text='WEIGHT', p=lambda: dn4.mid(.7), dx=220, dy=0)]
def u4(t, d, s=s):
    k = ease(t / d); Z = lerp(9.0, 7.6, k); lights(1.15, 1.4, Z); v = sp4(t) / 32; ph = .5 * (1 - math.exp(-t * .9)) + t * .10; sw = .07 * math.sin(t * 1.5 + .6)
    fs4.set(ph, .012 + .03 * v); cl4.set(ph * 2, 1, 14); g4.set(V(0, 0, Z), (0, sw, -1.0 + .12 * t), V(sw, 0, 1), 1.0, 1, 1, .012, t * 8)
    WL = 1.15; DL = WL * lerp(1.0, 2.0, (clamp(v, .375, 1) - .375) / .625); up4.set(V(.82, -1.6, Z + 1.35), (0, 0, 1), DL); dn4.set(V(.82, -1.6, Z + 1.15), (0, 0, -1), WL)
    tb = W(4, 8); pu = 1 + 1.6 * math.exp(-max(0, t - tb) * 2) * (t > tb); set_glow(up4.m, None, 5 * pu); set_glow(dn4.m, None, 5 * pu)
    look(s.cam, (lerp(-2.6, 1.6, k), -15.2, Z + lerp(4.4, 3.4, k)), (0, 0, Z + 2.75), focus=14.5)
s.update = u4

# ================================================================ 5: vent cutaway → touchdown
s = Shot('s5'); shots.append(s)
with s:
    a5 = group(name='a5'); N5 = 28; cp5 = Canopy(a5, 2.3, 3.2, 1.5, N5, .085, 'cp5', lr=.007, keep=lambda k: not (math.radians(228) < (k + .5) / N5 * math.tau < math.radians(318)))
    cp5.ventM.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*AMBER, 1)
    zT = ZA + 3.2 + 1.5
    def vp(q, u):                                                         # up inside the canopy, funnelled out through the vent
        a = u[1] * math.tau; r0 = .25 + 1.35 * u[2] ** .7; z = lerp(zT - 3.4, zT + 2.1, q); k = ss(k01(z, zT - 2.2, zT - .05)); o = max(0, z - zT); r = lerp(r0, .10 + .10 * u[3], k) + .28 * o * u[3] + .05 * o
        return V(r * math.cos(a + .5 * o), r * math.sin(a + .5 * o), z)
    f5 = Flow(a5, 120, vp, 31, .013, (CYAN, (.5, .85, 1), CYAN), 12); cl5 = Clouds(a5, [(-7, 14, 3, 3.6), (8, 18, 9, 4.2), (1, 24, 1, 5)])
    b5 = group(name='b5'); g5 = Rig(b5, 'hang', name='c5', R=2.3, L=3.2, lr=.007); tgM = [glow(AMBER, 14, 'tg0'), glow(CYAN, 12, 'tg1')]
    for i, r in enumerate((.5, 1.0, 1.5, 2.0)): torus(r, .022, (0, 0, .03), tgM[i % 2], b5, seg=96)
    cyl(2.15, .03, (0, 0, .012), M['dark'], .01, b5, verts=96); cyl(.16, .02, (0, 0, .035), tgM[0], 0, b5)
    for i in range(16): a = i / 16 * math.tau; cyl(.035, .10, (2.3 * math.cos(a), 2.3 * math.sin(a), .05), tgM[1], .01, b5, verts=16)
    fb5 = Flow(b5, 24, box_path((-4, 4), (-2, 7), (.5, 9)), 41, .008); camera(s, 30, 4.0)
cut5 = loc_cut('cut5', 5)
s.labels = [dict(word=1, text='VENT', p=lambda: cp5.at(math.radians(205), .09), dx=-220, dy=-120, until=cut5), dict(word=6, text='AIR ESCAPES', p=lambda: V(.1, 0, zT + 1.0), dx=240, dy=-110, until=cut5),
            dict(word=14, text='MORE AREA', p=lambda: g5.c.at(.75, .95), dx=60, dy=190, **{'from': cut5}), dict(word=16, text='LESS SPEED', p=lambda: g5.d.at(0, 0, .1), dx=250, dy=-160, **{'from': cut5})]
def u5(t, d, s=s):
    a = t < cut5; vis(a5, a); vis(b5, not a)
    if a:
        lights(1.15, 1.2, ZA + 2); k = ease(t / cut5); f5.set(t * .42, .035); cl5.set(t * .8, ZA - 13, ZA + 2); cp5.set_shape(1, .015, t * 6); cp5.place((0, 0, ZA), (0, 0, 1))
        set_glow(cp5.ventM, AMBER, 14 + 12 * math.sin(t * 5) ** 2); an = lerp(-.28, .22, k); D = lerp(10.6, 9.6, k); look(s.cam, (D * math.sin(an), -D * math.cos(an), zT + lerp(3.6, 2.2, k)), (0, 0, zT - .55), focus=D - .8)
    else:
        lights(1.1, 1.35, 2.5); q = t - cut5; D_ = d - cut5; Z = .90 + max(0, 1.75 * (1 - q / (D_ * .80))); td = k01(q, D_ * .80, D_ * .80 + .35); sw = .05 * math.sin(q * 1.6) * (1 - td); k = ease(q / D_)
        g5.set(V(0, 0, Z - .05 * math.sin(td * PI)), (0, sw, -1.15 + .1 * q), V(sw, 0, 1), 1.0, 1, 1, .012, t * 8); fb5.set(q * .10, .015); pu = 1 + 2.5 * math.exp(-max(0, q - D_ * .8) * 2.5) * (q > D_ * .8)
        set_glow(tgM[0], None, 12 * pu); set_glow(tgM[1], None, 10 * pu); an = lerp(-.35, .05, k); look(s.cam, (16.6 * math.sin(an), -16.6 * math.cos(an), lerp(2.4, 1.9, k)), (0, 0, lerp(4.6, 3.15, k)), focus=16)
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
