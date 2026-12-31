"""Building systems. Every pipe, duct and cable is an edge between two points. Points that meet become fittings, so each system is one connected network."""
import json, pathlib
from shapely.geometry import LineString
from .build import *
SYS = dict(heat=("Heating water", "HEATING"), geo=("Ground loop", "HEATING"), air=("Supply air", "VENTILATION"), exhaust=("Lantern exhaust", "EXHAUST"), mist=("Water mist and hose", "FIREPROTECTION"), power=("Power and light", "ELECTRICAL"), alarm=("Fire alarm and voice", "SIGNAL"), water=("Cold water", "DOMESTICCOLDWATER"), sprk=("Sprinklers", "FIREPROTECTION"), vent=("Support building fresh air", "VENTILATION"), ext=("Support building extract", "EXHAUST"), drain=("Drainage", "DRAINAGE"), storm=("Rainwater", "STORMWATER"), bolt=("Lightning protection", "EARTHING"))
COLOR.update(vent="4aa8c9", ext="7fc4d8", heat="d9482b", geo="b5651d", air="4aa8c9", exhaust="7fc4d8", mist="c8102e", sprk="e8505b", power="e0a800", alarm="7b3fb5", water="2a6fd6", drain="6b5a3a", storm="2f8f83", bolt="3fae49", trench="b3ada0", support="ded5c4", equip="8fa3ad", sleeve="ff66cc", lamp="ffd95a", loop="e8765c")
MATERIAL.update(vent="Galvanized steel, insulated", ext="Galvanized steel", heat="Steel, insulated", geo="Polyethylene", air="Galvanized steel, insulated", exhaust="Galvanized steel", mist="Stainless steel", sprk="Steel", power="Copper in steel conduit", alarm="Copper in steel conduit, fire rated", water="Copper", drain="Cast iron", storm="Cast iron and lead", bolt="Copper", trench="Reinforced concrete", support="Outline only", loop="Cross-linked polyethylene")
COLOR["space"] = "ffffff"
Z = dict(air=-1.0, power=-1.45, alarm=-1.58, mist=-1.73, water=-1.87, heatF=-2.03, heatR=-2.26, drain=-2.48); OFF = dict(air=.30, power=-.55, alarm=-.55, mist=-.65, water=-.45, heatF=-.62, heatR=-.62, drain=-.62)
SZ = dict(air=(.9, .7), power=(.32, .07), alarm=(.2, .07), mist=.05, water=.03, heatF=.08, heatR=.08, drain=.06)
YT0, XL, XP = 10.4, 10.4, -34.4                  # centre lines: aisle trenches, cross trenches, trench to the plant
SEG = dict(vent=("IfcDuctSegment", "RIGIDSEGMENT", "IfcDuctFitting"), ext=("IfcDuctSegment", "RIGIDSEGMENT", "IfcDuctFitting"), air=("IfcDuctSegment", "RIGIDSEGMENT", "IfcDuctFitting"), exhaust=("IfcDuctSegment", "RIGIDSEGMENT", "IfcDuctFitting"), power=("IfcCableCarrierSegment", "CONDUITSEGMENT", "IfcCableCarrierFitting"), alarm=("IfcCableCarrierSegment", "CONDUITSEGMENT", "IfcCableCarrierFitting"), bolt=("IfcCableSegment", "CONDUCTORSEGMENT", "IfcCableFitting"))
def region(x, y, z):
    if z > 36: return 7
    if (y >= 24 and -92 < x < -13) or (z < -.9 and abs(y) < 11.6): return 2                # the plant and its mains must work when the choir opens
    if x > X0: return 2
    if abs(x) <= X0: return 3
    return 4 if x > -31.4 else 5 if x > -55.4 else 6
