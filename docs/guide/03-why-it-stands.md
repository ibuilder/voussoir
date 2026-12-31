# Why it stands

Stone buildings mostly fail by shape, not by crushing. If a line of push fits inside the stone, the arch can stand. This is Jacques Heyman's method, and `voussoir/statics.py` uses it.

| Check | Result |
| --- | --- |
| Arcade arch | Could be 5.4 times thinner and still stand |
| Main buttress, still air | 2.7 times safe against tipping |
| Main buttress, storm | 2.2 times safe against tipping |
| Crossing pier | Carries about 1,305 tonnes |
| West tower in a storm | 11 times safe against turning over |
| Spire in a storm | 1.5 times safe on weight alone, so steel rods hold it down |
| Earthquake | A sideways push of 22% of the weight would rock a buttress. The code asks for 1% here |
| Parish chapel wall in a storm | 3.8 with its buttresses, only 1.2 without them |
| Vault closed with no flying buttress | Only 1.5. This stage is not allowed |

The vault pushes outward. The flying buttress catches that push high up and hands it to the buttress outside. The pinnacle is ballast: its weight turns the push down toward the ground.

## Not checked

- Soil, caves and settling
- The transept ends and the lantern vault
- Twisting, swinging bells and other moving loads

The site was chosen for its quiet ground. The same building would not be safe where earthquakes are strong. Many medieval vaults fell while half built, so sheet S-203 checks those stages.
