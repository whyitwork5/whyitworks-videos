# Helicopter — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math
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

M = dict(
    steel=metal((0.72, 0.74, 0.78), 0.22, 'steel'),
    chrome=metal((0.9, 0.9, 0.92), 0.08, 'chrome'),
    brass=metal((0.95, 0.68, 0.32), 0.25, 'brass'),
    dark=paint((0.03, 0.03, 0.038), 0.35, 0.4, 0.7, 'dark'),
    grey=paint((0.16, 0.17, 0.19), 0.4, 0.5, 0.6, 'grey'),
    white=paint((0.80, 0.82, 0.86), 0.25, 0.1, 0.9, 'white'),
    body=paint((0.02, 0.16, 0.34), 0.18, 0.55, 1.0, 'body'),
    body2=paint((0.015, 0.08, 0.18), 0.22, 0.55, 1.0, 'body2'),
    blade=paint((0.06, 0.065, 0.075), 0.3, 0.3, 0.8, 'blade'),
    canopy=glass((0.45, 0.75, 0.95), 0.02, 1.0, 'canopy'),
    rubber=paint((0.02, 0.02, 0.02), 0.7, 0.0, 0.0, 'rubber'),
    wing=paint((0.75, 0.77, 0.8), 0.2, 0.6, 1.0, 'wing'),
)

def vis(g, on):
    for o in [g] + list(g.children_recursive): o.hide_render = not on

def airfoil(c, n=14, t=0.12, camber=0.035):
    up, lo = [], []
    for k in range(n + 1):
        x = (1 - math.cos(k / n * PI)) / 2
        yt = 5 * t * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        yc = camber * 4 * x * (1 - x)
        u = (0.5 - x) * c            # leading edge at +u
        up.append((u, (yc + yt) * c)); lo.append((u, (yc - yt) * c))
    pts = up + lo[::-1][1:-1]
    return pts

def place_tube(o, a, b):
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'
    d = b - a; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (1, 1, max(d.length, 1e-3))

def arrow(col, strength, parent=None, name='arr', r=0.06):
    g = group((0, 0, -50), parent, name); m = glow(col, strength, name + 'm')
    cyl(r, 0.8, (0, 0, 0.4), m, 0, g, verts=16); cone(r * 2.6, 0.0, 0.3, (0, 0, 0.95), m, 0, g, verts=20)
    return g, m

def aim(g, a, d, length):
    g.location = a; g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = d.normalized().to_track_quat('Z', 'Y')
    g.scale = (1, 1, max(length, 1e-3) / 1.1)

def arc_arrow(R, a0, a1, col, strength, parent, z=0, r=0.035, name='arc'):
    g = group((0, 0, z), parent, name); m = glow(col, strength, name + 'm'); n = 18
    pts = [V(R * math.cos(a0 + (a1 - a0) * k / n), R * math.sin(a0 + (a1 - a0) * k / n), 0) for k in range(n + 1)]
    for k in range(n): tube(pts[k], pts[k + 1], r, m, g, 10)
    dirv = (pts[-1] - pts[-2]).normalized()
    hc = cone(r * 3.2, 0.0, 0.3, pts[-1] + dirv * 0.15, m, 0, g, verts=16)
    hc.rotation_mode = 'QUATERNION'; hc.rotation_quaternion = dirv.to_track_quat('Z', 'Y')
    return g, m

