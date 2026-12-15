# Ejection seat — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *
import wiw
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'timing.json')))
CUTS = json.load(open(os.path.join(HERE, 'cuts.json')))
def W(i, w): return wt(T, i, w)
def loc_cut(name, i): return CUTS[name] - T['scenes'][i]['start']
PI = math.pi
env = setup(fps=15, res=(540, 960), samples=int(os.environ.get('SAMPLES', 8)))
for _l in env['lights'].values(): _l.visible_camera = False
_L0 = {k: l.location.copy() for k, l in env['lights'].items()}
def lift(dz):
    """Raise the light rig so airborne objects stay lit."""
    for k, l in env['lights'].items(): l.location = _L0[k] + V(0, 0, dz)

M = dict(
    steel=metal((0.72, 0.74, 0.78), 0.22, 'steel'), chrome=metal((0.9, 0.9, 0.92), 0.08, 'chrome'),
    brass=metal((0.95, 0.68, 0.32), 0.22, 'brass'), dark=paint((0.02, 0.02, 0.026), 0.35, 0.4, 0.7, 'dark'),
    grey=paint((0.13, 0.14, 0.16), 0.4, 0.5, 0.6, 'grey'), skin=paint((0.27, 0.31, 0.38), 0.28, 0.5, 1.0, 'jetskin'),
    panel=paint((0.16, 0.19, 0.24), 0.35, 0.5, 0.8, 'panel'), inner=paint((0.09, 0.11, 0.14), 0.5, 0.2, 0.3, 'inner'),
    suit=paint((0.75, 0.24, 0.03), 0.65, 0.0, 0.0, 'suit'), vest=paint((0.05, 0.07, 0.10), 0.6, 0.0, 0.1, 'vest'),
    helmet=paint((0.82, 0.84, 0.88), 0.18, 0.0, 1.0, 'helmet'), visor=metal((0.95, 0.62, 0.22), 0.06, 'visor'),
    cushion=paint((0.10, 0.16, 0.24), 0.75, 0.0, 0.0, 'cushion'), strap=paint((0.45, 0.50, 0.58), 0.6, 0.0, 0.0, 'strap'),
    rubber=paint((0.02, 0.02, 0.02), 0.7, 0.0, 0.0, 'rubber'), box=paint((0.20, 0.23, 0.28), 0.35, 0.4, 0.8, 'boxp'),
    bottle=paint((0.05, 0.35, 0.55), 0.25, 0.3, 1.0, 'bottle'),
)
def cloth(col, em, name):
    m = paint(col, 0.6, 0.0, 0.0, name); wiw.set_glow(m, col, em); return m
clA = cloth((1.0, 0.42, 0.06), 0.55, 'clA'); clW = cloth((0.85, 0.87, 0.92), 0.35, 'clW')
canopyG = glass((0.75, 0.88, 1.0), 0.03, 0.28, 'canopyG'); canopyG.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.2

_glow, _sg = glow, set_glow
def glow(col=CYAN, strength=15.0, name=None): return _glow(col, 0.62 * strength ** .5, name)
def set_glow(m, col=None, strength=None): _sg(m, col, None if strength is None else 0.62 * max(strength, 0) ** .5)

def vis(g, on):
    for o in [g] + list(g.children_recursive): o.hide_render = not on
