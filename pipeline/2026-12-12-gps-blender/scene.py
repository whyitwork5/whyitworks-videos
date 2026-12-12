# GPS — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *
import wiw

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'timing.json')))
CUTS = json.load(open(os.path.join(HERE, 'cuts.json')))
def W(i, w): return wt(T, i, w)
def hs(i): x = math.sin(i * 127.1 + 31.7) * 43758.5453; return x - math.floor(x)
PI = math.pi

env = setup(fps=15, res=(540, 960), samples=int(os.environ.get('SAMPLES', 6)))

M = dict(
    steel=metal((0.72, 0.74, 0.78), 0.22, 'steel'),
    dark=paint((0.03, 0.03, 0.038), 0.35, 0.4, 0.7, 'dark'),
    grey=paint((0.16, 0.17, 0.19), 0.4, 0.5, 0.6, 'grey'),
    white=paint((0.78, 0.80, 0.84), 0.3, 0.1, 0.9, 'white'),
    foil=metal((0.95, 0.66, 0.28), 0.32, 'foil'),
    brass=metal((0.95, 0.68, 0.32), 0.25, 'brass'),
    cell=paint((0.02, 0.05, 0.22), 0.12, 0.7, 1.0, 'cell'),
    glassc=glass((0.75, 0.9, 1.0), 0.03, 1.0, 'glassc'),
    rubber=paint((0.02, 0.02, 0.02), 0.7, 0.0, 0.0, 'rubber'),
)

def vis(g, on):
    for o in [g] + list(g.children_recursive): o.hide_render = not on

# ---------------------------------------------------------------- satellite (generic navigation satellite, no markings)
class Sat:
    def __init__(self, loc, parent=None, scale=1.0, detail=True):
        self.g = group(loc, parent, 'sat'); g = self.g; g.scale = (scale, scale, scale)
        box((1.0, 1.0, 1.3), (0, 0, 0), M['foil'], 0.05, g)
        for z in (-0.62, 0.62): box((1.06, 1.06, 0.08), (0, 0, z), M['grey'], 0.02, g)
        for sx in (-1, 1):
            box((0.03, 0.72, 0.9), (sx * 0.51, 0, 0), M['white'], 0.01, g)
            if detail:
                for k in range(5): box((0.035, 0.66, 0.025), (sx * 0.53, 0, -0.36 + k * 0.18), M['steel'], 0.005, g)
        box((0.8, 0.03, 0.9), (0, 0.51, 0), M['white'], 0.01, g)
        # redundant atomic clocks on the front face
        self.clockM = glow(CYAN, 4, 'clk')
        self.clocks = []
        for cz in (0.3, -0.08):
            c = group((0.22, -0.5, cz), g, 'clock'); self.clocks.append(c); c.scale = (0.8, 0.8, 0.8)
            cyl(0.15, 0.16, (0, -0.06, 0), M['steel'], 0.02, c, rot=(PI / 2, 0, 0), verts=28)
            torus(0.15, 0.022, (0, -0.15, 0), M['brass'], c, rot=(PI / 2, 0, 0), seg=40)
            sphere(0.085, (0, -0.15, 0), self.clockM, c, 20)
            cyl(0.12, 0.03, (0, -0.16, 0), M['glassc'], 0.0, c, rot=(PI / 2, 0, 0), verts=28)
            if detail:
                for b in range(4):
                    a = b / 4 * math.tau + 0.78; sphere(0.018, (0.19 * math.cos(a), -0.15, 0.19 * math.sin(a)), M['steel'], c, 8)
        self.led = glow(AMBER, 12, 'sled'); box((0.05, 0.02, 0.5), (-0.4, -0.52, 0.05), self.led, 0, g)
        box((0.36, 0.03, 0.62), (-0.14, -0.51, 0.05), M['grey'], 0.01, g)
        if detail:
            for k in range(6): box((0.3, 0.04, 0.025), (-0.14, -0.525, -0.18 + k * 0.09), M['steel'], 0.005, g)
            tube((-0.45, -0.53, -0.45), (0.4, -0.53, -0.45), 0.018, M['rubber'], g, 8)
        # nadir antenna array (points down, -Z)
        cyl(0.46, 0.08, (0, 0, -0.72), M['grey'], 0.02, g, verts=40)
        self.antM = glow(CYAN, 10, 'ant')
        for k in range(9):
            if k == 8: p = (0, 0)
            else: a = k / 8 * math.tau; p = (0.32 * math.cos(a), 0.32 * math.sin(a))
            cyl(0.045, 0.26, (p[0], p[1], -0.88), M['white'], 0.01, g, verts=14)
            cyl(0.03, 0.02, (p[0], p[1], -1.02), self.antM, 0, g, verts=12)
        self.ant = group((0, 0, -1.05), g, 'antpt')
        # top dish
        cone(0.22, 0.05, 0.14, (0.25, 0.2, 0.75), M['white'], 0, g, verts=24)
        # solar wings along ±X
        self.wings = []
        for sx in (-1, 1):
            tube((sx * 0.5, 0, 0), (sx * 1.08, 0, 0), 0.035, M['steel'], g, 10)
            cyl(0.07, 0.12, (sx * 0.62, 0, 0), M['brass'], 0.01, g, rot=(0, PI / 2, 0), verts=16)
            w = group((sx * 1.1, 0, 0), g, 'wing'); self.wings.append(w)
            for p in range(2):
                x0 = sx * (0.08 + p * 1.12 + 0.53)
                box((1.06, 0.03, 1.0), (x0, 0, 0), M['cell'], 0.01, w)
                box((1.1, 0.045, 0.03), (x0, 0, 0.51), M['steel'], 0.005, w)
                box((1.1, 0.045, 0.03), (x0, 0, -0.51), M['steel'], 0.005, w)
                if detail:
                    for k in range(1, 4): box((0.012, 0.04, 1.0), (x0 - 0.53 + k * 0.265, 0, 0), M['steel'], 0, w)
                    box((1.06, 0.04, 0.012), (x0, 0, 0), M['steel'], 0, w)
        self.beacon = glow(MAG, 25, 'beacon'); sphere(0.04, (0, -0.2, 0.68), self.beacon, g, 10)
    def antenna(self): return wpos(self.ant)

