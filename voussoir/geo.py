"""Stone geometry and a lean IFC writer. Shapes are cut once in their own axes and placed many times, the way a mason reuses a template."""
import math, uuid
import ifcopenshell.util.element as util_element, numpy as np, ifcopenshell, ifcopenshell.api, ifcopenshell.guid, manifold3d as mf
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from aec_data import ifc_scaffold
from .program import *
api = ifcopenshell.api.run; NS = uuid.UUID("7b0c9d52-3a55-4f0e-9d55-0f3f0c1e1163")
COLOR = dict(wall="d9cdb2", pier="d3c5a6", shaft="b9ab8d", arch="e4d8ba", key="c9a86a", rib="ead9b0", web="f0e8d4", boss="c98f3c", springer="d8c79c", buttress="cfc1a0", flyer="dccba4", coping="b7aa8e", pinnacle="cbbd9c", tracery="cfc3a8", glass="3f6fb0", rose="b03a48", parapet="d0c3a4", string="bfb193", portal="e0d2ae",
    space="ffffff", lead="7f8a91", timber="9a6b3f", floor="d6cfc0", footing="9c978c", concrete="a9a59b", ground="a5b884", paving="c9c2b2", stair="c8bca0", altar="f2ede0", pew="8a5a34", door="6e4426", gold="d9a92e", centering="b98a55", tree="6f9a58", trunk="7a5a3a", scaffold="a8864f")
STONE = {"wall", "pier", "shaft", "arch", "key", "rib", "web", "boss", "springer", "buttress", "flyer", "coping", "pinnacle", "tracery", "parapet", "string", "portal", "stair", "altar"}
MATERIAL = dict(lead="Lead sheet on oak boards", timber="Green oak", glass="Leaded stained glass", rose="Leaded stained glass", floor="Limestone paving on heated slab", footing="Reinforced concrete", concrete="Reinforced concrete", pew="Oak", door="Oak", gold="Gilded bronze", centering="Softwood, reused", web="Limestone, lightweight bed")
for k in STONE: MATERIAL.setdefault(k, "Limestone in lime mortar")
nrm = lambda v: np.array(v, float)/np.linalg.norm(v)
# ---------------------------------------------------------------- primitive solids: ("ext", outer, holes, origin, direction, length, xaxis) or ("mesh", points, faces)
def ext(P, o, d, L, x):
    """Extrude a shapely polygon (or point list)."""
    if not isinstance(P, Polygon): P = Polygon(P)
    P = P.buffer(0); assert P.geom_type == "Polygon" and P.area > 1e-6, P.geom_type
    r = lambda c: tuple((round(a, 4), round(b, 4)) for a, b in list(c)[:-1])
    from shapely.geometry.polygon import orient
    P = orient(P); return ("ext", r(P.exterior.coords), tuple(r(h.coords) for h in P.interiors), tuple(o), tuple(d), round(float(L), 4), tuple(x))
def plan(P, z0, z1): return ext(P, (0, 0, z0), (0, 0, 1), z1-z0, (1, 0, 0))
def face(P, y0, y1): return ext(P, (0, y1, 0), (0, -1, 0), y1-y0, (1, 0, 0))             # P in x,z of a wall frame; the wall runs from y0 to y1
def side(P, x0, x1): return ext(P, (x0, 0, 0), (1, 0, 0), x1-x0, (0, 1, 0))             # P in y,z, extruded along x
def bx(x0, y0, z0, x1, y1, z1): return plan(sbox(x0, y0, x1, y1), z0, z1)
def parts(P, fn): return [fn(g) for g in (getattr(P, "geoms", None) or [P]) if g.area > 1e-4]
def cyl(x, y, z0, z1, r, n=12): return plan([(x+r*math.cos(2*math.pi*(i+.5)/n), y+r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)], z0, z1)
def mesh(V, F): return ("mesh", tuple(tuple(round(float(c), 4) for c in p) for p in V), tuple(tuple(int(i) for i in f) for f in F))
def bar(a, b, w, h, up=(0, 0, 1)):
    """Straight timber from a to b."""
    a, b = np.array(a, float), np.array(b, float); d = b-a; x = np.cross(up, d); x = np.array((1., 0, 0)) if np.linalg.norm(x) < 1e-6 else x; return ext(sbox(-w/2, -h/2, w/2, h/2), a, d, np.linalg.norm(d), nrm(x))