# ---------------------------------------------------------------- rotor head with swashplate (generic)
class RotorHead:
    def __init__(self, loc, parent=None, L=3.2, chord=0.3, detail=True, nb=4, lr=0.022):
        self.g = group(loc, parent, 'rh'); g = self.g; self.nb = nb; self.detail = detail
        cyl(0.09, 1.1, (0, 0, -0.55), M['chrome'], 0.01, g, verts=24)                  # mast
        self.zp0 = -0.62
        self.tg = group((0, 0, self.zp0), g, 'tilt')                                      # swashplate (non-rotating)
        cyl(0.42, 0.07, (0, 0, 0), M['grey'], 0.02, self.tg, verts=56)
        for k in range(12):
            a = k / 12 * math.tau; sphere(0.022, (0.38 * math.cos(a), 0.38 * math.sin(a), 0.04), M['steel'], self.tg, 8)
        self.bearM = glow(CYAN, 6, 'bear'); torus(0.35, 0.018, (0, 0, 0.05), self.bearM, self.tg, seg=64, rseg=8)
        self.up = group((0, 0, 0.09), self.tg, 'up')                                       # rotating plate
        cyl(0.33, 0.06, (0, 0, 0), M['steel'], 0.02, self.up, verts=56)
        cyl(0.16, 0.12, (0, 0, 0.03), M['brass'], 0.02, self.up, verts=32)
        self.lugs, self.grips, self.horns, self.tips, self.tipM = [], [], [], [], []
        self.disc = group((0, 0, 0), g, 'disc')
        self.hub = group((0, 0, 0), self.disc, 'hub')
        cyl(0.22, 0.22, (0, 0, 0), M['steel'], 0.03, self.hub, verts=40)
        cyl(0.14, 0.1, (0, 0, 0.15), M['brass'], 0.02, self.hub, verts=32)
        cyl(0.06, 0.08, (0, 0, 0.23), self.bearM, 0, self.hub, verts=16)
        for k in range(8):
            a = k / 8 * math.tau; sphere(0.025, (0.17 * math.cos(a), 0.17 * math.sin(a), 0.12), M['chrome'], self.hub, 8)
        prof = airfoil(chord)
        for i in range(nb):
            a = i / nb * math.tau
            arm = group((0, 0, 0), self.hub, 'arm'); arm.rotation_euler.z = a
            box((0.5, 0.17, 0.13), (0.22, 0, 0), M['steel'], 0.03, arm)
            grip = group((0.44, 0, 0), arm, 'grip'); self.grips.append(grip)
            cyl(0.085, 0.36, (0.12, 0, 0), M['brass'], 0.02, grip, rot=(0, PI / 2, 0), verts=24)
            for x in (0.0, 0.24): torus(0.088, 0.012, (x, 0, 0), M['steel'], grip, rot=(0, PI / 2, 0), seg=24, rseg=6)
            box((0.07, 0.22, 0.05), (0, 0.11, 0), M['steel'], 0.012, grip)              # pitch horn
            hp = group((0, 0.2, 0), grip, 'horn'); self.horns.append(hp)
            span = L - 0.75
            extrude(prof, span, M['blade'], loc=(0.3 + span / 2, 0, 0), bevel=0.004, parent=grip, rot=(0, 0, PI / 2))
            box((0.32, chord * 0.75, 0.07), (0.36, 0, 0), M['grey'], 0.02, grip)         # root cuff
            tm = glow(AMBER, 14, 'tip%d' % i); self.tipM.append(tm)
            box((0.22, chord * 0.92, 0.045), (L - 0.45 + 0.11, 0, 0.0), tm, 0.012, grip)
            tp = group((L - 0.35, 0, 0), grip, 'tp'); self.tips.append(tp)
            # matching lug on the rotating plate
            lx, ly = 0.44 * math.cos(a) - 0.2 * math.sin(a), 0.44 * math.sin(a) + 0.2 * math.cos(a)
            lg = group((lx * 0.72, ly * 0.72, 0.03), self.up, 'lug'); self.lugs.append(lg)
            box((0.08, 0.08, 0.06), (0, 0, 0), M['steel'], 0.01, lg)
        self.links = [tube((0, 0, 0), (0, 0, 1), lr, M['chrome'], None, 10) for _ in range(nb)]
        self.servos = []
        if detail:
            box((1.2, 1.0, 0.45), (0, 0, -1.4), M['grey'], 0.1, g)                       # gearbox
            box((1.0, 0.8, 0.12), (0, 0, -1.12), M['steel'], 0.04, g)
            for k in range(10):
                a = k / 10 * math.tau; sphere(0.03, (0.45 * math.cos(a), 0.4 * math.sin(a), -1.06), M['chrome'], g, 8)
            for sx in (-1, 1):
                for k in range(4): box((0.04, 0.85, 0.36), (sx * (0.62 + 0.0), 0, -1.4), M['dark'], 0.01, g) if k == 0 else None
                for k in range(5): box((0.03, 0.06, 0.3), (sx * 0.64, -0.3 + k * 0.15, -1.4), M['steel'], 0.01, g)
            self.servoM = glow(AMBER, 10, 'servo')
            for k in range(3):
                a = k / 3 * math.tau + PI / 6
                bx, by = 0.42 * math.cos(a), 0.42 * math.sin(a)
                cyl(0.065, 0.3, (bx, by, -0.95), M['white'], 0.02, g, verts=20)
                torus(0.068, 0.012, (bx, by, -0.86), self.servoM, g, seg=24, rseg=6)
                att = group((bx, by, -0.02), self.tg, 'att')
                rod = tube((0, 0, 0), (0, 0, 1), 0.03, M['chrome'], None, 12)
                self.servos.append((group((bx, by, -0.8), g, 'sb'), att, rod))
    def all_objs(self):
        return [self.g] + self.links + [r for _, _, r in self.servos]
    def set_vis(self, on):
        vis(self.g, on)
        for o in self.links + [r for _, _, r in self.servos]: o.hide_render = not on
    def update(self, psi, coll=0.0, tx=0.0, ty=0.0, base=0.1, gain=1.0):
        self.hub.rotation_euler.z = psi; self.up.rotation_euler.z = psi
        self.tg.location.z = self.zp0 + coll; self.tg.rotation_euler = (tx, ty, 0)
        bpy.context.view_layer.update()
        inv = self.g.matrix_world.inverted(); th = []
        for i in range(self.nb):
            z = (inv @ self.lugs[i].matrix_world.translation).z - (self.zp0 + 0.12)
            th.append(base + math.asin(clamp(z * gain / 0.2, -0.9, 0.9)))
            self.grips[i].rotation_euler.x = th[-1]
            k = clamp((th[-1] - base) / 0.35 + 0.5, 0, 1)
            set_glow(self.tipM[i], mix_col(CYAN, AMBER, k), 10 + 18 * abs(th[-1] - base) / 0.3)
        bpy.context.view_layer.update()
        for i in range(self.nb):
            place_tube(self.links[i], self.lugs[i].matrix_world.translation.copy(), self.horns[i].matrix_world.translation.copy())
        for b_, att, rod in self.servos: place_tube(rod, b_.matrix_world.translation.copy(), att.matrix_world.translation.copy())
        return th

