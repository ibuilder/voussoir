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
def vault(w=W, h=RISE_HI, z=Z_HIGH, rb=None, z0=None, fill=5.0, react=.45):
    """Whole high vault bay by balance of one half: weight out over the haunch, push at the crown."""
    from .build import RH, Z0H; rb = rb or RH; z0 = z0 or Z0H; q = [halfweb(B/2, (1, 0), h, (B/2/h, w/2/h), h, z0), halfweb(w/2, (0, 1), h, (B/2/h, w/2/h), h, z0)]; Wt = My = 0
    for m in q:
        V = np.array(m[1]); F = np.array(m[2]); t = V[F]; v = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2]))/6; c = t.sum(1)/4; s = np.sign(v.sum()); Wt += 2*G*(v*s).sum(); My += 2*G*(v*s*c[:, 1]).sum()        # two of each half web in half a bay
    for a, n, wd, dp, cy in ((h, 2, rb[0], rb[1], w/2/h), (w/2, 1, rb[2], rb[3], 1.)):
        R = rc(a, h); p = np.linspace(math.asin(z0/R), math.acos((R-a)/R), 60); r = R-dp/2; dw = G*wd*dp*.72*r*(p[1]-p[0])*n; Wt += dw*60; My += (dw*(R-r*np.cos(p))*cy).sum()
    fill = GR*fill; Wt += fill; My += fill*1.0; e = My/Wt                       # rubble in the two pockets; the push leaves the solid springer about 0.45 m in from the wall face
    P = [Wt*(e-react)/(h+.1-t) for t in (z0*.55, z0*1.35)]; return dict(half=Wt, e=e, push=(min(P), max(P)), z=z+z0*.95)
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
def wind(z):
    """Service wind pressure at height z, Pa: 0.6 of the design gust, open ground, ASCE 7 velocity profile."""
    return .6*.613*(WIND_MPH*.44704)**2*.85*2.01*(max(z, 4.6)/274.3)**(2/9.5)
def push(z0, z1, width, cf=1.35, n=40):
    z = np.linspace(z0, z1, n+1); m = (z[1:]+z[:-1])/2; dz = (z1-z0)/n; w = np.array([width(t) if callable(width) else width for t in m]); p = np.array([wind(t) for t in m])*cf*w*dz/1000; return p.sum(), (p*(m-z0)).sum()                      # kN, kNm about z0
def towers():
    out = {}; L = loads(None)
    H1, M1 = push(Z_WALL, Z_TOW, W+2*T); r = 5.9; H2, M2 = push(Z_TOW, Z_SPIRE, lambda z: 2*r*(Z_SPIRE-z)/(Z_SPIRE-Z_TOW)); lev = 2*IN; Mb = M1+H1*(Z_WALL-Z_HIGH)+M2+H2*(Z_TOW-Z_HIGH); pr = L["crossing"]; out["lantern"] = dict(name="Lantern tower and spire on four piers", H=H1+H2, M=Mb, dead=pr*4, change=Mb/lev/2, factor=pr*4*IN/Mb)
    Ws = 75*9.+190*.022*113*1.0+60; Ms = M2; ax = 5.4; out["spire"] = dict(name="Oak and lead spire on the tower", H=H2, M=Ms, dead=Ws, factor=Ws*ax/Ms, hold=max(0, (2*Ms-Ws*ax)/(2*ax)/4))
    w = A+2*T; Hw, Mw = push(0, Z_WTOW, w); Hc, Mc = push(Z_WTOW, Z_WTOW+10.5, lambda z: 7.7*(Z_WTOW+10.5-z)/10.5); Mw += Mc+Hc*Z_WTOW; ar = (w*w-A*A)*.80; Wt = ar*Z_WTOW*G+350; Zs = (w**4-A**4)/(6*w)*.80; out["west"] = dict(name="West tower, standing alone", H=Hw+Hc, M=Mw, dead=Wt, factor=Wt*w/2/Mw, stress=(Wt/ar/1000, (Wt/ar-Mw/Zs)/1000, (Wt/ar+Mw/Zs)/1000)); return out
def quake():
    """Seismic category A needs 1% of the weight sideways. The masonry check: how hard can the ground shove the cross-section before it rocks over?"""
    b = buttress()["cases"]["Still air"]; N_ = b["N"]; y = T+A+T; hcg = 8.2; cap = b["toe"]/hcg*.9; return dict(ss=SS, s1=S1, sds=SS*2/3*.9, need=.01, capacity=cap, factor=cap/.01, short=cap/(SS*2/3*2.5/1.5*1.0))
def stages():
    """The half-built church. Each case is one 6 m bay or one tower, in service wind."""
    q = wind(22)/1000; o = []
    def st(n, W_, arm, M_, fix): o.append(dict(name=n, W=W_, M=M_, factor=W_*arm/M_, fix=fix))
    h = Z_WALL-13.6; st("High wall up, no roof and no flyers", B*h*T*.74*G, T/2, q*1.3*B*h*h/2, "Brace to the scaffold; never leave more than one bay free")
    h = Z_WALL-Z_CLE; st("High wall with flyers in place, no vault", B*h*T*.70*G+280, T/2+.9, q*1.3*B*h*h/2*.55, "Flyers prop the wall; timber struts keep them from pushing in")
    v = vault(); hz = Z_HIGH+2-13.6; st("High vault closed with no flyers", B*(Z_WALL-13.6)*T*.74*G+v["half"]+B*W/2*3.2, T/2-.15, v["push"][0]*hz, "Not allowed. The margin falls below 2")
    H1, M1 = push(Z_WALL, Z_TOW, W+2*T); L = loads(None)["crossing"]*4*.72; st("Lantern tower at full height, no spire", L, IN, M1+H1*(Z_WALL-Z_HIGH), "Safe once all four arms stand")
    a = math.pi*.62**2; st("Nave pier alone, 8 m high", a*8*G, .7, wind(6)/1000*1.2*1.6*8*8/2, "Guy or brace until the arcade closes"); return o