class Net:
    def __init__(s, c): s.c, s.M = c, c.M; s.E = []; s.Q = {}; s.len = {}; s.count = {}; s.els = {}; s.links = []; s.inc = {}; s.reg = region; s.links_ = []; s.items = []; s.lenp = {}; s.cntp = {}
    def k(s, sy, p): return (sy, *(round(float(v), 2)+0. for v in p))
    def run(s, sy, pts, size, ph=None, z0=None):
        for a, b in zip(pts, pts[1:]):
            if np.linalg.norm(np.array(a, float)-np.array(b, float)) > .02: s.E.append((sy, tuple(a), tuple(b), size, ph))
    def eq(s, sy, p, cls, name, q, tag="equip", kind=None, trim=0., typ=None, o=(0, 0, 0), X=(1, 0, 0), more=(), ph=None):
        """Equipment that ends or joins a run at p, and at any other (system, point) in more."""
        ph = ph or s.reg(*p); st = s.c.S["G"] if p[2] < -.01 else s.c.st(p[2]); e = s.M.add(st, cls, name, q, tag, ph, 8, o, X, kind=kind, typ=typ); s.els.setdefault(sy, []).append(e); s.count[name] = s.count.get(name, 0)+1; s.items.append((name, sy, p, tuple(o))); q_ = f"{name}|{ph}"; s.cntp[q_] = s.cntp.get(q_, 0)+1
        for y, r in ((sy, p), *more): s.Q[s.k(y, r)] = (e, trim)
        for y in {m[0] for m in more}-{sy}: s.els.setdefault(y, []).append(e)
        return e
    def port(s, e, p, flow="SOURCEANDSINK"):
        m = s.M.m; q = m.create_entity("IfcDistributionPort", GlobalId=s.M.gid("port"), Name="Port", FlowDirection=flow, ObjectPlacement=m.create_entity("IfcLocalPlacement", s.c.S["G"].ObjectPlacement, m.create_entity("IfcAxis2Placement3D", s.M.pt(*p), None, None))); s.nest.setdefault(e.id(), (e, []))[1].append(q); return q
    def close(s):
        m = s.M.m; s.nest = {}
        for i, (sy, a, b, *_) in enumerate(s.E):
            for p in (a, b): s.inc.setdefault(s.k(sy, p), []).append(i)
        half = lambda z: max(z)/2 if isinstance(z, tuple) else z; fit = {}
        for k, L in s.inc.items():
            sy, *p = k
            if k in s.Q: fit[k] = s.Q[k]; continue
            if len(L) < 2: fit[k] = (None, 0.); continue
            if sy in ("vent", "ext"):                          # a duct box that is just as big as the ducts that meet in it
                t = np.full(3, .06)
                for i in L: d = np.abs(np.array(s.E[i][2], float)-s.E[i][1]); a_ = int(d.argmax()); w, h = s.E[i][3]; q = [(0, h/2, w/2)[j] for j in range(3)] if 0 else [w/2, w/2, h/2] if a_ < 2 else [w/2, h/2, 0]; q[a_] = 0; t = np.maximum(t, np.array(q)+.01*(np.array(q) > 0))
                e = s.M.add(s.c.S["G"] if p[2] < -.01 else s.c.st(p[2]), "IfcDuctFitting", SYS[sy][0]+" joint", bx(*-t, *t), sy, s.reg(*p), 8, p, kind="JUNCTION" if len(L) > 2 else None); s.els.setdefault(sy, []).append(e); fit[k] = (e, t); continue
            sz = max((s.E[i][3] for i in L), key=half); t = half(sz)*(3.4 if sy == "bolt" else 1.25)+.004; ph = s.reg(*p); box = isinstance(sz, tuple); tz = sz[1]/2*1.1 if box else t
            vert = any(abs(s.E[i][1][2]-s.E[i][2][2]) > .03 for i in L); tz = max(tz, t) if vert and box and sy in ("power", "alarm") else tz
            e = s.M.add(s.c.S["G"] if p[2] < -.01 else s.c.st(p[2]), SEG.get(sy, (0, 0, "IfcPipeFitting"))[2], SYS[sy][0]+" joint", bx(-t, -t, -tz, t, t, tz), sy, ph, 8, p, kind="JUNCTION" if len(L) > 2 and sy not in ("power", "alarm") else None); s.els.setdefault(sy, []).append(e); fit[k] = (e, t)
        for sy, a, b, sz, ph in s.E:
            A, B_ = np.array(a, float), np.array(b, float); d = B_-A; n = np.linalg.norm(d); d /= n; (ea, ta), (eb, tb) = fit[s.k(sy, a)], fit[s.k(sy, b)]; ta, tb = (float(np.abs(d)@t) if isinstance(t, np.ndarray) else t for t in (ta, tb)); ta, tb = ta+.001*(ta > 0), tb+.001*(tb > 0)
            if n-ta-tb < .01: 
                if ea and eb: s.links.append((s.port(ea, a), s.port(eb, b)))
                continue
            P, L_ = A+d*ta, n-ta-tb; X = np.cross(UP, d); X = np.array((1., 0, 0)) if np.linalg.norm(X) < 1e-6 else X; sh = ext(sbox(-sz[0]/2, -sz[1]/2, sz[0]/2, sz[1]/2), (0, 0, 0), (0, 0, 1), L_, (1, 0, 0)) if isinstance(sz, tuple) else cyl(0, 0, 0, L_, sz, 8); cls, kd, _ = SEG.get(sy, ("IfcPipeSegment", "RIGIDSEGMENT", 0)); mid = (A+B_)/2
            if isinstance(sz, tuple) and abs(d[2]) < .9: Zx = nrm(X)
            else: Zx = nrm(X)
            e = s.M.add(s.c.S["G"] if min(a[2], b[2]) < -.01 else s.c.st(min(a[2], b[2])), cls, SYS[sy][0]+(" duct" if sy in ("air", "exhaust", "vent", "ext") else " conductor" if sy == "bolt" else " conduit" if sy in ("power", "alarm") else " pipe"), sh, sy, ph or s.reg(*mid), 8, P, Zx, d, kind=kd); s.els.setdefault(sy, []).append(e); s.len[sy] = s.len.get(sy, 0)+n; q_ = f"{sy}|{ph or s.reg(*mid)}"; s.lenp[q_] = s.lenp.get(q_, 0)+n
            for en, p, q in ((ea, a, P), (eb, b, P+d*L_)):
                if en: s.links.append((s.port(en, p), s.port(e, q)))
        for e, l, p in s.links_: s.links.append((s.port(e, p), s.port(l, p)))
        for i, (e, ps) in enumerate(s.nest.values()): m.create_entity("IfcRelNests", GlobalId=s.M.gid("nest"), RelatingObject=e, RelatedObjects=ps)
        for a, b in s.links: m.create_entity("IfcRelConnectsPorts", GlobalId=s.M.gid("link"), RelatingPort=a, RelatedPort=b)
        for sy, els in s.els.items():
            y = m.create_entity("IfcDistributionSystem", GlobalId=s.M.gid("sys"), Name=SYS[sy][0], PredefinedType=SYS[sy][1]); u = list({e.id(): e for e in els}.values()); m.create_entity("IfcRelAssignsToGroup", GlobalId=s.M.gid("grp"), RelatedObjects=u, RelatingGroup=y); m.create_entity("IfcRelServicesBuildings", GlobalId=s.M.gid("srv"), RelatingSystem=y, RelatedBuildings=[s.M.bld])
    def parts(s):
        """Number of separate pieces in each system. One means everything is joined up."""
        out = {}
        for sy in {e[0] for e in s.E}:
            par = {}
            def f(x):
                while par.setdefault(x, x) != x: x = par[x]
                return x
            for e in s.E:
                if e[0] == sy: par[f(s.k(sy, e[1]))] = f(s.k(sy, e[2]))
            eqs = {}
            for k, (e, _) in s.Q.items():
                if k[0] == sy: par.setdefault(k, k); eqs.setdefault(e.id(), []).append(k)
            for L in eqs.values(): [par.__setitem__(f(a), f(L[0])) for a in L]
            out[sy] = len({f(x) for x in par})
        return out