# ---------------------------------------------------------------- generic light helicopter (no markings)
class Heli:
    def __init__(self, loc, parent=None, scale=1.0, R=3.2):
        self.g = group(loc, parent, 'heli'); g = self.g; g.scale = (scale,) * 3; self.R = R
        self.body = b = group((0, 0, 0), g, 'body')
        cab = sphere(1.0, (0.35, 0, 1.35), M['body'], b, 64); cab.scale = (1.45, 0.82, 0.85)
        can = sphere(1.0, (1.05, 0, 1.52), M['canopy'], b, 64); can.scale = (0.86, 0.74, 0.66)
        box((0.05, 1.3, 0.05), (1.05, 0, 2.05), M['dark'], 0.02, b)                       # canopy frame
        tube((1.05, 0, 2.15), (1.85, 0, 1.45), 0.03, M['dark'], b, 10)
        self.beltM = glow(AMBER, 14, 'belt')
        bl = torus(1.0, 0.02, (0.35, 0, 1.1), self.beltM, b, seg=96, rseg=8); bl.scale = (1.392, 0.788, 1)
        # door outline seams + handles
        for sy in (-1, 1):
            box((0.03, 0.02, 0.7), (-0.25, sy * 0.79, 1.45), M['dark'], 0.0, b)
            box((0.12, 0.03, 0.03), (-0.05, sy * 0.8, 1.45), M['chrome'], 0.01, b)
            box((0.5, 0.03, 0.04), (-0.55, sy * 0.71, 0.78), M['dark'], 0.0, b)
        # engine cowling with intakes
        box((1.5, 0.95, 0.5), (-0.35, 0, 2.15), M['white'], 0.18, b)
        box((1.2, 0.8, 0.12), (-0.35, 0, 2.43), M['grey'], 0.05, b)
        for sy in (-1, 1):
            box((0.4, 0.05, 0.26), (0.15, sy * 0.47, 2.15), M['dark'], 0.03, b)
            for k in range(4): box((0.36, 0.06, 0.02), (0.15, sy * 0.48, 2.06 + k * 0.06), M['steel'], 0.005, b)
            for k in range(3): sphere(0.022, (-0.9 + k * 0.4, sy * 0.48, 2.36), M['chrome'], b, 8)
        cyl(0.17, 0.4, (-1.15, 0, 2.15), M['steel'], 0.02, b, rot=(0, PI / 2, 0), verts=28)
        self.exM = glow(AMBER, 20, 'exh'); cyl(0.12, 0.05, (-1.36, 0, 2.15), self.exM, 0, b, rot=(0, PI / 2, 0), verts=24)
        cone(0.34, 0.14, 0.35, (0, 0, 2.6), M['white'], 0, b, verts=32)                  # mast fairing
        # tail boom with glowing rings, fin, stabilizer
        cone(0.3, 0.11, 3.6, (-2.55, 0, 1.55), M['body2'], 0, b, rot=(0, -PI / 2, 0), verts=40)
        rgM = glow(CYAN, 10, 'ring')
        for x in (-1.6, -2.4, -3.2):
            rr = 0.3 + (0.11 - 0.3) * ((-0.75 - x) / 3.6)
            torus(rr + 0.008, 0.016, (x, 0, 1.55), rgM, b, rot=(0, PI / 2, 0), seg=40, rseg=6)
        extrude([(-0.45, -0.05), (0.22, -0.05), (0.02, 1.1), (-0.6, 1.15)], 0.07, M['body'], loc=(-4.25, 0, 1.6), bevel=0.02, parent=b)
        extrude([(-0.3, 0.05), (0.12, 0.05), (0.02, -0.45), (-0.35, -0.5)], 0.06, M['body'], loc=(-4.25, 0, 1.55), bevel=0.02, parent=b)
        box((0.45, 1.5, 0.05), (-3.5, 0, 1.5), M['body'], 0.02, b)
        for sy in (-1, 1): box((0.35, 0.04, 0.32), (-3.5, sy * 0.76, 1.55), M['body'], 0.015, b)
        sphere(0.05, (-3.5, 0.8, 1.72), glow(RED, 40, 'navr'), b, 12)
        sphere(0.05, (-3.5, -0.8, 1.72), glow(GREEN, 40, 'navg'), b, 12)
        self.beacon = glow(MAG, 30, 'bcn'); sphere(0.06, (-0.9, 0, 2.5), self.beacon, b, 12); sphere(0.06, (0.3, 0, 0.47), self.beacon, b, 12)
        # tail rotor (axis along Y, on the +Y side)
        box((0.32, 0.22, 0.26), (-4.35, 0.04, 2.25), M['grey'], 0.05, b)
        self.tr = group((-4.42, 0.22, 2.25), b, 'tr')
        cyl(0.08, 0.12, (0, 0, 0), M['steel'], 0.02, self.tr, rot=(PI / 2, 0, 0), verts=20)
        for k in range(2):
            bb = box((0.08, 0.025, 0.55), (0, 0, 0.3 * (1 if k == 0 else -1)), M['blade'], 0.01, self.tr)
        self.trM = glow(AMBER, 0, 'trM')
        for k in (-1, 1): box((0.085, 0.03, 0.08), (0, 0, k * 0.6), self.trM, 0.01, self.tr)
        self.trDisc = glow(AMBER, 0, 'trD'); torus(0.62, 0.012, (-4.42, 0.25, 2.25), self.trDisc, b, rot=(PI / 2, 0, 0), seg=48, rseg=6)
        # skids
        for sy in (-1, 1):
            tube((-1.3, sy * 0.75, 0.08), (1.25, sy * 0.75, 0.08), 0.05, M['steel'], b, 14)
            tube((1.25, sy * 0.75, 0.08), (1.55, sy * 0.75, 0.32), 0.05, M['steel'], b, 14)
            tube((0.85, sy * 0.75, 0.08), (0.7, sy * 0.45, 0.62), 0.04, M['steel'], b, 12)
            tube((-0.7, sy * 0.75, 0.08), (-0.6, sy * 0.45, 0.62), 0.04, M['steel'], b, 12)
            box((0.3, 0.12, 0.03), (0.2, sy * 0.72, 0.36), M['steel'], 0.01, b)
        # main rotor
        self.rh = RotorHead((0, 0, 3.0), b, L=R, chord=0.3, detail=False, lr=0.018 * scale)
        self.discM = glow(CYAN, 0.35, 'disc'); set_alpha(self.discM, 0.07)
        d = cyl(R, 0.01, (0, 0, 0.0), self.discM, 0, self.rh.disc, verts=96); d.visible_shadow = False
    def update(self, t, psi=None, coll=0.03, tilt=0.0, yaw=0.0, pitch=0.0, trs=0.0, trw=9.0):
        self.body.rotation_euler = (0, pitch, yaw)
        self.rh.disc.rotation_euler = (0, tilt, 0)
        th = self.rh.update(6.0 * t if psi is None else psi, coll, 0, tilt * 0.6)
        self.tr.rotation_euler.y = trw * t
        set_glow(self.trM, AMBER, trs); set_glow(self.trDisc, AMBER, trs * 0.4)
        set_glow(self.beacon, MAG, 70 if (t % 1.0) < 0.12 else 4)
        return th
    def hub(self): return wpos(self.rh.hub)
    def tail(self): return wpos(self.tr)
    def set_vis(self, on):
        vis(self.g, on)
        for o in self.rh.links: o.hide_render = not on