def bearing():
    """Weight on the ground under each kind of support. Limestone near Georgetown should carry it, but borings decide."""
    L = loads(None); t = towers(); w = A+2*T; return [dict(name="Crossing pier pad, 6.4 m square", N=L["crossing"]+6.4*6.4*2.2*24, area=6.4**2), dict(name="Nave pier pad", N=L["nave"]+3.5*3.5*24*1.0, area=math.pi*(.62+.17+.18+.95)**2), dict(name="West tower strips", N=t["west"]["dead"]*1.05, area=(w+1.9)**2-(A-1.9)**2), dict(name="Main buttress strip", N=buttress()["cases"]["Still air"]["N"]*1.1, area=(1.3+1.9)*(3.9+T+1.9)*.9)]
def chapel():
    """The two-bay chapel, for one 6 m length of wall with its buttress, taken as one T-shaped block at floor level."""
    from shapely.geometry import Polygon; from .build import RL, Z0L; from .chapel import ZS, ZW, ZR, BUT; v = vault(A, RISE_LO, ZS, RL, Z0L, 1.5, .30); d = BUT[1][0]; P = Polygon(BUT); Wb = P.area*G; Nw = (B*ZW-13.0)*T*G; roof = 5.2*B*1.9; H = v["push"][1]; H1, M1 = push(0, ZW, B); H2, M2 = push(ZW, ZR, B); N = Nw+roof+v["half"]+Wb; res = {}
    ar = B*T+d; c = (B*T*(d+T/2)+d*d/2)/ar; I = B*T**3/12+B*T*(d+T/2-c)**2+d**3/12+d*(c-d/2)**2
    for nm, hh, m in (("Still air", H, H*v["z"]), ("Storm", H+H1+.6*H2, H*v["z"]+M1+.6*(M2+H2*ZW))): Mr = (Nw+roof)*(d+T/2)+v["half"]*(d+T-.1)+Wb*(d-P.centroid.x); a_ = (Mr-m)/N; e = c-a_; res[nm] = dict(H=hh, N=N, factor=Mr/m, bare=((Nw+roof)*T/2+v["half"]*(T-.1))/m, toe=a_, stress=(N/ar+N*e*c/I)/1000, least=(N/ar-N*e*(d+T-c)/I)/1000)
    return dict(vault=v, wall=Nw, roof=roof, buttress=Wb, depth=d, cases=res, ground=(N+(2.2*B+1.8*d)*.6*24+.9*ar*G)/(2.2*B+1.8*d))
def plant():
    """Steel under the ground floor corridor walls. Those walls carry both floors, and the plant room below them has no walls of its own."""
    from .support import STEEL, BEAM
    d, w, tw, tf = BEAM; Zp = w*tf*(d-tf)+tw*(d-2*tf)**2/4; I = (w*d**3-(w-tw)*(d-2*tf)**3)/12; dead_f, live, wall = 4.0+1.5, 4.8, 3.0*3.9; o = []
    for (y, L), trib, up in zip(STEEL.items(), ((30.85-24.4)/2+1.2, (40.6-33.35)/2+1.2), (3.0*3.6, 3.0*3.6)):
        sp = max(b-a for a, b in zip(L, L[1:])); g = 2*dead_f*trib+wall+up+1.3; q = 2*live*trib; u = 1.2*g+1.6*q; M_ = u*sp**2/8; cap = .9*345000*Zp; col = max((b-a) for a, b in zip(L, L[2:]))/2
        o.append(dict(name="South line" if y < 32 else "North line", span=sp, dead=g, live=q, moment=M_, cap=cap, use=M_/cap, shear=u*sp/2/(.9*.6*345000*d*tw), sag=5*q*sp**4/(384*2e8*I)*1000, limit=sp/360*1000, col=u*col, colcap=1500., pad=((g+q)*col+1.5*1.5*.5*24)/1.5**2))
    n = sum(len(L)-2 for L in STEEL.values()); m = sum(L[-1]-L[0] for L in STEEL.values()); return dict(lines=o, columns=n, length=m, tonnes=m*.123+n*3.06*.060)
def report():
    lo = Arch(B/2, RISE_LO); a = arch(B/2, RISE_LO, lo.R-.8, lo.R-.1, T, G*T*.85, Z_CLE-Z_ARC); L = loads(None); cr = Arch(W/2, RISE_HI); x = arch(W/2, RISE_HI, cr.R-1.05, cr.R, T, G*T, Z_TOW-Z_HIGH); return dict(arcade=a, crossing=x, buttress=buttress(), piers=piers(L), loads=L, towers=towers(), quake=quake(), stages=stages(), plant=plant(), chapel=chapel(), bearing=[{**b, "kpa": b["N"]/b["area"]} for b in bearing()])
if __name__ == "__main__":
    import json; r = report(); json.dump(r, open("docs/statics.json", "w"), indent=1, default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o)); print(json.dumps(json.load(open("docs/statics.json")), indent=1))