def place_tube(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (1, 1, max(d.length, 1e-3))
def limb(a, b, r1, r2, mat, parent):
    a, b = Vector(a), Vector(b); d = b - a
    o = cone(r1, r2, d.length, (a + b) / 2, mat, 0, parent, verts=24); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    sphere(r1 * 1.01, a, mat, parent, 20); sphere(r2 * 1.01, b, mat, parent, 20); return o
def ell(r, loc, mat, parent, seg=32):
    o = sphere(1.0, loc, mat, parent, seg); o.scale = r; return o
_n = [0]
def mesh(build, mat, parent, loc=(0, 0, 0)):
    _n[0] += 1; return wiw._obj(wiw._mesh(('custom', _n[0]), build, 0, True), mat, loc, (0, 0, 0), parent, 'mesh')

# ---------------------------------------------------------------- flame (nested emissive cones pointing along -Z)
class Flame:
    def __init__(self, parent, loc=(0, 0, 0), r=0.09, L=1.0, rot=(0, 0, 0), name='fl'):
        self.g = group(loc, parent, name); self.g.rotation_euler = rot; self.ms = []
        for k, (c, st, rr, ll) in enumerate((((1.0, 0.25, 0.04), 7, 1.0, 1.0), ((1.0, 0.55, 0.15), 14, 0.68, 0.72), ((1.0, 0.9, 0.7), 26, 0.4, 0.45))):
            m = glow(c, st, name + str(k)); set_alpha(m, (0.35, 0.55, 1.0)[k])
            o = mesh(lambda bm, R=r * rr, Ln=L * ll: self._b(bm, R, Ln), m, self.g); o.visible_shadow = False; self.ms.append((m, st))
    @staticmethod
    def _b(bm, R, Ln):
        prof = [(0.7, 0), (1.0, .12), (1.05, .25), (0.85, .5), (0.5, .75), (0.02, 1.0)]; rows = []
        for q, z in prof: rows.append([bm.verts.new((R * q * math.cos(a / 24 * math.tau), R * q * math.sin(a / 24 * math.tau), -Ln * z)) for a in range(24)])
        for i in range(len(rows) - 1):
            for j in range(24): bm.faces.new((rows[i][j], rows[i][(j + 1) % 24], rows[i + 1][(j + 1) % 24], rows[i + 1][j]))
    def set(self, power, t=0):
        vis(self.g, power > 0.02)
        f = 1 + 0.12 * math.sin(t * 47) + 0.08 * math.sin(t * 83 + 1); self.g.scale = (power ** .5 + .001, power ** .5 + .001, max(power, .001) * f)

# ---------------------------------------------------------------- pilot (generic, no markings); faces +X, hips at origin
class Pilot:
    def __init__(self, parent, loc=(0, 0, 0), pose='sit', name='pl'):
        self.g = g = group(loc, parent, name); S = M['suit']; sit = pose == 'sit'
        box((0.25, 0.36, 0.22), (0, 0, 0.06), S, 0.09, g)
        box((0.27, 0.40, 0.50), (0, 0, 0.36), S, 0.11, g)
        box((0.31, 0.36, 0.34), (0.01, 0, 0.38), M['vest'], 0.07, g)
        for sy in (-1, 1):
            box((0.07, 0.11, 0.13), (0.175, sy * 0.09, 0.33), M['vest'], 0.02, g)
            box((0.33, 0.055, 0.40), (0.015, sy * 0.10, 0.40), M['strap'], 0.015, g)
        cyl(0.055, 0.05, (0.185, 0, 0.42), M['chrome'], 0.012, g, rot=(0, PI / 2, 0), verts=24)
        box((0.29, 0.40, 0.05), (0.01, 0, 0.14), M['strap'], 0.012, g); box((0.03, 0.08, 0.07), (0.16, 0, 0.14), M['chrome'], 0.01, g)
        cyl(0.075, 0.12, (0, 0, 0.64), M['vest'], 0.01, g, verts=24)
        # helmet, visor, mask, hose
        ell((0.155, 0.14, 0.165), (0.01, 0, 0.80), M['helmet'], g, 40)
        ell((0.135, 0.128, 0.085), (0.05, 0, 0.815), M['visor'], g, 40)
        for sy in (-1, 1): cyl(0.05, 0.03, (0.0, sy * 0.137, 0.78), M['dark'], 0.01, g, rot=(PI / 2, 0, 0), verts=24)
        box((0.10, 0.10, 0.10), (0.145, 0, 0.715), M['dark'], 0.035, g); cyl(0.03, 0.03, (0.20, 0, 0.71), M['chrome'], 0.008, g, rot=(0, PI / 2, 0), verts=20)
        hp = [(0.17, 0.02, 0.67), (0.21, 0.05, 0.58), (0.20, 0.10, 0.48), (0.17, 0.15, 0.36)]
        for a, b in zip(hp, hp[1:]): tube(a, b, 0.022, M['rubber'], g, 12)
        box((0.03, 0.012, 0.16), (0.02, 0, 0.965), M['dark'], 0.004, g)
        self.strapM = glow(CYAN, 0, name + 'strap')
        self.garters = []
        for sy in (-1, 1):
            sh = (0.0, sy * 0.21, 0.54)
            if sit: el, ha = (0.13, sy * 0.27, 0.26), (0.385, sy * 0.088, 0.175)
            else: el, ha = (0.07, sy * 0.30, 0.80), (0.05, sy * 0.16, 1.02)
            limb(sh, el, 0.078, 0.055, S, g); limb(el, ha, 0.055, 0.042, S, g); ell((0.06, 0.045, 0.045), ha, M['dark'], g, 16)
            hip = (0.04, sy * 0.10, 0.05)
            if sit: kn, an = (0.50, sy * 0.19, 0.10), (0.56, sy * 0.17, -0.34)
            else: kn, an = (0.13, sy * 0.12, -0.38), (0.0, sy * 0.12, -0.78)
            limb(hip, kn, 0.09, 0.068, S, g); limb(kn, an, 0.07, 0.05, S, g)
            box((0.12, 0.09, 0.10), (an[0], an[1], an[2] - 0.05), M['dark'], 0.03, g); box((0.27, 0.10, 0.08), (an[0] + 0.07, an[1], an[2] - 0.11), M['dark'], 0.03, g)
            for q in (0.35, 0.75):
                c = Vector(kn).lerp(Vector(an), q); o = torus(0.066, 0.013, c, self.strapM, g, rot=(0, 0.12, 0), seg=32, rseg=8); self.garters.append((o, c))
            box((0.10, 0.02, 0.13), ((hip[0] + kn[0]) / 2, kn[1] + sy * 0.075, (hip[2] + kn[2]) / 2), M['vest'], 0.01, g)

# ---------------------------------------------------------------- ejection seat (generic); faces +X, floor at z=0, ~1.45 high
class Seat:
    def __init__(self, parent, loc=(0, 0, 0), pilot=True, name='seat'):
        self.g = g = group(loc, parent, name)
        for sy in (-1, 1):
            box((0.10, 0.05, 1.42), (-0.24, sy * 0.17, 0.75), M['steel'], 0.012, g)                        # main beams
            for z in (0.15, 0.75, 1.3): cyl(0.035, 0.04, (-0.31, sy * 0.17, z), M['brass'], 0.008, g, rot=(PI / 2, 0, 0), verts=20)
            for k in range(8): cyl(0.011, 0.02, (-0.24, sy * 0.20, 0.2 + k * 0.15), M['chrome'], 0.003, g, rot=(PI / 2, 0, 0), verts=10)
            extrude([(-0.20, 0.10), (0.30, 0.10), (0.34, 0.20), (0.32, 0.40), (0.05, 0.46), (-0.20, 0.62)], 0.035, M['box'], (0, sy * 0.265, 0), 0.012, g)
            box((0.30, 0.012, 0.05), (0.05, sy * 0.288, 0.24), M['dark'], 0.004, g)
            for (x, z) in ((-0.15, .15), (0.26, .16), (0.27, .36), (-0.14, .52), (0.06, .40)): cyl(0.012, 0.02, (x, sy * 0.287, z), M['chrome'], 0.003, g, rot=(PI / 2, 0, 0), verts=10)
            cyl(0.04, 0.46, (-0.22, sy * 0.245, 0.88), M['bottle'], 0.02, g, verts=24); cyl(0.018, 0.05, (-0.22, sy * 0.245, 1.135), M['chrome'], 0.004, g, verts=14)
            for z in (0.75, 1.0): torus(0.042, 0.007, (-0.22, sy * 0.245, z), M['chrome'], g, seg=24, rseg=6)
            tube((-0.22, sy * 0.245, 1.16), (-0.2, sy * 0.17, 1.22), 0.011, M['rubber'], g, 8)
            tube((-0.22, sy * 0.245, 0.65), (-0.12, sy * 0.27, 0.5), 0.011, M['rubber'], g, 8)
            box((0.14, 0.03, 0.22), (-0.10, sy * 0.185, 1.2), M['box'], 0.012, g)
        self.edgeM = glow(CYAN, 9, name + 'edge')
        for sy in (-1, 1): box((0.012, 0.012, 1.15), (-0.185, sy * 0.197, 0.78), self.edgeM, 0.004, g)
        for z in (0.12, 0.5, 0.9, 1.42): box((0.07, 0.36, 0.05), (-0.25, 0, z), M['grey'], 0.012, g)
        box((0.52, 0.50, 0.06), (0.06, 0, 0.13), M['box'], 0.015, g); box((0.50, 0.46, 0.15), (0.07, 0, 0.23), M['grey'], 0.03, g)
        box((0.48, 0.44, 0.08), (0.07, 0, 0.335), M['cushion'], 0.035, g)
        for k in range(4): box((0.07, 0.36, 0.19), (-0.155, 0, 0.48 + k * 0.2), M['cushion'], 0.03, g)
        box((0.16, 0.40, 0.26), (-0.17, 0, 1.34), M['box'], 0.04, g); box((0.06, 0.30, 0.18), (-0.075, 0, 1.32), M['cushion'], 0.03, g)   # head box (main chute)
        for sy in (-1, 1): box((0.05, 0.03, 0.12), (-0.17, sy * 0.15, 1.52), M['steel'], 0.01, g)
        cyl(0.055, 0.34, (-0.33, 0, 1.40), M['box'], 0.015, g, rot=(PI / 2, 0, 0), verts=28)                         # drogue container
        torus(0.057, 0.008, (-0.33, 0.08, 1.40), self.edgeM, g, rot=(PI / 2, 0, 0), seg=28, rseg=6)
        cyl(0.055, 0.92, (-0.33, 0, 0.62), M['chrome'], 0.01, g, verts=28)                                      # ejection gun
        # rocket pack under the pan
        for sy in (-1, 1):
            cyl(0.05, 0.40, (0.05, sy * 0.15, 0.06), M['steel'], 0.015, g, rot=(0, PI / 2, 0), verts=24); cone(0.065, 0.03, 0.08, (0.0, sy * 0.15, -0.01), M['brass'], 0, g, verts=24)
        # firing handle: yellow loop between the legs
        self.hanM = glow((1.0, 0.65, 0.03), 5, name + 'han')
        self.han = group((0.43, 0, 0.45), g, 'han')
        o = torus(0.085, 0.017, (0, 0, 0.10), self.hanM, self.han, rot=(0, PI / 2, 0), seg=32, rseg=10); o.scale = (1.1, 1.0, 1)
        cyl(0.022, 0.12, (0, 0, -0.04), M['dark'], 0.004, self.han, verts=14)
        self.pilot = Pilot(g, (0.0, 0, 0.385), 'sit', name + 'p') if pilot else None
        self.fl = [Flame(g, (0.0, sy * 0.15, -0.05), 0.085, 1.0, name=name + 'f%d' % sy) for sy in (-1, 1)]
        for f in self.fl: f.set(0)
    def flame(self, p, t):
        for k, f in enumerate(self.fl): f.set(p, t + k)
    def at(self, x, y=0, z=0): return wpos(self.g, (x, y, z))

# ---------------------------------------------------------------- generic jet fighter (metres); nose +X, cockpit floor for the seat at CX
_xs = [-6.2, -4.5, -2.0, 0.0, 1.5, 3.0, 4.2, 5.2, 6.2, 7.0, 7.6]
_hw = PchipInterpolator(_xs, [.88, 1.05, 1.2, 1.12, .95, .74, .68, .56, .37, .18, .015])
_hh = PchipInterpolator(_xs, [.46, .55, .64, .70, .72, .74, .72, .58, .36, .17, .015])
CX = 3.75; SZ = -0.55
def sect(x, a, k=1.0):
    e = 0.82; c, s_ = math.cos(a), math.sin(a)
    return (x, k * float(_hw(x)) * math.copysign(abs(c) ** e, c), k * float(_hh(x)) * math.copysign(abs(s_) ** e, s_) - 0.02 * max(0, x - 5))
def shell(x0, x1, keep=None, k=1.0, nx=80, na=64, thick=0.0):
    def b(bm):
        vs = [[bm.verts.new(sect(x0 + (x1 - x0) * i / nx, j / na * math.tau, k)) for j in range(na)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(na):
                xm = x0 + (x1 - x0) * (i + .5) / nx; am = math.degrees((j + .5) / na * math.tau)
                if keep is None or keep(xm, am): bm.faces.new((vs[i][j], vs[i][(j + 1) % na], vs[i + 1][(j + 1) % na], vs[i + 1][j]))
        for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
        if thick: bmesh_solid(bm, thick)
    return b
def bmesh_solid(bm, th):
    import bmesh
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=th)

class Jet:
    def __init__(self, parent, loc, scale=1.0, cut=False, gear=False, seat=True, canopy=True, name='jet'):
        self.g = g = group(loc, parent, name); g.scale = (scale,) * 3
        def keep(x, a):
            if CX - 0.62 < x < CX + 1.35 and 38 < a < 142: return False                          # cockpit opening
            if cut and CX - 0.62 < x < CX + 1.15 and (a >= 142 and a < 232): return False             # cutaway: camera side is -Y
            return True
        # angles: 0 = +Y, 90 = up, 180 = -Y
        mesh(shell(-6.2, 7.6, keep, thick=0.04 if cut else 0.0, nx=140), M['skin'], g)
        for x, w in ((6.3, .03), (5.55, .02), (2.3, .02), (0.6, .02), (-1.4, .02), (-3.4, .02), (-5.0, .02)): mesh(shell(x, x + w, None, 1.004, 1), M['dark'], g)
        self.bandM = glow(AMBER, 12, name + 'bd'); mesh(shell(5.85, 5.92, None, 1.008, 1), self.bandM, g)
        self.band2 = glow(CYAN, 12, name + 'bc'); mesh(shell(-5.75, -5.66, None, 1.008, 1), self.band2, g)
        ell((2.0, 0.42, 0.42), (1.35, 0, 0.62), M['skin'], g, 48)                                            # spine
        tube((7.5, 0, -.05), (8.3, 0, -.06), 0.018, M['chrome'], g, 10)
        for sy in (-1, 1):
            f = 1 if sy > 0 else -1
            W_ = [(1.6, .9), (-3.0, 4.5), (-4.1, 4.5), (-4.0, .9)]; St = [(-4.4, .85), (-6.2, 2.5), (-7.0, 2.5), (-6.4, .85)]
            for o, th, z in ((W_, 0.11, -0.05), (St, 0.07, -0.02)):
                pts = [(x, y * sy) for x, y in o]; pts = pts if sy < 0 else pts[::-1]
                extrude(pts, th, M['skin'], (0, 0, z), 0.03, g, 'XY')
            tube((1.55, sy * .95, -.02), (-2.95, sy * 4.48, -.02), 0.03, M['steel'], g, 10)
            for k in range(3): box((0.5, 0.02, 0.02), (-3.3 + .1 * k, sy * (1.6 + k * .95), 0.02), M['dark'], 0, g)
            box((0.035, 2.9, 0.012), (-3.2, sy * 2.6, 0.013), M['dark'], 0, g)
            tube((-2.6, sy * 4.55, -.04), (-4.5, sy * 4.55, -.04), 0.045, M['grey'], g, 14); sphere(0.06, (-2.55, sy * 4.55, -.04), glow(AMBER if sy < 0 else CYAN, 30, name + 'tip%d' % f), g, 12)
            t_ = extrude([(-3.7, 0), (-5.5, 1.9), (-6.5, 1.9), (-6.0, 0)][::-1], 0.08, M['skin'], (0, sy * .8, .40), 0.025, g); t_.rotation_euler.x = -sy * 0.28
            box((1.9, .52, .80), (0.9, sy * 1.12, -.12), M['skin'], 0.10, g); box((0.06, .44, .70), (1.84, sy * 1.12, -.12), M['dark'], 0.02, g)
            box((0.03, .54, .03), (1.86, sy * 1.12, .28), M['steel'], 0.01, g)
            cyl(.42, .9, (-6.4, sy * .44, 0), M['steel'], 0.03, g, rot=(0, PI / 2, 0), verts=40); torus(.40, .04, (-6.86, sy * .44, 0), M['dark'], g, rot=(0, PI / 2, 0), seg=40)
            for k in range(12):
                a = k / 12 * math.tau; box((0.6, .02, .05), (-6.6, sy * .44 + .425 * math.cos(a), .425 * math.sin(a)), M['dark'], 0.005, g, rot=(a + PI / 2, 0, 0))
        self.engM = glow((1, .35, .08), 12, name + 'eng')
        for sy in (-1, 1): cyl(.34, .02, (-6.87, sy * .44, 0), self.engM, 0, g, rot=(0, PI / 2, 0), verts=32)
        if gear:
            for x, y, r, zt in ((4.6, 0, .24, -.5), (-1.6, -1.25, .34, -.2), (-1.6, 1.25, .34, -.2)):
                tube((x, y, zt), (x, y, -1.62 + r), .06, M['chrome'], g, 14); tube((x - .5, y, zt), (x, y, -1.15), .035, M['steel'], g, 12)
                for dy in (-.1, .1): cyl(r, .13, (x, y + dy, -1.62 + r), M['rubber'], .04, g, rot=(PI / 2, 0, 0), verts=32); cyl(r * .5, .15, (x, y + dy, -1.62 + r), M['steel'], .01, g, rot=(PI / 2, 0, 0), verts=24)
        # cockpit interior
        box((1.95, 1.0, .05), (CX + .35, 0, SZ - .03), M['inner'], 0.01, g)
        box((.05, 1.05, 1.15), (CX - .60, 0, 0.0), M['inner'], 0.01, g, rot=(0, -0.10, 0))
        box((1.5, .16, .12), (CX + .45, .48, .12), M['panel'], .02, g)
        for k in range(6): box((.08, .06, .03), (CX + .0 + k * .15, .45, .19), glow((AMBER, CYAN, GREEN)[k % 3], 6, name + 'b%d' % k), .008, g)
        box((.14, .80, .42), (CX + 1.12, 0, .22), M['dark'], .04, g, rot=(0, -.2, 0))
        self.scr = [glow(c, 5, name + 'sc%d' % k) for k, c in enumerate((CYAN, GREEN, AMBER))]
        for k, y in enumerate((-.25, 0, .25)): box((.012, .2, .22), (CX + 1.035, y, .22), self.scr[k], .004, g, rot=(0, -.2, 0))
        box((.3, .5, .10), (CX + 1.25, 0, .46), M['dark'], .04, g)
        self.rail = group((CX, 0, SZ), g, 'rail'); self.rail.rotation_euler.y = -0.16
        self.railM = glow(AMBER, 10, name + 'rail')
        for sy in (-1, 1):
            box((.05, .05, 1.75), (-.40, sy * .17, .88), M['steel'], .008, self.rail); box((.014, .014, 1.65), (-.372, sy * .205, .88), self.railM, .004, self.rail)
        self.seat = Seat(self.rail, (0, 0, 0), True, name + 's') if seat else None
        # canopy
        self.can = group((CX + .42, 0, .40), g, 'can')
        def dome(bm):
            N = 40; R = [[bm.verts.new((1.12 * math.cos(u / N * PI), .55 * math.sin(u / N * PI) * math.cos(v / 24 * PI), .74 * math.sin(u / N * PI) * math.sin(v / 24 * PI))) for v in range(25)] for u in range(1, N)]
            for i in range(N - 2):
                for j in range(24): bm.faces.new((R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]))
        o = mesh(dome, canopyG, self.can); o.visible_shadow = False
        self.canM = glow(CYAN, 3, name + 'cf')
        for a0 in range(40):
            p = [(1.12 * math.cos((a0 + q) / 40 * math.tau), .56 * math.sin((a0 + q) / 40 * math.tau), 0) for q in (0, 1)]; tube(p[0], p[1], .028, M['dark'], self.can, 8)
        for u in (.30, .985):
            ux = 1.12 * math.cos(u * PI); s_ = math.sin(u * PI)
            if s_ < .2: continue
            for v in range(16):
                q = [(ux, .555 * s_ * math.cos(w / 16 * PI), .745 * s_ * math.sin(w / 16 * PI)) for w in (v, v + 1)]; tube(q[0], q[1], .028, M['dark'], self.can, 8)
        self.cfl = [Flame(self.can, (.75, sy * .40, 0), .06, .9, rot=(0, .5, 0), name=name + 'cfl%d' % sy) for sy in (-1, 1)]
        for f in self.cfl: f.set(0)
        if not canopy: vis(self.can, False)
        self.sc = scale
    def at(self, x, y=0, z=0): return wpos(self.g, (x, y, z))

# ---------------------------------------------------------------- parachute: gored canopy, apex up (+Z), lines meet at origin
class Chute:
    def __init__(self, parent, R=1.5, H=1.0, L=2.6, n=20, vent=0.08, name='ch', lr=0.006, band=True):
        self.g = g = group((0, 0, 0), parent, name)
        def pt(a, q):   # q 0 apex .. 1 skirt; billow between gore seams
            th = q * 1.65; r = R * math.sin(min(th, PI / 2)) * (1 - .10 * max(0, th - PI / 2) / .08 * .4); z = L + H * math.cos(th)
            b = abs(math.sin(a * n / 2)); r *= (1 + .075 * b * q); z += (.06 * H * b * q) + (.05 * H * b * max(0, q - .8) / .2)
            return (r * math.cos(a), r * math.sin(a), z)
        def gores(par, q0, q1):
            def b(bm):
                for k in range(n):
                    if par is not None and k % 2 != par: continue
                    gr = [[bm.verts.new(pt((k + j / 6) / n * math.tau, q0 + (q1 - q0) * i / 14)) for j in range(7)] for i in range(15)]
                    for i in range(14):
                        for j in range(6): bm.faces.new((gr[i][j], gr[i][j + 1], gr[i + 1][j + 1], gr[i + 1][j]))
            return b
        mesh(gores(0, vent, .93), clA, g); mesh(gores(1, vent, .93), clW, g)
        self.hem = glow(AMBER, 5, name + 'hem'); mesh(gores(None, .93, 1.0), self.hem if band else clW, g)
        for k in range(n):
            a = k / n * math.tau; tube((0, 0, 0), pt(a, 1.0), lr, M['strap'], g, 6)
    def set(self, loc, d, infl, length=1.0):
        """loc = confluence point, d = direction toward the canopy, infl 0..1"""
        self.g.location = loc; self.g.rotation_mode = 'QUATERNION'; self.g.rotation_quaternion = Vector(d).normalized().to_track_quat('Z', 'Y')
        w = lerp(.10, 1.0, infl); self.g.scale = (w, w, length * lerp(1.12, 1.0, infl))

# wind / speed streaks
class Streaks:
    def __init__(self, parent, n, seed, box_, name='st', r=.008):
        rnd = random.Random(seed); self.b = box_; self.m = [glow(c, 5, name + str(k)) for k, c in enumerate((CYAN, (.6, .75, 1), BLUE))]
        self.s = [(tube((0, 0, 0), (0, 0, 1), r, self.m[k % 3], parent, 6), [rnd.random() for _ in range(4)]) for k in range(n)]
        for o, _ in self.s: o.visible_shadow = False
    def set(self, phase, d, length):
        """streaks run along d (unit axis), phase = travelled distance"""
        (x0, x1), (y0, y1), (z0, z1) = self.b; d = Vector(d).normalized(); ax = 0 if abs(d.x) > .5 else 2
        for o, q in self.s:
            p = [lerp(x0, x1, q[0]), lerp(y0, y1, q[1]), lerp(z0, z1, q[2])]; lo, hi = self.b[ax]
            p[ax] = lo + ((p[ax] - lo) + phase * d[ax] * (.8 + .4 * q[3])) % (hi - lo); p = Vector(p)
            place_tube(o, p, p + d * length * (.5 + q[3]))

shots = []
# ================================================================ 0: jet going down → the seat
s = Shot('s0'); shots.append(s)
with s:
    r0 = group(name='r0'); j0 = Jet(r0, (0, 0, 0), .40, name='j0')
    ff0 = Flame(j0.g, (-6.8, -.44, 0), .62, 4.2, rot=(0, PI / 2, 0), name='ff0')
    smM = [paint(c, .9, 0, 0, 'smk%d' % k) for k, c in enumerate(((.035, .03, .04), (.06, .05, .065), (.10, .07, .07)))]
    fiM = glow((1, .3, .05), 9, 'fiM'); rnd = random.Random(3)
    puffs = [(sphere(1.0, (0, 0, -50), (fiM if k % 7 == 0 else smM[k % 3]), r0, 20), [rnd.uniform(-1, 1) for _ in range(3)], k) for k in range(64)]
    st0 = Streaks(r0, 26, 5, ((-7, 7), (-3, 7), (.5, 7)), 'st0')
    sg0 = group((0, 0, .35), r0, 'sg0'); seat0 = Seat(sg0, (0, 0, .12), True, 's0s'); sg0.scale = (2.1,) * 3
    cyl(.62, .10, (0, 0, .0), M['grey'], .02, sg0, verts=64); torus(.62, .012, (0, 0, .05), glow(AMBER, 18, 'ped'), sg0, seg=80); torus(.5, .006, (0, 0, .055), glow(CYAN, 14, 'ped2'), sg0, seg=80)
    camera(s, 30, 3.5)
cut0 = loc_cut('cut0', 0)
s.labels = [dict(word=3, text='JET GOING DOWN', p=lambda: j0.at(-4.6, -.8, .6), dx=-120, dy=-330, until=cut0),
            dict(word=14, text='EJECTION SEAT', p=lambda: seat0.at(-.1, -.2, 1.40), dx=-220, dy=-190, **{'from': cut0})]
def u0(t, d, s=s):
    a = t < cut0; vis(j0.g, a); vis(sg0, not a); vis(j0.seat.fl[0].g, False); vis(j0.seat.fl[1].g, False)
    for o, _, _ in puffs: o.hide_render = not a
    for o, _ in st0.s: o.hide_render = not a
    for f in j0.cfl + seat0.fl: f.set(0)
    if a:
        lift(2.5); k = t / cut0
        P = V(lerp(-.6, .9, k), 0, lerp(4.9, 3.5, k)); j0.g.location = P
        j0.g.rotation_euler = (.35 + .22 * math.sin(t * 1.7), .38 + .05 * math.sin(t * 2.3), 0)
        ff0.set(1.0, t); bpy.context.view_layer.update()
        E = j0.at(-7.4, -.44, 0); back = (j0.at(-8, 0, 0) - j0.at(0, 0, 0)).normalized()
        for o, q, i in puffs:
            age = ((t * 1.1 + i / 64 * 1.6) % 1.6); L = age * 4.6
            rr = .10 + .34 * age ** .8 * (1 + .25 * q[0]); o.location = E + back * (L + .25) + V(0, q[1], q[2]) * (.05 + .22 * age) + V(0, 0, .10 * age * age)
            if i % 7 == 0: rr *= .75 * max(.02, 1 - age * 1.1)
            o.scale = (rr,) * 3
        st0.set(t * 14, (-.93, 0, .37), 1.0)
        look(s.cam, P + V(lerp(9.8, 9.0, k), lerp(-7.6, -7.2, k), lerp(1.0, 1.6, k)), P + V(-.35, 0, -.1), focus=9.6)
    else:
        lift(0); tl = t - cut0; k = ease(tl / (d - cut0)); an = lerp(-.62, -1.05, k); R = lerp(7.2, 6.5, k)
        set_glow(seat0.hanM, None, 7)
        look(s.cam, (R * math.cos(an), R * math.sin(an), lerp(2.4, 2.9, k)), (.22, 0, 2.15))
s.update = u0

# ================================================================ 1: handle → canopy jettison → leg restraints
s = Shot('s1'); shots.append(s)
JS = 1.9; JL = (-CX * JS, 0, 1.75)
with s:
    r1 = group(name='r1'); j1 = Jet(r1, JL, JS, cut=True, name='j1'); camera(s, 30, 3.0)
cut1 = loc_cut('cut1', 1); pl1 = j1.seat.pilot; tSt = W(1, 13)
s.labels = [dict(word=7, text='HANDLE', p=lambda: wpos(j1.seat.han, (0, 0, .13)), dx=220, dy=-260, until=cut1),
            dict(word=9, text='CANOPY', p=lambda: wpos(j1.can, (-.2, -.3, .6)), dx=-160, dy=150, **{'from': cut1, 'until': tSt}),
            dict(word=16, text='LEG STRAPS', p=lambda: wpos(pl1.g, (.53, -.2, -.1)), dx=60, dy=300, **{'from': tSt})]
def u1(t, d, s=s):
    lift(1.0); st = j1.seat; st.flame(0, t)
    if t < cut1:
        pull = eo(clamp((t - W(1, 4)) / .35, 0, 1)); st.han.location.z = .44 + .05 * pull
        set_glow(st.hanM, None, 4 + 3 * math.sin(t * 7) ** 2 + 12 * pull); set_glow(pl1.strapM, CYAN, 1)
        j1.can.location = (CX + .42, 0, .40); j1.can.rotation_euler = (0, 0, 0)
        for f in j1.cfl: f.set(0)
        k = ease(t / cut1); tg = wpos(st.g, (.25, 0, .52))
        look(s.cam, tg + V(lerp(4.6, 3.1, k), lerp(-4.6, -2.7, k), lerp(2.2, 2.2, k)), tg + V(lerp(0, .1, k), 0, lerp(.35, .30, k)))
    else:
        tl = t - cut1; k = ease(tl / (d - cut1)); set_glow(st.hanM, None, 5)
        q = clamp((tl - .25) / 1.9, 0, 1); u = q * q * 1.3
        j1.can.location = (CX + .42 - 2.6 * u, 0, .40 + 2.3 * u + .25 * min(q * 4, 1)); j1.can.rotation_euler = (0, -1.2 * u - .25 * min(q * 4, 1), 0)
        for f in j1.cfl: f.set(1.0 if .02 < q < .75 else 0, t)
        tt = t - tSt; g = eo(clamp(tt / .6, 0, 1)); set_glow(pl1.strapM, CYAN, 1 + (26 + 10 * math.sin(tt * 12)) * g)
        for o, c in pl1.garters: o.scale = (lerp(1.7, 1.0, g),) * 2 + (lerp(1.0, 1.5, g),)
        kz = ease(clamp((t - tSt + .5) / 1.1, 0, 1)); tg = wpos(st.g, (.25, 0, .5))
        A = tg + V(4.2, -9.4, 2.6); B = tg + V(3.4, -4.8, 1.3)
        look(s.cam, lv(A, B, kz), lv(tg + V(-.3, 0, 1.2), tg + V(.35, 0, .15), kz))
s.update = u1

# ================================================================ 2: ejection gun fires the seat up the rails
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='r2'); j2 = Jet(r2, JL, JS, cut=True, canopy=False, name='j2')
    gunT = cyl(.075, 1.0, (-.33, 0, .45), M['brass'], .015, j2.rail, verts=28)
    gunS = [cyl(r_, 1.0, (-.33, 0, .5), m_, 0, j2.rail, verts=24) for r_, m_ in ((.058, M['chrome']), (.044, M['steel']))]
    gunF = glow((1, .5, .12), 20, 'gunF'); gf = [torus(.085, .02, (-.33, 0, z), gunF, j2.rail, seg=28, rseg=8) for z in (.1, .5, .92)]
    rnd = random.Random(9); gp = [(sphere(1, (0, 0, -50), smM[2] if k % 2 else gunF, j2.rail, 14), rnd.uniform(0, math.tau), rnd.uniform(.4, 1)) for k in range(18)]
    gaM = glow(AMBER, 28, 'gaM'); ga = []
    for sy in (-1, 1):
        g_ = group((0, 0, 0), j2.seat.g, 'ga'); cyl(.028, .6, (0, 0, .3), gaM, 0, g_, verts=16); cone(.075, 0, .16, (0, 0, .67), gaM, 0, g_, verts=20); g_.location = (.28, sy * .42, .5); ga.append(g_)
    camera(s, 30, 3.2)
