#!/usr/bin/env python3
"""
GOA Card Scanner Stand — parametric STL generator (no CAD libraries needed).

Run:  python3 make_stand.py        -> writes STL files to ./stl/

Coordinates (mm): X = left/right, Y = front(0) -> back, Z = up.
The card slides DOWN the ramp from the back, through a slot in the hood,
and comes to rest on the felt-lined stage against a soft front bumper.
The phone lies face-up on the top deck, camera looking down through the window.
"""
import math, os, struct
import numpy as np

# ---------------- parameters ----------------
W, D = 170.0, 140.0          # outer footprint of base / hood / deck
T_BASE = 4.0                 # base plate thickness (stage surface = Z 4)
HOOD_H = 170.0               # hood wall height  (lens ~175 mm above card)
RISER_H = 30.0               # optional riser ring (+30 mm each)
WALL = 3.0                   # hood / riser wall thickness
POST = 6.0                   # corner locating posts (size)
POST_H = 4.0                 # corner post height
CLR = 0.2                    # fit clearance

CH_W = 70.0                  # card channel inner width (raw + sleeved cards)
RAMP_ANGLE = 22.0            # ramp slope, degrees
RAMP_DROP = 60.0             # vertical drop of the ramp (hopper floor ~66 mm above the table)
LANDING = 15.0               # flat landing at the top where the hopper's tongue sits
HOPPER_L = 93.0              # hopper pocket length (sleeved card 91 mm + clearance)
HOPPER_WALL_H = 25.0         # hopper wall height (50 sleeved cards ~ 20 mm)
RAMP_R = 50.0                # radius of the curved run-out into the stage
TONGUE_T = 1.2               # ramp tongue thickness lying on the base

WIN_X, WIN_Y0, WIN_Y1 = 55.0, 25.0, 95.0   # deck camera window (half-width, y range)
MOUTH_W, MOUTH_H = 100.0, 25.0             # front opening to take cards out
SLOT_H = 14.0                              # back slot height for the ramp

LIGHT_IN = 56.0              # inner edge of LED housing (|x|) - keeps glare off the card
LIGHT_OUT = 81.7             # outer edge (snug inside hood, locates it)
LIGHT_TOP = 50.0             # housing roof top (Z, global)
LIGHT_Y0, LIGHT_Y1 = 16.0, 124.0

# ---------------- mesh helpers ----------------
class Mesh:
    def __init__(self): self.tris = []
    def add(self, tris): self.tris.extend(tris)
    def merge(self, other, offset=(0, 0, 0)):
        o = np.array(offset)
        self.tris.extend([[np.array(v) + o for v in t] for t in other.tris])
    def save(self, path, name):
        with open(path, 'wb') as f:
            f.write(name.encode()[:80].ljust(80, b'\0'))
            f.write(struct.pack('<I', len(self.tris)))
            for t in self.tris:
                a, b, c = (np.array(v, float) for v in t)
                n = np.cross(b - a, c - a); l = np.linalg.norm(n)
                n = n / l if l else n
                f.write(struct.pack('<12fH', *n, *a, *b, *c, 0))
    def bounds(self):
        p = np.array([v for t in self.tris for v in t]); return p.min(0), p.max(0)

def box(m, x0, x1, y0, y1, z0, z1):
    if x1 <= x0 or y1 <= y0 or z1 <= z0: return
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    q = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    for a,b,c,d in q:
        m.add([[v[a],v[b],v[c]],[v[a],v[c],v[d]]])

def _area(p): return 0.5*sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))

def triangulate(poly):
    """Ear clipping; poly is CCW list of (u,v). Returns index triangles."""
    idx = list(range(len(poly))); out = []
    def inside(p, a, b, c):
        def s(p1,p2,p3): return (p1[0]-p3[0])*(p2[1]-p3[1])-(p2[0]-p3[0])*(p1[1]-p3[1])
        d1,d2,d3 = s(p,a,b),s(p,b,c),s(p,c,a)
        return not ((d1<0 or d2<0 or d3<0) and (d1>0 or d2>0 or d3>0))
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0,i1,i2 = idx[k-1], idx[k], idx[(k+1)%len(idx)]
            a,b,c = poly[i0],poly[i1],poly[i2]
            if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) <= 1e-9: continue
            if any(inside(poly[j],a,b,c) for j in idx if j not in (i0,i1,i2)): continue
            out.append((i0,i1,i2)); idx.pop(k); break
    out.append(tuple(idx)); return out

