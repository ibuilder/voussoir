"""Support building: sacristy, hall, kitchen, offices and toilets over the plant room. x -52 to -17, y 24 to 41."""
from .build import *
from .geo import COLOR, MATERIAL
X0_, X1_, Y0_, Y1_ = -52., -17., 24., 41.; F1 = 4.2; TOP_ = 7.8; IX = (X0_+.4, X1_-.4); IY = (Y0_+.4, Y1_-.4)
COLOR.update(partition="efeae0", sroof="8b9aa0", steel="7a8790", sdoor="7a4a28", swin="9fc3dd", stairs="b9b09c", furn="b58a5c"); MATERIAL.update(support="Limestone face on concrete block", partition="Plastered block", sroof="Standing seam metal on insulation", steel="Steel", stairs="Precast concrete")
# name, x0, x1, side (S, N or A for right across), floor
G_ = [("Sacristy", -51.6, -45.1, "S"), ("Vesting room", -44.95, -38.1, "S"), ("Entrance lobby", -37.95, -32.05, "S"), ("Family room", -31.9, -26.1, "S"), ("Store", -25.95, -21.6, "S"), ("Stair A", -21.45, -17.4, "S"), ("Stair B", -51.6, -47.6, "N"), ("Choir rehearsal room", -47.45, -39.2, "N"), ("Work sacristy", -39.05, -34.3, "N"), ("Toilets", -34.15, -17.4, "N")]
U_ = [("Parish hall", -47.45, -37.35, "A"), ("Chair store", -51.6, -47.6, "S"), ("Rector's office", -37.2, -32.1, "S"), ("Parish office", -31.95, -26.1, "S"), ("Copy room", -25.95, -21.6, "S"), ("Stair A", -21.45, -17.4, "S"), ("Stair B", -51.6, -47.6, "N"), ("Meeting room", -34.2, -26.6, "N"), ("Kitchen", -26.45, -17.4, "N")]
SY = dict(S=(IY[0], 30.85), N=(33.35, IY[1]), A=IY); LIFT = sbox(-25.9, 28.5, -23.5, 30.85); LI = LIFT.buffer(-.2, join_style=2); SA, SB = sbox(-21.45, IY[0], -17.4, 30.85), sbox(-51.6, 33.35, -47.6, IY[1]); CUP = sbox(-37.25, 33.35, -34.35, 34.5)
rooms = lambda f: [(n, sbox(a, SY[s][0], b, SY[s][1])) for n, a, b, s in (G_ if f == 0 else U_)]
def shell(c):
    M = c.M; G, F_, A_ = c.S["G"], c.S["F"], c.S["F"]; P = sbox(X0_, Y0_, X1_, Y1_); b = sbox(X0_+2, Y0_, X1_, Y1_); XP = -34.4; ad = lambda st, cls, nm, q, tag="support", kd=None, step=3, **k: M.add(st, cls, nm, q, tag, 2, step, kind=kd, **k); c.sup = dict(doors=[], windows=[], rooms=[])
    bw = b.difference(b.buffer(-.3, join_style=2)).difference(sbox(XP-.8, Y0_-1, XP+.8, Y0_+1)); ad(G, "IfcSlab", "Plant room floor", plan(b, -4.2, -3.9), kd="BASESLAB"); ad(G, "IfcWall", "Plant room walls", parts(bw, lambda g: plan(g, -3.9, -.3)), kd="SOLIDWALL"); holeA = SA.buffer(-.02); ad(G, "IfcSlab", "Support building ground slab", plan(P.difference(holeA), -.3, 0), kd="FLOOR"); ad(F_, "IfcSlab", "Support building first floor", plan(P.difference(unary_union([holeA, SB.buffer(-.02), LI])), 3.9, F1), kd="FLOOR")
    ad(G, "IfcWall", "Plant stair walls", parts(SA.buffer(.15, join_style=2).difference(SA).difference(sbox(X1_-.45, 0, 0, 60)).difference(sbox(-60, 0, 0, Y0_+.31)).difference(sbox(-23, 29.4, -21, 30.5)), lambda g: plan(g, -3.9, -.3)), "partition", "SOLIDWALL"); lw = LIFT.difference(LI)
    ld = sbox(-25.2, 30.5, -24.2, 31); ad(F_, "IfcWall", "Lift shaft walls", [plan(g, z0, z1) for z0, z1, D in ((0, 2.1, 1), (2.1, 3.9, 0), (F1, F1+2.1, 1), (F1+2.1, TOP_, 0)) for g in getattr(lw.difference(ld) if D else lw, "geoms", [lw.difference(ld) if D else lw])], "partition", "SOLIDWALL"); ad(F_, "IfcTransportElement", "Lift car, 1,150 kg", bx(-25.6, 28.8, .05, -23.8, 30.4, 2.4), "steel", "ELEVATOR")
    ow = P.difference(P.buffer(-.4, join_style=2))
    for f, z in ((0, 0.), (1, F1)):
        h = 3.9 if f == 0 else TOP_; R = rooms(f); c.sup["rooms"] += [(n, g.area, f) for n, g in R]; cor = sbox(-51.6, 31.0, -17.4, 33.2) if f == 0 else sbox(-37.2, 31.0, -17.4, 33.2); lob = sbox(-51.6, 31.0, -47.6, 33.2) if f else None; solid = P.buffer(-.4, join_style=2).difference(unary_union([g for _, g in R]+[cor]+([lob] if f else []))); cup = CUP.difference(CUP.buffer(-.1, join_style=2)); solid = unary_union([solid, cup]).difference(CUP.buffer(-.1, join_style=2)) if f == 0 else unary_union([solid.difference(sbox(-37.2, 33.36, -34.35, IY[1])), cup, sbox(-34.35, 33.35, -34.2, IY[1])]); D = []; Wd = []
        def door(x, y, w, along, nm, ext=False): t = .45 if ext else .3; g = sbox(x-w/2, y-t, x+w/2, y+t) if along == "x" else sbox(x-t, y-w/2, x+t, y+w/2); D.append(g); q = bx(x-w/2, y-.03, z, x+w/2, y+.03, z+2.1) if along == "x" else bx(x-.03, y-w/2, z, x+.03, y+w/2, z+2.1); ad(F_, "IfcDoor", nm, q, "sdoor", step=8); c.sup["doors"].append((nm, w, f))
        if f == 0:
            [door(x, y, w, "x", n) for x, y, w, n in ((-48.3, 30.92, 1.2, "Sacristy door"), (-41.4, 30.92, 1.0, "Vesting room door"), (-34.9, 30.92, 2.0, "Lobby doors"), (-29.0, 30.92, 1.0, "Family room door"), (-22.4, 30.92, .9, "Store door"), (-19.4, 30.92, 1.2, "Stair A door"), (-49.6, 33.28, 1.2, "Stair B door"), (-43.3, 33.28, 1.8, "Rehearsal room doors"), (-38.0, 33.28, 1.0, "Work sacristy door"), (-26.0, 33.28, 1.4, "Toilets entry"))]; door(-34.5, 24.2, 2.4, "x", "Lobby entrance from the church", True); door(-51.8, 32.1, 1.8, "y", "West entrance", True); door(-17.2, 32.1, 1.2, "y", "East exit", True); door(-19.4, 24.2, 1.2, "x", "Stair A exit", True); door(-49.6, 40.8, 1.2, "x", "Stair B exit", True); door(-45.02, 27.5, 1.0, "y", "Sacristy to vesting room")
        else:
            [door(x, y, w, a, n) for x, y, w, a, n in ((-37.28, 32.1, 1.8, "y", "Hall doors"), (-47.52, 32.1, 1.8, "y", "Hall doors to stair B"), (-47.52, 28.0, 1.8, "y", "Chair store doors"), (-34.6, 30.92, 1.0, "x", "Rector's office door"), (-29.0, 30.92, 1.0, "x", "Parish office door"), (-22.4, 30.92, .9, "x", "Copy room door"), (-19.4, 30.92, 1.2, "x", "Stair A door"), (-49.6, 33.28, 1.2, "x", "Stair B door"), (-30.4, 33.28, 1.2, "x", "Meeting room door"), (-22.0, 33.28, 1.2, "x", "Kitchen door"))]
        for y, L in ((24.2, (-48.3, -41.6, -38.9, -29.0, -24.0) if f == 0 else (-45.2, -42.4, -39.6, -34.6, -29.0, -24.0)), (40.8, (-45.2, -41.4, -36.6, -31., -26., -21.) if f == 0 else (-45.2, -42.4, -39.6, -32., -29., -24.0, -20.6))):
            for x in L: w = 1.4; tall = f == 1 and -47 < x < -38; hz = (z+.9, z+(3.0 if tall else 2.3)) if not (f == 0 and y > 40 and x > -34) else (z+1.7, z+2.3); Wd.append((sbox(x-w/2, y-.45, x+w/2, y+.45), *hz)); ad(F_, "IfcWindow", "Support building window", bx(x-w/2, y-.03, hz[0], x+w/2, y+.03, hz[1]), "swin", step=8); c.sup["windows"].append((w, hz[1]-hz[0], f))
        lv = sorted({z, z+2.1, h, *[q for _, a, b_ in Wd for q in (a, b_)]}); du = unary_union(D)
        if f == 0: Wd.append((sbox(-44.55, 23.5, -43.45, 24.5), 2.6, 3.4)); lv = sorted({*lv, 2.6, 3.4})
        for nm, W_, tg in (("outer walls", ow, "support"), ("partitions", solid, "partition")):
            q = []
            for a, b_ in zip(lv, lv[1:]):
                m = (a+b_)/2; g = W_.difference(du) if m < z+2.1 else W_; g = g.difference(unary_union([w for w, p, r_ in Wd if p < m < r_] or [Point(0, 0)])) if tg == "support" else g; q += [plan(k.simplify(.001), a, b_) for k in getattr(g, "geoms", [g]) if k.area > .004]
            ad(F_, "IfcWall", f"Support building {'ground' if f == 0 else 'first'} floor {nm}", q, tg, "SOLIDWALL")
        for n, g in R: ad(F_, "IfcSpace", n, plan(g, z, h), "space", "INTERNAL", 8, Area=round(g.area, 1))
    # stairs
    def stair(nm, x0, z0, z1, ya, yb):
        n = round((z1-z0)/.175); m = n//2; ri = (z1-z0)/n; sg = 1 if yb > ya else -1; y_ = lambda i: ya+sg*(1.35+.28*i); w = 1.6; q = [bx(x0, *sorted((y_(i), y_(i+1)))[:1], z0+ri*i, x0+w, sorted((y_(i), y_(i+1)))[1], z0+ri*(i+1)) for i in range(m)]; yl = y_(m); q.append(bx(x0, min(yl, yl+sg*1.4), z0+ri*m-.2, x0+3.9, max(yl, yl+sg*1.4), z0+ri*m)); q += [bx(x0+2.3, sorted((y_(m-1-i), y_(m-i)))[0], z0+ri*(m+i), x0+3.9, sorted((y_(m-1-i), y_(m-i)))[1], z0+ri*(m+i+1)) for i in range(n-m)]; ad(F_ if z0 >= 0 else G, "IfcStairFlight", nm, q, "stairs", "WINDER" if 0 else "STRAIGHT", 4)
    stair("Stair A, to the plant room", -21.38, -3.9, -.0, 30.6, 24.4); stair("Stair A", -21.38, 0, F1, 30.6, 24.4); stair("Stair B", -51.55, 0, F1, 33.6, 40.6)
    ad(F_, "IfcSlab", "Stair A ground landing", bx(-21.45+.02, 29.3, -.3, -17.42, 30.83, 0), "stairs", "LANDING", 4) if 0 else None
    # roof: steel trusses every 4 m, purlins, metal skin
    cy, rz = (Y0_+Y1_)/2, 12.1; sl = lambda y: TOP_+.45+(rz-TOP_-.45)*(1-abs(y-cy)/8.5)
    for x in np.arange(X0_+1.5, X1_, 4.0):
        e = M.assembly(c.S["A"], "Support building roof truss", "TRUSS", 2, 5)
        for nm, p, q in (("Bottom chord", (Y0_+.1, TOP_+.12), (Y1_-.1, TOP_+.12)), ("Top chord", (Y0_+.2, TOP_+.34), (cy-.1, rz-.12)), ("Top chord", (Y1_-.2, TOP_+.34), (cy+.1, rz-.12)), ("Web", (cy, TOP_+.22), (cy, rz-.25)), ("Web", (cy-.15, TOP_+.22), (cy-4.2, sl(cy-4.2)-.3)), ("Web", (cy+.15, TOP_+.22), (cy+4.2, sl(cy+4.2)-.3))): M.add(c.S["A"], "IfcMember", nm, bar((0, *p), (0, *q), .15, .15, (1, 0, 0)), "steel", 2, 5, (x, 0, 0), asm=e)
    for k in (1, -1): ad(c.S["A"], "IfcRoof", "Support building roof", loft([[(X0_-.3, cy+k*8.9, sl(cy+8.9)+.3), (X1_+.3, cy+k*8.9, sl(cy+8.9)+.3)], [(X0_-.3, cy, rz+.3), (X1_+.3, cy, rz+.3)]], [[(X0_-.3, cy+k*8.9, sl(cy+8.9)+.05), (X1_+.3, cy+k*8.9, sl(cy+8.9)+.05)], [(X0_-.3, cy, rz+.05), (X1_+.3, cy, rz+.05)]]), "sroof", None, 5)
    for y0, y1 in ((Y0_, Y0_+.09), (Y1_-.09, Y1_)): ad(c.S["A"], "IfcWall", "Support building eave", bx(X0_+.31, y0, TOP_, X1_-.31, y1, TOP_+.46), kd="SOLIDWALL")
    gab = Polygon([(Y0_, TOP_), (Y1_, TOP_), (Y1_, TOP_+.42), (cy, rz), (Y0_, TOP_+.42)])
    for x in (X0_, X1_-.3): ad(c.S["A"], "IfcWall", "Support building gable", side([tuple(p) for p in gab.exterior.coords[:-1]], x, x+.3), kd="SOLIDWALL")
    for i in range(10): x = -34.85+1.2+.95*(i+.5); ad(F_, "IfcWall", "Toilet partition", bx(x-.02, 37.7, .15, x+.02, 39.5, 2.1), "partition", "PARTITIONING", 8)
    fu = lambda nm, *q, f=0: ad(F_, "IfcFurniture", nm, [bx(a, b_, z+f*F1, a1, b1, z1+f*F1) for a, b_, z, a1, b1, z1 in q], "furn", step=8)
    fu("Vestment drawers", (-51.5, 24.5, 0, -50.4, 29.5, 1.1)); fu("Sacristy counter and sacrarium", (-49.6, 24.5, 0, -46.2, 25.1, .92)); fu("Vesting cupboards", (-42.8, 24.5, 0, -40.4, 25.1, 2.2)); fu("Work counter", (-38.8, 40.0, 0, -34.5, 40.55, .92)); fu("Kitchen counter", (-26.2, 40.0, 0, -21.6, 40.55, .92), f=1); fu("Kitchen island", (-24.8, 36.4, 0, -20.8, 37.4, .92), f=1); fu("Meeting table", (-32.4, 36.0, .7, -28.6, 37.4, .76), f=1)
    for i in range(3):
        for j in range(4): fu("Hall table", (-46.4+i*3.1, 26.0+j*3.6, .7, -44.6+i*3.1, 26.8+j*3.6, .76), f=1)
