"""Pictures of the 3D model. shots([(file, width, height, js), ...])"""
import http.server, threading, functools, pathlib
from playwright.sync_api import sync_playwright
def shots(L, model="model.json"):
    pathlib.Path("docs/_v.html").write_text('<!doctype html><meta charset=utf8><style>body{margin:0}#stage{height:100vh}</style><div id=stage></div><script>window.__shot=1;window.MODEL="MM";window.TEMP=1;window.PHASES={};window.STEPS={}</script><script src="vendor/three-147.min.js"></script><script src="vendor/OrbitControls-147.js"></script><script src="viewer.js"></script>'.replace("MM", model))
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory="docs"); http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None; s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); pg = b.new_page(viewport=dict(width=1200, height=800)); pg.on("pageerror", lambda e: print("error", e)); pg.on("console", lambda m: print("console", m.text) if m.type == "error" else None); pg.goto(f"http://127.0.0.1:{s.server_port}/_v.html"); pg.wait_for_function("window.__v", timeout=120000); model != "bay-model.json" and pg.wait_for_function("window.__t&&window.__g", timeout=60000)
        for out, w, h_, js in L: pg.set_viewport_size(dict(width=w, height=h_)); pg.wait_for_timeout(300); pg.evaluate("()=>{"+js+"}"); pg.wait_for_timeout(2500); pg.screenshot(path=out, type="jpeg", quality=88, timeout=120000)
        b.close()
    pathlib.Path("docs/_v.html").unlink()