def downwash(parent, n=4, col=CYAN, name='dw'):
    out = []
    for i in range(n):
        m = glow(col, 0, '%s%d' % (name, i)); o = torus(1.0, 0.025, (0, 0, -50), m, parent, seg=72, rseg=6); out.append((o, m))
    return out

def anim_downwash(rings, t, c, col=CYAN, amp=6, period=1.4):
    for i, (o, m) in enumerate(rings):
        f = ((t / period) + i / len(rings)) % 1.0
        o.location = (c.x, c.y, 0.03); r = 0.8 + 3.2 * f; o.scale = (r, r, 1); set_glow(m, col, amp * (1 - f))

shots = []

# ---------------------------------------------------------------- 0: hook — helicopter hanging in the air
s = Shot('s0'); shots.append(s)
with s:
    r0 = group(name='r0')
    h0 = Heli((0, 0, 1.4), r0, 1.0)
    dw0 = downwash(r0)
    camera(s, 24, 3.0)
s.labels = [dict(word=1, text='NO WINGS?', p=lambda: wpos(h0.rh.tips[0]), dx=-160, dy=-260, until=W(0, 4)),
            dict(word=4, text='NO RUNWAY', p=lambda: V(0, 0, 0.0), dx=200, dy=190)]
def u0(t, d, s=s):
    k = ease(t / d)
    h0.g.location.z = 1.4 + 0.08 * math.sin(t * 2.2)
    h0.update(t, yaw=0.25)
    anim_downwash(dw0, t, V(0, 0, 0))
    look(s.cam, (lerp(5.2, 3.0, k), lerp(-9.5, -10.8, k), lerp(0.9, 1.6, k)), (-0.3, 0, lerp(2.4, 2.2, k)), focus=None)
