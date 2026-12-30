"""Does it stand up? Heyman's rules for masonry: stone takes no tension, does not slide, and stress is low, so an arch is safe if a line of push fits inside the stone."""
import math, numpy as np
from scipy.optimize import linprog
from .program import *
from .geo import Arch, halfweb, solidvol, rc
G = 23.0             # kN per cubic metre, limestone in lime mortar
GR = 18.0            # rubble in the vault pockets
def fit(x, M, lo, hi, sym=True):
    """Line of push z(x)=c+s*x-q*M(x), q=1/H. Returns the least and greatest horizontal push, kN."""
    out = []
    A = np.r_[np.c_[np.ones_like(x), x, -M], np.c_[-np.ones_like(x), -x, M]]; b = np.r_[hi, -lo]; bd = [(None, None), (0, 0) if sym else (None, None), (1e-6, None)]
    for sg in (1, -1): r = linprog((0, 0, sg), A_ub=A, b_ub=b, bounds=bd); out.append(1/r.x[2] if r.status == 0 else None if r.status == 2 else 0. if sg < 0 else float("inf"))
    return (out[1], out[0]) if out[0] else None
def arch(a, h, r_in, r_out, width, load, z_top, xs=.93):
    """Symmetric pointed arch. x from the crown outward; load is wall or fill standing on the ring up to z_top above the springing."""
    R = rc(a, h); o = R-a; x = np.linspace(0, xs*(r_in-o), 160); up = np.sqrt(np.maximum(r_out**2-(x+o)**2, 0)); lo = np.sqrt(np.maximum(r_in**2-(x+o)**2, 0)); w = G*width*(up-lo)+load*np.maximum(z_top-up, 0); dx = x[1]-x[0]; V = np.r_[0, np.cumsum((w[1:]+w[:-1])/2*dx)]; M = np.r_[0, np.cumsum((V[1:]+V[:-1])/2*dx)]; r = fit(x, M, lo, up)
    k = 1.
    if r:
        lo_, hi_ = 1., 12.
        for _ in range(30):
            k = (lo_+hi_)/2; c, t = (up+lo)/2, (up-lo)/2/k; ok = fit(x, M, c-t, c+t); lo_, hi_ = (k, hi_) if ok else (lo_, k)
    return dict(push=r, W=V[-1], gsf=k if r else 0)
def flyer():
    from .model import Cathedral; k = Cathedral.FLY; y = np.linspace(k["y0"], k["y1"], 120); lo = k["zc"]+np.sqrt(k["r"]**2-(y-k["yc"])**2); hi = k["top0"]+(k["top1"]-k["top0"])*(y-k["y0"])/(k["y1"]-k["y0"])+.2; ex = k["zc"]+np.sqrt((k["r"]+k["d"])**2-(y-k["yc"])**2); w = G*(k["w"]*(np.minimum(ex, hi)-lo)+.6*np.maximum(hi-ex, 0)); dy = y[1]-y[0]; V = np.r_[0, np.cumsum((w[1:]+w[:-1])/2*dy)]; M = np.r_[0, np.cumsum((V[1:]+V[:-1])/2*dy)]
    r = fit(y-y[0], M, lo, hi, sym=False); crush = .1*30000*k["w"]*k["d"]; return dict(least=r[0], most=min(r[1], crush), W=V[-1], crush=crush)
def vault():
    """Whole high vault bay by balance of one half: weight out over the haunch, push at the crown."""
    from .build import RH, Z0H; h = RISE_HI; q = [halfweb(B/2, (1, 0), RISE_HI, (B/2/RISE_HI, W/2/RISE_HI), h, Z0H), halfweb(W/2, (0, 1), RISE_HI, (B/2/RISE_HI, W/2/RISE_HI), h, Z0H)]; Wt = My = 0
    for m in q:
        V = np.array(m[1]); F = np.array(m[2]); t = V[F]; v = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2]))/6; c = t.sum(1)/4; s = np.sign(v.sum()); Wt += 2*G*(v*s).sum(); My += 2*G*(v*s*c[:, 1]).sum()        # two of each half web in half a bay
    for a, n, wd, dp, cy in ((RISE_HI, 2, RH[0], RH[1], W/2/RISE_HI), (W/2, 1, RH[2], RH[3], 1.)):
        R = rc(a, h); p = np.linspace(math.asin(Z0H/R), math.acos((R-a)/R), 60); r = R-dp/2; dw = G*wd*dp*.72*r*(p[1]-p[0])*n; Wt += dw*60; My += (dw*(R-r*np.cos(p))*cy).sum()
    fill = GR*5.0; Wt += fill; My += fill*1.0; e = My/Wt; react = .45                       # rubble in the two pockets; the push leaves the solid springer about 0.45 m in from the wall face
    P = [Wt*(e-react)/(h+.1-z) for z in (Z0H*.55, Z0H*1.35)]; return dict(half=Wt, e=e, push=(min(P), max(P)), z=Z_HIGH+Z0H*.95)
