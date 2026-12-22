# Periscope — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *
import wiw
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'timing.json')))
CUTS = json.load(open(os.path.join(HERE, 'cuts.json')))
def W(i, w): return wt(T, i, w)
def DUR(i): return T['scenes'][i]['end'] - T['scenes'][i]['start']
def loc_cut(name, i): return CUTS[name] - T['scenes'][i]['start']
PI = math.pi
env = setup(fps=15, res=(540, 960), samples=int(os.environ.get('SAMPLES', 6)))
for _l in env['lights'].values(): _l.visible_camera = False
env['lights']['key'].visible_glossy = False
_L0 = {k: (l.location.copy(), l.data.energy) for k, l in env['lights'].items()}
def rig(mul=1.0, key=None, off=(0, 0, 0)):
    for k, l in env['lights'].items():
        l.location = _L0[k][0] + Vector(off); l.data.energy = _L0[k][1] * (key if (k == 'key' and key is not None) else mul)

def k01(t, a, b): return clamp((t - a) / (b - a), 0, 1)
def ss(x): x = clamp(x, 0, 1); return x * x * (3 - 2 * x)
def place_tube(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (1, 1, max(d.length, 1e-3))
def utube(r, mat, parent, v=12): o = cyl(r, 1.0, (0, 0, -60), mat, 0, parent, verts=v); o.visible_shadow = False; return o
def vis(g, on):
    g.hide_render = not on
    for o in g.children_recursive: o.hide_render = not on

M = dict(
    steel=metal((0.72, 0.74, 0.78), 0.22, 'steel'),
    chrome=metal((0.9, 0.9, 0.92), 0.08, 'chrome'),
    brass=metal((0.95, 0.68, 0.32), 0.22, 'brass'),
    dark=paint((0.02, 0.02, 0.026), 0.35, 0.4, 0.7, 'dark'),
    grey=paint((0.16, 0.17, 0.19), 0.4, 0.5, 0.6, 'grey'),
    white=paint((0.80, 0.82, 0.86), 0.25, 0.1, 0.9, 'white'),
    hullD=paint((0.05, 0.06, 0.075), 0.28, 0.55, 1.0, 'hullD'),
    deckD=paint((0.025, 0.03, 0.04), 0.4, 0.5, 0.8, 'deckD'),
    hullL=paint((0.42, 0.46, 0.52), 0.22, 0.5, 1.0, 'hullL'),
    deckL=paint((0.20, 0.23, 0.27), 0.35, 0.5, 0.8, 'deckL'),
    rubber=paint((0.02, 0.02, 0.02), 0.7, 0.0, 0.0, 'rubber'),
    tubeP=paint((0.10, 0.22, 0.30), 0.3, 0.6, 1.0, 'tubeP'),
    red=paint((0.55, 0.06, 0.04), 0.3, 0.2, 1.0, 'redP'),
    shipH=paint((0.10, 0.11, 0.13), 0.35, 0.4, 0.8, 'shipH'),
    shipW=paint((0.75, 0.77, 0.80), 0.3, 0.1, 0.8, 'shipW'),
    prism=glass((0.75, 0.95, 1.0), 0.02, name='prismG'),
    lensG=glass((0.85, 0.97, 1.0), 0.01, name='lensG'),
    win=glow(AMBER, 8, 'win'), cyanE=glow(CYAN, 12, 'cyanE'), wave=glow(CYAN, 2.5, 'waveL'),
)

# ---------------------------------------------------------------- generic submarine (no markings), axis +X = bow (from the sonar video)
class Sub:
    def __init__(self, loc, parent=None, scale=1.0, light=False, name='sub'):
        self.g = group(loc, parent, name); g = self.g; g.scale = (scale,) * 3
        hullM = M['hullL'] if light else M['hullD']; deckM = M['deckL'] if light else M['deckD']
        self.b = b = group((0, 0, 0), g, name + 'b')
        cyl(0.55, 5.0, (0, 0, 0), hullM, 0, b, rot=(0, PI / 2, 0), verts=72, cap=False)
        bow = sphere(1.0, (2.5, 0, 0), hullM, b, 72); bow.scale = (0.9, 0.55, 0.55)
        cone(0.55, 0.13, 2.6, (-3.8, 0, 0), hullM, 0, b, rot=(0, -PI / 2, 0), verts=72)
        box((4.6, 0.46, 0.12), (0.5, 0, 0.5), deckM, 0.05, b)                                # deck casing
        for k in range(22): box((0.012, 0.44, 0.02), (-1.6 + k * 0.2, 0, 0.565), M['dark'], 0.0, b)
        # sail (fin) with planes, window band and masts
        extrude([(-0.6, 0), (0.6, 0), (0.42, 0.98), (-0.52, 0.98)], 0.3, hullM, loc=(1.2, 0, 0.5), bevel=0.06, parent=b)
        box((0.96, 0.31, 0.05), (1.15, 0, 1.48), deckM, 0.02, b)
        self.winM = glow(AMBER, 10, name + 'win')
        for sy in (-1, 1): box((0.5, 0.02, 0.04), (1.22, sy * 0.155, 1.32), self.winM, 0.005, b)
        box((0.34, 1.45, 0.045), (1.38, 0, 1.06), hullM, 0.018, b)
        for sy in (-1, 1): box((0.06, 0.06, 0.05), (1.38, sy * 0.72, 1.06), self.winM, 0.01, b)
        cyl(0.035, 0.55, (0.95, 0, 1.75), M['chrome'], 0.01, b, verts=16)
        cyl(0.05, 0.38, (1.25, 0, 1.66), M['steel'], 0.01, b, verts=16)
        sphere(0.05, (0.95, 0, 2.04), glow(MAG, 25, name + 'mast'), b, 12)
        # pressure-hull seams, hatches, flood holes
        for x in (-2.2, -1.1, 0.0, 2.1): torus(0.553, 0.007, (x, 0, 0), M['dark'], b, rot=(0, PI / 2, 0), seg=72, rseg=6)
        for x in (-1.5, -0.4, 2.3):
            cyl(0.13, 0.03, (x, 0, 0.575), M['steel'], 0.01, b, verts=24); torus(0.13, 0.012, (x, 0, 0.59), M['chrome'], b, seg=24, rseg=6)
        for sy in (-1, 1):
            for k in range(16): box((0.13, 0.03, 0.045), (-2.2 + k * 0.28, sy * 0.545, -0.16), M['dark'], 0.008, b)
        self.beltM = glow(AMBER, 14, name + 'belt')
        torus(0.556, 0.013, (-2.5, 0, 0), self.beltM, b, rot=(0, PI / 2, 0), seg=72, rseg=8)
        # bow sonar array (rings of cyan transducer dots)
        self.bowM = glow(CYAN, 8, name + 'bow')
        for dx, n in ((0.32, 16), (0.55, 14)):
            rr = 0.55 * math.sqrt(max(0, 1 - (dx / 0.9) ** 2)) + 0.012
            for k in range(n):
                a = k / n * math.tau; sphere(0.026, (2.5 + dx, rr * math.cos(a), rr * math.sin(a)), self.bowM, b, 8)
        # cruciform stern planes with glowing tips
        self.finM = glow(CYAN if light else AMBER, 12, name + 'fin')
        fin = [(-0.45, 0.18), (0.25, 0.18), (0.0, 0.95), (-0.5, 0.95)]
        tip = [(-0.5, 0.89), (0.0, 0.89), (0.0, 0.96), (-0.5, 0.96)]
        for r_ in ((0, 0, 0), (PI, 0, 0), (PI / 2, 0, 0), (-PI / 2, 0, 0)):
            extrude(fin, 0.06, hullM, loc=(-4.3, 0, 0), bevel=0.015, parent=b, rot=r_)
            extrude(tip, 0.075, self.finM, loc=(-4.3, 0, 0), bevel=0.0, parent=b, rot=r_)
        # propeller (7 skewed blades) on a shaft
        cyl(0.06, 0.3, (-5.05, 0, 0), M['steel'], 0.01, b, rot=(0, PI / 2, 0), verts=16)
        self.prop = group((-5.25, 0, 0), b, name + 'prop')
        cone(0.12, 0.03, 0.3, (-0.08, 0, 0), M['brass'], 0, self.prop, rot=(0, -PI / 2, 0), verts=24)
        for k in range(7):
            bg = group((0, 0, 0), self.prop, 'bl'); bg.rotation_euler.x = k / 7 * math.tau
            box((0.035, 0.2, 0.46), (0, 0.02, 0.3), M['brass'], 0.012, bg, rot=(0, 0, 0.6))
        self.propRing = glow(CYAN, 0, name + 'pr')
        torus(0.56, 0.01, (-5.25, 0, 0), self.propRing, b, rot=(0, PI / 2, 0), seg=64, rseg=6)
    def update(self, t, prop=4.0):
        self.prop.rotation_euler.x = prop * t
    def bow(self): return wpos(self.b, (3.35, 0, 0))
    def stern(self): return wpos(self.b, (-5.25, 0, 0))
    def at(self, x, y=0, z=0): return wpos(self.b, (x, y, z))

# ---------------------------------------------------------------- helpers for this video
SURF = 3.6
def _sea_mat():
    m, b = wiw._principled('sea')
    b.inputs['Base Color'].default_value = (.08, .45, .75, 1); b.inputs['Roughness'].default_value = .15; b.inputs['Metallic'].default_value = .2
    b.inputs['Alpha'].default_value = .3; b.inputs['Emission Color'].default_value = (*CYAN, 1); b.inputs['Emission Strength'].default_value = .15
    return m
M['sea'] = _sea_mat(); set_glow(M['wave'], None, 1.3)
M['ray'] = glow(AMBER, 22, 'ray'); M['dashR'] = glow((1.0, .85, .55), 40, 'dashR'); M['thin'] = glow(CYAN, 9, 'thinC')

class Ray:
    """Glowing light beam along a polyline; set(s, t) reveals the first s units, with bright pulses running along it."""
    def __init__(self, pts, parent, r=.045, mat=None, nd=8, dl=.35, speed=3.0, dmat=None):
        self.p = [Vector(q) for q in pts]; self.seg = []; L = 0
        for a, b in zip(self.p, self.p[1:]): self.seg.append((L, a, b)); L += (b - a).length
        self.L = L; self.r = r
        self.o = [utube(r, mat or M['ray'], parent, 16) for _ in self.seg]
        self.d = [utube(r * 1.5, dmat or M['dashR'], parent, 12) for _ in range(nd)]; self.dl = dl; self.v = speed
    def at(self, s):
        s = clamp(s, 0, self.L)
        for L0, a, b in self.seg:
            l = (b - a).length
            if s <= L0 + l + 1e-6: return a.lerp(b, (s - L0) / max(l, 1e-6))
        return self.p[-1]
    def set(self, s, t=0.0, on=True):
        for o, (L0, a, b) in zip(self.o, self.seg):
            l = (b - a).length; u = clamp((s - L0) / l, 0, 1)
            o.hide_render = (not on) or u <= .002
            if not o.hide_render: place_tube(o, a, a.lerp(b, u))
        n = len(self.d)
        for i, o in enumerate(self.d):
            q = (i / n * self.L + self.v * t) % self.L
            o.hide_render = (not on) or q > s or q < self.dl
            if not o.hide_render: place_tube(o, self.at(q - self.dl), self.at(q))

def sea(parent=None, n=9):
    g = group((0, 0, 0), parent, 'sea')
    o = plane((90, 90), (0, 0, SURF), M['sea'], g); o.visible_shadow = False
    for i in range(n):
        w = box((70, .03, .03), (0, -10 + i * 2.6, SURF + .005), M['wave'], 0, g); w.visible_shadow = False
    return g

def ship(loc, parent=None, sc=1.0, seed=2):
    g = group(loc, parent, 'ship'); g.scale = (sc,) * 3; rn = random.Random(seed)
    extrude([(-2.4, -.35), (2.1, -.35), (2.9, .45), (-2.55, .45)], 1.0, M['shipH'], (0, 0, 0), .04, g)
    box((5.2, 1.02, .1), (.2, 0, -.18), M['red'], .02, g)
    box((5.3, 1.04, .06), (.2, 0, .45), M['shipW'], .02, g)
    box((1.0, .86, .62), (-1.55, 0, .8), M['shipW'], .04, g); box((.8, .76, .42), (-1.55, 0, 1.3), M['shipW'], .04, g)
    for sy in (-1, 1): box((.78, .02, .08), (-1.55, sy * .39, 1.35), M['win'], .005, g); box((.9, .02, .07), (-1.55, sy * .44, .9), M['win'], .005, g)
    box((.02, .7, .09), (-1.14, 0, 1.36), M['win'], .005, g)
    cyl(.16, .55, (-2.0, 0, 1.3), M['grey'], .02, g, verts=24); cyl(.17, .06, (-2.0, 0, 1.6), M['dark'], .01, g, verts=24)
    tube((-1.5, 0, 1.5), (-1.5, 0, 2.3), .025, M['steel'], g, 8); sphere(.05, (-1.5, 0, 2.32), glow(RED, 30, 'shipL'), g, 12)
    cols = [paint(c, .35, .2, .8, 'cont%d' % i) for i, c in enumerate(((.55, .12, .06), (.08, .25, .5), (.6, .4, .08), (.15, .35, .25)))]
    for i in range(5):
        for j in range(2):
            for k in range(rn.choice((1, 2))): box((.6, .4, .3), (-.6 + i * .62, -.21 + j * .42, .63 + k * .31), rn.choice(cols), .02, g)
    tube((2.0, 0, .5), (2.0, 0, 1.4), .02, M['steel'], g, 8)
    return g

def make_sub(loc=(0, 0, 1.4), parent=None):
    S = Sub(loc, parent, .6, light=True, name='sub')
    P = group((1.05, 0, 1.05), S.b, 'peri')
    S.col = cyl(.055, 1.0, (0, 0, -60), M['steel'], 0, S.b, verts=24)
    for z in (-.25, -.95): torus(.058, .008, (0, 0, z), M['brass'], P, seg=24, rseg=5)
    cyl(.08, .36, (0, 0, .22), M['tubeP'], .02, P, verts=32)
    cone(.08, .045, .14, (0, 0, .47), M['tubeP'], 0, P, verts=32)
    box((.03, .1, .13), (-.073, 0, .29), M['cyanE'], .005, P)
    torus(.082, .012, (0, 0, .06), M['brass'], P, seg=32, rseg=6); torus(.082, .01, (0, 0, .4), M['brass'], P, seg=32, rseg=6)
    S.P = P; return S

def peri_z(S, z): S.P.location.z = z; place_tube(S.col, (1.05, 0, .8), (1.05, 0, z + .05))
def head_w(S, z=.3): return wpos(S.P, (0, 0, z))

def splash(parent, n=3):
    out = []
    for i in range(n):
        m = glow(CYAN, 0, 'spl%d' % i); o = torus(1.0, .012, (0, 0, -50), m, parent, seg=64, rseg=6); o.visible_shadow = False; out.append((o, m))
    return out
def set_splash(sp, c, t):
    for i, (o, m) in enumerate(sp):
        q = t - i * .35
        if q <= 0 or q > 1.6: o.location = (0, 0, -50); continue
        r = .1 + q * .55; o.location = (c.x, c.y, SURF + .01); o.scale = (r, r, 1); set_glow(m, None, 10 * (1 - q / 1.6))

def tube_frame(parent, z0, z1, R=.78, step=1.0, rails=True, shell=True):
    """Cut-away periscope tube: back half shell, rings and rails, open toward the camera (-Y)."""
    if shell:
        pts = [(R * math.cos(a), R * math.sin(a)) for a in [PI * i / 24 for i in range(25)]] + \
              [((R - .06) * math.cos(a), (R - .06) * math.sin(a)) for a in [PI - PI * i / 24 for i in range(25)]]
        extrude(pts, z1 - z0, M['tubeP'], (0, 0, (z0 + z1) / 2), 0, parent, plane='XY')
    z = z0
    while z <= z1 + 1e-6:
        torus(R, .035, (0, 0, z), M['steel'], parent, seg=64, rseg=8); z += step
    if rails:
        for a in (PI * .15, PI * .85):
            cyl(.03, z1 - z0, (R * math.cos(-a), R * math.sin(-a), (z0 + z1) / 2), M['brass'], .01, parent, verts=12)

def prism(parent, loc, a, kind=1, depth=.8):
    """Right-angle glass prism; kind 1 = top (in from -X, out down), kind 2 = bottom (in from top, out +X)."""
    pts = [(-a, a), (-a, -a), (a, -a)] if kind == 1 else [(a, -a), (a, a), (-a, a)]
    g = group(loc, parent, 'prism'); extrude(pts, depth, M['prism'], (0, 0, 0), .02, g)
    for sy in (-1, 1):
        tube((-a, sy * depth / 2, a), (a, sy * depth / 2, -a), .012, M['cyanE'], g, 8)
        for (u0, v0), (u1, v1) in zip(pts, pts[1:] + pts[:1]): tube((u0, sy * depth / 2, v0), (u1, sy * depth / 2, v1), .008, M['chrome'], g, 6)
    for sy in (-1, 1): extrude([(p[0] * 1.15, p[1] * 1.15) for p in pts], .04, M['brass'], (0, sy * (depth / 2 + .03), 0), .01, g)
    return g

shots = []
# ================================================================ 0: hook — a submarine hides under the waves, a ship passes above
s = Shot('s0'); shots.append(s)
with s:
    S0 = make_sub(); sea(); SH0 = ship((-9, 6, SURF), None, .9)
    camera(s, 22, 3.2)
s.labels = [dict(word=3, text='SUBMARINE', p=lambda: S0.at(0, 0, .6), dx=80, dy=280),
            dict(word=8, text='SHIP ON THE SURFACE', p=lambda: wpos(SH0, (0, 0, 1.5)), dx=60, dy=-260, **{'from': W(0, 8) - .1})]
def u0(t, d, s=s):
    rig(.9, 1.0); S0.update(t); peri_z(S0, 1.05)
    k = ease(t / d); look(s.cam, lv(V(5.5, -6.8, 1.0), V(3.8, -8.4, 2.2), k), lv(V(0, 0, 1.8), V(-2.6, 2.0, 2.9), k))
s.update = u0

# ================================================================ 1: the periscope rises through the surface ; cut-away head: prism at 45° bends light down
s = Shot('s1'); shots.append(s)
with s:
    A1 = group((0, 0, 0), None, 'a1'); S1 = make_sub(parent=A1); sea(A1); SH1 = ship((-9, 6, SURF), A1, .9); SP1 = splash(A1)
    H1 = group((0, 0, 0), None, 'h1')
    for z in (1.0, .45, -.6, -1.6, -2.6): torus(.9, .045, (0, 0, z), M['steel'], H1, seg=72, rseg=8)
    for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4): cyl(.05, 4.2, (.9 * math.cos(a), .9 * math.sin(a), -1.0), M['brass'], .01, H1, verts=12)
    pts = [(.9 * math.cos(a), .9 * math.sin(a)) for a in [PI * i / 24 for i in range(25)]] + [(.84 * math.cos(a), .84 * math.sin(a)) for a in [PI - PI * i / 24 for i in range(25)]]
    extrude(pts, 4.0, M['tubeP'], (0, 0, -1.0), 0, H1, plane='XY')
    cone(.92, .55, .55, (0, 0, 1.3), M['tubeP'], 0, H1, verts=64); cyl(.55, .16, (0, 0, 1.64), M['dark'], .03, H1, verts=48)
    torus(.56, .03, (0, 0, 1.72), glow(AMBER, 10, 'capR'), H1, seg=48, rseg=6)
    for (y, z, w, h) in ((0, .72, .8, .05), (0, -.12, .8, .05), (-.38, .3, .05, .8), (.38, .3, .05, .8)):
        box((.06, w, h), (-.93, y, z), M['cyanE'], .005, H1)
    box((.03, .72, .78), (-.92, 0, .3), glass((.7, .9, 1.0), .02, name='winG'), .005, H1)
    prism(H1, (0, 0, .3), .42, 1)
    for sy in (-1, 1): box((.9, .05, .1), (.45, sy * .46, .3 - .45), M['brass'], .02, H1)
    R1 = Ray([(-9, 0, .3), (0, 0, .3), (0, 0, -3.4)], H1, .05, nd=10, speed=4.0)
    arcM = glow(MAG, 12, 'arc45'); arc = [sphere(.03, (0, 0, -50), arcM, H1, 8) for _ in range(9)]
    camera(s, 20, 3.0)
