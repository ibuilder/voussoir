"""Puts the parts together: nave, choir, apse, transepts, crossing, towers, floors."""
from .model import *
from .scribe import scribe
RH = (.36, .42, .50, .50, .26, .30); RL = (.30, .34, .40, .40, .22, .24); RX = (.55, .60, .60, .60, .35, .40)       # rib widths and depths: high, aisle, lantern
Z0H, Z0L, Z0X = 2.7, 1.75, 3.2                  # height of the solid springers
DH = math.degrees(math.atan2(W, B)); PA = math.pi/APSE
def full(aT, wT, dT, aD, gD, wD, dD, aW, wW, dW):
    """Springer between two bays, transverse rib along local +x."""
    return ((aW, -90, wW, dW, -1), (aD, -gD, wD, dD, 0), (aT, 0, wT, dT, 0), (aD, gD, wD, dD, 0), (aW, 90, wW, dW, 1))
def build(services=True):
    s = Cathedral(); M = s.M; hs = lambda aT, a: None
    FH = full(W/2, RH[2], RH[3], RISE_HI, 90-math.degrees(math.atan2(W, B)), RH[0], RH[1], B/2, RH[4], RH[5]); FL = full(A/2, RL[2], RL[3], RISE_LO, 45, RL[0], RL[1], B/2, RL[4], RL[5])
    left = lambda q: q[3:]+(() if False else ()); cornerA = lambda q: (q[3], q[4]); cornerB = lambda q: (q[0], q[1])
    def spr(st, P, ang, spec, h, z, z0, ph, step, nm):
        e = M.assembly(st, nm, "USERDEFINED", ph, step, "Tas-de-charge"); s.spring(st, e, P, ang, spec, h, z, z0, 5 if z0 > 2 else 4, ph, step)
    nph = lambda i: 4 if i < 4 else 5
    # ------------------------------------------------------------ straight bays, nave then choir
    BAYS = [("Nave", i, X0+i*B, -1, nph(i)) for i in range(NAVE-1)]+[("Choir", i, X0+i*B, 1, 2) for i in range(CHOIR)]
    for part, i, d0, sg, ph in BAYS:
        xa, xb = sorted((sg*d0, sg*(d0+B))); nm = f"{part} bay {i+1}"
        for side_, f, g in (("north", F((xa, H), 0), F((xa, OUT), 0)), ("south", F((xb, -H), 180), F((xb, -OUT), 180))):
            s.arcade_wall(f, B, LO, HI, ph, f"{nm} {side_}"); s.aisle_wall(g, B, LO, ph, f"{nm} {side_} aisle", door=part == "Choir" and i == 3); s.aisle_roof(f, B, ph)
            s.vault((f.p(0, T)[:2]), f.ang, B, A, RISE_LO, Z_ARC, ph, f"{nm} {side_} aisle vault", RL, Z0L, 3, "00ww", 4)
        s.vault((xa, -H), 0, B, W, RISE_HI, Z_HIGH, ph, f"{nm} high vault", RH, Z0H, 7, "00ww", 5); s.roof(F((xa, 0), 0), B, ph)
    # lines between bays: piers, transverse ribs, buttresses
    for part, n, sg in (("Nave", NAVE-1, -1), ("Choir", CHOIR, 1)):
        for i in range(0, n+1):
            x = sg*(X0+i*B); ph = 2 if part == "Choir" else nph(max(0, i-1)); mid = 0 < i < n or (part == "Choir" and i == n)
            for k, f in ((1, F((x, H), 0)), (-1, F((x, -H), 180))):
                a_in, a_out = -90 if k > 0 else 90, 90 if k > 0 else -90; sA, sB = (cornerA, cornerB) if k > 0 else (cornerB, cornerA)
                if mid:
                    s.pier(x, k*(H+T/2), ph); s.wallshaft(f, 0, ph); sp = lambda P, ang, q, h, z, z0, st, nm_: spr(s.S[st], P, ang, q, h, z, z0, ph, st, nm_)
                    spr(s.S["C"], (x, k*H), a_in, FH, RISE_HI, Z_HIGH, Z0H, ph, 7, "High vault springer") if not (part == "Choir" and i == n) else spr(s.S["C"], (x, k*H), a_in, (FH[2:] if k < 0 else FH[:3]) , RISE_HI, Z_HIGH, Z0H, ph, 7, "High vault springer")
                    if k > 0: s.trans((x, -H), (0, 1), W/2, RISE_HI, Z_HIGH, ph, 7, RH[2], RH[3], Z0H, f"{part} transverse arch {i}")
                    for y, ang in ((IN, a_out), (OUT, a_in)):
                        q = FL if not (part == "Choir" and i == n) else (FL[2:] if (k > 0) == (y == IN) else FL[:3]); spr(s.S["A"], (x, k*y), ang, q, RISE_LO, Z_ARC, Z0L, ph, 3, "Aisle vault springer")
                    s.trans((x, k*IN), (0, k), A/2, RISE_LO, Z_ARC, ph, 3, RL[2], RL[3], Z0L, f"{part} aisle arch {i}"); g = F((x, k*OUT), 0 if k > 0 else 180); s.put(g, 0, "IfcMember", "Aisle respond", [cyl(dx, -.1, 0, 7.5, .13, 8) for dx in (-.24, 0, .24)]+[bx(-.5, -.42, 7.5, .5, 0, 8)], "shaft", ph, 1, kind="USERDEFINED", typ="Shaft")
                    s.buttress(f, 0, ph); s.flyer(f, 0, ph); s.pilaster(f, 0, ph)
                else:                                                   # against the crossing or the west towers: half springers only
                    e_ = (i == 0) == (sg > 0); lo_side = e_ if k > 0 else not e_
                    q = FH[3:] if e_ == (k > 0) else FH[:2]; spr(s.S["C"], (x, k*H), a_in, q, RISE_HI, Z_HIGH, Z0H, ph, 7, "High vault springer")
                    for y, ang in ((IN, a_out), (OUT, a_in)): q = (FL[3:] if ((ang == -90) == e_) else FL[:2]); spr(s.S["A"], (x, k*y), ang, q, RISE_LO, Z_ARC, Z0L, ph, 3, "Aisle vault springer")
    # ------------------------------------------------------------ apse, ambulatory
    ph = 2; O = np.array((XE, 0.)); V_ = lambda r, k: O+r*np.array((math.cos(math.pi/2-k*PA), math.sin(math.pi/2-k*PA))); ch = lambda r: 2*r*math.sin(PA/2); aH, aO, aI = ch(H)/2, ch(OUT)/2, ch(IN)/2; Lh, Lo, Li = Arch(aH, RISE_HI), Arch(aH, RISE_LO), Arch(aO, RISE_LO); rb = 10.55
    for k in range(APSE):
        th = math.degrees(math.pi/2-(k+.5)*PA); f = F(V_(H, k), th-90); g = F(V_(OUT, k), th-90); nm = f"Apse side {k+1}"
        s.arcade_wall(f, 2*aH, Lo, Lh, ph, nm, half=.36, dep=.2, tri=1, cle=.42); s.aisle_wall(g, 2*aO, Li, ph, f"Ambulatory bay {k+1}"); ex = aI*1.02-aH; s.aisle_roof(F(f.p(-ex, 0)[:2], th-90), 2*aH+2*ex, ph, ch(OUT+T-.32)); 
        # vault cell of the ambulatory: four corners, one boss
        st = s.S["A"]; e = M.assembly(st, f"Ambulatory vault {k+1}", "USERDEFINED", ph, 3, "Rib vault"); Bp = O+rb*np.array((math.cos(math.radians(th)), math.sin(math.radians(th)))); C = [V_(IN, k), V_(OUT, k), V_(OUT, k+1), V_(IN, k+1)]
        def loc(P, Q): d = (Q-P); L = np.linalg.norm(d); return L, d/L
        for i in range(4):
            P, Q, R_ = C[i], C[(i+1) % 4], C[i-1]; aD, dD = loc(P, Bp); L1, d1 = loc(P, Q); L0, d0 = loc(P, R_); ph0 = math.asin(Z0L/rc(aD, RISE_LO)); s.half(st, e, s.ring(round(aD, 5), RISE_LO, RL[1], RL[0], RL[1], .42, "rib", ph0), P, (*dD, 0), Z_ARC, ph, 3, "rib", "Diagonal rib stone")
            un = np.array((math.cos(math.radians(th)), math.sin(math.radians(th)))); tn = np.array((un[1], -un[0])); L2 = lambda v: (float(v@tn), float(v@un)); fx = (tn[0], tn[1], 0)
            for a_, d_ in ((L1/2, d1), (L0/2, d0)): s.M.add(st, "IfcSlab", "Vault web", s.amb(tuple(np.round((a_, *L2(d_), aD, *L2(dD)), 5)), Z0L), "web", ph, 3, (*P, Z_ARC), fx, asm=e, kind="USERDEFINED", typ="Vault web")
            ang = lambda v: math.degrees(math.atan2(v[1], v[0])); a1, aDg, a0 = (ang(L2(v)) for v in (d1, dD, d0)); sp = sorted([(L1/2, a1, 0, 0, 0), (aD, aDg, RL[0], RL[1], 0), (L0/2, a0, 0, 0, 0)], key=lambda q: (q[1]-aDg+180) % 360); sp = tuple(tuple(round(v, 4) for v in q) for q in sp); spr(st, P, th-90, sp, RISE_LO, Z_ARC, Z0L, ph, 3, "Aisle vault springer")
        s.M.add(st, "IfcMember", "Boss", [plan(circ(0, 0, .32, 12), RISE_LO-RL[1]-.12, RISE_LO-.02), plan(circ(0, 0, .2, 12), RISE_LO-RL[1]-.28, RISE_LO-RL[1]-.12)], "boss", ph, 3, (*Bp, Z_ARC), f.x, asm=e, kind="USERDEFINED", typ="Boss")
        # high vault of the apse: a web between each pair of radial ribs
        st = s.S["C"]; e = M.assembly(st, f"Apse vault web {k+1}", "USERDEFINED", ph, 7, "Rib vault"); base = 90-math.degrees(PA)/2; q = s.cell(aH, 0, H, base, 2*aH, RISE_HI, Z0H); s.M.add(st, "IfcSlab", "Vault web", [(t[0], tuple((x, -y, z) for x, y, z in t[1]), tuple(u[::-1] for u in t[2])) for t in q], "web", ph, 7, (*V_(H, k), Z_HIGH), f.x, asm=e, kind="USERDEFINED", typ="Vault web")
        s.roof_cone(f, k, O, th, ph)
    for k in range(1, APSE):
        th = math.degrees(math.pi/2-k*PA); u = np.array((math.cos(math.radians(th)), math.sin(math.radians(th)))); f = F(V_(H, k), th-90); s.pier(*V_(IN-.7, k), ph, r=.34, sh=.09, name="Apse pier"); s.wallshaft(f, 0, ph); s.buttress(f, 0, ph, 1.2); s.flyer(f, 0, ph)
        s.put(f, Z_ARC, "IfcWall", "Apse corner stones", plan([(0, -.02), (-T*math.sin(PA/2)*1.02, T*math.cos(PA/2)+.0), (0, T/math.cos(PA/2)), (T*math.sin(PA/2)*1.02, T*math.cos(PA/2))], Z_ARC, Z_WALL), "wall", ph, 4); s.pilaster(f, 0, ph)
        q = [(0, -.02), (-T*math.sin(PA/2)*1.02, T*math.cos(PA/2)), (0, T/math.cos(PA/2)), (T*math.sin(PA/2)*1.02, T*math.cos(PA/2))]; g = F(V_(OUT, k), th-90); s.put(g, 0, "IfcWall", "Ambulatory corner stones", plan(q, 0, 13.4), "wall", ph, 1); s.fp.append(g.poly(Polygon(q))); s.put(g, 0, "IfcMember", "Aisle respond", [cyl(dx, -.1, 0, 7.5, .13, 8) for dx in (-.24, 0, .24)]+[bx(-.5, -.42, 7.5, .5, 0, 8)], "shaft", ph, 1, kind="USERDEFINED", typ="Shaft")
        s.trans(V_(IN, k), u, A/2, RISE_LO, Z_ARC, ph, 3, RL[2], RL[3], Z0L, f"Ambulatory arch {k}"); st = s.S["C"]; e = M.assembly(st, f"Apse rib {k}", "USERDEFINED", ph, 7, "Radial rib"); s.half(st, e, s.ring(H, RISE_HI, RH[1], RH[0], RH[1], .42, "rib", math.asin(Z0H/rc(H, RISE_HI))), V_(H, k), (*-u, 0), Z_HIGH, ph, 7, "rib", "Radial rib stone")
        c = 90-math.degrees(PA)/2; spr(st, V_(H, k), th+180, ((round(aH, 5), -c, 0, 0, 0), (H, 0, RH[0], RH[1], 0), (round(aH, 5), c, 0, 0, 0)), RISE_HI, Z_HIGH, Z0H, ph, 7, "High vault springer")
        spr(s.S["A"], V_(IN, k), th, ((A/2, 0, RL[2], RL[3], 0), (A/2, 1, 0, 0, 0)), RISE_LO, Z_ARC, Z0L, ph, 3, "Aisle vault springer"); spr(s.S["A"], V_(OUT, k), th+180, ((A/2, 0, RL[2], RL[3], 0), (A/2, 1, 0, 0, 0)), RISE_LO, Z_ARC, Z0L, ph, 3, "Aisle vault springer")
    # the six radial ribs and the last transverse rib all meet on one large stone; the ribs are cut back to it
    s.M.add(s.S["C"], "IfcMember", "Apse crown boss", [plan(circ(0, 0, .66, 24), RISE_HI-RH[3]-.10, RISE_HI-.02), plan(circ(0, 0, .42, 24), RISE_HI-RH[3]-.30, RISE_HI-RH[3]-.10)], "key", ph, 7, (XE, 0, Z_HIGH), kind="USERDEFINED", typ="Boss")
    # ------------------------------------------------------------ transepts
    ph = 3
    for k, nm in ((1, "North"), (-1, "South")):
        for j in range(ARM):
            y0, y1 = sorted((k*(IN+j*B), k*(IN+(j+1)*B))); fw, fe = F((-H, y0), 90), F((H, y1), -90)
            for w_, f in (("west", fw), ("east", fe)):
                if j == 0: s.arcade_wall(f, B, LO, HI, ph, f"{nm} transept {w_} bay 1")
                else:
                    n_ = f"{nm} transept {w_} bay {j+1}"; P = sbox(0, 0, B, Z_CLE).difference(s.window(f, 0, LO, 1.1, Z_ARC, 2.6, T, ph, n_)); tl = unary_union([lancet(B/2+q*1.5, 1.05, 13.6, 15.6, .95) for q in (-1, 0, 1)]); s.wall(f, P, 0, T, 0, n_+" wall", ph, 1); s.string(f, 0, B, T, 2.2, ph); s.string(f, 0, B, T, 13.0, ph)
                    s.wall(f, sbox(0, Z_CLE, B, Z_WALL).difference(s.window(f, 0, HI, 1.1, Z_HIGH, Z_HIGH+.45, T, ph, n_+" clerestory", 4)), 0, T, Z_CLE, n_+" clerestory wall", ph, 4); s.fp.append(f.poly(sbox(0, 0, B, T)))
            s.vault((H, y0) if True else 0, 90, B, W, RISE_HI, Z_HIGH, ph, f"{nm} transept vault {j+1}", RH, Z0H, 7, "00ww", 5); s.roof(F((0, y0), 90), B, ph)
        for i in range(ARM+1):
            y = k*(IN+i*B)
            for sx in (-1, 1):
                f = F((sx*H, y), 90 if sx < 0 else -90); ang = 0 if sx < 0 else 180
                if 0 < i < ARM: spr(s.S["C"], (sx*H, y), ang, FH, RISE_HI, Z_HIGH, Z0H, ph, 7, "High vault springer"); s.wallshaft(f, 0, ph, 0 if i > 1 else Z_ARC); 
                else: q = FH[3:] if ((k > 0) == (i == 0)) == (sx < 0) else FH[:2]; spr(s.S["C"], (sx*H, y), ang, q, RISE_HI, Z_HIGH, Z0H, ph, 7, "High vault springer")
                if i == 2: s.straight(f, 0, ph)
                if i == 1: s.pier(sx*(H+T/2), y+k*.0, ph, half=sbox(-3, -3, 3, 0) if k > 0 else sbox(-3, 0, 3, 3), name="Respond"); s.put(f, 13, "IfcWall", "Buttress above the aisle", bx(-.65, T, 13.4, .65, T+2.6, 22.4), "buttress", ph, 4)
            if 0 < i < ARM: s.trans((-H, y), (1, 0), W/2, RISE_HI, Z_HIGH, ph, 7, RH[2], RH[3], Z0H, f"{nm} transept arch {i}")
        f = F((-H, YT), 0) if k > 0 else F((H, -YT), 180); s.front(f, ph, f"{nm} transept", 1.25, 2.9, 1.7)
        for x in (-T, W): s.put(f, 0, "IfcWall", "Corner stones", bx(x, 0, 0, x+T, T, Z_WALL), "wall", ph, 1)
        for x in (-T/2, W+T/2): s.straight(f, x, ph, pin=False)
        s.fp.append(f.poly(sbox(-T, 0, W+T, T)))
        for sx in (-1, 1):
            f2 = F((sx*H, k*(YT+T/2)), 90 if sx < 0 else -90); s.straight(f2, 0, ph)
            x_, y_ = sx*(H+T/2), k*(YT+T/2); s.pinn(x_, y_, Z_WALL, 1.55, 4.2, 5.2, ph)
    # ------------------------------------------------------------ crossing
    XA = Arch(W/2, RISE_HI)
    for a, o in ((0, (-H, H)), (180, (H, -H)), (90, (-H, -H)), (-90, (H, H))):
        f = F(o, a); s.arch(f, 0, T/2, XA, [s.ring(W/2, RISE_HI, o_, w_, .35, .45) for o_, w_ in ((1.05, .7), (.70, 1.05), (.35, T))], Z_HIGH, 3, 2, "Crossing arch"); s.wall(f, sbox(0, Z_HIGH, W, Z_WALL).difference(XA.opening(XA.R, Z_HIGH, Z_HIGH)), 0, T, Z_HIGH, "Wall over crossing arch", 3, 4)
        L_ = [lancet(W/2+dx, 1.7, 38.6, z_, 1.5) for dx, z_ in ((-2.7, 42.0), (0, 43.6), (2.7, 42.0))]; door = lancet(W/2, 1.0, 26.2, 27.9, .7); s.wall(f, sbox(0, Z_WALL, W, 36.8).difference(door), 0, T, Z_WALL, "Lantern tower wall", 7, 1); s.wall(f, sbox(0, 36.8, W, Z_TOW).difference(s.lancets(f, L_, T, 39, "Lantern")), 0, T, 36.8, "Lantern tower wall", 7, 1)
        for P in L_: q = affinity.scale; rg = P.buffer(.28, join_style=2).difference(P).intersection(sbox(-9, 41.9 if abs(P.centroid.x-W/2) > 1 else 43.5, 99, 99)); [s.put(f, 39, "IfcMember", "Hood mould", t, "string", 7, 1, kind="USERDEFINED", typ="Moulding") for t in parts(rg, lambda g: face(g, T, T+.14))]
        s.wall(f, unary_union([sbox(-.1, Z_TOW, W+.1, Z_TOW+.9)]+[sbox(x, Z_TOW+.9, x+.7, Z_TOW+1.6) for x in np.arange(.4, W-.6, 1.32)]), T-.35, T, Z_TOW, "Parapet", 7, 2, "parapet"); s.string(f, 0, W, T, 36.6, 7); s.string(f, 0, W, T, Z_TOW-.4, 7)
        x_, y_ = f.p(-T/2, T/2)[:2]; s.pier(x_, y_, 3, r=1.28, sh=.2, n=16, name="Crossing pier"); s.M.add(s.S["F"], "IfcColumn", "Crossing pier core", bx(-T/2, -T/2, 8, T/2, T/2, Z_HIGH), "pier", 3, 2, (x_, y_, 0)); s.M.add(s.S["A"], "IfcColumn", "Crossing pier shafts", parts(Point(0, 0).buffer(1.15, quad_segs=5).difference(unary_union([sbox(-T/2, -T/2, T/2, T/2), sbox(*sorted((0, math.copysign(3, x_)))[:1], -T/2-.001, sorted((0, math.copysign(3, x_)))[1], T/2+.001), sbox(-T/2-.001, sorted((0, math.copysign(3, y_)))[0], T/2+.001, sorted((0, math.copysign(3, y_)))[1])])), lambda g: plan(g, Z_ARC, Z_HIGH)), "pier", 3, 3, (x_, y_, 0)); s.M.add(s.S["C"], "IfcColumn", "Crossing corner", bx(-T/2, -T/2, Z_HIGH, T/2, T/2, Z_WALL), "pier", 3, 4, (x_, y_, 0)); s.M.add(s.S["R"], "IfcColumn", "Tower corner", plan(sbox(-T/2, -T/2, T/2, T/2).difference(sbox(-.15, -.15, .15, .15)), Z_WALL, Z_TOW), "pier", 7, 1, (x_, y_, 0))
        s.pinn(x_, y_, Z_TOW, 1.15, 3.4, 6.0, 7, oct=True)
    s.vault((-H, -H), 0, W, W, RISE_LAN, Z_LAN, 7, "Lantern vault", RX, Z0X, 3, "wwww", 7)
    for x, y, a in ((-H, -H, 45), (H, -H, 135), (H, H, 225), (-H, H, 315)): spr(s.S["L"], (x, y), a, ((W/2, -45, RX[4], RX[5], -1), (RISE_LAN, 0, RX[0], RX[1], 0), (W/2, 45, RX[4], RX[5], 1)), RISE_LAN, Z_LAN, Z0X, 7, 3, "Lantern vault springer")
    s.spire()
    s.west(spr, FH, FL)
    s.ground(); scribe(M)
    if services: from . import systems; systems.install(s)
    return s