tF = W(2, 4) - .05
s.labels = [dict(word=3, text='EJECTION GUN', p=lambda: wpos(j2.rail, (-.33, -.08, .55)), dx=-190, dy=240, until=W(2, 9)),
            dict(word=9, text='RAILS', p=lambda: wpos(j2.rail, (-.40, -.2, 1.55)), dx=-200, dy=180, until=W(2, 12)),
            dict(word=13, text='≈ 18 g', p=lambda: wpos(j2.seat.g, (.28, -.42, 1.2)), dx=200, dy=-140)]
def u2(t, d, s=s):
    lift(1.5); st = j2.seat; st.flame(0, t); set_glow(st.pilot.strapM, CYAN, 10)
    # slow motion: quick first kick, then a long glide up the rails
    q = clamp((t - tF) / (d - tF), 0, 1) if t > tF else 0; h = 1.95 * (q ** 1.25)
    st.g.location = (0, 0, h)
    top = h + .25
    for i, o in enumerate(gunS):
        z1 = lerp(.9, top, (i + 1) / 2) if h > .65 else .9; z0 = .85 + (0 if i == 0 else 0); o.location = (-.33, 0, (z0 + max(z1, z0 + .02)) / 2); o.scale = (1, 1, max(z1 - z0, .02))
    fl = math.exp(-max(0, t - tF) * 1.1) if t > tF else 0
    set_glow(gunF, None, 3 + 45 * fl); set_glow(j2.railM, None, 8 + 20 * fl)
    for k_, (o, a, q_) in enumerate(gp):
        tt = t - tF - .03 * k_
        if tt <= 0 or tt > 1.6: o.location = (0, 0, -50); continue
        r_ = .12 + .55 * eo(tt / 1.6) * q_; o.location = (-.15 + r_ * math.cos(a), r_ * .9 * math.sin(a), .04 + .05 * q_ + .1 * tt); o.scale = (.09 * q_ * (1 - tt / 1.6) + .001,) * 3
    on = t > W(2, 11); pu = eo(clamp((t - W(2, 11)) / .4, 0, 1))
    for g_ in ga: vis(g_, on); g_.scale = (1, 1, max(.01, pu * (.9 + .1 * math.sin(t * 20))))
    sh = .025 * fl * math.sin(t * 70); k = ease(t / d); tg = wpos(j2.rail, (0, 0, .75 + .62 * h))
    look(s.cam, tg + V(lerp(3.0, 3.8, k), lerp(-6.4, -7.8, k), lerp(1.0, .5, k)), tg + V(.1, 0, sh + .35))
