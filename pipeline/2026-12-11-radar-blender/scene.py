# Radar — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *
import wiw

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'timing.json')))
CUTS = json.load(open(os.path.join(HERE, 'cuts.json')))
def W(i, w): return wt(T, i, w)
def hs(i): x = math.sin(i * 127.1 + 31.7) * 43758.5453; return x - math.floor(x)

env = setup(fps=15, res=(540, 960), samples=int(os.environ.get('SAMPLES', 6)))

M = dict(
    steel=metal((0.72, 0.74, 0.78), 0.22, 'steel'),
    dark=paint((0.03, 0.03, 0.038), 0.35, 0.4, 0.7, 'dark'),
    grey=paint((0.16, 0.17, 0.19), 0.4, 0.5, 0.6, 'grey'),
    white=paint((0.78, 0.80, 0.84), 0.3, 0.1, 0.9, 'white'),
    brass=metal((0.95, 0.68, 0.32), 0.25, 'brass'),
    cloud=paint((0.62, 0.62, 0.72), 0.95, 0.0, 0.0, 'cloud'),
    drop=paint((0.55, 0.8, 1.0), 0.08, 0.0, 1.0, 'drop'),
    rubber=paint((0.02, 0.02, 0.02), 0.7, 0.0, 0.0, 'rubber'),
)

# ---------------------------------------------------------------- dish (lathed paraboloid)
def dish_shell(R, h, mat, parent, back=False, seg=56, rings=14):
    def b(bm):
        rows = [[bm.verts.new((0, 0, 0.0))]]
        for j in range(1, rings + 1):
            r = R * j / rings; z = h * (r / R) ** 2
            rows.append([bm.verts.new((r * math.cos(i / seg * math.tau), r * math.sin(i / seg * math.tau), z - (0.05 if back else 0))) for i in range(seg)])
        c = rows[0][0]
        for i in range(seg): bm.faces.new((c, rows[1][i], rows[1][(i + 1) % seg]))
        for j in range(1, rings):
            for i in range(seg):
                i2 = (i + 1) % seg; bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i2], rows[j][i2]))
    return wiw._obj(wiw._mesh(('dish', R, h, back), b, 0, True), mat, (0, 0, 0), (0, 0, 0), parent, 'dish')

class Radar:
    """Generic ground radar: armoured base, pedestal, rotating yoke, parabolic dish with feed horn. aim(target) points it."""
    def __init__(self, loc, parent=None, scale=1.0):
        self.g = group(loc, parent, 'radar'); g = self.g; g.scale = (scale, scale, scale)
        box((1.8, 1.8, 0.5), (0, 0, 0.25), M['dark'], 0.06, g)
        box((1.9, 1.9, 0.08), (0, 0, 0.52), M['grey'], 0.03, g)
        for sx in (-1, 1):
            box((0.04, 1.4, 0.3), (sx * 0.91, 0, 0.25), M['grey'], 0.01, g)
            box((1.4, 0.04, 0.3), (0, sx * 0.91, 0.25), M['grey'], 0.01, g)
            for sy in (-1, 1): cyl(0.05, 0.05, (sx * 0.8, sy * 0.8, 0.58), M['brass'], 0.01, g, verts=12)
        self.led = glow(AMBER, 18, 'rled'); box((0.5, 0.03, 0.06), (0, -0.93, 0.36), self.led, 0.0, g)
        cyl(0.36, 1.0, (0, 0, 1.05), M['steel'], 0.03, g, verts=40)
        torus(0.4, 0.03, (0, 0, 0.7), glow(CYAN, 14, 'pring'), g)
        torus(0.38, 0.025, (0, 0, 1.45), M['brass'], g)
        tube((0.95, -0.4, 0.1), (0.3, -0.25, 0.8), 0.05, M['rubber'], g, 10)
        self.az = group((0, 0, 1.55), g, 'az'); a = self.az
        cyl(0.55, 0.14, (0, 0, 0.07), M['grey'], 0.03, a, verts=40)
        for sx in (-1, 1):
            box((0.14, 0.32, 1.0), (sx * 0.78, 0, 0.55), M['white'], 0.04, a)
            cyl(0.11, 0.1, (sx * 0.86, 0, 0.9), M['brass'], 0.02, a, rot=(0, math.pi / 2, 0), verts=20)
        box((1.7, 0.3, 0.12), (0, 0, 0.16), M['white'], 0.04, a)
        self.head = group((0, 0, 0.9), a, 'head')
        self.dish = group((0, -0.15, 0), self.head, 'dishg'); self.dish.rotation_euler = (-math.pi / 2, 0, 0); d = self.dish
        dish_shell(1.15, 0.42, M['white'], d); dish_shell(1.15, 0.42, M['grey'], d, back=True)
        torus(1.15, 0.045, (0, 0, 0.42), M['steel'], d)
        self.rim = glow(CYAN, 12, 'rim'); torus(1.1, 0.018, (0, 0, 0.43), self.rim, d)
        cyl(0.22, 0.35, (0, 0, -0.18), M['grey'], 0.03, d, verts=24)
        feed = (0, 0, 0.82); self.feed = box((0.16, 0.16, 0.2), feed, M['dark'], 0.03, d)
        self.feedM = glow(CYAN, 20, 'feed'); cyl(0.06, 0.04, (0, 0, 0.72), self.feedM, 0, d, verts=16)
        for k in range(3):
            an = k / 3 * math.tau + 0.5; tube((1.05 * math.cos(an), 1.05 * math.sin(an), 0.36), (0, 0, 0.8), 0.022, M['steel'], d, 8)
    def pivot(self): return wpos(self.dish, (0, 0, 0.4))
    def axis(self):
        o = wpos(self.dish, (0, 0, 0)); return (wpos(self.dish, (0, 0, 1)) - o).normalized()
    def aim(self, target):
        bpy.context.view_layer.update(); p = wpos(self.head); d = V(*target) - p
        self.az.rotation_euler.z = math.atan2(-d.x, d.y) - self.g.rotation_euler.z
        self.head.rotation_euler.x = math.atan2(d.z, math.hypot(d.x, d.y))

