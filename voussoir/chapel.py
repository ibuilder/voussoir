"""A parish chapel of two bays, cut from the cathedral's aisle vault. The east bay goes up first and is the full-size test bay. x runs east, y north, origin in the middle of the floor."""
from .build import *
from .systems import Net
from . import support          # shares its colors for outlets and plant
from shapely.geometry import LineString
ZS, ZW, ZR = 4.0, 8.7, 13.9                  # vault springs, wall head, ridge
HX_, HY = B, A/2                              # half length and half width inside
STEPS_C = ["First bay: footings on rock", "First bay: walls, buttresses and window arches", "First bay: springers, ribs and boss on centering", "First bay: vault webs close. The test bay stands", "Second bay: footings", "Second bay: walls, west door and window", "Second bay: ribs and boss", "Second bay: vault webs", "Gables, oak roof and lead", "Heat, light, rain pipes and glass", "Floor, altar, pews and bell"]
BUT = [(0, 0), (1.5, 0), (1.5, 3.6), (1.0, 4.4), (1.0, 6.4), (0, 7.9)]          # buttress, out and up
SEATS_C = 39; WHEEL = 2; DOOR_C = Arch(.8, 1.35)
class Chapel(Cathedral):
    def __init__(s):
        s.M = M = Model("Voussoir, parish chapel"); s.S = {k: M.storey(n, z) for k, n, z in (("G", "00 Ground and foundations", 0.), ("F", "01 Floor", 0.), ("A", "02 Vault", ZS), ("R", "03 Roof", ZW))}; s.fp = []; add = M.add
        def late(st, cls, name, q, tag, ph, step, *a, **k): return add(st, cls, name, q, tag, 10 if tag in ("glass", "tracery") else ph, 1, *a, **k)
        M.add = late; asm = M.assembly; M.assembly = lambda st, n, kind, ph, step, typ=None: asm(st, n, kind, ph, 1, typ)
    def st(s, z): return s.S["F" if z < ZS-.01 else "A" if z < ZW-.01 else "R"]
