"""Finds where services meet structure or each other. Expected crossings (floors, vault webs, roofs, trench and plant walls) become marked openings. Anything else is a collision.
usage: clash_systems.py file.ifc [--write]"""
import sys, json, collections, pathlib, ifcopenshell, ifcopenshell.geom as G, numpy as np, manifold3d as mf
from shapely import STRtree, box
SV = {"vent", "ext", "sprk", "manhole", "heat", "loop", "geo", "air", "exhaust", "mist", "power", "alarm", "water", "drain", "storm", "bolt", "equip", "lamp"}; SKIP = {"ground", "paving", "tree", "trunk", "sleeve", "space", "grass", "asphalt", "stall", "accessible", "pondw"}
OK = {"floor": "floor", "web": "vault", "lead": "roof", "trench": "trench wall", "concrete": "foundation wall", "support": "support building", "partition": "support building", "sroof": "roof", "footing": "footing", "boss": "boss"}; OKN = {"clerestory wall": "wall head", "Tower corner": "tower corner", "transept west bay 1": "wall head", "transept east bay 1": "wall head", "Belfry deck": "tower deck", "Wall over": "wall head", "Lantern tower wall": "tower corner", "Aisle roof": "roof", "Parapet": "parapet", "gable": "gable"}
def main(paths, write=False):
    L, linked = [], collections.defaultdict(set)
    for f, path in enumerate([paths] if isinstance(paths, str) else paths):
        m = ifcopenshell.open(path); tag = {}; off = f*10**8
        for r in m.by_type("IfcRelDefinesByProperties"):
            d = r.RelatingPropertyDefinition
            if d.Name == "Massing_Voussoir": v = {q.Name: q.NominalValue.wrappedValue for q in d.HasProperties}["Group"]; [tag.__setitem__(e.id(), v) for e in r.RelatedObjects]
        st = G.settings(); st.set("use-world-coords", True); st.set("weld-vertices", True); it = G.iterator(st, m, 2, include=[e for e in m.by_type("IfcElement") if e.Representation and tag[e.id()] not in SKIP]); it.initialize()
        while True:
            s = it.get(); me = mf.Mesh(np.array(s.geometry.verts, np.float32).reshape(-1, 3), np.array(s.geometry.faces, np.uint32).reshape(-1, 3)); me.merge(); V = np.array(s.geometry.verts).reshape(-1, 3)
            try: L.append((tag[s.id], m.by_id(s.id).Name, mf.Manifold(me), V.min(0), V.max(0), s.id+off))
            except Exception: pass
            if not it.next(): break
        own = {p.id(): r.RelatingObject.id() for r in m.by_type("IfcRelNests") for p in r.RelatedObjects}
        for r in m.by_type("IfcRelConnectsPorts"): a, b = own[r.RelatingPort.id()]+off, own[r.RelatedPort.id()]+off; linked[a].add(b); linked[b].add(a)
    T = STRtree([box(a[3][0], a[3][1], a[4][0], a[4][1]) for a in L]); bad = collections.defaultdict(lambda: [0, 0., None]); sl = []; n = 0
    for i, a in enumerate(L):
        if a[0] not in SV: continue
        for j in T.query(box(a[3][0], a[3][1], a[4][0], a[4][1])):
            b = L[j]
            if j == i or (b[0] in SV and j < i) or b[5] in linked[a[5]]: continue
            if a[3][2] > b[4][2]-.001 or a[4][2] < b[3][2]+.001: continue
            n += 1; x = a[2] ^ b[2]
            if x.volume() < 1e-6: continue
            if b[0] not in SV:
                w = OK.get(b[0]) or next((v for k, v in OKN.items() if k in b[1]), None)
                if w:
                    q = x.bounding_box()
                    if a[0] not in ("loop",): sl.append([w, *[round(v, 2) for v in (q[0]-.03, q[1]-.03, q[2]-.02, q[3]+.03, q[4]+.03, q[5]+.02)]])
                    continue
            k = (a[1], b[1]); c = bad[k]; c[0] += 1; v = x.volume(); c[2] = np.round((np.array(x.bounding_box()[:3])+x.bounding_box()[3:])/2, 2).tolist() if v > c[1] else c[2]; c[1] = max(c[1], v)
    # join openings that touch, unless the joined box would be mostly empty
    vol = lambda q: (q[3]-q[0])*(q[4]-q[1])*(q[5]-q[2])
    out = []
    for w, *b in sorted(sl):
        for o in out:
            if o[0] == w and all(b[i] < o[i+4]+.1 and b[i+3] > o[i+1]-.1 for i in range(3)) and (q := [min(o[i+1], b[i]) for i in range(3)]+[max(o[i+4], b[i+3]) for i in range(3)]) and vol(q) < 1.6*(vol(o[1:])+vol(b)): o[1:] = [min(o[i+1], b[i]) for i in range(3)]+[max(o[i+4], b[i+3]) for i in range(3)]; break
        else: out.append([w, *b])
    print(n, "close pairs,", len(out), "openings", dict(collections.Counter(o[0] for o in out)), ",", sum(c[0] for c in bad.values()), "collisions")
    for k, c in sorted(bad.items(), key=lambda q: -q[1][1])[:60]: print(c[0], round(c[1], 5), k, c[2])
    if write: pathlib.Path("voussoir/sleeves.json").write_text(json.dumps([[o[0], *[round(v, 2) for v in o[1:]]] for o in out]))
    return sum(c[0] for c in bad.values())
if __name__ == "__main__": sys.exit(bool(main([a for a in sys.argv[1:] if a[0] != "-"], "--write" in sys.argv)))
