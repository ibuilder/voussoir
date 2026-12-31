# Arches and vaults

## Why the arches are pointed

Three spans meet over every bay: 6 m along the wall, 12 m across the nave and 13.4 m corner to corner. Half circles over those spans peak at three different heights, so the vault cannot be level.

A pointed arch is two arcs whose centers slide apart. Any span can then reach the same height. One rule sets out every vault here:

> radius = (half span² + rise²) / span

The diagonal is a true half circle. Its radius, 6.7 m, becomes the rise for the other two.

## The stones

- The @@stones@@ arch and rib stones come from only @@shapes@@ shapes. The file stores each shape once and places it many times, which is what a mason's wooden template did. Of those stones, @@fitted@@ are then trimmed where they meet a neighbor.
- The first 40% of each vault is solid springer courses laid flat, so ribs need less timber under them.
- Vault webs are level courses that rest on the ribs.
- Joints are 8 mm of lime mortar and point at the center of the arc.

Sheets A-501 to A-504 show the setting out. The file `voussoir-bay.ifc` has one bay with its timber centering, in fourteen steps.

## How the stones meet

Two stones cannot fill the same space. Where shapes met, one kept its form and the other was cut back to it, the way a mason scribes a stone to its neighbor. Arch stones come first, then ribs, springers, piers, buttresses and walls. That trimmed @@trimmed@@ parts.

Ribs that rise from the same point now share one stone in each springer course. At the head of the apse, six ribs meet on a single carved boss.

The last check tested @@solids@@ solids. None overlap by more than a liter, and every one has a closed surface.
