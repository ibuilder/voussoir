"""Checks on the geometry, the statics and the files. Run: ./run.sh -m pytest tests"""
import json, math, ifcopenshell, pytest
from voussoir.geo import *; from voussoir import statics as sx, model as md
@pytest.fixture(scope="session")
def ifc(): return ifcopenshell.open("docs/ifc/voussoir-cathedral.ifc")
def test_every_arch_reaches_the_vault_height():
    for a, h in ((B/2, RISE_HI), (W/2, RISE_HI), (RISE_HI, RISE_HI), (A/2, RISE_LO), (W/2, RISE_LAN)): A_ = Arch(a, h); x, z = A_.pt(A_.R, A_.apex(A_.R)); assert abs(x-a) < 1e-9 and abs(z-h) < 1e-9
def test_ring_stones_close_the_arch():
    g = Ring(Arch(B/2, RISE_LO), .8, order(.85, .35)); assert abs(g.phi0+g.n*g.d-g.phi1) < 1e-12 and 0 < g.arch.apex(g.r)-g.phi1 < .1
def test_stone_volume(): R, w, d, t = 4., 1., .35, .1; v = solidvol(stone(R, order(w, d, 0), t)); assert abs(v-w*((R+d)**2-R**2)/2*t)/v < .03
def test_vault_push_fits_the_flyer(): b = sx.buttress(); f = b["flyer"]; v = b["vault"]["push"]; assert f["least"] < v[0] and v[1] < f["most"]; assert all(c["inside"] and c["kern"] for c in b["cases"].values())
def test_arches_stand(): r = sx.report(); assert r["arcade"]["gsf"] > 2 and r["crossing"]["gsf"] > 2
def test_wedge_formula():
    """A thin ring standing alone should fail: the check must be able to say no."""
    assert sx.arch(3, 3, 3.0, 3.02, 1, 0, 0, xs=.97)["push"] is None
def test_ifc_schema(ifc): assert ifc.schema == "IFC4" and len({e.GlobalId for e in ifc.by_type("IfcRoot")}) == len(ifc.by_type("IfcRoot"))
def test_assemblies_own_their_stones(ifc):
    for e in ifc.by_type("IfcElementAssembly"): assert e.IsDecomposedBy, e.Name
    v = [m for m in ifc.by_type("IfcMember") if m.ObjectType == "Voussoir"]; assert len(v) > 9900 and all(m.Decomposes for m in v)
def test_page_and_model_agree():
    J = json.load(open("docs/build.json")); N = json.load(open("docs/figures.json")); t = J["templates"]; h = open("docs/index.html").read(); assert f"{t['arch'][1]+t['flyer'][1]+t['rib'][1]:,}" in h and f"{J['seats']:,}" in h and f"${N['total']/1e6:,.0f} million" in h and f"<b>{N['open']}</b>" in h; assert "@@" not in h+open("docs/guide.html").read()+open("README.md").read()
def test_every_system_is_joined_up():
    p = json.load(open("docs/build.json"))["net"]["pieces"]; assert all(n == (3 if k == "storm" else 1) for k, n in p.items()), p      # rain runs to three separate stores
def test_systems_hit_nothing(): from tests.clash_systems import main; assert main([f"docs/ifc/voussoir-{f}.ifc" for f in ("cathedral", "grounds", "temporary-works")]) == 0
def test_enough_ways_out():
    from voussoir import loads; e = loads.exits(); assert len(e["doors"]) >= 4 and e["width"] > e["need"] and dict(e["doors"])["West doors"] > e["main"]
def test_tank_and_plant_cover_the_load():
    from voussoir import loads; r = loads.report(); h = r["heat"]; assert h["pump"] > max(h["loss"], r["cool"]["total"]) and h["ground"] > r["cool"]["reject"] and h["ground"] > h["loss"]*(1-1/h["cop"]) and (r["fire"]["zone"]+850)*60/1000 <= r["fire"]["tank"] and r["power"]["demand"] < r["power"]["transformer"]