def trench_shape(): return unary_union([sbox(-61.2, k*YT0-.95, 30.6, k*YT0+.95) for k in (1, -1)]+[sbox(x-.95, -YT0, x+.95, YT0) for x in (XL, -XL)]+[sbox(-.95, *sorted((k*YT0, k*24.1))[:1], .95, sorted((k*YT0, k*24.1))[1]) for k in (1, -1)]+[sbox(XP-.95, YT0, XP+.95, 24.0)])
def install(c):
    n = Net(c); M = c.M; r = n.run; G = c.S["G"]; key = lambda q: "heat" if q[:4] == "heat" else q; T_ = trench_shape(); IN_ = T_.buffer(-.15, join_style=2)
    for nm, P, a, b in (("Trench base", T_, -2.9, -2.75), ("Trench walls", T_.difference(IN_), -2.75, -.66), ("Trench cover", T_, -.66, -.53)): M.add(G, "IfcSlab" if nm != "Trench walls" else "IfcWall", nm, parts(P, lambda g: plan(g, a, b)), "trench", 1, 3, kind="BASESLAB" if nm == "Trench base" else "FLOOR" if nm == "Trench cover" else "SOLIDWALL")
    al = lambda q, k: k*(YT0+OFF[q]); BAY = [-(X0+(i+.5)*B) for i in range(8)]+[X0+(i+.5)*B for i in range(4)]; hx = lambda m: m+(2.0 if m > 0 else -2.0) if abs(m) == XL else m; ax = lambda m: m+2.2 if m == XP else m+(1.6 if m > 0 else -1.6) if abs(m) == XL else m; RX_ = dict(mist=8.55, power=8.78, alarm=9.0); RY = 7.8
    # ------------------------------------------------ mains in the trenches
    for q in Z:
        sy = key(q); z = Z[q]; o = OFF[q]
        for k in (1, -1):
            xs = {-60.6+o, -XL+o, XL+o, o, 29.6}
            if k > 0: xs |= {XP+o}
            if q == "heatF": xs |= {hx(m)-.3 for m in BAY}|{-3.3, 29.0}
            if q == "heatR": xs |= {hx(m)+.3 for m in BAY}|{-2.7, 29.6}
            if q == "air": xs |= {ax(m) for m in BAY}|{-3., 4.}
            if q in RX_: xs |= {-RX_[q], RX_[q]}
            if q == "water": xs = {XP+o, -51.0} if k > 0 else set()
            if q == "drain": xs = {XP+o, -51.7, 30.1} if k > 0 else set()
            xs = sorted(xs)
            if q in ("heatF", "heatR"): xs = [x for x in xs if x > -58.5]            # the last nave bay is the end of the heating run
            if xs: r(sy, [(x, al(q, k), z) for x in xs], SZ[q])
            if q in ("water", "drain"): continue
            r(sy, [(o, al(q, k), z), *[(o, k*y, z) for y in {"heatF": (16.1, 22.1), "heatR": (16.7, 22.7), "air": (16.4, 22.4), "mist": (22.0,), "power": (20.0,), "alarm": (24.0-.35,)}[q]]], SZ[q])
        if q in ("water", "drain"): pass
        else:
            for x in (XL, -XL): r(sy, [(x+o, al(q, 1), z), (x+o, al(q, -1), z)], SZ[q])
        r(sy, [(XP+o, al(q, 1), z), (XP+o, 24.0, z)], SZ[q])
    # ------------------------------------------------ floor heating: one manifold a bay
    def serp(P, st, pitch=.3):
        x0, y0, x1, y1 = P.bounds; L = [st]; fl = False
        for y in np.arange(y0+.05, y1, pitch):
            c_ = P.intersection(LineString([(x0-1, y), (x1+1, y)]))
            if c_.is_empty or c_.length < .5: continue
            a, b = c_.bounds[0], c_.bounds[2]; L += [(b, y), (a, y)] if fl else [(a, y), (b, y)]; fl = not fl
        return LineString(L)
    n.loop = 0.
    def heat(mx, my, zone, dx=1, along="x"):
        f, g = ((mx-.3, my), (mx+.3, my)) if along == "x" else ((mx, my-.3), (mx, my+.3)); pf, pg = (*f, -.42), (*g, -.42); e = n.eq("heat", pf, "IfcDistributionChamberElement", "Heating manifold", bx(-.45, -.12, -.42, .45, .12, -.31) if along == "x" else bx(-.12, -.45, -.42, .12, .45, -.31), "heat", "USERDEFINED", typ="Manifold", o=(mx, my, 0), more=(("heat", pg),))
        for i, P in enumerate(zone):
            st = (mx-.3+.2*i, my) if along == "x" else (mx, my-.3+.2*i); L = serp(P, st); C_ = list(L.coords); rib = lambda c: max(getattr(q := LineString(c).buffer(.012, cap_style=2, join_style=2), "geoms", [q]), key=lambda t: t.area).simplify(.002); zl = -.165-.03*i; a, b = C_[0], C_[1]; l = M.add(G, "IfcPipeSegment", "Floor heating loop", [plan(rib(C_[1:]), -.12, -.096), plan(rib([a, b]), zl, zl+.024), cyl(a[0], a[1], -.31, zl, .012, 6), cyl(b[0], b[1], zl+.024, -.12, .012, 6)], "loop", region(mx, my, 0), 8, kind="FLEXIBLESEGMENT"); n.els["heat"].append(l); n.loop += L.length; n.links_.append((e, l, (*a, -.31)))
        return pf, pg
    for m in BAY+[-3.]:
        for k in (1, -1):
            x = hx(m) if m != -3. else -3.; a, b = (m-2.9, m+2.9) if m != -3. else (-5.6, 5.6); zone = [sbox(a, min(k*.2, k*5.6), b, max(k*.2, k*5.6)), sbox(a, min(k*7.9, k*12.55), b, max(k*7.9, k*12.55)) if m != -3. else sbox(-5.6, min(k*9.6, k*12.55), 5.6, max(k*9.6, k*12.55))]; pf, pg = heat(x, k*9.25, zone)
            r("heat", [(x-.3, al("heatF", k), Z["heatF"]), (x-.3, k*9.25, Z["heatF"]), pf], .02); r("heat", [(x+.3, al("heatR", k), Z["heatR"]), (x+.3, k*9.25, Z["heatR"]), pg], .02)
    hd = lambda r_: Polygon([(XE+r_*math.cos(math.pi/2-j*PA), r_*math.sin(math.pi/2-j*PA)) for j in range(APSE+1)])
    for k in (1, -1):
        half = sbox(XE, min(0, k*40), 60, max(0, k*40)); am = hd(OUT-.4).difference(hd(IN+.6)).intersection(half); quads = [am.intersection(sbox(XE, min(k*a, k*b), 60, max(k*a, k*b))) for a, b in ((.1, 4.), (4., 9.), (9., 13.2))]; q_ = [max(getattr(p, "geoms", [p]), key=lambda t: t.area) for p in quads if not p.is_empty]; ap = hd(H-.5).intersection(half); pf, pg = heat(29.3, k*9.25, q_+[ap]); r("heat", [(29.0, al("heatF", k), Z["heatF"]), (29.0, k*9.25, Z["heatF"]), pf], .02); r("heat", [(29.6, al("heatR", k), Z["heatR"]), (29.6, k*9.25, Z["heatR"]), pg], .02)
        for y in (16.4, 22.4):
            pf, pg = heat(-1.15, k*y, [sbox(-5.6, min(k*(y-2.8), k*(y+2.7)), 5.0, max(k*(y-2.8), k*(y+2.7)))], along="y"); a, b = (pf, pg) if k > 0 else (pg, pf); r("heat", [(OFF["heatF"], k*(y-.3), Z["heatF"]), (-1.15, k*(y-.3), Z["heatF"]), a], .02); r("heat", [(OFF["heatR"], k*(y+.3), Z["heatR"]), (-1.15, k*(y+.3), Z["heatR"]), b], .02)
    # ------------------------------------------------ air: floor grilles, fans above the lantern vault
    gr = lambda p, X=(1, 0, 0): n.eq("air", p, "IfcAirTerminal", "Floor grille", bx(-.6, -.15, -.10, .6, .15, 0.0), "air", "GRILLE", o=(p[0], p[1], 0), X=X)
    for k in (1, -1):
        for m in [ax(m) for m in BAY]+[-3., 4., 29.6]: r("air", [(m, al("air", k), -1.0), (m, k*12.9, -1.0), (m, k*12.9, -.10)], (.4, .25)); gr((m, k*12.9, -.10))
        for y in (16.4, 22.4): r("air", [(OFF["air"], k*y, -1.0), (5.3, k*y, -1.0), (5.3, k*y, -.10)], (.25, .25)); gr((5.3, k*y, -.10), (0, 1, 0))
    n.eq("exhaust", (0, 0, 47.35), "IfcDuctFitting", "Exhaust plenum over the open boss", bx(-.45, -.45, 46.95, .45, .45, 47.75), "exhaust", "JUNCTION", .45)
    for x, y in ((3, 0), (-3, 0), (0, 3), (0, -3)): r("exhaust", [(0, 0, 47.35), (x, y, 47.35)], (.6, .6)); n.eq("exhaust", (x, y, 47.35), "IfcFan", "Lantern exhaust fan", bx(-.5, -.5, -.42, .5, .5, .42), "equip", "PROPELLORAXIAL", .5, o=(x, y, 47.35))
    # ------------------------------------------------ risers in the four outside corners of the crossing, then the roof spaces
    for sx in (1, -1):
        for k in (1, -1):
            pA, pT = (2 if sx > 0 else 4), 3
            for q in ("mist", "power", "alarm"):
                x = sx*RX_[q]; z = dict(mist=25.15, power=25.3, alarm=25.42)[q]; sz = dict(mist=.05, power=.03, alarm=.03)[q]; mid = [] if q == "mist" else [(x, k*RY, dict(power=13.9, alarm=14.25)[q])]; r(q, [(x, al(q, k), Z[q]), (x, k*RY, Z[q]), *mid, (x, k*RY, z)], sz)
                y1 = dict(mist=1.0, power=.5, alarm=.35)[q]
                if q == "mist":
                    r(q, [(x, k*RY, z), (x, k*5.5, z), (x, k*5.5, 26.0), (x, k*y1, 26.0)], sz, pA); r(q, [(x, k*RY, z), (sx*5.2, k*RY, z), (sx*5.2, k*RY, 26.0), (sx*1.0, k*RY, 26.0)], sz, pT)
                if q == "power" and k < 0: r(q, [(x, k*RY, z), (x, k*5.5, z), (x, k*5.5, 26.2), (x, k*y1, 26.2)], sz, pA)
                if q == "power" and sx < 0: r(q, [(x, k*RY, z), (-5.5, k*RY, z), (-5.5, k*RY, 26.2), (-.5, k*RY, 26.2)], sz, pT)
                if q == "alarm" and k > 0: r(q, [(x, k*RY, z), (x, k*5.2, z), (x, k*5.2, 26.2), (x, k*y1, 26.2), (x, k*y1, 33.5)], sz, pA)
                if q == "alarm" and sx > 0: r(q, [(x, k*RY, z), (5.5, k*RY, z), (5.5, k*RY, 26.2), (.35, k*RY, 26.2), (.35, k*RY, 33.5)], sz, pT)
            M.add(c.S["C"], "IfcCovering", "Lead riser casing", bx(-.05, -.02, 17.4, 0, .02, 25.4) if 0 else [plan(sbox(*sorted((sx*7.42, sx*9.25)), max(k*8.06, k*8.1)) if 0 else sbox(min(sx*7.42, sx*9.25), min(k*8.06, k*8.1), max(sx*7.42, sx*9.25), max(k*8.06, k*8.1)), 17.4, 25.4), plan(sbox(min(sx*9.21, sx*9.25), min(k*7.42, k*8.06), max(sx*9.21, sx*9.25), max(k*7.42, k*8.06)), 17.4, 25.4)], "lead", pA, 8, kind="CLADDING")
            # mist along the nave or choir roof and the transept roof
            head = lambda p, ph: n.eq("mist", p, "IfcFireSuppressionTerminal", "Mist head", bx(-.05, -.05, -.05, .05, .05, .05), "mist", "SPRINKLER", .05, o=p, ph=ph)
            end = 31.4 if sx > 0 else 58.4; bs = [X0+3*j for j in range(1, int((end-X0)/3)+1)]; r("mist", [(sx*8.55, k*1.0, 26.0), *[(sx*b, k*1.0, 26.0) for b in bs if b != 31.4 or sx < 0], *([(31.4, k*1.0, 26.0)] if sx > 0 else [])], .04)
            for b in bs: w = 5.0 if b > 55.3 and sx < 0 else 5.7; zz = lambda y: 26.60+(5.7-y)*1.277; r("mist", [(sx*b, k*1.0, 26.0), (sx*b, k*w, 26.0), (sx*b, k*w, zz(w)), (sx*b, k*3.45, zz(3.45)), (sx*b, k*1.2, zz(1.2))], .02); [head((sx*b, k*y, zz(y)), region(sx*b, 0, 26)) for y in (w, 3.45, 1.2)]
            bt = [IN+3*j for j in range(1, 6)]; r("mist", [(sx*1.0, k*RY, 26.0), *[(sx*1.0, k*b, 26.0) for b in bt]], .04)
            for b in bt: zz = lambda y: 26.60+(5.7-y)*1.277; r("mist", [(sx*1.0, k*b, 26.0), (sx*5.7, k*b, 26.0), (sx*5.7, k*b, zz(5.7)), (sx*3.45, k*b, zz(3.45)), (sx*1.2, k*b, zz(1.2))], .02); [head((sx*y, k*b, zz(y)), 3) for y in (5.7, 3.45, 1.2)]
    r("mist", [(XE, 1.0, 26.0), (XE, 0, 26.0), (XE, -1.0, 26.0)], .04); n.eq("mist", (XE, 0, 26.0), "IfcPipeFitting", "Mist distribution header", bx(-.24, -.24, -.06, .24, .24, .06), "mist", "JUNCTION", .24, o=(XE, 0, 26.0))
    for j in range(APSE): t = math.pi/2-(j+.5)*PA; p = (XE+5.2*math.cos(t), 5.2*math.sin(t), 26.3); r("mist", [(XE, 0, 26.0), p], .02); head(p, 2)
    # spire: mist up one hollow corner of the tower, power up the opposite one
    r("mist", [(-8.55, 5.5, 26.0), (-8.55, 6.7, 26.0), (-6.7, 6.7, 26.0), (-6.7, 6.7, 47.6), (-.62, .62, 47.6), *[(-.62, .62, z) for z in (52., 58., 64., 70., 75.)]], .035, 7); [head((-.62, .62, z), 7) for z in (52., 58., 64., 70., 75.)]
    r("power", [(8.78, -5.5, 26.2), (8.78, -6.7, 26.2), (6.7, -6.7, 26.2), (6.7, -6.7, 47.75), (2.2, -2.2, 47.75)], .03, 7); n.eq("power", (2.2, -2.2, 47.75), "IfcElectricDistributionBoard", "Tower panel", bx(1.9, -2.5, 47.55, 2.5, -1.9, 47.98), "equip", "DISTRIBUTIONBOARD", .3)
    # ------------------------------------------------ light, voice and smoke detection
    lamp = lambda p, q, nm, ph=None: n.eq("power", p, "IfcLightFixture", nm, q, "lamp", "DIRECTIONSOURCE", 0., o=p, ph=ph)
    for k in (1, -1):
        for sx, L in ((-1, [-m for m in BAY if m < 0]), (1, [m for m in BAY if m > 0])):
            for q, y, z, nm in (("power", 8.2, 13.9, "Triforium floodlight"), ("alarm", 8.45, 14.25, "Speaker and strobe")):
                x0 = RX_[q]; pts = sorted(m+(0 if q == "power" else 1.5) for m in L); r(q, [(sx*x0, k*RY, z), (sx*x0, k*y, z), *[(sx*x, k*y, z) for x in pts]], .02)
                for x in pts:
                    r(q, [(sx*x, k*y, z), (sx*x, k*7.85, z)], .012); b = bx(-.2, -.2, -.15, .2, .2, .15); p = (sx*x, k*7.85, z); lamp(p, bx(-.2, *sorted((0, -k*.36)), -.15, .2, .15) if 0 else bx(-.2, min(0, -k*.36), -.15, .2, max(0, -k*.36), .15), nm) if q == "power" else n.eq("alarm", p, "IfcAlarm", nm, bx(-.15, min(0, -k*.3), -.2, .15, max(0, -k*.3), .2), "alarm", "BELL", 0., o=p)
        # apse, along the ring behind the triforium
        a0 = X0+3.5*B; q0 = [(a0, k*8.2, 13.9)]+[(XE+8.6*math.cos(math.pi/2-j*PA/2), k*8.6*math.sin(math.pi/2-j*PA/2), 13.9) for j in range(0, 8 if k > 0 else 6)]; r("power", q0, .02)
        for j in ((1, 3, 5, 7) if k > 0 else (1, 3, 5)): t = math.pi/2-j*PA/2; u = np.array((math.cos(t), k*math.sin(t), 0)); p = np.array((XE, 0, 13.9))+u*8.6; e = np.array((XE, 0, 13.9))+u*7.9; r("power", [p, e], .012); n.eq("power", tuple(e), "IfcLightFixture", "Triforium floodlight", bx(-.36, -.2, -.15, 0, .2, .15), "lamp", "DIRECTIONSOURCE", 0., o=tuple(e), X=u)
    drop = lambda x, y, dx, dy, z, ph: (r("power", [(x+dx, y+dy, z), (x+dx, y+dy, 25.15), (x+dx*.4, y+dy*.4, 25.15)], .012, ph), n.eq("power", (x+dx*.4, y+dy*.4, 25.15), "IfcLightFixture", "Downlight over a boss", bx(-.2, -.2, -.2, .2, .2, .2), "lamp", "DIRECTIONSOURCE", 0., o=(x, y, 25.15), ph=ph))
    for sx in (1, -1):
        L = sorted(abs(m) for m in BAY if m*sx > 0)+([59.8] if sx < 0 else []); r("power", [(sx*8.78, -.5, 26.2), *[(sx*m, -.5, 26.2) for m in L]], .02); [drop(sx*m, 0, 0, -.5, 26.2, region(sx*m, 0, 25)) for m in L]
        w = [10.95+3*j for j in range(16 if sx < 0 else 7)]; r("alarm", [(sx*9.0, .35, 33.5), *[(sx*x, .35, 33.5) for x in w]], .0125); [n.eq("alarm", (sx*x, .35, 33.5), "IfcSensor", "Smoke sampling point", bx(-.04, -.04, -.04, .04, .04, .04), "alarm", "SMOKESENSOR", .04, o=(sx*x, .35, 33.5), ph=region(sx*x, 0, 30)) for x in w]
        n.eq("alarm", (sx*9.0, .35, 26.2), "IfcSensor", "Heat camera", bx(-.12, -.12, -.12, .12, .12, .12), "alarm", "HEATSENSOR", .12, o=(sx*9.0, .35, 26.2), ph=region(sx*9, 0, 26))
        k = sx; r("power", [(-.5, k*RY, 26.2), *[(-.5, k*y, 26.2) for y in (10.4, 16.4, 22.4)]], .02); [drop(0, k*y, -.5, 0, 26.2, 3) for y in (10.4, 16.4, 22.4)]
        w = [10.95+3*j for j in range(5)]; r("alarm", [(.35, k*RY, 33.5), *[(.35, k*y, 33.5) for y in w]], .0125); [n.eq("alarm", (.35, k*y, 33.5), "IfcSensor", "Smoke sampling point", bx(-.04, -.04, -.04, .04, .04, .04), "alarm", "SMOKESENSOR", .04, o=(.35, k*y, 33.5), ph=3) for y in w]
    # ------------------------------------------------ at the doors: alarm stations, hose reels
    for k in (1, -1):
        r("alarm", [(-60.6+OFF["alarm"], al("alarm", k), Z["alarm"]), (-60.6+OFF["alarm"], k*3.1, Z["alarm"]), (-62.5, k*3.1, Z["alarm"]), (-62.5, k*3.1, 1.25)], .02); n.eq("alarm", (-62.5, k*3.1, 1.25), "IfcUnitaryControlElement" if k > 0 else "IfcAlarm", "Fire command panel" if k > 0 else "Alarm station", bx(-.25, -.35, 0, .1, .35, .8) if k > 0 else bx(-.2, -.1, 0, .1, .1, .2), "alarm", "ALARMPANEL" if k > 0 else "MANUALPULLBOX", 0., o=(-62.5, k*3.1, 1.25))
        r("mist", [(-60.6+OFF["mist"], al("mist", k), Z["mist"]), (-60.6+OFF["mist"], k*4.2, Z["mist"]), (-62.4, k*4.2, Z["mist"]), (-62.4, k*4.2, .9)], .03); n.eq("mist", (-62.4, k*4.2, .9), "IfcFireSuppressionTerminal", "Hose reel", bx(-.3, -.4, 0, .15, .4, .8), "mist", "HOSEREEL", 0., o=(-62.4, k*4.2, .9))
        r("alarm", [(OFF["alarm"], k*23.65, Z["alarm"]), (OFF["alarm"], k*25.0, Z["alarm"]), (2.4, k*25.0, Z["alarm"]), (2.4, k*25.0, 1.25)], .02); n.eq("alarm", (2.4, k*25.0, 1.25), "IfcAlarm", "Alarm station", bx(-.1, min(0, k*.2), 0, .1, max(0, k*.2), .2), "alarm", "MANUALPULLBOX", 0., o=(2.4, k*25.0, 1.25))
        r("mist", [(OFF["mist"], k*22.0, Z["mist"]), (-3.4, k*22.0, Z["mist"]), (-3.4, k*24.9, Z["mist"]), (-3.4, k*24.9, .9)], .03); n.eq("mist", (-3.4, k*24.9, .9), "IfcFireSuppressionTerminal", "Hose reel", bx(-.4, min(0, k*.3), 0, .4, max(0, k*.3), .8), "mist", "HOSEREEL", 0., o=(-3.4, k*24.9, .9))
        for x, nm in ((-60.6+OFF["power"], 1), (29.6, 2)): r("power", [(x, al("power", k), Z["power"]), (x, k*11.8, Z["power"]), (x, k*11.8, .8)], .03) if nm == 1 else None; nm == 1 and n.eq("power", (x, k*11.8, .8), "IfcElectricDistributionBoard", "Lighting and sound panel", bx(-.4, -.15, 0, .4, .15, 1.2), "equip", "DISTRIBUTIONBOARD", 0., o=(x, k*11.8, .8))
    r("water", [(-51.0, al("water", 1), Z["water"]), (-51.0, .3, Z["water"]), (-51.0, .3, -.32)], .015); n.eq("water", (-51.0, .3, -.32), "IfcValve", "Font supply valve", bx(-.06, -.06, 0, .06, .06, .02), "water", "ISOLATING", 0., o=(-51.0, .3, -.32)); r("drain", [(-51.7, al("drain", 1), Z["drain"]), (-51.7, .3, Z["drain"]), (-51.7, .3, -.32)], .04); n.eq("drain", (-51.7, .3, -.32), "IfcWasteTerminal", "Font drain", bx(-.08, -.08, 0, .08, .08, .02), "drain", "FLOORWASTE", 0., o=(-51.7, .3, -.32)); n.eq("drain", (30.1, al("drain", 1), Z["drain"]), "IfcWasteTerminal", "Trench sump", bx(-.15, -.15, -.15, .15, .15, .15), "drain", "FLOORTRAP", .15, o=(30.1, al("drain", 1), Z["drain"]))
    plant(n, r); storm(n, r); bolt(n, r, c)
    n.close()
    f = pathlib.Path(__file__).parent/"sleeves.json"
    n.sleeves = json.loads(f.read_text()) if f.exists() else []
    for i, (what, x0, y0, z0, x1, y1, z1) in enumerate(n.sleeves): M.add(G if z0 < -.01 else c.st(z0), "IfcBuildingElementProxy", f"Opening in {what}", bx(x0, y0, z0, x1, y1, z1), "sleeve", 8, 8, kind="PROVISIONFORVOID")
    c.net = n; return n