def extrude(m, poly, a0, a1, plane):
    """Extrude 2D polygon. plane='yz': poly is (y,z), extruded along x in [a0,a1].
       plane='xz': poly is (x,z), extruded along y in [a0,a1]."""
    poly = list(poly)
    if _area(poly) < 0: poly = poly[::-1]
    def P(u, v, a):
        return (a, u, v) if plane == 'yz' else (u, a, v)
    # orientation: for 'yz', (y,z) CCW looking from +x  => normal +x ; for 'xz', (x,z) CCW looking from -y => normal -y
    tri = triangulate(poly)
    hi_is_plus = plane == 'yz'
    for (i,j,k) in tri:
        A,B,C = poly[i],poly[j],poly[k]
        if hi_is_plus:
            m.add([[P(*A,a1),P(*B,a1),P(*C,a1)]]); m.add([[P(*A,a0),P(*C,a0),P(*B,a0)]])
        else:
            m.add([[P(*A,a0),P(*B,a0),P(*C,a0)]]); m.add([[P(*A,a1),P(*C,a1),P(*B,a1)]])
    n = len(poly)
    for i in range(n):
        A, B = poly[i], poly[(i+1)%n]
        if hi_is_plus:
            m.add([[P(*A,a0),P(*B,a0),P(*B,a1)],[P(*A,a0),P(*B,a1),P(*A,a1)]])
        else:
            m.add([[P(*A,a1),P(*B,a1),P(*B,a0)],[P(*A,a1),P(*B,a0),P(*A,a0)]])

def mirror_x(fn):
    """Call fn(sign) for right (+1) and left (-1) side."""
    fn(1); fn(-1)

def bx(m, sign, x0, x1, *rest):
    """box on one side; x given as positive distances, mirrored when sign<0."""
    a, b = sorted((sign*x0, sign*x1)); box(m, a, b, *rest)

H = W / 2

# ---------------- BASE ----------------
def make_base():
    m = Mesh()
    box(m, -H, H, 0, D, 0, T_BASE)                          # plate
    z0 = T_BASE
    # card side guides (3 mm tall, gap in the middle for fingers)
    def guides(s):
        g0 = CH_W/2
        bx(m, s, g0, g0+3, 16, 45, z0, z0+3)
        bx(m, s, g0, g0+3, 80, 124, z0, z0+3)
    mirror_x(guides)
    # soft-stop bumper (stick 3 mm felt/foam on its back face)
    box(m, -CH_W/2-3, CH_W/2+3, 8, 12, z0, z0+8)
    # hood locating ridges (front + back, back ones avoid the ramp tongue)
    box(m, -45, 45, WALL+0.3, WALL+2.3, z0, z0+3)
    mirror_x(lambda s: bx(m, s, 40, 60, D-WALL-2.3, D-WALL-0.3, z0, z0+3))
    # ramp tongue pegs (flush with the tongue top)
    mirror_x(lambda s: bx(m, s, 18, 24, 128, 134, z0, z0+TONGUE_T))
    # LED housings: LED strip on inside of outer wall, diffuser panel in channels,
    # roof stops light going up (the zone that would reflect into the lens).
    def housing(s):
        y0, y1 = LIGHT_Y0, LIGHT_Y1
        bx(m, s, 77, LIGHT_OUT, y0, y1, z0, LIGHT_TOP)               # outer wall (LED mounts here)
        bx(m, s, LIGHT_IN, LIGHT_OUT, y0, y1, LIGHT_TOP-3, LIGHT_TOP)  # roof
        for zlo, zhi in ((z0, z0+8), (LIGHT_TOP-9, LIGHT_TOP-3)):     # diffuser channels
            bx(m, s, LIGHT_IN, LIGHT_IN+1, y0, y1, zlo, zhi)
            bx(m, s, LIGHT_IN+3, LIGHT_IN+4, y0, y1, zlo, zhi)
    mirror_x(housing)
    return m

# ---------------- HOOD ----------------
def add_posts(m, ztop):
    for sx in (1, -1):
        for y0 in (0, D-POST):
            bx(m, sx, H-POST, H, y0, y0+POST, ztop, ztop+POST_H)

