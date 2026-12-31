"""Writes docs/ifc/voussoir-cathedral.ifc and docs/build.json."""
import time, json, collections, pathlib
from voussoir import build as b
if __name__ == "__main__":
    t = time.time(); s = b.build(); M = s.M; P = pathlib.Path("docs/ifc/voussoir-cathedral.ifc"); n = M.close(P, "Voussoir cathedral, concept design"); C = collections.Counter(e.is_a() for e in M.m.by_type("IfcElement")); T = collections.Counter(e.ObjectType for e in M.m.by_type("IfcMember"))
    from voussoir.geo import STONE
    vol = collections.defaultdict(dict)
    for (tag, ph), v in M.vol.items(): vol[tag][ph] = round(v, 2)
    Nn = s.net; print('pieces', Nn.parts()); print({k: round(v) for k, v in Nn.len.items()}, round(Nn.loop), Nn.count, len(Nn.links)); J = dict(parts=n, net=dict(length=Nn.len, by_phase=Nn.lenp, count_by_phase=Nn.cntp, count=Nn.count, loop=Nn.loop, pieces=Nn.parts(), sleeves=len(Nn.sleeves), joints=len(Nn.links)), classes=dict(C), members={str(k): v for k, v in T.items()}, volume=vol, templates={t: [sum(1 for v in d.values() if v), sum(d.values())] for t, d in M.tmpl.items()}, trimmed=M.trim, seats=s.seats, rooms=s.rooms, floor=s.inside.area, footprint=s.foot.area, stone=round(sum(v for (tg, _), v in M.vol.items() if tg in STONE)), assemblies=dict(collections.Counter(e.ObjectType or e.Name.split(" ")[-1] for e in M.m.by_type("IfcElementAssembly"))))
    json.dump(J, open("docs/build.json", "w"), indent=1); print(n, round(time.time()-t, 1), "s", round(P.stat().st_size/1e6, 1), "MB", dict(C)); print(dict(T)); print({k: round(sum(v.values())) for k, v in vol.items()}); print("stone m3", J["stone"], "seats", s.seats, "floor", round(s.inside.area)); print(J["templates"])
    y = b.bay(); n = y.M.close("docs/ifc/voussoir-bay.ifc", "Voussoir, one nave bay with centering"); BJ = dict(parts=n, steps=b.BAY_STEPS, stones=sum(1 for e in y.M.m.by_type("IfcElement") if (e.ObjectType or "") in ("Voussoir", "Keystone", "Tas-de-charge", "Vault web", "Boss")), stone=round(sum(v for (tg, _), v in y.M.vol.items() if tg in STONE)), web=round(sum(v for (tg, _), v in y.M.vol.items() if tg == "web"), 1)); json.dump(BJ, open("docs/bay.json", "w"), indent=1); print("bay", BJ["parts"], BJ["stones"], BJ["stone"], BJ["web"])
    from voussoir import works; k = works.works(); lf = works.lifts(); json.dump(lf, open("docs/lifts.json", "w"), indent=1); print("works", k, lf)
    from voussoir import grounds; gn = grounds.grounds(); json.dump(gn.J, open("docs/grounds.json", "w"), indent=1); print("grounds", gn.J)