cut1 = loc_cut('cut1', 1)
s.labels = [dict(word=1, text='PERISCOPE', p=lambda: head_w(S1, .4), dx=-170, dy=-250, until=W(1, 6) - .1),
            dict(word=6, text='ABOVE THE WAVES', p=lambda: head_w(S1, .2), dx=-150, dy=-280, **{'from': W(1, 6) - .1}, until=cut1),
            dict(word=13, text='PRISM', p=lambda: V(.15, -.4, .05), dx=150, dy=260, **{'from': cut1}),
            dict(word=15, text='TILTED 45°', p=lambda: V(-.1, -.4, .4), dx=-120, dy=-330, **{'from': W(1, 15) - .1})]
def u1(t, d, s=s):
    if t < cut1:
        vis(A1, True); vis(H1, False); rig(.9, 1.0); S1.update(t)
        q = ss(k01(t, .3, 3.0)); peri_z(S1, lerp(1.05, 4.7, q))
        hz = head_w(S1, .5).z; set_splash(SP1, head_w(S1, .3), t - 1.6 if hz > SURF else -1)
        k = ease(t / cut1); look(s.cam, lv(V(2.3, -3.1, 2.8), V(2.0, -2.7, 4.3), k), lv(V(.6, 0, 2.6), V(.5, 0, 4.0), k))
    else:
        vis(A1, False); vis(H1, True); rig(1.0, 1.1); lt = t - cut1
        sr = 9.0 * ss(k01(t, cut1 + .1, W(1, 17))) + 3.7 * ss(k01(t, W(1, 17), d - .2)); R1.set(sr, lt)
        ka = k01(t, W(1, 15) - .1, W(1, 16) + .1)
        for i, o in enumerate(arc):
            ang = -PI / 2 + PI / 4 * i / 8; o.location = V(-.42 + .38 * math.cos(ang), -.42, .72 + .38 * math.sin(ang)); o.hide_render = i / 8 > ka
        k = ease(lt / (d - cut1)); look(s.cam, lv(V(1.3, -4.7, 1.0), V(.7, -4.0, .3), k), lv(V(-.3, 0, .3), V(0, 0, -.1), k))
