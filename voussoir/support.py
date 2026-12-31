"""Support building: sacristy, hall, kitchen, offices and toilets over the plant room. x -52 to -17, y 24 to 41."""
from .build import *
from .geo import COLOR, MATERIAL
X0_, X1_, Y0_, Y1_ = -52., -17., 24., 41.; F1 = 4.2; TOP_ = 7.8; IX = (X0_+.4, X1_-.4); IY = (Y0_+.4, Y1_-.4)
COLOR.update(partition="efeae0", sroof="8b9aa0", steel="7a8790", sdoor="7a4a28", swin="9fc3dd", stairs="b9b09c", furn="b58a5c"); MATERIAL.update(support="Limestone face on concrete block", partition="Plastered block", sroof="Standing seam metal on insulation", steel="Steel", stairs="Precast concrete")
# name, x0, x1, side (S, N or A for right across), floor
G_ = [("Sacristy", -51.6, -45.1, "S"), ("Vesting room", -44.95, -38.1, "S"), ("Entrance lobby", -37.95, -32.05, "S"), ("Family room", -31.9, -26.1, "S"), ("Store", -25.95, -21.6, "S"), ("Stair A", -21.45, -17.4, "S"), ("Stair B", -51.6, -47.6, "N"), ("Choir rehearsal room", -47.45, -39.2, "N"), ("Work sacristy", -39.05, -34.3, "N"), ("Toilets", -34.15, -17.4, "N")]
U_ = [("Parish hall", -47.45, -37.35, "A"), ("Chair store", -51.6, -47.6, "S"), ("Rector's office", -37.2, -32.1, "S"), ("Parish office", -31.95, -26.1, "S"), ("Copy room", -25.95, -21.6, "S"), ("Stair A", -21.45, -17.4, "S"), ("Stair B", -51.6, -47.6, "N"), ("Meeting room", -34.2, -26.6, "N"), ("Kitchen", -26.45, -17.4, "N")]
SY = dict(S=(IY[0], 30.85), N=(33.35, IY[1]), A=IY); LIFT = sbox(-25.9, 28.5, -23.5, 30.85); LI = LIFT.buffer(-.2, join_style=2); SA, SB = sbox(-21.45, IY[0], -17.4, 30.85), sbox(-51.6, 33.35, -47.6, IY[1]); CUP = sbox(-37.25, 33.35, -34.35, 34.5)
BEAM = (.544, .212, .0131, .0212); STEEL = {30.92: (-49.7, -44., -38., -32.6, -27., -21.62), 33.28: (-49.7, -44., -38., -32.6, -27., -22., -17.3)}          # W530x123
DOOR = {"Sacristy": -49.1, "Vesting room": -40.7, "Entrance lobby": -36.1, "Family room": -28.3, "Store": -21.75, "Choir rehearsal room": -42.2, "Work sacristy": -38.7, "Toilets": -25.1, "Rector's office": -35.3, "Parish office": -28.3, "Copy room": -21.75, "Meeting room": -29.6, "Kitchen": -21.2}          # where each light switch goes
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
    # plant room steel: two lines of beams under the corridor walls, which carry both floors above
    d, w_, tw, tf = BEAM; prof = [(-w_/2, 0), (w_/2, 0), (w_/2, tf), (tw/2, tf), (tw/2, d-tf), (w_/2, d-tf), (w_/2, d), (-w_/2, d), (-w_/2, d-tf), (-tw/2, d-tf), (-tw/2, tf), (-w_/2, tf)]
    for y, L in STEEL.items():
        for a, b_ in zip(L, L[1:]): ad(G, "IfcBeam", "Plant room beam", side([(y+u, -.3-d+v) for u, v in prof], a+.005, b_-.005), "steel", "BEAM", 4)
        for x in L[1:-1]: ad(G, "IfcColumn", "Plant room column", [bx(x-.1, y-.1, -3.88, x+.1, y+.1, -.3-d), bx(x-.15, y-.15, -3.9, x+.15, y+.15, -3.88)], "steel", "COLUMN", 4); ad(G, "IfcFooting", "Plant room column pad", bx(x-.75, y-.75, -4.7, x+.75, y+.75, -4.2), "footing", "PAD_FOOTING", 1)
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
COR = dict(power=((-49.2, -44.9, -39.6, -32.2, -27.5, -23., -18.4), (-36.2, -30.0, -25.0, -19.0)), sprk=((-49.4, -46.5, -42.8, -39.6, -37.4, -33.4, -29.1, -25., -20.6), (-35.2, -31.4, -27.4, -23.4, -19.4)), alarm=((-44.2, -34.2, -26.6, -19.), (-33.6, -24.2)))
COLOR.update(outlet="f2f2f2")
FRESH = {"Parish hall": (230, 2.5, .3), "Choir rehearsal room": (40, 5., .3), "Meeting room": (28, 2.5, .3), "Kitchen": (6, 3.8, .6), "Sacristy": (4, 2.5, .3), "Vesting room": (12, 2.5, .3), "Entrance lobby": (12, 2.5, .3), "Family room": (10, 2.5, .3), "Work sacristy": (3, 2.5, .3), "Rector's office": (3, 2.5, .3), "Parish office": (4, 2.5, .3), "Copy room": (1, 2.5, .3)}          # people, liters a second each, liters a second per m2, after ASHRAE 62.1
def fresh():
    """Outdoor air for each room and extract from the wet rooms, m3 a second."""
    A = {n: g.area for f in (0, 1) for n, g in rooms(f)}; L = {n: (p*a+A[n]*b)/1000 for n, (p, a, b) in FRESH.items()}; return dict(rooms=L, supply=sum(L.values()), toilets=11*35/1000)