s.update = u0

# ---------------------------------------------------------------- 1: rotor blades are wings → airfoil cross-section
s = Shot('s1'); shots.append(s)
with s:
    r1 = group(name='r1')
    h1 = Heli((0, 0, 1.2), r1, 1.0)
    af = group((0, 0, 3.0), r1, 'af'); af.rotation_euler = (0.1, 0, 0)
    extrude(airfoil(2.6), 7.0, M['wing'], loc=(0, 0, 0), bevel=0.01, parent=af, rot=(0, 0, PI / 2))
    afM = glow(AMBER, 16, 'afedge')
    for x in (-3.0, -1.0, 1.0, 3.0): extrude(airfoil(2.64), 0.05, afM, loc=(x, 0, 0), bevel=0.0, parent=af, rot=(0, 0, PI / 2))
    tube((3.55, 0, 0), (2.8, 0, 0), 0.08, M['steel'], af, 16)
    UP1 = [0.3, 0.6, 0.95, 1.35]; LO1 = [-0.02, -0.25, -0.5, -0.8]
    lines1 = []
    for z0 in UP1 + LO1:
        col = CYAN if z0 > 0 else AMBER
        dots = [sphere(0.06, (0, 0, -50), glow(col, 22, 'd'), r1, 12) for _ in range(5)]
        lm = glow(col, 2.5, 'ln')
        pts = []
        for k in range(25):
            y = 4.2 - k * 0.35; pts.append(V(3.9, y, 0))
        segs = [tube((0, 0, 0), (0, 0, 1), 0.012, lm, r1, 6) for _ in range(24)]
        lines1.append((z0, dots, segs, pts))
    lift1, liftM1 = arrow(AMBER, 30, r1, 'lift1', r=0.12)
    camera(s, 30, 3.5)
cut1 = W(1, 6) - 0.1
def flowz(z0, y):
    bump = (0.38 if z0 > 0 else 0.0) * math.exp(-(y / 1.3) ** 2) / (0.6 + abs(z0))
    down = -0.4 / (1 + math.exp(y * 1.6)) * (1.2 / (0.8 + abs(z0)))
    return 3.0 + z0 + bump * 1.4 + down
s.labels = [dict(word=1, text='ROTOR BLADE', p=lambda: wpos(h1.rh.tips[1]), dx=-120, dy=-300, until=cut1),
            dict(word=8, text='AIRFOIL', p=lambda: wpos(af, (3.5, -0.4, 0.15)), dx=-200, dy=330, **{'from': cut1}),
            dict(word=12, text='LIFT', p=lambda: lift1.location + V(0, 0, 2.2), dx=220, dy=-120, **{'from': cut1})]
