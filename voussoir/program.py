"""Every size that sets the building. Metres. x runs east (altar end), y runs north, origin under the crossing tower."""
import math
B = 6.0          # bay length along the nave
W = 12.0         # clear width of the nave, choir and transepts
T = 1.4          # thickness of the arcade and outer walls
A = 6.0          # clear width of an aisle
Z_ARC = 8.0      # arcade and aisle vaults spring here
Z_TRI = 13.2     # triforium passage
Z_CLE = 17.5     # foot of the clerestory
Z_HIGH = 18.0    # high vault springs here
Z_WALL = 25.5    # wall head, foot of the great roof
Z_LAN = 38.0     # lantern vault springs here
Z_TOW = 48.5     # crossing tower wall head
Z_SPIRE = 85.0
Z_WTOW = 41.0    # west tower wall head
NAVE, CHOIR, ARM = 9, 4, 3      # bays; the ninth nave bay stands between the west towers
APSE = 7         # sides of the rounded east end
H, IN, OUT = W/2, W/2+T, W/2+T+A          # inner wall face, outer face of arcade wall, inner face of aisle wall
X0 = IN          # nave bays start here, west of the crossing arch
XW = -(X0+NAVE*B)            # inner face of the west wall
XE = X0+CHOIR*B              # centre of the apse
YT = IN+ARM*B                # inner face of transept end walls
def rc(a, h): return (a*a+h*h)/(2*a)      # radius of a pointed arch of half span a and rise h, centre on the springing line
RISE_HI = math.hypot(W, B)/2              # the diagonal rib is a half circle, and every other arch is drawn to reach the same height
RISE_LO = math.hypot(A, B)/2
RISE_LAN = math.hypot(W, W)/2
JOINT = .008
WEB = .20        # vault web thickness
PLACE = "near Georgetown, Texas"; WIND_MPH = 115; SS, S1 = .055, .035          # wind for risk category III, to be confirmed; earthquake figures from the USGS design map service, ASCE 7-16
PHASES = [(1, "Foundations"), (2, "Choir and apse"), (3, "Crossing and transepts"), (4, "Nave, east half"), (5, "Nave, west half"), (6, "West front and towers"), (7, "Lantern tower and spire"), (8, "Glass, floors and furnishing")]
STEPS = [(1, "Piers and outer walls"), (2, "Arcade arches"), (3, "Aisle vaults and triforium"), (4, "Clerestory walls"), (5, "Timber roof"), (6, "Flying buttresses"), (7, "High vault"), (8, "Systems and finish")]
