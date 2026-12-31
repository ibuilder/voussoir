"""The grounds: an invented 13.8 acre parcel near Georgetown, Texas. Levels, lanes, parking, mains, lighting and a storm pond, in a separate IFC."""
from .build import *
from .systems import Net
from shapely.geometry import LineString
SX0, SX1, SY0, SY1 = -186., 88., -134., 70.; PAD = (-95., -54., 70., 64.); POND = sbox(-182, -130, -138, -66); PFL = -3.6
COLOR.update(asphalt="5d6063", stall="f2f2ee", accessible="2f6fd0", hydrant="d42a1e", pole="3d4347", manhole="70757a", pondw="7fb0c4", walk="d8cfbc", grass="aebd84"); MATERIAL.update(asphalt="Asphalt on crushed limestone", walk="Broom-finished concrete", pole="Steel", grass="Native grass on limestone")
def natural(x, y): return .006*(x+20)+.010*y+.25*math.sin(x/47)*math.cos(y/39)
def grade(x, y):
    """Finished level: flat round the church, easing into the natural fall over 45 m, with the pond cut in."""
    dx, dy = max(PAD[0]-x, 0, x-PAD[2]), max(PAD[1]-y, 0, y-PAD[3]); t = min(1, math.hypot(dx, dy)/45); w = t*t*(3-2*t); z = -.12*(1-w)+natural(x, y)*w; p = Point(x, y); d = p.distance(POND.exterior) if POND.contains(p) else 0
    return max(PFL, z-d/3) if d else z
LANE = 8.0; ring = [(-102, -37), (74, -37), (74, 60), (-102, 60), (-102, -37)]
MOD = 18.9; ROWS = [-62-MOD*i for i in range(3)]; PX0, PX1 = -124., 56.; ST = 2.74
def paving():
    b = lambda L, w: LineString(L).buffer(w/2, cap_style=2, join_style=2); lanes = unary_union([b(ring, LANE), b([(SX0, -37), (-98, -37)], LANE), b([(SX0, 60), (-98, 60)], LANE), sbox(-98, -8, -91, 8)]); lot = unary_union([sbox(PX0, ROWS[-1]-MOD, PX1, ROWS[0]), sbox(PX0-7.3, ROWS[-1]-MOD, PX0, -41), sbox(PX1, ROWS[-1]-MOD, PX1+7.3, -41), sbox(-34, -62, -26, -41)]); acc = sbox(-100, -46.5, -72, -41); return lanes, lot, acc
def stalls():
    L = []; isl = {15, 30, 31, 32, 47, 62}
    n = int((PX1-PX0)/ST)
    for y in ROWS:
        for a, b in ((y, y-5.5), (y-MOD, y-MOD+5.5)):
            for i in range(n):
                if i in isl: continue
                x = PX0+ST*(i+.5); L.append((x, a, b))
    return L
ACC = [-98.2+3.45*i for i in range(8)]
def drape(P, up, th, step=6.):
    """A sheet of paving that follows the ground: P is cut on a grid, then each piece is lifted to the level of its corners."""
    from mapbox_earcut import triangulate_float64
    x0, y0, x1, y1 = P.bounds; V, Fc, ix = [], [], {}
    def v(x, y):
        k = (round(x, 3), round(y, 3))
        if k not in ix: ix[k] = len(V); V.append((k[0], k[1], grade(*k)+up))
        return ix[k]
    gx = sorted({*np.arange(math.floor(x0/step)*step, x1+step, step)}); gy = sorted({*np.arange(math.floor(y0/step)*step, y1+step, step)})
    for a, b in zip(gx, gx[1:]):
        for c, d in zip(gy, gy[1:]):
            q = P.intersection(sbox(a, c, b, d))
            for g in getattr(q, "geoms", [q]):
                if g.geom_type != "Polygon" or g.area < .02: continue
                r_ = [list(g.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in g.interiors]; fl = [p for h in r_ for p in h]; t = np.array(triangulate_float64(np.array(fl, float), np.cumsum([len(h) for h in r_]).astype(np.uint32))).reshape(-1, 3)
                for f in t:
                    p = [fl[i] for i in f]; ar = (p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[2][0]-p[0][0])*(p[1][1]-p[0][1]); f = p if ar > 0 else p[::-1]; k = [v(*q_) for q_ in f]; len(set(k)) == 3 and Fc.append(tuple(k))
    n = len(V); ed = {}; [ed.__setitem__(e, ed.get(e, 0)+1) for f in Fc for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))]; W_ = V+[(x, y, z-th) for x, y, z in V]; T_ = Fc+[(a+n, c+n, b+n) for a, b, c in Fc]
    for (a, b) in ed:
        if (b, a) not in ed: T_ += [(a, a+n, b+n), (a, b+n, b)]
    return mesh(W_, T_)