class Plane:
    """Generic twin-engine airliner, nose along +X. No markings."""
    def __init__(self, loc, parent=None, scale=1.0):
        self.g = group(loc, parent, 'plane'); g = self.g; g.scale = (scale, scale, scale)
        P = M['white']
        cyl(0.32, 3.6, (0, 0, 0), P, 0.0, g, rot=(0, math.pi / 2, 0), verts=40)
        n = sphere(0.32, (1.8, 0, 0), P, g, 32); n.scale = (1.7, 1, 1)
        cone(0.32, 0.07, 1.1, (-2.35, 0, 0.08), P, 0, g, rot=(0, -math.pi / 2, 0), verts=40)
        box((0.22, 0.5, 0.14), (2.05, 0, 0.13), M['dark'], 0.05, g)       # cockpit glass band
        for sy in (-1, 1):
            w = [(0.55, 0), (-0.45, 0), (-1.35, sy * 2.7), (-0.95, sy * 2.7)]
            extrude(w if sy > 0 else w[::-1], 0.06, P, (0, 0, -0.14), 0.02, g, plane='XY')
            st = [(-2.25, 0), (-2.65, 0), (-3.0, sy * 1.1), (-2.8, sy * 1.1)]
            extrude(st if sy > 0 else st[::-1], 0.04, P, (0, 0, 0.12), 0.015, g, plane='XY')
            e = group((0.1, sy * 1.05, -0.36), g, 'eng')
            cyl(0.17, 0.75, (0, 0, 0), M['grey'], 0.02, e, rot=(0, math.pi / 2, 0), verts=28)
            torus(0.16, 0.025, (0.38, 0, 0), M['steel'], e, rot=(0, math.pi / 2, 0))
            cyl(0.14, 0.02, (0.37, 0, 0), M['dark'], 0, e, rot=(0, math.pi / 2, 0), verts=24)
            box((0.4, 0.05, 0.16), (0.05, 0, 0.17), M['grey'], 0.01, e)
            for k in range(11): box((0.08, 0.02, 0.06), (1.3 - k * 0.27, sy * 0.315, 0.1), glow((1.0, 0.85, 0.55), 6, 'win'), 0, g)
        sphere(0.05, (-1.35, -2.72, -0.14), glow(RED, 40, 'navR'), g, 12)
        sphere(0.05, (-1.35, 2.72, -0.14), glow(GREEN, 40, 'navG'), g, 12)
        extrude([(-1.8, 0.2), (-2.75, 0.2), (-3.05, 1.35), (-2.65, 1.35)], 0.05, P, (0, 0, 0), 0.015, g)
        self.strobe = glow((1, 1, 1), 0, 'strobe'); sphere(0.05, (-2.85, 0, 1.38), self.strobe, g, 12)
        self.hl = glow(MAG, 0, 'phl'); self.halo = torus(3.4, 0.03, (-0.5, 0, 0), self.hl, g); self.halo.hide_render = True
    def blink(self, t): set_glow(self.strobe, None, 60 if (t % 1.1) < 0.12 else 0)