s.update = u2

# ================================================================ 3: rocket → works from a parked jet
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='r3'); j3 = Jet(r3, (0, 0, 0), 1.0, gear=True, seat=False, canopy=False, name='j3')
    sg3 = group((0, 0, 0), r3, 'sg3'); seat3 = Seat(sg3, (0, 0, 0), True, 's3s')
    smL = [paint((.42, .42, .50), .95, 0, 0, 'smL')]; trM = glow((1, .5, .12), 10, 'trM'); set_alpha(trM, .7); tr3 = [tube((0, 0, 0), (0, 0, 1), .022, trM, r3, 10) for _ in range(30)]
    rnd = random.Random(4); sm3 = [(sphere(1, (0, 0, -50), smL[0], r3, 20), [rnd.uniform(-1, 1) for _ in range(3)]) for _ in range(120)]
    camera(s, 30, 3.5)
cut3 = loc_cut('cut3', 3)
s.labels = [dict(word=2, text='ROCKET MOTOR', p=lambda: seat3.at(0, -.2, -.05), dx=-210, dy=160, until=cut3),
            dict(word=13, text='ZERO SPEED, ZERO HEIGHT', p=lambda: j3.at(2.2, -1.1, .2), dx=40, dy=240, **{'from': cut3})]
def path3(q):   # seat path above the parked jet, jet-scale .40
    return V(1.5 - .55 * q - .55 * q * q, 0, 1.0 + 4.0 * (1 - (1 - q) ** 1.8))