LN = dict(power=(31.3, 3.62), alarm=(31.55, 3.50), sprk=(31.85, 3.40), heatF=(32.25, 3.28), heatR=(32.55, 3.13)); RX = dict(power=-34.95, alarm=-35.6, sprk=-36.05, heatF=-36.6, heatR=-36.95); SIZE = dict(power=(.1, .06), alarm=(.06, .05), sprk=.03, heatF=.025, heatR=.025)
def services(n, r):
    """Mains rise in one cupboard, run along the corridor ceiling on five levels and branch into every room."""
    from .systems import OFF, Z, XP
    U = lambda x0, y0, z0, x1, y1, z1: bx(x0, y0, z0, x1, y1, z1); ky = lambda q: "heat" if q[:4] == "heat" else q; yr = 33.95; low = {"power": [(XP+OFF["power"], 33.0)], "alarm": [(XP+OFF["alarm"], 32.0), (-35.6, 32.0)], "heatF": [(XP+OFF["heatF"], 26.5), (-36.6, 26.5)], "heatR": [(XP+OFF["heatR"], 28.2), (-36.95, 28.2)]}
    r("sprk", [(-41.0, 34.45, -2.6), (RX["sprk"], 34.45, -2.6), (RX["sprk"], 33.95, -2.6)], .05); n.eq("sprk", (-41.0, 34.45, -2.6), "IfcValve", "Sprinkler valve set", U(-41.7, 34.2, -3.2, -41.0, 34.7, -2.0), "equip", "USERDEFINED", typ="Alarm valve", more=(("sprk", (-41.7, 34.6, -2.6)),)); r("sprk", [(-41.7, 34.6, -2.6), (-43.0, 34.6, -2.6)], .05)
    for q, (yl, zl) in LN.items():
        z0 = Z[q] if q != "sprk" else -2.6; pre = [(*p, z0) for p in low.get(q, [])]; r(ky(q), [*pre, (RX[q], yr, z0), (RX[q], yr, zl), (RX[q], yr, zl+3.95)], SIZE[q])
        for f, dz in ((0, 0.), (1, 3.95)):
            z = zl+dz; xs = {RX[q]}; br = []
            for nm, g in rooms(f):
                if nm.startswith("Stair") or nm in ("Store", "Copy room", "Chair store") and q[:4] == "heat": continue
                a, b0, b, b1 = g.bounds; nb = 1 if q in ("alarm", "heatF", "heatR") else max(1, math.ceil((b-a)/4.4)); off = dict(power=0, alarm=.55, sprk=-.8, heatF=1.0, heatR=1.35)[q]
                for i in range(nb):
                    x = a+(b-a)*(i+.5)/nb+off; x = min(max(x, a+.45), b-.45) if q[:4] != "heat" else x
                    if nm in ("Work sacristy",): x += -1.3*(q in ("power", "sprk", "alarm"))
                    if nm in ("Store", "Copy room"): x = {"power": -22.6, "sprk": -23.25, "alarm": -22.2}[q]
                    sides = [("S", b0), ("N", b1)] if (b1-b0) > 9 else [("S" if b0 < 30 else "N", b0 if b0 < 30 else b1)]
                    for sd, ye in sides: br.append((nm, x, sd, ye, g))
            hs = sorted({x for _, x, *_ in br}|xs); hs = [x for x in hs]; r(ky(q), [(RX[q], yr, z), (RX[q], yl, z)], SIZE[q]); r(ky(q), [(x, yl, z) for x in hs], SIZE[q])
            for nm, x, sd, ye, g in br:
                sg = -1 if sd == "S" else 1; y1 = SY["S"][1] if sd == "S" else SY["N"][0]; dep = abs(ye-y1); fr = (.28, .78 if nm != "Vesting room" else .55) if q in ("power", "sprk") else (.5,); P = [(x, y1+sg*dep*k, z) for k in fr]
                if q[:4] == "heat": P = [(x, y1+sg*dep*.45, z)]
                r(ky(q), [(x, yl, z), *P], SIZE[q] if q[:4] == "heat" else .012 if q != "sprk" else .016)
                for p in P:
                    zc = 2.95+dz
                    if q == "power": r(q, [p, (p[0], p[1], zc)], .01); n.eq(q, (p[0], p[1], zc), "IfcLightFixture", "Room light", U(p[0]-.5, p[1]-.1, zc-.08, p[0]+.5, p[1]+.1, zc), "lamp", "POINTSOURCE", 0.)
                    if q == "sprk": r(q, [p, (p[0], p[1], zc)], .013); n.eq(q, (p[0], p[1], zc), "IfcFireSuppressionTerminal", "Sprinkler", cyl(0, 0, -.06, 0, .03, 6), "sprk", "SPRINKLER", 0., o=(p[0], p[1], zc))
                    if q == "alarm": r(q, [p, (p[0], p[1], zc)], .01); n.eq(q, (p[0], p[1], zc), "IfcSensor", "Room smoke detector", cyl(0, 0, -.06, 0, .06, 8), "alarm", "SMOKESENSOR", 0., o=(p[0], p[1], zc))
                if q == "heatF": y = P[0][1]; s_ = sg; n.eq("heat", (x, y, z), "IfcUnitaryEquipment", "Fan coil", U(x-.3, min(y, y+s_*.6), z-.3, x+.65, max(y, y+s_*.6), z+.05), "equip", "USERDEFINED", typ="Fan coil", more=(("heat", (x+.35, y, z-.15)),))
    x = -18.5; r("water", [(x, 39.6, Z["water"]), (x, 39.6, F1+.75)], .012); r("drain", [(x, 38.9, Z["drain"]), (x, 38.9, F1+.6)], .025); n.eq("water", (x, 39.6, F1+.75), "IfcSanitaryTerminal", "Kitchen sink", U(x-.5, 38.7, F1+.6, x+.5, 39.55, F1+.9), "equip", "SINK", more=(("drain", (x, 38.9, F1+.6)),))