def ventilate(n, r):
    """One heat recovery unit in the roof space. Ducts reach the upper rooms from above and the ground floor through the service cupboard."""
    U = lambda *q: bx(*q); up = 8.35; hi = 8.95; lo = 2.85; M_, B1, B2 = (.6, .3), (.4, .3), (.3, .25)
    n.eq("vent", (-33.0, 31.7, up), "IfcUnitaryEquipment", "Heat recovery unit, 1.5 m³ a second", U(-33.6, 31.7, 8.1, -31.4, 33.3, 9.3), "equip", "AIRHANDLER", 0., more=(("vent", (-32.0, 32.1, 9.3)), ("ext", (-33.0, 33.3, up)), ("ext", (-32.0, 32.9, 9.3)), ("power", (-32.7, 31.9, 8.1))))
    r("power", [(-32.7, LN["power"][0], LN["power"][1]+3.95), (-32.7, 31.9, LN["power"][1]+3.95), (-32.7, 31.9, 8.1)], .012)
    for sy, y0, y1, nm in (("vent", 32.1, 29.0, "Fresh air roof hood"), ("ext", 32.9, 36.0, "Exhaust roof hood")): r(sy, [(-32.0, y0, 9.3), (-32.0, y0, 9.75), (-32.0, y1, 9.75), (-32.0, y1, 11.2)], (.5, .5)); n.eq(sy, (-32.0, y1, 11.2), "IfcAirTerminal", nm, U(-32.4, y1-.4, 11.2, -31.6, y1+.4, 11.6), sy, "LOUVRE", 0.)
    gr = lambda sy, p, q, nm: n.eq(sy, p, "IfcAirTerminal", nm, q, sy, "DIFFUSER" if sy == "vent" else "GRILLE", 0.)
    # roof space, supply on the south side
    ys = 29.9; S_ = {-44.5: (27.0, 31.9), -40.5: (27.0, 31.9), -36.33: (27.0,), -28.6: (27.0,), -24.5: (27.0,)}; r("vent", [(-33.0, 31.7, up), (-33.0, ys, up)], M_); r("vent", [(x, ys, up) for x in sorted({*S_, -33.0, -36.33})], M_)
    for x, Y in S_.items():
        for y in Y: r("vent", [(x, ys, up), (x, y, up), (x, y, 7.8)], B2); gr("vent", (x, y, 7.8), U(x-.3, y-.3, 7.72, x+.3, y+.3, 7.8), "Ceiling diffuser")
    for x, y in ((-28.6, 36.6), (-24.5, 36.9)): r("vent", [(x, ys, up), (x, ys, hi), (x, y, hi), (x, y, 7.8)], B2); gr("vent", (x, y, 7.8), U(x-.3, y-.3, 7.72, x+.3, y+.3, 7.8), "Ceiling diffuser")
    # roof space, extract on the north side
    yn = 35.1; N_ = {-44.5: 38.4, -40.5: 38.4, -32.5: 38.4, -20.5: 37.6}; r("ext", [(-33.0, 33.3, up), (-33.0, yn, up)], M_); r("ext", [(x, yn, up) for x in sorted({*N_, -33.0, -35.29})], M_)
    for x, y in N_.items(): r("ext", [(x, yn, up), (x, y, up), (x, y, 7.8)], B2); gr("ext", (x, y, 7.8), U(x-.3, y-.3, 7.72, x+.3, y+.3, 7.8), "Extract grille")
    # down the cupboard to the ground floor corridor
    yd = 34.26; R_ = (.5, .22); r("vent", [(-36.33, ys, up), (-36.33, ys, hi), (-36.33, yd, hi)], B1); r("vent", [(-36.33, yd, hi), (-36.33, yd, lo)], R_); r("ext", [(-35.29, yn, up), (-35.29, yd, up)], B1); r("ext", [(-35.29, yd, up), (-35.29, yd, lo)], R_)
    a, b = 31.75, 32.6; r("vent", [(-36.33, yd, lo), (-36.33, a, lo)], B1); GS_ = {-47.0: "S", -43.0: "S", -33.6: "S", -30.6: "S", -45.5: "N", -41.0: "N", -38.3: "N"}; r("vent", [(x, a, lo) for x in sorted({*GS_, -36.33})], B1)
    for x, sd in GS_.items(): y = 30.85 if sd == "S" else 33.35; sg = -1 if sd == "S" else 1; r("vent", [(x, a, lo), (x, y, lo)], B2); gr("vent", (x, y, lo), U(x-.25, min(y, y+sg*.05), lo-.15, x+.25, max(y, y+sg*.05), lo+.15), "Wall grille")
    r("ext", [(-35.29, yd, lo), (-35.29, b, lo)], B1); r("ext", [(-35.29, b, lo), (-30.0, b, lo), (-21.6, b, lo)], B1)
    for x in (-30.0, -21.6): r("ext", [(x, b, lo), (x, 36.6, lo)], B2); gr("ext", (x, 36.6, lo), U(x-.2, 36.6, lo-.15, x+.2, 36.65, lo+.15), "Extract grille")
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
                if nm.startswith("Stair") and (f == 0 or q[:4] == "heat") or nm in ("Store", "Copy room", "Chair store") and q[:4] == "heat": continue
                a, b0, b, b1 = g.bounds; nb = 1 if q in ("alarm", "heatF", "heatR") or nm == "Work sacristy" else max(1, math.ceil((b-a)/4.4)); off = dict(power=0, alarm=.55, sprk=-.8, heatF=1.0, heatR=1.35)[q]
                for i in range(nb):
                    x = a+(b-a)*(i+.5)/nb+off; x = min(max(x, a+.45), b-.45) if q[:4] != "heat" else x
                    if nm in ("Work sacristy",): x = {"power": -37.97, "sprk": -38.77, "alarm": -37.42, "heatF": -38.17, "heatR": -37.82}[q]
                    if nm in ("Store", "Copy room"): x = {"power": -22.6, "sprk": -23.25, "alarm": -22.2}[q]
                    sides = [("S", b0), ("N", b1)] if (b1-b0) > 9 else [("S" if b0 < 30 else "N", b0 if b0 < 30 else b1)]
                    for sd, ye in sides: br.append((nm, x, sd, ye, g, i, nb))
            spur = COR.get(q, ((), ()))[f]; hs = sorted({x for _, x, *_ in br}|xs|set(spur)|({-32.7} if q == "power" and f else set())); hs = [x for x in hs]; r(ky(q), [(RX[q], yr, z), (RX[q], yl, z)], SIZE[q]); r(ky(q), [(x, yl, z) for x in hs], SIZE[q])
            for x in spur:                                     # the corridor itself
                p = (x, yl if q == "power" else 33.0, 2.95+dz); r(q, [(x, yl, z), *([] if q == "power" else [(x, 33.0, z)]), p], .012 if q != "sprk" else .016)
                if q == "power": n.eq(q, p, "IfcLightFixture", "Room light", U(x-.5, p[1]-.1, p[2]-.08, x+.5, p[1]+.1, p[2]), "lamp", "POINTSOURCE", 0.)
                if q == "sprk": n.eq(q, p, "IfcFireSuppressionTerminal", "Sprinkler", cyl(0, 0, -.06, 0, .03, 6), "sprk", "SPRINKLER", 0., o=p)
                if q == "alarm": n.eq(q, p, "IfcSensor", "Room smoke detector", cyl(0, 0, -.06, 0, .06, 8), "alarm", "SMOKESENSOR", 0., o=p)
            for nm, x, sd, ye, g, i, nb in br:
                sg = -1 if sd == "S" else 1; y1 = SY["S"][1] if sd == "S" else SY["N"][0]; dep = abs(ye-y1); fr = (.28, .78 if nm != "Vesting room" else .55) if q in ("power", "sprk") else (.5,); P = [(x, y1+sg*dep*k, z) for k in fr]
                if q[:4] == "heat": P = [(x, y1+sg*dep*.45, z)]
                near = min(range(nb), key=lambda t: abs(g.bounds[0]+(g.bounds[2]-g.bounds[0])*(t+.5)/nb-DOOR.get(nm, 0)))
                sw = [(x, y1+sg*.03, z)] if q == "power" and nm in DOOR and i == near else []
                if sw: X_ = DOOR[nm]; t_ = (X_, sw[0][1], 1.1+dz); r(q, [sw[0], (X_, sw[0][1], z), t_], .01); n.eq(q, t_, "IfcSwitchingDevice", "Light switch", U(X_-.04, *sorted((y1, y1+sg*.05))[:1], t_[2]-.06, X_+.04, sorted((y1, y1+sg*.05))[1], t_[2]), "outlet", "TOGGLESWITCH", 0.)
                if q == "sprk" and nm == "Work sacristy":
                    for p in P: e_ = (-35.2, p[1]+.35, 2.95+dz); r(q, [(x, p[1]+.35, z), (-35.2, p[1]+.35, z), e_], .013); n.eq(q, e_, "IfcFireSuppressionTerminal", "Sprinkler", cyl(0, 0, -.06, 0, .03, 6), "sprk", "SPRINKLER", 0., o=e_)
                if q == "power" and not nm.startswith("Stair"):
                    hz = 1.1 if nm in ("Kitchen", "Toilets", "Work sacristy") else .45
                    for edge, sx in ((g.bounds[0], 1), (g.bounds[2], -1)):
                        if (i == 0 if sx > 0 else i == nb-1):
                            for p in P:
                                X_ = edge+sx*.02; pts = [p, *([(-35.4, p[1], z)] if nm == "Work sacristy" and sx < 0 else []), (X_, p[1], z)]
                                if len(pts) > 2: e_ = (-35.4, p[1], 2.95+dz); r(q, [pts[1], e_], .01); n.eq(q, e_, "IfcLightFixture", "Room light", U(-35.9, p[1]-.1, e_[2]-.08, -34.9, p[1]+.1, e_[2]), "lamp", "POINTSOURCE", 0.)
                                if nm == "Parish hall" and sx < 0 and sd == "S" and p == P[0]: pts.append((X_, p[1], 1.1+dz)); n.eq(q, pts[-1], "IfcSwitchingDevice", "Light switch", U(*sorted((edge, edge+sx*.05))[:1], p[1]-.04, 1.04+dz, sorted((edge, edge+sx*.05))[1], p[1]+.04, 1.1+dz), "outlet", "TOGGLESWITCH", 0.)
                                pts.append((X_, p[1], hz+dz)); r(q, pts, .01); n.eq(q, pts[-1], "IfcOutlet", "Double outlet", U(*sorted((edge, edge+sx*.05))[:1], p[1]-.06, hz+dz-.08, sorted((edge, edge+sx*.05))[1], p[1]+.06, hz+dz), "outlet", "POWEROUTLET", 0.)
                r(ky(q), [(x, yl, z), *sw, *([t for p in P for t in (p, (x, p[1]+.35, z))] if q == "sprk" and nm == "Work sacristy" else P)], SIZE[q] if q[:4] == "heat" else .012 if q != "sprk" else .016)
                for p in P:
                    zc = 2.95+dz
                    if q == "power": r(q, [p, (p[0], p[1], zc)], .01); n.eq(q, (p[0], p[1], zc), "IfcLightFixture", "Room light", U(p[0]-.5, p[1]-.1, zc-.08, p[0]+.5, p[1]+.1, zc), "lamp", "POINTSOURCE", 0.)
                    if q == "sprk": r(q, [p, (p[0], p[1], zc)], .013); n.eq(q, (p[0], p[1], zc), "IfcFireSuppressionTerminal", "Sprinkler", cyl(0, 0, -.06, 0, .03, 6), "sprk", "SPRINKLER", 0., o=(p[0], p[1], zc))
                    if q == "alarm": r(q, [p, (p[0], p[1], zc)], .01); n.eq(q, (p[0], p[1], zc), "IfcSensor", "Room smoke detector", cyl(0, 0, -.06, 0, .06, 8), "alarm", "SMOKESENSOR", 0., o=(p[0], p[1], zc))
                if q == "heatF": y = P[0][1]; s_ = sg; n.eq("heat", (x, y, z), "IfcUnitaryEquipment", "Fan coil", U(x-.3, min(y, y+s_*.6), z-.3, x+.65, max(y, y+s_*.6), z+.05), "equip", "USERDEFINED", typ="Fan coil", more=(("heat", (x+.35, y, z-.15)),))
    x = -18.5; r("water", [(x, 39.6, Z["water"]), (x, 39.6, F1+.75)], .012); r("drain", [(x, 38.9, Z["drain"]), (x, 38.9, F1+.6)], .025); n.eq("water", (x, 39.6, F1+.75), "IfcSanitaryTerminal", "Kitchen sink", U(x-.5, 38.7, F1+.6, x+.5, 39.55, F1+.9), "equip", "SINK", more=(("drain", (x, 38.9, F1+.6)),))
    ventilate(n, r)