def _amb(s, k, z0): a1, x1, y1, a2, x2, y2 = k; return halfweb(a1, (x1, y1), a2, (x2, y2), RISE_LO, z0)
Cathedral.amb = functools.lru_cache(None)(_amb)
def roof_cone(s, f, k, O, th, ph):
    e, r, z = s.EAVE, s.RIDGE, Z_WALL+.12; pa = PA/2; u, t = np.array((0, 1., 0)), np.array((1., 0, 0)); g = lambda R, zb, zt: [[(-R*math.sin(pa), R*math.cos(pa), zb), (R*math.sin(pa), R*math.cos(pa), zb)], [(-.01, .01, zt), (.01, .01, zt)]]
    s.M.add(s.S["R"], "IfcRoof", "Apse roof", loft(g(e, z, r), g(e-.02, z-.22, r-.26)), "lead", ph, 5, (*O, 0), F((0, 0), th-90).x); s.M.add(s.S["R"], "IfcMember", "Hip rafter", bar((e-.5)*np.array((math.sin(pa), math.cos(pa), 0))+UP*(z+.2), UP*(r-.6)+np.array((0, .05, 0)), .18, .24), "timber", ph, 5, (*O, 0), F((0, 0), th-90).x, kind="RAFTER")
Cathedral.roof_cone = roof_cone
def pinn(s, x, y, z, w, h, hp, ph, oct=False):
    P = [(w/2*math.cos(math.pi*(i+.5)/4)/math.cos(math.pi/8), w/2*math.sin(math.pi*(i+.5)/4)/math.cos(math.pi/8)) for i in range(8)] if oct else [(-w/2, -w/2), (w/2, -w/2), (w/2, w/2), (-w/2, w/2)]; big = [(a*1.18, b*1.18) for a, b in P]
    s.M.add(s.st(z), "IfcMember", "Pinnacle", [frustum(P, z, z+h, 1.), frustum(big, z+h, z+h+.25, 1.), frustum(P, z+h+.25, z+h+hp, 0.)], "pinnacle", ph, 6, (x, y, 0), kind="USERDEFINED", typ="Pinnacle")