def chapel():
    s = Chapel(); M = s.M; FL = full(A/2, RL[2], RL[3], RISE_LO, 45, RL[0], RL[1], B/2, RL[4], RL[5]); CR = ((A/2, -45, RL[4], RL[5], -1), (RISE_LO, 0, RL[0], RL[1], 0), (A/2, 45, RL[4], RL[5], 1)); out = sbox(-HX_-T, -HY-T, HX_+T, HY+T); inn = sbox(-HX_, -HY, HX_, HY)
    # ------------------------------------------------ walls, one bay at a time. Windows are the aisle window on lower ground
    for x0, ph, nm in ((0., 2, "East bay"), (-B, 6, "West bay")):
        for side_, f in (("north", F((x0, HY), 0)), ("south", F((x0+B, -HY), 180))):
            s.wall(f, sbox(0, 0, B, ZW).difference(s.window(f, 0, LO, 1.1, ZS, 1.5, T, ph, f"{nm} {side_}")), 0, T, 0, f"{nm} {side_} wall", ph, 1); s.string(f, .02 if side_ == "north" else .02, B-.02, T, 1.05, ph)
        e_ = 1 if x0 == 0 else -1
        for k in (1, -1): M.add(s.S["F"], "IfcWall", "Corner stones", bx(min(e_*HX_, e_*(HX_+T)), min(k*HY, k*(HY+T)), 0, max(e_*HX_, e_*(HX_+T)), max(k*HY, k*(HY+T)), ZW), "wall", ph, 1); g = F((e_*(HX_+.5), k*HY), 0 if k > 0 else 180); s.put(g, 0, "IfcWall", "Buttress", side([(T+a_, b_) for a_, b_ in BUT], -.5, .5), "buttress", ph, 1, kind="USERDEFINED", typ="Buttress")
    fe, fw = F((HX_, HY), -90), F((-HX_, -HY), 90)
    s.wall(fe, sbox(0, 0, A, ZW).difference(s.window(fe, 0, LO, 1.1, ZS, 2.7, T, 2, "East")), 0, T, 0, "East wall", 2, 1); s.string(fe, -T+.02, A+T-.02, T, 1.05, 2)
    dr = affinity.translate(DOOR_C.opening(DOOR_C.R, 2.05, 0), A/2-DOOR_C.a); ring = DOOR_C.opening(DOOR_C.R+.35, 2.05, 2.049); ring = affinity.translate(ring, A/2-DOOR_C.a); s.arch(fw, A/2-DOOR_C.a, T/2, DOOR_C, [s.ring(DOOR_C.a, DOOR_C.h, 0., T-.1, .35, .32, c=.12)], 2.05, 6, 1, "West door arch", "portal")
    s.wall(fw, sbox(0, 0, A, ZW).difference(unary_union([s.window(fw, 0, LO, 1.1, ZS, ZS+.45, T, 6, "West", 1), dr, ring])), 0, T, 0, "West wall", 6, 1); s.put(fw, 0, "IfcDoor", "West doors", face(dr.buffer(-.015), .45, .52), "door", 10, 1)
    # middle buttresses share the line between the bays, so they belong to the first
    for k in (1, -1): g = F((0, k*HY), 0 if k > 0 else 180); s.put(g, 0, "IfcWall", "Buttress", side([(T+a_, b_) for a_, b_ in BUT], -.5, .5), "buttress", 2, 1, kind="USERDEFINED", typ="Buttress"); s.put(g, 0, "IfcMember", "Respond", [cyl(dx, -.1, 0, ZS-.5, .13, 8) for dx in (-.24, 0, .24)]+[bx(-.5, -.42, ZS-.5, .5, 0, ZS)], "shaft", 2, 1, kind="USERDEFINED", typ="Shaft")
    for ex in (1, -1):
        for k in (1, -1): M.add(s.S["F"], "IfcMember", "Corner shaft", [cyl(ex*(HX_-.14), k*(HY-.14), 0, ZS-.5, .13, 8), bx(min(ex*HX_, ex*(HX_-.42)), min(k*HY, k*(HY-.42)), ZS-.5, max(ex*HX_, ex*(HX_-.42)), max(k*HY, k*(HY-.42)), ZS)], "shaft", 2 if ex > 0 else 6, 1, kind="USERDEFINED", typ="Shaft")
    # ------------------------------------------------ vault: the same springers, ribs, webs and bosses as an aisle
    def spr(P, ang, q, ph): e = M.assembly(s.S["A"], "Vault springer", "USERDEFINED", ph, 1, "Tas-de-charge"); s.spring(s.S["A"], e, P, ang, q, RISE_LO, ZS, Z0L, 4, ph, 1)
    for k in (1, -1): spr((0, k*HY), -90*k, FL, 3)
    for ex, ph in ((1, 3), (-1, 7)):
        for k in (1, -1): spr((ex*HX_, k*HY), {(1, 1): 225, (1, -1): 135, (-1, 1): -45, (-1, -1): 45}[ex, k], CR, ph)
    s.trans((0, -HY), (0, 1), A/2, RISE_LO, ZS, 3, 1, RL[2], RL[3], Z0L, "Middle arch")
    n0 = len(M.reg)
    for x0, ph, ed, nm in ((0., 3, "0www", "East bay vault"), (-B, 7, "w0ww", "West bay vault")): s.vault((x0, -HY), 0, B, A, RISE_LO, ZS, ph, nm, RL, Z0L, 1, ed)
    # the webs follow the ribs by one step
    for i, r in enumerate(M.reg):
        if r[4] == "web": e, key, o, a, tag, ph = r; [L.remove(e) for q, L in M.psets.items() if e in L]; M.psets.setdefault((tag, ph+1, 1, ()), []).append(e); M.reg[i] = (e, key, o, a, tag, ph+1); v = M.ev[e.id()]; M.vol[(tag, ph)] -= v; M.vol[(tag, ph+1)] = M.vol.get((tag, ph+1), 0)+v
    # ------------------------------------------------ gables, bell cote, roof
    hw = HY+T; sl = lambda y: ZW+.35+(ZR+.45-ZW-.35)*(1-abs(y-A/2)/hw)
    for f, nm in ((fe, "East"), (fw, "West")):
        G = Polygon([(-T, ZW), (A+T, ZW), (A+T, sl(A+T)), (A/2, sl(A/2)), (-T, sl(-T))])
        if nm == "West": cote = sbox(A/2-.75, 13.0, A/2+.75, 16.4); G = unary_union([G, cote, Polygon([(A/2-.85, 16.4), (A/2+.85, 16.4), (A/2, 17.7)])]).difference(lancet(A/2, .85, 14.6, 15.6, .6))
        s.wall(f, G, .35, 1.05, ZW, f"{nm} gable", 9, 1); s.string(f, -T+.02, A+T-.02, 1.05, ZW+.02, 9)
    s.put(fe, 14, "IfcMember", "Gable cross", [bx(A/2-.09, .61, ZR+.35, A/2+.09, .79, ZR+2.0), bx(A/2-.5, .61, ZR+1.3, A/2+.5, .79, ZR+1.48)], "pinnacle", 9, 1, kind="USERDEFINED", typ="Cross")
    s.put(fw, 15, "IfcFurniture", "Bell, 0.7 m", [frustum([(A/2+.33*math.cos(t), .7+.33*math.sin(t)) for t in np.linspace(0, 2*math.pi, 13)[:-1]], 14.85, 15.45, .55), frustum([(A/2+.05*math.cos(t), .7+.05*math.sin(t)) for t in np.linspace(0, 2*math.pi, 7)[:-1]], 15.45, 16.1, 1.)], "gold", 11, 1)
    e_, L_ = HY+T+.18, 2*(HX_+.35); rf = F((-HX_-.35, 0), 0); P = Polygon([(-e_, ZW+.02), (0, ZR), (e_, ZW+.02), (e_, ZW-.14), (0, ZR-.20), (-e_, ZW-.14)]).difference(sbox(-hw, 0, hw, ZW+.0)); P = max(getattr(P, "geoms", [P]), key=lambda g: g.area)
    s.put(rf, 9, "IfcRoof", "Lead roof", side(P, .01, L_-.01), "lead", 9, 1); n = 8; h = lambda y: ZW+.30+(ZR-.35-ZW-.30)*(1-abs(y)/4.05)
    for i in range(n):
        x = -HX_-.35+(i+.5)*L_/n; a = M.assembly(s.S["R"], "Oak truss", "TRUSS", 9, 1)
        for nm, p, q, w, d in (("Tie beam", (-4.05, ZW+.13), (4.05, ZW+.13), .20, .24), ("Rafter", (-4.0, h(4.0)), (0, ZR-.36), .14, .18), ("Rafter", (4.0, h(4.0)), (0, ZR-.36), .14, .18), ("Collar", (-1.9, h(2.1)), (1.9, h(2.1)), .14, .16), ("King post", (0, ZW+.25), (0, ZR-.5), .16, .16)): M.add(s.S["R"], "IfcBeam" if nm in ("Tie beam", "Collar") else "IfcMember", nm, bar((0, *p), (0, *q), w, d, (1, 0, 0)), "timber", 9, 1, (x, 0, 0), asm=a)
    # ------------------------------------------------ ground
    but = unary_union([sbox(x-.5, *sorted((k*(HY+T), k*(HY+T+1.5)))[:1], x+.5, sorted((k*(HY+T), k*(HY+T+1.5)))[1]) for x in (-HX_-.5, 0, HX_+.5) for k in (1, -1)]); foot = unary_union([out, but]).difference(inn); s.foot = foot
    for half, ph, nm in ((sbox(-.5, -20, 20, 20), 1, "First bay"), (sbox(-20, -20, -.5, 20), 5, "Second bay")):
        M.add(s.S["G"], "IfcFooting", f"{nm} strip footing", parts(foot.buffer(.4, join_style=2).intersection(half), lambda g: plan(g, -1.5, -.9)), "footing", ph, 1, kind="STRIP_FOOTING"); M.add(s.S["G"], "IfcWall", f"{nm} foundation wall", parts(foot.intersection(half), lambda g: plan(g, -.9, 0)), "concrete", ph, 1)
    M.add(s.S["G"], "IfcSlab", "Floor base", plan(inn.buffer(-.01, join_style=2), -.40, -.24), "concrete", 5, 1, kind="BASESLAB"); M.add(s.S["G"], "IfcSlab", "Stone floor", plan(inn.buffer(-.01, join_style=2), -.12, 0), "floor", 11, 1, kind="FLOOR"); M.add(s.S["G"], "IfcSlab", "Door sill", bx(-HX_-T, -.8, 0, -HX_, .8, .02), "floor", 11, 1, kind="FLOOR")
    M.add(s.S["G"], "IfcSlab", "Ground", parts(sbox(-16, -12, 14, 12).difference(unary_union([out, but])).buffer(0), lambda g: plan(g, -.4, -.03)), "ground", 1, 1, kind="BASESLAB"); M.add(s.S["G"], "IfcSlab", "Path", bx(-16, -1.2, -.03, -HX_-T, 1.2, .0), "paving", 11, 1, kind="BASESLAB")
    # ------------------------------------------------ fittings: altar in the test bay, people in both
    a = lambda *k, **q: M.add(s.S["F"], *k, **q)
    a("IfcSlab", "Sanctuary step", bx(2.6, -HY+.75, 0, HX_-.02, HY-.75, .15), "altar", 11, 1, kind="FLOOR"); a("IfcFurniture", "Altar", [bx(4.0, -.7, .15, 4.7, .7, 1.05), bx(3.9, -.85, 1.05, 4.8, .85, 1.15)], "altar", 11, 1); a("IfcFurniture", "Ambo", bx(2.9, 1.3, .15, 3.4, 1.85, 1.3), "altar", 11, 1); a("IfcFurniture", "Tabernacle", [bx(5.4, -.4, .15, 5.9, .4, 1.2), bx(5.45, -.25, 1.2, 5.85, .25, 1.75)], "gold", 11, 1); a("IfcFurniture", "Presider's chair", [bx(5.2, -1.8, .15, 5.7, -1.2, .6), bx(5.6, -1.8, .6, 5.7, -1.2, 1.4)], "pew", 11, 1); a("IfcFurniture", "Font", [cyl(-5.1, -2.0, 0, .9, .3, 8)], "altar", 11, 1)
    q = [bx(-.22, -.95, 0, .2, .95, .45), bx(-.28, -.95, .45, -.22, .95, .9)]; X_ = [-4.15+.92*i for i in range(7)]
    for i, x in enumerate(X_):
        for k in (1, -1):
            if not (i == 6 and k < 0): a("IfcFurniture", "Pew, three seats", q, "pew", 11, 1, (x, k*1.6, 0))
    a("IfcSpace", "Chapel", plan(inn, 0, ZS+RISE_LO), "space", 11, 1, kind="INTERNAL", Area=round(inn.area, 1))
    scribe(M); net(s); return s