def u3(t, d, s=s):
    set_glow(seat3.pilot.strapM, CYAN, 8)
    if t < cut3:
        for o in tr3: o.location = (0, 0, -50)
        for o, _ in sm3: o.location = (0, 0, -50)
        lift(2.5); k = t / cut3; j3.sc = 1.9; j3.g.scale = (1.9,) * 3; j3.g.location = (-CX * 1.9 + .5 * k, 0, lerp(.9, -.5, k)); sg3.scale = (1.9,) * 3
        sg3.location = (-.15, 0, lerp(3.1, 4.0, ease(k))); sg3.rotation_euler = (0, -.16, 0)
        seat3.flame(eo(clamp((t - .1) / .3, 0, 1)) * 1.1, t); tg = wpos(sg3, (0, 0, .35))
        look(s.cam, tg + V(lerp(4.6, 4.2, k), lerp(-8.2, -7.6, k), lerp(-.2, -.8, k)), tg + V(.1, 0, 0))
    else:
        lift(1.0); tl = t - cut3; q = eo(clamp((tl - .1) / (d - cut3), 0, 1)) * .98 + .02 * tl / (d - cut3)
        JS3 = .40; j3.g.scale = (JS3,) * 3; j3.g.location = (0, 0, 1.62 * JS3); P = path3(q); sg3.scale = (.75,) * 3; sg3.location = P; sg3.rotation_euler = (0, -.16 - .22 * q, 0)
        seat3.flame(clamp(1.25 - q * .75, 0, 1) * 1.2, t)
        for i, o in enumerate(tr3):
            a, b = path3(q * i / 30), path3(q * (i + 1) / 30); place_tube(o, a, b + V(0, 0, .002)); o.scale.x = o.scale.y = .3 + .9 * i / 30
        for i, (o, r_) in enumerate(sm3):
            f = i / 120 * q; age = max(0, q - f); P_ = path3(f); rr = .05 + .20 * age * (1 + .35 * r_[0]); o.location = P_ + V(r_[1], r_[2], 0) * .28 * age + V(0, .10, 0); o.scale = (rr if age > .03 else .001,) * 3
        k = ease(tl / (d - cut3)); look(s.cam, (lerp(5.6, 5.4, k), lerp(-10.2, -10.8, k), lerp(1.4, 2.0, k)), (lerp(.8, .5, k), 0, lerp(2.8, 3.5, k)))