Cathedral.pinn = pinn
def front(s, f, ph, nm, w0, zs, hh, porch=True):
    """End wall: portal, five lancets, a rose window and a gable."""
    dep = .32; aa = Arch(w0, hh); cx = W/2; off = lambda j: -(dep*j)                          # orders step outward from the door
    ys = [(0, .95, 0, 2), (.95, 1.4, 1, 2), (1.4, 1.9, 2, 5), (1.9, 2.4, 3, 5), (2.4, 2.9, 4, 5)]; e = None
    for y0, y1, j, je in ys: d = dep*(je-j); rg = s.ring(w0, hh, off(j), round(y1-y0-.01, 3), round(d, 3), .40, c=.09); s.arch(f, cx-w0, (y0+y1)/2, aa, [rg], zs, ph, 2, f"{nm} portal order {j+1}", "portal")
    def hole(j, z_=0): x = w0+dep*j; return unary_union([affinity.translate(aa.opening(aa.R+dep*j, zs, zs-.001), cx-w0), sbox(cx-x, z_, cx+x, zs+.01)])
    jam = lambda j, y0, y1: [bx(cx+k*(w0+dep*j) if k > 0 else cx-(w0+dep*5), y0, 0, cx+(w0+dep*5) if k > 0 else cx-(w0+dep*j), y1, zs) for k in (-1, 1)]
    for y0, y1, j, je in ys[2:]: s.put(f, 0, "IfcWall", "Portal jamb", jam(j, y0, y1), "portal", ph, 1)
    s.put(f, 0, "IfcWall", "Portal jamb", [bx(cx-(w0+dep*2), 0, 0, cx-w0, .95, zs), bx(cx+w0, 0, 0, cx+w0+dep*2, .95, zs), bx(cx-(w0+dep*2), .95, 0, cx-w0-dep, 1.4, zs), bx(cx+w0+dep, .95, 0, cx+w0+dep*2, 1.4, zs)], "portal", ph, 1)
    X = w0+dep*5; top = zs+aa.pt(aa.R+dep*5, aa.apex(aa.R+dep*5))[1]; G = Polygon([(cx-X-.7, 0), (cx+X+.7, 0), (cx+X+.7, zs+.6), (cx, top+1.5), (cx-X-.7, zs+.6)]).difference(hole(5)); s.wall(f, G, 1.4, 2.9, 0, f"{nm} porch", ph, 2, "portal"); s.fp.append(f.poly(unary_union([sbox(cx-X-.7, T, cx-w0-dep*2, 2.9), sbox(cx+w0+dep*2, T, cx+X+.7, 2.9)])))
    s.put(f, 0, "IfcDoor", f"{nm} doors", [bx(cx-w0, .5, 0, cx-.01, .58, zs-.35), bx(cx+.01, .5, 0, cx+w0, .58, zs-.35)], "door", 8, 8); s.put(f, 0, "IfcMember", "Lintel", bx(cx-w0, .3, zs-.35, cx+w0, .8, zs), "portal", ph, 2, kind="USERDEFINED", typ="Lintel"); s.put(f, 0, "IfcWall", "Tympanum", face(affinity.translate(aa.opening(aa.R-.01, zs, zs), cx-w0), .45, .75), "tracery", ph, 2)
    z0 = max(10.0, top+1.9); L_ = [lancet(cx+(i-2)*1.75, 1.1, z0, 12.9, .95) for i in range(5)]; rz, r1, r2, r3 = 19.0, 3.5, 3.85, 4.2
    P = sbox(0, 0, W, Z_WALL).difference(unary_union([hole(2), s.lancets(f, L_, T, 10, nm), circ(cx, rz, r3, 64)])); s.wall(f, P.intersection(sbox(0, 0, W, 14.4)), 0, T, 0, f"{nm} front wall", ph, 1); s.wall(f, P.intersection(sbox(0, 14.4, W, Z_WALL)), 0, T, 14.4, f"{nm} front wall", ph, 4)
    st = s.S["C"]; a = s.M.assembly(st, f"{nm} rose window", "ARCH", ph, 4, "Rose")
    for r, w, n in ((r1, .9, 40), (r2, T-.06, 40)):
        q = stone(r, order(w, r3-r2, .08), round(2*math.pi/n, 9))
        for i in range(n): t = 2*math.pi*i/n; s.M.add(st, "IfcMember", "Voussoir", q, "arch", ph, 4, f.p(cx, T/2, rz), f.x*math.cos(t)+UP*math.sin(t), -f.x*math.sin(t)+UP*math.cos(t), a, "USERDEFINED", "Voussoir")
    n = 12; hol = [circ(cx, rz, .55, 20)]
    for i in range(n):
        t = 2*math.pi*i/n; pet = affinity.rotate(affinity.translate(lancet(0, .56, .82, 2.0, .42), cx, rz), 0, origin=(cx, rz)); 
        hol.append(affinity.rotate(unary_union([Polygon([(cx-.13, rz+.85), (cx+.13, rz+.85), (cx+.36, rz+2.05), (cx-.36, rz+2.05)]), circ(cx, rz+2.05, .36, 18)]), math.degrees(t), origin=(cx, rz))); hol.append(affinity.rotate(circ(cx, rz+2.93, .36, 16), math.degrees(t+math.pi/n), origin=(cx, rz)))
    s.put(f, 18, "IfcMember", f"{nm} rose tracery", face(circ(cx, rz, r1-.005, 72).difference(unary_union(hol)), T/2-.16, T/2+.16), "tracery", 8, 8, kind="USERDEFINED", typ="Tracery"); s.put(f, 18, "IfcWindow", f"{nm} rose glass", [face(g, T/2-.012, T/2+.012) for g in hol], "rose", 8, 8)
    k = (s.RIDGE-Z_WALL-.1)/s.EAVE; zz = lambda x: Z_WALL+.8+k*(s.EAVE-abs(x-cx)); xx = (0, W) if nm == "West" else (.25, W-.25); G = Polygon([(xx[0], Z_WALL), (xx[1], Z_WALL), (xx[1], zz(xx[1])), (cx, zz(cx)), (xx[0], zz(xx[0]))]); hl = [lancet(cx+q, .8, 27.2, 29.0+(q == 0)*1.0, .8) for q in (-1.5, 0, 1.5)]; s.wall(f, G.difference(s.lancets(f, hl, .8, 27, nm+" gable")), .1, .9, Z_WALL, f"{nm} gable", ph, 4)
    s.put(f, 34, "IfcMember", "Gable cross", [bx(cx-.11, .39, zz(cx)-.1, cx+.11, .61, zz(cx)+2.0), bx(cx-.6, .39, zz(cx)+1.15, cx+.6, .61, zz(cx)+1.4)], "pinnacle", ph, 6, kind="USERDEFINED", typ="Cross"); s.string(f, 0, W, T, 14.3, ph); s.string(f, 0, W, T, Z_WALL-.3, ph)