def frustum(P, z0, z1, k=0.0, c=None):
    """Taper a plan polygon up to a scaled copy; k=0 gives a pyramid."""
    P = np.array(P, float); c = P.mean(0) if c is None else np.array(c); n = len(P); k = max(k, .004); Q = c+(P-c)*k; V = [(*p, z0) for p in P]+[(*p, z1) for p in Q]+[(*c, z0), (*c, z1)]
    F = [q for i in range(n) for q in ((i, (i+1) % n, n+(i+1) % n), (i, n+(i+1) % n, n+i), ((i+1) % n, i, 2*n), (n+i, n+(i+1) % n, 2*n+1))]; return mesh(V, F)
def loft(rows_out, rows_in):
    """Closed shell between two equal grids of points: rows[i][j]."""
    O, I = np.array(rows_out), np.array(rows_in); m, n = O.shape[:2]; V = np.concatenate([O.reshape(-1, 3), I.reshape(-1, 3)]); N = m*n; F = []; q = lambda a, b, c, d: F.extend(((a, b, c), (a, c, d)))
    for i in range(m-1):
        for j in range(n-1): a, b, c, d = i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j; q(a, b, c, d); q(N+a, N+d, N+c, N+b)
    for i in range(m-1): a, d = i*n, (i+1)*n; q(a, d, N+d, N+a); a, d = i*n+n-1, (i+1)*n+n-1; q(d, a, N+a, N+d)
    for j in range(n-1): a, b = j, j+1; q(b, a, N+a, N+b); a, b = (m-1)*n+j, (m-1)*n+j+1; q(a, b, N+b, N+a)
    x = V[np.array(F)]; vol = np.einsum("ij,ij->i", x[:, 0], np.cross(x[:, 1], x[:, 2])).sum()
    return mesh(V, F if vol > 0 else [f[::-1] for f in F])
def solidvol(q):
    if q[0] == "ext": return Polygon(q[1], q[2]).area*q[5]
    x = np.array(q[1])[np.array(q[2])]; return abs(np.einsum("ij,ij->i", x[:, 0], np.cross(x[:, 1], x[:, 2])).sum()/6)
def tomf(q):
    if q[0] == "mesh": return mf.Manifold(mf.Mesh(np.array(q[1], np.float32), np.array(q[2], np.uint32)))
    raise ValueError
def tidy(V, F, h=2.5e-4):
    """Turn or fold away needle triangles, which viewers drop and so leave slits in a closed surface."""
    F = [list(map(int, f)) for f in F]
    for turn in range(40):
        if not F: return np.array(F), False
        X = V[np.array(F)]; L = np.linalg.norm(X-np.roll(X, -1, 1), axis=2); H = np.linalg.norm(np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]), axis=1)/L.max(1); thin = np.where(H < h)[0]
        if not len(thin): break
        E = {(f[k], f[(k+1) % 3]): n for n, f in enumerate(F) for k in range(3)}; busy = set(); fold = {}
        for n in thin:
            if n in busy: continue
            if L[n].min() < (2*h if turn < 15 else .012):                                  # two corners almost touch: make them one
                k = int(L[n].argmin()); a, b = F[n][k], F[n][(k+1) % 3]; near = {i for i, f in enumerate(F) if a in f or b in f}
                if near & busy: continue
                fold[b] = a; busy |= near; continue
            k = int(L[n].argmax()); a, b, c = F[n][k], F[n][(k+1) % 3], F[n][(k+2) % 3]; o = E.get((b, a))
            if o is None or o in busy or (c, (d := next(v for v in F[o] if v not in (a, b)))) in E or (d, c) in E: continue
            F[n], F[o] = [a, d, c], [d, b, c]; busy |= {n, o}
        if not busy: break
        if fold: F = [[fold.get(v, v) for v in f] for f in F]; F = [f for f in F if len(set(f)) == 3]
    return np.array(F), len(thin) == 0
