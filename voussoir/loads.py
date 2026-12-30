"""Rule-of-thumb sums that size the building systems. Every input here is an assumption unless a source is named."""
from .program import *
SEATS, FLOOR, VOL = 1024, 3085., 50900.          # people, m2, m3 of heated air
IN_C, OUT_C = 14., -9.                            # winter design temperatures, C. People keep coats on; the floor is warm
UA = {"Stone walls, 0.8 W/m²K": 8000*.8, "Windows with inner glazing, 2.8": 1292*2.8, "Vaults insulated from above, 0.35": 3300*.35, "Floor edge": 460., "Leaks, 0.15 air change an hour": .15*VOL*.335}
def heat():
    dt = IN_C-OUT_C; ua = sum(UA.values()); fresh = fresh_m3s(); vent = fresh*1.2*1005*dt*.25/1000; loss = ua*dt/1000+vent; floor = FLOOR*.88*60/1000
    return dict(ua=ua, dt=dt, envelope=ua*dt/1000, vent=vent, loss=loss, floor=floor, air=loss-floor, supply=6.0, rise=(loss-floor)/(6.0*1.2*1.005), pump=360., bores=32, depth=170., ground=32*170*50/1000, cop=4.0)
def fresh_m3s(): return (SEATS*5+FLOOR*10.7639*.06)*.000471947          # ASHRAE 62.1, places of religious worship: 5 cfm a person and 0.06 cfm a sq ft
def power():
    L = {"Lighting": FLOOR*9/1000, "Heat pumps": 360/4.0, "Fans and pumps": 28., "Sound, organ, bells": 30., "Support building": 70., "Outlets and events": 60.}; c = sum(L.values()); return dict(items=L, connected=c, demand=c*.75, transformer=300, generator=150)
def fire(): n = 6; q = 25.; return dict(zone=n*q, minutes=60, tank=60., hoses=2)             # mist: one roof zone of heads at 25 L/min plus two hose reels
def storm(): i = 100/3600/1000; r = 3560.; return dict(area=r, flow=r*i*1000, rain="100 mm an hour", store=2*8*5*2.4+8*5*2.4)
def water(): return dict(wc=11, basin=6, basis="One toilet per 150 men and per 75 women, one basin per 200 people")
def exits():
    seats = SEATS; others = 100; load = seats+others; doors = [("West doors", 3.4), ("North tower door", 1.8), ("South tower door", 1.8), ("North transept doors", 2.5), ("South transept doors", 2.5), ("North choir exit", 1.2), ("South choir exit", 1.2)]; need = load*.2*.0254       # 0.2 inch a person
    return dict(load=load, others=others, doors=doors, width=sum(w for _, w in doors), need=need, main=need/2, walk_before=64., walk=max(17+5.6+3, 0))
def report(): return dict(heat=heat(), fresh=fresh_m3s(), power=power(), fire=fire(), storm=storm(), water=water(), exits=exits())