s.update = u1

# ================================================================ 2: inside the tube — a row of lenses relays the image down, and magnifies it
s = Shot('s2'); shots.append(s)
with s:
    G2 = group((0, 0, 0), None, 'g2'); tube_frame(G2, -7.0, 2.6, .78, 1.2)
    LZ = [1.2, -1.2, -3.6, -6.0]
    for z in LZ:
        o = sphere(.6, (0, 0, z), M['lensG'], G2, 48); o.scale = (1, 1, .16)
        torus(.63, .05, (0, 0, z), M['brass'], G2, seg=64, rseg=8)
        for a in (0, 2 * PI / 3, 4 * PI / 3): box((.16, .06, .1), (.72 * math.cos(a + .5), .72 * math.sin(a + .5), z), M['steel'], .01, G2, rot=(0, 0, a + .5))
    R2 = Ray([(0, 0, 3.0), (0, 0, -7.4)], G2, .045, nd=8, speed=4.0)
    side = []
    for z0, z1 in zip(LZ, LZ[1:]):
        zm = (z0 + z1) / 2
        for sx in (-1, 1): side.append(Ray([(sx * .45, -.05, z0), (0, -.05, zm), (-sx * .45, -.05, z1)], G2, .014, M['thin'], nd=0))
    ICON = group((0, -.1, -6.9), G2, 'icon'); icM = glow(AMBER, 14, 'icon')
    for (x, z, w, h) in ((0, 0, .9, .06), (-.05, -.08, .8, .05), (-.2, .12, .22, .18), (.15, .08, .3, .1), (-.25, .3, .03, .2)):
        box((w, .02, h), (x, 0, z), icM, 0, ICON)
    camera(s, 22, 3.2)