def closed(V, F, h=2.5e-4):
    """Weld equal points and ask whether the surface still closes."""
    V = np.array(V, float).round(4); V, inv = np.unique(V, axis=0, return_inverse=True); F = inv.reshape(-1)[np.array(F)]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; F, ok = tidy(V, F, h) if len(F) else (F, False)
    if not ok or len({(f[k], f[(k+1) % 3]) for f in F.tolist() for k in range(3)}) != 3*len(F): return None
    u, inv = np.unique(F, return_inverse=True); V, F = V[u], inv.reshape(-1, 3)
    try: M = mf.Manifold(mf.Mesh(V.astype(np.float32), F.astype(np.uint32)))
    except Exception: return None
    return (V, F) if M.status() == mf.Error.NoError and M.volume() > 0 else None
def touching(M):
    """Edges where a solid only just touches itself."""
    m = M.to_mesh(); V, inv = np.unique(np.array(m.vert_properties[:, :3], float).round(4), axis=0, return_inverse=True); F = inv.reshape(-1)[np.array(m.tri_verts)]; E = {}
    for f in F.tolist():
        if len(set(f)) == 3:
            for k in range(3): e = (f[k], f[(k+1) % 3]); E[e] = E.get(e, 0)+1
    return [(V[a], V[b]) for (a, b), n in E.items() if n > 1 and a < b]
def groove(a, b, r):
    """Thin rod along an edge, a little longer than the edge."""
    d = nrm(b-a); x = nrm(np.cross(d, (.31, .57, .76))); a = a-d*r*1.3; return mf.Manifold.cylinder(float(np.linalg.norm(b-a)+r*1.3), r, r, 6).transform(np.c_[x, np.cross(d, x), d, a])
def solids(M, least=2e-5, tol=(.0008, .0015, .002, .003, .004, .005, .006, .0003, .008, .01)):
    """Closed meshes for a manifold solid, one for each separate lump. Where a lump only touches itself along an edge, a fine groove parts the two sides or a fine bead joins them."""
    out = []; todo = [(c, 0) for c in M.decompose()]
    while todo:
        c, n = todo.pop(0)
        if c.volume() < least: continue
        for t, h in [(t, h) for h in (2.5e-4, 1e-4, 4e-5) for t in tol]:
            m = c.simplify(t).to_mesh(); r = closed(m.vert_properties[:, :3], m.tri_verts, h)
            if r: out.append(mesh(*r)); break
        else:
            assert n < 24, f"no closed surface, {c.volume():.5f} m3"; c = c.simplify(.002); E = touching(c); r = .002+.0005*(n % 12); c = mf.Manifold.batch_boolean([c]+[groove(a, b, r) for a, b in E], mf.OpType.Subtract if n % 2 == 0 else mf.OpType.Add) if E else c.simplify(.002).rotate((0, 0, 3.7*(n+1))).simplify(.001).rotate((0, 0, -3.7*(n+1))); todo += [(q, n+1) for q in c.decompose()]
    return out
# ---------------------------------------------------------------- arches
class Arch:
    """Pointed arch. Centres sit on the springing line. a is the half span on the setting-out line, h the rise; off steps inward to the ring being cut."""
    def __init__(s, a, h, off=0.): s.a, s.h, s.R = a, h, rc(a, h); s.off = off
    def r(s, off): return s.R-off
    def apex(s, r): return math.acos(min(1, max(-1, (s.R-s.a)/r)))           # angle at the crown for radius r
    def pt(s, r, phi): return s.R-r*math.cos(phi), r*math.sin(phi)            # distance from the springing point, height
    def curve(s, r, n=14, both=True):
        """x,z points across the whole arch, x from the left springing point."""
        L = [s.pt(r, s.apex(r)*i/n) for i in range(n+1)]; return L+[(2*s.a-x, z) for x, z in L[::-1][1:]] if both else L
    def opening(s, r, z0, sill, jamb=None):
        c = s.curve(r); x = jamb if jamb is not None else c[0][0]; return Polygon([(x, sill)]+[(a, b+z0) for a, b in c]+[(2*s.a-x, sill)]).buffer(0)