def net(s):
    """Heat pump outside, warm floor, two bench units; light, sockets, alarm, rain pipes and a lightning rod."""
    c = Net(s); s.net = c; c.reg = lambda *p: 10; r = c.run; U = bx; n = c; M = s.M
    # heat: a buried pair from the pump to a manifold by the north wall, then the floor tube and two bench units
    pf, pg = (-5.15, 2.55, -.23), (-4.85, 2.55, -.23); e = n.eq("heat", pf, "IfcDistributionChamberElement", "Heating manifold", U(-5.3, 2.45, -.23, -4.7, 2.65, -.125), "heat", "USERDEFINED", typ="Manifold", more=(("heat", pg),))
    for p, dx in ((pf, -.15), (pg, .15)): x = p[0]; r("heat", [(-3.4+dx, 6.6, .35), (-3.4+dx, 6.6, -.65), (-3.4+dx, 5.65-dx, -.65), (x, 5.65-dx, -.65), (x, 2.55, -.65), p], .025); r("heat", [(x, 2.55, -.65), (x, -2.55, -.65), (x, -2.55, .30)] if dx < 0 else [(x, 2.55, -.65), (x, -2.55+.0, -.65), (x, -2.55, .30)], .02)
    n.eq("heat", (-3.55, 6.6, .35), "IfcUnitaryEquipment", "Heat pump, 12 kW", U(-4.0, 6.4, .35, -2.8, 6.9, 1.6), "equip", "SPLITSYSTEM", more=(("heat", (-3.25, 6.6, .35)), ("power", (-2.95, 6.6, .35)))); n.eq("heat", (-5.15, -2.55, .30), "IfcUnitaryEquipment", "Bench fan unit", U(-5.4, -2.85, .30, -4.5, -2.45, .85), "equip", "USERDEFINED", typ="Fan coil", more=(("heat", (-4.85, -2.55, .30)),))
    zone = sbox(-5.7, -2.7, 5.6, 2.3); L = [(-5.0, 2.5)]; fl = False
    for y in np.arange(2.2, -2.7, -.2): L += [(5.6, y), (-5.7, y)] if fl else [(-5.7, y), (5.6, y)]; fl = not fl
    rib = LineString(L).buffer(.01, cap_style=2, join_style=2).simplify(.002); l = M.add(s.S["G"], "IfcPipeSegment", "Floor heating loop", plan(rib, -.20, -.18), "loop", 10, 1, kind="FLEXIBLESEGMENT"); n.els["heat"].append(l); n.loop = LineString(L).length; n.links_.append((e, l, (-5.0, 2.5, -.19)))
    # power: panel by the door, a ring under the floor, lights on the capitals
    zc = -.55; r("power", [(-12.0, 4.2+.9, zc), (-7.0, 4.2+.9, zc), (-5.6, 4.2+.9, zc), (-5.6, 2.2, zc), (-5.6, 1.7, zc), (-5.6, 1.7, 1.2)], .02); n.eq("power", (-12.0, 5.1, zc), "IfcJunctionBox", "Supply from the parish", U(-12.25, 4.85, -.8, -12.0, 5.35, -.3), "equip", "POWER"); n.eq("power", (-5.6, 1.7, 1.2), "IfcElectricDistributionBoard", "Panel, 100 A", U(-5.98, 1.5, 1.2, -5.55, 1.9, 1.85), "equip", "DISTRIBUTIONBOARD")
    r("power", [(-5.6, 5.1, zc), (-5.6, 7.3, zc), (-2.95, 7.3, zc), (-2.95, 6.6, zc), (-2.95, 6.6, .35)], .02)
    ring = [(-5.6, 2.2, zc), (-5.3, 2.2, zc), (-.75, 2.2, zc), (5.3, 2.2, zc), (5.3, -2.2, zc), (-.75, -2.2, zc), (-5.3, -2.2, zc), (-5.6, -2.2, zc), (-5.6, 1.7, zc)]; r("power", ring, .015)
    for x_ in (-5.3, -.75, 5.3):
        for k in (1, -1):
            y = k*2.96; r("power", [(x_, k*2.2, zc), (x_, y, zc), (x_, y, .45), (x_, y, 3.3)], .01); n.eq("power", (x_, y, 3.3), "IfcLightFixture", "Vault uplight", U(x_-.18, min(k*2.78, k*3.0), 3.3, x_+.18, max(k*2.78, k*3.0), 3.42), "lamp", "DIRECTIONSOURCE")
            n.eq("power", (x_, y, .45), "IfcOutlet", "Double outlet", U(x_-.05, min(k*2.95, k*3.0), .40, x_+.05, max(k*2.95, k*3.0), .50), "outlet", "POWEROUTLET") if abs(x_) > 1 else None
    # alarm: panel, pull station, two sounders, two smoke detectors on the end walls
    za = -.70; r("alarm", [(-5.96, 2.05, 1.3), (-5.96, 2.05, za), (-5.96, -1.3, za), (-5.96, -1.3, 1.2)], .01); n.eq("alarm", (-5.96, 2.05, 1.3), "IfcUnitaryControlElement", "Alarm panel", U(-6.0, 1.95, 1.3, -5.9, 2.25, 1.7), "alarm", "ALARMPANEL"); n.eq("alarm", (-5.96, -1.3, 1.2), "IfcAlarm", "Alarm station", U(-6.0, -1.36, 1.2, -5.92, -1.24, 1.34), "alarm", "MANUALPULLBOX")
    r("alarm", [(-5.96, -1.3, za), (-5.96, -2.3, za), (-5.96, -2.3, 2.6)], .01); n.eq("alarm", (-5.96, -2.3, 2.6), "IfcAlarm", "Sounder and strobe", U(-6.0, -2.4, 2.6, -5.9, -2.2, 2.8), "alarm", "BELL")
    r("alarm", [(-5.96, 2.05, za), (-5.96, 2.72, za), (5.96, 2.72, za), (5.96, 2.35, za), (5.96, 2.35, 2.6)], .01); n.eq("alarm", (5.96, 2.35, 2.6), "IfcAlarm", "Sounder and strobe", U(5.9, 2.25, 2.6, 6.0, 2.45, 2.8), "alarm", "BELL")
    # rain from the lead gutters to four soakaways, lightning rod to ground
    for ex in (1, -1):
        for k in (1, -1): x, y = ex*5.3, k*(HY+T+.20); r("storm", [(x, y, 8.45), (x, y, -1.1), (x, k*8.2, -1.1)], .05); n.eq("storm", (x, y, 8.45), "IfcWasteTerminal", "Rainwater head", U(x-.12, y-.09, 8.45, x+.12, y+.09, 8.56), "storm", "ROOFDRAIN"); n.eq("storm", (x, k*8.2, -1.1), "IfcTank", "Soakaway, 2 m³", U(x-.8, min(k*8.2, k*9.8), -1.9, x+.8, max(k*8.2, k*9.8), -.6), "equip", "BASIN")
    x = -HX_-1.05-.04; r("bolt", [(x, 0, 18.6), (x, 0, 17.75), (x, -.95, 17.75), (x, -.95, 13.2), (x, -4.0, 9.9) if 0 else (x, -.95, 9.0), (x-.42, -.95, 9.0), (x-.42, -2.9, 9.0), (x-.42, -2.9, -.6)], .008); n.eq("bolt", (x, 0, 18.6), "IfcProtectiveDevice", "Lightning rod", cyl(x, 0, 18.6, 19.0, .012, 6), "bolt", "USERDEFINED", typ="Air terminal"); n.eq("bolt", (x-.42, -2.9, -.6), "IfcProtectiveDevice", "Ground rod, 3 m", cyl(x-.42, -2.9, -3.6, -.6, .012, 6), "bolt", "USERDEFINED", typ="Ground rod")
    n.close(); return n
