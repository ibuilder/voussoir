# Models and drawings

| File | Holds |
| --- | --- |
| [voussoir-cathedral.ifc](../ifc/voussoir-cathedral.ifc) | @@parts@@ parts: stone, oak, lead, glass and all building systems |
| [voussoir-bay.ifc](../ifc/voussoir-bay.ifc) | One bay in fourteen steps, with centering |
| [voussoir-chapel.ifc](../ifc/voussoir-chapel.ifc) | Two-bay parish chapel in eleven steps. Its first bay is the test bay |
| [voussoir-grounds.ifc](../ifc/voussoir-grounds.ifc) | Ground levels, lanes, parking, mains, pond, trees |
| [voussoir-temporary-works.ifc](../ifc/voussoir-temporary-works.ifc) | Cranes, scaffold, yard |
| [voussoir-plan-set.pdf](../drawings/voussoir-plan-set.pdf) | @@sheets@@ sheets |

The cathedral also comes in nine smaller files in `docs/ifc/parts`: foundations, choir, crossing, nave, west front, spire, glass and furnishing, support building, and building systems.

The files are IFC4. Arches, vault bays, flyers and trusses are assemblies that own their stones. Each part has a `Massing_Voussoir` property set with its group, phase and step.

Services are IFC distribution systems with @@joints@@ port connections, so software can trace a pipe from pump to head. Openings left for them are proxies named "Opening in".

Sheets are numbered G general, C site and schedule, A architecture, S structure, M heat and air, P water, F fire, E power and lightning. Sheets 601 to 603 are the support building, and 701 to 703 the parish chapel.
