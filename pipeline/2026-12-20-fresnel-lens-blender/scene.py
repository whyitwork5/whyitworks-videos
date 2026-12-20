# Lighthouse Fresnel lens — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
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
def lights(mul=1.0, key=None):
    for k, l in env['lights'].items(): l.data.energy = _L0[k][1] * (key if (k == 'key' and key is not None) else mul)

def k01(t, a, b): return clamp((t - a) / (b - a), 0, 1)
def ss(x): x = clamp(x, 0, 1); return x * x * (3 - 2 * x)
def bump(x, w): return math.exp(-(x / w) ** 2)
def place_tube(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (1, 1, max(d.length, 1e-3))
def utube(r, mat, parent, v=10): o = cyl(r, 1.0, (0, 0, -60), mat, 0, parent, verts=v); o.visible_shadow = False; return o
def plight(loc, col, energy, radius, parent):
    bpy.ops.object.light_add(type='POINT', location=loc); l = bpy.context.object; l.data.color = col; l.data.energy = energy
    l.data.shadow_soft_size = radius; l.parent = parent; return l
RY = (0, PI / 2, 0)

M = dict(
    brass=metal((.85, .58, .26), .22, 'brass'), brass2=metal((.6, .4, .18), .35, 'brass2'), steel=metal((.62, .64, .68), .25, 'steel'),
    lens=glass((.88, .97, 1.0), .015, name='lensG'), lglass=glass((.9, .95, 1.0), .02, .35, 'lantG'),
    white=paint((.82, .83, .85), .4, 0, .5, 'whiteP'), red=paint((.62, .04, .03), .35, 0, .7, 'redP'), dark=paint((.03, .032, .04), .45, .3, .4, 'darkP'),
    stone=paint((.09, .085, .1), .75, 0, 0, 'stone'), roof=paint((.06, .07, .08), .3, .5, .7, 'roofP'), hullP=paint((.35, .05, .05), .4, .2, .6, 'hullP'),
    win=glow((1.0, .7, .35), 6, 'win'), port=glow(CYAN, 4, 'portG'),
)

# ---------------------------------------------------------------- the lens: a beehive of glass rings around a lamp, bull's-eye panels in the middle belt
NP = 6   # panels / beams
class Lens:
    def __init__(self, name, parent=None, loc=(0, 0, 0), sc=1.0, pedestal=False):
        self.g = g = group(loc, parent, name); g.scale = (sc, sc, sc); self.rot = R = group((0, 0, 0), g, name + 'r')
        Rr = .9
        for k in range(NP):
            P = group((0, 0, 0), R, name + 'p%d' % k); P.rotation_euler.z = k * 2 * PI / NP + PI / NP
            s_ = sphere(.16, (Rr - .02, 0, 0), M['lens'], P, 32); s_.scale = (.45, 1, 1)
            for i, rr in enumerate((.17, .26, .35, .44)): torus(rr, .032 + .006 * i, (Rr + .005 * i, 0, 0), M['lens'], P, rot=RY, seg=48, rseg=8)
            for y in (-.52, .52): box((.05, .045, 1.04), (Rr, y, 0), M['brass'], .01, P)
            for z in (-.51, .51): box((.05, 1.08, .045), (Rr, 0, z), M['brass'], .01, P)
        self.rings = []
        for i in range(6):
            z = .6 + i * .13; r = .92 * math.sqrt(max(.06, 1 - (z / 1.42) ** 2))
            torus(r, .04, (0, 0, z), M['lens'], R, seg=64, rseg=8); self.rings.append((r, z))
        for i in range(4):
            z = -.6 - i * .12; r = .92 * math.sqrt(max(.06, 1 - (z / 1.2) ** 2))
            torus(r, .04, (0, 0, z), M['lens'], R, seg=64, rseg=8)
        for k in range(NP):   # brass ribs over the dome
            a = k * 2 * PI / NP; pts = [(.93, .55)] + [(.92 * math.sqrt(max(.06, 1 - (z / 1.42) ** 2)) + .04, z) for z in (.8, 1.0, 1.2, 1.32)]
            for (r0, z0), (r1, z1) in zip(pts, pts[1:]): tube((r0 * math.cos(a), r0 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z1), .018, M['brass'], R, 8)
            tube((.93 * math.cos(a), .93 * math.sin(a), -.55), (.75 * math.cos(a), .75 * math.sin(a), -1.0), .018, M['brass'], R, 8)
        torus(.95, .035, (0, 0, .55), M['brass'], R, seg=64, rseg=8); torus(.95, .035, (0, 0, -.55), M['brass'], R, seg=64, rseg=8)
        torus(.35, .04, (0, 0, 1.34), M['brass'], R, seg=48, rseg=8); cone(.3, .08, .18, (0, 0, 1.44), M['brass'], 0, R)
        torus(.74, .04, (0, 0, -1.02), M['brass'], R, seg=64, rseg=8); cyl(.8, .07, (0, 0, -1.1), M['brass2'], .02, R)
        # lamp (does not turn)
        cyl(.1, .32, (0, 0, -.3), M['brass'], .02, g); cyl(.14, .05, (0, 0, -.45), M['brass'], .01, g)
        self.flameM = glow((1.0, .62, .2), 40, name + 'fl'); self.flame = sphere(.07, (0, 0, -.04), self.flameM, g, 24); self.flame.scale = (1, 1, 2.2)
        cyl(.075, .4, (0, 0, .12), M['lglass'], 0, g, cap=False)
        self.pl = plight((0, 0, 0), (1.0, .72, .4), 60 * sc * sc, .05, g)
        self.gears = []
        if pedestal:
            cyl(.35, 1.0, (0, 0, -1.65), M['dark'], .03, g); torus(.37, .03, (0, 0, -1.2), M['brass'], g, seg=48, rseg=6)
            box((1.3, 1.0, .9), (0, 0, -2.6), M['dark'], .05, g); box((1.34, 1.04, .05), (0, 0, -2.13), M['brass'], .02, g)
            box((1.0, .02, .6), (0, -.51, -2.6), glow(AMBER, 1.5, name + 'cwb'), .005, g)
            for (x, z, r, n, sp) in ((-.25, -2.5, .26, 16, 1.0), (.18, -2.7, .17, 11, -1.53), (.4, -2.42, .1, 8, 2.6)):
                G = group((x, -.56, z), g, name + 'gear'); G.rotation_euler.x = PI / 2
                cyl(r, .05, (0, 0, 0), M['brass'], .01, G); cyl(r * .35, .07, (0, 0, 0), M['steel'], .01, G)
                for j in range(n):
                    a = j * 2 * PI / n; box((.05, .05, .05), ((r + .02) * math.cos(a), (r + .02) * math.sin(a), 0), M['brass'], .01, G, rot=(0, 0, a))
                for j in range(2): box((r * 1.7, .03, .03), (0, 0, .03), M['brass2'], .005, G, rot=(0, 0, j * PI / 2))
                self.gears.append((G, sp))
            tube((.55, -.3, -2.2), (.55, -.3, -3.0), .012, M['steel'], g, 6); cyl(.12, .3, (.55, -.3, -3.15), M['brass2'], .02, g)
    def set(self, ang, flame=1.0, t=0.0):
        self.rot.rotation_euler.z = ang
        for G, sp in self.gears: G.rotation_euler.y = ang * 6 * sp
        f = flame * (1 + .08 * math.sin(t * 23) + .05 * math.sin(t * 37)); set_glow(self.flameM, None, 40 * f); self.pl.data.energy = self.pl['e0'] * f if 'e0' in self.pl else self.pl.data.energy
    def panel_dir(self, k, ang): a = ang + k * 2 * PI / NP + PI / NP; return a

def fix_lights(L):
    L.pl['e0'] = L.pl.data.energy

class Beams:
    """NP translucent light cones that turn with the lens."""
    def __init__(self, name, parent, loc, L=40, r0=.25, r1=2.2, col=(1.0, .78, .42)):
        self.m = glow(col, 2.2, name + 'm'); set_alpha(self.m, .1); self.g = group(loc, parent, name); self.b = []
        for k in range(NP):
            B = group((0, 0, 0), self.g, name + '%d' % k); B.rotation_euler = (0, PI / 2, k * 2 * PI / NP + PI / NP)
            c = cone(r0, r1, L, (0, 0, L / 2), self.m, 0, B, verts=32); c.visible_shadow = False; c.visible_diffuse = False; c.visible_glossy = False
            self.b.append(B)
    def set(self, ang, s=1.0, length=1.0):
        self.g.rotation_euler.z = ang; set_glow(self.m, None, 2.2 * s); set_alpha(self.m, .1 * min(1, s))
        for B in self.b: B.scale = (1, 1, max(.01, length)); B.hide_render = s <= .01
        for B in self.b:
            for o in B.children: o.hide_render = s <= .01

# ---------------------------------------------------------------- lighthouse
LZ = 7.0   # lens centre height
class Lighthouse:
    def __init__(self, name, loc=(0, 0, 0)):
        self.g = g = group(loc, None, name)
        cyl(2.0, .6, (0, 0, .3), M['stone'], .08, g)
        rn = random.Random(5)
        for i in range(11):
            a = i / 11 * 2 * PI + rn.uniform(-.2, .2); r = rn.uniform(1.9, 2.6)
            box((rn.uniform(.5, 1.1), rn.uniform(.5, .9), rn.uniform(.3, .7)), (r * math.cos(a), r * math.sin(a), .15), M['stone'], .12, g, rot=(rn.uniform(-.3, .3), rn.uniform(-.3, .3), a))
        def rad(z): return 1.3 - (z - .6) / 5.4 * .45
        for i in range(3):
            z0 = .6 + i * 1.8; z1 = z0 + 1.8
            cone(rad(z0), rad(z1), 1.8, (0, 0, (z0 + z1) / 2), M['white'] if i % 2 == 0 else M['red'], 0, g, verts=64)
        for z, a in ((2.0, -PI / 2 + .3), (3.7, -PI / 2 - .25), (5.2, -PI / 2 + .15)):
            r = rad(z) - .02; box((.22, .1, .36), (r * math.cos(a), r * math.sin(a), z), M['win'], .02, g, rot=(0, 0, a + PI / 2))
            box((.3, .06, .05), ((r + .04) * math.cos(a), (r + .04) * math.sin(a), z - .21), M['dark'], .01, g, rot=(0, 0, a + PI / 2))
        box((.45, .2, .8), (0, -1.25, 1.0), M['dark'], .03, g); box((.55, .22, .08), (0, -1.28, 1.44), M['red'], .02, g)
        # gallery
        cyl(1.4, .14, (0, 0, 6.07), M['dark'], .03, g); cyl(.95, .4, (0, 0, 6.32), M['dark'], .03, g)
        for i in range(24):
            a = i / 24 * 2 * PI; cyl(.015, .48, (1.33 * math.cos(a), 1.33 * math.sin(a), 6.38), M['steel'], 0, g, verts=8)
        torus(1.33, .022, (0, 0, 6.62), M['steel'], g, seg=72, rseg=6); torus(1.33, .014, (0, 0, 6.38), M['steel'], g, seg=72, rseg=6)
        self.trim = glow(AMBER, 6, name + 'trim'); torus(1.41, .02, (0, 0, 6.0), self.trim, g, seg=72, rseg=6)
        # lantern room
        cyl(.92, 1.15, (0, 0, 7.08), M['lglass'], 0, g, verts=64, cap=False)
        for i in range(10):
            a = i / 10 * 2 * PI; box((.04, .05, 1.15), (.93 * math.cos(a), .93 * math.sin(a), 7.08), M['dark'], .01, g, rot=(0, 0, a))
        torus(.93, .03, (0, 0, 6.52), M['dark'], g, seg=64, rseg=6); torus(.93, .03, (0, 0, 7.66), M['dark'], g, seg=64, rseg=6)
        cone(1.12, .14, .62, (0, 0, 7.98), M['roof'], 0, g, verts=64); torus(1.1, .03, (0, 0, 7.68), M['brass2'], g, seg=64, rseg=6)
        sphere(.17, (0, 0, 8.36), M['roof'], g, 24); tube((0, 0, 8.5), (0, 0, 9.1), .015, M['steel'], g, 6)
        self.lens = Lens(name + 'L', g, (0, 0, LZ), .42); fix_lights(self.lens)
        self.lens.pl.data.energy = 220; self.lens.pl['e0'] = 220
        self.beams = Beams(name + 'B', g, (0, 0, LZ))
        self.glowM = glow((1.0, .8, .5), 0, name + 'gl'); self.halo = sphere(.9, (0, 0, LZ), self.glowM, g, 32); self.halo.visible_shadow = False
        set_alpha(self.glowM, .0); self.halo.hide_render = True
        # keeper's house
        H = group((3.2, 1.6, 0), g, name + 'h')
        box((2.0, 1.4, 1.1), (0, 0, .55), M['white'], .03, H); extrude([(-1.1, 0), (1.1, 0), (0, .7)], 1.5, M['red'], (0, 0, 1.1), .02, H, plane='XZ')
        for x in (-.5, .5): box((.32, .05, .4), (x, -.71, .6), M['win'], .01, H)
        cyl(.1, .5, (.6, .3, 1.6), M['dark'], .01, H)
    def set(self, ang, t=0.0, beams=1.0, length=1.0, flash=0.0):
        self.lens.set(ang, 1.0, t); self.beams.set(ang, beams, length)
        self.halo.hide_render = flash <= .01; set_glow(self.glowM, None, 30 * flash); set_alpha(self.glowM, min(1, .6 * flash))
    def lamp(self): return wpos(self.g, (0, 0, LZ))

class Ship:
    def __init__(self, name, loc, sc=1.0, yaw=0.0):
        self.g = g = group(loc, None, name); g.scale = (sc, sc, sc); g.rotation_euler.z = yaw
        extrude([(-1.3, .1), (1.0, .1), (1.5, .6), (-1.35, .6)], .6, M['hullP'], (0, 0, 0), .04, g, plane='XZ')
        box((2.6, .62, .06), (0, 0, .62), M['dark'], .02, g)
        box((.6, .5, .45), (-.75, 0, .88), M['white'], .03, g); box((.62, .52, .08), (-.75, 0, .95), M['win'], .01, g)
        box((.4, .45, .25), (-.75, 0, 1.22), M['white'], .03, g); tube((-.2, 0, .65), (-.2, 0, 1.9), .025, M['dark'], g, 8)
        tube((-.2, 0, 1.6), (.9, 0, .66), .008, M['steel'], g, 4)
        for x in (.1, .55): box((.38, .4, .3), (x, 0, .8), M['dark'], .02, g)
        cyl(.04, .04, (-.2, 0, 1.92), glow((1, 1, 1), 20, name + 'mh'), 0, g, verts=12)
        cyl(.03, .04, (-.5, .3, 1.0), glow(GREEN, 20, name + 'sg'), 0, g, verts=12); cyl(.03, .04, (-.5, -.3, 1.0), glow(RED, 20, name + 'pr'), 0, g, verts=12)

class Rays:
    """Glowing rays from a point (for the bare flame)."""
    def __init__(self, name, src, n=46, seed=2):
        self.src = Vector(src); self.good = glow(AMBER, 12, name + 'g'); self.bad = glow(AMBER, 12, name + 'b'); self.r = []
        rn = random.Random(seed)
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; ph = i * 2.39996; rr = math.sqrt(1 - z * z); d = Vector((rr * math.cos(ph), rr * math.sin(ph), z))
            good = abs(d.z) < .2 and d.y < -.5
            o = utube(.012, self.good if good else self.bad, None, 6); self.r.append((o, d, rn.uniform(0, .5)))
    def set(self, t, grow, waste, s=1.0):
        set_glow(self.good, None, 14 * s); set_glow(self.bad, mix_col(AMBER, (1.0, .1, .2), waste), (14 - 11 * waste) * s)
        for o, d, delay in self.r:
            L = 3.6 * ss((t - delay) / grow) if grow > 0 else 0
            o.hide_render = L < .02
            if L >= .02: place_tube(o, self.src + d * .12, self.src + d * (.12 + L))

shots = []
# ================================================================ 0: hook — the lighthouse at dusk, beams sweeping ; pull back to reveal the distance
s = Shot('s0'); shots.append(s)
with s:
    lh0 = Lighthouse('lh0'); sh0 = Ship('sh0', (-5.5, -23, 0), .9, .3); camera(s, 30, 4.0)
s.labels = [dict(word=3, text='ONE SMALL LAMP', p=lambda: lh0.lamp(), dx=-200, dy=-260, until=W(0, 9) - .1),
            dict(word=9, text='20+ MILES OUT', p=lambda: V(-5.5, -23, 1.6), dx=-60, dy=-300)]
def u0(t, d, s=s):
    lights(.8, 1.0); ang = .55 * t - .2; lh0.set(ang, t)
    k = ease(t / d); look(s.cam, lv(V(3.2, -4.2, 7.6), V(-10.0, -34.0, 2.6), k), lv(V(0, 0, 7.0), V(-1.5, -6.0, 4.6), k))
s.update = u0

# ================================================================ 1: a bare flame throws light everywhere — nearly 97 % wasted
s = Shot('s1'); shots.append(s)
with s:
    G1 = group((0, 0, 0), None, 'lamp1'); cyl(.28, .9, (0, 0, .45), M['dark'], .04, G1); cyl(.36, .08, (0, 0, .92), M['brass'], .02, G1)
    cyl(.12, .4, (0, 0, 1.15), M['brass'], .03, G1); torus(.16, .025, (0, 0, 1.36), M['brass'], G1, seg=32, rseg=6)
    fm1 = glow((1.0, .62, .2), 60, 'fm1'); fl1 = sphere(.11, (0, 0, 1.55), fm1, G1, 24); fl1.scale = (1, 1, 2.2)
    cyl(.11, .55, (0, 0, 1.62), M['lglass'], 0, G1, cap=False); pl1 = plight((0, 0, 1.55), (1, .7, .4), 120, .1, G1)
    ry1 = Rays('ry1', (0, 0, 1.55)); camera(s, 30, 3.5)
cut1 = loc_cut('cut1', 1)
s.labels = [dict(word=2, text='BARE FLAME', p=lambda: V(0, 0, 1.6), dx=170, dy=-250, until=cut1),
            dict(word=10, text='SCATTERED LIGHT', p=lambda: V(-1.6, .9, 3.2), dx=-40, dy=-260, **{'from': cut1})]
def u1(t, d, s=s):
    lights(.8, 1.0); f = 1 + .08 * math.sin(t * 23); set_glow(fm1, None, 60 * f); pl1.data.energy = 120 * f
    ry1.set(t, 1.6, ss(k01(t, cut1 + .1, cut1 + 1.0)))
    if t < cut1:
        k = ease(t / cut1); look(s.cam, lv(V(1.3, -3.0, 1.8), V(2.0, -4.6, 2.2), k), lv(V(0, 0, 1.5), V(0, 0, 1.7), k))
    else:
        k = ease((t - cut1) / (d - cut1)); look(s.cam, lv(V(-4.5, -7.5, 4.6), V(-5.2, -8.6, 5.4), k), lv(V(0, -.5, 1.8), V(0, -.8, 1.9), k))
s.update = u1

# ================================================================ 2: the thick solid lens splits into thin rings of glass prisms (slow motion)
s = Shot('s2'); shots.append(s)
with s:
    C2 = V(0, 0, 2.2); G2 = group(C2, None, 'g2')
    thick = sphere(1.0, (0, 0, 0), M['lens'], G2, 48); thick.scale = (1.25, .5, 1.25)
    thickRim = torus(1.25, .04, (0, 0, 0), M['brass'], G2, rot=(PI / 2, 0, 0), seg=72, rseg=8)
    rg2 = []; edge2 = glow(AMBER, 0, 'edge2')
    for i in range(7):
        r = .2 + i * .17; dome = .5 * math.sqrt(max(0, 1 - (r / 1.25) ** 2))
        o = torus(r, .055, (0, 0, 0), M['lens'], G2, rot=(PI / 2, 0, 0), seg=72, rseg=10)
        e = torus(r + .06, .01, (0, 0, 0), edge2, G2, rot=(PI / 2, 0, 0), seg=72, rseg=6); rg2.append((o, e, dome, i))
    core2 = sphere(.17, (0, 0, 0), M['lens'], G2, 32); core2.scale = (1, .35, 1)
    lp2 = sphere(.12, (0, 2.4, 0), glow((1, .65, .25), 50, 'lp2'), G2, 24); plight((0, 2.4, 0), (1, .7, .4), 150, .1, G2)
    cyl(.1, 1.6, (0, 2.4, -.95), M['brass'], .02, G2)
    camera(s, 30, 3.5)
cut2 = loc_cut('cut2', 2)
s.labels = [dict(word=1, text='OLD SOLID LENS', p=lambda: C2 + V(.8, -.4, .9), dx=60, dy=-280, until=cut2),
            dict(word=7, text='THICK, HEAVY GLASS', p=lambda: C2 + V(-1.1, -.3, -.4), dx=-20, dy=300, until=W(2, 9) - .1),
            dict(word=10, text='RINGS OF PRISMS', p=lambda: C2 + V(-1.22, 0, .25), dx=0, dy=-330, **{'from': W(2, 9) - .1})]
def u2(t, d, s=s):
    lights(.9, 1.1)
    sp = k01(t, W(2, 8) - .2, W(2, 11) + .2)   # split progress (slow motion)
    thick.scale = (1.25, .5 * (1 - ss(sp * 1.6)) + .001, 1.25); thick.hide_render = sp > .62; thickRim.hide_render = sp > .62
    for o, e, dome, i in rg2:
        q = ss(k01(sp, .08 + i * .08, .5 + i * .07)); vis_ = sp > .05
        y = -(dome + .8) * (1 - q)
        o.location.y = y; e.location.y = y; o.hide_render = not vis_; e.hide_render = not vis_
    core2.hide_render = sp < .05; set_glow(edge2, None, 10 * k01(sp, .05, .3))
    G2.rotation_euler.z = -.15 * t
    if t < cut2:
        k = ease(t / cut2); look(s.cam, lv(V(2.4, -6.4, 3.6), V(1.4, -5.8, 3.0), k), C2 + V(0, 0, -.1))
    else:
        k = ease((t - cut2) / (d - cut2)); look(s.cam, lv(V(-4.8, -4.0, 3.0), V(-3.4, -5.0, 2.7), k), C2 + V(-.1, 0, 0))
s.update = u2

# ================================================================ 3: cross-section — each prism bends the rays a bit more toward the edge → parallel beam
s = Shot('s3'); shots.append(s)
with s:
    Z3 = 2.4; G3 = group((0, 0, Z3), None, 'g3'); X0 = 2.1; pr3 = []
    zs = [-1.65, -1.3, -.95, -.6, .6, .95, 1.3, 1.65]
    for z in zs:
        a = abs(z); w = .1 + .3 * a / 1.65; h = .33
        P = [(X0, z - h / 2), (X0 + w, z - h / 2), (X0, z + h / 2)] if z > 0 else [(X0, z + h / 2), (X0, z - h / 2), (X0 + w, z + h / 2)]
        extrude(P, 1.6, M['lens'], (0, 0, 0), .006, G3, plane='XZ'); pr3.append((z, w))
        box((.03, 1.64, .02), (X0 - .02, 0, z + h / 2 + .005), M['brass'], .005, G3)
    c3 = sphere(.55, (X0, 0, 0), M['lens'], G3, 48); c3.scale = (.28, 1.45, 1)
    for y in (-.83, .83): box((.04, .04, 3.75), (X0 - .02, y, 0), M['brass'], .01, G3)
    cyl(.1, .5, (0, 0, -.35), M['brass'], .02, G3); fm3 = glow((1, .65, .25), 50, 'fm3'); f3 = sphere(.09, (0, 0, 0), fm3, G3, 24); f3.scale = (1, 1, 2)
    plight((0, 0, Z3), (1, .7, .4), 90, .08, None)
    rayA = glow(AMBER, 14, 'rayA'); rayB = glow(CYAN, 16, 'rayB'); rays3 = []
    for z in zs + [-.3, 0.0, .3]:
        o1 = utube(.016, rayA, G3, 6); o2 = utube(.018, rayB, G3, 6); rays3.append((z, o1, o2))
    camera(s, 26, 4.5)
s.labels = [dict(word=0, text='LAMP AT THE FOCUS', p=lambda: V(0, 0, Z3 - .1), dx=30, dy=300),
            dict(word=7, text='MORE BEND AT THE EDGE', p=lambda: V(X0 + .2, 0, Z3 + 1.65), dx=-60, dy=-270),
            dict(word=14, text='PARALLEL BEAM', p=lambda: V(5.4, 0, Z3 + .3), dx=0, dy=-330, **{'from': W(3, 13)})]
def u3(t, d, s=s):
    lights(.8, 1.0)
    for z, o1, o2 in rays3:
        g1 = ss(k01(t, .2 + abs(z) * .15, 1.4 + abs(z) * .15)); g2 = ss(k01(t, W(3, 2) + abs(z) * .25, W(3, 2) + 1.4 + abs(z) * .25))
        xe = X0 + .12 if abs(z) < .45 else X0 + .05
        a = V(0, 0, 0); b = V(xe, 0, z); p1 = a.lerp(b, max(g1, .001)); place_tube(o1, a, p1); o1.hide_render = g1 < .01
        place_tube(o2, b, b + V(.05 + 3.8 * g2, 0, 0)); o2.hide_render = g2 < .01
    set_glow(fm3, None, 50 * (1 + .08 * math.sin(t * 23)))
    k = ease(t / d); look(s.cam, lv(V(-2.2, -7.4, 3.3), V(-1.2, -7.8, 3.0), k), lv(V(1.0, 0, Z3), V(1.9, 0, Z3), k))
s.update = u3

# ================================================================ 4: clockwork turns the lens → beams sweep → a flash every few seconds
s = Shot('s4'); shots.append(s)
with s:
    L4 = Lens('L4', None, (0, 0, 3.4), 1.0, pedestal=True); fix_lights(L4); L4.pl.data.energy = 300; L4.pl['e0'] = 300
    b4 = Beams('b4', None, (0, 0, 3.4), 30, .5, 1.5)
    lh4 = Lighthouse('lh4', (40, 30, 0))
    camera(s, 30, 4.0)
cut4 = loc_cut('cut4', 4)
VIEW4 = math.atan2(10.5 - 30, 29.2 - 40)   # azimuth from the far lighthouse to the camera
def ang4(t): return .9 * t - 1.0
def flash4(t):
    a = ang4(t); best = min(abs(((a + k * 2 * PI / NP + PI / NP - VIEW4 + PI) % (2 * PI)) - PI) for k in range(NP)); return bump(best, .1)
s.labels = [dict(word=1, text='CLOCKWORK', p=lambda: V(-.25, -.6, 3.4 - 2.5), dx=-140, dy=300, until=cut4),
            dict(word=2, text='LENS TURNS', p=lambda: V(.6, -.7, 3.4 + .6), dx=120, dy=-300, until=cut4),
            dict(word=13, text='FLASH!', p=lambda: lh4.lamp(), dx=-170, dy=-280, **{'from': W(4, 12)})]
def u4(t, d, s=s):
    if t < cut4:
        lights(.8, 1.0); lh4.g.hide_render = True
        for o in lh4.g.children_recursive: o.hide_render = True
        a = ang4(t) * .6; L4.set(a, 1.0, t); b4.set(a, .8, 1.0)
        k = ease(t / cut4); look(s.cam, lv(V(2.2, -4.2, 1.5), V(1.4, -3.8, 2.3), k), lv(V(0, 0, 1.6), V(0, 0, 3.1), k))
        for o in L4.g.children_recursive: o.hide_render = False
        for B in b4.b: B.hide_render = False
    else:
        lights(.7, .9); q = t - cut4
        for o in L4.g.children_recursive: o.hide_render = True
        for B in b4.b:
            for o in B.children: o.hide_render = True
        for o in lh4.g.children_recursive: o.hide_render = False
        lh4.set(ang4(t), t, 1.0, 1.0, flash4(t)); lh4.halo.hide_render = flash4(t) <= .01
        k = ease(q / (d - cut4)); look(s.cam, lv(V(29.5, 11.0, 2.0), V(28.9, 10.0, 1.9), k), lv(V(40, 30, 5.6), V(40, 30, 6.0), k))
s.update = u4

# ================================================================ 5: the beam reaches a ship at the horizon ; hero close-up of the lens
s = Shot('s5'); shots.append(s)
with s:
    lh5 = Lighthouse('lh5'); sh5 = Ship('sh5', (-6, -16, 0), 1.0, .25)
    L5 = Lens('L5', None, (60, 0, 3.4), 1.0, pedestal=True); fix_lights(L5); L5.pl.data.energy = 300; L5.pl['e0'] = 300
    b5 = Beams('b5', None, (60, 0, 3.4), 30, .5, 1.5)
    camera(s, 30, 4.0)
cut5 = loc_cut('cut5', 5)
AZ5 = math.atan2(-16, -6)
s.labels = [dict(word=8, text='BEAM', p=lambda: V(-2.8, -7.5, 6.6), dx=60, dy=-280, until=cut5)]
def u5(t, d, s=s):
    if t < cut5:
        lights(.75, .9); a = AZ5 - PI / NP - .45 + .12 * t; lh5.set(a, t, 1.0, 1.0)
        for o in L5.g.children_recursive: o.hide_render = True
        for B in b5.b:
            for o in B.children: o.hide_render = True
        k = ease(t / cut5); look(s.cam, lv(V(-10.0, -34.0, 2.5), V(-12.0, -38.0, 3.5), k), lv(V(-2.0, -6.0, 4.0), V(-2.4, -6.5, 4.2), k))
    else:
        lights(.9, 1.1); q = t - cut5
        for o in L5.g.children_recursive: o.hide_render = False
        a = .5 * q; L5.set(a, 1.0, t); b5.set(a + 1.0, .35, 1.0)
        k = ease(q / (d - cut5)); look(s.cam, lv(V(63.6, -5.4, 4.7), V(62.7, -4.5, 4.1), k), V(60, 0, 3.5))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
