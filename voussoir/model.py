"""The whole cathedral. Walls, piers and vaults are placed bay by bay from one set of templates."""
import math, functools
from shapely import affinity
from .geo import *
UP = np.array((0, 0, 1.))
class F:
    """Wall frame: origin on the inner face, x along the wall, y outward."""
    def __init__(s, o, ang): s.o = np.array(o, float); s.ang = ang; c, n = math.cos(math.radians(ang)), math.sin(math.radians(ang)); s.x = np.array((c, n, 0)); s.y = np.array((-n, c, 0))
    def p(s, x, y, z=0.): return np.array((*s.o, 0.))+s.x*x+s.y*y+UP*z
    def d(s, dx, dy): return s.x*dx+s.y*dy
    def poly(s, P): return affinity.affine_transform(P, [s.x[0], s.y[0], s.x[1], s.y[1], *s.o])
HI, LO, LAN = Arch(B/2, RISE_HI), Arch(B/2, RISE_LO), Arch(W/2, RISE_LAN)
HI_T, HI_D = Arch(W/2, RISE_HI), Arch(RISE_HI, RISE_HI); LO_D = Arch(RISE_LO, RISE_LO); LAN_D = Arch(RISE_LAN, RISE_LAN)
def lancet(cx, w, sill, spring, h): a = Arch(w/2, h); return affinity.translate(a.opening(a.R, spring, sill, 0.), cx-w/2)
def circ(x, y, r, n=28): return Polygon([(x+r*math.cos(2*math.pi*i/n), y+r*math.sin(2*math.pi*i/n)) for i in range(n)])
def tracery(op, cx, sill, spring, w, h, b=.13):
    """Two lights and a quatrefoil in the head."""
    inn = op.buffer(-b); lw = (w-3*b)/2; s2 = spring-.15; lights = [affinity.scale(lancet(cx+k*(lw/2+b/2), lw, sill+b, s2, min(lw*.95, h*.42)), 1, 1) for k in (-1, 1)]; r = min(w*.21, h*.21); cz = spring+h*.62
    foil = unary_union([circ(cx+dx*r*.52, cz+dz*r*.52, r*.56, 16) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]); return op.difference(unary_union(lights+[foil]).intersection(inn))
