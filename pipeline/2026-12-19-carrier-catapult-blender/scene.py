# Aircraft carrier catapult — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *
import wiw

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
def lights(mul=1.0, key=None, dx=0.0):
    for k, l in env['lights'].items():
        l.location = _L0[k][0] + V(dx, 0, 0); l.data.energy = _L0[k][1] * (key if (k == 'key' and key is not None) else mul)

def vis(g, on):
    for o in [g] + list(g.children_recursive): o.hide_render = not on
def k01(t, a, b): return clamp((t - a) / (b - a), 0, 1)
def ss(x): x = clamp(x, 0, 1); return x * x * (3 - 2 * x)
def bump(x, w): return math.exp(-(x / w) ** 2)
def place_tube(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (o.scale.x, o.scale.y, max(d.length, 1e-3))
def utube(r, mat, parent, v=10): return cyl(r, 1.0, (0, 0, -60), mat, 0, parent, verts=v)

DZ = 1.2   # flight deck height
RY = (0, PI / 2, 0)   # rotate a Z-axis cylinder/cone to lie along +X
M = dict(
    deck=paint((.045, .05, .056), .62, .15, .25, 'deck'), hull=paint((.17, .18, .2), .42, .4, .5, 'hull'), hull2=paint((.09, .1, .11), .45, .4, .4, 'hull2'),
    jet=paint((.25, .28, .32), .33, .35, .85, 'jet'), jet2=paint((.13, .15, .18), .35, .35, .8, 'jet2'), radome=paint((.07, .075, .08), .3, .2, .8, 'radome'),
    chrome=metal((.92, .92, .94), .08, 'chrome'), steel=metal((.62, .64, .68), .25, 'steel'), dark=paint((.012, .012, .015), .5, 0, .2, 'dark'),
    rubber=paint((.03, .03, .035), .6, 0, .1, 'rubber'), canopy=glass((.95, .7, .35), .02, name='canopy'), cylg=glass((.92, .97, 1.0), .02, name='cylg'),
    yel=paint((.95, .62, .06), .38, 0, .7, 'yel'), white=paint((.85, .86, .88), .45, 0, .3, 'whiteP'), red=paint((.75, .05, .03), .35, 0, .7, 'redP'),
    win=glow(CYAN, 2.0, 'win'), port=glow((1.0, .75, .4), 3.0, 'port'),
)

# ---------------------------------------------------------------- the ship: a generic flight-deck section with the catapult underneath (track along +X at y=0)
class Carrier:
    def __init__(self, name, mode='steam'):
        self.name = name; self.mode = mode
        self.g = g = group((0, 0, 0), None, name); self.hn = hn = group((0, 0, 0), g, name + 'hn'); self.cp = cp = group((0, 0, 0), g, name + 'cp')
        # deck: far half, near-aft piece, near-fwd piece (cp — removed for cutaway views)
        box((24, 3.17, .12), (5, 1.615, DZ - .06), M['deck'], .02, g)
        box((5.5, 3.17, .12), (-4.25, -1.615, DZ - .06), M['deck'], .02, g)
        box((18.5, 3.17, .12), (7.75, -1.615, DZ - .06), M['deck'], .02, cp)
        box((24, .08, .1), (5, 3.2, DZ - .03), M['hull2'], .02, g); box((24, .08, .1), (5, -3.2, DZ - .03), M['hull2'], .02, hn)
        box((.1, 6.4, .1), (17.0, 0, DZ - .03), M['hull2'], .02, g)
        box((18, .06, .02), (7.5, 0, DZ - .07), M['dark'], 0, g)
        self.ta = glow(AMBER, 6, name + 'ta')
        box((18, .03, .012), (7.5, .16, DZ + .003), self.ta, 0, g); box((18, .03, .012), (7.5, -.16, DZ + .003), self.ta, 0, cp)
        for i in range(14): box((.7, .06, .01), (-6 + i * 1.6, 1.5, DZ + .003), M['white'], 0, g)
        for i in range(11): box((.7, .06, .01), (-.5 + i * 1.6, -1.5, DZ + .003), M['white'], 0, cp)
        box((.06, 3.0, .01), (-1.6, 1.6, DZ + .003), M['yel'], 0, g)
        # catapult track lights (chase)
        self.tl = []
        for i in range(17):
            m = glow(BLUE, 3, name + 'tl%d' % i); self.tl.append(m); x = .5 + i * 1.0
            cyl(.04, .02, (x, .42, DZ + .005), m, .005, g, verts=16); cyl(.04, .02, (x, -.42, DZ + .005), m, .005, cp, verts=16)
        # island (aft, starboard)
        I = group((-5.6, 2.45, DZ), g, name + 'isl')
        box((2.4, 1.1, 1.5), (0, 0, .75), M['hull'], .05, I); box((2.0, 1.0, .8), (.1, 0, 1.9), M['hull'], .05, I)
        box((2.02, 1.02, .14), (.1, 0, 2.05), M['win'], .01, I); box((1.4, .9, .5), (.1, 0, 2.55), M['hull2'], .04, I)
        cyl(.06, 1.4, (.2, 0, 3.4), M['steel'], .01, I); box((.06, .9, .5), (.2, 0, 3.3), M['hull2'], .02, I, rot=(0, 0, .3))
        for z in (3.7, 3.95): box((.04, .6, .04), (.2, 0, z), M['steel'], .01, I)
        torus(.14, .02, (.2, 0, 4.1), glow(MAG, 8, name + 'bcn'), I, seg=24, rseg=6)
        for x in (-.8, -.3, .2, .7): box((.3, .02, .5), (x, -.56, .7), M['hull2'], .01, I)
        # hull walls
        H = DZ - .12
        box((24, .1, H), (5, 3.15, H / 2), M['hull'], .02, g); box((.1, 6.4, H), (-7, 0, H / 2), M['hull'], .02, g); box((.1, 6.4, H), (17, 0, H / 2), M['hull'], .02, g)
        for x in range(-6, 17, 2): box((.12, .35, H - .05), (x, 2.95, H / 2), M['hull2'], .02, g)
        box((24, .04, .05), (5, 3.05, .3), glow(AMBER, 3, name + 'ia'), 0, g)
        for y in (-1.3, 1.3): box((24, .14, .12), (5, y, DZ - .18), M['hull2'], .02, g)
        box((24, .1, H), (5, -3.15, H / 2), M['hull'], .02, hn)
        for z in (.3, .62): box((24, .05, .05), (5, -3.22, z), M['hull2'], .02, hn)
        for i in range(16): cyl(.055, .04, (-6 + i * 1.5, -3.21, .88), M['port'], .006, hn, rot=(PI / 2, 0, 0), verts=16)
        for i in range(25):
            x = -6.5 + i * 1.0; cyl(.018, .32, (x, -3.25, DZ + .16), M['steel'], 0, hn, verts=8)
        tube((-7, -3.25, DZ + .32), (17, -3.25, DZ + .32), .018, M['steel'], hn, 8); tube((-7, -3.25, DZ + .18), (17, -3.25, DZ + .18), .012, M['steel'], hn, 8)
        # shuttle carriage (moves): crosshead under the deck, blade through the slot, shuttle on top
        self.xh = xh = group((0, 0, 0), g, name + 'xh')
        box((.55, .24, .1), (0, 0, DZ + .05), M['yel'], .03, xh); box((.57, .26, .02), (0, 0, DZ + .015), glow(AMBER, 10, name + 'sh'), 0, xh)
        box((.12, .12, .1), (.2, 0, DZ + .13), M['chrome'], .02, xh); box((.3, .03, .3), (0, 0, DZ - .12), M['steel'], .01, xh)
        if mode == 'steam':
            box((.6, .64, .08), (0, 0, 1.0), M['steel'], .02, xh)
            for y in (-.22, .22):
                box((.12, .03, .1), (0, y, .95), M['steel'], .01, xh)
                cyl(.118, .5, (0, y, .8), M['chrome'], .02, xh, rot=RY); torus(.118, .012, (.2, y, .8), M['steel'], xh, rot=RY, seg=32, rseg=6); torus(.118, .012, (-.2, y, .8), M['steel'], xh, rot=RY, seg=32, rseg=6)
            self.steamM = glow((.75, .9, 1.0), 0.0, name + 'steam'); self.steam = []
            for y in (-.22, .22):
                cyl(.13, 17.5, (7.75, y, .8), M['cylg'], 0, g, rot=RY, verts=36); box((17.5, .035, .015), (7.75, y, .935), M['dark'], 0, g)
                for i in range(12): torus(.14, .022, (-.8 + i * 1.5, y, .8), M['steel'], g, rot=RY, seg=36, rseg=6)
                o = cyl(.112, 1.0, (0, y, .8), self.steamM, 0, g, rot=RY, verts=24); o.visible_shadow = False; self.steam.append(o)
                cyl(.2, .9, (17.1, y, .8), M['steel'], .03, g, rot=RY); torus(.2, .03, (16.7, y, .8), M['chrome'], g, rot=RY, seg=36, rseg=6)
            for x in range(0, 17, 3): box((.14, .8, .58), (x + .5, 0, .29), M['hull2'], .02, g)
            # steam valve block + receiver tank
            box((.45, .85, .5), (-1.3, 0, .8), M['steel'], .04, g); cyl(.09, .06, (-1.3, .46, .95), M['chrome'], .01, g, rot=(PI / 2, 0, 0))
            torus(.16, .025, (-1.3, .5, .7), M['red'], g, rot=(PI / 2, 0, 0), seg=32, rseg=6)
            cyl(.42, 2.2, (-4.0, 1.7, .5), M['hull2'], .05, g, rot=RY); [torus(.43, .03, (-4.0 + dx, 1.7, .5), M['steel'], g, rot=RY, seg=48, rseg=6) for dx in (-.8, 0, .8)]
            self.pipeM = glow((.75, .9, 1.0), 0.0, name + 'pipe')
            tube((-2.9, 1.7, .5), (-1.3, 1.7, .5), .07, M['steel'], g, 16); tube((-1.3, 1.7, .5), (-1.3, .4, .8), .07, M['steel'], g, 16)
            tube((-2.9, 1.7, .5), (-1.3, 1.7, .5), .04, self.pipeM, g, 12); tube((-1.3, 1.7, .5), (-1.3, .4, .8), .04, self.pipeM, g, 12)
        else:   # electromagnetic: a long row of coil blocks (linear motor) under the shuttle
            box((.9, .7, .06), (0, 0, 1.03), M['steel'], .02, xh); box((.9, .06, .3), (0, .3, .88), M['steel'], .01, xh); box((.9, .06, .3), (0, -.3, .88), M['steel'], .01, xh)
            self.coil = []
            for i in range(36):
                x = -.5 + i * .5; m = glow(CYAN, 0.6, name + 'c%d' % i); self.coil.append((x, m))
                box((.44, .5, .1), (x, 0, .62), M['hull2'], .02, g); box((.36, .46, .2), (x, 0, .78), m, .02, g)
                box((.4, .04, .06), (x, .25, .68), M['steel'], .01, g); box((.4, .04, .06), (x, -.25, .68), M['steel'], .01, g)
            box((18.5, .9, .2), (8.0, 0, .45), M['hull2'], .03, g)
            for x in range(0, 17, 3): box((.14, .8, .35), (x + .5, 0, .17), M['hull2'], .02, g)
        # holdback fitting on deck (stays behind)
        self.hbM = glow(RED, 0.0, name + 'hb')
        box((.2, .2, .06), (-.95, 0, DZ + .03), M['steel'], .02, g)
        self.hb = tube((-.95, 0, DZ + .05), (-.05, 0, DZ + .2), .028, M['steel'], g, 12); self.hbg = tube((-.85, 0, DZ + .07), (-.15, 0, DZ + .19), .034, self.hbM, g, 12)
        # jet blast deflector (hinged panel behind the jet)
        self.jbd = J = group((-4.9, 0, DZ), g, name + 'jbd')
        box((.08, 3.2, 1.3), (0, 0, .65), M['hull2'], .02, J)
        for z in (.2, .5, .8, 1.1): box((.12, 3.2, .06), (-.06, 0, z), M['steel'], .02, J)
        box((.1, 3.22, .04), (.02, 0, 1.3), glow(AMBER, 10, name + 'jb'), 0, J)
        box((.2, 3.4, .06), (-4.9, 0, DZ + .03), M['steel'], .02, g)
    def setx(self, x):
        self.xh.location.x = x
        if self.mode == 'steam':
            a, b = -1.05, x - .25
            for o in self.steam: o.location.x = (a + b) / 2; o.scale.z = max(b - a, .01)
    def cut(self, on): vis(self.hn, not on); vis(self.cp, not on)
    def chase(self, t, speed=6.0, s=1.0):
        for i, m in enumerate(self.tl): set_glow(m, None, 2 + s * 22 * bump(((i - t * speed) % 20) - 2, 1.2))
    def coils(self, x, s=1.0):
        for cx, m in self.coil: set_glow(m, CYAN if cx < x else MAG, .6 + s * 20 * bump(cx - x - .6, .8))

# ---------------------------------------------------------------- generic twin-engine jet (nose along +X); origin = nose-wheel contact point
class Jet:
    def __init__(self, name):
        self.g = g = group((0, 0, DZ), None, name); B = group((0, 0, 0), g, name + 'b'); self.b = B
        cyl(.36, 3.0, (-1.6, 0, .75), M['jet'], .02, B, rot=RY)
        cone(.36, .22, .9, (.35, 0, .75), M['jet'], 0, B, rot=RY); cone(.22, .0, .7, (1.15, 0, .75), M['radome'], 0, B, rot=RY)
        c = sphere(.3, (-.1, 0, 1.0), M['canopy'], B, 32); c.scale = (2.1, .85, .85); box((1.1, .05, .04), (-.15, 0, 1.24), M['jet2'], .01, B)
        for y in (-.42, .42):
            box((1.6, .32, .44), (-1.15, y, .68), M['jet'], .06, B); box((.06, .26, .36), (-.33, y, .68), M['dark'], .01, B)
            box((1.0, .05, .05), (-1.0, y * 1.12, .9), M['jet2'], .01, B)
        R = [(-.6, .32), (-2.5, 2.3), (-3.05, 2.3), (-3.0, .32)]; L = [(u, -v) for u, v in reversed(R)]
        for P in (R, L): extrude(P, .07, M['jet'], (0, 0, .68), .02, B, plane='XY')
        for P in ([(-.1, .2), (-.75, .5), (-1.2, .5), (-1.0, .2)], [(-.1, -.2), (-1.0, -.2), (-1.2, -.5), (-.75, -.5)]): extrude(P, .04, M['jet'], (0, 0, .78), .01, B, plane='XY')
        self.edge = glow(CYAN, 8, name + 'edge')
        for sy in (1, -1):
            tube((-.6, .32 * sy, .7), (-2.5, 2.3 * sy, .7), .018, self.edge, B, 8); box((.4, .05, .05), (-2.8, 2.3 * sy, .7), glow(RED if sy > 0 else GREEN, 12, name + 'nl%d' % sy), .01, B)
            extrude([(-3.05, .25 * sy), (-3.75, 1.25 * sy), (-4.05, 1.25 * sy), (-3.95, .25 * sy)][::sy], .05, M['jet'], (0, 0, .72), .01, B, plane='XY')
            f = extrude([(-2.75, 0), (-3.95, 0), (-4.05, 1.05), (-3.7, 1.05)], .06, M['jet'], (0, .3 * sy, .95), .02, B, plane='XZ', rot=(-.35 * sy, 0, 0))
            box((.3, .07, .04), (-3.85, .3 * sy + .37 * sy, 1.98), self.edge, .01, B, rot=(-.35 * sy, 0, 0))
        self.noz = glow(AMBER, 2, name + 'noz'); self.ab = glow((1.0, .45, .1), 0, name + 'ab'); self.abc = []
        for y in (-.19, .19):
            cyl(.19, .5, (-3.3, y, .72), M['jet2'], .02, B, rot=RY); cone(.19, .15, .35, (-3.72, y, .72), M['steel'], 0, B, rot=RY)
            cyl(.13, .02, (-3.88, y, .72), self.noz, 0, B, rot=RY)
            c = cone(.13, .0, 1.0, (-4.4, y, .72), self.ab, 0, B, rot=(0, -PI / 2, 0)); c.visible_shadow = False; self.abc.append(c)
        # landing gear
        tube((0, 0, .12), (-.05, 0, .55), .035, M['chrome'], B, 12)
        for y in (-.07, .07): cyl(.12, .06, (0, y, .12), M['rubber'], .02, B, rot=(PI / 2, 0, 0)); cyl(.06, .065, (0, y, .12), M['steel'], .01, B, rot=(PI / 2, 0, 0))
        for y in (-.9, .9):
            tube((-2.25, y, .17), (-2.2, y * .7, .62), .045, M['chrome'], B, 12); cyl(.17, .1, (-2.25, y, .17), M['rubber'], .02, B, rot=(PI / 2, 0, 0)); cyl(.08, .105, (-2.25, y, .17), M['steel'], .01, B, rot=(PI / 2, 0, 0))
        self.lb = group((.02, 0, .24), B, name + 'lb'); tube((0, 0, 0), (.28, 0, 0), .025, M['yel'], self.lb, 10); box((.06, .08, .05), (.28, 0, 0), M['chrome'], .01, self.lb)
        self.lb.rotation_euler.y = .47
    def set(self, x, z=0.0, pitch=0.0, power=0.15, shake=0.0):
        self.g.location = (x, 0, DZ + z); self.g.rotation_euler.y = -pitch
        self.b.location.z = shake
        set_glow(self.noz, mix_col(AMBER, (1, .3, .05), power), 2 + 40 * power); set_glow(self.ab, None, 14 * power)
        for c in self.abc: c.scale = (1, 1, max(.02, power)); c.location.x = -3.9 - .5 * max(.02, power)
    def nose(self): return wpos(self.b, (1.2, 0, .75))
    def noz_p(self): return wpos(self.b, (-3.9, -.19, .72))

class Streaks:
    """Glowing wind/speed lines moving along -X."""
    def __init__(self, n, box_, col, name, r=.012, seed=3):
        rn = random.Random(seed); self.m = glow(col, 10, name); self.o = []; self.box = box_
        for i in range(n):
            o = utube(r, self.m, None, 6); o.visible_shadow = False
            self.o.append((o, rn.random(), rn.uniform(*box_[1]), rn.uniform(*box_[2]), rn.uniform(.8, 1.6)))
    def set(self, t, speed, s=1.0, x0=None):
        (xa, xb), _, _ = self.box; set_glow(self.m, None, 10 * s)
        for o, ph, y, z, L in self.o:
            x = xb - ((ph * (xb - xa) + t * speed) % (xb - xa)); place_tube(o, (x, y, z), (x + L, y, z))
            o.hide_render = s <= .01

shots = []
X3 = 1.6   # how far the steam shot pushes the jet before the launch shot takes over
def xl(t): return X3 + 14.4 * (t / loc_cut('cut4', 4)) ** 2   # launch run along the deck
# ================================================================ 0: hero — a jet on the catapult ; then the whole track
s = Shot('s0'); shots.append(s)
with s:
    cv0 = Carrier('cv0'); jt0 = Jet('jt0'); camera(s, 30, 4.0)
cut0 = loc_cut('cut0', 0)
s.labels = [dict(word=9, text='CATAPULT TRACK', p=lambda: V(9.5, -.42, DZ), dx=0, dy=-640, **{'from': cut0})]
def u0(t, d, s=s):
    lights(1.0, 1.2); cv0.setx(.45); jt0.set(0, power=.12, shake=.003 * math.sin(t * 40)); cv0.jbd.rotation_euler.y = -.55; cv0.chase(t, 6, .6 if t < cut0 else 1.0)
    if t < cut0:
        k = ease(t / cut0); look(s.cam, lv(V(5.6, -4.6, 1.75), V(4.4, -3.7, 1.95), k), lv(V(-1.2, .2, 1.85), V(-1.0, .2, 1.9), k))
    else:
        k = ease((t - cut0) / (d - cut0)); look(s.cam, lv(V(18.5, -6.5, 6.2), V(16.5, -5.2, 4.6), k), lv(V(5.0, 0, 1.4), V(4.0, .3, 1.5), k))
s.update = u0

# ================================================================ 1: under the deck — two long cylinders ; the shuttle hooks the nose gear
s = Shot('s1'); shots.append(s)
with s:
    cv1 = Carrier('cv1'); jt1 = Jet('jt1'); camera(s, 30, 3.0)
cut1 = loc_cut('cut1', 1)
s.labels = [dict(word=4, text='TWO LONG CYLINDERS', p=lambda: V(4.0, -.22, .8), dx=-60, dy=280, until=cut1),
            dict(word=8, text='SHUTTLE', p=lambda: wpos(cv1.xh, (.1, 0, DZ + .1)), dx=140, dy=-300, **{'from': cut1}),
            dict(word=17, text='NOSE GEAR', p=lambda: wpos(jt1.b, (0, -.07, .3)), dx=-230, dy=-200, **{'from': cut1})]
def u1(t, d, s=s):
    lights(1.0, 1.2); cv1.cut(True); cv1.setx(.45); jt1.set(0, power=.1); cv1.jbd.rotation_euler.y = -.55; cv1.chase(t, 6, .6)
    jt1.lb.rotation_euler.y = lerp(-.35, .47, ss(k01(t, W(1, 14), W(1, 16))))
    if t < cut1:
        k = ease(t / cut1); look(s.cam, lv(V(6.0, -3.2, 1.0), V(5.0, -2.9, 1.0), k), lv(V(.8, 0, .7), V(.5, 0, .72), k))
    else:
        k = ease((t - cut1) / (d - cut1)); look(s.cam, lv(V(2.3, -2.6, 1.2), V(1.75, -2.15, 1.28), k), lv(V(.15, 0, 1.15), V(.2, 0, 1.2), k))
s.update = u1

# ================================================================ 2: full power, held back by the holdback bar
s = Shot('s2'); shots.append(s)
with s:
    cv2 = Carrier('cv2'); jt2 = Jet('jt2'); camera(s, 30, 4.0)
cut2 = W(2, 7) - .1
s.labels = [dict(word=4, text='FULL POWER', p=lambda: jt2.noz_p(), dx=160, dy=-260, until=cut2),
            dict(word=8, text='HOLDBACK BAR', p=lambda: V(-.5, 0, DZ + .14), dx=-120, dy=-300, **{'from': cut2})]
def u2(t, d, s=s):
    lights(1.0, 1.2); cv2.setx(.45); cv2.chase(t, 6, .6); cv2.jbd.rotation_euler.y = -.55
    pw = lerp(.12, 1.0, ss(k01(t, W(2, 3), W(2, 5)))); jt2.set(0, power=pw, shake=.006 * pw * math.sin(t * 53))
    set_glow(cv2.hbM, None, 14 * ss(k01(t, W(2, 8) - .1, W(2, 8) + .2)))
    if t < cut2:
        k = ease(t / cut2); look(s.cam, lv(V(-10.0, -5.2, 5.6), V(-8.6, -4.3, 4.7), k), lv(V(-2.4, 0, 1.6), V(-2.2, 0, 1.6), k))
    else:
        k = ease((t - cut2) / (d - cut2)); look(s.cam, lv(V(1.2, -2.9, 1.55), V(.9, -2.6, 1.48), k), lv(V(-.45, 0, 1.3), V(-.45, 0, 1.3), k))
s.update = u2

# ================================================================ 3: steam floods the cylinders, pistons drive forward (slow motion)
s = Shot('s3'); shots.append(s)
with s:
    cv3 = Carrier('cv3'); jt3 = Jet('jt3'); camera(s, 24, 3.2)
tD = W(3, 10) - .1
def px3(t): return (X3) * (k01(t, tD, DUR(3)) ** 2)
s.labels = [dict(word=2, text='HIGH-PRESSURE STEAM', p=lambda: V(-.6, -.22, .8), dx=120, dy=330, until=tD),
            dict(word=12, text='PISTONS', p=lambda: wpos(cv3.xh, (0, -.22, .8)), dx=60, dy=260)]
def u3(t, d, s=s):
    lights(1.0, 1.2); cv3.cut(True); cv3.chase(t, 6, .6); cv3.jbd.rotation_euler.y = -.55
    x = px3(t); cv3.setx(.45 + x); jt3.set(x, power=1.0, shake=.006 * math.sin(t * 53))
    st = ss(k01(t, W(3, 1), W(3, 8))); set_glow(cv3.steamM, (.3, .7, 1.0), 1.0 + 7.0 * st); set_glow(cv3.pipeM, None, 2 + 18 * st * (.6 + .4 * math.sin(t * 9) ** 2))
    set_glow(cv3.hbM, None, 12 * (1 - k01(t, tD, tD + .2)))
    cv3.hbg.hide_render = t > tD + .2
    k = ease(t / d); look(s.cam, lv(V(-2.4, -1.3, .6), V(-1.0 + x, -1.2, .6), k), lv(V(.2, -.1, .85), V(1.8 + x, -.1, .88), k))
s.update = u3

# ================================================================ 4: launch run down the deck ; wind over the deck adds lift
s = Shot('s4'); shots.append(s)
with s:
    cv4 = Carrier('cv4'); jt4 = Jet('jt4'); sp4 = Streaks(26, ((-6, 18), (-2.8, 2.8), (DZ + .05, DZ + .25)), (.8, .9, 1.0), 'sp4', .008)
    wd4 = Streaks(70, ((-2, 34), (-3.0, 3.0), (DZ + .3, DZ + 4.0)), CYAN, 'wd4', .02, 7); camera(s, 30, 4.0)
cut4 = loc_cut('cut4', 4)
def jet4(t):
    if t < cut4: x = xl(t); return x, 0.0, 0.0
    q = t - cut4; x = 16 + 5.0 * q; z = .55 * q * q + .25 * q; return x, z, min(.35, .14 * q + .05 * q * q)
s.labels = [dict(word=1, text='HOLDBACK RELEASES', p=lambda: V(-.5, 0, DZ + .12), dx=120, dy=-300, until=cut4 - .6),
            dict(word=12, text='WIND OVER THE DECK', p=lambda: V(jt4.g.location.x - 2.5, -1.0, DZ + 1.5), dx=-40, dy=-330, **{'from': cut4}),
            dict(word=16, text='MORE AIR OVER THE WINGS', p=lambda: wpos(jt4.b, (-1.5, -1.6, .7)), dx=-60, dy=260, **{'from': cut4})]
def u4(t, d, s=s):
    lights(1.0, 1.2); cv4.jbd.rotation_euler.y = -.55; x, z, p = jet4(t); jt4.set(x, z, p, power=1.0); cv4.hbg.hide_render = True; cv4.hb.hide_render = False
    if t < cut4:
        cv4.setx(.45 + x); cv4.chase(t, 9, 1.0); sp4.set(t, 22 * k01(t, .3, 1.5), k01(t, .4, 1.0)); wd4.set(t, 0, 0)
        cx = x * .82 + 3.0; look(s.cam, V(cx, -5.0, 2.25), V(x + .2, 0, 1.85))
    else:
        q = t - cut4; cv4.setx(16.2); cv4.chase(t, 6, .4); sp4.set(t, 0, 0); wd4.set(q, 9.0, 1.0)
        k = ease(q / (d - cut4)); look(s.cam, V(lerp(14.0, x - 1.0, ss(q / 1.2)) - 1.5, -14.0, DZ + 1.2 + .6 * z), V(lerp(14.0, x - 1.0, ss(q / 1.2)), 0, DZ + .9 + .7 * z))
s.update = u4

# ================================================================ 5: newer carriers — electromagnets push the shuttle ; final climb-out
s = Shot('s5'); shots.append(s)
with s:
    cv5 = Carrier('cv5', 'emals'); jt5 = Jet('jt5'); camera(s, 24, 3.5)
cut5 = loc_cut('cut5', 5)
def x5(t): return 9.0 * (t / cut5) ** 2
s.labels = [dict(word=3, text='ELECTROMAGNETS', p=lambda: V(x5(W(5, 3)) + 2.0, -.25, .85), dx=-60, dy=280, until=cut5),
            dict(word=7, text='SMOOTHER PUSH', p=lambda: wpos(cv5.xh, (0, 0, DZ + .1)), dx=-20, dy=-330, until=cut5)]
def u5(t, d, s=s):
    lights(1.0, 1.2); cv5.jbd.rotation_euler.y = -.55; cv5.hbg.hide_render = True
    if t < cut5:
        cv5.cut(True); x = x5(t); cv5.setx(.45 + x); jt5.set(x, power=1.0, shake=.004 * math.sin(t * 50)); cv5.coils(.45 + x, k01(t, .05, .4)); cv5.chase(t, 6, .5)
        look(s.cam, V(x * .8 - 2.2, -1.6, .55), V(x * .85 + 2.2, 0, .85))
    else:
        cv5.cut(False); q = t - cut5; cv5.setx(16.2); cv5.coils(-9, 0); cv5.chase(t, 6, .5)
        x = 17 + 6 * q; z = .7 + .9 * q + .5 * q * q; jt5.set(x, z, .22, power=1.0)
        look(s.cam, V(9.5 + 1.2 * q, -1.3, 1.45), V(x - 1.5, 0, DZ + z + .3))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
