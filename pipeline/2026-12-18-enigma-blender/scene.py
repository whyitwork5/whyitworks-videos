# Enigma machine — Blender/Cycles scene.   Run: python3 scene.py <from> <to>   (15 fps frames, resumable)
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
def lights(mul=1.0, key=None, dz=0.0):
    for k, l in env['lights'].items():
        l.location = _L0[k][0] + V(0, 0, dz); l.data.energy = _L0[k][1] * (key if (k == 'key' and key is not None) else mul)

def vis(g, on):
    for o in [g] + list(g.children_recursive): o.hide_render = not on
def k01(t, a, b): return clamp((t - a) / (b - a), 0, 1)
def ss(x): x = clamp(x, 0, 1); return x * x * (3 - 2 * x)
def place_tube(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (o.scale.x, o.scale.x, max(d.length, 1e-3))
def utube(r, mat, parent, v=10): return cyl(r, 1.0, (0, 0, -60), mat, 0, parent, verts=v)

def text(body, size, loc, mat, parent, rot=(0, 0, 0), ext=.004):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = ext
    o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    cu.materials.append(mat)
    if parent is not None: o.parent = parent
    return o

M = dict(
    wood=paint((.16, .075, .035), .38, 0, .7, 'wood'), plate=paint((.045, .048, .055), .42, .5, .4, 'plate'), plate2=paint((.10, .11, .13), .5, .4, .3, 'plate2'),
    bake=paint((.012, .012, .014), .22, 0, 1.0, 'bake'), chrome=metal((.92, .92, .94), .08, 'chrome'), steel=metal((.7, .72, .76), .22, 'steel'),
    brass=metal((.95, .68, .32), .2, 'brass'), cap=paint((.02, .02, .022), .3, 0, .9, 'cap'), white=paint((.92, .92, .9), .45, 0, 0, 'whiteT'),
    ink=paint((.02, .015, .01), .6, 0, 0, 'ink'), rubber=paint((.03, .03, .035), .55, 0, .2, 'rubber'), glassW=glass((.9, .95, 1), .03, name='glassW'),
)
ROWS = ["QWERTZUIO", "ASDFGHJK", "PYXCVBNML"]
def kxy(ch):
    for r, row in enumerate(ROWS):
        if ch in row: i = row.index(ch); return (i - (len(row) - 1) / 2) * .36 + (.0 if r != 1 else 0), r
    raise KeyError(ch)

# ---------------------------------------------------------------- the machine (generic, no markings). Front faces -Y, top plate at z=1.0
class Machine:
    def __init__(self, parent, name='mc', cables=True):
        self.g = g = group((0, 0, 0), parent, name); self.keys = {}; self.lamps = {}; self.lampM = {}; self.sock = {}
        box((3.6, 3.3, 1.0), (0, 0, .5), M['wood'], .07, g)
        box((3.42, 3.12, .05), (0, 0, 1.0), M['plate'], .02, g)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box((.22, .22, .22), (sx * 1.72, sy * 1.57, .92), M['brass'], .03, g); box((.22, .22, .22), (sx * 1.72, sy * 1.57, .1), M['brass'], .03, g)
            box((.07, .7, .1), (sx * 1.86, 0, .72), M['chrome'], .03, g); box((.05, .1, .16), (sx * 1.83, -.33, .72), M['steel'], .02, g); box((.05, .1, .16), (sx * 1.83, .33, .72), M['steel'], .02, g)
        # lid, opened back
        lid = group((0, 1.68, 1.0), g, 'lid'); lid.rotation_euler = (-.32, 0, 0)
        box((3.6, .12, 1.7), (0, .06, .85), M['wood'], .05, lid); box((3.2, .03, 1.35), (0, -.01, .85), M['plate2'], .015, lid)
        for x in (-1.2, 1.2): box((.3, .05, .1), (x, -.03, 1.4), M['brass'], .02, lid)
        # keyboard deck + keys
        box((3.3, 1.05, .04), (0, -.86, 1.04), M['plate'], .015, g)
        for ch in "".join(ROWS):
            x, r = kxy(ch); y = [-.52, -.86, -1.2][r]; kg = group((x, y, 0), g, 'k' + ch); self.keys[ch] = kg
            cyl(.035, .2, (0, 0, 1.12), M['steel'], .01, kg, verts=16); cyl(.125, .05, (0, 0, 1.235), M['cap'], .015, kg)
            torus(.125, .013, (0, 0, 1.235), M['chrome'], kg, seg=40, rseg=8); text(ch, .15, (0, 0, 1.262), M['white'], kg)
        # lampboard
        box((3.3, 1.0, .05), (0, .32, 1.04), M['plate2'], .015, g)
        for ch in "".join(ROWS):
            x, r = kxy(ch); y = [.64, .33, .02][r]; m = glow((1.0, .82, .55), .35, 'lamp' + ch); self.lampM[ch] = m
            cyl(.115, .02, (x, y, 1.075), m, .005, g); torus(.122, .014, (x, y, 1.08), M['chrome'], g, seg=40, rseg=8); text(ch, .14, (x, y, 1.088), M['ink'], g)
            self.lamps[ch] = (x, y, 1.09)
        # rotor housing with three thumbwheels + letter windows
        box((2.3, .66, .2), (0, 1.25, 1.1), M['plate'], .04, g); self.wheels = []; self.win = []
        for x in (-.55, 0, .55):
            tw = group((x, 1.27, 1.26), g, 'tw'); self.wheels.append(tw)
            cyl(.30, .10, (0, 0, 0), M['bake'], .02, tw, rot=(0, PI / 2, 0))
            for i in range(24):
                a = i / 24 * math.tau; box((.11, .04, .05), (0, .31 * math.cos(a), .31 * math.sin(a)), M['bake'], .01, tw, rot=(a, 0, 0))
            box((.24, .08, .22), (x, .9, 1.25), M['plate2'], .02, g, rot=(.5, 0, 0)); box((.18, .02, .16), (x, .87, 1.265), M['glassW'], .005, g, rot=(.5, 0, 0))
            self.win.append(text('A', .17, (x, .855, 1.275), M['white'], g, rot=(.5 + PI / 2 - .6, 0, 0)))
        for x in (-1.35, 1.35): cyl(.07, .06, (x, 1.25, 1.22), M['brass'], .01, g); box((.3, .5, .04), (x, 1.25, 1.2), M['plate2'], .01, g)
        # plugboard on the front face
        box((3.3, .05, .7), (0, -1.665, .48), M['plate2'], .02, g)
        for x in (-1.55, 1.55):
            for z in (.2, .76): cyl(.03, .02, (x, -1.695, z), M['brass'], .005, g, rot=(PI / 2, 0, 0))
        for ch in "".join(ROWS):
            x, r = kxy(ch); z = [.72, .48, .24][r]; self.sock[ch] = V(x, -1.69, z)
            cyl(.07, .025, (x, -1.69, z), M['chrome'], .006, g, rot=(PI / 2, 0, 0)); cyl(.045, .02, (x, -1.7, z), M['bake'], .004, g, rot=(PI / 2, 0, 0))
            for dx in (-.02, .02): cyl(.012, .02, (x + dx, -1.705, z), M['brass'], 0, g, rot=(PI / 2, 0, 0), verts=12)
            text(ch, .08, (x, -1.692, z + .105), M['white'], g, rot=(PI / 2, 0, 0))
        self.cables = {}
        if cables:
            for a, b in (('A', 'T'), ('W', 'P'), ('E', 'K'), ('R', 'Y'), ('Z', 'L'), ('U', 'C'), ('O', 'F')):
                m = paint((.03, .03, .035), .5, 0, .3, 'cab' + a); self.cables[a + b] = (self.cable(self.sock[a], self.sock[b], m), m)
    def cable_pts(self, A, B, n=14):
        sag = .28 + .1 * abs(A.x - B.x); pts = []
        for i in range(n + 1):
            s = i / n; p = A.lerp(B, s); p = p + V(0, -.16 - .12 * math.sin(PI * s), -sag * math.sin(PI * s)); pts.append(p)
        return [A + V(0, -.05, 0)] + pts[1:-1] + [B + V(0, -.05, 0)]
    def cable(self, A, B, m):
        g = self.g; pts = self.cable_pts(A, B)
        for p, q in zip(pts, pts[1:]): tube(p, q, .024, m, g, verts=10)
        for P in (A, B): cyl(.05, .14, P + V(0, -.07, 0), M['chrome'], .01, g, rot=(PI / 2, 0, 0)); cyl(.035, .1, P + V(0, -.18, 0), M['rubber'], .01, g, rot=(PI / 2, 0, 0))
        return pts
    def press(self, ch, k): self.keys[ch].location.z = -.075 * k
    def lamp(self, ch, s): set_glow(self.lampM[ch], (1.0, .2, .0) if s > .5 else (1.0, .82, .55), .22 + .2 * s)
    def dark(self):
        for ch in self.lampM: self.lamp(ch, 0)
    def window(self, i, ch): self.win[i].data.body = ch
    def key_top(self, ch): return wpos(self.keys[ch], (0, 0, 1.27))

# ---------------------------------------------------------------- exploded rotor stack (axis Z): entry wheel, 3 rotors, reflector
N26 = 26; DA = math.tau / N26; BASE = -PI / 2; RC, RW = .80, .70
def ang(i): return BASE + i * DA
def cp(r, i, z): a = ang(i); return (r * math.cos(a), r * math.sin(a), z)
WCOL = [(.25, .35, 1.0), (.55, .25, 1.0), (.1, .6, 1.0)]
class Rotor:
    def __init__(self, parent, seed, name):
        rn = random.Random(seed); self.p = list(range(N26)); rn.shuffle(self.p); self.inv = [0] * N26
        for i, j in enumerate(self.p): self.inv[j] = i
        self.g = g = group((0, 0, 0), parent, name); self.wm = [glow(c, 2.0, name + 'w' + str(k)) for k, c in enumerate(WCOL)]
        cyl(1.0, .07, (0, 0, -.19), M['bake'], .02, g, verts=72); cyl(1.0, .07, (0, 0, .19), M['bake'], .02, g, verts=72)
        torus(1.0, .02, (0, 0, .23), M['brass'], g, seg=72, rseg=8); torus(1.0, .02, (0, 0, -.23), M['brass'], g, seg=72, rseg=8)
        cyl(.26, .40, (0, 0, 0), M['chrome'], .03, g); cyl(.16, .1, (0, 0, .25), M['steel'], .02, g)
        cyl(1.1, .07, (0, 0, -.31), M['plate2'], .02, g, verts=72)
        for i in range(N26):
            a = ang(i); cyl(.04, .07, cp(RC, i, .255), M['brass'], .01, g, verts=16); cyl(.055, .015, cp(RC, i, -.23), M['brass'], .004, g, verts=16)
            box((.12, .05, .07), (1.13 * math.cos(a + DA / 2), 1.13 * math.sin(a + DA / 2), -.31), M['plate2'], .015, g, rot=(0, 0, a + DA / 2))
            tube(cp(RW, i, -.155), cp(RW, self.p[i], .155), .011, self.wm[i % 3], g, verts=8)
        for i in range(6): a = i / 6 * math.tau; cyl(.035, .02, (.45 * math.cos(a), .45 * math.sin(a), .23), M['chrome'], .006, g, verts=12)
        box((.12, .06, .08), (1.04, 0, .2), M['brass'], .02, g)

class Stack:
    ZE, ZX, ZC = .9, [2.0, 3.1, 4.2, 5.3], [1.5, 2.05, 2.6, 3.15]
    def __init__(self, parent, name):
        self.g = g = group((0, 0, 0), parent, name); GA, GC = glow(AMBER, 10, name + 'pa'), glow(CYAN, 8, name + 'pc')
        cyl(1.5, .14, (0, 0, .07), M['plate'], .04, g, verts=96); torus(1.5, .016, (0, 0, .14), GA, g, seg=96); torus(1.25, .012, (0, 0, .145), GC, g, seg=96)
        tube((0, 0, .14), (0, 0, 5.75), .07, M['chrome'], g, 24)
        self.ent = e = group((0, 0, self.ZE), g, name + 'e'); cyl(1.0, .12, (0, 0, 0), M['plate2'], .03, e, verts=72); torus(1.0, .02, (0, 0, .06), M['brass'], e, seg=72, rseg=8)
        for i in range(N26): cyl(.045, .05, cp(RC, i, .085), M['brass'], .01, e, verts=16)
        self.rot = [Rotor(g, s, name + 'r' + str(k)) for k, s in enumerate((11, 23, 37))]
        rn = random.Random(5); idx = list(range(N26)); rn.shuffle(idx); self.R = [0] * N26
        for a, b in zip(idx[::2], idx[1::2]): self.R[a] = b; self.R[b] = a
        self.ref = r = group((0, 0, 0), g, name + 'rf'); self.rm = glow(MAG, 2.0, name + 'rm')
        cyl(1.0, .07, (0, 0, -.17), M['bake'], .02, r, verts=72); cyl(1.08, .14, (0, 0, .2), M['plate'], .04, r, verts=72); torus(1.08, .025, (0, 0, .27), M['chrome'], r, seg=72, rseg=8)
        cyl(.3, .3, (0, 0, .0), M['chrome'], .03, r); cyl(.2, .1, (0, 0, .32), M['steel'], .02, r)
        for i in range(8): a = i / 8 * math.tau; cyl(.04, .03, (.8 * math.cos(a), .8 * math.sin(a), .28), M['brass'], .008, r, verts=12)
        for i in range(N26):
            cyl(.055, .015, cp(RC, i, -.215), M['brass'], .004, r, verts=16)
            if i < self.R[i]:
                j = self.R[i]; tube(cp(RW, i, -.13), cp(RW, i, .06), .011, self.rm, r, 8); tube(cp(RW, j, -.13), cp(RW, j, .06), .011, self.rm, r, 8); tube(cp(RW, i, .06), cp(RW, j, .06), .011, self.rm, r, 8)
        self.off = [0, 0, 0]; self.spin = [0.0, 0.0, 0.0]; self.set(1)
    def set(self, e, off=None, spin=None):
        self.off = off or self.off; self.spin = spin or [0.0, 0.0, 0.0]
        for k, rg in enumerate([r.g for r in self.rot] + [self.ref]):
            q = ease(k01(e, k * .12, k * .12 + .64)); rg.location.z = lerp(self.ZC[k], self.ZX[k], q)
            if k < 3: rg.rotation_euler.z = (self.off[k] + self.spin[k]) * DA
        bpy.context.view_layer.update()
    def wires(self, s):
        for r in self.rot:
            for m in r.wm: wiw.set_glow(m, None, s)
        wiw.set_glow(self.rm, None, s)
    def trace(self, i0):
        """World points of the current path for entry contact i0: forward (to reflector) and back (to the entry). Returns fwd, back, out index."""
        Ez = self.ZE + .1; f = [V(*cp(RC, i0, .15)), V(*cp(RC, i0, Ez))]; w = i0
        for k, r in enumerate(self.rot):
            i = (w - self.off[k]) % N26; G = r.g
            f += [wpos(G, cp(RC, i, -.24)), wpos(G, cp(RW, i, -.155)), wpos(G, cp(RW, r.p[i], .155)), wpos(G, cp(RC, r.p[i], .25))]; w = (r.p[i] + self.off[k]) % N26
        G = self.ref; j = w; w = self.R[j]
        f += [wpos(G, cp(RC, j, -.22)), wpos(G, cp(RW, j, -.13)), wpos(G, cp(RW, j, .06)), wpos(G, cp(RW, w, .06)), wpos(G, cp(RW, w, -.13)), wpos(G, cp(RC, w, -.22))]
        b = [f[-1]]
        for k in (2, 1, 0):
            r = self.rot[k]; G = r.g; kk = (w - self.off[k]) % N26; i = r.inv[kk]
            b += [wpos(G, cp(RC, kk, .25)), wpos(G, cp(RW, kk, .155)), wpos(G, cp(RW, i, -.155)), wpos(G, cp(RC, i, -.24))]; w = (i + self.off[k]) % N26
        b += [V(*cp(RC, w, Ez)), V(*cp(RC, w, .15))]
        return f, b, w
    def out_index(self, i0, off):
        w = i0
        for k, r in enumerate(self.rot): w = (r.p[(w - off[k]) % N26] + off[k]) % N26
        w = self.R[w]
        for k in (2, 1, 0): r = self.rot[k]; w = (r.inv[(w - off[k]) % N26] + off[k]) % N26
        return w
    def find_off(self, i0, want):
        """Rotor offsets so the returning contact lands near the front-facing side (readable)."""
        best = None
        for a in range(N26):
            for b in (0, 3, 7):
                o = [a, b, 11]; w = self.out_index(i0, o); sc_ = -abs(((w - want + 13) % N26) - 13)
                if best is None or sc_ > best[0]: best = (sc_, o)
        return best[1]

class Path:
    def __init__(self, parent, col, n=40, r=.03, name='pth'):
        self.m = glow(col, 14, name); self.seg = [utube(r, self.m, parent, 12) for _ in range(n)]; self.head = sphere(r * 2.4, (0, 0, -60), glow(col, 30, name + 'h'), parent, 20)
        for o in self.seg + [self.head]: o.visible_shadow = False
    def set(self, pts, frac, show_head=True):
        L = [(a - b).length for a, b in zip(pts, pts[1:])]; tot = sum(L); want = tot * clamp(frac, 0, 1); acc = 0; tip = None
        for k, o in enumerate(self.seg):
            if k >= len(L) or want <= acc + 1e-4: o.location = (0, 0, -60); o.scale = (1, 1, .01); continue
            a, b = pts[k], pts[k + 1]; q = min(1, (want - acc) / L[k]); e = a.lerp(b, q); place_tube(o, a, e); acc += L[k]; tip = e
        if tip is not None and show_head and frac < .999: self.head.location = tip
        else: self.head.location = (0, 0, -60)
        return tip
    def at(self, pts, frac):
        L = [(a - b).length for a, b in zip(pts, pts[1:])]; want = sum(L) * frac; acc = 0
        for k, l in enumerate(L):
            if acc + l >= want: return pts[k].lerp(pts[k + 1], (want - acc) / max(l, 1e-6))
            acc += l
        return pts[-1]

def press_curve(t, t0): return ss(k01(t, t0 - .08, t0)) * (1 - ss(k01(t, t0 + .18, t0 + .34)))

shots = []
# ================================================================ 0: hero — the machine types gibberish
s = Shot('s0'); shots.append(s)
with s:
    mc0 = Machine(None, 'mc0'); camera(s, 30, 4.0)
TY0 = [(W(0, 3), 'H', 'X'), (W(0, 5), 'E', 'Q'), (W(0, 9), 'L', 'V'), (W(0, 10), 'L', 'M'), (W(0, 11), 'O', 'B'), (W(0, 13), 'A', 'Z')]
s.labels = [dict(word=8, text='KEYBOARD', p=lambda: mc0.key_top('C'), dx=-150, dy=150), dict(word=11, text='LAMPBOARD', p=lambda: V(*mc0.lamps['U']), dx=120, dy=-200)]
def u0(t, d, s=s):
    lights(1.0, 1.25); mc0.dark()
    for ch in mc0.keys: mc0.press(ch, 0)
    for t0, kch, lch in TY0:
        mc0.press(kch, max(mc0.keys[kch].location.z / -.075, press_curve(t, t0))); mc0.lamp(lch, 26 * press_curve(t, t0 + .02))
    k = ease(t / d); an = lerp(.32, .02, k); D = lerp(9.8, 7.8, k)
    look(s.cam, (D * math.sin(an), -D * math.cos(an), lerp(6.4, 4.6, k)), (0, lerp(.2, -.1, k), lerp(.9, .8, k)))
s.update = u0

# ================================================================ 1: key → plugboard swap
s = Shot('s1'); shots.append(s)
with s:
    mc1 = Machine(None, 'mc1'); pth1 = Path(None, AMBER, 40, .022, 'p1'); camera(s, 30, 3.2)
kA = mc1.key_top('A'); sA, sT = mc1.sock['A'], mc1.sock['T']; cab = mc1.cables['AT'][0]
P1 = [kA, kA + V(0, 0, -.25), V(kA.x, -1.64, .98), V(kA.x, -1.64, .8), sA + V(0, -.02, .1), sA + V(0, -.05, 0)] + cab[1:-1] + [sT + V(0, -.05, 0), sT + V(0, .1, 0), V(sT.x, -1.3, sT.z)]
tK, tP = W(1, 0) + .25, W(1, 9)
s.labels = [dict(word=1, text='KEY A', p=lambda: mc1.key_top('A'), dx=-170, dy=-150, until=W(1, 7)),
            dict(word=9, text='PLUGBOARD', p=lambda: mc1.sock['Q'] + V(0, 0, .1), dx=40, dy=-260), dict(word=10, text='A SWAPS WITH T', p=lambda: pth1.at(P1, .72), dx=120, dy=240)]
def u1(t, d, s=s):
    lights(1.0, 1.25); mc1.dark()
    for ch in mc1.keys: mc1.press(ch, 0)
    mc1.press('A', ss(k01(t, tK - .1, tK)) * (1 - ss(k01(t, d - .5, d - .2))))
    f = ease(k01(t, tK, tP + .9)); pth1.set(P1, f); hot = k01(f, .55, .6); wiw.set_glow(mc1.cables['AT'][1], AMBER, 12 * hot)
    k = ease(k01(t, .0, tP + .2))
    pos = lv(V(-2.2, -3.6, 3.7), V(-2.0, -6.4, .9), k); tg = lv(V(-.6, -.9, 1.15), V(-.25, -1.7, .42), k); look(s.cam, pos + V(.25 * t, 0, 0), tg)
s.update = u1

# ================================================================ 2: three rotors, scrambled wiring (exploded view)
s = Shot('s2'); shots.append(s)
with s:
    st2 = Stack(None, 'st2'); camera(s, 30, 5.0)
s.labels = [dict(word=1, text='THREE ROTORS', p=lambda: wpos(st2.rot[1].g, (1.05, 0, -.3)), dx=-170, dy=-90, until=W(2, 6)),
            dict(word=6, text='SCRAMBLED WIRING', p=lambda: wpos(st2.rot[1].g, cp(.5, 8, 0)), dx=-120, dy=-330, until=W(2, 10)),
            dict(word=10, text='26 CONTACTS', p=lambda: wpos(st2.rot[2].g, cp(RC, 5, .26)), dx=150, dy=-230)]
def u2(t, d, s=s):
    lights(1.0, 1.25); e = ease(k01(t, W(2, 1) - .4, W(2, 4)))
    st2.set(e, [0, 0, 0], [t * .9, -t * .5, t * .3]); st2.wires(lerp(1.0, 9.0, ss(k01(t, W(2, 6) - .2, W(2, 7) + .2))))
    k = ease(t / d); an = lerp(.75, .25, k); D = lerp(8.0, 10.2, k)
    look(s.cam, (D * math.sin(an), -D * math.cos(an), lerp(4.6, 4.2, k)), (0, 0, lerp(2.3, 3.1, k)))
s.update = u2

# ================================================================ 3: forward through rotors → reflector → back ; then the lamp lights
s = Shot('s3'); shots.append(s)
with s:
    st3 = Stack(None, 'st3'); pf3 = Path(None, AMBER, 30, .03, 'pf3'); pb3 = Path(None, MAG, 30, .03, 'pb3')
    mc3 = Machine(None, 'mc3', cables=False); camera(s, 30, 5.0)
cut3 = loc_cut('cut3', 3); OFF3 = st3.find_off(0, 3); st3.set(1, OFF3); F3, B3, O3 = st3.trace(0)
s.labels = [dict(word=1, text='REFLECTOR', p=lambda: wpos(st3.ref, (-1.05, 0, .2)), dx=-60, dy=-200, until=cut3),
            dict(word=5, text='BACK DOWN', p=lambda: pb3.at(B3, .78), dx=190, dy=130, until=cut3),
            dict(word=11, text='LAMP LIGHTS UP', p=lambda: V(*mc3.lamps['X']), dx=-60, dy=-260, **{'from': cut3})]
def u3(t, d, s=s):
    a = t < cut3; vis(st3.g, a); vis(mc3.g, not a); [setattr(o, 'hide_render', not a) for o in pf3.seg + pb3.seg + [pf3.head, pb3.head]]
    if a:
        lights(1.0, 1.25); st3.set(1, OFF3); st3.wires(1.2); ff = ease(k01(t, .05, W(3, 3))); fb = ease(k01(t, W(3, 4) - .15, cut3 - .05))
        pf3.set(F3, ff); pb3.set(B3, fb) if fb > 0 else pb3.set(B3, 0)
        k = ease(t / cut3); an = lerp(-.38, -.12, k); D = lerp(9.4, 9.0, k)
        look(s.cam, (D * math.sin(an), -D * math.cos(an), lerp(3.0, 4.0, k)), (0, 0, lerp(2.9, 3.3, k)))
    else:
        lights(1.0, 1.25); mc3.dark(); q = t - cut3; tl = W(3, 12) - cut3; pr = ss(k01(q, tl - .3, tl - .1))
        mc3.press('A', pr); mc3.lamp('X', 30 * ss(k01(q, tl - .1, tl + .05)))
        k = ease(q / (d - cut3)); look(s.cam, lv(V(-.3, -1.9, 4.9), V(-.6, -1.2, 4.0), k), lv(V(-.55, .32, 1.05), V(-.8, .25, 1.05), k))
s.update = u3

# ================================================================ 4: every key press steps the rotor → same letter, new result ; then the number of settings
s = Shot('s4'); shots.append(s)
with s:
    mc4 = Machine(None, 'mc4', cables=False); st4 = Stack(None, 'st4'); camera(s, 30, 4.5)
cut4 = loc_cut('cut4', 4); PR4 = [(W(4, 1), 'G'), (W(4, 5), 'C'), (W(4, 9), 'W')]
s.labels = [dict(word=3, text='ROTOR STEPS', p=lambda: wpos(mc4.wheels[2], (0, 0, .33)), dx=110, dy=-210, until=cut4),
            dict(word=1, text='A BECOMES G', p=lambda: V(*mc4.lamps['G']), dx=-110, dy=220, until=PR4[1][0] - .1),
            dict(word=5, text='A BECOMES C', p=lambda: V(*mc4.lamps['C']), dx=-60, dy=220, until=PR4[2][0] - .1),
            dict(word=9, text='A BECOMES W', p=lambda: V(*mc4.lamps['W']), dx=-110, dy=220, until=cut4)]
def u4(t, d, s=s):
    a = t < cut4; vis(mc4.g, a); vis(st4.g, not a)
    if a:
        lights(1.0, 1.25); mc4.dark(); pr = 0; step = 0.0
        for k, (t0, l) in enumerate(PR4):
            nx = PR4[k + 1][0] if k < 2 else cut4 + .2; p = press_curve(t, t0); pr = max(pr, p); mc4.lamp(l, 26 * ss(k01(t, t0, t0 + .06)) * (1 - ss(k01(t, nx - .15, nx - .05)))); step += ease(k01(t, t0 - .08, t0 + .06))
        mc4.press('A', pr); mc4.wheels[2].rotation_euler.x = -step * math.tau / 24; mc4.window(2, 'ABCD'[int(step + .5)])
        k = ease(t / cut4); look(s.cam, lv(V(.9, -1.5, 4.9), V(.6, -1.1, 4.5), k), lv(V(.2, .6, 1.05), V(.15, .62, 1.1), k))
    else:
        lights(1.0, 1.25); q = t - cut4; st4.set(1, [0, 0, 0], [q * 3.2, -q * 1.7, q * .8]); st4.wires(6 + 3 * math.sin(q * 4) ** 2)
        k = ease(q / (d - cut4)); an = lerp(-.7, .2, k); D = lerp(8.8, 10.6, k)
        look(s.cam, (D * math.sin(an), -D * math.cos(an), lerp(1.6, 5.4, k)), (0, 0, lerp(3.6, 3.0, k)))
s.update = u4

# ================================================================ 5: the flaw — a letter never comes back as itself ; then hero shot
s = Shot('s5'); shots.append(s)
with s:
    st5 = Stack(None, 'st5'); pf5 = Path(None, AMBER, 30, .03, 'pf5'); pb5 = Path(None, MAG, 30, .03, 'pb5')
    rA = torus(.11, .018, (0, 0, -60), glow(AMBER, 20, 'rA'), None, seg=40); rO = torus(.11, .018, (0, 0, -60), glow(MAG, 20, 'rO'), None, seg=40)
    mc5 = Machine(None, 'mc5'); camera(s, 30, 4.5)
cut5 = loc_cut('cut5', 5); OFF5 = st5.find_off(0, 2); st5.set(1, OFF5); F5, B5, O5 = st5.trace(0)
s.labels = [dict(word=2, text='IN: A', p=lambda: F5[1], dx=-190, dy=120, until=cut5), dict(word=5, text='OUT: NEVER A', p=lambda: B5[-2], dx=170, dy=190, until=cut5)]
GIB5 = [(cut5 + .3 + .28 * i, c) for i, c in enumerate("QHXMZRBK")]
def u5(t, d, s=s):
    a = t < cut5; vis(st5.g, a); vis(mc5.g, not a)
    for o in pf5.seg + pb5.seg + [pf5.head, pb5.head, rA, rO]: o.hide_render = not a
    if a:
        lights(1.0, 1.25); st5.set(1, OFF5); st5.wires(1.0); pf5.set(F5, ease(k01(t, .1, W(5, 4)))); pb5.set(B5, ease(k01(t, W(5, 4), W(5, 6) + .1)))
        rA.location = F5[1] + V(0, 0, .03); rO.location = B5[-2] + V(0, 0, .03) if t > W(5, 6) else V(0, 0, -60)
        k = ease(t / cut5); an = lerp(-.15, .1, k); D = lerp(9.6, 8.8, k)
        look(s.cam, (D * math.sin(an), -D * math.cos(an), lerp(5.6, 4.6, k)), (0, 0, lerp(2.6, 2.4, k)))
    else:
        lights(1.0, 1.25); mc5.dark(); q = t - cut5
        for ch in mc5.keys: mc5.press(ch, 0)
        for t0, c in GIB5: mc5.lamp(c, 26 * press_curve(t, t0)); kc = "QWERTZUIOASD"[int(t0 * 7) % 12]; mc5.press(kc, max(-mc5.keys[kc].location.z / .075, press_curve(t, t0 - .02)))
        k = ease(q / (d - cut5)); an = lerp(-.45, -.15, k); D = lerp(7.6, 9.4, k)
        look(s.cam, (D * math.sin(an), -D * math.cos(an), lerp(3.2, 5.2, k)), (0, 0, .9))
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
render(shots, T, out_dir=os.environ.get('OUT', 'frames'), anchors_dir=os.environ.get('ANC', 'anchors'))
