"""Rule-of-thumb sums that size the building systems. Every input here is an assumption unless a source is named."""
from .program import *
SEATS, FLOOR, VOL = 1024, 3085., 50900.          # people, m2, m3 of heated air
IN_C, OUT_C = 17., -3.                            # winter design temperatures, C, central Texas. The floor is warm
IN_S, OUT_S = 25., 37.                            # summer
UA = {"Stone walls, 0.8 W/m²K": 8000*.8, "Windows with inner glazing, 2.8": 1292*2.8, "Vaults insulated from above, 0.35": 3300*.35, "Floor edge": 460., "Leaks, 0.15 air change an hour": .15*VOL*.335}
BORES = 60
def heat():
    dt = IN_C-OUT_C; ua = sum(UA.values()); fresh = fresh_m3s(); vent = fresh*1.2*1005*dt*.25/1000; loss = ua*dt/1000+vent; floor = min(FLOOR*.88*60/1000, loss*.62); d = 170.
    return dict(ua=ua, dt=dt, envelope=ua*dt/1000, vent=vent, loss=loss, floor=floor, air=loss-floor, supply=6.0, rise=(loss-floor)/(6.0*1.2*1.005), pump=420., bores=BORES, depth=d, ground=BORES*d*50/1000, cop=4.0)
def cool():
    """Summer. The stone evens out day and night, so walls see the day's average, 31 C. Only the lowest 4 m is held at 25 C; heat above that is left to rise and leave."""
    I = {"Walls, windows and vaults, on the day's average": sum(v for k, v in UA.items() if "Leaks" not in k)*(31-IN_S)/1000*.55, "Sun through stained glass": 1292*.5*150*.30/1000, "1,124 people": 1124*.115, "Lights and sound": 45., "Fresh air, after 70% recovery": fresh_m3s()*1.2*22*.30, "Leaks": UA["Leaks, 0.15 air change an hour"]*12/1000*1.6, "Support building": 95.}; t = sum(I.values()); return dict(items=I, total=t, reject=t*1.22, floor=FLOOR*.88*32/1000)
def fresh_m3s(): return (SEATS*5+FLOOR*10.7639*.06)*.000471947          # ASHRAE 62.1, places of religious worship: 5 cfm a person and 0.06 cfm a sq ft
def feeders():
    """Every panel fed from the main board. 480Y/277 V, three phase; cable from the ampacity table at 75 C, copper; run length from the model layout."""
    T = [(30, "10 AWG", .0033), (55, "6 AWG", .0014), (85, "4 AWG", .00082), (115, "2 AWG", .00052), (150, "1/0 AWG", .00033), (200, "3/0 AWG", .00021), (255, "250 kcmil", .00015), (310, "350 kcmil", .00011), (380, "500 kcmil", .00008)]; out = []
    for n, kw, m, sb in (("HP  Heat pumps, three", cool()["total"]/4.2, 14, "No"), ("AH  Air handler and pumps", 20, 16, "Fans only"), ("EF  Lantern exhaust fans", 8, 95, "Yes"), ("FP  Mist and sprinkler pumps", 30, 14, "Yes"), ("LW  Lighting and sound, west", 34, 62, "Exit lights"), ("LE  Lighting and sound, east", 34, 88, "Exit lights"), ("T   Tower panel, bells, spire", 14, 118, "Exit lights"), ("O   Organ blower", 9, 48, "No"), ("S1  Support building, ground", 32, 22, "Alarm, exits"), ("S2  Support building, upper and kitchen", 38, 26, "No"), ("L   Lift", 18, 24, "One trip"), ("X   Outside and parking lights", 9, 190, "No")):
        a = kw*1000/(1.732*480*.9)*1.25; br = next(b for b in (20, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200, 225, 250, 300) if b >= a); c = next(t for t in T if t[0] >= br); out.append(dict(name=n, kw=kw, amps=a/1.25, breaker=br, cable=c[1], m=m, drop=1.732*a/1.25*c[2]*m*1.05/480*100*3.28/3.28, backup=sb))
    return out
def backup():
    B = [("Mist and sprinkler pumps", 30, 1), ("Lantern exhaust fans for smoke", 8, 1), ("Alarm, voice and panels", 5, 24), ("Exit and path lights", 6, 1.5), ("Lift, one trip at a time", 18, .5), ("Air handler fan", 12, 1), ("Sacristy cooler, security, network", 6, 24)]; return dict(items=B, kw=sum(b[1] for b in B), fuel=(35*.30*24+82*.30*1)*1.1)
def power():
    f = {q["name"].split(" ")[0]: q["kw"] for q in feeders()}; L = {"Heat pumps, on a hot day": f["HP"], "Fans and fire pumps": f["AH"]+f["EF"]+f["FP"], "Church lighting, sound, bells": f["LW"]+f["LE"]+f["T"], "Organ blower": f["O"], "Support building and lift": f["S1"]+f["S2"]+f["L"], "Outside lights": f["X"]}; c = sum(L.values()); return dict(items=L, connected=c, demand=c*.69, transformer=300, generator=150, feeders=feeders())
def fire(): n = 6; q = 25.; return dict(zone=n*q, minutes=60, tank=60., hoses=2)             # mist: one roof zone of heads at 25 L/min plus two hose reels
def storm(): i = 127/3600/1000; r = 3560.; return dict(area=r, flow=r*i*1000, rain="127 mm an hour", store=2*8*5*2.4+8*5*2.4)
def water(): return dict(wc=11, basin=6, basis="One toilet per 150 men and per 75 women, one basin per 200 people")
def exits():
    seats = SEATS; others = 100; load = seats+others; doors = [("West doors", 3.4), ("North tower door", 1.8), ("South tower door", 1.8), ("North transept doors", 2.5), ("South transept doors", 2.5), ("North choir exit", 1.2), ("South choir exit", 1.2)]; need = load*.2*.0254       # 0.2 inch a person
    return dict(load=load, others=others, doors=doors, width=sum(w for _, w in doors), need=need, main=need/2, walk_before=64., walk=max(17+5.6+3, 0))
def report(): return dict(heat=heat(), cool=cool(), fresh=fresh_m3s(), power=power(), fire=fire(), storm=storm(), water=water(), exits=exits())
