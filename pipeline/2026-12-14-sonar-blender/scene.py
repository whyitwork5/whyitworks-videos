# Sonar — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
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

for _l in env['lights'].values():
    try: _l.visible_camera = False
    except Exception: pass

M = dict(
    steel=metal((0.72, 0.74, 0.78), 0.22, 'steel'),
    chrome=metal((0.9, 0.9, 0.92), 0.08, 'chrome'),
    brass=metal((0.95, 0.68, 0.32), 0.22, 'brass'),
    dark=paint((0.02, 0.02, 0.026), 0.35, 0.4, 0.7, 'dark'),
    grey=paint((0.16, 0.17, 0.19), 0.4, 0.5, 0.6, 'grey'),
    white=paint((0.80, 0.82, 0.86), 0.25, 0.1, 0.9, 'white'),
    hullD=paint((0.05, 0.06, 0.075), 0.28, 0.55, 1.0, 'hullD'),     # target sub: dark gunmetal
    deckD=paint((0.025, 0.03, 0.04), 0.4, 0.5, 0.8, 'deckD'),
    hullL=paint((0.42, 0.46, 0.52), 0.22, 0.5, 1.0, 'hullL'),       # hunter sub: light steel blue-grey
    deckL=paint((0.20, 0.23, 0.27), 0.35, 0.5, 0.8, 'deckL'),
    rubber=paint((0.02, 0.02, 0.02), 0.7, 0.0, 0.0, 'rubber'),
)

def vis(g, on):
    for o in [g] + list(g.children_recursive): o.hide_render = not on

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

# ---------------------------------------------------------------- generic submarine (no markings), axis +X = bow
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

# ---------------------------------------------------------------- expanding sound rings
def rings(n, parent, col, name, vertical=False, tube_r=0.012):
    out = []
    for i in range(n):
        m = glow(col, 0, '%s%d' % (name, i))
        o = torus(1.0, tube_r, (0, 0, -50), m, parent, rot=((PI / 2, 0, 0) if vertical else (0, 0, 0)), seg=96, rseg=6)
        o.visible_shadow = False; out.append((o, m))
    return out

def set_ring(rm, c, r, strength, col):
    o, m = rm
    if strength <= 0.02 or r <= 0.02: o.location = (0, 0, -50); return
    o.location = c; o.scale = (r, r, 1); set_glow(m, col, strength)

def hide_rings(rs):
    for o, m in rs: o.location = (0, 0, -50)

# ---------------------------------------------------------------- generic transducer (sound source) on a base
class Transducer:
    def __init__(self, loc, parent=None, scale=1.0):
        self.g = group(loc, parent, 'xd'); g = self.g; g.scale = (scale,) * 3
        cyl(0.75, 0.14, (0, 0, 0.07), M['grey'], 0.03, g, verts=64)
        for k in range(12):
            a = k / 12 * math.tau; cyl(0.035, 0.05, (0.64 * math.cos(a), 0.64 * math.sin(a), 0.16), M['chrome'], 0.01, g, verts=12)
        cyl(0.48, 0.9, (0, 0, 0.6), M['white'], 0.04, g, verts=64)
        for z in (0.35, 0.85): cyl(0.52, 0.06, (0, 0, z), M['steel'], 0.02, g, verts=64)
        self.bandM = glow(CYAN, 10, 'xdband')
        for z in (0.5, 0.6, 0.7): torus(0.485, 0.012, (0, 0, z), self.bandM, g, seg=64, rseg=6)
        cyl(0.4, 0.12, (0, 0, 1.11), M['steel'], 0.02, g, verts=64)
        self.faceM = glow(CYAN, 18, 'xdface')
        cyl(0.3, 0.05, (0, 0, 1.18), self.faceM, 0.0, g, verts=48)
        for k in range(8):
            a = k / 8 * math.tau; sphere(0.025, (0.35 * math.cos(a), 0.35 * math.sin(a), 1.17), M['chrome'], g, 8)
        tube((0.5, 0, 0.3), (1.4, 0.4, 0.05), 0.05, M['rubber'], g, 12)
        box((0.25, 0.35, 0.2), (0.45, 0, 0.3), M['dark'], 0.03, g)
    def top(self): return wpos(self.g, (0, 0, 1.2))

