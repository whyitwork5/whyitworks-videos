# Stuxnet — Blender/Cycles scene (template for future videos).
# Run:  python3 scene.py <from> <to>     (frames at 15 fps; resumable)
import sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from wiw import *
import wiw

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'timing.json')))
CUTS = json.load(open(os.path.join(HERE, 'cuts.json')))
def W(i, w): return wt(T, i, w)
def h(i): return (hash((i * 7919) % 1000003) % 1000) / 1000.0
def hs(i): x = math.sin(i * 127.1 + 31.7) * 43758.5453; return x - math.floor(x)

env = setup(fps=15, res=(540, 960), samples=int(os.environ.get('SAMPLES', 6)))

# ---------------------------------------------------------------- shared materials
M = dict(
    body=metal((0.62, 0.65, 0.70), 0.22, 'cf_body'),
    dark=paint((0.03, 0.033, 0.04), 0.35, 0.4, 0.7, 'dark'),
    base=paint((0.06, 0.065, 0.075), 0.45, 0.5, 0.5, 'base'),
    steel=metal((0.75, 0.77, 0.8), 0.18, 'steel'),
    rotor=metal((0.85, 0.86, 0.9), 0.12, 'rotor'),
    glassC=glass((0.75, 0.88, 1.0), 0.06, name='casing_glass'),
    wall=glass((0.6, 0.7, 0.9), 0.35, name='frosted'),
    cable=paint((0.02, 0.02, 0.025), 0.5, 0.0, 0.2, 'cable'),
)

def screen_img(name, mode):
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(HERE, name)
    if os.path.exists(p): return p
    im = Image.new('RGB', (1024, 640), (4, 12, 22)); d = ImageDraw.Draw(im)
    for x in range(0, 1024, 48): d.line([(x, 0), (x, 640)], fill=(14, 34, 56), width=2)
    F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    if mode == 'normal':
        d.ellipse((90, 120, 330, 360), fill=(60, 230, 130))
        d.line([(150, 245), (200, 300), (280, 190)], fill=(4, 12, 22), width=30, joint='curve')
        f = ImageFont.truetype(F, 118); d.text((380, 120), 'ALL', font=f, fill=(255, 255, 255)); d.text((380, 240), 'NORMAL', font=f, fill=(255, 255, 255))
        pts = [(40 + x, 520 + 10 * math.sin(x * 0.04)) for x in range(0, 950, 6)]; d.line(pts, fill=(60, 230, 130), width=8)
    else:
        f = ImageFont.truetype(F, 46)
        for i in range(10):
            s = ''.join('1' if hs(i * 31 + j) > 0.5 else '0' for j in range(26))
            d.text((40, 30 + i * 60), s, font=f, fill=(242, 169, 59) if i % 3 == 1 else (63, 169, 255))
    im.save(p); return p

