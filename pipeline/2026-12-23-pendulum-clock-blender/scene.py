# Pendulum clock — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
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
def bump(x): return math.sin(PI * clamp(x, 0, 1))
def place_tube(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (1, 1, max(d.length, 1e-3))
def utube(r, mat, parent, v=12): o = cyl(r, 1.0, (0, 0, -60), mat, 0, parent, verts=v); o.visible_shadow = False; return o
def vis(g, on):
    g.hide_render = not on
    for o in g.children_recursive: o.hide_render = not on
RY = (PI / 2, 0, 0)          # cylinder / torus axis along Y (faces the camera)
def radial_rot(a): return (0, PI / 2 - a, 0)   # box long axis (Z) pointing at angle a in the XZ plane

M = dict(
    steel=metal((0.72, 0.74, 0.78), 0.22, 'steel'),
    chrome=metal((0.9, 0.9, 0.92), 0.08, 'chrome'),
    brass=metal((0.95, 0.68, 0.32), 0.2, 'brass'),
    brassD=metal((0.75, 0.48, 0.2), 0.3, 'brassD'),
    dark=paint((0.02, 0.02, 0.026), 0.35, 0.4, 0.7, 'dark'),
    plate=paint((0.035, 0.04, 0.06), 0.45, 0.3, 0.3, 'plate'),
    case=paint((0.06, 0.035, 0.03), 0.25, 0.2, 1.0, 'case'),
    caseD=paint((0.025, 0.02, 0.03), 0.3, 0.3, 0.9, 'caseD'),
    face=paint((0.62, 0.62, 0.66), 0.3, 0.05, 0.8, 'face'),
    red=paint((0.55, 0.06, 0.04), 0.3, 0.2, 1.0, 'redP'),
    glassC=glass((0.8, 0.92, 1.0), 0.02, name='glassC'),
    amb=glow(AMBER, 10, 'amb'), cyanE=glow(CYAN, 12, 'cyanE'), thin=glow(CYAN, 9, 'thinC'), blueE=glow(BLUE, 10, 'blueE'),
    dash=glow((1.0, .85, .55), 40, 'dash'),
)

# ---------------------------------------------------------------- parts
def gear(parent, loc, R, teeth, th, mat, kind='spur', spokes=5, rimglow=None, name='gear'):
    """Toothed wheel in the XZ plane (faces the camera), built from rim segments + spokes + hub. Rotate with .rotation_euler.y."""
    g = group(loc, parent, name); p = 2 * PI / teeth
    h = min(R * 0.12, 0.085) if kind == 'saw' else min(R * 0.08, 0.06)
    rr = R - h; rim = max(R * 0.12, 0.05); rin = rr - rim
    nseg = next(n for n in (6, 5, 4, 3, 2, 1) if teeth % n == 0); per = teeth // nseg
    for sgm in range(nseg):
        a0 = sgm * per * p; pts = []
        for k in range(per):
            b = a0 + k * p
            prof = [(rr, 0), (R, .1), (rr, .999)] if kind == 'saw' else [(rr, 0), (R, .22), (R, .5), (rr, .72)]
            for r_, f in prof: pts.append((r_ * math.cos(b + f * p), r_ * math.sin(b + f * p)))
        a1 = a0 + per * p; pts.append((rr * math.cos(a1), rr * math.sin(a1)))
        for i in range(9):
            a = a1 + (a0 - a1) * i / 8; pts.append((rin * math.cos(a), rin * math.sin(a)))
        extrude(pts, th, mat, (0, 0, 0), 0.004, g)
    for i in range(spokes):
        a = i / spokes * 2 * PI + .3
        box((R * .07, th * .8, rin * .9), (rin * .5 * math.cos(a), 0, rin * .5 * math.sin(a)), mat, .008, g, rot=radial_rot(a))
    cyl(R * .2, th * 1.8, (0, 0, 0), mat, .01, g, rot=RY, verts=32)
    cyl(R * .07, th * 2.6, (0, 0, 0), M['steel'], .005, g, rot=RY, verts=16)
    if rimglow is not None: torus(rin, 0.012, (0, -th / 2 - .006, 0), rimglow, g, rot=RY, seg=96, rseg=6)
    return g

def dial(parent, loc, R=1.25):
    d = group(loc, parent, 'dial')
    cyl(R, .06, (0, 0, 0), M['face'], .02, d, rot=RY, verts=96)
    torus(R, .055, (0, -.03, 0), M['brass'], d, rot=RY, seg=96, rseg=10)
    torus(R * .74, .008, (0, -.032, 0), M['dark'], d, rot=RY, seg=96, rseg=5)
    for i in range(60):
        a = PI / 2 - i / 60 * 2 * PI; big = i % 5 == 0; r = R * (.83 if big else .86)
        box((.06 if big else .025, .012, .2 if big else .08), (r * math.cos(a), -.035, r * math.sin(a)),
            M['amb'] if big else M['dark'], 0, d, rot=radial_rot(a))
    D = dict(g=d)
    D['hour'] = group((0, -.06, 0), d, 'hh'); box((.09, .015, R * .5), (0, 0, R * .2), M['dark'], .005, D['hour'])
    D['min'] = group((0, -.075, 0), d, 'mh'); box((.06, .015, R * .78), (0, 0, R * .34), M['dark'], .005, D['min'])
    box((.1, .015, .2), (0, 0, -.1), M['dark'], .005, D['min'])
    cyl(.07, .05, (0, -.1, 0), M['brass'], .01, d, rot=RY, verts=24)
    return D

class Movement:
    """Clock movement. Origin = anchor pivot. Gear train in front of the back plate (y=.5), pendulum behind it (y=.75)."""
    L = 5.6; PZ = .6
    def __init__(s, parent, loc, name='mv', pend=True):
        s.g = g = group(loc, parent, name)
        box((2.9, .08, 4.55), (.3, .5, -1.85), M['plate'], .04, g)
        for x in (-1.0, 1.6):
            for z in (.2, -3.9): cyl(.045, .03, (x, .45, z), M['chrome'], .01, g, rot=RY, verts=16)
        for (x, z, w, hh, m) in ((.3, .4, 2.9, .03, M['amb']), (.3, -4.1, 2.9, .03, M['amb']), (-1.15, -1.85, .03, 4.5, M['blueE']), (1.75, -1.85, .03, 4.5, M['blueE'])):
            box((w, .03, hh), (x, .45, z), m, 0, g)
        s.rims = []; s.gears = []
        specs = [(0, -.75, 0, .5, 30, 'saw'), (.62, -1.55, -.12, .55, 48, 'spur'), (-.15, -2.35, 0, .62, 60, 'spur'), (.7, -3.3, -.12, .7, 72, 'spur')]
        for i, (x, z, y, R, n, k) in enumerate(specs):
            rg = glow(AMBER if i else CYAN, 4, name + 'rim%d' % i); s.rims.append(rg)
            s.gears.append(gear(g, (x, y, z), R, n, .06, M['brass'], k, 5 if i % 2 else 6, rg, name + 'g%d' % i))
            cyl(.035, .5 - y + .2, (x, (y - .2 + .5) / 2, z), M['steel'], .005, g, rot=RY, verts=12)
            if i: gear(s.gears[i], (0, .12 if y < 0 else -.12, 0), .16, 10, .07, M['steel'], 'spur', 0, None, 'pin')
        # drum, cord, weight
        s.drum = group((.7, -.42, -3.3), g, 'drum')
        cyl(.28, .42, (0, 0, 0), M['steel'], .02, s.drum, rot=RY, verts=48)
        for yy in (-.21, .21): cyl(.36, .03, (0, yy, 0), M['brassD'], .01, s.drum, rot=RY, verts=48)
        for k in range(7): torus(.282, .012, (0, -.18 + k * .06, 0), M['dark'], s.drum, rot=RY, seg=48, rseg=5)
        s.cord = utube(.015, M['steel'], g); s.dashes = [utube(.022, M['dash'], g) for _ in range(5)]
        s.wt = group((.98, -.42, -4.7), g, 'weight'); w = s.wt
        cyl(.22, 1.0, (0, 0, -.5), M['brass'], .03, w, verts=48)
        for z in (-.05, -.95): cyl(.235, .06, (0, 0, z), M['brassD'], .015, w, verts=48)
        torus(.225, .012, (0, 0, -.5), M['amb'], w, seg=48, rseg=6)
        torus(.07, .015, (0, 0, .07), M['steel'], w, rot=RY, seg=24, rseg=6)
        # anchor (pallets glow cyan when they push)
        s.anc = group((0, 0, 0), g, 'anchor'); a = s.anc
        s.palM = glow(CYAN, 6, name + 'pal')
        wc = Vector((0, 0, -.75))
        for sgn in (-1, 1):
            ang = PI / 2 - sgn * math.radians(40); d = Vector((math.cos(ang), 0, math.sin(ang)))
            pc = wc + d * .53; po = wc + d * .66
            tube((0, -.02, 0), (po.x, -.02, po.z), .045, M['steel'], a, 12)
            box((.07, .05, .14), (pc.x, -.02, pc.z), s.palM, .01, a, rot=radial_rot(ang))
            box((.1, .07, .05), (po.x, -.02, po.z), M['chrome'], .015, a, rot=radial_rot(ang))
        torus(.25, .025, (0, -.02, -.12), M['steel'], a, rot=RY, seg=32, rseg=6)
        cyl(.1, .14, (0, -.02, 0), M['brass'], .02, a, rot=RY, verts=32)
        cyl(.03, .75, (0, .3, 0), M['steel'], .005, a, rot=RY, verts=12)
        tube((0, .66, 0), (0, .66, -.75), .025, M['steel'], a, 10)
        tube((0, .66, -.75), (0, .76, -.75), .03, M['brass'], a, 10)
        # pendulum (behind the plate) hanging from a suspension block above it
        s.pen = group((0, .75, s.PZ), g, 'pend'); P = s.pen
        box((.5, .3, .14), (0, 0, .14), M['steel'], .03, g if False else P)
        box((.12, .02, .18), (0, 0, -.02), M['chrome'], .005, P)
        tube((0, 0, -.1), (0, 0, -s.L - .5), .03, M['steel'], P, 12)
        s.bob = group((0, 0, -s.L), P, 'bob')
        cyl(.4, .14, (0, 0, 0), M['brass'], .03, s.bob, rot=RY, verts=64)
        cyl(.3, .16, (0, 0, 0), M['brassD'], .02, s.bob, rot=RY, verts=64)
        s.bobM = glow(CYAN, 10, name + 'bobg'); torus(.4, .018, (0, -.075, 0), s.bobM, s.bob, rot=RY, seg=64, rseg=6)
        cyl(.07, .2, (0, 0, 0), M['steel'], .01, s.bob, rot=RY, verts=24)
        cyl(.05, .1, (0, 0, -.55), M['brass'], .01, P, verts=16)
        box((.7, .35, .1), (0, .75, s.PZ + .3), M['plate'], .03, g)                # suspension bracket
        s.pivM = glow(RED, 0, name + 'piv'); sphere(.1, (0, .75 - .17, s.PZ + .08), s.pivM, g, 16)
        if not pend: vis(P, False)
        s.cords(0)
    def cords(s, drop):
        s.wt.location.z = -4.7 - drop
        place_tube(s.cord, (.98, -.42, -3.3), (.98, -.42, -4.7 - drop + .08))
    def flow(s, t, on):
        L = 1.4
        for i, o in enumerate(s.dashes):
            q = (i / len(s.dashes) + t * .6) % 1.0; z = -3.3 - q * L * 1.0
            o.hide_render = not on or z < s.wt.location.z + .1
            if not o.hide_render: place_tube(o, (.98, -.42, z), (.98, -.42, z - .16))
    def set(s, phi, A, push=True, wbase=0.0):
        th = A * math.sin(phi)
        s.pen.rotation_euler.y = th; s.anc.rotation_euler.y = th * .9
        n = math.floor(phi / PI); fr = phi / PI - n; pr = ss(k01(fr, .3, .55)) if push else 0
        w = (n + pr) * math.radians(6) + wbase
        s.gears[0].rotation_euler.y = w; s.gears[1].rotation_euler.y = -w * .32
        s.gears[2].rotation_euler.y = w * .11; s.gears[3].rotation_euler.y = -w * .04; s.drum.rotation_euler.y = -w * .04
        s.pulse = bump(k01(fr, .3, .55)) if push else 0
        set_glow(s.palM, None, 6 + 45 * s.pulse)
        return th
    def at(s, x, y, z): return wpos(s.g, (x, y, z))
    def bobw(s): return wpos(s.bob, (0, -.1, 0))

def pend_stand(parent, xs, L, top=6.0):
    """Gantry with pendulums hanging at xs; returns list of (group, bob, glowmat)."""
    g = group((0, 0, 0), parent, 'stand'); out = []
    for x in (-2.6, 2.6):
        box((.22, .5, top), (x, 0, top / 2), M['plate'], .05, g); box((.7, .9, .12), (x, 0, .06), M['steel'], .03, g)
        box((.03, .03, top - .4), (x, -.26, top / 2), M['blueE'], 0, g)
        for z in (top - .3, .4): cyl(.04, .04, (x, -.27, z), M['chrome'], .01, g, rot=RY, verts=12)
    box((5.6, .5, .3), (0, 0, top + .1), M['plate'], .05, g); box((5.4, .03, .03), (0, -.26, top), M['amb'], 0, g)
    for i, (x, l) in enumerate(zip(xs, L)):
        box((.36, .4, .2), (x, 0, top - .15), M['steel'], .03, g)
        p = group((x, 0, top - .2), g, 'p%d' % i)
        tube((0, 0, 0), (0, 0, -l), .025, M['steel'], p, 10)
        b = group((0, 0, -l), p, 'b%d' % i)
        cyl(.3, .12, (0, 0, 0), M['brass'], .03, b, rot=RY, verts=48); cyl(.22, .14, (0, 0, 0), M['brassD'], .02, b, rot=RY, verts=48)
        gm = glow(CYAN if i != 2 else MAG, 10, 'pb%d' % i); torus(.3, .015, (0, -.065, 0), gm, b, rot=RY, seg=48, rseg=6)
        cyl(.05, .16, (0, 0, 0), M['steel'], .01, b, rot=RY, verts=16)
        out.append((p, b, gm))
    return g, out

def arc_beads(parent, n, mat):
    return [sphere(.035, (0, 0, -60), mat, parent, 8) for _ in range(n)]
def set_arc(beads, c, r, a0, a1, y=-.1):
    """Beads on an arc in the XZ plane around c, angles from straight down (radians, + = +x)."""
    n = len(beads)
    for i, o in enumerate(beads):
        a = a0 + (a1 - a0) * i / max(n - 1, 1); o.location = (c.x + r * math.sin(a), c.y + y, c.z - r * math.cos(a))

def ring_pulse(parent, mat):
    o = torus(1.0, .02, (0, 0, -60), mat, parent, rot=RY, seg=64, rseg=6); o.visible_shadow = False; return o
def set_pulse(o, m, c, q, rmax=.9, smax=30):
    if q <= 0 or q >= 1: o.location = (0, 0, -60); return
    o.location = c; o.scale = (.1 + q * rmax,) * 3; set_glow(m, None, smax * (1 - q))

def clock_case(parent, mv):
    """Generic tall-case clock around a movement (movement origin at case local (0,0,0))."""
    g = group((0, 0, 0), parent, 'case')
    for x in (-1.55, 1.95): box((.16, 2.0, 7.7), (x, .1, -2.35), M['case'], .04, g)
    box((3.7, .12, 7.7), (.2, 1.1, -2.35), M['caseD'], .02, g)
    box((3.9, 2.2, .25), (.2, .1, 1.45), M['case'], .05, g)
    extrude([(-2.0, 0), (2.0, 0), (1.4, .35), (.5, .55), (-.5, .55), (-1.4, .35)], 2.1, M['case'], (.2, .1, 1.57), .04, g)
    sphere(.12, (.2, -.96, 2.25), M['brass'], g, 24)
    box((4.1, 2.3, .22), (.2, .1, -6.1), M['case'], .05, g)
    box((3.6, .1, 5.55), (.2, -.92, -1.35), M['case'], .03, g)                       # hood front panel
    for (x, z, w, hh) in ((.2, 1.28, 3.5, .03), (.2, -4.08, 3.5, .03)): box((w, .03, hh), (x, -.98, z), M['amb'], 0, g)
    for x in (-1.45, 1.85): box((.03, .03, 5.4), (x, -.98, -1.35), M['blueE'], 0, g)
    box((3.4, .06, 1.75), (.2, -.92, -5.0), M['glassC'], .01, g)                      # trunk glass
    for (x, z, w, hh) in ((.2, -4.12, 3.5, .1), (.2, -5.9, 3.5, .1), (-1.48, -5.0, .1, 1.8), (1.88, -5.0, .1, 1.8)):
        box((w, .12, hh), (x, -.92, z), M['brass'], .02, g)
    for x in (-1.3, 1.7):
        for z in (.9, -3.8): cyl(.05, .04, (x, -.98, z), M['chrome'], .01, g, rot=RY, verts=16)
    D = dial(g, (.2, -1.0, -1.45), 1.3)
    return g, D

shots = []
# ================================================================ 0: hook — a tall clock with a swinging pendulum
s = Shot('s0'); shots.append(s)
with s:
    MV0 = Movement(None, (0, 0, 6.2), 'm0'); C0, D0 = clock_case(MV0.g, MV0)
    camera(s, 24, 4.0)
s.labels = [dict(word=3, text='PENDULUM', p=lambda: MV0.bobw(), dx=-150, dy=260),
            dict(word=8, text='~60× MORE ACCURATE', p=lambda: wpos(D0['g'], (0, -.1, .9)), dx=90, dy=-300, **{'from': W(0, 7)})]
def u0(t, d, s=s):
    rig(.95, 1.0); MV0.set(2 * PI * t / 2.0 + .4, math.radians(7))
    D0['min'].rotation_euler.y = math.radians(60 + t * 6); D0['hour'].rotation_euler.y = math.radians(305 + t * .5)
    k = ease(t / d); look(s.cam, lv(V(5.6, -12.5, 1.6), V(3.4, -9.6, 2.9), k), lv(V(.2, 0, 4.0), V(.2, 0, 3.7), k))
s.update = u0

# ================================================================ 1: early clocks drift ~15 min a day ; then the pendulum arrives
s = Shot('s1'); shots.append(s)
with s:
    A1 = group((0, 0, 3.2), None, 'a1'); D1 = dial(A1, (0, 0, 0), 1.6)
    box((3.8, .2, 3.8), (0, .2, 0), M['caseD'], .06, A1)
    for (x, z, w, hh) in ((0, 1.9, 3.8, .04), (0, -1.9, 3.8, .04), (-1.9, 0, .04, 3.8), (1.9, 0, .04, 3.8)): box((w, .04, hh), (x, .08, z), M['amb'], 0, A1)
    GH = group((0, -.09, 0), A1, 'ghost'); box((.05, .01, 1.26), (0, 0, .55), M['cyanE'], 0, GH)
    driftM = glow(MAG, 14, 'drift'); DB = arc_beads(A1, 26, driftM)
    B1 = group((0, 0, 0), None, 'b1'); MV1 = Movement(B1, (0, 0, 6.2), 'm1')
    camera(s, 26, 3.2)
cut1 = loc_cut('cut1', 1)
s.labels = [dict(word=2, text='TRUE TIME', p=lambda: wpos(GH, (0, 0, 1.2)), dx=-160, dy=-230, until=cut1),
            dict(word=4, text='ABOUT 15 MIN A DAY', p=lambda: wpos(A1, (.95, -.12, .95)), dx=60, dy=300, until=cut1),
            dict(word=10, text='HUYGENS, 1656', p=lambda: MV1.at(0, .6, MV1.PZ + .3), dx=-120, dy=-300, **{'from': W(1, 10) - .1}),
            dict(word=14, text='PENDULUM', p=lambda: MV1.bobw(), dx=150, dy=250, **{'from': W(1, 14) - .1})]
def u1(t, d, s=s):
    if t < cut1:
        vis(A1, True); vis(B1, False); rig(1.0, 1.05)
        q = ss(k01(t, .5, cut1 - .3)); dr = math.radians(90) * q
        D1['min'].rotation_euler.y = dr; D1['hour'].rotation_euler.y = math.radians(-60) + dr / 12
        for i, o in enumerate(DB):
            a = PI / 2 - dr * i / (len(DB) - 1); r = 1.05
            o.location = (r * math.cos(a), -.12, r * math.sin(a)); o.hide_render = q < .02
        set_glow(driftM, None, 14 + 6 * math.sin(t * 7))
        k = ease(t / cut1); look(s.cam, lv(V(1.4, -7.6, 3.6), V(.6, -6.4, 3.3), k), lv(V(0, 0, 3.2), V(.1, 0, 3.25), k))
    else:
        vis(A1, False); vis(B1, True); rig(1.0, 1.1); lt = t - cut1
        drop = 7.0 * (1 - ss(k01(lt, .0, 1.3))); MV1.pen.location.z = MV1.PZ + drop
        A = math.radians(7) * ss(k01(lt, 1.2, 2.2)); MV1.set(2 * PI * max(0, lt - 1.2) / 2.0, A, push=lt > 1.2)
        k = ease(lt / (d - cut1)); look(s.cam, lv(V(3.4, -8.6, 4.6), V(4.2, -9.6, 3.6), k), lv(V(.3, .4, 4.4), V(.3, .4, 3.6), k))
s.update = u1

# ================================================================ 2: swing time depends on length, not width ; ~1 m → 1 s per swing
s = Shot('s2'); shots.append(s)
with s:
    ST2, PS = pend_stand(None, (-1.7, 0, 1.7), (4.4, 4.4, 2.2))
    trM = [glow(CYAN, 8, 'tr0'), glow(CYAN, 8, 'tr1'), glow(MAG, 8, 'tr2')]
    TR = [arc_beads(None, 18, m) for m in trM]
    barM = glow(AMBER, 18, 'bar2'); BAR = box((.05, .05, 1.0), (0, 0, -60), barM, 0, None)
    TK = [box((.34, .05, .05), (0, 0, -60), barM, 0, None) for _ in range(2)]
    flM = glow(AMBER, 0, 'flash2'); FL = ring_pulse(None, flM)
    camera(s, 24, 4.0)
cut2 = loc_cut('cut2', 2)
LONG = 2.0; SHORT = LONG * math.sqrt(2.2 / 4.4)
AMP = [math.radians(14), math.radians(5), math.radians(9)]
def bob_w(i): return wpos(PS[i][1], (0, -.1, 0))
s.labels = [dict(word=5, text='SHORT = FASTER', p=lambda: bob_w(2), dx=110, dy=-280, until=cut2),
            dict(word=9, text='WIDE OR NARROW: SAME BEAT', p=lambda: (bob_w(0) + bob_w(1)) / 2, dx=-40, dy=300, **{'from': W(2, 8) - .1}, until=cut2),
            dict(word=14, text='ABOUT 1 M', p=lambda: V(.75, -.3, 3.6), dx=150, dy=-260, **{'from': W(2, 13)}),
            dict(word=18, text='1 SECOND PER SWING', p=lambda: bob_w(1), dx=-90, dy=280, **{'from': W(2, 17)})]
def u2(t, d, s=s):
    rig(1.0, 1.05)
    if t < cut2:
        for i, (p, b, gm) in enumerate(PS):
            vis(p, True); P_ = SHORT if i == 2 else LONG
            p.rotation_euler.y = AMP[i] * math.sin(2 * PI * t / P_)
            c = wpos(p); l = 4.4 if i < 2 else 2.2
            set_arc(TR[i], c, l, -AMP[i], AMP[i], -.2)
            for o in TR[i]: o.hide_render = False
        for o in [BAR] + TK: o.hide_render = True
        FL.location = (0, 0, -60)
        k = ease(t / cut2); look(s.cam, lv(V(2.2, -10.6, 3.6), V(.8, -9.6, 3.2), k), lv(V(0, 0, 3.2), V(0, 0, 3.1), k))
    else:
        lt = t - cut2
        vis(PS[0][0], False); vis(PS[2][0], False); vis(PS[1][0], True)
        for i in (0, 2):
            for o in TR[i]: o.hide_render = True
        A = math.radians(9); ph = 2 * PI * lt / LONG
        PS[1][0].rotation_euler.y = A * math.sin(ph)
        c = wpos(PS[1][0]); set_arc(TR[1], c, 4.4, -A, A, -.2)
        g = ss(k01(t, W(2, 13), W(2, 15)))
        BAR.hide_render = g < .01; BAR.location = (.75, -.3, c.z - 4.4 * g / 2); BAR.scale.z = max(.01, 4.4 * g)
        TK[0].location = (.75, -.3, c.z); TK[1].location = (.75, -.3, c.z - 4.4); TK[0].hide_render = g < .01; TK[1].hide_render = g < .98
        q = (lt / (LONG / 2) + .5) % 1.0                       # ring flash each time the bob turns around
        set_pulse(FL, flM, bob_w(1), q * 1.6, .55, 30)
        k = ease(lt / (d - cut2)); look(s.cam, lv(V(2.6, -7.4, 2.6), V(1.6, -6.6, 2.8), k), lv(V(.2, 0, 3.4), V(.2, 0, 3.0), k))
s.update = u2

# ================================================================ 3: friction would stop it ; a falling weight turns the escape wheel
s = Shot('s3'); shots.append(s)
with s:
    MV3 = Movement(None, (0, 0, 6.2), 'm3')
    camera(s, 26, 3.5)
cut3 = loc_cut('cut3', 3)
s.labels = [dict(word=1, text='FRICTION', p=lambda: MV3.at(0, .58, MV3.PZ + .08), dx=-140, dy=-260, until=cut3),
            dict(word=7, text='FALLING WEIGHT', p=lambda: wpos(MV3.wt, (.2, -.1, -.5)), dx=120, dy=260, **{'from': W(3, 7) - .1}),
            dict(word=12, text='ESCAPE WHEEL', p=lambda: MV3.at(-.35, -.1, -.4), dx=-140, dy=-280, **{'from': W(3, 12) - .1})]
def u3(t, d, s=s):
    rig(1.0, 1.1)
    if t < cut3:
        A = math.radians(9) * math.exp(-2.2 * t); MV3.set(2 * PI * t / 2.0, A, push=False)
        set_glow(MV3.pivM, None, 8 * ss(k01(t, .2, .8)) * (1 + .3 * math.sin(t * 12))); MV3.cords(0); MV3.flow(t, False)
        set_glow(MV3.bobM, RED, 6 * ss(k01(t, .2, .8)))
        for r in MV3.rims: set_glow(r, None, 2)
        k = ease(t / cut3); look(s.cam, lv(V(2.6, -10.0, 3.0), V(2.0, -9.0, 3.6), k), lv(V(.2, .4, 3.6), V(.2, .4, 3.9), k))
    else:
        lt = t - cut3; set_glow(MV3.pivM, None, 0); set_glow(MV3.bobM, CYAN, 10)
        A = math.radians(7) * ss(k01(lt, .0, 1.0)); MV3.set(2 * PI * lt / 1.6, A, push=True)
        MV3.cords(.6 * ss(k01(lt, 0, d - cut3))); MV3.flow(lt, True)
        for i, r in enumerate(MV3.rims): set_glow(r, None, 3 + 22 * bump(((lt - (3 - i) * .22) % 1.2) / .6))
        k = ease(lt / (d - cut3)); look(s.cam, lv(V(4.6, -7.4, 3.4), V(3.6, -6.6, 4.2), k), lv(V(.4, 0, 4.0), V(.3, 0, 4.4), k))
s.update = u3

# ================================================================ 4: the anchor rocks ; slow motion: one tooth escapes, tiny push, tick
s = Shot('s4'); shots.append(s)
with s:
    MV4 = Movement(None, (0, 0, 6.2), 'm4')
    tkM = glow(AMBER, 0, 'tick4'); TKR = ring_pulse(None, tkM)
    tkM2 = glow(CYAN, 0, 'tick4b'); TKR2 = ring_pulse(None, tkM2)
    camera(s, 30, 3.2)
cut4 = loc_cut('cut4', 4)
def ph4(t): return 2 * PI / 2.0 * (t if t < cut4 else cut4 + (t - cut4) * .32) - .8
def pal_w(sgn): return wpos(MV4.anc, (sgn * .34, -.1, -.75 + .41))
s.labels = [dict(word=1, text='ANCHOR', p=lambda: MV4.at(0, -.1, .05), dx=-150, dy=-280, until=cut4),
            dict(word=11, text='ONE TOOTH ESCAPES', p=lambda: MV4.at(.0, -.1, -.24), dx=140, dy=-300, **{'from': W(4, 10)}),
            dict(word=16, text='TINY PUSH', p=lambda: pal_w(-1), dx=-140, dy=280, **{'from': W(4, 15)}),
            dict(word=20, text='TICK!', p=lambda: MV4.at(.6, -.1, -.4), dx=150, dy=230, **{'from': W(4, 19)})]
def u4(t, d, s=s):
    rig(1.0, 1.1); MV4.cords(0); MV4.flow(t, False)
    MV4.set(ph4(t), math.radians(7)); q = MV4.pulse
    for i, r in enumerate(MV4.rims): set_glow(r, None, 3 + (20 * q if i == 0 else 0))
    phi = ph4(t); fr = (phi / PI) % 1.0
    c = MV4.at(0, -.15, -.75); set_pulse(TKR, tkM, c, k01(fr, .5, .95), .7, 40)
    set_pulse(TKR2, tkM2, MV4.at(0, -.15, 0), k01(fr, .3, .7), .35, 25)
    if t < cut4:
        k = ease(t / cut4); look(s.cam, lv(V(2.6, -5.6, 6.6), V(1.6, -4.6, 6.0), k), lv(V(0, 0, 5.8), V(0, 0, 5.7), k))
    else:
        k = ease((t - cut4) / (d - cut4)); look(s.cam, lv(V(-.4, -3.0, 6.2), V(.7, -2.6, 5.9), k), lv(V(-.05, 0, 5.75), V(.05, 0, 5.65), k))
s.update = u4

# ================================================================ 5: the pendulum keeps the beat, the gears count it
s = Shot('s5'); shots.append(s)
with s:
    MV5 = Movement(None, (0, 0, 6.2), 'm5')
    D5 = dial(None, (-2.4, -1.2, 5.6), 1.05)
    lnM = glow(AMBER, 10, 'link5'); LNK = arc_beads(None, 14, lnM)
    camera(s, 24, 4.0)
cut5 = loc_cut('cut5', 5)
s.labels = [dict(word=1, text='PENDULUM: THE BEAT', p=lambda: MV5.bobw(), dx=-130, dy=-260),
            dict(word=6, text='GEARS: THE COUNT', p=lambda: MV5.at(.62, -.2, -1.55), dx=130, dy=-300, **{'from': W(5, 6) - .1})]
def u5(t, d, s=s):
    rig(.95, 1.05); MV5.cords(0); MV5.flow(t, t > cut5)
    MV5.set(2 * PI * t / 2.0 + 1.0, math.radians(7))
    set_glow(MV5.bobM, None, 10 + 25 * (bump(k01(t, 0, cut5)) if t < cut5 else 0))
    for i, r in enumerate(MV5.rims): set_glow(r, None, 3 + (22 * bump(((t - cut5 - (3 - i) * .2) % 1.2) / .6) if t > cut5 else 0))
    D5['min'].rotation_euler.y = math.radians(10 + 8 * t); D5['hour'].rotation_euler.y = math.radians(300 + t)
    a = MV5.at(0, -.1, -.75); b = wpos(D5['g'], (1.05, -.1, 0))
    for i, o in enumerate(LNK):
        u = i / (len(LNK) - 1); p = a.lerp(b, u); p.z += math.sin(PI * u) * .5; o.location = p
        o.hide_render = (u > ss(k01(t, cut5, cut5 + .8))) or t < cut5
    k = ease(t / d); look(s.cam, lv(V(1.4, -9.0, 4.6), V(2.6, -12.4, 4.4), k), lv(V(-.4, 0, 4.0), V(-.6, 0, 3.8), k))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