def u1(t, d, s=s):
    near = t >= cut1
    h1.set_vis(not near); vis(af, near); vis(lift1, near)
    for z0, dots, segs, pts in lines1:
        for o in dots + segs: o.hide_render = not near
    if not near:
        k = ease(t / cut1)
        h1.update(t, yaw=0.5)
        s.cam.data.lens = 30; look(s.cam, (lerp(4.5, 2.5, k), lerp(-7.0, -6.0, k), lerp(6.8, 6.2, k)), (0.4, 0.0, lerp(3.4, 3.8, k)))
    else:
        tl = t - cut1; k = ease(tl / (d - cut1))
        for z0, dots, segs, pts in lines1:
            P = [V(3.9, p.y, flowz(z0, p.y)) for p in pts]
            for j, o in enumerate(segs): place_tube(o, P[j], P[j + 1])
            v = 3.2 if z0 > 0 else 2.2
            for j, o in enumerate(dots):
                y = 4.2 - ((tl * v + j / 5 * 8.4) % 8.4); o.location = (3.9, y, flowz(z0, y))
        g = eo(clamp((t - W(1, 12) + 0.2) / 0.8, 0, 1))
        if g > 0.01: aim(lift1, V(3.7, 0.1, 3.3), V(0, 0, 1), 2.4 * g); set_glow(liftM1, AMBER, 4.5)
        else: lift1.location = (0, 0, -50)
        s.cam.data.lens = 22; look(s.cam, (lerp(8.6, 8.1, k), lerp(-0.8, -0.3, k), lerp(3.05, 3.15, k)), (3.2, 0.0, lerp(3.05, 3.25, k)))
s.update = u1

# ---------------------------------------------------------------- 2: collective — swashplate rises, all blades twist → climb
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='r2')
    rh2 = RotorHead((0, 0, 2.4), r2, L=3.2, chord=0.3, detail=True)
    upA = [arrow(AMBER, 0, r2, 'pa%d' % i, r=0.035) for i in range(2)]
    h2 = Heli((0, 0, 1.0), r2, 1.0)
    dw2 = downwash(r2)
    lift2, liftM2 = arrow(AMBER, 4.5, r2, 'lift2', r=0.12)
    camera(s, 30, 2.4)
cut2 = W(2, 10) - 0.12
s.labels = [dict(word=2, text='COLLECTIVE', p=lambda: wpos(rh2.tg, (0.42, 0, 0)), dx=-280, dy=200, until=cut2),
            dict(word=5, text='EVERY BLADE: MORE PITCH', p=lambda: wpos(rh2.grips[0], (0.9, 0, 0)), dx=-180, dy=-300, until=cut2),
            dict(word=11, text='MORE LIFT', p=lambda: h2.hub() + V(0, 0, 1.6), dx=-240, dy=-140, **{'from': cut2})]
def u2(t, d, s=s):
    near = t < cut2
    rh2.set_vis(near); h2.set_vis(not near); vis(lift2, not near)
    for g_, m_ in upA: vis(g_, near)
    for o, m in dw2: o.hide_render = near
    if near:
        c = 0.075 * ease(clamp((t - W(2, 2) + 0.1) / (W(2, 8) - W(2, 2)), 0, 1))
        rh2.update(1.3 * t, coll=c, base=0.04, gain=1.0)
        bpy.context.view_layer.update()
        for i, (g_, m_) in enumerate(upA):
            a = wpos(rh2.tg, (0.0, (-1 if i else 1) * 0.55, -0.05)); aim(g_, a, V(0, 0, 1), 0.2 + 0.6 * c / 0.075)
            set_glow(m_, AMBER, 4.5 * min(1, c / 0.02))
        k = ease(t / cut2)
        look(s.cam, (lerp(2.6, 1.8, k), lerp(-3.4, -3.0, k), lerp(2.9, 2.7, k)), (0.3, 0.1, lerp(2.0, 2.1, k)), focus=None)
    else:
        tl = t - cut2; dd = d - cut2; k = ease(tl / dd)
        h2.g.location.z = 1.0 + 2.2 * ease(clamp(tl / dd, 0, 1))
        h2.update(t, coll=0.07, yaw=-0.4)
        anim_downwash(dw2, t, V(0, 0, 0), amp=9, period=0.9)
        bpy.context.view_layer.update()
        aim(lift2, h2.hub() + V(0, 0, 0.3), V(0, 0, 1), 1.8 * eo(clamp(tl / 0.6, 0, 1)))
        look(s.cam, (lerp(4.0, 4.6, k), lerp(-10.5, -11.0, k), lerp(1.0, 2.0, k)), (0, 0, lerp(2.6, 4.2, k)))
