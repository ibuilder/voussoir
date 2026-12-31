"""Cuts the cathedral file into its parts, so each can be opened alone. Keeps names, IDs, levels, properties, materials and colours."""
import ifcopenshell, ifcopenshell.guid, pathlib, uuid
M = ifcopenshell.open("docs/ifc/voussoir-cathedral.ifc"); O = pathlib.Path("docs/ifc/parts"); O.mkdir(exist_ok=True); P = {}
for r in M.by_type("IfcRelDefinesByProperties"):
    d = r.RelatingPropertyDefinition
    if d.Name == "Massing_Voussoir": v = {q.Name: q.NominalValue.wrappedValue for q in d.HasProperties}; [P.__setitem__(e.id(), (v["Group"], v["Phase"])) for e in r.RelatedObjects]
SUP = {"support", "partition", "sroof", "steel", "sdoor", "swin", "stairs", "furn"}; SV = {"vent", "ext", "trench", "heat", "loop", "geo", "air", "exhaust", "mist", "sprk", "power", "alarm", "water", "drain", "storm", "bolt", "equip", "lamp", "sleeve"}; SKIP = {"ground", "paving", "tree", "trunk", "space"}
def part(g, p): return None if g in SKIP else "building-systems" if g in SV else "support-building" if g in SUP else {1: "foundations", 2: "choir-and-apse", 3: "crossing-and-transepts", 4: "nave", 5: "nave", 6: "west-front", 7: "lantern-and-spire", 8: "glass-and-furnishing"}[p]
G = {}
for e in M.by_type("IfcElement"):
    if e.is_a("IfcElementAssembly") or e.id() not in P: continue
    k = part(*P[e.id()]); k and G.setdefault(k, []).append(e)
style = {s.Item.id(): s for s in M.by_type("IfcStyledItem") if s.Item}; proj, site, bld = (M.by_type(t)[0] for t in ("IfcProject", "IfcSite", "IfcBuilding")); mats = [(r.RelatingMaterial, {e.id() for e in r.RelatedObjects}) for r in M.by_type("IfcRelAssociatesMaterial")]; sets = [(r.RelatingPropertyDefinition, {e.id() for e in r.RelatedObjects}) for r in M.by_type("IfcRelDefinesByProperties")]; level = {}
for r in M.by_type("IfcRelContainedInSpatialStructure"): [level.__setitem__(e.id(), r.RelatingStructure) for e in r.RelatedElements]
own = {}
for a in M.by_type("IfcElementAssembly"):
    for r in a.IsDecomposedBy: [own.__setitem__(e.id(), a) for e in r.RelatedObjects]
for k, L in G.items():
    n = ifcopenshell.file(schema="IFC4"); gid = lambda t: ifcopenshell.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, f"voussoir/{k}/{t}").hex); add = n.add; [add(x) for x in (proj, site, bld)]; asm = {}; con = {}; seen = set(); st = {}
    for e in L:
        q = add(e); a = own.get(e.id())
        if a: asm.setdefault(a.id(), (a, []))[1].append(q)
        s = level.get((a or e).id()); s and con.setdefault(s.id(), (s, {}))[1].__setitem__((a or e).id(), add(a or e))
        for r in e.Representation.Representations:
            for i in r.Items:
                for t in i.MappingSource.MappedRepresentation.Items:
                    if t.id() in style and t.id() not in seen: seen.add(t.id()); add(style[t.id()])
    rel = lambda t, c, a, b, A_, B_: n.create_entity(c, GlobalId=gid(t), **{a: A_, b: B_})
    rel("a1", "IfcRelAggregates", "RelatingObject", "RelatedObjects", add(proj), [add(site)]); rel("a2", "IfcRelAggregates", "RelatingObject", "RelatedObjects", add(site), [add(bld)]); rel("a3", "IfcRelAggregates", "RelatingObject", "RelatedObjects", add(bld), [add(s) for s, _ in con.values()])
    for i, (s, es) in enumerate(con.values()): rel(f"c{i}", "IfcRelContainedInSpatialStructure", "RelatingStructure", "RelatedElements", add(s), list(es.values()))
    for i, (a, es) in enumerate(asm.values()): rel(f"m{i}", "IfcRelAggregates", "RelatingObject", "RelatedObjects", add(a), es)
    ids = {e.id() for e in L}|set(asm); by = M.by_id
    for i, (m, s) in enumerate(mats): c = s & ids; c and rel(f"t{i}", "IfcRelAssociatesMaterial", "RelatingMaterial", "RelatedObjects", add(m), [add(by(x)) for x in c])
    for i, (d, s) in enumerate(sets): c = s & ids; c and rel(f"p{i}", "IfcRelDefinesByProperties", "RelatingPropertyDefinition", "RelatedObjects", add(d), [add(by(x)) for x in c])
    f = O/f"{k}.ifc"; n.write(str(f)); print(k, len(L), f"{f.stat().st_size/1e6:.1f} MB")
