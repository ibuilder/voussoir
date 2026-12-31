"""IFC to one compact file for the 3D page. Parts with the same phase, step and kind become one mesh. usage: export.py in.ifc out.json"""
import ifcopenshell, ifcopenshell.geom as G, ifcopenshell.util.element as ue, numpy as np, json, base64, collections, sys, gzip
src, out = sys.argv[1:3]; S = 250.; OFF = np.array((-12., 0., 40.)); m = ifcopenshell.open(src); st = G.settings(); st.set("use-world-coords", True)
P = {}
for r in m.by_type("IfcRelDefinesByProperties"):
    d = r.RelatingPropertyDefinition
    if d.Name == "Massing_Voussoir": v = {q.Name: q.NominalValue.wrappedValue for q in d.HasProperties}; [P.__setitem__(e.id(), v) for e in r.RelatedObjects]
from voussoir.geo import COLOR; from voussoir import systems, works, grounds, support
M = collections.defaultdict(list); it = G.iterator(st, m, 2, include=[e for e in m.by_type("IfcElement") if e.Representation and P[e.id()]["Group"] != "sleeve"]); it.initialize()
while True:
    s = it.get(); v = P[s.id]; M[(v["Phase"], v["Step"], v["Group"])].append((np.array(s.geometry.verts).reshape(-1, 3), np.array(s.geometry.faces).reshape(-1, 3)))
    if not it.next(): break
S = min(S, 32000/max(np.abs(np.maximum(v, (-1e9, -1e9, -30.))-OFF).max() for L in M.values() for v, _ in L)); E, vb, ib, nv, ni = [], [], [], 0, 0
for k, L in sorted(M.items()):
    i = 0
    while i < len(L):
        V, F_, n = [], [], 0
        while i < len(L) and (n+len(L[i][0]) < 65000 or n == 0): V.append(np.maximum(L[i][0], (-1e9, -1e9, -30.))); F_.append(L[i][1]+n); n += len(L[i][0]); i += 1
        q = np.round((np.concatenate(V)-OFF)*S).astype(np.int32); q, inv = np.unique(q, axis=0, return_inverse=True); f = inv.reshape(-1)[np.concatenate(F_)]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        assert abs(q).max() < 32767 and len(q) < 65536, (k, abs(q).max()); vb.append(q.astype(np.int16).tobytes()); ib.append(f.astype(np.uint16).tobytes()); E.append([*k, COLOR[k[2]], len(V), nv, len(q), ni, int(f.size)]); nv += len(q); ni += f.size
d = json.dumps(dict(scale=S, off=OFF.tolist(), E=E, V=base64.b64encode(b"".join(vb)).decode(), I=base64.b64encode(b"".join(ib)).decode()), separators=(",", ":")); open(out, "w").write(d); print(len(E), "meshes", nv, "verts", ni//3, "tris", round(len(d)/1e6, 1), "MB", round(len(gzip.compress(d.encode()))/1e6, 1), "gz")
