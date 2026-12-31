"""Runs every model check and writes docs/checks.json."""
import json, sys, subprocess, re, ifcopenshell, ifcopenshell.validate as v
sys.path.insert(0, "."); F = ["cathedral", "bay", "chapel", "grounds", "temporary-works"]; out = dict(files=[])
for f in F: m = ifcopenshell.open(f"docs/ifc/voussoir-{f}.ifc"); l = v.json_logger(); v.validate(m, l); r = m.by_type("IfcRoot"); out["files"].append([f"voussoir-{f}.ifc", len(m.by_type("IfcElement")), len(l.statements), len(r)-len({e.GlobalId for e in r})])
t = subprocess.run([sys.executable, "tests/clash_systems.py", *[f"docs/ifc/voussoir-{f}.ifc" for f in ("cathedral", "grounds", "temporary-works")]], capture_output=True, text=True).stdout.split("\n")[0]; print(t); n = [int(x) for x in re.findall(r"^(\d+) close pairs, (\d+) openings", t)[0]]; out.update(pairs=n[0], openings=n[1], collisions=int(re.findall(r"(\d+) collisions", t)[0]))
t = subprocess.run([sys.executable, "tests/clash.py", "docs/ifc/voussoir-cathedral.ifc"], capture_output=True, text=True).stdout; h = t.split("\n")[0]; print(h, flush=True); g = re.findall(r"[\d.]+", h); SVC = ("duct", "joint", "pipe", "conduit", "Trench", "grille", "Heating", "loop", "louver", "Air ", "conductor", "Sprinkler", "Stair", "Support", "stair", "head"); tot = 0.
for l in t.split("\n")[2:]:
    p = re.match(r"(\d+) ([\d.]+) [\d.]+ (\(.*?\)) ", l)
    if p and not any(s in p[3] for s in SVC): tot += float(p[2])
out.update(solids=int(g[0]), open=int(g[1]), stone_overlap=tot, joints=json.load(open("docs/build.json"))["net"]["joints"]+0); json.dump(out, open("docs/checks.json", "w"), indent=1); print(out); sys.exit(bool(out["collisions"]))