s.update = u2

# ---------------------------------------------------------------- 3: cyclic — tilted swashplate, pitch varies around → disc tilts, flies forward
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='r3')
    rh3 = RotorHead((0, 0, 2.4), r3, L=3.2, chord=0.3, detail=True)
    h3 = Heli((0, 0, 1.6), r3, 1.0)
    lift3, liftM3 = arrow(AMBER, 30, r3, 'lift3', r=0.11)
    fwd3, fwdM3 = arrow(CYAN, 4.5, r3, 'fwd3', r=0.09)
    camera(s, 30, 2.4)
cut3 = loc_cut('cut3', 3)
s.labels = [dict(word=1, text='CYCLIC TILTS THE PLATE', p=lambda: wpos(rh3.tg, (0.42, 0, 0)), dx=-300, dy=230, until=cut3),
            dict(word=8, text='PITCH CHANGES ROUND THE CIRCLE', p=lambda: wpos(rh3.tips[0]), dx=-80, dy=-260, until=cut3),
            dict(word=16, text='DISC TILTS', p=lambda: h3.hub() + V(0, 0, 0.2), dx=-280, dy=-280, **{'from': cut3}),
            dict(word=24, text='FORWARD', p=lambda: fwd3.location + V(1.4, 0, 0), dx=60, dy=200, **{'from': cut3})]
def u3(t, d, s=s):
    near = t < cut3
    rh3.set_vis(near); h3.set_vis(not near); vis(lift3, not near); vis(fwd3, not near)
    if near:
        g = ease(clamp((t - W(3, 1) + 0.1) / 1.2, 0, 1))
        rh3.update(1.5 * t, coll=0.03, tx=0.0, ty=0.2 * g, base=0.12, gain=1.2)
        k = ease(t / cut3)
        look(s.cam, (lerp(-1.2, 1.4, k), lerp(-3.6, -3.4, k), lerp(3.4, 3.1, k)), (0.2, 0.2, 2.0), focus=None)
    else:
        tl = t - cut3; dd = d - cut3; k = ease(tl / dd); g = ease(clamp(tl / 1.2, 0, 1))
        x = 0.9 * max(0, tl - 0.6) ** 2
        h3.g.location = (x, 0, 1.6)
        h3.update(t, coll=0.04, tilt=0.2 * g, pitch=0.12 * g)
        bpy.context.view_layer.update()
        hb = h3.hub(); n = (h3.rh.disc.matrix_world.to_3x3() @ V(0, 0, 1)).normalized()
        aim(lift3, hb + n * 0.3, n, 2.0); set_glow(liftM3, AMBER, 4.5)
        gf = eo(clamp((tl - 0.8) / 0.8, 0, 1))
        if gf > 0.01: aim(fwd3, V(x + 1.0, -0.3, 0.55), V(1, 0, 0), 1.3 * gf)
        else: fwd3.location = (0, 0, -50)
        look(s.cam, (x + lerp(1.0, 2.4, k), lerp(-10.8, -11.4, k), lerp(2.6, 3.0, k)), (x + 0.9, 0, 2.2))
s.update = u3

# ---------------------------------------------------------------- 4: torque — body wants to spin the other way; tail rotor pushes back
s = Shot('s4'); shots.append(s)
with s:
    r4 = group(name='r4')
    h4 = Heli((0, 0, 1.2), r4, 1.0)
    rot4, rotM4 = arc_arrow(1.5, 0.3, 2.4, CYAN, 0, h4.rh.g, z=0.75, r=0.04, name='rotarc')
    bod4, bodM4 = arc_arrow(2.6, -2.0, -0.6, MAG, 0, r4, z=0.4, r=0.05, name='bodarc')
    bod4.rotation_euler.z = PI
    push4, pushM4 = arrow(AMBER, 4.5, r4, 'push4', r=0.09)
    camera(s, 26, 4.0)