s.update = u3

# ================================================================ 4: drogue steadies and slows
s = Shot('s4'); shots.append(s)
with s:
    r4 = group(name='r4'); sg4 = group((0, 0, 0), r4, 'sg4'); seat4 = Seat(sg4, (0, 0, -.7), True, 's4s'); sg4.scale = (1.5,) * 3
    dr4 = Chute(r4, .95, .62, 2.5, 14, .14, 'dr4', .009)
    br4 = [tube((0, 0, 0), (0, 0, 1), .014, M['strap'], r4, 8) for _ in range(3)]
    st4 = Streaks(r4, 46, 11, ((-9, 8), (-4, 8), (.3, 8)), 'st4', .009)
    dgM = glow(AMBER, 26, 'dgM'); dg4 = group((0, 0, 0), r4, 'dg4'); cyl(.05, 1.0, (0, 0, .5), dgM, 0, dg4, verts=16); cone(.14, 0, .3, (0, 0, 1.12), dgM, 0, dg4, verts=24)
    camera(s, 30, 3.5)
cut4 = loc_cut('cut4', 4); tD = W(4, 2) - .1
s.labels = [dict(word=2, text='DROGUE PARACHUTE', p=lambda: wpos(dr4.g, (0, -.5, 2.9)), dx=40, dy=-300, until=cut4),
            dict(word=11, text='DRAG', p=lambda: wpos(dg4, (0, 0, .7)), dx=-60, dy=230, **{'from': cut4})]