def test_schedule_ends_with_the_alarm_test():
    R = {r[0]: r for r in json.load(open("docs/schedule.json"))["rows"]}; assert max(R[z][5] for z in ("Z1", "Z2", "Z3", "X3")) <= R["Z4"][4] and R["Z5"][4] >= R["Z4"][5] and R["Z8"][6] == 0
def test_cranes_can_lift(): L = json.load(open("docs/lifts.json")); assert max(L["stones"][k] for k in ("Voussoir", "Keystone", "Tas-de-charge", "Boss")) < 3 and L["truss"] < 3
def test_cranes_reach_every_wall():
    from voussoir import build as b, works; from shapely.geometry import Point; from shapely.ops import unary_union
    assert b.build(False).foot.difference(unary_union([Point(c[1], c[2]).buffer(c[4], quad_segs=64) for c in works.CRANES])).area < .5
def test_grounds_fit_the_city_rules():
    g = json.load(open("docs/grounds.json")); assert g["stalls"] >= 354 and g["accessible"] >= 8 and g["share"] < .55 and g["pond"] > g["need"] and all(g["pieces"][k] == 1 for k in ("water", "drain", "power"))
def test_every_building_stage_has_a_margin():
    from voussoir import statics as s; q = s.stages(); assert all(c["factor"] >= 2 for c in q if "Not allowed" not in c["fix"]) and s.quake()["factor"] > 5 and s.towers()["west"]["stress"][1] > 0
def test_parts_add_up(ifc):
    import glob; ids = set(); [ids.update(e.GlobalId for e in ifcopenshell.open(f).by_type("IfcElement")) for f in glob.glob("docs/ifc/parts/*.ifc")]; assert len(ids) > .98*len(ifc.by_type("IfcElement"))
def test_pads_sit_under_the_crossing_piers(ifc):
    import ifcopenshell.util.placement as P
    at = lambda n: sorted({tuple(round(float(v), 2) for v in P.get_local_placement(e.ObjectPlacement)[:2, 3]) for e in ifc.by_type("IfcElement") if e.Name == n}); assert len(at("Crossing pier pad")) == 4 and at("Crossing pier pad") == at("Crossing pier shaft")
def test_no_two_stones_share_space():
    c = json.load(open("docs/checks.json")); assert c["open"] == 0 and c["stone_overlap"] < .1
def test_a_trimmed_solid_still_closes():
    from voussoir.geo import solids; import manifold3d as mf; a = mf.Manifold.cube((1, 1, 1)); b = a.translate((.4, .3, .2)).rotate((0, 0, 11)); q = solids(a-b); assert abs(sum(map(solidvol, q))-(a-b).volume()) < 1e-3
def test_plant_room_steel_holds():
    from voussoir import statics as s; p = s.plant(); assert all(q["use"] < 1 and q["shear"] < 1 and q["sag"] < q["limit"] and q["col"] < q["colcap"] for q in p["lines"])
def test_support_rooms_are_served(ifc):
    from voussoir import support as u; import collections; C = json.load(open("docs/build.json"))["net"]["count"]; f = u.fresh(); assert f["supply"] < 1.5 and f["toilets"] < f["supply"] and C["Light switch"] == len(u.DOOR)+1 and C["Double outlet"] >= 2*len(u.DOOR)
def test_chapel_uses_cathedral_stones_and_stands():
    c = json.load(open("docs/chapel.json")); s = sx.chapel()["cases"]; assert all(c["shapes"][t][0] == c["shapes"][t][2] for t in ("arch", "rib", "web", "boss")) and c["seats"]+c["wheel"] < 50 and all(q["factor"] > 2 and q["least"] > 0 for q in s.values()) and s["Storm"]["bare"] < 2
def test_chapel_is_clean():
    from tests.clash_systems import main; assert main("docs/ifc/voussoir-chapel.ifc") == 0; m = ifcopenshell.open("docs/ifc/voussoir-chapel.ifc"); assert len({e.GlobalId for e in m.by_type("IfcRoot")}) == len(m.by_type("IfcRoot"))
