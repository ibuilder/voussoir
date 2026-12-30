"""Flat pictures for the drawing set, each with its real width in metres. Model axes: x east, y north, z up; three.js uses x, z, -y."""
import sys, json, pathlib; sys.path.insert(0, "tools"); from shot import shots
D = pathlib.Path("docs/views"); D.mkdir(exist_ok=True); SKIN = '["gold"]'
V = dict(  # name: width m, height m, centre x, z..., js options
    south=(130, 92, dict(p=[-12, 41, 300], t=[-12, 41, 0], clip=[[0, 1, 0, .12]], shadow=1, sun=[-90, 130, 160], li=.95, hi=.55)), west=(62, 92, dict(p=[-300, 41, 0], t=[0, 41, 0], clip=[[0, 1, 0, .12]], shadow=1, sun=[-160, 110, 70], li=.95, hi=.55)), east=(62, 92, dict(p=[300, 41, 0], t=[0, 41, 0], clip=[[0, 1, 0, .12]], shadow=1, sun=[160, 110, 70], li=.95, hi=.55)), north=(66, 92, dict(p=[0, 41, -300], t=[0, 41, 0], clip=[[0, 1, 0, .12]], shadow=1, sun=[-70, 110, -160], li=.95, hi=.55)),
    long=(130, 92, dict(p=[-12, 41, 300], t=[-12, 41, 0], clip=[[0, 0, -1, 0]], hide=["pew"])), cross=(44, 60, dict(p=[-28.4, 27, 0], t=[100, 27, 0], clip=[[1, 0, 0, 28.4]])), trans=(66, 92, dict(p=[0, 41, 0], t=[100, 41, 0], clip=[[1, 0, 0, 0]])), roof=(130, 66, dict(p=[-12, 300, 0], t=[-12, 0, 0], up=[0, 0, -1], clip=[[0, 1, 0, .1]], shadow=1, sun=[-110, 150, 90], li=.95, hi=.6)), site=(160, 104, dict(p=[-12, 300, 0], t=[-12, 0, 0], up=[0, 0, -1], shadow=1, sun=[-110, 150, 90], li=.95, hi=.6, show=["ground", "paving", "tree"])),
    rcp=(130, 66, dict(p=[-12, 8.6, 0], t=[-12, 300, 0], up=[0, 0, -1], clip=[[0, 1, 0, -8.6]], li=.35, hi=1.0)), bayin=(9, 27, dict(p=[-22.4, 13.0, 0], t=[-22.4, 13.0, -20], clip=[[1, 0, 0, 25.4], [-1, 0, 0, -19.4], [0, -1, 0, 26.0]], li=.35, hi=.95)), bayout=(9, 40, dict(p=[-22.4, 19, 200], t=[-22.4, 19, 0], clip=[[1, 0, 0, 26.05], [-1, 0, 0, -18.75], [0, 1, 0, .1]], shadow=1, sun=[-90, 130, 160], li=.95, hi=.55)), rose=(10, 10, dict(p=[-300, 19, 0], t=[0, 19, 0], shadow=1, sun=[-160, 110, 70], li=.9, hi=.6)), portal=(14, 14, dict(p=[-300, 6, 0], t=[0, 6, 0], clip=[[0, 1, 0, .1]], shadow=1, sun=[-160, 110, 70], li=.9, hi=.6)))
if __name__ == "__main__":
    pick = sys.argv[1:] or list(V); L = []
    for k in pick: w, h, o = V[k]; s = min(3000/w, 2100/h); L.append((str(D/f"{k}.jpg"), round(w*s), round(h*s), f"__v.ortho({json.dumps({**o, 'w': w})})"))
    shots(L)
    from PIL import Image, ImageOps
    if "rcp" in pick: ImageOps.mirror(Image.open(D/"rcp.jpg")).save(D/"rcp.jpg", quality=88)
    json.dump({k: v[:2] for k, v in V.items()}, open(D/"index.json", "w"))