shots = []

# ---------------------------------------------------------------- 0: hook — light / radar die out; the hidden submarine
s = Shot('s0'); shots.append(s)
with s:
    r0 = group(name='r0')
    hu0 = Sub((0, 0, 1.6), r0, 0.55, light=True, name='hu0')
    tg0 = Sub((13, 1.5, 1.6), r0, 0.55, light=False, name='tg0'); tg0.g.rotation_euler.z = 0.5
    beam0 = []
    for k in range(9):
        m = glow((1.0, 0.95, 0.85), 0, 'beam%d' % k); set_alpha(m, 0.35)
        c = cone(0.12 + 0.17 * k, 0.12 + 0.17 * (k + 1), 0.6, (0, 0, -50), m, 0, r0, rot=(0, PI / 2, 0), verts=40)
        c.visible_shadow = False; beam0.append((c, m))
    rad0 = rings(5, r0, CYAN, 'rad0', vertical=False)
    for o, m in rad0: o.rotation_euler = (0, PI / 2, 0)
    hero0 = Sub((0, 0, 1.6), r0, 0.8, light=False, name='hero0')
    camera(s, 30, 3.2)
cut0 = loc_cut('cut0', 0)
s.labels = [dict(word=0, text='LIGHT', p=lambda: wpos(r0, (3.4, -0.2, 2.6)), dx=-60, dy=-260, until=cut0),
            dict(word=2, text='RADAR', p=lambda: wpos(r0, (3.6, 0.0, 0.9)), dx=40, dy=240, until=cut0),
            dict(word=12, text='HIDDEN SUBMARINE', p=lambda: hero0.at(1.2, 0, 1.5), dx=-200, dy=-280, **{'from': cut0})]
def u0(t, d, s=s):
    a = t < cut0
    vis(hu0.g, a); vis(tg0.g, a); vis(hero0.g, not a)
    for c, m in beam0: c.hide_render = not a
    if a:
        hu0.update(t); tg0.update(t)
        bpy.context.view_layer.update()
        bx = 3.35 * 0.55
        grow = eo(clamp((t - 0.1) / 0.8, 0, 1))
        for k, (c, m) in enumerate(beam0):
            c.location = (bx + 0.3 + 0.6 * k, 0, 1.6)
            set_glow(m, (1.0, 0.95, 0.85), 6.0 * math.exp(-k * 0.55) * grow if k < 9 * grow + 1 else 0)
        for i, rm in enumerate(rad0):
            f = ((t / 1.1) + i / 5) % 1.0; x = bx + 0.3 + 4.5 * f
            o, m = rm
            if t > W(0, 2) - 0.3:
                o.location = (x, 0, 1.6); o.scale = (0.5 + 1.2 * f, 0.5 + 1.2 * f, 1); set_glow(m, CYAN, 14 * math.exp(-f * 4.0))
            else: o.location = (0, 0, -50)
        k = ease(t / cut0)
        look(s.cam, (lerp(-5.5, -5.0, k), lerp(-5.6, -6.2, k), lerp(2.9, 2.6, k)), (lerp(2.2, 2.8, k), 0.4, 1.6), focus=7.0)
    else:
        hide_rings(rad0)
        tl = t - cut0; k = ease(tl / (d - cut0))
        hero0.update(t, 3.0)
        hero0.g.location = (lerp(-0.3, 0.5, k), 0, 1.6)
        look(s.cam, (lerp(5.2, 3.6, k), lerp(-6.0, -6.8, k), lerp(0.8, 1.2, k)), (lerp(0.6, 0.6, k), 0, lerp(2.0, 2.0, k)))
s.update = u0