# ---------------------------------------------------------------- phone (generic slab smartphone)
class Phone:
    def __init__(self, loc, parent=None, scale=1.0, tilt=-0.22):
        self.g = group(loc, parent, 'phone'); g = self.g; g.scale = (scale, scale, scale)
        box((0.9, 0.5, 0.08), (0, 0.08, 0.04), M['dark'], 0.03, g)                  # stand base
        box((0.7, 0.05, 0.5), (0, 0.26, 0.28), M['grey'], 0.02, g, rot=(-0.3, 0, 0))
        self.b = group((0, 0, 0.12), g, 'pbody'); b = self.b; b.rotation_euler = (tilt, 0, 0)
        box((0.76, 0.085, 1.52), (0, 0, 0.76), M['dark'], 0.09, b)
        box((0.78, 0.07, 1.48), (0, 0.004, 0.76), M['steel'], 0.06, b)               # metal frame
        for z in (1.1, 0.92): box((0.02, 0.04, 0.12), (0.395, 0, z), M['steel'], 0.008, b)
        self.scr = glow((0.05, 0.14, 0.5), 2.2, 'scr'); box((0.68, 0.01, 1.4), (0, -0.046, 0.76), self.scr, 0, b)
        gl = glow(CYAN, 4, 'grid')
        for k in range(5): box((0.006, 0.006, 1.3), (-0.26 + k * 0.13, -0.053, 0.76), gl, 0, b)
        for k in range(9): box((0.62, 0.006, 0.006), (0, -0.053, 0.2 + k * 0.14), gl, 0, b)
        box((0.18, 0.006, 0.025), (0, -0.053, 1.42), M['dark'], 0, b)                # camera notch
        self.pinM = glow(AMBER, 24, 'pin')
        self.pin = group((0, -0.07, 0.78), b, 'pin')
        sphere(0.075, (0, 0, 0.09), self.pinM, self.pin, 20); cone(0.05, 0.0, 0.11, (0, 0, 0.0), self.pinM, 0, self.pin, rot=(PI, 0, 0), verts=16)
        self.ringM = glow(AMBER, 0, 'pring'); self.ring = torus(0.12, 0.012, (0, -0.06, 0.78), self.ringM, b, rot=(PI / 2, 0, 0), seg=40)
    def screen(self): return wpos(self.b, (0, -0.05, 0.9))