BX0, BX1, BY0, BY1 = -52., -17., 24., 41.
def plant(n, r):
    """Plant room under the support building, and the service entries."""
    from . import support; support.shell(n.c)
    L = lambda q, *pts: r(key_(q), [(XP+OFF[q], 24.0, Z[q]), *[(x if x is not None else XP+OFF[q], y, Z[q]) for x, y in pts]], SZ[q]); key_ = lambda q: "heat" if q[:4] == "heat" else q; U = lambda x0, y0, z0, x1, y1, z1: bx(x0, y0, z0, x1, y1, z1)
    L("heatF", (None, 26.5), (-30., 26.5)); L("heatR", (None, 28.2), (-30., 28.2)); n.eq("heat", (-30., 26.5, Z["heatF"]), "IfcTank", "Heat store", U(-30, 25.4, -3.9, -28, 31.4, -1.2), "equip", "STORAGE", more=(("heat", (-30., 28.2, Z["heatR"])), *[("heat", (-28., y, -2.4)) for y in (26.4, 28.4, 30.4)]))
    for y in (26.4, 28.4, 30.4): r("heat", [(-28., y, -2.4), (-26., y, -2.4)], .06); n.eq("heat", (-26., y, -2.4), "IfcUnitaryEquipment", "Ground source heat pump, 140 kW", U(-26, y-.8, -3.9, -24, y+.8, -1.8), "equip", "SPLITSYSTEM", more=(("geo", (-24., y, -2.2)),)); r("geo", [(-24., y, -2.2), (-22.5, y, -2.2)], .06)
    ys = (22.5, 28.5, 34.5, 40.5); xs = [12+6*i for i in range(10)]; r("geo", [(-22.5, 26.4, -2.2), (-22.5, 28.4, -2.2), (-22.5, 30.4, -2.2), (-22.5, 32.2, -2.2), *[(x, 32.2, -2.2) for x in xs]], .08, 2)
    for x in xs:
        for Y_ in ((28.5, 22.5), (34.5, 40.5, 46.5, 52.5)): r("geo", [(x, 32.2, -2.2), *[(x, y, -2.2) for y in Y_]], .03, 2); [n.eq("geo", (x, y, -2.2), "IfcPipeSegment", "Borehole, 170 m deep", cyl(0, 0, -172.2, -2.15, .075, 6), "geo", "RIGIDSEGMENT", .075, o=(x, y, 0), ph=2) for y in Y_]
    L("air", (None, 27.5), (-41., 27.5)); n.eq("air", (-41., 27.5, Z["air"]), "IfcUnitaryEquipment", "Air handler, 6 m³ a second", U(-47, 26., -3.4, -41, 29., -.55), "equip", "AIRHANDLER", more=(("air", (-44., 26., -.95)),)); r("air", [(-44., 26., -.95), (-44., 25.2, -.95), (-44., 25.2, 3.0), (-44., 24.05, 3.0)], (1.1, .8)); n.eq("air", (-44., 24.05, 3.0), "IfcAirTerminal", "Fresh air louver", U(-45.2, 23.9, 2.3, -42.8, 24.05, 3.7), "air", "LOUVRE")
    L("mist", (None, 36.4), (-40., 36.4)); n.eq("mist", (-40., 36.4, Z["mist"]), "IfcPump", "Mist pump set", U(-41.6, 35.6, -3.9, -40, 37.2, -1.4), "equip", "USERDEFINED", typ="High-pressure mist pump", more=(("mist", (-41.6, 36.4, -2.6)),)); r("mist", [(-41.6, 36.4, -2.6), (-43., 36.4, -2.6)], .08); n.eq("mist", (-43., 36.4, -2.6), "IfcTank", "Fire water tank, 60 m³", U(-49, 34.4, -3.9, -43, 38.4, -1.3), "equip", "STORAGE", more=(("water", (-46., 38.4, -1.87)), ("sprk", (-43.0, 34.6, -2.6))))
    L("water", (None, 39.6)); wx = XP+OFF["water"]; fx = [wx+1.2+.95*i for i in range(11)]; bxs = [wx+12.1+.8*i for i in range(3)]; r("water", [(-91.5, 39.6, Z["water"]), (-46., 39.6, Z["water"]), (wx, 39.6, Z["water"]), *[(x, 39.6, Z["water"]) for x in fx+bxs+[-18.5]]], .03); r("water", [(-46., 39.6, Z["water"]), (-46., 38.4, Z["water"])], .03)
    L("drain", (None, 33.7)); dx = XP+OFF["drain"]; r("drain", [(-91.5, 33.7, Z["drain"]), (dx, 33.7, Z["drain"]), (dx, 38.9, Z["drain"]), *[(x, 38.9, Z["drain"]) for x in fx+bxs+[-18.5]]], .06)
    for i, x in enumerate(fx+bxs):
        wc = i < 11; r("water", [(x, 39.6, Z["water"]), (x, 39.6, .45)], .012); r("drain", [(x, 38.9, Z["drain"]), (x, 38.9, -.02)] if wc else [(x, 38.9, Z["drain"]), (x, 38.9, .4)], .05 if wc else .025); nm = "Toilet" if wc else "Double basin"; n.eq("water", (x, 39.6, .45), "IfcSanitaryTerminal", nm, U(x-.2, 38.7, 0.0, x+.2, 39.5, .42) if wc else U(x-.35, 38.75, .42, x+.35, 39.5, .85), "equip", "TOILETPAN" if wc else "WASHHANDBASIN", more=(("drain", (x, 38.9, -.02 if wc else .4)),))
    L("power", (None, 33.0), (-28.5, 33.0)); n.eq("power", (-28.5, 33.0, Z["power"]), "IfcElectricDistributionBoard", "Main switchboard", U(-28.5, 32.0, -3.9, -27.7, 34.6, -1.2), "equip", "SWITCHBOARD", more=(("power", (-27.7, 34.0, -1.45)),)); r("power", [(-27.7, 34.0, -1.45), (-14.5, 34.0, -1.45), (-14.5, 34.0, -.05)], .08); n.eq("power", (-14.5, 34.0, -.05), "IfcTransformer", "Transformer, 300 kVA", U(-15.4, 33.2, -.05, -13.4, 34.9, 1.8), "equip", "VOLTAGE", more=(("power", (-14.5, 34.9, .6)),)); r("power", [(-14.5, 34.9, .6), (-14.5, 36.4, .6)], .08); n.eq("power", (-14.5, 36.4, .6), "IfcElectricGenerator", "Standby generator, 150 kW", U(-15.4, 36.4, -.05, -13.4, 40.2, 2.0), "equip", "STANDALONE")
    L("alarm", (None, 32.0), (-32.0, 32.0)); n.eq("alarm", (-32.0, 32.0, Z["alarm"]), "IfcUnitaryControlElement", "Main fire alarm panel", U(-32.0, 31.6, -2.2, -31.7, 32.4, -1.3), "alarm", "ALARMPANEL")
    support.services(n, r)