def stone(R0, prof, dphi, seg=1):
    """One arch stone. prof is a list of (across, outward from R0), counter-clockwise seen from the joint."""
    g = JOINT/2/R0; n = len(prof); V = []; F = []; P = np.linspace(g, dphi-g, seg+1)
    for p in P: V += [((R0+v)*math.cos(p), u, (R0+v)*math.sin(p)) for u, v in prof]
    for k in range(seg):
        for i in range(n): a, b = k*n+i, k*n+(i+1) % n; F += [(a, b, b+n), (a, b+n, a+n)]
    from mapbox_earcut import triangulate_float64
    t = np.array(triangulate_float64(np.array(prof, float), np.array([n], np.uint32))).reshape(-1, 3).tolist(); ar = lambda q: sum(prof[q[i]][0]*prof[q[(i+1) % len(q)]][1]-prof[q[(i+1) % len(q)]][0]*prof[q[i]][1] for i in range(len(q))); sg = ar(range(n)); t = [q if ar(q)*sg > 0 else q[::-1] for q in t]; F += [tuple(q[::-1]) for q in t]+[tuple(i+seg*n for i in q) for q in t]
    x = np.array(V)[np.array(F)]; v = np.einsum("ij,ij->i", x[:, 0], np.cross(x[:, 1], x[:, 2])).sum(); return mesh(V, F if v > 0 else [f[::-1] for f in F])
def order(w, d, c=.07): return [(-w/2, d), (-w/2, c), (-w/2+c, 0), (w/2-c, 0), (w/2, c), (w/2, d)]             # square stone with chamfered lower edges
def ribprof(w, d): return [(-w/2, d), (-w/2, d*.52), (-w*.24, d*.30), (-w*.16, 0), (w*.16, 0), (w*.24, d*.30), (w/2, d*.52), (w/2, d)]       # moulded rib
class Ring:
    """Sets one ring of equal stones: half arch from springing to crown."""
    def __init__(s, arch, off, prof, target=.42, phi0=0., key=.16):
        s.arch, s.r = arch, arch.r(off); s.phi0 = phi0; s.phi1 = arch.apex(s.r)-key/s.r; s.n = max(1, round((s.phi1-phi0)*s.r/target)); s.d = (s.phi1-phi0)/s.n; s.prof = prof; s.shape = stone(s.r, prof, s.d); s.depth = max(v for _, v in prof); s.w = max(u for u, _ in prof)*2
    def key(s):
        """Crown stone, drawn in the arch plane with x=0 at the crown."""
        A, r1, r2 = s.arch, s.r, s.r+s.depth; f = lambda r, p: (A.pt(r, p)[0]-A.a, A.pt(r, p)[1]); g = JOINT/r1; p = s.phi1+g
        L = [f(r1, p), (0, A.pt(r1, A.apex(r1))[1])]; U = [f(r2, p), (0, A.pt(r2, A.apex(r2))[1])]; m = lambda q: (-q[0], q[1]); P = [L[0], L[1], m(L[0]), m(U[0]), U[1], U[0]]; return face(P, -s.w/2, s.w/2)
def halfweb(aA, dA, aB, dB, h, z0, t=WEB, n=9, m=3, zs=None):
    """Vault web between two arches that leave the same corner. Each stone course is level. Returns a closed shell in corner axes."""
    zs = h*np.sin(np.linspace(math.asin(z0/h), math.pi/2, n)) if zs is None else zs; O, I = [], []; RA, RB = rc(aA, h), rc(aB, h); dA, dB = np.array((*dA, 0.)), np.array((*dB, 0.)); up = np.array((0, 0, 1.))
    for z in zs:
        pa, pb = (math.asin(min(1, z/R)) for R in (RA, RB)); a, b = dA*(RA-RA*math.cos(pa))+up*z, dB*(RB-RB*math.cos(pb))+up*z; na, nb = -dA*math.cos(pa)+up*math.sin(pa), -dB*math.cos(pb)+up*math.sin(pb)
        if z > h-1e-6: a, b = dA*aA+up*h, dB*aB+up*h; na = nb = up
        I.append([a+(b-a)*k/m for k in range(m+1)]); O.append([(a+na*t)+((b+nb*t)-(a+na*t))*k/m for k in range(m+1)])
    return loft(O, I)