cut4 = loc_cut('cut5', 4)
s.labels = [dict(word=3, text='ROTOR SPINS', p=lambda: wpos(rot4, (1.5 * math.cos(1.4), 1.5 * math.sin(1.4), 0)), dx=-200, dy=-260, until=cut4),
            dict(word=8, text='BODY TWISTS BACK', p=lambda: wpos(bod4, (2.6 * math.cos(-1.3), 2.6 * math.sin(-1.3), 0)), dx=-120, dy=250, until=cut4),
            dict(word=15, text='TAIL ROTOR', p=lambda: h4.tail(), dx=-200, dy=-260, **{'from': cut4}),
            dict(word=17, text='PUSH', p=lambda: push4.location + V(0, 0, 0), dx=220, dy=180, **{'from': cut4})]
def u4(t, d, s=s):
    a = ease(clamp(t / cut4, 0, 1)); b = ease(clamp((t - cut4 - 0.3) / 1.2, 0, 1))
    yaw = -0.55 * a + 0.45 * b
    on = t >= cut4
    h4.update(t, yaw=yaw, trs=(30 if on else 0), trw=(14 if on else 0))
    set_glow(rotM4, CYAN, 22 * eo(clamp((t - W(4, 1)) / 0.4, 0, 1)) * (1 - 0.6 * b))
    set_glow(bodM4, MAG, 25 * eo(clamp((t - W(4, 7)) / 0.4, 0, 1)) * (1 - b))
    vis(bod4, b < 0.98)
    rot4.rotation_euler.z = 1.2 * t
    if on:
        bpy.context.view_layer.update()
        tp = h4.tail(); dirv = h4.body.matrix_world.to_3x3() @ V(0, -1, 0)
        aim(push4, tp + dirv.normalized() * 0.25, dirv, 1.6 * eo(clamp((t - cut4) / 0.5, 0, 1)))
    else: push4.location = (0, 0, -50)
    k = ease(t / d)
    look(s.cam, (lerp(5.5, 4.0, k), lerp(-8.5, -9.5, k), lerp(9.0, 8.0, k)), (-1.2, 0, 1.4))
s.update = u4

# ---------------------------------------------------------------- 5: pedals vary the tail push → nose turns; hero
s = Shot('s5'); shots.append(s)
with s:
    r5 = group(name='r5')
    h5 = Heli((0, 0, 1.4), r5, 1.0)
    push5, pushM5 = arrow(AMBER, 4.5, r5, 'push5', r=0.09)
    nose5, noseM5 = arc_arrow(2.6, -0.2, 0.9, CYAN, 0, r5, z=1.4, r=0.045, name='nosearc')
    dw5 = downwash(r5)
    camera(s, 26, 3.5)
cut5 = loc_cut('cut6', 5)
s.labels = [dict(word=0, text='PEDALS', p=lambda: h5.tail(), dx=-260, dy=-240, until=cut5),
            dict(word=6, text='NOSE TURNS', p=lambda: wpos(h5.body, (1.9, 0, 1.4)), dx=160, dy=-280, until=cut5)]
def u5(t, d, s=s):
    hero = t >= cut5
    if not hero:
        g = ease(clamp((t - W(5, 1)) / 1.6, 0, 1)); yaw = 0.7 * g
        h5.update(t, yaw=yaw, trs=30 + 50 * g, trw=14)
        bpy.context.view_layer.update()
        tp = h5.tail(); dirv = h5.body.matrix_world.to_3x3() @ V(0, -1, 0)
        aim(push5, tp + dirv.normalized() * 0.25, dirv, 1.2 + 1.2 * g)
        set_glow(noseM5, CYAN, 25 * eo(clamp((t - W(5, 5)) / 0.4, 0, 1))); vis(nose5, True)
        for o, m in dw5: o.hide_render = True
        k = ease(t / cut5)
        look(s.cam, (lerp(6.5, 5.6, k), lerp(-6.0, -7.0, k), lerp(7.5, 7.0, k)), (-0.6, 0, 1.6))
    else:
        tl = t - cut5; k = ease(tl / (d - cut5))
        push5.location = (0, 0, -50); vis(nose5, False)
        for o, m in dw5: o.hide_render = False
        h5.g.location.z = 1.6 + 0.08 * math.sin(t * 2.2)
        h5.update(t, yaw=-0.35, trs=30, trw=14)
        set_glow(h5.beltM, AMBER, 24)
        anim_downwash(dw5, t, V(0, 0, 0), amp=8)
        look(s.cam, (lerp(5.6, 3.2, k), lerp(-7.6, -8.8, k), lerp(0.7, 0.9, k)), (0, 0, 2.2))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
if os.environ.get('BUILD_ONLY'): sys.exit(0)
render(shots, T, out_dir=os.path.join(HERE, 'frames'), anchors_dir=os.path.join(HERE, 'anchors'))