class Stub:
    def __init__(s, M, G): s.M, s.S = M, dict(G=G); s.st = lambda z: G
def grounds():
    M = Model("Voussoir, the grounds"); G = M.storey("Ground", 0.); c = Stub(M, G); a = lambda cls, n, q, tag, ph=8, o=(0, 0, 0), X=(1, 0, 0), kd=None: M.add(G, cls, n, q, tag, ph, 8, o, X, kind=kd); lanes, lot, acc = paving(); pave = unary_union([lanes, lot, acc]); core = sbox(-92, -52, 68, 52); site = sbox(SX0, SY0, SX1, SY1)
    a("IfcGeographicElement", "Graded ground", drape(site.difference(core).difference(pave), 0, .5), "grass", 1, kd="TERRAIN"); a("IfcSlab", "Lanes for cars and fire trucks", drape(lanes, .05, .35), "asphalt", kd="PAVING" if 0 else "BASESLAB"); a("IfcSlab", "Parking", drape(lot, .05, .25), "asphalt", kd="BASESLAB"); a("IfcSlab", "Accessible parking", drape(acc, .05, .25), "asphalt", kd="BASESLAB"); a("IfcGeographicElement", "Pond at its full level", [bx(-172, -120, PFL+.02, -148, -76, PFL+.5)], "pondw", 1, kd="TERRAIN")
    S_ = stalls()
    for y in ROWS:
        for p, q in ((y, y-5.5), (y-MOD, y-MOD+5.5)): L = [sbox(x+d*ST/2-.05, min(p, q), x+d*ST/2+.05, max(p, q)) for x, y0, y1 in S_ if y0 == p and y1 == q for d in (-1, 1)]; a("IfcSlab", "Stall lines", drape(unary_union(L), .062, .01, 9.), "stall", kd="USERDEFINED")
    a("IfcSlab", "Accessible stalls", drape(unary_union([sbox(x-1.3, -46.3, x+1.3, -41.5) for x in ACC]), .062, .01), "accessible", kd="USERDEFINED"); a("IfcSlab", "Walk from the parking to the west doors", drape(unary_union([sbox(-70, -41, -66, -33).difference(lanes), sbox(-70, -33, -66, -8)]), .04, .15), "walk", kd="BASESLAB") if 0 else None
    n = Net(c); r = n.run; n.reg = lambda x, y, z: 1; g = lambda x, y, d: (x, y, round(grade(x, y)-d, 2))
    def main(sy, pts, d, size, step=25.):
        """A pipe laid at a steady depth under the ground, with a joint wherever the fall changes."""
        L = []
        for p, q in zip(pts, pts[1:]): k = max(1, math.ceil(math.dist(p, q)/step)); L += [g(p[0]+(q[0]-p[0])*i/k, p[1]+(q[1]-p[1])*i/k, d) for i in range(k)]
        L.append(g(*pts[-1], d)); r(sy, L, size, 1); return L
    # water and fire: a loop with two feeds, hydrants every 90 m or less
    W1 = main("water", [(SX0, -45), (-109, -45), (-37, -45), (14, -45), (67, -45), (81, -45), (81, 12), (81, 67), (18, 67), (-46, 67), (-109, 67), (-109, 14), (-109, -45)], 1.5, .10); main("water", [(SX0, 67), (-109, 67)], 1.5, .10); r("water", [g(-109, 67, 1.5) if 0 else W1[-1] and (-109, 39.6, g(-109, 39.6, 1.5)[2]), (-91.5, 39.6, -1.87)], .05, 1) if 0 else None
    n.hyd = []
    for x, y in [(-109, -45), (-37, -45), (14, -45), (67, -45), (81, 12), (81, 67), (18, 67), (-46, 67), (-109, 67), (-109, 14)]:
        p = g(x, y, 1.5); hx, hy = (x+(1.2 if x > 0 else -1.2), y) if y in (12, 14) else (x, y+(1.2 if y > 60 else -1.2)); zg = round(grade(hx, hy), 2); r("water", [p, (hx, hy, p[2]), (hx, hy, zg)], .075, 1); n.eq("water", (hx, hy, zg), "IfcFireSuppressionTerminal", "Fire hydrant", [cyl(0, 0, 0, .75, .12, 8), cyl(0, 0, .75, .85, .16, 8)], "hydrant", "FIREHYDRANT", 0., o=(hx, hy, zg), ph=1); n.hyd.append((hx, hy))
    # sewer to the street, 0.6 percent, manholes at bends and every 60 m
    IN0 = -2.48; n.mh = []; sx = [-91.5, -118, -152, SX0]; inv = lambda x: round(IN0-.006*(-91.5-x), 2); r("drain", [(x, 33.7, inv(x)) for x in sx], .075, 1); n.sew = [(x, inv(x), grade(x, 33.7)) for x in sx]
    for x in sx[1:]: n.eq("drain", (x, 33.7, inv(x)), "IfcDistributionChamberElement", "Sewer manhole", [cyl(0, 0, inv(x)-.25, grade(x, 33.7)+.02, .6, 12)], "manhole", "MANHOLE", .6, o=(x, 33.7, 0), ph=1); n.mh.append((x, 33.7))
    # domestic service: meter at the lane, then to the plant room
    zt = g(-109, 39.6, 1.5); r("water", [min(W1, key=lambda p: abs(p[0]+109)+abs(p[1]-39.6)), (-105.4, min(W1, key=lambda p: abs(p[0]+109)+abs(p[1]-39.6))[1], zt[2]), (-105.4, 39.6, zt[2]), (-105.4, 39.6, -1.87), (-91.5, 39.6, -1.87)], .05, 1)
    # power and data along the north lane
    pw = main("power", [(SX0, 65.2), (-10.5, 65.2), (-10.5, 34.0)], 1.0, (.3, .15)); r("power", [pw[-1], (-13.4, 34.0, pw[-1][2]), (-13.4, 34.0, -.1)] if 0 else [pw[-1], (-12.6, 34.0, pw[-1][2])], (.3, .15), 1); main("alarm", [(SX0, 64.6), (-11.1, 64.6), (-11.1, 38.0)], 1.0, (.12, .1))
    # storm: overflow from the three rain stores and inlets in the parking aisles, all to the pond
    ins = []
    for i, y in enumerate(ROWS):
        yc = y-MOD/2; xs = [44, 4, -36, -76, -114]; dz = lambda x: round(min(grade(x, yc)-1.0, -1.25-.004*(44-x)-.05*i), 2); P = [(x, yc, dz(x)) for x in xs]
        for k in range(1, len(P)): P[k] = (*P[k][:2], round(min(P[k][2], P[k-1][2]-.1), 2))
        r("storm", P+[(-139.0, yc if yc > -128 else -120, round(P[-1][2]-.15, 2))], .19, 1)
        for p in P: n.eq("storm", p, "IfcWasteTerminal", "Storm inlet", [bx(-.45, -.45, p[2]-.3, .45, .45, grade(p[0], yc)+.06)], "manhole", "GULLYSUMP", .45, o=(p[0], yc, 0), ph=1); ins.append(p)
    ov = [(-83, 20.4, -1.15), (-112.5, 20.4, -1.35), (-112.5, -20.4, -2.05), (-112.5, -52.5, -2.5), (-150, -52.5, -2.6), (-150, -69.5, -2.7)]; r("storm", ov, .19, 1); r("storm", [(-83, -20.4, -1.95), (-112.5, -20.4, -2.05)], .15, 1); n.ins = ins
    # lights: posts round the lanes and between the parking rows
    PO = [(x, -32.2) for x in (-88, 45)]+[(x, 55.2) for x in range(-90, 70, 32) if not (8 < x < 58)]+[(69.2, y) for y in (-20, 10, 40)]+[(-97.2, y) for y in (-24, 24)]; PK = [(x, y) for y in (ROWS[0], ROWS[0]-MOD, ROWS[1]-MOD, ROWS[2]-MOD) for x in (-110, -78, -34, 8, 42)]; n.poles = PO+PK
    for x, y in n.poles: z = grade(x, y); a("IfcLightFixture", "Lane light, 5 m" if (x, y) in PO else "Parking light, 7 m", [cyl(0, 0, z-.8, z+(5 if (x, y) in PO else 7), .07, 6), bx(-.35, -.2, z+(5 if (x, y) in PO else 7), .35, .2, z+(5.12 if (x, y) in PO else 7.12))], "pole", 8, (x, y, 0), kd="POINTSOURCE")
    import random; R = random.Random(9); tr = [frustum([(.22*math.cos(t), .22*math.sin(t)) for t in np.linspace(0, 6.283, 7)[:-1]], 0, 2.2, .8)]; cr_ = [frustum([(2.4*math.cos(t), 2.4*math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], 2.2, 4, 1.4), frustum([(3.4*math.cos(t), 3.4*math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], 4, 6.8, .5)]; wires = unary_union([LineString([q[:2], p[:2]]) for _, q, p, *_ in n.E if math.dist(q[:2], p[:2]) > .05]).buffer(3); n.trees = 0
    for x in np.arange(SX0+8, SX1-4, 13):
        for y in np.arange(SY0+6, SY1, 13):
            x_, y_ = x+R.uniform(-4, 4), y+R.uniform(-4, 4); p = Point(x_, y_)
            if p.distance(pave) > 3 and not core.buffer(4).contains(p) and not POND.buffer(2).contains(p) and site.buffer(-3).contains(p) and not wires.contains(p) and not sbox(8, 40, 70, 58).contains(p): z = grade(x_, y_); a("IfcGeographicElement", "Live oak", tr, "trunk", 8, (x_, y_, z)); a("IfcGeographicElement", "Live oak crown", cr_, "tree", 8, (x_, y_, z)); n.trees += 1
    n.close(); N_ = M.close("docs/ifc/voussoir-grounds.ifc", "Voussoir, the grounds"); A_ = site.area
    cut = fill = 0.
    for x in np.arange(SX0+2, SX1, 4):
        for y in np.arange(SY0+2, SY1, 4): d = grade(x, y)-natural(x, y); fill += max(d, 0)*16; cut += max(-d, 0)*16
    roofs = 3560+620; imp = pave.area+roofs+27*16; vol = sum(max(0, natural(x, y)*0+(-1.9)-grade(x, y))*4 for x in np.arange(-181, -138, 2) for y in np.arange(-129, -66, 2))          # the pond must hold 110 mm of rain off everything paved or roofed
    n.J = dict(parts=N_, acres=A_/4046.86, area=A_, pave=pave.area, lanes=lanes.area, lot=lot.area+acc.area, impervious=imp, share=imp/A_, stalls=len(S_)+len(ACC), accessible=len(ACC), cut=cut, fill=fill, pond=vol, need=imp*.11, length=n.len, count=n.count, poles=len(n.poles), trees=n.trees, pieces=n.parts(), hydrants=len(n.hyd), sewer=n.sew); return n