def write():
    import json, collections; s = chapel(); M = s.M; n = M.close("docs/ifc/voussoir-chapel.ifc", "Voussoir, a two-bay parish chapel cut from the cathedral's aisle vault"); c = build(False); base = {k for d in c.M.tmpl.values() for k, v in d.items() if v}; sh = {}
    for tag in ("arch", "rib", "springer", "web", "boss", "key", "portal"):
        d = {k: v for k, v in M.tmpl.get(tag, {}).items() if v}; sh[tag] = [sum(d.values()), len(d), sum(v for k, v in d.items() if k in base), sum(1 for k in d if k in base)]
    vol = collections.defaultdict(dict); [vol[t].__setitem__(ph, round(v, 3)) for (t, ph), v in M.vol.items()]
    J = dict(parts=n, steps=STEPS_C, volume=vol, shapes=sh, trimmed=M.trim, floor=2*HX_*2*HY, seats=SEATS_C, wheel=WHEEL, lead=2*math.hypot(HY+T+.18, ZR-ZW)*2*(HX_+.35), pieces=s.net.parts(), count=s.net.count, length=s.net.len, loop=s.net.loop, stone=sum(v for (t, _), v in M.vol.items() if t in __import__("voussoir.geo", fromlist=["STONE"]).STONE), height=17.7, crown=ZS+RISE_LO-RL[1]); json.dump(J, open("docs/chapel.json", "w"), indent=1); return J
if __name__ == "__main__": J = write(); print({k: J[k] for k in ("parts", "shapes", "pieces", "stone", "lead")})
