# Roman aqueduct — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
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
def utube(r, mat, parent, v=10): o = cyl(r, 1.0, (0, 0, -60), mat, 0, parent, verts=v); o.visible_shadow = False; return o
def vis(g, on):
    g.hide_render = not on
    for o in g.children_recursive: o.hide_render = not on
def slab(a, b, w, th, mat, parent, bevel=.01):
    """Box from a to b (points in the XZ plane, same y) — sloped channel floors / water."""
    a, b = Vector(a), Vector(b); d = b - a; L = math.hypot(d.x, d.z); phi = math.atan2(d.z, d.x)
    return box((L, w, th), (a + b) / 2, mat, bevel, parent, rot=(0, -phi, 0))

M = dict(
    stone=paint((.40, .25, .12), .75, 0, .08, 'stone'), stone2=paint((.28, .17, .08), .7, 0, .1, 'stone2'),
    stone3=paint((.50, .33, .17), .8, 0, .05, 'stone3'), rock=paint((.14, .10, .13), .6, .1, .2, 'rock'),
    lining=paint((.55, .24, .18), .6, 0, .3, 'lining'), tile=paint((.5, .12, .06), .45, 0, .5, 'tile'),
    lead=metal((.42, .44, .48), .38, 'lead'), bronze=metal((.8, .52, .25), .25, 'bronze'), pglass=glass((.85, .95, 1.0), .03, name='pglass'),
    water=glow((.05, .5, 1.0), 2.2, 'water'), dash=glow((.55, .95, 1.0), 14, 'dash'), win=glow((1.0, .68, .3), 7, 'win'),
    amber=glow(AMBER, 9, 'amberL'), river=glow(BLUE, .5, 'river'),
)