def u4(t, d, s=s):
    lift(2.0); set_glow(seat4.pilot.strapM, CYAN, 8); seat4.flame(0, t)
    inf = eo(clamp((t - tD) / .55, 0, 1)); out = eo(clamp((t - tD + .25) / .5, 0, 1))
    wob = math.exp(-max(0, t - tD) * 1.5); C = V(1.3, 0, 3.8); sg4.location = C
    sg4.rotation_euler = (.22 * wob * math.sin(t * 5 + 1), lerp(-.35, -.12, inf) + .38 * wob * math.sin(t * 4.2), .18 * wob * math.sin(t * 3.5))
    bpy.context.view_layer.update()
    A = [seat4.at(-.33, sy * .16, 1.40) for sy in (-1, 1)] + [seat4.at(-.33, 0, .5)]; D = V(-1, .10 * math.sin(t * 2.2), .16 + .05 * math.sin(t * 3)).normalized(); J = seat4.at(-.33, 0, 1.1) + D * .9 * max(out, .05)
    for o, a in zip(br4, A): place_tube(o, a, J)
    dr4.set(J, D, inf * (1 + .02 * math.sin(t * 16)), max(.05, out)); vis(dr4.g, out > .03)
    ph = 15 * t if t < cut4 else 15 * cut4 + 10 * (1 - math.exp(-(t - cut4) * 1.1))          # airflow eases off as the seat slows
    v = 1 if t < cut4 else max(.25, math.exp(-(t - cut4) * 1.1)); st4.set(ph, (-1, 0, .02), 1.5 * v)
    if t < cut4:
        dg4.location = (0, 0, -50); k = ease(t / cut4)
        look(s.cam, (lerp(8.6, 8.2, k), lerp(-8.6, -9.6, k), lerp(3.4, 3.8, k)), (lerp(.5, -.15, k), 0, 4.15), focus=11)
    else:
        tl = t - cut4; k = ease(tl / (d - cut4)); g = eo(clamp((t - W(4, 11) + .15) / .5, 0, 1))
        dg4.location = C + V(-.2, -1.0, -.1); dg4.rotation_mode = 'QUATERNION'; dg4.rotation_quaternion = V(-1, 0, .1).to_track_quat('Z', 'Y'); dg4.scale = (max(g, .001),) * 2 + (max(.01, 1.5 * g),); vis(dg4, g > .02)
        look(s.cam, (lerp(-8.6, -8.0, k), lerp(-8.4, -9.4, k), lerp(4.8, 5.0, k)), (lerp(-.8, -.75, k), 0, 4.15), focus=11)