# ---------------------------------------------------------------- 1: sound travels far — rings over distance markers
s = Shot('s1'); shots.append(s)
with s:
    r1 = group(name='r1')
    xd1 = Transducer((0, 0, 0), r1, 1.0)
    rg1 = rings(6, r1, CYAN, 'rg1', tube_r=0.01)
    posts1 = []
    for k in range(1, 5):
        x = 2.6 * k; pg = group((x, 0, 0), r1, 'post')
        cyl(0.16, 0.08, (0, 0, 0.04), M['steel'], 0.02, pg, verts=32)
        cyl(0.05, 0.9, (0, 0, 0.5), M['grey'], 0.01, pg, verts=16)
        pm = glow(AMBER, 6, 'post%d' % k); sphere(0.11, (0, 0, 1.0), pm, pg, 20)
        torus(0.16, 0.015, (0, 0, 0.1), pm, pg, seg=32, rseg=6)
        posts1.append((x, pm))
    camera(s, 28, 3.0)
s.labels = [dict(word=1, text='SOUND', p=lambda: xd1.top(), dx=-200, dy=-280),
            dict(word=8, text='≈ 1,500 M EVERY SECOND', p=lambda: V(10.4, 0, 1.0), dx=-160, dy=-300)]
SP1 = 3.4
def u1(t, d, s=s):
    period = 0.75; strength_base = 16
    for i, rm in enumerate(rg1):
        age = (t - i * period) % (period * len(rg1))
        r = 0.6 + SP1 * age
        set_ring(rm, V(0, 0, 0.55), r, strength_base * math.exp(-r / 9.0) if r < 13 else 0, CYAN)
    set_glow(xd1.faceM, CYAN, 12 + 20 * math.exp(-((t % period) / 0.12)))
    for x, pm in posts1:
        hit = min(abs(((t - i * period) % (period * 6)) * SP1 + 0.6 - x) for i in range(6))
        set_glow(pm, mix_col(AMBER, WHITE, 0.3 if hit < 0.4 else 0), 6 + 30 * math.exp(-hit * 3))
    k = ease(t / d)
    look(s.cam, (lerp(-2.6, -2.0, k), lerp(-5.4, -6.4, k), lerp(4.0, 4.6, k)), (lerp(2.2, 3.4, k), 1.2, 0.5))
s.update = u1

# ---------------------------------------------------------------- 2: active sonar — ping out, echo back; half the round trip
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='r2')
    hu2 = Sub((-0.9, 0, 4.4), r2, 0.42, light=True, name='hu2'); hu2.g.rotation_euler.z = -0.75
    tg2 = Sub((1.3, 0.6, 1.1), r2, 0.42, light=False, name='tg2'); tg2.g.rotation_euler.z = 0.55
    ping2 = rings(3, r2, CYAN, 'ping2', vertical=True, tube_r=0.014)
    echo2 = rings(3, r2, AMBER, 'echo2', vertical=True, tube_r=0.014)
    rulM = glow(WHITE, 2.0, 'rul'); rul2 = tube((0, 0, 0), (0, 0, 1), 0.012, rulM, r2, 8)
    ticks2 = [box((0.12, 0.012, 0.012), (0, 0, -50), rulM, 0, r2) for _ in range(9)]
    dotO = sphere(0.09, (0, 0, -50), glow(CYAN, 40, 'dotO'), r2, 16)
    dotB = sphere(0.09, (0, 0, -50), glow(AMBER, 40, 'dotB'), r2, 16)
    camera(s, 28, 3.2)
cut2 = loc_cut('cut2', 2)
tP = W(2, 2); tH = W(2, 7) - 0.1; tE = cut2 - 0.15
s.labels = [dict(word=4, text='PING', p=lambda: hu2.bow(), dx=-220, dy=-240, until=cut2),
            dict(word=6, text='ECHO', p=lambda: tg2.at(1.0, 0, 0.6), dx=120, dy=260, until=cut2),
            dict(word=11, text='HALF THE ROUND TRIP', p=lambda: (hu2.bow() + tg2.at(0.5)) / 2, dx=-260, dy=-280, **{'from': cut2}),
            dict(word=17, text='= DISTANCE', p=lambda: tg2.at(0.5, 0, 0.6), dx=60, dy=250, **{'from': cut2})]