# ---------------------------------------------------------------- parts
def arch_bay(w, h, dp, parent, seed=0):
    """One stone bay (pier + arch + spandrel) of width w, height h, thickness dp; local origin at bottom centre."""
    p = w * .17; a = w / 2 - p; hs = max(h * .2, h - a - .18 * h)
    pts = [(-w / 2, 0), (-a, 0), (-a, hs)] + [(a * math.cos(th), hs + a * math.sin(th)) for th in [PI - PI * i / 16 for i in range(1, 16)]] + [(a, hs), (a, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    extrude(pts, dp, M['stone'], (0, 0, 0), .015, parent)
    rt = .2 * a; rc = a + rt / 2; n = 9
    for i in range(n):
        th = PI * (i + .5) / n; ch = 2 * rc * math.sin(PI / n / 2) * .9
        box((ch, dp + .05, rt * (1.25 if i == n // 2 else 1)), (rc * math.cos(th), 0, hs + rc * math.sin(th)), M['stone2'] if i != n // 2 else M['stone3'], .01, parent, rot=(0, PI / 2 - th, 0))
    for sx in (-1, 1): box((p + .08, dp + .08, .08 * h / 2 + .04), (sx * (a + p / 2), 0, hs), M['stone3'], .01, parent)
    rn = random.Random(seed)
    for sx in (-1, 1):   # projecting stones on the piers (like the real bridge)
        for k in range(2):
            box((p * .5, .16, p * .35), (sx * (a + p / 2) + rn.uniform(-.1, .1) * p, -dp / 2 - .05, rn.uniform(.2, .8) * hs), M['stone2'], .01, parent)

class Flow:
    """Bright dashes running along a polyline (water flow)."""
    def __init__(self, name, pts, parent, n=12, speed=1.2, dlen=.5, r=.04, mat=None):
        self.p = [Vector(q) for q in pts]; self.seg = []; L = 0
        for a, b in zip(self.p, self.p[1:]): self.seg.append((L, a, b)); L += (b - a).length
        self.L = L; self.n = n; self.v = speed; self.dl = dlen
        self.d = [utube(r, mat or M['dash'], parent, 8) for _ in range(n)]
    def at(self, s):
        s = clamp(s, 0, self.L)
        for L0, a, b in self.seg:
            l = (b - a).length
            if s <= L0 + l + 1e-6: return a.lerp(b, (s - L0) / max(l, 1e-6))
        return self.p[-1]
    def set(self, t, on=True, upto=None):
        lim = self.L if upto is None else upto
        for i, o in enumerate(self.d):
            s = (i / self.n * self.L + self.v * t) % self.L
            o.hide_render = (not on) or s > lim
            if not o.hide_render: place_tube(o, self.at(max(0, s - self.dl)), self.at(min(s, lim)))

class Bridge:
    """Multi-tier arched aqueduct bridge along X, with an open channel of glowing water on top."""
    def __init__(self, name, tiers, ext=0.0, parent=None, loc=(0, 0, 0)):
        self.g = g = group(loc, parent, name); self.bays = []; z = 0; k = 0
        for ti, (bw, h, dp, n) in enumerate(tiers):
            x0 = -n * bw / 2
            for j in range(n):
                B = group((x0 + (j + .5) * bw, 0, z), g, name + 'b'); arch_bay(bw, h, dp, B, k); self.bays.append((B, z, ti)); k += 1
            z += h
            C = group((0, 0, z), g, name + 'c'); box((n * bw + .12, dp + .14, .12), (0, 0, -.02), M['stone3'], .02, C); self.bays.append((C, z, ti))
        self.top = z; bw, h, dp, n = tiers[-1]; Lc = n * bw + 2 * ext; self.Lc = Lc
        Ch = group((0, 0, z), g, name + 'ch'); self.bays.append((Ch, z, len(tiers)))
        box((Lc, dp, .2), (0, 0, .1), M['stone'], .02, Ch)
        for sy in (-1, 1): box((Lc, .18, .5), (0, sy * (dp / 2 - .09), .45), M['stone'], .02, Ch)
        for sy in (-1, 1): box((Lc, .03, .3), (0, sy * (dp / 2 - .195), .36), M['lining'], 0, Ch)
        box((Lc, dp - .42, .06), (0, 0, .42), M['water'], 0, Ch)
        for i in range(int(Lc / 1.6)):
            box((.7, dp + .06, .1), (-Lc / 2 + .8 + i * 1.6, 0, .75), M['stone2'], .02, Ch)
        self.flow = Flow(name + 'f', [(-Lc / 2, 0, .47), (Lc / 2, 0, .47)], Ch, n=int(Lc * 1.1), speed=1.6, dlen=.6, r=.035)
        self.N = len(self.bays)
    def build(self, p):
        for i, (B, z, ti) in enumerate(self.bays):
            a = i / self.N * .72; q = ss(k01(p, a, a + .28))
            B.location.z = z + (1 - q) * 5.0; vis(B, q > .01)
    def set(self, t, on=True): self.flow.set(t, on)

class City:
    def __init__(self, name, loc, n=14, seed=3, spread=(6, 4), parent=None, temple=True):
        self.g = g = group(loc, parent, name); rn = random.Random(seed)
        for i in range(n):
            x = rn.uniform(-spread[0], spread[0]); y = rn.uniform(-spread[1], spread[1]); w = rn.uniform(.8, 1.6); d = rn.uniform(.8, 1.4); h = rn.uniform(.7, 1.8)
            H = group((x, y, 0), g, name + 'h'); H.rotation_euler.z = rn.choice((0, PI / 2)) + rn.uniform(-.1, .1)
            box((w, d, h), (0, 0, h / 2), M['stone3'], .03, H)
            extrude([(-w / 2 - .08, 0), (w / 2 + .08, 0), (0, .45)], d + .16, M['tile'], (0, 0, h), .02, H)
            for wx in ([-w / 4, w / 4] if w > 1.1 else [0]):
                if rn.random() < .75: box((.16, .04, .22), (wx, -d / 2 - .01, h * .55), M['win'], .005, H)
        if not temple: return
        T_ = group((0, 0, 0), g, name + 't')   # a small temple front
        box((3.0, 2.0, .3), (0, 6, .15), M['stone3'], .03, T_)
        for i in range(6): cyl(.12, 1.7, (-1.25 + i * .5, 5.15, 1.15), M['stone3'], .02, T_, verts=16)
        box((3.0, 2.0, .2), (0, 6, 2.1), M['stone3'], .02, T_); extrude([(-1.6, 0), (1.6, 0), (0, .6)], 2.1, M['stone2'], (0, 6, 2.2), .02, T_)

def hill(pts, depth, parent, y=0):
    return extrude(pts, depth, M['rock'], (0, y, 0), .05, parent)

shots = []
TIERS = [(3.0, 3.6, 1.5, 6), (3.0, 3.0, 1.2, 6), (1.0, 1.2, .9, 18)]
# ================================================================ 0: hook — a three-tier aqueduct bridge at dusk, water glowing on top
s = Shot('s0'); shots.append(s)
with s:
    B0 = Bridge('B0', TIERS, ext=5.0)
    hill([(-30, 0), (-8.5, 0), (-8.5, 7.8), (-14.5, 7.8), (-20, 9.0), (-30, 9.6)], 8, None)
    hill([(8.5, 0), (30, 0), (30, 8.8), (20, 8.4), (14.5, 7.8), (8.5, 7.8)], 8, None)
    box((2.6, 80, .02), (0, 0, .015), M['river'], 0, None)
    City('c0', (24, -8, 7.8), 10, 4, (4, 3))
    camera(s, 26, 3.5)
s.labels = [dict(word=6, text='FRESH WATER', p=lambda: V(-1.0, 0, 8.3), dx=-170, dy=-250, until=W(0, 11) - .1),
            dict(word=11, text='NO PUMP, NO MOTOR', p=lambda: V(1.5, -.8, 4.5), dx=60, dy=280, **{'from': W(0, 11) - .1})]
def u0(t, d, s=s):
    rig(.85, 1.0); B0.set(t)
    k = ease(t / d); look(s.cam, lv(V(4.5, -6.5, 1.0), V(-11.0, -21.0, 11.5), k), lv(V(0, 0, 5.2), V(0, 0, 6.4), k))
s.update = u0

# ================================================================ 1: gravity — from the spring, the channel falls gently all the way to the city
s = Shot('s1'); shots.append(s)
with s:
    G1 = group((0, 0, 0), None, 'g1'); SP = V(-15.4, 0, 5.2); X0, X1, Z0, Z1, BW = -12.8, 12.8, 5.0, 1.6, 1.6
    def z1(x): return Z0 + (x - X0) / (X1 - X0) * (Z1 - Z0)
    for j in range(16):
        x = X0 + (j + .5) * BW; B = group((x, 0, 0), G1, 'b1'); arch_bay(BW, z1(x), .8, B, 40 + j)
    slab((X0, 0, Z0 + .08), (X1, 0, Z1 + .08), .9, .16, M['stone'], G1)
    for sy in (-1, 1):
        o = slab((X0, sy * .38, Z0 + .3), (X1, sy * .38, Z1 + .3), .14, .4, M['stone'], G1)
    slab((X0, 0, Z0 + .2), (X1, 0, Z1 + .2), .58, .05, M['water'], G1, 0)
    fl1 = Flow('f1', [(SP.x, 0, Z0 + .3), (X0, 0, Z0 + .24), (X1, 0, Z1 + .24)], G1, 26, 2.0, .7, .035)
    hill([(-24, 0), (X0, 0), (X0, Z0), (-18.3, Z0), (-20.5, 6.4), (-24, 6.8)], 5, G1)
    pool = cyl(1.0, .1, SP, M['water'], 0, G1, verts=48); cyl(1.12, .3, SP - V(0, 0, .1), M['stone3'], .03, G1, verts=48)
    torus(1.12, .07, SP + V(0, 0, .05), M['stone2'], G1, seg=48, rseg=8)
    box((1.6, 1.3, 1.1), (-17.4, .9, Z0 + .55), M['stone3'], .03, G1); extrude([(-.9, 0), (.9, 0), (0, .5)], 1.45, M['tile'], (-17.4, .9, Z0 + 1.1), .02, G1)
    slab((X0 - 1.6, 0, Z0 + .12), (X0, 0, Z0 + .1), .7, .1, M['stone2'], G1)
    City('c1', (17.5, 0, 0), 12, 7, (3.5, 3.0), G1)
    lvl = slab((X0, -.6, Z0 + .3), (15.5, -.6, Z0 + .3), .04, .04, M['amber'], G1, 0)
    drop = box((.12, .12, 1.0), (15.5, -.6, 0), M['amber'], 0, G1)
    for zz in (Z0 + .3, Z1 + .3): box((.6, .08, .08), (15.5, -.6, zz), M['amber'], 0, G1)
    camera(s, 26, 3.0)
cut1 = loc_cut('cut1', 1)
s.labels = [dict(word=1, text='THE SPRING', p=lambda: SP + V(0, 0, .2), dx=-150, dy=-260, until=cut1),
            dict(word=8, text='ONLY ~17 M LOWER', p=lambda: V(15.5, -.6, (Z0 + Z1) / 2 + .3), dx=-180, dy=-300, **{'from': cut1}),
            dict(word=11, text='OVER ~50 KM', p=lambda: V(0, -.5, z1(0) + .6), dx=-60, dy=300, **{'from': W(1, 10)})]
def u1(t, d, s=s):
    rig(.85, 1.0); fl1.set(t)
    g = ss(k01(t, W(1, 7), W(1, 9) + .2)); drop.scale.z = max(.01, (Z0 - Z1) * g); drop.location.z = Z0 + .3 - (Z0 - Z1) * g / 2
    drop.hide_render = g < .01; lvl.hide_render = t < cut1
    if t < cut1:
        k = ease(t / cut1); look(s.cam, lv(V(-11.2, -7.2, 8.4), V(-10.2, -7.8, 7.8), k), lv(V(-15.0, 0, 5.3), V(-13.6, 0, 5.1), k))
    else:
        k = ease((t - cut1) / (d - cut1)); look(s.cam, lv(V(21.0, -12.0, 4.4), V(20.0, -13.5, 5.6), k), lv(V(1.0, 0, 3.0), V(0.0, 0, 3.2), k))
s.update = u1

# ================================================================ 2: the covered channel — slabs lift off (exploded), water slides down a gentle slope
s = Shot('s2'); shots.append(s)
with s:
    G2 = group((0, 0, 0), None, 'g2'); G2.rotation_euler.y = .05
    box((12.8, 1.7, 1.1), (0, 0, .55), M['stone2'], .03, G2)
    for i in range(13):
        for r in range(2): box((1.0, 1.8, .55), (-6.25 + i + (.5 if r else 0), 0, .28 + r * .55), M['stone3'] if (i + r) % 3 == 0 else M['stone'], .04, G2)
    box((12.4, 1.5, .16), (0, 0, 1.18), M['stone'], .02, G2)
    for sy in (-1, 1):
        for r in range(2):
            for i in range(16): box((.76, .28, .26), (-6.0 + i * .8 + (.4 if r else 0), sy * .6, 1.4 + r * .27), M['stone'] if (i + r) % 4 else M['stone3'], .03, G2)
        box((12.4, .04, .48), (0, sy * .44, 1.48), M['lining'], .005, G2)
    box((12.4, .84, .04), (0, 0, 1.46), M['lining'], 0, G2)
    W2 = glow((.05, .45, 1.0), 1.2, 'water2'); box((12.4, .8, .09), (0, 0, 1.55), W2, 0, G2)
    fl2 = Flow('f2', [(-6.2, 0, 1.62), (6.2, 0, 1.62)], G2, 18, 1.4, .6, .04)
    slabs2 = []
    for i in range(15):
        o = box((.8, 1.62, .16), (-5.6 + i * .8, 0, 1.96), M['stone3'] if i % 2 else M['stone'], .03, G2); slabs2.append((o, i))
    camera(s, 28, 3.0)
cut2 = loc_cut('cut2', 2)
s.labels = [dict(word=1, text='COVERED CHANNEL', p=lambda: wpos(G2, (-3.2, 0, 2.4)), dx=-120, dy=-270, until=W(2, 3) - .1),
            dict(word=10, text='FLOWS ON ITS OWN', p=lambda: wpos(G2, (1.0, 0, 1.65)), dx=40, dy=-300, **{'from': W(2, 9)})]
def u2(t, d, s=s):
    rig(.9, 1.1); fl2.set(t * .8)
    for o, i in slabs2:
        q = ss(k01(t, .5 + i * .06, 1.5 + i * .06)); o.location.z = 1.96 + q * (1.4 + .25 * math.sin(i * 1.7)); o.rotation_euler = (q * .25 * math.sin(i), q * .15 * math.cos(i * 1.3), 0); o.hide_render = t > cut2
    if t < cut2:
        k = ease(t / cut2); look(s.cam, lv(V(4.8, -6.6, 5.6), V(2.8, -6.0, 4.6), k), lv(V(0, 0, 1.7), V(-.5, 0, 1.8), k))
    else:
        k = ease((t - cut2) / (d - cut2)); p = lv(V(-6.6, -.25, 2.85), V(-3.8, -.25, 2.7), k); look(s.cam, p, p + V(6.0, .25, -1.1))
s.update = u2

# ================================================================ 3: arches rise across the valley (staggered), then the three-tier bridge, ~49 m tall
s = Shot('s3'); shots.append(s)
with s:
    B3 = Bridge('B3', TIERS, ext=5.0)
    hill([(-30, 0), (-8.5, 0), (-8.5, 7.8), (-14.5, 7.8), (-20, 9.0), (-30, 9.6)], 8, None)
    hill([(8.5, 0), (30, 0), (30, 8.8), (20, 8.4), (14.5, 7.8), (8.5, 7.8)], 8, None)
    box((2.6, 80, .02), (0, 0, .015), M['river'], 0, None)
    MB = box((.14, .14, 1.0), (-5.0, -1.9, 0), M['amber'], 0, None)
    tk3 = [box((.7, .1, .1), (-5.0, -1.9, z), M['amber'], 0, None) for z in (.05, B3.top + .75)]
    camera(s, 24, 4.0)
cut3 = loc_cut('cut3', 3)
s.labels = [dict(word=4, text='STONE ARCHES', p=lambda: V(-1.5, -.8, 2.6), dx=60, dy=-300, until=cut3),
            dict(word=9, text='3 TIERS OF ARCHES', p=lambda: V(-3.0, -.6, 6.0), dx=-60, dy=-300, **{'from': cut3}, until=W(3, 12) - .05),
            dict(word=13, text='ABOUT 49 M TALL', p=lambda: V(-5.0, -1.9, B3.top + .75), dx=60, dy=-220, **{'from': W(3, 12) - .05})]
def u3(t, d, s=s):
    rig(.85, 1.0); B3.build(k01(t, .15, cut3 - .1)); B3.set(t, t > cut3 - .4)
    g = ss(k01(t, W(3, 12) - .2, W(3, 14))); H = B3.top + .75
    MB.scale.z = max(.01, H * g); MB.location.z = H * g / 2; MB.hide_render = g < .01
    tk3[0].hide_render = g < .01; tk3[1].hide_render = g < .98
    if t < cut3:
        k = ease(t / cut3); look(s.cam, lv(V(-15.0, -19.0, 6.5), V(-11.0, -18.0, 7.5), k), lv(V(0, 0, 3.6), V(0, 0, 4.2), k))
    else:
        k = ease((t - cut3) / (d - cut3)); look(s.cam, lv(V(5.0, -7.5, .9), V(10.5, -13.0, 3.2), k), lv(V(-1.0, 0, 5.4), V(0, 0, 4.8), k))
s.update = u3

# ================================================================ 4: inverted siphon — sealed pipes run down the valley and back up; pressure lifts the water
s = Shot('s4'); shots.append(s)
with s:
    G4 = group((0, 0, 0), None, 'g4')
    hill([(-16, 0), (16, 0), (16, 5.0), (9, 4.6), (5, 2.2), (2.5, .6), (-2.5, .6), (-5, 2.4), (-9, 5.2), (-16, 5.4)], 2.4, G4)
    box((5.4, 1.4, .4), (0, 0, .8), M['stone2'], .03, G4)
    for x in (-1.8, 0, 1.8): box((.5, 1.3, .5), (x, 0, .45), M['stone3'], .03, G4)
    PATH = [(-11.0, 5.95), (-9.0, 5.65), (-5.0, 2.85), (-2.5, 1.15), (2.5, 1.15), (5.0, 2.65), (9.0, 5.05), (10.6, 5.5)]
    for y in (.06, .5):
        for (xa, za), (xb, zb) in zip(PATH, PATH[1:]): tube((xa, y, za), (xb, y, zb), .2, M['lead'], G4, 16)
        for (xa, za) in PATH[1:-1]: sphere(.22, (xa, y, za), M['lead'], G4, 16)
    yf = -.42
    for (xa, za), (xb, zb) in zip(PATH, PATH[1:]): o = tube((xa, yf, za), (xb, yf, zb), .22, M['pglass'], G4, 20)
    for (xa, za) in PATH: torus(.23, .04, (xa, yf, za), M['bronze'], G4, rot=(0, PI / 2, 0), seg=24, rseg=6)
    wsegs = [utube(.15, M['water'], G4, 12) for _ in PATH[1:]]
    P3 = [Vector((x, yf, z)) for x, z in PATH]; LS = [(b - a).length for a, b in zip(P3, P3[1:])]; LT = sum(LS)
    def fill(f):
        rem = LT * f
        for o, a, b, l in zip(wsegs, P3, P3[1:], LS):
            u = clamp(rem / l, 0, 1); rem -= l; o.hide_render = u <= .001
            if u > .001: place_tube(o, a, a.lerp(b, u))
    def tank(x, ztop, wl):
        box((2.4, 2.0, 1.4), (x, .1, ztop - .7), M['stone3'], .05, G4)
        box((2.0, 1.6, .05), (x, .1, wl), M['water'], 0, G4)
        for sy in (-1, 1): box((2.5, .2, .22), (x, .1 + sy * 1.0, ztop + .05), M['stone2'], .02, G4)
    tank(-12.2, 6.8, 6.6); tank(11.8, 6.4, 6.2)
    slab((-16, 0, 6.85), (-13.4, 0, 6.8), .8, .3, M['stone'], G4); box((2.6, .5, .05), (-14.7, 0, 6.98), M['water'], 0, G4)
    slab((13.0, 0, 6.4), (16, 0, 6.35), .8, .3, M['stone'], G4)
    lvl4 = [box((.5, .05, .05), (-12.2 + i * .9, -1.0, 6.62), M['amber'], 0, G4) for i in range(27)]
    MAG_ = glow(MAG, 0, 'pmag'); arrows = []
    for f in (.62, .7, .78, .86, .93):
        pos = None; rem = LT * f
        for a, b, l in zip(P3, P3[1:], LS):
            if rem <= l: pos = a.lerp(b, rem / l); dv = (b - a).normalized(); break
            rem -= l
        A = group(pos + V(0, -.42, 0), G4, 'arr'); A.rotation_mode = 'QUATERNION'; A.rotation_quaternion = dv.to_track_quat('Z', 'Y')
        cone(.16, 0, .3, (0, 0, .1), MAG_, 0, A, verts=16); cyl(.05, .3, (0, 0, -.15), MAG_, 0, A, verts=10); arrows.append((A, f))
    camera(s, 18, 4.0)
cut4 = loc_cut('cut4', 4)
s.labels = [dict(word=1, text='HEADER TANK', p=lambda: V(-12.2, 0, 6.8), dx=40, dy=-300, until=W(4, 6) - .1),
            dict(word=4, text='SEALED PIPES', p=lambda: V(-5.0, -.4, 3.1), dx=80, dy=300, until=cut4),
            dict(word=7, text='OUTLET TANK, A BIT LOWER', p=lambda: V(11.8, 0, 6.5), dx=-200, dy=-280, **{'from': W(4, 6) - .1}, until=cut4),
            dict(word=11, text='PRESSURE', p=lambda: V(7.0, -.5, 4.0), dx=-170, dy=-260, **{'from': cut4})]
def u4(t, d, s=s):
    rig(.9, 1.1)
    f = .72 * ss(k01(t, .3, cut4)) if t < cut4 else .72 + .28 * ss(k01(t, cut4 + .2, d - .8)); fill(f)
    lv_on = k01(t, W(4, 7), W(4, 8))
    for i, o in enumerate(lvl4): o.hide_render = i / len(lvl4) > lv_on or t > cut4 + .2
    pul = 0.0 if t < cut4 else ss(k01(t, cut4, cut4 + .4))
    for A, ff in arrows:
        set_glow(MAG_, None, 14 * pul * (1 + .3 * math.sin(t * 9))); vis(A, pul > .01 and f > ff - .1)
    if t < cut4:
        k = ease(t / cut4); look(s.cam, lv(V(-18.0, -12.0, 11.5), V(-16.0, -14.0, 10.5), k), lv(V(1.5, 0, 2.6), V(2.5, 0, 2.6), k))
    else:
        k = ease((t - cut4) / (d - cut4)); look(s.cam, lv(V(4.6, -6.6, 3.6), V(5.6, -7.4, 4.6), k), lv(V(7.2, 0, 3.8), V(8.6, 0, 4.6), k))
s.update = u4

# ================================================================ 5: the distribution basin splits the flow into ten pipes ; final wide of the bridge
s = Shot('s5'); shots.append(s)
with s:
    C5 = group((0, 0, 0), None, 'c5')
    cyl(2.1, 1.0, (0, 0, .5), M['stone3'], .04, C5, verts=64); torus(2.08, .1, (0, 0, 1.0), M['stone2'], C5, seg=64, rseg=8)
    cyl(1.85, .04, (0, 0, .99), M['water'], 0, C5, verts=64)
    rip = [torus(.4 + i * .45, .015, (0, 0, 1.03), M['dash'], C5, seg=64, rseg=5) for i in range(3)]
    box((1.2, 7.0, .7), (0, 5.4, .55), M['stone'], .03, C5); box((.8, 7.0, .05), (0, 5.4, .93), M['water'], 0, C5)
    for sx in (-1, 1): box((.2, 7.0, .3), (sx * .5, 5.4, 1.05), M['stone'], .02, C5)
    fin = Flow('fin', [(0, 8.9, .98), (0, 1.9, .98)], C5, 10, 1.4, .5, .035)
    pipes5 = []
    for i in range(10):
        a = -PI / 2 + (i - 4.5) / 4.5 * 1.25; d_ = V(math.cos(a), math.sin(a), 0)
        p0 = d_ * 2.08 + V(0, 0, .55); p1 = d_ * 7.5 + V(0, 0, .2)
        tube(p0, p1, .11, M['lead'], C5, 14); torus(.14, .04, p0, M['bronze'], C5, rot=(PI / 2, 0, a + PI / 2), seg=24, rseg=6)
        pipes5.append(Flow('p5_%d' % i, [p0 + V(0, 0, .02), p1 + V(0, 0, .02)], C5, 3, 1.6, .55, .06))
    City('c5c', (0, -12.5, 0), 18, 11, (9, 2.0), C5, temple=False)
    B5 = Bridge('B5', TIERS, ext=5.0)
    H5 = group((0, 0, 0), None, 'h5')
    hill([(-30, 0), (-8.5, 0), (-8.5, 7.8), (-14.5, 7.8), (-20, 9.0), (-30, 9.6)], 8, H5)
    hill([(8.5, 0), (30, 0), (30, 8.8), (20, 8.4), (14.5, 7.8), (8.5, 7.8)], 8, H5)
    box((2.6, 80, .02), (0, 0, .015), M['river'], 0, H5); City('c5b', (24, -8, 7.8), 10, 4, (4, 3), H5)
    camera(s, 24, 4.0)
cut5 = loc_cut('cut5', 5)
s.labels = [dict(word=5, text='DISTRIBUTION BASIN', p=lambda: V(-1.4, -1.2, 1.05), dx=-60, dy=-320, until=cut5),
            dict(word=10, text='10 PIPES', p=lambda: V(3.2, -3.6, .45), dx=120, dy=280, **{'from': W(5, 9) - .1}, until=cut5),
            dict(word=14, text='JUST GRAVITY', p=lambda: V(0, 0, 8.4), dx=-40, dy=-300, **{'from': cut5})]
def u5(t, d, s=s):
    if t < cut5:
        vis(C5, True); vis(B5.g, False); vis(H5, False); rig(.9, 1.1)
        fin.set(t)
        for i, o in enumerate(rip): o.scale = (1 + .15 * ((t * .6 + i / 3) % 1),) * 3
        on = t > W(5, 6) - .3
        for P in pipes5: P.set(t, on)
        k = ease(t / cut5); look(s.cam, lv(V(.5, -9.5, 7.6), V(3.6, -8.6, 5.4), k), lv(V(0, -2.2, .6), V(0, -2.4, .7), k))
    else:
        vis(C5, False); vis(B5.g, True); vis(H5, True); rig(.85, 1.0); B5.set(t)
        k = ease((t - cut5) / (d - cut5)); look(s.cam, lv(V(4.0, -9.0, 8.8), V(-12.0, -24.0, 12.0), k), lv(V(0, 0, 7.6), V(0, 0, 6.2), k))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