def screen_mat(path, strength=2.5):
    m = bpy.data.materials.new('screen'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path)
    b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = 0.15
    nt.links.new(tex.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength
    return m

# ---------------------------------------------------------------- props
class CF:
    """Gas centrifuge (generic): motor base, tall casing, cap with bolts, glowing bands, spinning light dashes, inner rotor."""
    def __init__(self, loc, parent=None, glass_casing=False):
        self.g = group(loc, parent, 'cf')
        g = self.g
        box((0.78, 0.78, 0.34), (0, 0, 0.17), M['base'], 0.05, g)
        box((0.62, 0.62, 0.08), (0, 0, 0.38), M['dark'], 0.02, g)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(0.035, 0.05, (sx * 0.3, sy * 0.3, 0.36), M['steel'], 0.005, g, verts=12)
        self.glowM = glow(CYAN, 18, 'cf_glow')
        self.cas = group((0, 0, 0), g, 'casing')
        self.body = cyl(0.3, 2.3, (0, 0, 1.58), M['body'], 0.01, self.cas, verts=64, cap=False)
        self.glassb = cyl(0.3, 2.3, (0, 0, 1.58), M['glassC'], 0.0, self.cas, verts=64, cap=False); self.glassb.hide_render = True
        for z in (0.5, 2.68): cyl(0.33, 0.07, (0, 0, z), M['steel'], 0.01, self.cas, verts=48)
        torus(0.318, 0.018, (0, 0, 1.0), self.glowM, self.cas); torus(0.318, 0.018, (0, 0, 2.25), self.glowM, self.cas)
        self.spin = group((0, 0, 1.62), self.cas, 'spin')
        for k in range(6):
            a = k / 6 * math.tau; box((0.03, 0.03, 0.85), (0.31 * math.cos(a), 0.31 * math.sin(a), 0), self.glowM, 0, self.spin)
        self.capg = group((0, 0, 0), g, 'cap')
        cyl(0.34, 0.14, (0, 0, 2.8), M['dark'], 0.03, self.capg, verts=48)
        for k in range(8):
            a = k / 8 * math.tau; cyl(0.022, 0.04, (0.27 * math.cos(a), 0.27 * math.sin(a), 2.885), M['steel'], 0.004, self.capg, verts=10)
        box((0.16, 0.16, 0.14), (0, 0, 2.94), M['base'], 0.02, self.capg)
        tube((0, 0, 3.0), (0, 0, 3.2), 0.05, M['steel'], self.capg)
        self.rotor = group((0, 0, 1.58), g, 'rotor')
        cyl(0.19, 2.15, (0, 0, 0), M['rotor'], 0.01, self.rotor, verts=48)
        for k in range(4):
            a = k / 4 * math.tau; box((0.025, 0.025, 2.0), (0.195 * math.cos(a), 0.195 * math.sin(a), 0), self.glowM, 0, self.rotor)
        self.rotor.hide_render = True
        self._kids_rotor = [c for c in self.rotor.children]
        self.see_through(False)
    def hide(self, on):
        for o in [self.g] + list(self.g.children_recursive): o.hide_render = on
        if not on: self.see_through(self._st)
    def see_through(self, on):
        self._st = on
        self.body.hide_render = on; self.glassb.hide_render = not on
        for c in self._kids_rotor: c.hide_render = not on
    def set(self, ang, col=None, strength=None):
        self.spin.rotation_euler = (0, 0, ang); self.rotor.rotation_euler = (0, 0, ang)
        if col is not None or strength is not None: set_glow(self.glowM, col, strength)

def hall(parent, rows=9, xs=(-2.5, -1.2, 1.2, 2.5), y0=0.0, dy=1.7):
    cfs = []
    for r in range(rows):
        for ci, x in enumerate(xs):
            c = CF((x, y0 - r * dy, 0), parent); c.idx = len(cfs); c.r = r; cfs.append(c)
    for x in xs:
        tube((x, y0 + 0.5, 3.2), (x, y0 - (rows - 1) * dy - 0.5, 3.2), 0.06, M['steel'], parent)
    # overhead cross pipes
    for r in range(0, rows, 3): tube((xs[0], y0 - r * dy, 3.2), (xs[-1], y0 - r * dy, 3.2), 0.045, M['steel'], parent)
    return cfs

class PC:
    def __init__(self, loc, rotz, parent, mode='normal'):
        self.g = group(loc, parent, 'pc'); self.g.rotation_euler = (0, 0, rotz); g = self.g
        box((1.8, 0.9, 0.07), (0, 0, 0.86), M['dark'], 0.02, g)
        for sx in (-0.82, 0.82):
            for sy in (-0.38, 0.38): box((0.06, 0.06, 0.84), (sx, sy, 0.42), M['steel'], 0.01, g)
        box((1.34, 0.07, 0.86), (0, -0.1, 1.55), M['dark'], 0.03, g)
        self.scrM = screen_mat(screen_img('scr_' + mode + '.png', mode))
        plane((1.22, 0.76), (0, -0.14, 1.55), self.scrM, g, rot=(math.pi / 2, 0, 0))
        box((0.1, 0.1, 0.3), (0, -0.12, 1.02), M['steel'], 0.01, g)
        box((0.36, 0.7, 0.82), (1.18, 0, 0.41), M['base'], 0.03, g)
        self.slotM = glow(CYAN, 12, 'slot'); self.slot = box((0.02, 0.18, 0.05), (1.18, -0.352, 0.62), self.slotM, 0, g)
        self.slot.rotation_euler = (0, 0, math.pi / 2)

class USB:
    def __init__(self, parent):
        self.g = group((0, 0, 0), parent, 'usb'); g = self.g
        box((0.24, 0.6, 0.11), (0, 0, 0), paint((0.05, 0.05, 0.06), 0.3, 0.2, 0.8, 'usbp'), 0.03, g)
        box((0.17, 0.22, 0.075), (0, -0.4, 0), M['steel'], 0.01, g)
        box((0.06, 0.06, 0.02), (0, 0.15, 0.06), glow(AMBER, 20, 'usbled'), 0, g)
        self.g.scale = (2.0, 2.0, 2.0)

class Cabinet:
    def __init__(self, loc, parent):
        self.g = group(loc, parent, 'cab'); g = self.g
        self.m = paint((0.07, 0.075, 0.09), 0.35, 0.5, 0.7, 'cabp')
        box((1.1, 0.7, 2.0), (0, 0, 1.0), self.m, 0.04, g)
        box((1.0, 0.04, 1.4), (0, 0.36, 1.2), M['dark'], 0.02, g)
        self.ledM = [glow(GREEN, 14, 'ledg'), glow(AMBER, 14, 'leda')]
        for r in range(5):
            for k in range(3): box((0.12, 0.02, 0.05), (-0.3 + k * 0.3, 0.38, 1.7 - r * 0.22), self.ledM[1 if k == 1 else 0], 0, g)
        self.panelM = glow(BLUE, 3, 'panel'); box((0.8, 0.02, 0.4), (0, 0.37, 0.55), self.panelM, 0, g)
        self.hiM = glow(AMBER, 0, 'cabhi'); self.hi = box((1.16, 0.76, 0.03), (0, 0, 2.02), self.hiM, 0, g)

def pulses(parent, n, col, r=0.07):
    m = glow(col, 30, 'pulse'); return [sphere(r, (0, 0, -5), m, parent, 12) for _ in range(n)]

def spin_angle(fn, t, dt=1 / 60):
    a = 0.0; x = 0.0
    while x < t: a += fn(x) * dt; x += dt
    return a

shots = []

# ---------------------------------------------------------------- 0: hook — corridor
s = Shot('s0'); shots.append(s)
with s:
    root = group(name='root0'); cfs0 = hall(root)
    camera(s, 28, 2.8)
s.labels = [dict(word=7, text='CENTRIFUGES', p=lambda: wpos(cfs0[5].g, (0, 0, 2.4)), dx=-60, dy=-330),
            dict(word=10, text='SEALED PLANT', p=lambda: V(1.2, -9, 0.05), dx=40, dy=330)]
def u0(t, d, s=s):
    k = t / d; bk = W(0, 5)
    for c in cfs0:
        hit = t > bk and hs(c.idx) > 0.55
        fl = (math.sin(t * 40 + c.idx) > 0) if hit else False
        c.set(t * 6 + c.idx, (RED if fl else AMBER) if hit else CYAN, 22 if hit else 16)
        c.g.rotation_euler = (0.02 * math.cos(t * 23 + c.idx) if hit else 0, 0.025 * math.sin(t * 30 + c.idx) if hit else 0, 0)
    look(s.cam, (lerp(0.0, 0.3, ease(k)), lerp(6.5, 3.2, ease(k)), lerp(2.6, 2.1, ease(k))), (0, -9, 1.5), focus=lerp(9, 7, k))
s.update = u0

# ---------------------------------------------------------------- 1: offline — sealed room, USB rides in
s = Shot('s1'); shots.append(s)
with s:
    r1 = group(name='root1')
    for (x, y, sx, sy) in ((0, 3, 8, 0.2), (0, -3, 8, 0.2), (-4, 0, 0.2, 6), (4, 0, 0.2, 6)):
        box((sx, sy, 2.2), (x, y, 1.1), M['wall'], 0.03, r1)
        box((sx + 0.05 if sx > 1 else 0.26, sy + 0.05 if sy > 1 else 0.26, 0.08), (x, y, 2.22), M['steel'], 0.01, r1)
    pc1 = PC((-1.2, -0.6, 0), 0.0, r1, 'normal')
    c1a = CF((2.2, 1.6, 0), r1); c1b = CF((1.0, 1.6, 0), r1)
    box((0.3, 0.3, 3.6), (-8.5, 6, 1.8), M['dark'], 0.03, r1)
    for rr in (0.5, 0.9):
        torus(rr, 0.03, (-8.5, 6, 3.6), glow(CYAN, 12, 'wifi'), r1, rot=(math.pi / 2, 0, 0))
    tube((-8.5, 6, 0.06), (-5.6, 3.6, 0.06), 0.05, glow(BLUE, 8, 'net'), r1)
    xg = group((-5.0, 3.1, 0.9), r1, 'X'); xm = glow(RED, 25, 'xred')
    for sgn in (1, -1): box((1.1, 0.14, 0.14), (0, 0, 0), xm, 0, xg).rotation_euler = (0, sgn * math.pi / 4, 0)
    usb1 = USB(r1); trail1 = pulses(r1, 12, AMBER, 0.05)
    camera(s, 28, 3.5)
s.labels = [dict(word=3, text='NO INTERNET', p=lambda: xg.location.copy(), dx=120, dy=-300),
            dict(word=12, text='REMOVABLE DRIVE', p=lambda: usb1.g.location.copy(), dx=-40, dy=-330)]
def u1(t, d, s=s):
    k = t / d
    c1a.set(t * 6, CYAN); c1b.set(t * 6 + 1, CYAN)
    xs_ = eo((t - W(1, 3) + 0.25) / 0.35); xg.scale = (xs_, xs_, xs_)
    end = wpos(pc1.g, (1.18, -0.95, 0.62))
    P0, P1 = V(3.5, -9.5, 3.6), V(1.0, -4.5, 3.4)
    def pos(u):
        u = clamp(u, 0, 1); return lv(lv(P0, P1, u), lv(P1, end, u), u)
    st, en = W(1, 5), min(d - 0.3, W(1, 16) + 0.8); u = ease((t - st) / (en - st))
    usb1.g.location = pos(u) + V(0, 0, 0.06 * math.sin(t * 3) * (1 - u)); usb1.g.rotation_euler = (0, 0, lerp(0.8, 0, u))
    usb1.g.hide_render = t < st - 0.5
    for i, sp in enumerate(trail1):
        uu = u - (i + 1) * 0.025; sp.location = pos(uu) if (t > st and uu > 0 and u < 0.999) else V(0, 0, -20)
        sp.scale = [1 - i / 12] * 3
    set_glow(pc1.slotM, AMBER if u > 0.98 else CYAN, 25 if u > 0.98 else 12)
    look(s.cam, (lerp(5.5, 3.6, ease(k)), lerp(-13.5, -11.0, ease(k)), lerp(8.5, 6.8, ease(k))),
         (lerp(-1.5, -0.5, ease(k)), lerp(1.0, 0.0, k), 0.6))
s.update = u1
# NB: shot 1 is seen from the -Y side (camera at negative Y), so the room is mirrored relative to shot 0.

# ---------------------------------------------------------------- 2: target — computer → controller → motors
s = Shot('s2'); shots.append(s)
with s:
    r2 = group(name='root2')
    pc2 = PC((-3.0, -1.2, 0), 0.5, r2, 'code')
    cab = Cabinet((-0.6, 0.6, 0), r2)
    cfs2 = [CF((x, z, 0), r2) for x in (0.9, 2.1, 3.3) for z in (2.4, 0.8)]
    c_main = (V(-2.4, -1.0, 0.05), V(-0.6, 0.2, 0.05)); tube(*c_main, 0.035, M['cable'], r2)
    c_out = []
    for c in cfs2:
        a, b = V(-0.6, 0.6, 0.05), c.g.location.copy() + V(0, 0, 0.05); tube(a, b, 0.035, M['cable'], r2); c_out.append((a, b))
    p_main = pulses(r2, 4, AMBER); p_out = pulses(r2, len(cfs2) * 2, AMBER)
    scanM = glow(AMBER, 0, 'scan'); scan = torus(0.95, 0.03, (0, 0, 0.05), scanM, r2)
    camera(s, 28, 3.2)
s.labels = [dict(word=7, text='CONTROLLER', p=lambda: wpos(cab.g, (0, 0, 2.05)), dx=-80, dy=-320),
            dict(word=12, text='MOTOR SPEED', p=lambda: wpos(cfs2[3].g, (0, -0.4, 0.36)), dx=-20, dy=330)]
def u2(t, d, s=s):
    k = t / d
    for i, sp in enumerate(p_main):
        u = (t - 0.2) * 0.8 - i * 0.25
        sp.location = lv(*c_main, clamp(u, 0, 1)) + V(0, 0, 0.08) if (0 < u < 1 and t < W(2, 9)) else V(0, 0, -20)
    hs_, lk = W(2, 2), W(2, 7)
    sa = clamp((t - hs_) / 0.3, 0, 1) * (1 if t < lk + 0.8 else clamp(1 - (t - lk - 0.8) / 0.4, 0, 1))
    def path(u): return V(lerp(-2.0, 3.0, 0.5 + 0.5 * math.sin(u * 2.2)), lerp(-1.0, 1.6, 0.5 + 0.5 * math.cos(u * 1.7)), 0.05)
    sp_ = path(t - hs_) if t < lk else lv(path(lk - hs_), V(-0.6, 0.6, 0.05), eo((t - lk) / 0.4))
    scan.location = sp_; set_glow(scanM, AMBER, 30 * sa); sc_ = 1 if t < lk else lerp(1, 1.15, eo((t - lk) / 0.4)); scan.scale = (sc_, sc_, sc_)
    hi = clamp((t - lk) / 0.3, 0, 1); set_glow(cab.hiM, AMBER, 25 * hi); set_glow(cab.panelM, AMBER if hi > 0.5 else BLUE, 3 + 6 * hi)
    for i, sp in enumerate(p_out):
        a, b = c_out[i % len(c_out)]; u = (t - W(2, 10)) * 0.9 - (i // len(c_out)) * 0.5
        sp.location = lv(a, b, clamp(u, 0, 1)) + V(0, 0, 0.08) if (t > W(2, 10) and 0 < u < 1) else V(0, 0, -20)
    m = clamp((t - W(2, 11)) / 0.4, 0, 1)
    for i, c in enumerate(cfs2): c.set(t * 6 + i, mix_col(CYAN, AMBER, m * 0.6), 16)
    look(s.cam, (lerp(4.5, 3.6, ease(k)), lerp(-10.5, -9.0, ease(k)), lerp(7.8, 6.6, ease(k))), (lerp(0.0, 0.4, k), 0.6, 0.9))
s.update = u2

# ---------------------------------------------------------------- 3: speed — exploded centrifuge, overspeed, stall
s = Shot('s3'); shots.append(s)
with s:
    r3 = group(name='root3'); cf3 = CF((0, 0, 0), r3); gh = [CF((x, 2.2, 0), r3) for x in (-1.6, 1.6)]
    camera(s, 32, 2.2)
cut3 = CUTS['cut3'] - T['scenes'][3]['start']
def hz3(t):
    if t < cut3: return 1064 + 2 * math.sin(t * 3)
    up = ease((t - cut3 + 0.1) / (W(3, 11) - cut3 + 0.2)); dn = ease((t - W(3, 14) + 0.1) / 0.9)
    return lerp(lerp(1064, 1410, up), 2, dn)
s.labels = [dict(word=0, text='ROTOR', p=lambda: wpos(cf3.rotor, (0.2, 0, 0.5)), dx=-140, dy=-60, until=cut3),
            dict(word=3, text='MOTOR', p=lambda: wpos(cf3.g, (0.39, -0.39, 0.2)), dx=110, dy=200, until=cut3),
            dict(word=11, text='OVERSPEED', p=lambda: wpos(cf3.g, (0.3, 0, 1.6)), dx=-120, dy=330, **{'from': cut3}, until=W(3, 16)),
            dict(word=16, text='NEAR STOP', p=lambda: wpos(cf3.g, (0.3, 0, 1.6)), dx=-120, dy=330, **{'from': cut3})]
def u3(t, d, s=s):
    f = hz3(t); ang = spin_angle(lambda x: hz3(x) / 1064 * 7, t)
    hot = clamp((f - 1064) / 346, 0, 1); cold = clamp((1410 - f) / 1408, 0, 1) if t > W(3, 14) else 0
    col = mix_col(CYAN, AMBER, hot)
    if hot > 0.7: col = mix_col(col, RED, (hot - 0.7) / 0.3)
    if cold > 0: col = mix_col(AMBER, (0.3, 0.12, 0.04), cold)
    st = 16 + 14 * hot - 10 * cold
    cf3.set(ang, col, st)
    for i, g in enumerate(gh): g.set(ang + i, col, st)
    if t < cut3:
        e = eo((t - 0.3) / 0.9); cf3.see_through(e > 0.3)
        cf3.capg.location = (0, 0, eo((t - 0.3) / 0.7) * 1.0); cf3.cas.location = (0, 0, eo((t - 0.5) / 0.7) * 0.35)
        cf3.g.rotation_euler = (0, 0, 0); kk = ease(t / cut3)
        look(s.cam, (lerp(3.8, 3.2, kk), lerp(-6.5, -5.6, kk), lerp(3.4, 3.0, kk)), (0, 0, 1.9))
    else:
        kk = ease((t - cut3) / (d - cut3)); cf3.see_through(True); cf3.capg.location = (0, 0, 0); cf3.cas.location = (0, 0, 0)
        wob = 0.035 * hot + 0.03 * cold * max(0, 1 - cold * 1.3)
        cf3.g.rotation_euler = (wob * math.cos(t * (17 + 15 * hot)), wob * math.sin(t * (20 + 20 * hot)), 0)
        look(s.cam, (lerp(-2.6, -2.2, kk), lerp(-5.0, -4.2, kk), lerp(2.2, 2.6, kk)), (0, 0, 1.7))
s.update = u3

# ---------------------------------------------------------------- 4: disguise — calm screen vs failing machines, then replacements
s = Shot('s4'); shots.append(s)
with s:
    r4a = group(name='root4a')
    pc4 = PC((-0.6, -2.2, 0), 0.15, r4a, 'normal')
    c4a = CF((0.9, 0.8, 0), r4a); c4b = CF((-1.0, 1.4, 0), r4a)
    r4b = group(name='root4b'); cfs4 = hall(r4b, 8, (-3.0, -1.5, 0, 1.5, 3.0), -5, -1.6)
    camera(s, 28, 3.0)
cut4 = CUTS['cut5'] - T['scenes'][4]['start']
s.labels = [dict(word=3, text='SCREEN: NORMAL', p=lambda: wpos(pc4.g, (-0.4, 0, 1.95)), dx=-60, dy=-300, until=cut4),
            dict(word=6, text='REALITY: DAMAGE', p=lambda: wpos(c4a.g, (0.2, 0, 2.3)), dx=40, dy=330, until=cut4),
            dict(word=9, text='≈1,000 REPLACED', p=lambda: V(0, 3, 3.2), dx=0, dy=-330, **{'from': cut4})]
def u4(t, d, s=s):
    after = t >= cut4
    for o in r4a.children_recursive: o.hide_render = after
    for o in r4b.children_recursive: o.hide_render = not after
    if after:
        for c in cfs4: c.see_through(False)
    if not after:
        k = t / cut4
        for i, c in enumerate((c4a, c4b)):
            c.set(t * 10 + i, RED if math.sin(t * 25 + i) > 0 else AMBER, 24)
            c.g.rotation_euler = (0.03 * math.cos(t * 23 + i), 0.04 * math.sin(t * 28 + i), 0)
        c4a.see_through(False); c4b.see_through(False)
        look(s.cam, (lerp(-2.2, -1.6, ease(k)), lerp(-8.6, -7.4, ease(k)), lerp(2.9, 2.6, ease(k))), (0.0, -0.2, 1.6), focus=5.8)
    else:
        kk = (t - cut4) / (d - cut4)
        for i, c in enumerate(cfs4):
            sel = hs(i + 7) > 0.45; st = W(4, 9) - 0.2 + hs(i) * 0.9; u = ease((t - st) / 0.9) if sel else 0
            c.g.location.z = u * 3.5; c.set(t * 6 + i, RED if (sel and u > 0) else CYAN, 16)
            c.hide(u > 0.98)
        look(s.cam, (lerp(6.0, 5.0, ease(kk)), lerp(-10.0, -8.8, ease(kk)), lerp(12.5, 11.5, ease(kk))), (0, 1.0, 0.5))
s.update = u4

# ---------------------------------------------------------------- 5: recap, then hero corridor
s = Shot('s5'); shots.append(s)
with s:
    r5a = group(name='root5a')
    pc5 = PC((-2.6, -1.6, 0), 0.6, r5a, 'normal'); usb5 = USB(r5a); usb5.g.location = (-1.45, -2.55, 0.75)
    cab5 = Cabinet((0.2, 0.2, 0), r5a)
    cfs5 = [CF((x, y, 0), r5a) for (x, y) in ((1.8, 0.6), (3.0, 0.6), (1.8, 2.0), (3.0, 2.0))]
    r5b = group(name='root5b'); hall5 = hall(r5b)
    camera(s, 26, 2.8)
cut6 = CUTS['cut6'] - T['scenes'][5]['start']
s.labels = [dict(word=0, text='HIDDEN ENTRY', p=lambda: usb5.g.location.copy(), dx=-20, dy=330, until=cut6),
            dict(word=2, text='ONE TARGET', p=lambda: wpos(cab5.g, (0, 0, 2.05)), dx=-40, dy=-330, until=cut6),
            dict(word=5, text='CALM DISGUISE', p=lambda: wpos(pc5.g, (0, 0, 1.95)), dx=40, dy=-480, until=cut6)]
def u5(t, d, s=s):
    after = t >= cut6
    for o in r5a.children_recursive: o.hide_render = after
    for o in r5b.children_recursive: o.hide_render = not after
    if not after:
        for c in cfs5 + hall5: c.see_through(False)
        set_glow(cab5.hiM, AMBER, 20 * clamp((t - W(5, 2)) / 0.3, 0, 1))
        for i, c in enumerate(cfs5): c.set(t * 6 + i, CYAN, 16)
        k = ease(t / cut6); look(s.cam, (lerp(3.5, 2.6, k), lerp(-11.5, -10.5, k), lerp(7.5, 6.8, k)), (0, 0, 0.9))
    else:
        for c in hall5: c.see_through(False)
        for i, c in enumerate(hall5): c.set(t * 6 + i, CYAN, 16)
        kk = ease((t - cut6) / (d - cut6)); look(s.cam, (lerp(0.4, 0.2, kk), lerp(5.5, 4.5, kk), lerp(0.9, 1.3, kk)), (0, -8, 2.0), focus=6)
s.update = u5

export_labels(shots, os.path.join(HERE, 'labels.json'))
if os.environ.get('BUILD_ONLY'): sys.exit(0)
render(shots, T, out_dir=os.path.join(HERE, 'frames'), anchors_dir=os.path.join(HERE, 'anchors'))
