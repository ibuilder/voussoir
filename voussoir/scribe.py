"""Fits the stones to each other. Where two parts share space, the one higher on the list keeps its shape and the other is cut back to it, as a mason scribes one stone to the next."""
import collections, numpy as np, manifold3d as mf
from shapely import STRtree, box
from .geo import nrm, solids, solidvol
ORDER = "key arch rib flyer portal springer pier shaft buttress pinnacle tracery boss coping parapet string web stair wall altar concrete footing gold lead timber floor door glass rose".split()
CRUMB = .03; RANK = {t: i for i, t in enumerate(ORDER)}; LEAST, SHARE = 1e-4, .003          # smaller overlaps than a tenth of a liter, or 0.3% of the smaller stone, sit within the mortar joints
def manifold(q):
    """One solid from a tuple of primitives."""
    L = []
    for p in q:
        if p[0] == "ext":
            _, ring, holes, o, d, h, x = p; Z = nrm(d); X = np.array(x, float); X = nrm(X-Z*(X@Z)); Y = np.cross(Z, X); L.append(mf.CrossSection([np.array(r) for r in (ring, *holes)]).extrude(h).transform(np.c_[X, Y, Z, np.array(o, float)]))
        else: m = mf.Mesh(np.array(p[1], np.float32), np.array(p[2], np.uint32)); m.merge(); L.append(mf.Manifold(m))
    return mf.Manifold.batch_boolean(L, mf.OpType.Add) if len(L) > 1 else L[0]
def frame(o, X, Z): Z = nrm(Z); X = np.array(X, float); X = nrm(X-Z*(X@Z)); return np.c_[X, np.cross(Z, X), Z, np.array(o, float)]
def fuse(M):
    """Ribs that spring from the same point share one stone in each course."""
    G = collections.defaultdict(list); done = {}; n = 0
    for r in M.reg:
        if r[4] == "springer": G[(r[0].Name, tuple(np.round(r[2], 2)))].append(r)
    for L in G.values():
        if len(L) < 2: continue
        e, key, o, a, tag, ph = L[0]; R = frame(o, *a); rel = [np.c_[R[:, :3].T@Q[:, :3], R[:, :3].T@(Q[:, 3]-R[:, 3])] for Q in (frame(r[2], *r[3]) for r in L)]; sig = tuple((r[1], tuple((q.round(3)+0.).ravel())) for r, q in zip(L, rel))
        if sig not in done: done[sig] = tuple(solids(mf.Manifold.batch_boolean([manifold(r[1][0]).transform(q) for r, q in zip(L, rel)], mf.OpType.Add)))
        M.reshape(e, done[sig], tag, ph); M.reg[M.reg.index(L[0])] = (e, (done[sig], tag), o, a, tag, ph); [M.drop(r) for r in L[1:]]; n += len(L)-1
    n and print(f"fuse: {n} springer courses joined into their neighbors")
def scribe(M):
    """Cut every overlapping pair in a model. Works from the original shapes, so the order of cutting does not matter."""
    fuse(M); A, solid, T, B, bad = [r for r in M.reg if r[4] in RANK], {}, [], [], collections.Counter()
    for r in A:
        e, key, o, (X, Z), tag, ph = r
        if key not in solid:
            solid[key] = manifold(key[0])
            if solid[key].status() != mf.Error.NoError or solid[key].volume() <= 0: bad[e.Name] += 1
        Q = frame(o, X, Z); T.append(Q); b = solid[key].transform(Q).bounding_box(); B.append(b)
    assert not bad, bad
    W = {}; world = lambda i: W.setdefault(i, None) or W.__setitem__(i, solid[A[i][1]].transform(T[i])) or W[i]
    vol = [solid[r[1]].volume() for r in A]; first = lambda i: (RANK[A[i][4]], -round(vol[i], 5), i); S = STRtree([box(b[0], b[1], b[3], b[4]) for b in B]); cuts = collections.defaultdict(list); tot = 0.
    for i in range(len(A)):
        for j in S.query(box(B[i][0], B[i][1], B[i][3], B[i][4])):
            if j <= i or min(B[i][5], B[j][5])-max(B[i][2], B[j][2]) < .002: continue
            v = (world(i) ^ world(j)).volume()
            if v > LEAST and (v > SHARE*min(vol[i], vol[j]) or v > 1e-3): tot += v; k, l = (i, j) if first(i) < first(j) else (j, i); cuts[l].append(k)
    ids = {k: n for n, k in enumerate(solid)}; done = {}; stat = collections.defaultdict(set); num = collections.Counter(); lost = 0.; gone = 0
    for l, K in cuts.items():
        R = T[l]; inv = lambda Q: np.c_[R[:, :3].T@Q[:, :3], R[:, :3].T@(Q[:, 3]-R[:, 3])]; e, key, o, a, tag, ph = A[l]; rel = [(ids[A[k][1]], inv(T[k])) for k in K]; sig = (key, tuple(sorted((n, tuple((q.round(3)+0.).ravel())) for n, q in rel)))
        if sig not in done:
            c = mf.Manifold.batch_boolean([solid[A[k][1]].transform(q) for k, (_, q) in zip(K, rel)], mf.OpType.Add); q = solids(solid[key]-c); z = [solidvol(x) for x in q]; big = max(z, default=0); done[sig] = tuple(x for x, y in zip(q, z) if y > CRUMB*big) if big > .04*vol[l] else ()
        if not done[sig]: M.drop(A[l]); gone += 1; lost += vol[l]; continue          # the stone was all but inside its neighbor
        old = M.ev[e.id()]
        M.reshape(e, done[sig], tag, ph); stat[tag].add(sig); num[tag] += 1; lost += old-M.ev[e.id()]
    M.trim = {t: [len(stat[t]), num[t]] for t in stat}; print(f"scribe: {sum(map(len, cuts.values()))} overlaps, {tot:.1f} m3 shared, {len(cuts)-gone} parts trimmed, {gone} dropped, {lost:.1f} m3 removed", M.trim); return tot