# ---------------------------------------------------------------- IFC writer
class Model:
    def __init__(s, name):
        s.m, s.body, s.site, s.bld = ifc_scaffold.new_project(name); s.maps = {}; s.sty = {}; s.psets = {}; s.mats = {}; s.cont = {}; s.asm = {}; s.gc = {}; s.n = 0; s.vol = {}; s.tmpl = {}; s.reg = []; s.trim = {}; s.ev = {}; m = s.m
        s.o3 = m.create_entity("IfcAxis2Placement3D", s.pt(0, 0, 0), s.dr(0, 0, 1), s.dr(1, 0, 0)); s.op = m.create_entity("IfcCartesianTransformationOperator3D", None, None, s.pt(0, 0, 0), 1.0, None); s.dc = {}
        for e in (s.site, s.bld): api("geometry.edit_object_placement", m, product=e, matrix=np.eye(4))
    def pt(s, *c): return s.m.create_entity("IfcCartesianPoint", tuple(round(float(x), 5) for x in c))
    def dr(s, *c): return s.m.create_entity("IfcDirection", tuple(round(float(x), 7) for x in c))
    def d3(s, v):
        k = tuple(round(float(x), 7)+0. for x in v)
        if k not in s.dc: s.dc[k] = s.dr(*k)
        return s.dc[k]
    def gid(s, k): s.gc[k] = s.gc.get(k, 0)+1; return ifcopenshell.guid.compress(uuid.uuid5(NS, f"{k}|{s.gc[k]}").hex)
    def storey(s, name, z):
        st = s.m.create_entity("IfcBuildingStorey", GlobalId=s.gid("st"+name), Name=name, Elevation=float(z), CompositionType="ELEMENT", ObjectPlacement=s.m.create_entity("IfcLocalPlacement", s.bld.ObjectPlacement, s.m.create_entity("IfcAxis2Placement3D", s.pt(0, 0, z), None, None))); s.cont[st.id()] = (st, [], [], z); return st
    def solid(s, q):
        m = s.m
        if q[0] == "mesh": return m.create_entity("IfcTriangulatedFaceSet", Coordinates=m.create_entity("IfcCartesianPointList3D", [tuple(map(float, p)) for p in q[1]]), Closed=True, CoordIndex=[tuple(i+1 for i in f) for f in q[2]])
        _, out, holes, o, d, L, x = q; pl = lambda p: m.create_entity("IfcPolyline", (lambda v: v+[v[0]])([s.pt(*c) for c in p]))
        P = m.create_entity("IfcArbitraryProfileDefWithVoids", "AREA", None, pl(out), [pl(h) for h in holes]) if holes else m.create_entity("IfcArbitraryClosedProfileDef", "AREA", None, pl(out))
        return m.create_entity("IfcExtrudedAreaSolid", P, m.create_entity("IfcAxis2Placement3D", s.pt(*o), s.d3(nrm(d)), s.d3(nrm(x))), s.d3((0, 0, 1)), L)
    def style(s, tag):
        if tag not in s.sty: h = COLOR[tag]; s.sty[tag] = s.m.create_entity("IfcSurfaceStyle", "Voussoir "+tag, "BOTH", [s.m.create_entity("IfcSurfaceStyleShading", s.m.create_entity("IfcColourRgb", None, *[int(h[i:i+2], 16)/255 for i in (0, 2, 4)]), .35 if tag in ("glass", "rose") else 0.)])
        return s.sty[tag]
    def assembly(s, st, name, kind, ph, step, typ=None):
        """An arch, vault bay, flyer or truss that owns its stones."""
        e = s.m.create_entity("IfcElementAssembly", GlobalId=s.gid(f"{st.Name}|asm|{name}"), Name=name, ObjectType=typ, AssemblyPlace="SITE", PredefinedType=kind, ObjectPlacement=s.m.create_entity("IfcLocalPlacement", st.ObjectPlacement, s.o3)); s.cont[st.id()][1].append(e); s.asm[e.id()] = (e, [], st); s.psets.setdefault(("assembly", ph, step, ()), []).append(e); return e
    def shape(s, key, name=""):
        """The shared shape for a list of solids, made once."""
        q, tag = key; m = s.m
        if key not in s.maps:
            ty = {p[0] for p in q}; assert len(ty) == 1, name
            it = [s.solid(p) for p in q]; [m.create_entity("IfcStyledItem", i, [s.style(tag)], None) for i in it]; s.maps[key] = (m.create_entity("IfcRepresentationMap", s.o3, m.create_entity("IfcShapeRepresentation", s.body, "Body", "Tessellation" if ty == {"mesh"} else "SweptSolid", it)), sum(map(solidvol, q)))
        return s.maps[key]
    def reshape(s, e, q, tag, ph):
        """Give a part a new shape without touching its name, place or identity."""
        mp, v = s.shape((q, tag), e.Name); e.Representation.Representations[0].Items[0].MappingSource = mp; s.vol[(tag, ph)] += v-s.ev[e.id()]; s.ev[e.id()] = v
    def drop(s, r):
        """Take a part out again, and its assembly if that leaves it empty."""
        e, key, o, a, tag, ph = r; s.reg.remove(r); s.vol[(tag, ph)] -= s.ev.pop(e.id()); s.n -= 1; s.tmpl[tag][key] = s.tmpl[tag].get(key, 1)-1
        for D in (s.psets, s.mats): [L.remove(e) for L in D.values() if e in L]
        for i, (h, L, st) in list(s.asm.items()):
            if e in L:
                L.remove(e)
                if not L: del s.asm[i]; s.cont[st.id()][1].remove(h); [q.remove(h) for q in s.psets.values() if h in q]; s.m.remove(h)
        [c[1].remove(e) for c in s.cont.values() if e in c[1]]; d, pl = e.Representation, e.ObjectPlacement; rep = d.Representations[0]; it = rep.Items[0]; s.m.remove(e); [s.m.remove(x) for x in (d, rep, it, pl)]
    def add(s, st, cls, name, q, tag, ph, step, o=(0, 0, 0), X=(1, 0, 0), Z=(0, 0, 1), asm=None, kind=None, typ=None, **props):
        """o, X, Z place the shape in the world; z is taken off the storey level here."""
        q = tuple(q) if isinstance(q, list) else (q,); key = (q, tag); m = s.m
        mp, v = s.shape(key, name); rep = m.create_entity("IfcShapeRepresentation", s.body, "Body", "MappedRepresentation", [m.create_entity("IfcMappedItem", mp, s.op)]); z = s.cont[st.id()][3]
        e = m.create_entity(cls, GlobalId=s.gid(f"{st.Name}|{cls}|{name}"), Name=name, ObjectType=typ, ObjectPlacement=m.create_entity("IfcLocalPlacement", st.ObjectPlacement, m.create_entity("IfcAxis2Placement3D", s.pt(o[0], o[1], o[2]-z), s.d3(nrm(Z)), s.d3(nrm(X)))), Representation=m.create_entity("IfcProductDefinitionShape", None, None, [rep]))
        if kind: e.PredefinedType = kind
        if asm is not None: s.asm[asm.id()][1].append(e)
        else: s.cont[st.id()][2 if cls == "IfcSpace" else 1].append(e)
        s.psets.setdefault((tag, ph, step, tuple(sorted(props.items()))), []).append(e)
        if tag in MATERIAL: s.mats.setdefault(MATERIAL[tag], []).append(e)
        s.vol[(tag, ph)] = s.vol.get((tag, ph), 0)+v; s.tmpl.setdefault(tag, {}).setdefault(key, 0); s.tmpl[tag][key] += 1; s.n += 1; s.ev[e.id()] = v; s.reg.append((e, key, tuple(map(float, o)), (tuple(map(float, X)), tuple(map(float, Z))), tag, ph)); return e
    def purge(s):
        """Remove the untrimmed shapes that no part uses any more."""
        used = {i.MappingSource.id() for i in s.m.by_type("IfcMappedItem")}
        for key, (mp, _) in list(s.maps.items()):
            if mp.id() in used: continue
            rep = mp.MappedRepresentation; its = list(rep.Items); [s.m.remove(y) for i in its for y in i.StyledByItem]; s.m.remove(mp); s.m.remove(rep); [util_element.remove_deep2(s.m, i) for i in its]; del s.maps[key]
    def close(s, path, title):
        m = s.m; s.purge(); L = lambda n, v: m.create_entity("IfcPropertySingleValue", n, None, m.create_entity("IfcReal", float(v)) if isinstance(v, float) else m.create_entity("IfcInteger", v) if isinstance(v, int) else m.create_entity("IfcLabel", str(v)), None)
        m.create_entity("IfcRelAggregates", GlobalId=s.gid("agg"), RelatingObject=s.bld, RelatedObjects=[c[0] for c in s.cont.values()])
        for st, els, sp, _ in s.cont.values():
            if els: m.create_entity("IfcRelContainedInSpatialStructure", GlobalId=s.gid("con"), RelatedElements=els, RelatingStructure=st)
            if sp: m.create_entity("IfcRelAggregates", GlobalId=s.gid("agg"), RelatingObject=st, RelatedObjects=sp)
        for e, ps, st in s.asm.values():
            assert ps, e.Name; m.create_entity("IfcRelAggregates", GlobalId=s.gid("agg"), RelatingObject=e, RelatedObjects=ps)
        for (tag, ph, step, props), els in s.psets.items():
            if not els: continue
            P = [L("Group", tag), L("Phase", int(ph)), L("Step", int(step))]+[L(k, v) for k, v in props]; m.create_entity("IfcRelDefinesByProperties", GlobalId=s.gid("rel"), RelatedObjects=els, RelatingPropertyDefinition=m.create_entity("IfcPropertySet", GlobalId=s.gid("ps"), Name="Massing_Voussoir", HasProperties=P))
        by = {}
        for (tag, *_), els in s.psets.items():
            for e in els:
                for c, n in (("IfcSlab", "Pset_SlabCommon"), ("IfcWall", "Pset_WallCommon"), ("IfcColumn", "Pset_ColumnCommon"), ("IfcBeam", "Pset_BeamCommon"), ("IfcMember", "Pset_MemberCommon")):
                    if e.is_a(c): by.setdefault((n, tag not in ("tracery", "string", "parapet", "coping", "gold")), []).append(e)
        for (n, lb), els in by.items(): m.create_entity("IfcRelDefinesByProperties", GlobalId=s.gid("rel"), RelatedObjects=els, RelatingPropertyDefinition=m.create_entity("IfcPropertySet", GlobalId=s.gid("ps"), Name=n, HasProperties=[m.create_entity("IfcPropertySingleValue", "LoadBearing", None, m.create_entity("IfcBoolean", lb), None)]))
        qk = {}
        for i, v in s.ev.items(): qk.setdefault(round(v, 4), []).append(m.by_id(i))
        for v, els in qk.items():
            els = [e for e in els if e.is_a("IfcElement")]
            if els: m.create_entity("IfcRelDefinesByProperties", GlobalId=s.gid("rel"), RelatedObjects=els, RelatingPropertyDefinition=m.create_entity("IfcElementQuantity", GlobalId=s.gid("q"), Name="Qto_BodyGeometry", MethodOfMeasurement="Net volume of the modelled shape", Quantities=[m.create_entity("IfcQuantityVolume", "NetVolume", None, None, v)]))
        for n, els in s.mats.items(): m.create_entity("IfcRelAssociatesMaterial", GlobalId=s.gid("mat"), RelatedObjects=els, RelatingMaterial=m.create_entity("IfcMaterial", n))
        h = m.header if hasattr(m, "header") else m.wrapped_data.header; h.file_name.name = str(path).split("/")[-1]; h.file_name.time_stamp = "2026-12-30T00:00:00"; h.file_description.description = ("ViewDefinition [ReferenceView_V1.2]", title); m.write(str(path)); return s.n