def u2(t, d, s=s):
    hu2.update(t); tg2.update(t)
    bpy.context.view_layer.update()
    A = hu2.bow(); B = tg2.at(0.5); D = (B - A).length
    if t < cut2:
        rul2.hide_render = True
        for o in ticks2: o.location = (0, 0, -50)
        dotO.location = dotB.location = (0, 0, -50)
        for i, rm in enumerate(ping2):
            tt = t - tP - i * 0.18
            r = D * tt / (tH - tP)
            set_ring(rm, A, r, (22 - i * 6) * math.exp(-max(0, r - D) * 1.2) if tt > 0 else 0, CYAN)
        for i, rm in enumerate(echo2):
            tt = t - tH - i * 0.18
            r = D * tt / (tE - tH)
            set_ring(rm, B, r, (26 - i * 7) * math.exp(-max(0, r - D) * 1.2) if tt > 0 else 0, AMBER)
        fl = math.exp(-max(0, t - tH) * 3) if t > tH else 0
        set_glow(tg2.beltM, mix_col(AMBER, WHITE, fl * 0.5), 14 + 60 * fl)
        set_glow(hu2.bowM, CYAN, 8 + 40 * (math.exp(-max(0, t - tP) * 4) if t > tP else 0) + 40 * (math.exp(-max(0, t - tE) * 4) if t > tE else 0))
        k = ease(t / cut2)
        look(s.cam, (lerp(0.8, 1.4, k), lerp(-10.5, -10.0, k), lerp(2.8, 2.9, k)), (0.2, 0.3, 2.75))
    else:
        hide_rings(ping2); hide_rings(echo2)
        tl = t - cut2; k = ease(tl / (d - cut2))
        g = eo(clamp(tl / 0.5, 0, 1))
        rul2.hide_render = False; place_tube(rul2, A, A + (B - A) * g)
        for j, o in enumerate(ticks2):
            o.location = A + (B - A) * (j / 8) if j / 8 <= g else (0, 0, -50)
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (B - A).to_track_quat('Z', 'Y')
        ph = (tl * 0.9) % 1.0
        dotO.location = A + (B - A) * (ph / 0.5) if ph < 0.5 else (0, 0, -50)
        dotB.location = B + (A - B) * ((ph - 0.5) / 0.5) if ph >= 0.5 else (0, 0, -50)
        set_glow(tg2.beltM, AMBER, 14); set_glow(hu2.bowM, CYAN, 12)
        look(s.cam, (lerp(4.5, 4.0, k), lerp(-6.2, -6.8, k), lerp(3.6, 3.2, k)), (0.3, 0.2, 2.7))
s.update = u2

# ---------------------------------------------------------------- 3: a ping gives you away → submarines listen; machinery noise
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='r3')
    tg3 = Sub((0, 0, 1.7), r3, 0.6, light=False, name='tg3')
    give3 = rings(3, r3, MAG, 'give3', vertical=True, tube_r=0.014)
    prop3 = rings(4, r3, CYAN, 'prop3', vertical=True, tube_r=0.01)
    pump3 = rings(3, r3, AMBER, 'pump3', vertical=True, tube_r=0.01)
    camera(s, 30, 3.0)
cut3 = loc_cut('cut3', 3)
s.labels = [dict(word=2, text='PING = GIVEAWAY', p=lambda: tg3.at(1.2, 0, 1.6), dx=-180, dy=-300, until=cut3),
            dict(word=11, text='PROPELLER', p=lambda: tg3.stern(), dx=-160, dy=-300, **{'from': cut3}),
            dict(word=12, text='PUMPS & MOTORS', p=lambda: tg3.at(-1.2, -0.55, 0), dx=40, dy=280, **{'from': cut3})]
