# Models and drawings

| File | Holds |
| --- | --- |
| [voussoir-cathedral.ifc](../ifc/voussoir-cathedral.ifc) | @@parts@@ parts: stone, oak, lead, glass and all building systems |
| [voussoir-bay.ifc](../ifc/voussoir-bay.ifc) | One bay in fourteen steps, with centering |
| [voussoir-temporary-works.ifc](../ifc/voussoir-temporary-works.ifc) | Cranes, scaffold, yard |
| [voussoir-plan-set.pdf](../drawings/voussoir-plan-set.pdf) | @@sheets@@ sheets |

The files are IFC4. Arches, vault bays, flyers and trusses are assemblies that own their stones. Each part has a `Massing_Voussoir` property set with its group, phase and step.

Services are IFC distribution systems with @@joints@@ port connections, so software can trace a pipe from pump to head. Openings left for them are proxies named "Opening in".

Sheets are numbered G general, C site and schedule, A architecture, S structure, M heat and air, P water, F fire, E power and lightning.