def buttress(wind=1.1):
    """Main buttress at the ground: flyer push, its own weight, the pinnacle, half the aisle vault and the aisle wall."""
    from .model import Cathedral; from shapely.geometry import Polygon
    v, f = vault(), flyer(); y = T+A+T; P = Polygon([(y, 0), (y+3.9, 0), (y+3.9, 5.8), (y+3.4, 6.7), (y+3.4, 12.2), (y+2.8, 13.3), (y+2.8, 18.6), (y-1.0, 19.4), (y-1.0, 13.4), (y, 13.4)]); w = 1.3; Wb = P.area*w*G; Wp = (1.24**2*2.9+1.24**2*3.8/3+.5)*G; aisle = 13.4*T*2.2*G; yb = P.centroid.x; k = Cathedral.FLY
    Hq = v["push"][1]; H = max(Hq, f["least"]); hz = k["top1"]-.7; av = arch(A/2, RISE_LO, rc(A/2, RISE_LO), rc(A/2, RISE_LO)+.2, B*.75, 0, 0, xs=.8); Ha = 2.1*G*.2*B*A*1.25/2*.9/RISE_LO*1.0; res = {}
    wp = wind*B*((Z_WALL-Z_CLE)+.6*(35.4-Z_WALL))*.6                                      # 60% of roof and clerestory wind goes to the leeward buttress
    fv = f["W"]*.75+H*(k["top0"]-k["top1"])/(k["y1"]-k["y0"])*.6                                  # the sloping strut brings weight down as well as push
    for nm, hh in (("Still air", H), ("Storm", H+wp)):
        fv_ = f["W"]*.75+hh*(k["top0"]-k["top1"])/(k["y1"]-k["y0"])*.6; N = Wb+Wp+aisle+fv_+60; toe = y+3.9; Mt = hh*hz+Ha*9.5; Mr = Wb*(toe-yb)+Wp*(toe-y-1)+aisle*(toe-(y-T/2))+fv_*(toe-(y-1))+60*(toe-(y-T)); a_ = (Mr-Mt)/N; depth = 3.9+T; ecc = depth/2-a_; res[nm] = dict(H=hh, N=N, toe=a_, depth=depth, factor=Mr/Mt, kern=abs(ecc) <= depth/6, inside=a_ > 0, stress=(2*N/(3*a_*w)/1000 if a_ < depth/3 else N/(depth*w)*(1+6*abs(ecc)/depth)/1000))
    return dict(vault=v, flyer=f, aisle=Ha, **{"cases": res})
def piers(ev):
    """Average stress at the foot of the piers. ev gives weights in kN from the model."""
    a = math.pi*.62**2+8*.045; c = math.pi*1.28**2+16*.05; return dict(nave=ev["nave"]/a/1000, crossing=ev["crossing"]/c/1000, a=a, c=c)
def loads(vol):
    """Tributary weights, kN, taken from the same sizes the model uses."""
    wall = B*(Z_CLE-Z_ARC+Z_WALL-Z_CLE)*T*.74*G; roof = B*W/2*1.7*1.9; v = vault(); aisle = B*A/2*1.3*.2*G*1.3; nave = wall+roof+v["half"]*1.25+aisle+math.pi*.62**2*8*G+150
    tower = (4*W*(Z_TOW-Z_WALL)*T*.86+4*T*T*(Z_TOW-Z_HIGH)+4*(W*(Z_WALL-Z_HIGH)-W*RISE_HI*.72)*T+4*math.pi*1.15**2*(Z_HIGH-8)*.6+4*math.pi*1.28**2*8)*G+vaultw(W)+900+1300; return dict(nave=nave, crossing=tower/4+350, spire=900)
def vaultw(L): return L*L*1.35*.2*G*1.5
def report():
    lo = Arch(B/2, RISE_LO); a = arch(B/2, RISE_LO, lo.R-.8, lo.R-.1, T, G*T*.85, Z_CLE-Z_ARC); L = loads(None); cr = Arch(W/2, RISE_HI); x = arch(W/2, RISE_HI, cr.R-1.05, cr.R, T, G*T, Z_TOW-Z_HIGH); return dict(arcade=a, crossing=x, buttress=buttress(), piers=piers(L), loads=L)
if __name__ == "__main__":
    import json; r = report(); json.dump(r, open("docs/statics.json", "w"), indent=1, default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o)); print(json.dumps(json.load(open("docs/statics.json")), indent=1))