def make_hood(h=None):
    m = Mesh(); h = h or HOOD_H
    # side walls
    mirror_x(lambda s: bx(m, s, H-WALL, H, 0, D, 0, h))
    # front wall with mouth
    mw = MOUTH_W/2
    mirror_x(lambda s: bx(m, s, mw, H-WALL, 0, WALL, 0, h))
    box(m, -mw, mw, 0, WALL, MOUTH_H, h)
    # back wall with ramp slot + LED cable notches
    y0, y1 = D-WALL, D
    sl = CH_W/2 + 2
    def back(s):
        bx(m, s, sl, 62, y0, y1, 0, h)
        bx(m, s, 62, 78, y0, y1, 8, h)            # cable notch 16 x 8
        bx(m, s, 78, H-WALL, y0, y1, 0, h)
    mirror_x(back)
    box(m, -sl, sl, y0, y1, SLOT_H, h)
    add_posts(m, h)
    return m

# ---------------- RISER (optional) ----------------
def make_riser():
    m = Mesh(); h = RISER_H; n = POST + CLR*2; nz = POST_H + 0.4
    def side(s):
        bx(m, s, H-WALL, H, n, D-n, 0, h)
        bx(m, s, H-WALL, H, 0, n, nz, h); bx(m, s, H-WALL, H, D-n, D, nz, h)
        for ya, yb in ((0, WALL), (D-WALL, D)):
            bx(m, s, 0, H-n, ya, yb, 0, h)
            bx(m, s, H-n, H-WALL, ya, yb, nz, h)
    mirror_x(side)
    add_posts(m, h)
    return m

# ---------------- TOP DECK ----------------
def make_deck():
    m = Mesh(); n = POST + CLR; t = 3.0
    xi = H - n
    # base layer with camera window and corner notches
    box(m, -xi, xi, 0, WIN_Y0, 0, t); box(m, -xi, xi, WIN_Y1, D, 0, t)
    mirror_x(lambda s: bx(m, s, WIN_X, xi, WIN_Y0, WIN_Y1, 0, t))
    mirror_x(lambda s: bx(m, s, xi, H, n, D-n, 0, t))
    # shutter channel: guide walls + 4 mm lips. Phone rests on these two rails.
    for ya, yb in ((WIN_Y0-8, WIN_Y0-4), (WIN_Y1+4, WIN_Y1+8)):
        box(m, -xi, xi, ya, yb, t, t+4)
        mirror_x(lambda s: bx(m, s, xi, H, max(ya, n), min(yb, D-n), t, t+4))
    for ya, yb in ((WIN_Y0-4, WIN_Y0), (WIN_Y1, WIN_Y1+4)):
        box(m, -xi, xi, ya, yb, t+2, t+4)
        mirror_x(lambda s: bx(m, s, xi, H, ya, yb, t+2, t+4))
    return m

def make_shutter():
    m = Mesh()
    L, Wd, th = 70.0, (WIN_Y1+4) - (WIN_Y0-4) - 0.8, 1.6
    box(m, 0, L, 0, Wd, 0, th)
    box(m, 0, 4, Wd/2-20, Wd/2+20, th, th+2)          # finger grip at the outer end
    return m

def make_diffuser():
    m = Mesh()
    box(m, 0, LIGHT_Y1-LIGHT_Y0-0.4, 0, (LIGHT_TOP-3)-T_BASE-0.4, 0, 1.6)
    return m

# ---------------- RAMP ----------------
def ramp_surface(rise=0.0, y_start=140.0):
    """Returns (y,z) points of the ramp top surface from the stage end upward."""
    ztop0 = T_BASE + TONGUE_T
    a = math.radians(RAMP_ANGLE)
    pts = [(y_start, ztop0 + rise), (150.0, ztop0 + rise)]
    for i in range(1, 13):
        ph = a * i / 12
        pts.append((150 + RAMP_R*math.sin(ph), ztop0 + RAMP_R*(1-math.cos(ph)) + rise))
    y_c, z_c = pts[-1]
    z_end = ztop0 + RAMP_DROP
    y_end = y_c + (z_end - z_c)/math.tan(a)
    pts.append((y_end, z_end + rise))
    pts.append((y_end + LANDING, z_end + rise))
    return pts