cut2 = loc_cut('cut2', 2)
s.labels = [dict(word=6, text='LENSES', p=lambda: V(.6, -.3, -1.2), dx=150, dy=-260, until=cut2),
            dict(word=16, text='MAGNIFIED IMAGE', p=lambda: wpos(ICON, (.3, 0, .1)), dx=-80, dy=280, **{'from': W(2, 15)})]
def u2(t, d, s=s):
    rig(1.0, 1.1, (0, 0, -1.5 if t < cut2 else -5))
    sr = 10.4 * ss(k01(t, .1, cut2 - .1)); R2.set(sr, t)
    for i, R in enumerate(side): R.set(R.L * ss(k01(sr, 1.8 + i // 2 * 2.4, 4.2 + i // 2 * 2.4)), t)
    g = ss(k01(t, cut2 + .2, d - .3)); ICON.scale = (.45 + .75 * g,) * 3; vis(ICON, t > cut2)
    if t < cut2:
        k = ease(t / cut2); look(s.cam, lv(V(1.7, -3.7, 1.6), V(1.5, -3.6, -3.0), k), lv(V(0, 0, .4), V(0, 0, -3.8), k))
    else:
        k = ease((t - cut2) / (d - cut2)); look(s.cam, lv(V(1.3, -3.2, -5.0), V(.8, -2.6, -6.1), k), lv(V(0, 0, -6.2), V(0, 0, -6.7), k))
s.update = u2

# ================================================================ 3: the bottom prism turns the light into the eyepiece
s = Shot('s3'); shots.append(s)
with s:
    G3 = group((0, 0, 0), None, 'g3'); tube_frame(G3, .8, 4.4, .62, .9)
    prism(G3, (0, 0, 0), .42, 2)
    box((1.0, .05, .9), (0, .47, 0), M['dark'], .03, G3)
    box((1.0, 1.0, .08), (0, 0, -.5), M['dark'], .03, G3); box((1.0, .9, .06), (0, 0, .5), M['steel'], .02, G3)
    for x in (-.5, .5):
        for sy in (-1, 1): cyl(.04, 1.0, (x, sy * .47, 0), M['brass'], .01, G3, verts=12)
    cyl(.27, 1.4, (1.2, 0, 0), M['tubeP'], .03, G3, rot=(0, PI / 2, 0), verts=48)
    for x in (.7, 1.3, 1.85): torus(.28, .025, (x, 0, 0), M['brass'], G3, rot=(0, PI / 2, 0), seg=48, rseg=6)
    torus(.25, .07, (2.0, 0, 0), M['rubber'], G3, rot=(0, PI / 2, 0), seg=48, rseg=10)
    eyeM = glow(CYAN, 2, 'eye'); cyl(.2, .03, (1.93, 0, 0), eyeM, 0, G3, rot=(0, PI / 2, 0), verts=40)
    for sy in (-1, 1):
        cyl(.05, .9, (.6, sy * .75, -.05), M['steel'], .01, G3, rot=(PI / 2, 0, 0), verts=16)
        cyl(.09, .5, (.6, sy * 1.35, -.05), M['red'], .03, G3, rot=(PI / 2, 0, 0), verts=24)
    R3 = Ray([(0, 0, 4.6), (0, 0, 0), (1.92, 0, 0)], G3, .05, nd=8, speed=3.5)
    camera(s, 22, 3.0)
cut3 = loc_cut('cut3', 3)
s.labels = [dict(word=5, text='SECOND PRISM', p=lambda: V(.1, -.4, -.1), dx=-120, dy=300, until=cut3 + .3),
            dict(word=13, text='EYEPIECE', p=lambda: V(2.0, 0, .3), dx=-60, dy=-300, **{'from': cut3})]
def u3(t, d, s=s):
    rig(1.0, 1.1)
    sr = 4.6 * ss(k01(t, .05, W(3, 8))) + 1.92 * ss(k01(t, W(3, 8), W(3, 12))); R3.set(sr, t)
    set_glow(eyeM, None, 2 + 30 * ss(k01(sr, 6.0, 6.5)))
    if t < cut3:
        k = ease(t / cut3); look(s.cam, lv(V(2.4, -4.4, 2.6), V(2.6, -4.0, 1.2), k), lv(V(.3, 0, 1.2), V(.6, 0, .2), k))
    else:
        k = ease((t - cut3) / (d - cut3)); look(s.cam, lv(V(3.8, -1.9, .6), V(3.2, -1.5, .4), k), lv(V(1.6, 0, 0), V(1.8, 0, 0), k))
s.update = u3

# ================================================================ 4: the whole periscope rotates — 360° ; side view: up to 18 m long
s = Shot('s4'); shots.append(s)
with s:
    R4 = group((0, 0, 0), None, 'r4')
    cyl(.32, 6.0, (0, 0, 3.0), M['tubeP'], .03, R4, verts=48)
    for z in (.9, 2.6, 3.4, 4.6): torus(.33, .03, (0, 0, z), M['brass'], R4, seg=48, rseg=6)
    cyl(.45, .2, (0, 0, .1), M['steel'], .03, R4, verts=48)
    box((.7, .75, .6), (.3, 0, 1.7), M['grey'], .06, R4)
    cyl(.17, .5, (.85, 0, 1.75), M['tubeP'], .02, R4, rot=(0, PI / 2, 0), verts=32); torus(.16, .05, (1.1, 0, 1.75), M['rubber'], R4, rot=(0, PI / 2, 0), seg=32, rseg=8)
    eye4 = glow(CYAN, 14, 'eye4'); cyl(.13, .02, (1.08, 0, 1.75), eye4, 0, R4, rot=(0, PI / 2, 0), verts=32)
    for sy in (-1, 1):
        cyl(.04, .7, (.3, sy * .72, 1.55), M['steel'], .01, R4, rot=(PI / 2, 0, 0), verts=16)
        cyl(.08, .42, (.3, sy * 1.2, 1.55), M['red'], .03, R4, rot=(PI / 2, 0, 0), verts=24)
    box((.08, .06, .25), (-.33, 0, 3.2), glow(AMBER, 10, 'rbar'), .01, R4)
    ringM = glow(AMBER, 16, 'ring4'); ring = []
    for i in range(60):
        a = i / 60 * 2 * PI; ring.append(box((.15, .06, .03), (1.7 * math.cos(a), 1.7 * math.sin(a), .03), ringM, 0, None, rot=(0, 0, a + PI / 2)))
    TK4 = group((0, 0, 0), None, 'tk4')
    for i in range(12):
        a = i / 12 * 2 * PI; box((.04, .2, .02), (1.95 * math.cos(a), 1.95 * math.sin(a), .02), M['thin'], 0, TK4, rot=(0, 0, a + PI / 2))
    B4 = group((0, 0, 0), None, 'b4'); S4 = make_sub(parent=B4); sea(B4); SH4 = ship((-9, 6, SURF), B4, .9)
    barM = glow(AMBER, 18, 'bar4'); BAR = box((.05, .05, 1.0), (0, 0, 0), barM, 0, B4)
    tk4 = [box((.3, .05, .05), (0, 0, 0), barM, 0, B4) for _ in range(2)]
    camera(s, 24, 3.2)
cut4 = loc_cut('cut4', 4)
def bar_ends(): return head_w(S4, -3.3).z, head_w(S4, .52).z
s.labels = [dict(word=9, text='360° VIEW', p=lambda: V(0, -1.7, .05), dx=120, dy=280, until=cut4),
            dict(word=16, text='UP TO 18 M LONG', p=lambda: V(head_w(S4).x + .35, -.3, sum(bar_ends()) / 2), dx=60, dy=-300, **{'from': W(4, 15)})]
def u4(t, d, s=s):
    if t < cut4:
        vis(R4, True); vis(TK4, True); vis(B4, False); rig(1.0, 1.1)
        for o in ring: o.hide_render = False
        q = ss(k01(t, .3, cut4 - .2)); R4.rotation_euler.z = -PI / 2 + 2 * PI * q
        for i, o in enumerate(ring): o.hide_render = i / 60 > q
        k = ease(t / cut4); look(s.cam, lv(V(3.6, -4.6, 3.4), V(2.6, -5.2, 3.0), k), lv(V(0, 0, 1.2), V(0, 0, 1.3), k))
    else:
        vis(R4, False); vis(TK4, False); vis(B4, True); rig(.9, 1.0); S4.update(t); peri_z(S4, 4.7)
        for o in ring: o.hide_render = True
        z0, z1 = bar_ends(); x = head_w(S4).x + .35; g = ss(k01(t, W(4, 14), W(4, 17)))
        BAR.location = (x, -.3, z0 + (z1 - z0) * g / 2); BAR.scale.z = max(.01, (z1 - z0) * g); BAR.hide_render = g < .01
        tk4[0].location = (x, -.3, z0); tk4[1].location = (x, -.3, z1); tk4[0].hide_render = g < .01; tk4[1].hide_render = g < .98
        k = ease((t - cut4) / (d - cut4)); look(s.cam, lv(V(2.6, -5.6, 2.4), V(1.8, -6.4, 3.0), k), lv(V(.4, 0, 3.0), V(.2, 0, 3.2), k))
s.update = u4

# ================================================================ 5: the whole light path — two bends — a hidden crew sees the surface
s = Shot('s5'); shots.append(s)
with s:
    S5 = make_sub(); sea(); SH5 = ship((-9, 6, SURF), None, .9)
    camera(s, 22, 4.0)
cut5 = loc_cut('cut5', 5)
bpy.context.view_layer.update(); peri_z(S5, 4.7); bpy.context.view_layer.update()
PB = head_w(S5, .29); PB = V(PB.x - .02, -.07, PB.z); PC = V(PB.x, -.07, 2.42); PA = wpos(SH5, (-1.15, 0, 1.36)); PD = V(PB.x + .7, -.07, 2.42)
with s:
    R5 = Ray([PA, PB, PC, PD], None, .03, nd=14, speed=4.0, dl=.3)
    bendM = glow(MAG, 0, 'bend'); BS = [sphere(.08, P_, bendM, None, 16) for P_ in (PB, PC)]
s.labels = [dict(word=1, text='BEND 1', p=lambda: PB, dx=-150, dy=-240, **{'from': W(5, 1) - .1}),
            dict(word=3, text='BEND 2', p=lambda: PC, dx=130, dy=260, **{'from': W(5, 3) - .1})]
def u5(t, d, s=s):
    rig(.9, 1.0); S5.update(t); peri_z(S5, 4.7)
    R5.set(R5.L * ss(k01(t, .05, W(5, 6))), t)
    set_glow(bendM, None, 25 * ss(k01(t, W(5, 1) - .2, W(5, 2))) * (1 + .3 * math.sin(t * 8)))
    if t < cut5:
        k = ease(t / cut5); look(s.cam, lv(V(2.6, -5.2, 2.9), V(3.2, -8.0, 3.0), k), lv(V(-.8, .6, 3.1), V(-2.6, 1.8, 2.8), k))
    else:
        k = ease((t - cut5) / (d - cut5)); look(s.cam, lv(V(3.2, -8.0, 3.0), V(4.2, -11.5, 3.0), k), lv(V(-2.6, 1.8, 2.8), V(-3.0, 2.2, 2.6), k))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