def storm(n, r):
    zM = -3.4; hop = lambda p, X=(1, 0, 0): n.eq("storm", p, "IfcWasteTerminal", "Rainwater head", bx(-.14, -.08, 0, .14, .14, .25), "storm", "ROOFDRAIN", 0., o=p, X=X)
    for k in (1, -1):
        W_ = [-(X0+i*B)+.88 for i in range(1, 8)]; E_ = [X0+i*B+.88 for i in range(1, 4)]
        for x in W_+E_: r("storm", [(x, k*15.0, 13.55), (x, k*15.0, -1.15), (x, k*20.4, -1.15), (x, k*20.4, zM)], .06); hop((x, k*15.0, 13.55), (k, 0, 0))
        r("storm", [*[(x, k*20.4, zM) for x in W_], (-72., k*20.4, zM)], .15); n.eq("storm", (-72., k*20.4, zM), "IfcTank", "Rainwater store, 96 m³", bx(-80, k*20.4-2.5, -5.6, -72, k*20.4+2.5, -3.2), "storm", "STORAGE", ph=8)
        R = 20.4; ring = [(XE+R*math.cos(math.pi/2-j*PA), k*R*math.sin(math.pi/2-j*PA), zM) for j in range(0, 4)]
        rg = [*ring, (XE+R+.6, 0, zM)]; taps = {}
        for j in (1, 2, 3):
            t = math.pi/2-j*PA; u = np.array((math.cos(t), k*math.sin(t))); v = np.array((u[1], -u[0]))*k; o_ = np.array((XE, 0))+v*.95; p, q = (np.array(rg[j+d][:2]) for d in (0, 1)); w = np.linalg.solve(np.column_stack((u, p-q)), p-o_); taps[j] = (*(o_+u*w[0]), zM)
        rg = [ring[0], *[x for j in (1, 2, 3) for x in (ring[j], taps[j])], (XE+R+.6, 0, zM)]
        r("storm", [*[(x, k*20.4, zM) for x in E_], *rg], .15)
        for j in (1, 2, 3):
            t = math.pi/2-j*PA; u = np.array((math.cos(t), k*math.sin(t), 0)); v = np.array((u[1], -u[0], 0))*k; O_ = np.array((XE, 0, 0)); a = O_+u*15.05+v*.95; r("storm", [a+UP*13.55, a-UP*1.15, np.array(taps[j])*(1, 1, 0)-UP*1.15, taps[j]], .06); hop(tuple(a+UP*13.55), (v[0], v[1], 0) if k > 0 else (-v[0], -v[1], 0))
    r("storm", [(XE+20.4+.6, 0, zM), (57., 0, zM)], .15); n.eq("storm", (57., 0, zM), "IfcTank", "Rainwater store, 96 m³", bx(57, -4, -5.6, 62, 4, -3.2), "storm", "STORAGE", ph=8)