def cloud(c, parent, n=7, sz=1.0, seed=0):
    rnd = random.Random(seed); g = group(c, parent, 'cloud')
    for i in range(n):
        r = sz * rnd.uniform(0.45, 0.85)
        sphere(r, (rnd.uniform(-1.2, 1.2) * sz, rnd.uniform(-0.5, 0.5) * sz, rnd.uniform(-0.15, 0.3) * sz), M['cloud'], g, 24)
    return g

def ring(parent, col, name, R=0.8):
    m = glow(col, 0, name); o = torus(R, 0.035, (0, 0, -50), m, parent); o.rotation_mode = 'QUATERNION'; return o, m

def place_ring(o, m, p0, axis, dist, col, strength=30, spread=0.12):
    if dist < 0: o.location = (0, 0, -50); return
    o.location = p0 + axis * dist; o.rotation_quaternion = axis.to_track_quat('Z', 'Y')
    s_ = 1 + spread * dist; o.scale = (s_, s_, s_); set_glow(m, col, strength)

shots = []

# ---------------------------------------------------------------- 0: hook — clouds at night, plane hidden above
s = Shot('s0'); shots.append(s)
with s:
    r0 = group(name='r0')
    cl0 = [cloud((-2.2 + 2.2 * (i % 3) + 0.4 * hs(i), 1.0 + 2.2 * (i // 3), 4.2 + 0.6 * hs(i + 3)), r0, 6, 1.05, i) for i in range(6)]
    pl0 = Plane((-3, 5.0, 8.2), r0, 0.8); pl0.g.rotation_euler = (0.08, 0, 0.35)
    rd0 = Radar((1.3, -1.0, 0), r0, 0.6)
    camera(s, 30, 3.0)
s.labels = [dict(word=1, text='CLOUDS', p=lambda: wpos(cl0[1], (0, -0.6, -0.3)), dx=-160, dy=260, until=W(0, 9)),
            dict(word=7, text='RADAR', p=lambda: rd0.pivot(), dx=-200, dy=200),
            dict(word=11, text='PLANE?', p=lambda: wpos(pl0.g), dx=60, dy=-300)]
def u0(t, d, s=s):
    k = t / d
    pl0.g.location = (-3.0 + 1.1 * t, 5.0, 8.2); pl0.blink(t)
    rd0.aim(wpos(pl0.g))
    set_glow(rd0.rim, CYAN, 8 + 8 * (0.5 + 0.5 * math.sin(t * 6)))
    look(s.cam, (lerp(-0.2, 0.4, ease(k)), lerp(-9.5, -8.6, ease(k)), lerp(0.9, 1.3, ease(k))), (0.0, 2.0, lerp(4.6, 5.4, ease(k))))
s.update = u0

# ---------------------------------------------------------------- 1: own light — spinning antenna sends pulses
s = Shot('s1'); shots.append(s)
with s:
    r1 = group(name='r1'); rd1 = Radar((0, 0, 0), r1)
    rings1 = [ring(r1, CYAN, 'p1_%d' % i) for i in range(5)]
    camera(s, 32, 2.6)
s.labels = [dict(word=6, text='MICROWAVE PULSES', p=lambda: rings1[0][0].location.copy() if rings1[0][0].location.z > -10 else rd1.pivot(), dx=-40, dy=-330),
            dict(word=13, text='SPINNING ANTENNA', p=lambda: wpos(rd1.az, (0.78, 0, 0.6)), dx=60, dy=330)]
def u1(t, d, s=s):
    k = ease(t / d)
    rd1.az.rotation_euler.z = 2.3 + 0.32 * t; rd1.head.rotation_euler.x = 0.32
    bpy.context.view_layer.update(); p0 = rd1.pivot(); ax = rd1.axis()
    t0 = W(1, 5) - 0.2
    for i, (o, m) in enumerate(rings1):
        tt = t - t0 - i * 0.45
        if tt < 0: place_ring(o, m, p0, ax, -1, CYAN); continue
        place_ring(o, m, p0, ax, 0.3 + 3.2 * tt, CYAN, 30 * max(0.2, 1 - tt * 0.3))
    set_glow(rd1.feedM, CYAN, 20 + 40 * (((t - t0) % 0.45) < 0.1 and t > t0))
    look(s.cam, (lerp(-2.6, 2.4, k), lerp(-5.6, -5.4, k), lerp(1.6, 2.4, k)), (0, 0, lerp(2.0, 2.4, k)))
s.update = u1

# ---------------------------------------------------------------- 2: wavelength ≫ droplet — wave passes through cloud
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='r2')
    wave = group((0, 0, 0), r2, 'wave'); wM = glow(AMBER, 16, 'wave')
    lam, amp = 2.0, 0.55; pts = [V(amp * math.sin(z / lam * math.tau), 0, z) for z in [i * 0.09 for i in range(-50, 170)]]
    for a, b in zip(pts[:-1], pts[1:]): tube(a, b, 0.045, wM, wave, 8)
    for z in [i * 0.09 for i in range(-50, 170, 3)]: pass
    rnd = random.Random(4); drops = []
    for i in range(170):
        p = V(rnd.uniform(-1.6, 1.6), rnd.uniform(-1.0, 1.6), rnd.uniform(2.6, 6.8))
        if abs(p.x) < 0.75 and abs(p.y) < 0.25: p.y += 0.6
        drops.append(sphere(0.032, p, M['drop'], r2, 12))
    haze = [cloud((x, 2.6, z), r2, 5, 1.0, 20 + i) for i, (x, z) in enumerate(((-2.0, 3.4), (2.1, 4.6), (-1.6, 6.4), (1.8, 7.2)))]
    rul = group((0.95, -0.2, 3.5), r2, 'ruler'); rM = glow(WHITE, 10, 'ruler')
    tube((0, 0, 0), (0, 0, lam), 0.02, rM, rul, 8); tube((-0.15, 0, 0), (0.15, 0, 0), 0.02, rM, rul, 8); tube((-0.15, 0, lam), (0.15, 0, lam), 0.02, rM, rul, 8)
    big = sphere(0.032, (0, -0.2, 0), M['drop'], r2, 12)
    camera(s, 34, 3.2)
cut2 = W(2, 7) - 0.1
s.labels = [dict(word=4, text='≈10 cm WAVE', p=lambda: wpos(rul, (0, 0, 1.0)), dx=60, dy=-330, until=cut2 + 1.6),
            dict(word=10, text='CLOUD DROPLETS', p=lambda: drops[3].location.copy(), dx=-40, dy=330),
            dict(word=14, text='PASSES THROUGH', p=lambda: V(0, 0, 6.2), dx=0, dy=-380)]
def u2(t, d, s=s):
    wave.location.z = (t * 1.6) % lam
    set_glow(wM, AMBER, 16 + 6 * math.sin(t * 4))
    if t < cut2:
        k = ease(t / cut2); look(s.cam, (lerp(0.6, 0.3, k), lerp(-7.2, -6.4, k), lerp(4.2, 4.4, k)), (0.1, 0.4, 4.6))
    else:
        k = ease((t - cut2) / (d - cut2))
        look(s.cam, (lerp(-2.2, -1.6, k), lerp(-3.6, -3.2, k), lerp(3.0, 3.6, k)), (0.0, 0.6, lerp(4.4, 5.4, k)))
s.update = u2

# ---------------------------------------------------------------- shared big scene: radar on the ground, plane high above, clouds between
def sky_scene(parent, seed=0):
    rd = Radar((0, 0, 0), parent); pl = Plane((1.6, 3.0, 10.5), parent, 0.75); pl.g.rotation_euler = (0, 0, 0.5)
    cls = [cloud((-2.6 + 2.6 * (i % 3) + 0.5 * hs(i + seed), 2.0 + 1.6 * (i // 3), 5.4 + 0.8 * hs(i + 7)), parent, 6, 1.0, i + seed) for i in range(6)]
    return rd, pl, cls

# ---------------------------------------------------------------- 3: short pulse out, then listen for the echo
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='r3'); rd3, pl3, cl3 = sky_scene(r3, 30)
    out3 = [ring(r3, CYAN, 'o3_%d' % i, 0.6) for i in range(3)]
    ech3 = [ring(r3, MAG, 'e3_%d' % i, 0.6) for i in range(3)]
    camera(s, 30, 6.0)
cut3 = CUTS['cut3'] - T['scenes'][3]['start']
D3 = None
s.labels = [dict(word=1, text='PULSE < 2 µs', p=lambda: out3[0][0].location.copy() if out3[0][0].location.z > -10 else rd3.pivot(), dx=-260, dy=40, until=cut3 + 0.6),
            dict(word=12, text='LISTENING', p=lambda: rd3.pivot(), dx=-120, dy=300, **{'from': cut3}),
            dict(word=15, text='ECHO', p=lambda: ech3[0][0].location.copy() if ech3[0][0].location.z > -10 else wpos(pl3.g), dx=250, dy=80, **{'from': cut3})]
def u3(t, d, s=s):
    pl3.blink(t); rd3.aim(wpos(pl3.g)); bpy.context.view_layer.update()
    p0 = rd3.pivot(); tgt = wpos(pl3.g); ax = (tgt - p0).normalized(); L_ = (tgt - p0).length
    hit = cut3 - 0.25; sp = (L_ - 0.4) / (hit - 0.5)
    for i, (o, m) in enumerate(out3):
        tt = t - 0.5 - i * 0.07
        place_ring(o, m, p0, ax, 0.4 + sp * tt if 0 <= tt and 0.4 + sp * tt < L_ - 0.2 else -1, CYAN, 40 - i * 12, 0.06)
    for i, (o, m) in enumerate(ech3):
        tt = t - hit - i * 0.07; dd = L_ - 0.4 - sp * 0.9 * tt
        place_ring(o, m, tgt, -ax, (L_ - dd) if tt >= 0 and dd > 0.5 else -1, MAG, 26 - i * 8, 0.0)
        if tt >= 0 and dd > 0.5: o.location = p0 + ax * dd
    flash = math.exp(-max(0, t - hit) * 4) if t > hit else 0
    set_glow(pl3.hl, MAG, 30 * flash); pl3.halo.hide_render = flash < 0.03
    set_glow(rd3.rim, CYAN, 4 + (26 if t < 0.8 else 0) + (14 * (0.5 + 0.5 * math.sin(t * 9)) if t > cut3 else 0))
    set_glow(rd3.feedM, CYAN, 60 if 0.4 < t < 0.75 else 6)
    k = ease(t / d)
    look(s.cam, (lerp(-6.5, -5.2, k), lerp(-13.5, -12.5, k), lerp(2.6, 3.4, k)), (0.6, 1.4, 5.6))
s.update = u3

# ---------------------------------------------------------------- 4: stopwatch — round trip time → distance
s = Shot('s4'); shots.append(s)
with s:
    r4 = group(name='r4'); rd4, pl4, cl4 = sky_scene(r4, 60)
    ech4 = [ring(r4, MAG, 'e4_%d' % i, 0.6) for i in range(3)]
    sw = group((-2.3, -1.2, 2.6), r4, 'stopwatch')
    cyl(0.75, 0.24, (0, 0, 0), M['steel'], 0.05, sw, rot=(math.pi / 2, 0, 0), verts=56)
    cyl(0.66, 0.05, (0, -0.12, 0), M['dark'], 0.0, sw, rot=(math.pi / 2, 0, 0), verts=56)
    torus(0.7, 0.04, (0, -0.13, 0), M['brass'], sw, rot=(math.pi / 2, 0, 0))
    cyl(0.1, 0.18, (0, 0, 0.86), M['brass'], 0.02, sw, verts=20); cyl(0.16, 0.08, (0, 0, 0.98), M['brass'], 0.02, sw, verts=20)
    tick = glow(WHITE, 8, 'tick')
    for k in range(12): box((0.03, 0.02, 0.11 if k % 3 == 0 else 0.06), (0.56 * math.sin(k / 12 * math.tau), -0.16, 0.56 * math.cos(k / 12 * math.tau)), tick, 0, sw, rot=(0, k / 12 * math.tau, 0))
    hand = group((0, -0.18, 0), sw, 'hand'); box((0.035, 0.02, 0.55), (0, 0, 0.24), glow(AMBER, 30, 'hand'), 0, hand)
    sphere(0.05, (0, -0.19, 0), M['brass'], sw, 12)
    mk = [sphere(0.13, (0, 0, -50), glow(AMBER, 0, 'mk%d' % i), r4, 12) for i in range(8)]
    camera(s, 30, 6.0)
cut5 = CUTS['cut5'] - T['scenes'][4]['start']
s.labels = [dict(word=5, text='SPEED OF LIGHT', p=lambda: ech4[0][0].location.copy() if ech4[0][0].location.z > -10 else rd4.pivot(), dx=260, dy=-60, until=cut5),
            dict(word=10, text='ROUND TRIP', p=lambda: wpos(sw, (0, 0, 0.8)), dx=40, dy=-330, until=cut5),
            dict(word=15, text='150 m PER µs', p=lambda: mk[3].location.copy(), dx=-280, dy=-60, **{'from': cut5})]
def u4(t, d, s=s):
    pl4.blink(t); rd4.aim(wpos(pl4.g)); bpy.context.view_layer.update()
    p0 = rd4.pivot(); tgt = wpos(pl4.g); ax = (tgt - p0).normalized(); L_ = (tgt - p0).length
    ret = W(4, 9); sp = L_ / max(0.8, ret)
    for i, (o, m) in enumerate(ech4):
        tt = t - i * 0.07; dd = L_ - 0.4 - sp * tt
        place_ring(o, m, p0, ax, dd if dd > 0.4 else -1, MAG, 26 - i * 8, 0.0)
    hs_ = min(t, ret + 0.1); hand.rotation_euler = (0, hs_ * 2.4, 0)
    sw.rotation_euler = (0, 0, 0.35 + 0.05 * math.sin(t))
    for i, o in enumerate(mk):
        if t < cut5: o.location = (0, 0, -50); continue
        e = clamp((t - cut5 - i * 0.12) / 0.2, 0, 1); o.location = p0 + ax * (L_ * (i + 1) / 9)
        o.scale = (e, e, e); set_glow(o.material_slots[0].material, AMBER, 50 * e)
    set_glow(rd4.rim, CYAN, 8 + 10 * (0.5 + 0.5 * math.sin(t * 5)))
    if t < cut5:
        k = ease(t / cut5); look(s.cam, (lerp(-4.2, -3.4, k), lerp(-9.5, -8.6, k), lerp(2.2, 2.8, k)), (lerp(-1.2, -0.6, k), 0.4, lerp(4.0, 5.2, k)))
    else:
        k = ease((t - cut5) / (d - cut5)); look(s.cam, (lerp(5.5, 6.2, k), lerp(-12.5, -13.2, k), lerp(3.0, 3.6, k)), (0.6, 1.4, 5.2))
s.update = u4

# ---------------------------------------------------------------- 5: recap / hero — antenna, clouds, plane, sweep
s = Shot('s5'); shots.append(s)
with s:
    r5 = group(name='r5'); rd5, pl5, cl5 = sky_scene(r5, 90)
    out5 = [ring(r5, CYAN, 'o5_%d' % i, 0.6) for i in range(4)]
    camera(s, 30, 4.0)
cut6 = CUTS['cut6'] - T['scenes'][5]['start']
s.labels = [dict(word=1, text='OWN LIGHT', p=lambda: rd5.pivot(), dx=-140, dy=300, until=cut6),
            dict(word=4, text='LONG WAVES', p=lambda: wpos(cl5[1], (0, -0.6, 0)), dx=-150, dy=-200, until=cut6),
            dict(word=10, text='STOPWATCH', p=lambda: wpos(pl5.g), dx=100, dy=-300, until=cut6)]
def u5(t, d, s=s):
    pl5.blink(t); pl5.g.location = (1.6 + 0.25 * t, 3.0, 10.5); rd5.aim(wpos(pl5.g)); bpy.context.view_layer.update()
    p0 = rd5.pivot(); tgt = wpos(pl5.g); ax = (tgt - p0).normalized(); L_ = (tgt - p0).length
    for i, (o, m) in enumerate(out5):
        tt = (t + i * 0.55) % 2.2; dd = 0.4 + tt * L_ / 2.0
        place_ring(o, m, p0, ax, dd if dd < L_ - 0.3 else -1, CYAN, 30, 0.06)
    set_glow(pl5.hl, MAG, 10 + 8 * math.sin(t * 3)); pl5.halo.hide_render = False
    set_glow(rd5.rim, CYAN, 14)
    if t < cut6:
        k = ease(t / cut6); look(s.cam, (lerp(-5.5, -3.0, k), lerp(-12.0, -12.6, k), lerp(2.0, 2.6, k)), (0.5, 1.4, lerp(4.4, 5.2, k)))
    else:
        k = ease((t - cut6) / (d - cut6)); look(s.cam, (lerp(2.0, 1.2, k), lerp(-5.2, -4.6, k), lerp(0.6, 0.9, k)), (0.2, 0.6, lerp(3.2, 4.2, k)))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
if os.environ.get('BUILD_ONLY'): sys.exit(0)
render(shots, T, out_dir=os.path.join(HERE, 'frames'), anchors_dir=os.path.join(HERE, 'anchors'))
