"""Do any two parts share space? Tests every close pair of parts in a file with exact solids. usage: clash.py file.ifc"""
import sys, collections, ifcopenshell, ifcopenshell.geom as G, numpy as np, manifold3d as mf
from scipy.spatial import cKDTree
from shapely import STRtree, box
m = ifcopenshell.open(sys.argv[1]); st = G.settings(); st.set("use-world-coords", True); st.set("weld-vertices", True); it = G.iterator(st, m, 2, include=[e for e in m.by_type("IfcElement") if e.Representation and not e.is_a("IfcBuildingElementProxy")]); it.initialize(); L = []; bad = []
while True:
    s = it.get(); V = np.array(s.geometry.verts, np.float32).reshape(-1, 3); F = np.array(s.geometry.faces, np.uint32).reshape(-1, 3); e = m.by_guid(s.guid)
    try: me = mf.Mesh(V, F); me.merge(); M = mf.Manifold(me); M.volume() > 0 or bad.append((e.Name, "zero volume")); L.append((e, M, V.min(0), V.max(0)))
    except Exception as x: bad.append((e.Name, str(x)))
    if not it.next(): break
T = STRtree([box(a[0], a[1], b[0], b[1]) for _, _, a, b in L]); C = collections.defaultdict(lambda: [0, 0., 0., None]); n = 0
for i, (e, M, a, b) in enumerate(L):
    for j in T.query(box(a[0], a[1], b[0], b[1])):
        if j <= i or a[2] > L[j][3][2]-.002 or b[2] < L[j][2][2]+.002: continue
        n += 1; v = (M ^ L[j][1]).volume(); vm = min(M.volume(), L[j][1].volume())
        if v > .002 and v > .01*vm: k = tuple(sorted((e.ObjectType or e.Name, L[j][0].ObjectType or L[j][0].Name))); c = C[k]; c[0] += 1; c[1] += v; c[3] = (e.Name, L[j][0].Name, np.round((a+b)/2, 1).tolist()) if v > c[2] else c[3]; c[2] = max(c[2], v)
print(len(L), "solids,", len(bad), "not closed,", n, "close pairs,", sum(c[0] for c in C.values()), "overlaps,", round(sum(c[1] for c in C.values()), 1), "m3"); print(collections.Counter(bad).most_common(8))
for k, c in sorted(C.items(), key=lambda q: -q[1][1])[:45]: print(c[0], round(c[1], 2), round(c[2], 3), k, c[3])