# ---------------------------------------------------------------- clock face (stopwatch style)
def clock(loc, parent, scale=1.0, hand_col=AMBER, name='clk'):
    sw = group(loc, parent, name); sw.scale = (scale, scale, scale)
    cyl(0.75, 0.24, (0, 0, 0), M['steel'], 0.05, sw, rot=(PI / 2, 0, 0), verts=56)
    cyl(0.66, 0.05, (0, -0.12, 0), M['dark'], 0.0, sw, rot=(PI / 2, 0, 0), verts=56)
    torus(0.7, 0.04, (0, -0.13, 0), M['brass'], sw, rot=(PI / 2, 0, 0))
    cyl(0.1, 0.18, (0, 0, 0.86), M['brass'], 0.02, sw, verts=20); cyl(0.16, 0.08, (0, 0, 0.98), M['brass'], 0.02, sw, verts=20)
    tick = glow(WHITE, 8, name + 'tick')
    for k in range(12): box((0.03, 0.02, 0.11 if k % 3 == 0 else 0.06), (0.56 * math.sin(k / 12 * math.tau), -0.16, 0.56 * math.cos(k / 12 * math.tau)), tick, 0, sw, rot=(0, k / 12 * math.tau, 0))
    hm = glow(hand_col, 30, name + 'hand')
    hand = group((0, -0.18, 0), sw, 'hand'); box((0.035, 0.02, 0.55), (0, 0, 0.24), hm, 0, hand)
    sphere(0.05, (0, -0.19, 0), M['brass'], sw, 12)
    return sw, hand, hm