class Cathedral:
    def __init__(s, name="Voussoir"):
        s.M = M = Model(name); s.S = {k: M.storey(n, z) for k, n, z in (("G", "00 Ground and foundations", 0.), ("F", "01 Floor and arcade", 0.), ("A", "02 Aisle vaults and triforium", Z_ARC), ("C", "03 Clerestory and high vault", Z_CLE), ("R", "04 Great roof", Z_WALL), ("L", "05 Lantern and belfries", 36.), ("P", "06 Spire", Z_TOW))}; s.fp = []; s.checks = {}
    def st(s, z): return s.S["F" if z < Z_ARC-.01 else "A" if z < Z_CLE-.01 else "C" if z < Z_WALL-.01 else "R" if z < 36 else "L" if z < Z_TOW-.01 else "P"]
    def put(s, f, z, cls, name, q, tag, ph, step, at=(0, 0), **k): o = f.p(*at); o[2] = 0; return s.M.add(s.st(z), cls, name, q, tag, ph, step, o, f.x, **k)
    # ---------------------------------------------------------------- arches
    def half(s, st, asm, ring, P, d, z, ph, step, tag, name):
        d = np.array(d, float); C = np.array((P[0], P[1], z))+d*ring.arch.R
        for i in range(ring.n): t = ring.phi0+i*ring.d; s.M.add(st, "IfcMember", name, ring.shape, tag, ph, step, C, -d*math.cos(t)+UP*math.sin(t), d*math.sin(t)+UP*math.cos(t), asm, "USERDEFINED", "Voussoir", Radius=round(ring.r, 3))
    def arch(s, f, x0, y, arch, rings, z, ph, step, name, tag="arch", kt="key"):
        """Whole pointed arch in a wall frame, spanning from x0 to x0+2a, on the line y."""
        st = s.st(z); e = s.M.assembly(st, name, "ARCH", ph, step); a = arch.a
        for g in rings:
            s.half(st, e, g, f.p(x0, y), f.x, z, ph, step, tag, "Voussoir"); s.half(st, e, g, f.p(x0+2*a, y), -f.x, z, ph, step, tag, "Voussoir"); s.M.add(st, "IfcMember", "Keystone", g.key_, kt, ph, step, f.p(x0+a, y, z), f.x, asm=e, kind="USERDEFINED", typ="Keystone")
        return e
    @functools.lru_cache(None)
    def ring(s, a, h, off, w, d, target=.42, prof="order", phi0=0., c=.07, key=.16): A = Arch(a, h); g = Ring(A, off, order(w, d, c) if prof == "order" else ribprof(w, d), target, phi0, key); g.key_ = g.key(); return g
    # ---------------------------------------------------------------- walls and windows
    def window(s, f, x0, arch, off, z0, sill, t, ph, name, step=1, dep=.3):
        """Traceried window under an arch struck from the same centres as the vault above it. Returns the hole to leave in the wall."""
        r = arch.R-off; op = affinity.translate(arch.opening(r, z0, sill, off), x0); w = 2*(arch.a-off); h = arch.pt(r, arch.apex(r))[1]; cx = x0+arch.a
        tr = tracery(op, cx, sill, z0, w, h)
        s.arch(f, x0, t/2, arch, [s.ring(arch.a, arch.h, off, t-.1, dep, .46, c=.12)], z0, ph, step, f"{name} window arch")
        s.put(f, z0-.1 if sill > Z_ARC else sill, "IfcMember", f"{name} tracery", parts(tr, lambda g: face(g, t/2-.11, t/2+.11)), "tracery", 8, 8, kind="USERDEFINED", typ="Tracery"); s.put(f, z0-.1 if sill > Z_ARC else sill, "IfcWindow", f"{name} glass", parts(op.difference(tr), lambda g: face(g, t/2-.01, t/2+.01)), "glass", 8, 8)
        if sill > z0: return affinity.translate(arch.opening(r+dep, z0, z0-.001), x0).difference(affinity.translate(arch.opening(r, z0, z0-.01), x0).intersection(sbox(-9, 0, 99, sill)))
        return unary_union([affinity.translate(arch.opening(r+dep, z0, z0-.001), x0), sbox(x0+off, sill, x0+2*arch.a-off, z0+.01)])
    def lancets(s, f, L, t, z, name):
        """Small openings with glass, cut straight through."""
        for i, P in enumerate(L): s.put(f, z, "IfcWindow", f"{name} glass", face(P.buffer(-.02), t/2-.01, t/2+.01), "glass", 8, 8)
        return unary_union(L)
    def wall(s, f, P, y0, y1, z, name, ph, step, tag="wall"):
        for g in (getattr(P, "geoms", None) or [P]):
            if g.area > .02: s.put(f, z, "IfcWall", name, face(g, y0, y1), tag, ph, step, kind="SOLIDWALL")
    def string(s, f, x0, x1, y, z, ph, out=.12): s.put(f, z, "IfcMember", "String course", side([(y, z), (y+out, z+.05), (y+out, z+.16), (y, z+.24)], x0, x1), "string", ph, 1, kind="USERDEFINED", typ="Moulding")
    # ---------------------------------------------------------------- vessel elevation: arcade, triforium, clerestory
    def arcade_wall(s, f, L, lo, hi, ph, name, half=.8, dep=.35, tri=3, cle=1.1, clere=True, z1=Z_WALL, t=T):
        rings = [s.ring(lo.a, lo.h, half, .85, dep, .36), s.ring(lo.a, lo.h, half-dep, t, dep, .40)]; s.arch(f, 0, t/2, lo, rings, Z_ARC, ph, 2, f"{name} arcade arch")
        hole = lo.opening(lo.R-half+2*dep, Z_ARC, Z_ARC); w = 1.05 if tri > 1 else min(1.1, L*.45); tl = [lancet(L/2+(k-(tri-1)/2)*1.5, w, 13.6, 15.6, .95) for k in range(tri)]
        s.wall(f, sbox(0, Z_ARC, L, Z_CLE).difference(unary_union([hole]+tl)), 0, t, Z_ARC, f"{name} triforium wall", ph, 3)
        for P in tl: s.put(f, 13.6, "IfcMember", "Triforium shafts", [cyl(P.bounds[0]+.07, .12, 13.6, 15.6, .07, 8), cyl(P.bounds[2]-.07, .12, 13.6, 15.6, .07, 8)], "shaft", ph, 3, kind="USERDEFINED", typ="Shaft")
        s.string(f, 0, L, -.12, Z_TRI-.2, ph, .12) if 0 else None
        P = sbox(0, Z_CLE, L, z1); s.wall(f, P.difference(s.window(f, 0, hi, cle, Z_HIGH, Z_HIGH+.45, t, ph, name+" clerestory", 4)) if clere else P, 0, t, Z_CLE, f"{name} clerestory wall", ph, 4)
    def aisle_wall(s, f, L, lo, ph, name, off=1.1, top=13.4, win=True, t=T, par=True, door=False):
        P = sbox(0, 0, L, top); P = P.difference(s.window(f, 0, lo, off, Z_ARC, 2.6, t, ph, name)) if win else P
        if door: P = P.difference(sbox(L/2-.6, -.01, L/2+.6, 2.1)); s.put(f, 0, "IfcDoor", f"{name} exit door", bx(L/2-.6, .1, 0, L/2+.6, .16, 2.1), "door", ph, 8)
        s.wall(f, P, 0, t, 0, f"{name} wall", ph, 1); s.fp.append(f.poly(sbox(0, 0, L, t)))
        par and s.wall(f, sbox(.66, top, L-.66, top+.95), t-.3, t, top, "Parapet", ph, 4, "parapet"); s.string(f, .66, L-.66, t, 2.2, ph); s.string(f, .66, L-.66, t, top-.25, ph)
    def pier(s, x, y, ph, r=.62, sh=.17, half=None, name="Pier", n=8):
        """Clustered pier: a round core with shafts, on a moulded base, under a capital."""
        c = Point(0, 0).buffer(r, quad_segs=6); body = unary_union([c]+[Point(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)).buffer(sh, quad_segs=3) for i in range(n)]); R = r+sh; octo = lambda q: Polygon([(q*math.cos(math.pi*(i+.5)/4)/math.cos(math.pi/8), q*math.sin(math.pi*(i+.5)/4)/math.cos(math.pi/8)) for i in range(8)]); cut = (lambda P: P.intersection(half)) if half is not None else (lambda P: P)
        for nm, q, tg in (("base", [plan(cut(octo(R+.18)), 0, .35), plan(cut(octo(R+.08)), .35, .7)], "pier"), ("shaft", plan(cut(body), .7, 7.35), "pier"), ("capital", [plan(cut(octo(R+.02)), 7.35, 7.6), plan(cut(octo(R+.12)), 7.6, 8.0)], "arch")): s.M.add(s.S["F"], "IfcColumn", f"{name} {nm}", q, tg, ph, 1, (x, y, 0))
        s.fp.append(affinity.translate(cut(octo(R+.18)), x, y))
    def wallshaft(s, f, x, ph, z0=Z_ARC, z1=Z_HIGH, step=3):
        """Shaft that carries the high vault down the wall face to the pier."""
        c = [cyl(x+dx, dy, z0, z1-.55, .13, 8) for dx, dy in ((-.24, -.1), (0, -.16), (.24, -.1))]; s.put(f, z0, "IfcMember", "Vault shaft", c, "shaft", ph, step, kind="USERDEFINED", typ="Shaft"); s.put(f, z1-.55, "IfcMember", "Vault capital", [bx(x-.42, -.36, z1-.55, x+.42, 0, z1-.3), bx(x-.52, -.5, z1-.3, x+.52, 0, z1)], "arch", ph, step, kind="USERDEFINED", typ="Capital")
    # ---------------------------------------------------------------- vaults
    @functools.lru_cache(None)
    def springer(s, spec, h, z0, nc):
        """Tas-de-charge: the solid stones at the foot of the vault, laid flat before any rib needs centering. spec lists (a, angle, width, depth, side)."""
        g, webs = [], []
        for a, ang, w, d, sd in spec:
            R = rc(a, h); D = np.array((math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0.)); ph = math.asin(z0/R); prof = np.array(ribprof(w, d)) if sd == 0 else np.array(ribprof(w, d))+(sd*w/2, 0); prof[prof[:, 1] > d-1e-9, 1] = d+WEB+.012 if w else d          # the stone reaches through the web, so the two become one solid
            if w: q = stone(R-d, [tuple(p) for p in prof], ph+JOINT/(R-d), 5); V = np.array(q[1]); X, Y = -D, np.cross(D, UP); V = V[:, :1]*X+V[:, 1:2]*Y+V[:, 2:]*UP+D*R; g.append(tomf(mesh(V, q[2] if np.linalg.det(np.c_[X, Y, UP]) > 0 else [f_[::-1] for f_ in q[2]])))
        for (a1, g1, *_), (a2, g2, *_) in zip(spec, spec[1:]): c = lambda t: (math.cos(math.radians(t)), math.sin(math.radians(t))); webs.append(tomf(halfweb(a1, c(g1), a2, c(g2), h, 0.0, n=6, zs=np.linspace(.0, z0, 6)))) if not (len(spec) > 3 and False) else None
        U = functools.reduce(lambda p, q: p+q, g+webs); dz = z0/nc; out = []
        top = U.bounding_box()[5]
        for i in range(nc): lo, hi_ = i*dz+JOINT/2*(i > 0), (i+1)*dz-JOINT/2 if i < nc-1 else top+.1; c = U ^ mf.Manifold.cube((9, 9, hi_-lo)).translate((-4.5, -4.5, lo)); out.append(solids(c, 1e-4))
        return out
    def spring(s, st, asm, P, ang, spec, h, z, z0, nc, ph, step):
        for i, q in enumerate(s.springer(spec, h, z0, nc)): s.M.add(st, "IfcMember", f"Springer course {i+1}", q, "springer", ph, step, (P[0], P[1], z), (math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0), asm=asm, kind="USERDEFINED", typ="Tas-de-charge")
    @functools.lru_cache(None)
    def cell(s, a1, g1, a2, g2, L, h, z0, k=1):
        """One of the four webs of a rib vault, in two halves that meet on the ridge. a1,g1 is the edge arch; a2,g2 the diagonal; L the edge length."""
        c = lambda t: (math.cos(math.radians(t)), math.sin(math.radians(t))); q = halfweb(a1, c(g1), a2, c(g2), h, z0); V = np.array(q[1]); W_ = V*(-1, 1, 1)+(L, 0, 0); return [q, mesh(W_, [f[::-1] for f in q[2]])]
    def vault(s, o, ang, lx, ly, h, z, ph, name, ribs, z0, step, edges="0000", nc=3, courses=None):
        """Rib vault over an lx by ly bay. o is the corner, x along lx. ribs = (diag w, d, transverse w, d, wall w, d). edges marks sides that carry a full transverse rib: near x=0, far x, near y=0, far y ('t' transverse, 'w' wall rib, '-' none)."""
        f = F(o, ang); st = s.st(z); e = s.M.assembly(st, name, "USERDEFINED", ph, step, "Rib vault"); aD = math.hypot(lx, ly)/2; gD = math.degrees(math.atan2(ly, lx)); D = Arch(aD, h); dw, dd, tw, td, ww, wd = ribs
        rg = s.ring(aD, h, dd, dw, dd, .42, "rib", math.asin(z0/D.R), .07, .35); cor = [((0, 0), gD), ((lx, 0), 180-gD), ((lx, ly), 180+gD), ((0, ly), -gD)]
        for (x, y), g in cor: s.half(st, e, rg, f.p(x, y), f.d(math.cos(math.radians(g)), math.sin(math.radians(g))), z, ph, step, "rib", "Diagonal rib stone")
        rb = .34; s.M.add(st, "IfcMember", "Boss", [plan(circ(0, 0, rb, 12), h-dd-.12, h-.02), plan(circ(0, 0, rb*.62, 12), h-dd-.28, h-dd-.12)], "boss", ph, step, f.p(lx/2, ly/2, z), f.x, asm=e, kind="USERDEFINED", typ="Boss")
        for k, (P, a, L, m) in enumerate((((0, 0), 0, lx, ly), ((lx, 0), 90, ly, lx), ((lx, ly), 180, lx, ly), ((0, ly), 270, ly, lx))):
            q = s.cell(L/2, 0, aD, math.degrees(math.atan2(m, L)), L, h, z0); X = f.d(math.cos(math.radians(a)), math.sin(math.radians(a)))
            if courses:
                zs = h*np.sin(np.linspace(math.asin(z0/h), math.pi/2, courses+1)); g2 = math.degrees(math.atan2(m, L)); c_ = lambda t: (math.cos(math.radians(t)), math.sin(math.radians(t)))
                for i in range(courses):
                    w = halfweb(L/2, (1, 0), aD, c_(g2), h, z0, zs=np.linspace(zs[i]+.004, zs[i+1]-(.004 if i < courses-1 else 0), 3)); V = np.array(w[1])*(-1, 1, 1)+(L, 0, 0)
                    for u in (w, mesh(V, [t[::-1] for t in w[2]])): s.M.add(st, "IfcSlab", f"Web course {i+1}", u, "web", ph, step, f.p(*P, z), X, asm=e, kind="USERDEFINED", typ="Vault web")
            else: s.M.add(st, "IfcSlab", "Vault web", q, "web", ph, step, f.p(*P, z), X, asm=e, kind="USERDEFINED", typ="Vault web")
            if edges[(2, 1, 3, 0)[k]] == "w":
                a_ = Arch(L/2, h)
                for (x, sg, sd) in ((0, 1, 1), (L, -1, -1)):
                    # wall rib keeps to the vessel side of the wall face
                    g = s.wallring(L/2, h, ww, wd, sd, math.asin(z0/a_.R)); base = f.p(*P); C = base+X*x; s.half(st, e, g, C, X*sg, z, ph, step, "rib", "Wall rib stone")
        return e
    @functools.lru_cache(None)
    def wallring(s, a, h, w, d, sd, phi0): A = Arch(a, h); return Ring(A, d, [(u-sd*w/2, v) for u, v in ribprof(w, d)], .5, phi0, .02)
    def trans(s, P, d, a, h, z, ph, step, w, dp, z0, name):
        """Transverse rib between bays."""
        st = s.st(z); e = s.M.assembly(st, name, "ARCH", ph, step); g = s.ring(a, h, dp, w, dp, .42, "rib", math.asin(z0/rc(a, h))); d = np.array((*d, 0.)); P = np.array((*P, 0.)); s.half(st, e, g, P, d, z, ph, step, "rib", "Transverse rib stone"); s.half(st, e, g, P+d*2*a, -d, z, ph, step, "rib", "Transverse rib stone"); s.M.add(st, "IfcMember", "Keystone", g.key_, "key", ph, step, P+d*a+UP*z, d, asm=e, kind="USERDEFINED", typ="Keystone")
    # ---------------------------------------------------------------- buttressing
    def buttress(s, f, x, ph, w=1.3, tall=True):
        """Stepped pier outside the aisle wall, weighted by a pinnacle."""
        y = T+A+T; P = [(y, 0), (y+3.9, 0), (y+3.9, 5.8), (y+3.4, 6.7), (y+3.4, 12.2), (y+2.8, 13.3), (y+2.8, 18.6), (y-1.0, 19.4), (y-1.0, 13.4), (y, 13.4)]; k = s.FLY; p0 = math.acos((k["y1"]-k["yc"])/k["r"]); sec = lambda r: [(k["yc"]+r*math.cos(t), k["zc"]+r*math.sin(t)) for t in (p0-.002, p0+.12)]; P = Polygon(P).difference(unary_union([Polygon(sec(k["r"]-.02)+sec(k["r"]+k["d"]+.004)[::-1]), sbox(y+1-.62, 18.7, y+1+.62, 30)])); P = max(getattr(P, "geoms", [P]), key=lambda g: g.area); s.put(f, 0, "IfcWall", "Buttress", side(P, -w/2, w/2), "buttress", ph, 1, (x, 0), kind="USERDEFINED", typ="Buttress"); s.fp.append(affinity.translate(f.poly(sbox(-w/2, y, w/2, y+3.9)), *(f.x*x)[:2]))
        c = y+1.0; q = .62; b = [(-q, c-q), (q, c-q), (q, c+q), (-q, c+q)]; s.put(f, 19, "IfcMember", "Pinnacle", [frustum(b, 18.7, 21.6, 1.), frustum([(a*1.25, c+(v-c)*1.25) for a, v in b], 21.6, 21.8, 1.), frustum(b, 21.8, 25.6, 0.)], "pinnacle", ph, 6, (x, 0), kind="USERDEFINED", typ="Pinnacle")
    FLY = dict(yc=1.1, zc=13.4, r=6.9, y0=1.9, y1=7.8, d=.45, w=.85, top0=22.7, top1=18.2)
    def flyer(s, f, x, ph):
        """Quarter-arch that carries the high vault's push over the aisle roof."""
        k = s.FLY; st = s.S["C"]; e = s.M.assembly(st, "Flying buttress", "ARCH", ph, 6); r, d = k["r"], k["d"]; p0, p1 = math.acos((k["y1"]-k["yc"])/r), math.acos((k["y0"]-k["yc"])/(r+d)); n = round((p1-p0)*r/.45); dp = (p1-p0)/n; q = s._fs(r, k["w"], d, round(dp, 9)); C = f.p(x, k["yc"], k["zc"])
        for i in range(n): t = p0+i*dp; s.M.add(st, "IfcMember", "Voussoir", q, "flyer", ph, 6, C, f.y*math.cos(t)+UP*math.sin(t), -f.y*math.sin(t)+UP*math.cos(t), e, "USERDEFINED", "Voussoir")
        ar = [(k["yc"]+(r+d+.01)*math.cos(t), k["zc"]+(r+d+.01)*math.sin(t)) for t in np.linspace(math.acos((k["y1"]-k["yc"])/(r+d+.01)), math.acos((k["y0"]-k["yc"])/(r+d+.01)), 12)]; s.M.add(st, "IfcMember", "Spandrel", side(ar+[(k["y0"], k["top0"]), (k["y1"], k["top1"])], -.3, .3), "flyer", ph, 6, f.p(x, 0), f.x, asm=e, kind="USERDEFINED", typ="Spandrel"); s.M.add(st, "IfcMember", "Coping", side([(k["y0"], k["top0"]), (k["y1"], k["top1"]), (k["y1"], k["top1"]+.2), (k["y0"], k["top0"]+.2)], -.45, .45), "coping", ph, 6, f.p(x, 0), f.x, asm=e, kind="USERDEFINED", typ="Coping")
    @functools.lru_cache(None)
    def _fs(s, r, w, d, dp): return stone(r, order(w, d, .1), dp)
    def pilaster(s, f, x, ph): s.put(f, 12.8, "IfcWall", "Pilaster", bx(-.5, T, 12.7, .5, T+.5, 25.4), "buttress", ph, 4, (x, 0), kind="USERDEFINED", typ="Pilaster")
    def straight(s, f, x, ph, y0=T, z=22.5, dep=3.4, w=1.3, pin=True):
        """Buttress standing straight against a tall wall."""
        s.put(f, 0, "IfcWall", "Buttress", side([(y0, 0), (y0+dep, 0), (y0+dep, 7), (y0+dep-.5, 7.9), (y0+dep-.5, 14.5), (y0+dep-1.1, 15.6), (y0+dep-1.1, z-1.6), (y0, z)], -w/2, w/2), "buttress", ph, 1, (x, 0), kind="USERDEFINED", typ="Buttress"); s.fp.append(affinity.translate(f.poly(sbox(-w/2, y0, w/2, y0+dep)), *(f.x*x)[:2]))
    # ---------------------------------------------------------------- roofs
    RIDGE, EAVE = 35.4, 7.75
    def roof(s, f, L, ph, clip=None):
        """Oak trusses under lead. Frame x runs along the ridge, y=0 on the ridge line."""
        e, r, z = s.EAVE, s.RIDGE, Z_WALL+.12; P = Polygon([(-e, z), (0, r), (e, z), (e, z-.22), (0, r-.26), (-e, z-.22)]); s.put(f, 26, "IfcRoof", "Lead roof", side(P.intersection(sbox(-clip, 0, clip, 99)) if clip else P, 0, L), "lead", ph, 5); n = max(1, round(L/1.5))
        for i in range(n): s.truss(f, (i+.5)*L/n, ph, clip)
    def truss(s, f, x, ph, clip=None):
        st = s.S["R"]; a = s.M.assembly(st, "Oak truss", "TRUSS", ph, 5); e, r, z = 7.15, s.RIDGE-.42, Z_WALL+.17; h = lambda y: z+.25+(r-z-.25)*(1-y/e); c = clip-.08 if clip else e; T_ = [("Tie beam", (-c, z), (c, z), .28, .30)]+[("Rafter", (k*c, z+.18+(r-z-.18)*(1-c/e)), (0, r), .2, .24) for k in (-1, 1)]+[("Collar", (-3.1, h(3.35)), (3.1, h(3.35)), .2, .22), ("King post", (0, z+.15), (0, r-.15), .24, .24)]+[("Brace", (k*.12, z+.4), (k*3.3, h(3.6)), .16, .18) for k in (-1, 1)]
        s.truss_T = T_ if not clip else getattr(s, 'truss_T', T_)
        for n, p, q, w, d in T_: s.M.add(st, "IfcBeam" if n in ("Tie beam", "Collar") else "IfcMember", n, bar((0, *p), (0, *q), w, d, (1, 0, 0)), "timber", ph, 5, f.p(x, 0), f.x, asm=a)
    def aisle_roof(s, f, L, ph, L2=None):
        L2 = L2 or L; e = (L2-L)/2; y0, y1 = T+.02, T+A+T-.32; a, b = (17.35, 14.0); g = lambda q: [[(0, y0, a-q), (L, y0, a-q)], [(-e, y1, b-q), (L+e, y1, b-q)]]; s.put(f, 14, "IfcRoof", "Aisle roof", loft(g(0), g(.16)), "lead", ph, 5)
        for i in range(max(2, round(L/1.5))): u = (i+.5)/max(2, round(L/1.5)); s.put(f, 14, "IfcMember", "Aisle rafter", bar((u*L, y0, a-.28), (u*L2-e, y1-.1, b-.23), .16, .2), "timber", ph, 5, kind="RAFTER")