def make_ramp():
    m = Mesh()
    surf = ramp_surface()
    y_back = surf[-1][0]
    floor = [(140, 0), (y_back, 0)] + [(y_back, surf[-1][1])] + surf[::-1][1:]
    extrude(m, floor, -CH_W/2, CH_W/2, 'yz')
    walls = ramp_surface(rise=10, y_start=141)
    wpoly = [(141, 0), (y_back, 0), (y_back, walls[-1][1])] + walls[::-1][1:]
    mirror_x(lambda s: (lambda a, b: extrude(m, wpoly, a, b, 'yz'))(*sorted((s*(CH_W/2-0.2), s*(CH_W/2+4)))))
    # pegs on the top landing that locate the hopper's tongue
    zl = surf[-1][1]; yl = surf[-2][0]
    mirror_x(lambda s: bx(m, s, 18, 24, yl+4, yl+10, zl, zl+TONGUE_T))
    # tongue (lies on the base, with slots for the base pegs)
    z0, z1 = T_BASE, T_BASE + TONGUE_T
    c = CH_W/2
    box(m, -17.6, 17.6, 125, 140, z0, z1)
    mirror_x(lambda s: bx(m, s, 24.4, c, 125, 140, z0, z1))
    mirror_x(lambda s: bx(m, s, 17.6, 24.4, 125, 127.6, z0, z1))
    mirror_x(lambda s: bx(m, s, 17.6, 24.4, 134.4, 140, z0, z1))
    return m

def make_hopper():
    """Holds a stack of up to 50 cards at the top of the ramp.
    Push the TOP card forward over the 2 mm lip and it slides down into the scanner."""
    m = Mesh()
    surf = ramp_surface()
    yl0, zt = surf[-2][0], surf[-1][1]          # landing start, landing surface height
    yl1 = yl0 + LANDING
    zf = zt + TONGUE_T                           # hopper floor = tongue top
    c, w = CH_W/2, CH_W/2 + 4
    # tongue lying on the ramp landing, slotted around the two pegs
    y0 = yl0 + 1
    box(m, -17.6, 17.6, y0, yl1, zt, zf)
    mirror_x(lambda s: bx(m, s, 24.4, c-0.4, y0, yl1, zt, zf))   # fits between the ramp walls
    mirror_x(lambda s: bx(m, s, 17.6, 24.4, y0, yl0+3.6, zt, zf))
    mirror_x(lambda s: bx(m, s, 17.6, 24.4, yl0+10.4, yl1, zt, zf))
    yp0 = yl1 + 2.5; yp1 = yp0 + HOPPER_L; yb = yp1 + 3
    top = zf + HOPPER_WALL_H
    box(m, -c, c, yl1, yb, zf-3, zf)            # floor slab
    box(m, -c, c, yl1, yp0, zf, zf+2)           # 2 mm front lip: stack can't creep forward
    box(m, -w, w, yp1, yb, 0, top)              # back wall (to the table)
    box(m, -c, c, yl1, yl1+3, 0, 10)            # front foot brace
    mid = (yp0 + yp1)/2
    def side(s):
        bx(m, s, c-0.2, w, yl1, yb, 0, zf+8)                 # leg + low wall
        bx(m, s, c-0.2, w, yl1, mid-15, zf+8, top)           # full-height wall, with a
        bx(m, s, c-0.2, w, mid+15, yb, zf+8, top)            # finger gap to grab the stack
    mirror_x(side)
    return m

# ---------------- build ----------------
PARTS = {
    '1_base':      (make_base,     'Print flat. White PLA/PETG.'),
    '2_hood_170mm':(make_hood,     'Print upright, no supports. Dark/matte colour preferred. Lens ~177 mm above card.'),
    '2_hood_130mm':(lambda: make_hood(130.0), 'Alternative shorter hood for phones that focus close (bigger card in frame). Lens ~137 mm.'),
    '3_top_deck':  (make_deck,     'Print flat. Line the underside with black felt or paper.'),
    '4_shutter':   (make_shutter,  'Print 2. Flat. Dark colour preferred.'),
    '5_diffuser':  (make_diffuser, 'Print 2. Flat. Translucent white, 2-3 walls, 100% infill.'),
    '6_ramp':      (make_ramp,     'Print lying on its side (an outer wall face down) for a smooth slide. Needs a 256 mm bed (X2D/H2S).'),
    '8_hopper':    (make_hopper,   'Print lying on its side. Holds up to 50 cards at the top of the ramp.'),
    '7_riser_30mm':(make_riser,    'Optional. Upright. Adds 30 mm of camera height.'),
}

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl')
    os.makedirs(out, exist_ok=True)
    for name, (fn, note) in PARTS.items():
        m = fn(); lo, hi = m.bounds()
        m.save(os.path.join(out, f'GOA_CardScanner_{name}.stl'), name)
        print(f'{name:14s} {hi[0]-lo[0]:6.1f} x {hi[1]-lo[1]:6.1f} x {hi[2]-lo[2]:6.1f} mm  {len(m.tris):5d} tris  - {note}')
