# Why it stands

Stone buildings mostly fail by shape, not by crushing. If a line of push fits inside the stone, the arch can stand. This is Jacques Heyman's method, and `voussoir/statics.py` uses it.

| Check | Result |
| --- | --- |
| Arcade arch | Could be @@ring@@ times thinner and still stand |
| Main buttress, still air | @@tip@@ times safe against tipping |
| Main buttress, storm | @@tip2@@ times safe against tipping |
| Crossing pier | Carries about @@tower@@ tonnes |
| West tower in a storm | @@west2@@ times safe against turning over |
| Spire in a storm | @@spire2@@ times safe on weight alone, so steel rods hold it down |
| Earthquake | A sideways push of @@quake@@% of the weight would rock a buttress. The code asks for 1% here |
| Parish chapel wall in a storm | @@chsafe@@ with its buttresses, only @@chbare@@ without them |
| Vault closed with no flying buttress | Only @@noflyer@@. This stage is not allowed |

The vault pushes outward. The flying buttress catches that push high up and hands it to the buttress outside. The pinnacle is ballast: its weight turns the push down toward the ground.

## Not checked

- Soil, caves and settling
- The transept ends and the lantern vault
- Twisting, swinging bells and other moving loads

The site was chosen for its quiet ground. The same building would not be safe where earthquakes are strong. Many medieval vaults fell while half built, so sheet S-203 checks those stages.
