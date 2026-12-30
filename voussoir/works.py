"""Temporary works: cranes, scaffold, masons' yard, haul road. A separate IFC, because none of it stays."""
from .build import *
COLOR.update(crane="e6b800", scaffold="c9a36b", yard="b98b5e", road="b9b4a8", fence="8a8f94", pad="a7a299"); MATERIAL.update(crane="Steel", scaffold="Steel tube and timber boards", yard="Timber", road="Crushed stone", pad="Reinforced concrete")
# name, x, y, hook height, reach, tonnes at the tip, tonnes close in, first and last phase on site
CRANES = [("Crane 1, choir and tower", 24., -27., 68., 66., 3.0, 12.0, 1, 7), ("Crane 2, nave and west front", -36., -27., 58., 58., 3.5, 12.0, 4, 7)]
def works():
    M = Model("Voussoir, temporary works"); G = M.storey("Ground", 0.); a = lambda cls, n, q, tag, p0, p1, o=(0, 0, 0), X=(1, 0, 0): M.add(G, cls, n, q, tag, p0, p1, o, X, kind="USERDEFINED" if cls != "IfcBuildingElementProxy" else None, typ=n if cls != "IfcBuildingElementProxy" else None)
    P = "IfcBuildingElementProxy"
    for n, x, y, h, R, *_, p0, p1 in CRANES:
        a(P, n+", base", bx(-3.2, -3.2, -1.6, 3.2, 3.2, 0), "pad", p0, p1, (x, y, 0)); t = (0, 0)
        a(P, n+", mast", [bx(sx*.9-.1, sy*.9-.1, 0, sx*.9+.1, sy*.9+.1, h+3) for sx in (1, -1) for sy in (1, -1)]+[bx(-1, -1, z, 1, 1, z+.12) for z in range(3, int(h)+3, 3)], "crane", p0, p1, (x, y, 0)); a(P, n+", jib", [bx(1, -.7, h+3, R, .7, h+4.4), bx(-14, -.8, h+3, -1, .8, h+4.2), bx(-14, -1.2, h+.6, -11, 1.2, h+3), bx(-1, -1, h+3, 1, 1, h+9), bx(1, .8, h+.8, 2.6, 2.2, h+3)], "crane", p0, p1, (x, y, 0), (.35, .937, 0))
    def scaf(n, x0, y0, x1, y1, z0, z1, p0, p1):
        L = []; nx, ny = max(1, round((x1-x0)/2.5)), max(1, round((y1-y0)/2.5)); X, Y = np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1); L += [bx(x-.04, y-.04, z0, x+.04, y+.04, z1+1) for x in X for y in Y]; L += [bx(x0, y0, z, x1, y1, z+.05) for z in np.arange(z0+2, z1+.1, 2)]; a(P, n, L, "scaffold", p0, p1)
    for k in (1, -1):
        y = lambda u, v: (min(k*u, k*v), max(k*u, k*v))
        for n, x0, x1, p in (("choir", 8.6, 31.0, 2), ("nave, east half", -31.4, -8.6, 4), ("nave, west half", -55.0, -31.4, 5)): u, v = y(19.6, 21.0); scaf(f"Scaffold, {n}, {'north' if k > 0 else 'south'}", x0, u, x1, v, 0, 24, p, p)
        u, v = y(26.9, 28.3); scaf(f"Scaffold, {'north' if k > 0 else 'south'} transept front", -8, u, 8, v, 0, 34, 3, 3); u, v = y(5.6, 15.6); scaf(f"Scaffold, {'north' if k > 0 else 'south'} west tower", -66.2, u, -64.9, v, 0, 40, 6, 6)
    scaf("Scaffold, inside the crossing", -5, -5, 5, 5, 0, 36, 7, 7)
    # yard on the south side, inside the site line: saws, banker shop, setting-out floor, stone racks
    for n, x, y, w, d, h in (("Saw and carving shed", 6, -46, 34, 9, 6.5), ("Setting-out floor and template loft", -26, -46, 22, 9, 6.5), ("Site offices and lockers", -50, -46, 18, 9, 5.5)): a(P, n, [bx(0, -d/2, 0, .3, d/2, h), bx(w-.3, -d/2, 0, w, d/2, h), bx(.3, -d/2, 0, w-.3, -d/2+.3, h), bx(0, -d/2, h, w, d/2, h+.3)], "yard", 1, 8, (x, y, 0))
    for i in range(10): a(P, "Stone rack", bx(-2.2, -1, 0, 2.2, 1, 1.4), "arch", 1, 7, (-9+0*i+(i % 5)*5.6-4, -36-(i//5)*3.0+1, 0))
    a(P, "Lime mortar plant and silo", [bx(-2, -2, 0, 2, 2, 7), bx(2, -2, 0, 7, 2, 3)], "yard", 1, 8, (42, -36, 0)); a(P, "Haul road, one way", parts(sbox(-88, -41, 62, 41).difference(sbox(-88+.01, -34.6+.0, 55.5, 34.6)).intersection(sbox(-88, -41.4, 62, -34.8)).difference(sbox(-20, -39.5, 16, -33)).union(sbox(-84, -33.2, 50, -29.6+.0).difference(sbox(-41, -34, -31, -29)).difference(sbox(19, -34, 29, -29))), lambda g: plan(g, 0, .08)) if 0 else plan(sbox(-91, -33.4, 60, -30.6), 0, .08), "road", 1, 8)
    n = M.close("docs/ifc/voussoir-temporary-works.ifc", "Voussoir, cranes, scaffold and masons' yard"); return n
def lifts():
    """Heaviest stone and heaviest truss against what the cranes can carry where they go."""
    s = build(False); W_ = {}
    for e in s.M.m.by_type("IfcElement"):
        if e.is_a("IfcElementAssembly"): continue
        v = s.M.ev[e.id()]; k = e.ObjectType if e.ObjectType in ("Voussoir", "Keystone", "Tas-de-charge", "Boss", "Pinnacle", "Capital", "Tracery", "Moulding", "Lintel", "Winder") else None
        if k: W_[k] = max(W_.get(k, 0), v*2.35)
    tr = {}
    for a, L, *_ in s.M.asm.values():
        if "russ" in (a.Name or "")+(a.ObjectType or ""): tr[a.Name] = sum(s.M.ev[e.id()] for e in L)*.95
    return dict(stones={k: round(v, 2) for k, v in W_.items()}, truss=round(max(tr.values()), 2) if tr else None, cranes=[dict(name=c[0], x=c[1], y=c[2], hook=c[3], reach=c[4], tip=c[5], near=c[6]) for c in CRANES])