def bolt(n, r, c):
    e, rz = c.EAVE, c.RIDGE; W2 = .012; tip = lambda p, h=.55: n.eq("bolt", p, "IfcProtectiveDevice", "Air terminal", [cyl(0, 0, .02, h, .012, 6), cyl(0, 0, -.03, .02, .04, 8)], "bolt", "USERDEFINED", .045, typ="Air terminal", o=p); fp = c.foot; ring = fp.buffer(2.2, join_style=2).buffer(3, join_style=2).buffer(-3, join_style=2).simplify(.2).exterior; downs = []
    top = rz+.06; sl = lambda y: (y, rz+.06-(rz-Z_WALL-.12)/e*y+.03)
    nx = [-(8.0+5.9*j) for j in range(10)]; ln = sorted(nx+[-19.4+.8, -37.4+.8]); r("bolt", [(x, 0, top) for x in ln], W2); [tip((x, 0, top)) for x in nx]; cx = [8.0, 14., 19.4+.8, 26.2, 31.0]; r("bolt", [(x, 0, top) for x in cx], W2); [tip((x, 0, top)) for x in cx]
    for k in (1, -1): ty = [8., 13.6, 19.2, 24.6]; r("bolt", [(0, k*y, top) for y in ty], W2); [tip((0, k*y, top)) for y in ty]
    def down(p): downs.append(p); return p
    for x in (-19.4, -37.4, 19.4, 25.4):
        for k in (1, -1): q = x+.8; (r("bolt", [(q, 0, top), (q, k*7.95, sl(7.95)[1]), (q, k*7.98, 23.05), (q, k*13.7, 18.75), (q, k*15.7, 18.4), (q, k*15.7, 0.3), down((q, k*15.7, -.46))], W2))
    for sx in (1, -1):
        for k in (1, -1): r("bolt", [(0, k*24.6, top), (sx*7.95, k*24.6, sl(7.95)[1]), (sx*7.65, k*24.6, 25.0), (sx*7.65, k*24.6, .3), down((sx*7.65, k*24.6, -.46))], W2)
    for k in (1, -1):
        cxx, cyy = -(X0+48+T+3), k*(IN+OUT)/2; p = (cxx, cyy+.13, Z_WTOW+12.6); r("bolt", [p, (cxx, cyy+.13, Z_WTOW+10.6), (cxx+3.95, cyy, Z_WTOW+.4), (cxx+3.95, cyy, Z_WTOW+1.1), (-55.2, cyy, Z_WTOW+1.1), (-55.2, cyy, 36.2)], W2); tip(p, .4); r("bolt", [(-55.2, cyy, Z_WTOW+1.1), (-55.2, k*14.98, Z_WTOW+1.1), (-55.2, k*14.98, .3), down((-55.2, k*14.98, -.46))], W2); r("bolt", [(-55.2, cyy, 36.2), (-55.2, 0, 36.2), (-55.2, 0, top)], W2) if k > 0 else None
    p = (0, .46, Z_SPIRE+3.4); tip(p, .5); r("bolt", [p, (0, .46, Z_SPIRE+.32), (.4, 0, Z_SPIRE+.32), (.4, 0, Z_SPIRE-.55), (6.0, 0, Z_TOW+.45), (6.98, 0, Z_TOW+.45), (6.98, 0, Z_TOW+1.7), (7.48, 0, Z_TOW+1.7), (7.48, 6.2, Z_TOW+1.7), (7.48, 6.2, sl(6.2)[1]+.1), (8.0, 6.2, sl(6.2)[1]+.1), (8.0, 0, top)], W2)
    r("bolt", [(6.0, 0, Z_TOW+.45), (6.0, 6.0, Z_TOW+.45)], W2) if 0 else None
    r("bolt", [(XE-.4, 0, top), (XE+7.95*math.cos(PA/2*0), 0, sl(7.95)[1])], W2) if 0 else None
    # the buried ring picks up every down conductor; the pieces above join through it
    D = sorted([(ring.project(Point(p[0], p[1])), p) for p in downs]+[(ring.project(Point(q)), None) for q in list(ring.coords)[:-1]], key=lambda t: t[0]); pts = []
    for d, p in D: q = ring.interpolate(d); pts.append((round(q.x, 2), round(q.y, 2), -.46)); p and r("bolt", [p, pts[-1]], W2)
    r("bolt", pts+[pts[0]], W2)
    for d, p in D:
        if p: q = ring.interpolate(d); g = (round(q.x, 2), round(q.y, 2), -.46); n.eq("bolt", g, "IfcProtectiveDevice", "Ground rod, 3 m", cyl(0, 0, -3.0, .05, .01, 6), "bolt", "USERDEFINED", .01, typ="Ground rod", o=g, ph=8)