# ---------------------------------------------------------------- Earth with six inclined orbit rings
def earth_mat():
    m = bpy.data.materials.new('earth'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp
    cr.elements[0].position = 0.53; cr.elements[0].color = (0.01, 0.05, 0.28, 1)
    cr.elements[1].position = 0.56; cr.elements[1].color = (0.06, 0.32, 0.2, 1)
    L.new(nz.outputs['Fac'], r.inputs['Fac']); L.new(r.outputs['Color'], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 0.53; rr.inputs['From Max'].default_value = 0.56
    rr.inputs['To Min'].default_value = 0.12; rr.inputs['To Max'].default_value = 0.6
    L.new(nz.outputs['Fac'], rr.inputs['Value']); L.new(rr.outputs['Result'], b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.4
    return m

def atmo_mat():
    m = bpy.data.materials.new('atmo'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.2, 0.6, 1.0, 1); em.inputs['Strength'].default_value = 5
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5; L.new(lw.outputs['Facing'], pw.inputs[0])
    mx = N.new('ShaderNodeMixShader'); L.new(pw.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface']); return m

EARTH_M = earth_mat(); ATMO_M = atmo_mat()

class Earth:
    def __init__(self, loc, parent, R=1.4, Ro=3.4, sat_scale=0.09):
        self.g = group(loc, parent, 'earth'); g = self.g
        self.ball = group((0, 0, 0), g, 'ball'); self.ball.rotation_euler = (0.41, 0, 0)
        sphere(R, (0, 0, 0), EARTH_M, self.ball, 64)
        a = sphere(R * 1.07, (0, 0, 0), ATMO_M, g, 64); a.visible_shadow = False
        gm = glow(CYAN, 2.5, 'egrid')
        for k in range(6): torus(R * 1.004, 0.006, (0, 0, 0), gm, self.ball, rot=(PI / 2, 0, k / 6 * PI), seg=96, rseg=6)
        for z in (-0.5, 0, 0.5):
            rr = R * math.sqrt(1 - z * z); torus(rr * 1.004, 0.006, (0, 0, z * R), gm, self.ball, seg=96, rseg=6)
        self.planes = []; self.sats = []
        cols = (CYAN, AMBER, MAG, CYAN, AMBER, MAG)
        for p in range(6):
            pg = group((0, 0, 0), g, 'plane'); pg.rotation_euler = (math.radians(55), 0, p / 6 * math.tau)
            torus(Ro, 0.012, (0, 0, 0), glow(cols[p], 3.5, 'orb%d' % p), pg, seg=128, rseg=6)
            spin = group((0, 0, 0), pg, 'spin'); self.planes.append(spin)
            for k in range(4):
                an = k / 4 * math.tau + p * 0.5
                s_ = Sat((Ro * math.cos(an), Ro * math.sin(an), 0), spin, sat_scale, detail=False)
                s_.g.rotation_euler = (0, 0, an + PI / 2); self.sats.append(s_)
    def animate(self, t, w=0.12):
        self.ball.rotation_euler.z = 0.05 * t
        for i, sp in enumerate(self.planes): sp.rotation_euler.z = w * t

shots = []

# ---------------------------------------------------------------- 0: hook — phone on the floor, satellites high above
s = Shot('s0'); shots.append(s)
with s:
    r0 = group(name='r0')
    ph0 = Phone((0, 0, 0), r0, 1.0)
    sats0 = [Sat(p, r0, sc_) for p, sc_ in (((-1.5, 5, 6.6), 0.45), ((1.5, 6.5, 7.9), 0.45), ((-0.1, 9, 9.6), 0.5))]
    for i, s_ in enumerate(sats0): s_.g.rotation_euler = (0.25, 0, 0.3 * (i - 1))
    camera(s, 30, 2.4)
s.labels = [dict(word=1, text='YOUR PHONE', p=lambda: ph0.screen(), dx=-250, dy=-260, until=W(0, 9)),
            dict(word=11, text='GPS SATELLITES', p=lambda: wpos(sats0[1].g), dx=-140, dy=260)]
def u0(t, d, s=s):
    k = ease(t / d)
    pk = 0.5 + 0.5 * math.sin(t * 5)
    set_glow(ph0.pinM, AMBER, 10 + 20 * pk)
    ph0.ring.scale = [1 + 1.6 * ((t * 0.8) % 1)] * 3; set_glow(ph0.ringM, AMBER, 8 * (1 - (t * 0.8) % 1))
    for i, s_ in enumerate(sats0):
        s_.g.location.x += 0.0; set_glow(s_.beacon, MAG, 60 if ((t + i * 0.37) % 1.0) < 0.12 else 4)
    look(s.cam, (lerp(0.9, 0.3, k), lerp(-3.4, -5.6, k), lerp(1.3, 0.8, k)), (0.0, lerp(0.0, 3.0, k), lerp(0.95, 4.4, k)),
         focus=lerp(3.6, 8.0, k))
s.update = u0

# ---------------------------------------------------------------- 1: constellation around Earth → close-up of the atomic clocks
s = Shot('s1'); shots.append(s)
with s:
    r1 = group(name='r1')
    e1 = Earth((0, 2, 4.8), r1)
    h1 = Sat((0, 2, 4.2), r1, 1.0); h1.g.rotation_euler = (0, 0, -0.35)
    camera(s, 30, 5.6)
cut1 = W(1, 9) - 0.15
s.labels = [dict(word=4, text='≈20,200 km UP', p=lambda: wpos(e1.planes[0], (3.4, 0, 0)), dx=-60, dy=-330, until=cut1),
            dict(word=10, text='ATOMIC CLOCKS', p=lambda: wpos(h1.clocks[0], (0, -0.15, 0)), dx=-160, dy=-330, **{'from': cut1})]
def u1(t, d, s=s):
    near = t >= cut1
    vis(e1.g, not near); vis(h1.g, near)
    e1.animate(t)
    for s_ in e1.sats: set_glow(s_.beacon, MAG, 30)
    if not near:
        k = ease(t / cut1)
        look(s.cam, (lerp(-3.0, 2.0, k), lerp(-14.5, -13.5, k), lerp(6.5, 5.2, k)), (0, 2, 4.8))
    else:
        k = ease((t - cut1) / (d - cut1))
        h1.g.rotation_euler.z = -0.35 + 0.1 * k
        set_glow(h1.clockM, CYAN, 4 + 6 * (0.5 + 0.5 * math.sin(t * 8)))
        look(s.cam, (lerp(-2.2, -1.4, k), lerp(-4.4, -3.6, k), lerp(5.0, 4.6, k)), (0.15, 1.6, 4.4))
s.update = u1

# ---------------------------------------------------------------- 2: broadcast — rings carry position + time stamp packets
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='r2')
    h2 = Sat((0, 2, 6.4), r2, 0.85); h2.g.rotation_euler = (0, 0, 0.12)
    rings2 = []
    for i in range(6):
        m = glow(CYAN, 0, 'bring%d' % i); o = torus(1.0, 0.02, (0, 0, -50), m, r2, seg=80, rseg=8)
        pc = box((0.14, 0.14, 0.14), (0, 0, -50), glow(CYAN, 12, 'pkc%d' % i), 0.02, r2)
        pa = box((0.14, 0.14, 0.14), (0, 0, -50), glow(AMBER, 12, 'pka%d' % i), 0.02, r2)
        rings2.append((o, m, pc, pa))
    camera(s, 28, 4.0)
L0 = [0.2 + i * 0.7 for i in range(6)]
def ring2(i, t):
    tt = t - L0[i]
    if tt < 0: return None
    return tt
s.labels = [dict(word=4, text='WHERE IT IS', p=lambda: rings2[0][2].location.copy() if rings2[0][2].location.z > -10 else h2.antenna(), dx=-300, dy=120),
            dict(word=10, text='EXACT TIME SENT', p=lambda: rings2[1][3].location.copy() if rings2[1][3].location.z > -10 else h2.antenna(), dx=220, dy=260)]
def u2(t, d, s=s):
    bpy.context.view_layer.update(); a0 = h2.antenna()
    for i, (o, m, pc, pa) in enumerate(rings2):
        tt = ring2(i, t)
        if tt is None:
            for x in (o, pc, pa): x.location = (0, 0, -50)
            continue
        R = 0.35 + 0.75 * tt; z = a0.z - 0.15 - 0.95 * tt
        o.location = (a0.x, a0.y, z); o.scale = (R, R, R); set_glow(m, CYAN, 7 * max(0.3, 1 - tt * 0.15))
        for p_, ang, col in ((pc, -PI / 2 - 0.45, CYAN), (pa, -PI / 2 + 0.45, AMBER)):
            p_.location = (a0.x + R * math.cos(ang), a0.y + R * math.sin(ang), z); p_.rotation_euler = (t, t * 1.3, 0)
    set_glow(h2.antM, CYAN, 10 + 30 * (((t - 0.2) % 0.7) < 0.12))
    k = ease(t / d)
    look(s.cam, (lerp(-2.4, -1.2, k), lerp(-6.8, -6.0, k), lerp(1.6, 2.2, k)), (0.0, 1.6, lerp(4.9, 4.6, k)))
s.update = u2

# ---------------------------------------------------------------- 3: travel time → distance
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='r3')
    h3 = Sat((0, 3, 8.4), r3, 0.55); h3.g.rotation_euler = (0, 0, 0.1)
    ph3 = Phone((0.1, 2.6, 0), r3, 0.9, tilt=-0.15)
    bM = glow(CYAN, 2, 'beam'); beam = tube((0, 3, 7.8), (0.1, 2.6, 1.0), 0.018, bM, r3, 8)
    pM = glow(AMBER, 25, 'pulse'); pulse = sphere(0.13, (0, 0, -50), pM, r3, 20)
    tr = [sphere(0.06, (0, 0, -50), glow(AMBER, 8, 'trail%d' % i), r3, 12) for i in range(5)]
    sw3, hand3, hm3 = clock((-1.25, 2.3, 1.5), r3, 0.55, AMBER, 'sw3')
    ticks = []
    for i in range(9):
        g_ = group((0, 0, -50), r3, 'tk'); box((0.34, 0.03, 0.03), (0, 0, 0), glow(WHITE, 0, 'tk%d' % i), 0.01, g_); ticks.append(g_)
    camera(s, 30, 4.5)
cut3 = CUTS['cut3'] - T['scenes'][3]['start']
def beam_pts():
    a = h3.antenna(); b = ph3.screen() + V(0, 0, 0.2); return a, b
s.labels = [dict(word=2, text='TRAVEL TIME', p=lambda: wpos(sw3, (0, 0, 0.8)), dx=-60, dy=-300, until=cut3),
            dict(word=8, text='SPEED OF LIGHT', p=lambda: pulse.location.copy() if pulse.location.z > -10 else beam_pts()[0], dx=-300, dy=-80, **{'from': cut3}),
            dict(word=15, text='DISTANCE', p=lambda: (beam_pts()[0] + beam_pts()[1]) / 2, dx=260, dy=40, **{'from': cut3})]
def u3(t, d, s=s):
    bpy.context.view_layer.update(); a, b = beam_pts(); ax = b - a; L_ = ax.length; n = ax.normalized()
    set_glow(h3.beacon, MAG, 60 if (t % 1.0) < 0.12 else 4)
    if t < cut3:
        t0, t1 = 0.25, cut3 - 0.15; f = clamp((t - t0) / (t1 - t0), 0, 1)
        pulse.location = a + ax * f if 0 < f < 1 else (0, 0, -50)
        for i, o in enumerate(tr):
            ff = f - (i + 1) * 0.035; o.location = a + ax * ff if 0 < ff < 1 and 0 < f < 1 else (0, 0, -50)
        hand3.rotation_euler = (0, 2.8 * clamp(t - t0, 0, t1 - t0), 0)
        arrived = t > t1; set_glow(hm3, AMBER, 30 + (60 * math.exp(-(t - t1) * 4) if arrived else 0))
        set_glow(ph3.pinM, AMBER, 10 + (50 * math.exp(-(t - t1) * 4) if arrived else 0))
        set_glow(bM, CYAN, 2)
        for g_ in ticks: g_.location = (0, 0, -50)
        k = ease(t / cut3)
        look(s.cam, (lerp(3.2, 2.6, k), lerp(-8.6, -8.0, k), lerp(3.2, 3.6, k)), (0.0, 2.6, lerp(4.2, 4.4, k)))
    else:
        tl = t - cut3; dd = d - cut3; f = clamp((tl - 0.1) / (dd - 0.4), 0, 1)       # slow-motion second pass
        pulse.location = a + ax * f if f < 1 else (0, 0, -50)
        for i, o in enumerate(tr):
            ff = f - (i + 1) * 0.02; o.location = a + ax * ff if 0 < ff < 1 and f < 1 else (0, 0, -50)
        set_glow(bM, CYAN, 4)
        hand3.rotation_euler = (0, 2.8 * (cut3 - 0.4), 0)
        for i, g_ in enumerate(ticks):
            fi = (i + 1) / 10
            if f >= fi:
                g_.location = a + ax * fi; g_.rotation_mode = 'QUATERNION'; g_.rotation_quaternion = n.to_track_quat('Z', 'Y')
                e = clamp((f - fi) * 8, 0, 1); g_.scale = (e, e, e); set_glow(g_.children[0].material_slots[0].material, AMBER, 8 * e)
            else: g_.location = (0, 0, -50)
        k = ease(tl / dd)
        look(s.cam, (lerp(-4.2, -3.4, k), lerp(-6.8, -7.6, k), lerp(5.6, 3.0, k)), (0.0, 2.8, lerp(5.8, 3.0, k)))
s.update = u3

# ---------------------------------------------------------------- 4: three circles meet; a fourth satellite fixes the clock
s = Shot('s4'); shots.append(s)
with s:
    r4 = group(name='r4')
    P4 = V(0.3, 3.0, 1.25)
    S4 = [V(-2.5, 3.0, 7.0), V(0.5, 3.0, 8.6), V(3.0, 3.0, 6.8), V(-1.0, 4.2, 9.4)]
    sats4 = [Sat(p, r4, 0.3) for p in S4]
    ph4 = Phone((0.3, 3.15, 0), r4, 0.75, tilt=0.0)
    cols4 = (CYAN, AMBER, MAG, GREEN)
    circ4 = []
    for i, p in enumerate(S4):
        m = glow(cols4[i], 0, 'circ%d' % i); o = torus(1.0, 0.0065, p, m, r4, rot=(PI / 2, 0, 0), seg=160, rseg=6); circ4.append((o, m))
    pinM4 = glow(AMBER, 0, 'pin4'); pin4 = group((0, 0, -50), r4, 'pin4')
    sphere(0.16, (0, 0, 0.2), pinM4, pin4, 20); cone(0.11, 0.0, 0.24, (0, 0, 0.0), pinM4, 0, pin4, rot=(PI, 0, 0), verts=16)
    ck4, hand4, hm4 = clock((1.3, 2.9, 1.9), r4, 0.42, RED, 'ck4')
    camera(s, 30, 6.0)
cut5 = CUTS['cut5'] - T['scenes'][4]['start']
s.labels = [dict(word=1, text='3 DISTANCES', p=lambda: S4[1] + V(-0.9, 0, -0.3), dx=-120, dy=-260, until=cut5),
            dict(word=7, text='4TH SATELLITE', p=lambda: wpos(sats4[3].g), dx=200, dy=-140, **{'from': cut5}),
            dict(word=12, text='CLOCK ERROR FIXED', p=lambda: wpos(ck4), dx=-60, dy=260, **{'from': cut5})]
def u4(t, d, s=s):
    for i, s_ in enumerate(sats4): set_glow(s_.beacon, MAG, 60 if ((t + i * 0.3) % 1.0) < 0.12 else 4)
    fix = ease(clamp((t - cut5 - 0.7) / 1.0, 0, 1)); err = 0.55 * (1 - fix)
    for i, (o, m) in enumerate(circ4):
        rr = (S4[i] - P4).length + (err if i < 3 else 0)
        if i < 3: g = eo(clamp((t - 0.15 - i * 0.35) / 0.9, 0, 1))
        else: g = eo(clamp((t - cut5 - 0.1) / 0.8, 0, 1))
        o.location = S4[i]; o.scale = (rr * g, rr * g, rr * g) if g > 0 else (0.001,) * 3
        set_glow(m, cols4[i], 7 * g)
    vis(sats4[3].g, t > cut5 - 0.1)
    sats4[3].g.location = S4[3] + V(0, 0, 2.5 * (1 - eo(clamp((t - cut5 + 0.1) / 0.6, 0, 1))))
    hand4.rotation_euler = (0, 0.8 + 6.0 * fix + 0.3 * math.sin(t * 9) * (1 - fix), 0)
    set_glow(hm4, mix_col(RED, GREEN, fix), 30 + 40 * fix * math.exp(-max(0, t - cut5 - 1.7) * 3))
    if fix > 0.02:
        pin4.location = P4 + V(0, -0.1, 1.15 + 0.08 * math.sin(t * 4)); pin4.scale = (fix, fix, fix); set_glow(pinM4, AMBER, 40 * fix)
    else: pin4.location = (0, 0, -50)
    set_glow(ph4.pinM, AMBER, 10 + 40 * fix)
    if t < cut5:
        k = ease(t / cut5); look(s.cam, (lerp(-1.5, 0.3, k), lerp(-12.5, -13.5, k), lerp(3.0, 4.2, k)), (0.3, 3.0, lerp(4.6, 4.8, k)))
    else:
        k = ease((t - cut5) / (d - cut5)); look(s.cam, (lerp(2.8, 2.0, k), lerp(-10.0, -8.6, k), lerp(5.6, 4.0, k)), (0.2, 3.0, lerp(5.2, 3.8, k)))
s.update = u4

# ---------------------------------------------------------------- 5: relativity — orbit clock runs fast → hero recap
s = Shot('s5'); shots.append(s)
with s:
    r5 = group(name='r5')
    rel = group((0, 0, 0), r5, 'rel')
    h5 = Sat((1.0, 3.5, 8.0), rel, 0.5); h5.g.rotation_euler = (0, 0, -0.2)
    ckS, handS, hmS = clock((1.0, 3.2, 6.3), rel, 0.7, MAG, 'ckS')
    ckG, handG, hmG = clock((-1.1, 1.6, 1.55), rel, 0.75, CYAN, 'ckG')
    cyl(0.35, 0.7, (-1.1, 1.75, 0.35), M['grey'], 0.03, rel, verts=32); torus(0.36, 0.02, (-1.1, 1.75, 0.66), glow(CYAN, 10, 'ped'), rel)
    gainM = glow(MAG, 0, 'gain'); gain = group((1.0, 3.0, 6.3), rel, 'gain'); gain.scale = (0.7, 0.7, 0.7)
    for k in range(8):
        a = k / 8 * 0.6; box((0.05, 0.02, 0.12), (0.8 * math.sin(a), -0.2, 0.8 * math.cos(a)), gainM, 0, gain, rot=(0, a, 0))
    e5 = Earth((0, 2, 4.8), r5)
    beams5 = [tube((0, 0, 0), (0, 0, 1), 0.012, glow(AMBER, 6, 'b5%d' % i), r5, 6) for i in range(4)]
    camera(s, 30, 5.0)
cut6 = CUTS['cut6'] - T['scenes'][5]['start']
s.labels = [dict(word=4, text='ORBIT CLOCK', p=lambda: wpos(ckS, (0, 0, 0.6)), dx=-260, dy=-200, until=W(5, 8)),
            dict(word=6, text='GROUND CLOCK', p=lambda: wpos(ckG, (0, 0, 0.5)), dx=200, dy=-260, until=cut6),
            dict(word=8, text='+38 µs PER DAY', p=lambda: wpos(gain), dx=-260, dy=-220, **{'from': W(5, 8), 'until': cut6})]
def u5(t, d, s=s):
    hero = t >= cut6
    vis(rel, not hero); vis(e5.g, hero)
    for o in beams5: o.hide_render = not hero
    if not hero:
        k = ease(t / cut6)
        handG.rotation_euler = (0, 1.1 * t, 0); handS.rotation_euler = (0, 1.1 * t + 0.5 * ease(clamp(t / cut6, 0, 1)), 0)
        g = ease(clamp((t - W(5, 8) + 0.2) / 0.8, 0, 1)); gain.rotation_euler = (0, 1.1 * t, 0)
        set_glow(gainM, MAG, 30 * g); set_glow(h5.clockM, MAG, 8)
        set_glow(h5.beacon, MAG, 60 if (t % 1.0) < 0.12 else 4)
        look(s.cam, (lerp(-2.6, -1.6, k), lerp(-9.6, -10.6, k), lerp(1.4, 3.4, k)), (0.0, 2.4, lerp(4.0, 4.6, k)))
    else:
        k = ease((t - cut6) / (d - cut6))
        e5.animate(t)
        for s_ in e5.sats: set_glow(s_.beacon, MAG, 30)
        bpy.context.view_layer.update()
        ground = wpos(e5.g) + V(0, 0, 0)
        for i, o in enumerate(beams5):
            sp = e5.sats[i * 6 + 1].g; a = wpos(sp); b = wpos(e5.ball, (0, -1.4, 0.2))
            o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); o.scale = (1, 1, (b - a).length)
        look(s.cam, (lerp(3.5, 1.5, k), lerp(-13.0, -12.0, k), lerp(4.0, 5.5, k)), (0, 2, 4.8))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
if os.environ.get('BUILD_ONLY'): sys.exit(0)
render(shots, T, out_dir=os.path.join(HERE, 'frames'), anchors_dir=os.path.join(HERE, 'anchors'))