def u3(t, d, s=s):
    tg3.update(t, 5.0)
    bpy.context.view_layer.update()
    if t < cut3:
        hide_rings(prop3); hide_rings(pump3)
        for i, rm in enumerate(give3):
            tt = t - 0.15 - i * 0.22; r = 4.5 * tt
            set_ring(rm, tg3.bow(), r, (24 - 6 * i) * math.exp(-r / 4.0) if tt > 0 else 0, MAG)
        set_glow(tg3.beltM, MAG, 30 + 30 * math.sin(t * 14) ** 2); set_glow(tg3.bowM, MAG, 30)
        k = ease(t / cut3)
        look(s.cam, (lerp(3.4, 4.0, k), lerp(-8.0, -7.4, k), lerp(2.3, 2.6, k)), (1.3, 0, 2.0))
    else:
        hide_rings(give3)
        set_glow(tg3.beltM, AMBER, 14); set_glow(tg3.bowM, CYAN, 8)
        tl = t - cut3; k = ease(tl / (d - cut3))
        Pp = tg3.stern(); Pu = tg3.at(-1.2, -0.56, 0)
        for i, rm in enumerate(prop3):
            f = ((tl / 1.0) + i / 4) % 1.0
            set_ring(rm, Pp, 0.25 + 1.6 * f, 18 * (1 - f) * (1 if tl > W(3, 11) - cut3 - 0.3 else 0.35), CYAN)
        for i, rm in enumerate(pump3):
            f = ((tl / 0.8) + i / 3) % 1.0
            set_ring(rm, Pu, 0.15 + 1.0 * f, 16 * (1 - f) * (1 if tl > W(3, 12) - cut3 - 0.2 else 0), AMBER)
        set_glow(tg3.propRing, CYAN, 12)
        look(s.cam, (lerp(-4.6, -4.0, k), lerp(-4.4, -5.0, k), lerp(1.7, 2.0, k)), (lerp(-2.4, -2.0, k), 0, 1.6))
s.update = u3

# ---------------------------------------------------------------- 4: towed hydrophone array — sound arrives at different moments
s = Shot('s4'); shots.append(s)
with s:
    r4 = group(name='r4')
    hu4 = Sub((0.2, 0, 1.8), r4, 0.5, light=True, name='hu4')
    S4 = V(-6.5, 6.5, 1.8)
    tg4 = Sub(tuple(S4), r4, 0.5, light=False, name='tg4'); tg4.g.rotation_euler.z = 2.4
    cab4 = [tube((0, 0, 0), (0, 0, 1), 0.022, M['rubber'], r4, 10) for _ in range(10)]
    NB = 10; beads4 = []
    for i in range(NB):
        x = -3.2 - i * 0.85
        bg = group((x, 0, 1.8), r4, 'bead')
        cyl(0.075, 0.34, (0, 0, 0), M['white'], 0.02, bg, rot=(0, PI / 2, 0), verts=24)
        for dx in (-0.17, 0.17): cyl(0.06, 0.04, (dx, 0, 0), M['chrome'], 0.01, bg, rot=(0, PI / 2, 0), verts=20)
        bm = glow(CYAN, 2, 'bead%d' % i); torus(0.078, 0.016, (0, 0, 0), bm, bg, rot=(0, PI / 2, 0), seg=24, rseg=6)
        beads4.append((bg, bm, V(x, 0, 1.8)))
    wav4 = rings(3, r4, AMBER, 'wav4', tube_r=0.006)
    brg4, brgM4 = arrow(AMBER, 30, r4, 'brg4', r=0.07)
    camera(s, 28, 3.5)
cut4 = loc_cut('cut4', 4)
s.labels = [dict(word=2, text='TOWED ARRAY', p=lambda: V(-5.0, 0, 1.8), dx=-120, dy=260, until=cut4),
            dict(word=5, text='HYDROPHONES', p=lambda: beads4[3][2], dx=-200, dy=-280, until=cut4),
            dict(word=14, text='TINY DELAY', p=lambda: beads4[1][2], dx=-60, dy=260, **{'from': cut4}),
            dict(word=18, text='SOURCE', p=lambda: tg4.at(0, 0, 1.2), dx=-120, dy=-220, **{'from': cut4})]