s.update = u4

# ================================================================ 5: seat drops away, main parachute opens → hero descent
s = Shot('s5'); shots.append(s)
with s:
    r5 = group(name='r5'); sg5 = group((0, 0, 0), r5, 'sg5'); seat5 = Seat(sg5, (0, 0, -.7), False, 's5s')
    pg5 = group((0, 0, 0), r5, 'pg5'); p5 = Pilot(pg5, (0, 0, -.6), 'hang', 'p5')
    ch5 = Chute(r5, 1.75, 1.15, 2.7, 24, .07, 'ch5', .006)
    ris5 = [tube((0, 0, 0), (0, 0, 1), .014, M['strap'], r5, 8) for _ in range(2)]
    st5 = Streaks(r5, 26, 21, ((-5, 5), (-3, 7), (0, 10)), 'st5', .007)
    camera(s, 30, 4.0)
cut5 = loc_cut('cut5', 5); tO = W(5, 7) - .1
s.labels = [dict(word=2, text='SEAT FALLS AWAY', p=lambda: seat5.at(.1, -.2, .6), dx=40, dy=150, until=W(5, 7)),
            dict(word=7, text='MAIN PARACHUTE', p=lambda: wpos(ch5.g, (0, -.6, 3.6)), dx=60, dy=-170, until=cut5)]
def u5(t, d, s=s):
    lift(3.0); seat5.flame(0, t); set_glow(p5.strapM, CYAN, 5)
    a = t < cut5; sw = .10 * math.sin(t * 1.5); inf = clamp((t - tO) / 1.0, 0, 1); inf = eo(inf) * (1 + .06 * math.sin(inf * PI) * 1) if t > tO else 0
    inf = min(inf, 1.05); str_ = eo(clamp((t - .35) / .8, 0, 1)); sc = 1.25 if a else 1.0
    if a:
        P = V(.1, 0, 3.2); pg5.location = P; pg5.scale = (1.25,) * 3; pg5.rotation_euler = (0, lerp(-.55, 0, inf) + sw, .25)
        f = max(0, t - .25); sg5.scale = (1.25,) * 3; sg5.location = P + V(-.30 - .55 * f, .0 + .1 * f, .08 - .62 * f * f); sg5.rotation_euler = (.25 * f, -.4 - .75 * f, .25); vis(sg5, sg5.location.z > -1)
    else:
        tl = t - cut5; P = V(.0, 0, lerp(3.0, 2.2, tl / (d - cut5))); pg5.location = P; pg5.scale = (1.0,) * 3; pg5.rotation_euler = (0, -sw, PI + .75 + .10 * tl); vis(sg5, False); inf = 1.0
    vis(seat5.han, False)
    bpy.context.view_layer.update(); D = V(lerp(-.55, 0, min(inf, 1)) + sw, 0, 1).normalized(); J = wpos(pg5, (0, 0, .42)) + D * .25
    for o, sy in zip(ris5, (-1, 1)): place_tube(o, wpos(pg5, (-.02, sy * .12, .02)), J)
    ch5.set(J, D, inf + (.015 * math.sin(t * 6) if inf > .9 else 0), max(.05, str_) * (.8 if a else .78)); ch5.g.scale *= (sc * .95 if a else 1.12)
    st5.set((9 * t if a else 9 * cut5 + 1.6 * (t - cut5)), (0, 0, 1), .9 if a else .35)
    if a:
        k = ease(t / cut5); look(s.cam, (lerp(4.2, 4.8, k), lerp(-6.8, -10.8, k), 3.0), (0, 0, lerp(3.6, 4.9, k)), focus=lerp(7.8, 11.8, k))
    else:
        tl = t - cut5; k = ease(tl / (d - cut5)); look(s.cam, (lerp(-4.6, -2.8, k), lerp(-9.6, -10.6, k), lerp(1.2, 1.0, k)), (0, 0, lerp(4.35, 3.65, k)), focus=10.8)
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
