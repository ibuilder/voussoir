"""Open every page in Chrome on a desktop and a phone, load the IFC file and every sheet, and fail on any error."""
import functools, http.server, json, sys, threading, pathlib, ifcopenshell
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory="docs")); threading.Thread(target=h.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{h.server_port}/"; bad = []; shots = pathlib.Path("/tmp/shots"); shots.mkdir(exist_ok=True)
with sync_playwright() as p:
    A = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-sandbox"]
    try: b = p.chromium.launch(channel="chrome", args=A)
    except Exception: b = p.chromium.launch(args=A)
    for name, w, hh in (("desktop", 1280, 900), ("phone", 390, 844)):
        c = b.new_context(viewport=dict(width=w, height=hh)); g = c.new_page(); g.route("**/fonts.g*/**", lambda r: r.abort()); g.set_default_timeout(90000)
        g.on("pageerror", lambda e: bad.append(str(e))); g.on("console", lambda m: m.type == "error" and "ERR_FAILED" not in m.text and bad.append(m.text)); g.on("response", lambda r: r.status >= 400 and bad.append(f"{r.status} {r.url}"))
        wide = lambda: g.evaluate("document.documentElement.scrollWidth") > w and bad.append(f"{name} {g.url} is too wide")
        g.goto(U); g.wait_for_function("document.getElementById('msg').hidden", timeout=120000); g.wait_for_timeout(1500); g.screenshot(path=shots/f"{name}-home.png"); wide()
        for v in ("cut", "arches", "systems"): g.click(f"#modes [data-m={v}]"); g.wait_for_timeout(1800); g.locator("#stage").screenshot(path=shots/f"{name}-{v}.png")
        g.click("#skey [data-s='Water mist']"); g.wait_for_timeout(600); g.locator("#stage").screenshot(path=shots/f"{name}-mist.png"); g.click("#modes [data-m=whole]"); g.click("[data-v=out]"); g.locator("#prog").fill("20"); g.wait_for_timeout(1800); g.locator("#stage").screenshot(path=shots/f"{name}-build.png")
        "Finished in " in g.locator("#big").inner_text() or bad.append("calculator is silent"); g.locator("#big").inner_text().endswith(str(json.load(open("docs/figures.json"))["open"])) or bad.append("calculator and workbook disagree"); g.click("[data-k=chapel]"); g.wait_for_timeout(2500); "Step 11 of 11" in g.locator("#say").inner_text() or bad.append("chapel label wrong: "+g.locator("#say").inner_text()); g.locator("#stage").screenshot(path=shots/f"{name}-chapel.png"); g.click("[data-k=bay]"); g.wait_for_timeout(2500); g.locator("#stage").screenshot(path=shots/f"{name}-bay.png")
        for f in ("index.html", "plan.html", "guide.html"):
            g.goto(U+f); g.wait_for_timeout(500); wide(); g.evaluate("document.querySelectorAll('img').forEach(i => i.loading = 'eager')"); g.wait_for_function("[...document.images].every(i => i.complete)"); g.evaluate("[...document.images].every(i => i.naturalWidth)") or bad.append(f"{f} picture missing"); g.screenshot(path=shots/f"{name}-{f[:-5]}.png", full_page=True)
            for a in set(g.evaluate("[...document.querySelectorAll('a')].map(a => a.getAttribute('href'))")):
                if a.startswith("#"): g.evaluate("i => !!document.getElementById(i)", a[1:]) or bad.append(f"{f} dead anchor {a}")
                elif not a.startswith("http"): g.request.get(U+a).ok or bad.append(f"{f} broken link {a}")
        g.goto(U+"models.html"); g.wait_for_function("document.getElementById('say').textContent.startsWith('voussoir-bay.ifc: ')", timeout=240000); n = int(g.evaluate("document.body.dataset.parts")); k = sum(1 for e in ifcopenshell.open("docs/ifc/voussoir-bay.ifc").by_type("IfcElement") if e.Representation); n == k or bad.append(f"IFC page shows {n} of {k} parts"); g.wait_for_timeout(500); g.screenshot(path=shots/f"{name}-models.png"); wide()
        if name == "desktop": g.click("[data-f=voussoir-cathedral]"); g.wait_for_function("document.getElementById('say').textContent.startsWith('voussoir-cathedral.ifc: ')", timeout=400000); g.wait_for_timeout(1500); g.screenshot(path=shots/"desktop-cathedral.png")
        g.goto(U+"drawings.html"); L = json.load(open("docs/drawings/index.json"))
        for i, (no, _) in enumerate(L):
            g.wait_for_function(f"document.body.dataset.ready=='{no}'"); i == 14 and g.screenshot(path=shots/f"{name}-drawing.png"); wide()
            ink = g.evaluate("(()=>{const c=document.getElementById('c'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=40)n+=d[i]<200;return n})()"); ink < 100 and bad.append(no+" is blank"); g.click("#b")
        c.close(); print(name, n, "parts,", len(L), "sheets")
    b.close()
print("\n".join(sorted(set(bad))) or "no errors"); sys.exit(bool(bad))