SPD4 = 4.5
def u4(t, d, s=s):
    hu4.update(t); tg4.update(t)
    bpy.context.view_layer.update()
    # cable: stern → first bead → beads
    pts = [hu4.stern() + V(-0.1, 0, 0)] + [p for _, _, p in beads4]
    for j, o in enumerate(cab4):
        if j < len(pts) - 1: place_tube(o, pts[j], pts[j + 1])
    # periodic wavefront from the source; each hydrophone flashes when it arrives
    per = 3.4 if t < cut4 else 2.6
    t0 = 0.6 if t < cut4 else cut4 + 0.2
    tt = (t - t0) % per if t > t0 else -1
    for i, rm in enumerate(wav4):
        q = tt - i * 0.12; r = SPD4 * q
        set_ring(rm, S4, r, (26 - 7 * i) * (1 if r < 14 else 0) if q > 0 else 0, AMBER)
    for bg, bm, p in beads4:
        ta = (p - S4).length / SPD4
        h = math.exp(-max(0, tt - ta) * 5) if tt >= ta else 0
        set_glow(bm, mix_col(CYAN, WHITE, 0.6 * h), 3 + 55 * h)
    if t < cut4:
        brg4.location = (0, 0, -50)
        k = ease(t / cut4)
        look(s.cam, (lerp(-11.0, -10.0, k), lerp(-9.5, -9.0, k), lerp(9.5, 9.0, k)), (lerp(-4.6, -3.8, k), 2.6, 1.4))
    else:
        tl = t - cut4; k = ease(tl / (d - cut4))
        C = beads4[NB // 2][2]
        g = eo(clamp((tl - 0.2) / 0.9, 0, 1))
        if g > 0.01: aim(brg4, C + V(0, 0, 0.25), (S4 - C), 6.5 * g)
        else: brg4.location = (0, 0, -50)
        look(s.cam, (lerp(-2.0, -1.4, k), lerp(-4.6, -5.6, k), lerp(2.6, 3.4, k)), (lerp(-5.8, -6.0, k), 2.0, 1.9))
s.update = u4

# ---------------------------------------------------------------- 5: every machine has a signature → hero
s = Shot('s5'); shots.append(s)
with s:
    r5 = group(name='r5')
    tg5 = Sub((0, 0, 1.4), r5, 0.6, light=False, name='tg5')
    bars5 = []; rnd = random.Random(7)
    spec = [0.25 + 0.75 * (math.exp(-((k - 4) / 1.6) ** 2) + 0.7 * math.exp(-((k - 11) / 1.2) ** 2) + 0.5 * math.exp(-((k - 18) / 1.0) ** 2)) + 0.12 * rnd.random() for k in range(24)]
    for k in range(24):
        m = glow(mix_col(CYAN, AMBER, k / 23), 12, 'bar%d' % k)
        o = box((0.1, 0.1, 1.0), (0, 0, -50), m, 0.02, r5); bars5.append((o, m, spec[k]))
    base5 = box((2.9, 0.16, 0.05), (0, 0, -50), M['steel'], 0.02, r5)
    camera(s, 30, 3.2)
cut5 = loc_cut('cut5', 5)
s.labels = [dict(word=5, text='SOUND SIGNATURE', p=lambda: V(-1.1, 0, 3.6), dx=-120, dy=-260, until=cut5)]
def u5(t, d, s=s):
    tg5.update(t, 5.0)
    if t < cut5:
        g = eo(clamp((t - 0.2) / 0.8, 0, 1))
        base5.location = (-1.1, 0, 2.62)
        for k, (o, m, h) in enumerate(bars5):
            hh = max(0.03, 1.3 * h * g * (0.85 + 0.15 * math.sin(t * 9 + k * 1.7)))
            o.location = (-2.5 + k * 0.122, 0, 2.66 + hh / 2); o.scale = (1, 1, hh)
        set_glow(tg5.propRing, CYAN, 10)
        k = ease(t / cut5)
        look(s.cam, (lerp(-0.6, -0.2, k), lerp(-8.6, -8.0, k), lerp(2.6, 2.8, k)), (-0.9, 0, 2.3))
    else:
        base5.location = (0, 0, -50)
        for o, m, h in bars5: o.location = (0, 0, -50)
        tl = t - cut5; k = ease(tl / (d - cut5))
        set_glow(tg5.beltM, AMBER, 26); set_glow(tg5.bowM, CYAN, 16)
        look(s.cam, (lerp(5.4, 3.4, k), lerp(-4.2, -5.6, k), lerp(0.7, 0.9, k)), (0.3, 0, 1.75))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
if os.environ.get('BUILD_ONLY'): sys.exit(0)
render(shots, T, out_dir=os.path.join(HERE, 'frames'), anchors_dir=os.path.join(HERE, 'anchors'))