Cathedral.front = front
def spire(s):
    st = s.S["P"]; r = 5.9; oc = lambda q: [(q*math.cos(math.pi*(i+.5)/4)/math.cos(math.pi/8), q*math.sin(math.pi*(i+.5)/4)/math.cos(math.pi/8)) for i in range(8)]; z0, z1 = Z_TOW+.35, Z_SPIRE; at = lambda z: r*(z1-z)/(z1-z0)
    for i in range(8): a, b = oc(r)[i], oc(r)[(i+1) % 8]; k = .012; s.M.add(st, "IfcRoof", "Spire side", loft([[(*a, z0), (*b, z0)], [(a[0]*k, a[1]*k, z1), (b[0]*k, b[1]*k, z1)]], [[(a[0]*.975, a[1]*.975, z0), (b[0]*.975, b[1]*.975, z0)], [(a[0]*k*.4, a[1]*k*.4, z1-.9), (b[0]*k*.4, b[1]*k*.4, z1-.9)]]), "lead", 7, 7)
    e = s.M.assembly(st, "Spire frame", "TRUSS", 7, 5)
    s.M.add(s.S["L"], "IfcSlab", "Belfry deck", plan(sbox(-H, -H, H, H), Z_TOW-.45, Z_TOW-.15), "timber", 7, 4, kind="FLOOR")
    T_ = [("Sill beam", (oc(5.4)[i][0], oc(5.4)[i][1], z0-.12), (oc(5.4)[(i+1) % 8][0], oc(5.4)[(i+1) % 8][1], z0-.12), .35, .35) for i in range(8)]+[("Mast", (0, 0, z0), (0, 0, z1-1.2), .45, .45)]
    for i in range(8): p = np.array(oc(1.)[i]); T_.append(("Hip rafter", (*(p*(at(z0+.1)*.93)), z0+.1), (*(p*.12), z1-2.0), .24, .24))
    for lv in (z0+6, z0+12, z0+18, z0+24):
        for i in range(8): p, q = np.array(oc(1.)[i]), np.array(oc(1.)[(i+1) % 8]); c = at(lv)*.90; T_.append(("Ring beam", (*(p*c), lv), (*(q*c), lv), .18, .2)); (i % 2 == 0) and T_.append(("Strut", (*(p*c), lv), (0, 0, lv+1.2), .16, .18))
    s.spire_T = T_
    for n, a, b, w, h in T_: s.M.add(st, "IfcMember", n, bar(a, b, w, h, (0, 0, 1) if abs(b[2]-a[2]) < 5 else (1, 0, 0)), "timber", 7, 5, asm=e)
    s.M.add(st, "IfcMember", "Spire cross", [cyl(0, 0, z1-.6, z1+.3, .34, 10), bx(-.1, -.1, z1+.3, .1, .1, z1+3.4), bx(-.85, -.1, z1+2.0, .85, .1, z1+2.24)], "gold", 7, 8, kind="USERDEFINED", typ="Cross")
Cathedral.spire = spire
def west(s, spr, FH, FL):
    """Tower bay: a thick arch, the ninth nave bay, two towers and the west front."""
    ph = 6; x1 = -(X0+(NAVE-1)*B); x2 = x1-T; x3 = x2-B; s.x3 = x3; HX = Arch(W/2, RISE_HI)
    f = F((x1, -H), 90); s.arch(f, 0, T/2, HX, [s.ring(W/2, RISE_HI, .70, 1.0, .35, .45), s.ring(W/2, RISE_HI, .35, T, .35, .45)], Z_HIGH, ph, 2, "Tower arch"); s.wall(f, sbox(0, Z_HIGH, W, Z_WALL).difference(HX.opening(HX.R, Z_HIGH, Z_HIGH)), 0, T, Z_HIGH, "Wall over tower arch", ph, 4)
    s.vault((x3, -H), 0, B, W, RISE_HI, Z_HIGH, ph, "West bay high vault", RH, Z0H, 7, "00ww", 5); s.roof(F((x3+.9, 0), 0), x1-x3-.9, ph, 5.97)
    s.front(F((x3, -H), 90), ph, "West", 1.7, 4.4, 2.6)
    cornerA = lambda q: q[3:]; cornerB = lambda q: q[:2]
    for k, nm in ((1, "North"), (-1, "South")):
        fi = F((x3, H), 0) if k > 0 else F((x2, -H), 180); fo = F((x3, OUT), 0) if k > 0 else F((x2, -OUT), 180); fw = F((x3, IN), 90) if k > 0 else F((x3, -OUT), 90); fe = F((x2, OUT), -90) if k > 0 else F((x2, -IN), -90); t = f"{nm} tower"
        s.arcade_wall(fi, B, LO, HI, ph, t+" nave side", clere=False, z1=30.); s.aisle_wall(fo, B, LO, ph, t+" outer", par=False); s.vault(fi.p(0, T)[:2], fi.ang, B, A, RISE_LO, Z_ARC, ph, t+" vault", RL, Z0L, 3, "00ww", 4)
        s.arch(fe, 0, T/2, LO, [s.ring(LO.a, LO.h, .8, .85, .35, .36), s.ring(LO.a, LO.h, .45, T, .35, .40)], Z_ARC, ph, 2, t+" aisle arch"); s.wall(fe, sbox(0, Z_ARC, B, 30).difference(LO.opening(LO.R-.1, Z_ARC, Z_ARC)), 0, T, Z_ARC, t+" east wall", ph, 3)
        P = sbox(0, 0, B, 13.4); w_ = s.window(fw, 0, LO, 1.1, Z_ARC, 5.4, T, ph, t+" west"); d_ = lancet(B/2, 1.8, 0, 2.5, 1.0); s.wall(fw, P.difference(unary_union([w_, d_])), 0, T, 0, t+" west wall", ph, 1); s.put(fw, 0, "IfcDoor", t+" door", face(d_, .5, .58), "door", 8, 8); s.fp.append(fw.poly(sbox(0, 0, B, T)))
        for f_, z_, n_ in ((fo, 13.4, " outer wall"), (fw, 13.4, " west wall")): L_ = [lancet(B/2, 1.5, 17.0, 21.5, 1.4)]; s.wall(f_, sbox(0, z_, B, 30).difference(s.lancets(f_, L_, T, 18, t)), 0, T, z_, t+n_, ph, 4)
        for f_ in (fi, fo, fw, fe):
            L_ = [lancet(B/2+q, 1.35, 31.2, 36.6, 1.4) for q in (-1.15, 1.15)]; s.wall(f_, sbox(0, 30, B, Z_WTOW).difference(unary_union(L_)), 0, T, 30, t+" belfry wall", ph, 5)
            for P in L_: x_ = P.bounds; s.put(f_, 31, "IfcMember", "Belfry louvers", [bar((x_[0], T*.35, z), (x_[2], T*.35, z), .5, .05, (0, .5, .8)) for z in np.arange(31.7, 36.9, .62)], "timber", ph, 8, kind="USERDEFINED", typ="Louver")
            y_ = (0, .3) if f_ is fi else (T-.3, T); s.wall(f_, unary_union([sbox(0, Z_WTOW, B, Z_WTOW+.8)]+[sbox(x, Z_WTOW+.8, x+.65, Z_WTOW+1.45) for x in np.arange(.4, B-.6, 1.3)]), *y_, Z_WTOW, "Parapet", ph, 6, "parapet"); [s.string(f_, 0, B, 0 if f_ is fi else T, z_, ph, -.12 if f_ is fi else .12) for z_ in (29.8, Z_WTOW-.35)]
        cx, cy = (x2+x3)/2, k*(IN+OUT)/2
        for xx, yy, base in ((x2+T/2, k*(IN-T/2), 1), (x2+T/2, k*(OUT+T/2), 0), (x3-T/2, k*(IN-T/2), 0), (x3-T/2, k*(OUT+T/2), 0)):
            z0 = Z_ARC if base else 0
            for a, b in ((z0, 13.4), (13.4, 30), (30, Z_WTOW)): s.M.add(s.st(a), "IfcColumn", "Tower corner", bx(-T/2, -T/2, a, T/2, T/2, b), "wall", ph, 1 if a < 13 else 4 if a < 30 else 5, (xx, yy, 0))
            if not base: s.fp.append(sbox(xx-T/2, yy-T/2, xx+T/2, yy+T/2))
            else: s.pier(xx, yy, ph, r=1.02, sh=.2, n=12, name="Tower pier")
            if not (xx < x2 and abs(yy) > OUT): s.pinn(xx, yy, Z_WTOW, 1.2, 2.6, 4.6, ph, oct=True)
        s.pier(x3, k*(H+T/2), ph, half=sbox(0, -3, 3, 3), name="Respond")
        for z in (13.6, 25.6, 30.4): s.M.add(s.st(z), "IfcSlab", t+" floor", plan(sbox(-B/2, -A/2, B/2, A/2), z, z+.25), "timber", ph, 5, (cx, cy, 0), kind="FLOOR")
        s.M.add(s.S["L"], "IfcRoof", t+" roof", frustum([(-3.85, -3.85), (3.85, -3.85), (3.85, 3.85), (-3.85, 3.85)], Z_WTOW+.05, Z_WTOW+10.5, 0.), "lead", ph, 7, (cx, cy, 0)); s.M.add(s.S["L"], "IfcMember", t+" cross", [bx(-.07, -.07, Z_WTOW+10.3, .07, .07, Z_WTOW+12.6), bx(-.55, -.07, Z_WTOW+11.6, .55, .07, Z_WTOW+11.8)], "gold", ph, 8, (cx, cy, 0), kind="USERDEFINED", typ="Cross")
        for i, r_ in enumerate((.75, .62, .52, .44)): s.M.add(s.S["L"], "IfcMember", "Bell", [frustum([(r_*math.cos(a), r_*math.sin(a)) for a in np.linspace(0, 2*math.pi, 13)[:-1]], 32.6, 32.6+r_*1.5, .55)], "gold", 8, 8, (cx+(-1.4, 1.4, -1.4, 1.4)[i], cy+(-1.4, -1.4, 1.4, 1.4)[i], 0), kind="USERDEFINED", typ="Bell")
        # buttresses, and a stair turret on the outer west corner
        for f_, x_ in ((fo, B+T/2 if k > 0 else -T/2),): s.straight(f_, x_, ph, z=28, dep=3.2)
        s.straight(F((x3, k*(H+T/2)), 90), 0, ph, z=30, dep=3.0, w=1.4)
        tx, ty = x3-T-1.3, k*(OUT+T+1.3); s.pier; oc = lambda q: Polygon([(q*math.cos(math.pi*(i+.5)/4)/math.cos(math.pi/8), q*math.sin(math.pi*(i+.5)/4)/math.cos(math.pi/8)) for i in range(8)]); cor = affinity.translate(sbox(x3-T-.001, min(k*IN, k*(OUT+T)), x3+3, max(k*IN, k*(OUT+T))), -tx, -ty)
        for a, b in ((0, 13.4), (13.4, 30), (30, Z_WTOW+2.2)): s.M.add(s.st(a), "IfcWall", "Stair turret", parts(oc(2.0).difference(Point(0, 0).buffer(1.3, quad_segs=6)).difference(cor), lambda g: plan(g, a, b)), "wall", ph, 1 if a < 13 else 4 if a < 30 else 5, (tx, ty, 0))
        s.fp.append(affinity.translate(oc(2.0), tx, ty)); s.M.add(s.S["L"], "IfcRoof", "Turret cap", frustum(list(oc(2.15).exterior.coords)[:-1], Z_WTOW+2.2, Z_WTOW+8.6, 0.), "lead", ph, 7, (tx, ty, 0))
        n = 214; h = Z_WTOW/n; wd = Polygon([(0, 0)]+[(1.28*math.cos(a), 1.28*math.sin(a)) for a in np.linspace(0, math.radians(21), 4)]).union(circ(0, 0, .14, 10)); q = plan(wd, 0, h); e = s.M.assembly(s.S["F"], t+" spiral stair", "USERDEFINED", ph, 4, "Spiral stair")
        for i in range(n): a = math.radians(20*i); s.M.add(s.S["F"], "IfcMember", "Winder", q, "stair", ph, 1+min(4, i//45), (tx, ty, i*h), (math.cos(a), math.sin(a), 0), asm=e, kind="USERDEFINED", typ="Winder")
        # springers at both ends of the two vaults
        for x, e_ in ((x2, False), (x3, True)):
            q = FH[3:] if e_ == (k > 0) else FH[:2]; spr(s.S["C"], (x, k*H), -90*k, q, RISE_HI, Z_HIGH, Z0H, ph, 7, "High vault springer")
            for y, ang in ((IN, 90*k), (OUT, -90*k)): q = (FL[3:] if ((ang == -90) == e_) else FL[:2]); spr(s.S["A"], (x, k*y), ang, q, RISE_LO, Z_ARC, Z0L, ph, 3, "Aisle vault springer")
Cathedral.west = west
def outline():
    """Clear floor inside the walls."""
    x1 = -(X0+(NAVE-1)*B)-T-B; ap = Polygon([(XE, OUT)]+[(XE+OUT*math.cos(math.pi/2-k*PA), OUT*math.sin(math.pi/2-k*PA)) for k in range(APSE+1)]+[(XE, -OUT)]).buffer(0); return unary_union([sbox(x1, -OUT, XE, OUT), ap, sbox(-H, -YT, H, YT)])
def ground(s):
    M = s.M; G = s.S["G"]; link = sbox(-34.4-.97, 11, -34.4+.97, 24.5); fp = unary_union([p.buffer(.001) for p in s.fp]); s.foot = fp; strip = fp.buffer(.95, join_style=2).buffer(.4, join_style=2).buffer(-.4, join_style=2)
    M.add(G, "IfcFooting", "Strip and pad footings", parts(strip.difference(link), lambda g: plan(g.simplify(.02), -3.0, -2.0)), "footing", 1, 1, kind="STRIP_FOOTING"); M.add(G, "IfcWall", "Foundation walls", parts(fp.buffer(.12, join_style=2).difference(link), lambda g: plan(g.simplify(.01), -2.0, -.52))+parts(fp, lambda g: plan(g.simplify(.004), -.52, 0)), "concrete", 1, 2)
    for sx in (1, -1):
        for sy in (1, -1): M.add(G, "IfcFooting", "Crossing pier pad", bx(-3.2, -3.2, -4.2, 3.2, 3.2, -3.0), "footing", 1, 1, (sx*(IN-T/2), sy*(IN-T/2), 0), kind="PAD_FOOTING")
    I = outline(); s.inside = I; fl = I.difference(fp.buffer(.02)); M.add(G, "IfcSlab", "Church floor", parts(fl, lambda g: plan(g.simplify(.01), -.30, 0)), "floor", 8, 8, kind="FLOOR")
    site = sbox(-92, -52, 68, 52); M.add(G, "IfcSlab", "Ground", parts(site.difference(unary_union([I, fp.buffer(.02), sbox(-91, -8, -64.2, 8), sbox(-52, 24, -17, 41)])), lambda g: plan(g.simplify(.01), -.5, -.12)), "ground", 1, 1, kind="BASESLAB"); M.add(G, "IfcSlab", "West square", parts(sbox(-91, -8, -64.2, 8).difference(unary_union([I, fp.buffer(.02)])), lambda g: plan(g.simplify(.01), -.4, -.02)), "paving", 8, 8, kind="BASESLAB")
    F_ = s.S["F"]; a = lambda *k, **q: M.add(F_, *k, **q)
    # sanctuary: the altar stands in the crossing, facing the people on three sides
    M.add(F_, "IfcSlab", "Sanctuary steps", [bx(-4.6+.35*i, -4.6+.35*i, .15*i, 5.4, 4.6-.35*i, .15*(i+1)) for i in range(3)], "altar", 8, 8, kind="FLOOR"); M.add(F_, "IfcFurniture", "Altar", [bx(-.45, -1.2, .45, .45, 1.2, 1.32), bx(-.6, -1.4, 1.32, .6, 1.4, 1.45)], "altar", 8, 8); M.add(F_, "IfcFurniture", "Ambo", [bx(-3.3, 2.7, .3, -2.6, 3.4, 1.5)], "altar", 8, 8); M.add(F_, "IfcFurniture", "Cathedra", [bx(4.3, -.5, .45, 5.1, .5, 1.0), bx(4.95, -.5, 1.0, 5.1, .5, 2.8)], "gold", 8, 8); M.add(F_, "IfcFurniture", "Baptismal font", [cyl(0, 0, 0, .3, 1.5, 8), cyl(0, 0, .3, 1.1, .7, 8)], "altar", 8, 8, (-51, 0, 0)); M.add(F_, "IfcFurniture", "Tabernacle", [bx(-.5, -.8, 0, .5, .8, 1.3), bx(-.35, -.4, 1.3, .35, .4, 2.3)], "gold", 8, 8, (XE-1, 0, 0))
    q = [bx(-.25, -2.2, 0, .2, 2.2, .46), bx(-.30, -2.2, .46, -.24, 2.2, .92)]; n = 0
    for x in np.arange(-46.5, -9.4, .98):
        for y in (-3.45, 3.45): M.add(F_, "IfcFurniture", "Pew", q, "pew", 8, 8, (x, y, 0)); n += 1
    for k in (1, -1):
        for y in np.arange(11.4, 23.5, .98):
            for x in (-3.3, 3.3): M.add(F_, "IfcFurniture", "Pew", q, "pew", 8, 8, (x, k*y, 0), (0, -k, 0)); n += 1
    for k in (1, -1):
        for r in range(3):
            for i in range(6): M.add(F_, "IfcFurniture", "Choir stall", [bx(-1.25, 0, .2*r, 1.25, .5, .2*r+.46), bx(-1.25, .5, .2*r, 1.25, .56, .2*r+1.3)], "pew", 8, 8, (10.6+i*2.7, k*(2.6+.95*r), 0), (k, 0, 0))
    s.pews = n; s.seats = n*8                  # 4.4 m pews at 0.55 m a person
    SP = [("Nave", sbox(-(X0+(NAVE-1)*B), -H, -IN, H), 24), ("North nave aisle", sbox(-(X0+(NAVE-1)*B), IN, -IN, OUT), 12), ("South nave aisle", sbox(-(X0+(NAVE-1)*B), -OUT, -IN, -IN), 12), ("West bay", sbox(s.x3, -H, s.x3+B, H), 24), ("North tower room", sbox(s.x3, IN, s.x3+B, OUT), 12), ("South tower room", sbox(s.x3, -OUT, s.x3+B, -IN), 12), ("Crossing and sanctuary", sbox(-H, -H, H, H), 46), ("North transept", sbox(-H, IN, H, YT), 24), ("South transept", sbox(-H, -YT, H, -IN), 24), ("Choir", sbox(IN, -H, XE, H), 24), ("North choir aisle", sbox(IN, IN, XE, OUT), 12), ("South choir aisle", sbox(IN, -OUT, XE, -IN), 12)]
    hd = lambda r: Polygon([(XE+r*math.cos(math.pi/2-k*PA), r*math.sin(math.pi/2-k*PA)) for k in range(APSE+1)]); SP += [("Apse", hd(H), 24), ("Ambulatory", hd(OUT).difference(hd(IN)), 12)]; s.rooms = [(n_, P.area, P.centroid.coords[0], h) for n_, P, h in SP]
    for n_, P, h in SP: e = M.add(F_, "IfcSpace", n_, plan(P, 0, h), "space", 8, 8, kind="INTERNAL", Area=round(P.area, 1))
    import random; R = random.Random(4)
    for x, y in [(x, y) for x in range(-84, 66, 12) for y in (44,)]+[(60, y) for y in (-28, -14, 0, 14, 28)]:
        if -56 < x < -10 and y > 0: continue
        x += R.uniform(-2, 2); M.add(G, "IfcGeographicElement", "Tree", [frustum([(.25*math.cos(a), .25*math.sin(a)) for a in np.linspace(0, 6.283, 7)[:-1]], -.12, 2.4, .8)], "trunk", 8, 8, (x, y, 0)); M.add(G, "IfcGeographicElement", "Tree crown", [frustum([(2.0*math.cos(a), 2.0*math.sin(a)) for a in np.linspace(0, 6.283, 9)[:-1]], 2.4, 5, 1.5), frustum([(3.0*math.cos(a), 3.0*math.sin(a)) for a in np.linspace(0, 6.283, 9)[:-1]], 5, 9, .35)], "tree", 8, 8, (x, y, 0))
Cathedral.ground = ground
# ================================================================ one bay, stone by stone, with its centering
BAY_STEPS = ["Footings, piers, outer walls and buttresses", "Timber centering for the arcade", "Arcade arch stones, keystones last", "Aisle vault springers and rib centering", "Aisle ribs and bosses", "Aisle vault webs, one level course at a time", "Triforium and clerestory walls", "Oak roof, on before the high vault", "Flying buttresses, on before the vault pushes", "High vault springers, laid flat with no centering", "Centering for the high ribs", "High ribs, bosses last", "High vault webs, one level course at a time", "Centering struck, lead, glass and floor in"]
def bay():
    s = Cathedral("Voussoir, one bay"); M = s.M; add0, asm0 = M.add, M.assembly; now = {}; seq = lambda tag: now.get(tag, now["*"])
    def add(st, cls, name, q, tag, ph, step, *a, **k): return add0(st, cls, name, q, tag, seq(tag), 1, *a, **k)
    M.add = add; M.assembly = lambda st, n, kind, ph, step, typ=None: asm0(st, n, kind, now["*"], 1, typ)
    FH = full(W/2, RH[2], RH[3], RISE_HI, 90-math.degrees(math.atan2(W, B)), RH[0], RH[1], B/2, RH[4], RH[5]); FL = full(A/2, RL[2], RL[3], RISE_LO, 45, RL[0], RL[1], B/2, RL[4], RL[5]); xa, xb = -B/2, B/2; st = s.S
    def sprg(k_, P, ang, q, h, z, z0): e = M.assembly(st[k_], "Springer", "USERDEFINED", 1, 1, "Tas-de-charge"); s.spring(st[k_], e, P, ang, q, h, z, z0, 5 if z0 > 2 else 4, 1, 1)
    def former(st_, P, d, a, h, off, w, p0, name, half=False):
        """Timber template that holds one half arch until its key goes in."""
        ar = Arch(a, h); r = ar.R-off-.015; t = np.linspace(p0, ar.apex(ar.R-off)-(.35/r if half else 0), 9); f = lambda q, p: (ar.R-q*math.cos(p), q*math.sin(p)); ring = Polygon([f(r, p) for p in t]+[f(r-.28, p) for p in t[::-1]]); D = np.array((*d, 0.)); e = M.assembly(st_, name, "USERDEFINED", 1, 1, "Centering"); Y = np.cross(UP, D)
        for q in (-w/2+.04, w/2-.04): M.add(st_, "IfcMember", "Rib former", face(ring, -.035, .035), "centering", 1, 1, np.array(P, float)+Y*q, D, asm=e, kind="USERDEFINED", typ="Centering")
        for p in np.linspace(t[0], t[-1], max(5, round((t[-1]-t[0])*r/.45))): x, z = f(r-.03, p); M.add(st_, "IfcMember", "Lagging", bx(-.05, -w/2, -.02, .05, w/2, .02), "centering", 1, 1, np.array(P, float)+D*x+UP*z, D*math.sin(p)+UP*math.cos(p), -D*math.cos(p)+UP*math.sin(p), e, "USERDEFINED", "Centering")
    N_, S_ = F((xa, H), 0), F((xb, -H), 180); GN, GS = F((xa, OUT), 0), F((xb, -OUT), 180)
    now.update({"*": 1, "arch": 1, "pinnacle": 9, "tracery": 14, "glass": 14, "lead": 14})
    for g, n in ((GN, "north"), (GS, "south")): s.aisle_wall(g, B, LO, 1, f"{n} aisle")
    for x in (xa, xb):
        for k in (1, -1):
            f = F((x, k*H), 0 if k > 0 else 180); g = F((x, k*OUT), 0 if k > 0 else 180); s.pier(x, k*(H+T/2), 1); s.buttress(f, 0, 1); s.put(g, 0, "IfcMember", "Aisle respond", [cyl(dx, -.1, 0, 7.5, .13, 8) for dx in (-.24, 0, .24)]+[bx(-.5, -.42, 7.5, .5, 0, 8)], "shaft", 1, 1, kind="USERDEFINED", typ="Shaft")
    fp = unary_union([p.buffer(.001) for p in s.fp]); M.add(st["G"], "IfcFooting", "Footings", parts(fp.buffer(.95, join_style=2), lambda g: plan(g.simplify(.02), -3, -2)), "footing", 1, 1, kind="STRIP_FOOTING"); M.add(st["G"], "IfcWall", "Foundation walls", parts(fp.buffer(.12, join_style=2), lambda g: plan(g.simplify(.01), -2, -.3))+parts(fp, lambda g: plan(g.simplify(.004), -.3, 0)), "concrete", 1, 1)
    now.update({"*": 2, "arch": 3, "key": 3, "tracery": 14, "glass": 14, "wall": 7, "shaft": 7})
    for f in (N_, S_):
        for x0, sg in ((0, 1), (B, -1)): former(st["A"], f.p(x0, T/2, Z_ARC), (f.x*sg)[:2], LO.a, LO.h, .8, .8, .05, "Arcade centering")
        for x in (0, B): now["shaft"] = 7; now["arch"] = 7; s.wallshaft(f, x, 1)
        now["arch"] = 3; s.arch(f, 0, T/2, LO, [s.ring(LO.a, LO.h, .8, .85, .35, .36), s.ring(LO.a, LO.h, .45, T, .35, .40)], Z_ARC, 1, 1, "Arcade arch"); now["*"] = 2
        now["wall"] = 7; now["arch"] = 7; now["key"] = 7; w0 = s.arch; s.arch = lambda f_, x0, y, a_, r_, z, *q, **k: w0(f_, x0, y, a_, r_, z, *q, **k) if z > 9 else None; s.arcade_wall(f, B, LO, HI, 1, "Bay"); s.arch = w0; now.update({"arch": 3, "key": 3})
        for x in (0, B): now["*"] = 7; s.pilaster(f, x, 1); now["*"] = 2
        now["timber"] = 8; s.aisle_roof(f, B, 1)
    now.clear(); now.update({"*": 4, "springer": 4, "rib": 5, "boss": 5, "key": 5, "web": 6})
    for k in (1, -1):
        for x in (xa, xb):
            for y, ang in ((IN, 90*k), (OUT, -90*k)): sprg("A", (x, k*y), ang, FL, RISE_LO, Z_ARC, Z0L)
            s.trans((x, k*IN), (0, k), A/2, RISE_LO, Z_ARC, 1, 1, RL[2], RL[3], Z0L, "Aisle transverse arch")
            for y, sg in ((IN, k), (OUT, -k)): former(st["A"], (x, k*y, Z_ARC), (0, sg), A/2, RISE_LO, RL[3], RL[2], math.asin(Z0L/rc(A/2, RISE_LO)), "Aisle centering")
        f = N_ if k > 0 else S_; s.vault(f.p(0, T)[:2], f.ang, B, A, RISE_LO, Z_ARC, 1, "Aisle vault", RL, Z0L, 1, "00ww", courses=9)
        for (x, y), g in (((0, T), 45), ((B, T), 135), ((B, T+A), 225), ((0, T+A), -45)): former(st["A"], f.p(x, y, Z_ARC), f.d(math.cos(math.radians(g)), math.sin(math.radians(g)))[:2], RISE_LO, RISE_LO, RL[1], RL[0], math.asin(Z0L/RISE_LO), "Aisle centering", True)
    now.clear(); now.update({"*": 8, "lead": 14}); s.roof(F((xa, 0), 0), B, 1); now["*"] = 9
    for f in (N_, S_):
        for x in (0, B): s.flyer(f, x, 1)
    now.clear(); now.update({"*": 11, "springer": 10, "rib": 12, "boss": 12, "key": 12, "web": 13})
    for x in (xa, xb):
        for k in (1, -1): sprg("C", (x, k*H), -90*k, FH, RISE_HI, Z_HIGH, Z0H); former(st["C"], (x, k*H, Z_HIGH), (0, -k), W/2, RISE_HI, RH[3], RH[2], math.asin(Z0H/rc(W/2, RISE_HI)), "High centering")
        s.trans((x, -H), (0, 1), W/2, RISE_HI, Z_HIGH, 1, 1, RH[2], RH[3], Z0H, "Transverse arch")
    s.vault((xa, -H), 0, B, W, RISE_HI, Z_HIGH, 1, "High vault", RH, Z0H, 1, "00ww", courses=16)
    for x, y, g in ((xa, -H, DH), (xb, -H, 180-DH), (xb, H, 180+DH), (xa, H, -DH)): former(st["C"], (x, y, Z_HIGH), (math.cos(math.radians(g)), math.sin(math.radians(g))), RISE_HI, RISE_HI, RH[1], RH[0], math.asin(Z0H/RISE_HI), "High centering", True)
    now.clear(); now["*"] = 14; M.add(st["G"], "IfcSlab", "Floor", parts(sbox(xa, -OUT, xb, OUT).difference(fp), lambda g: plan(g, -.3, 0)), "floor", 1, 1, kind="FLOOR"); scribe(M); return s
