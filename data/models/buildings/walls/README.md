# Layered walls

18 GLBs across six wall families, used by the 3D board and editor.
Selection uses **pristine map CF** (`BLDG_CF`); combat damage does not change the family.
Editor CF changes select a new family when crossing a bracket. Explicit model overrides retain their appearance.

## Families

| Folder | Pristine CF | Design |
|---|---:|---|
| `civilian/` | 1–10 | Narrow scaffold frame, wire fencing, barbed wire and diamond-plate deck. |
| `light/` | 11–15 | Corrugated steel, light framing and cross braces. |
| `medium/` | 16–40 | Paneled concrete sides, flat concrete roofs, recessed buttresses and a central roof strip. |
| `heavy/` | 41–90 | Concrete between ribs of darker concrete, with two roof vent strips. |
| `hardened/` | 91–150 | Charcoal gunmetal body, alternating armor panels and deep pillars, with three roof strips. |
| `castle_brian/` | 151+ | Gunmetal between massive buttresses of dark concrete, broad pillar crowns and reinforced roof panels. |

Each folder contains:

- `straight.glb` — a repeating straight section, north to south.
- `pier.glb` — a hexagonal junction with a north arm.
- `terminal.glb` — a hexagonal endpoint whose exit and arm face north.

The arms are connected-kit pieces (`../README.md`): each module has a `-link-n` node running from the junction
to the north edge midpoint, and the runtime turns it onto every connected exit. A lone wall's terminal faces south.

All families have matching opposing faces and walkable roofs. Piers and terminals have no turret.
The five military families include red emissive fixtures.

## Layers, LODs and materials

Each GLB contains `<filename>-lod0`, `-lod1` and `-lod2` roots, each with mesh children
ending in `-base0`, `-floor0` and `-roof0` (and their `-link-n` arms). LOD0 is modelled; LOD1 draws below 80 pixels a hex and
LOD2 below 24. All groups occupy the same position; display one at a time.

After exporting a near level from Blender (`tools/buildings/walls/<family>.blend`), run

    python tools/buildings/far_modules.py walls/<family>/pier walls/<family>/straight walls/<family>/terminal

It sets faces of two looks in one plane apart (an arm's deck over its junction's), gives the heavy, hardened and Castle Brian
walls' parts their finish and tone (`TONES`), tones glaring decks down and makes the
levels below: both for the military families, LOD2 for the civilian one, whose scaffold's LOD1 is modelled.

Base and floor layers are **18 units high**. A height-N wall uses one base, N−1 repeating
floors and a roof at N×18. Roof rails, parapets and lights extend above that height.
Files store a height-2 assembly: base at 0, floor at 18 and roof at 36 along glTF's Y-up axis.
The runtime grounds each module on its lowest point, its arm included, preserving its texture scale.

The GLBs embed no textures. Each textured material's base colour is the albedo of a shared board material
(`data/models/board/textures/structures/common`), whose `.tres` gives its finish, normal, occlusion and depth;
all levels share it. The steel is near white and takes each family's colour from vertex colours (`COLOR_0`):
`satin-steel` (trim, frames, armor, sheet panels), `matte-steel` (recesses and vents), `painted-steel` (the light
walls' frames, the civilian scaffold, the hardened and Castle Brian walls' armor, whose panels bare steel lost in the shade) and `grille`. `cast-concrete` and `concrete-panels` keep their own colour.
The light walls' `corrugated` is bare steel, tinted the same way; painted containers use the separate
`corrugated-painted` finish. The red lamps and the medium walls' bronze channel
edge have no texture: their colour is vertex colours (a kit's `baseColorFactor` would tint the whole kit), their
finish glTF factors, and the lamps glow with their red emissive factor.

Decks are `worn-diamond-plate` (the medium walls' roofs are concrete), its vertex colours their family's tone:
civilian and light pale grey (untinted steel mirrors the sky white), heavy mid grey, hardened and Castle Brian darker, tinted to their paint. A deck holds 8 plate repeats along a
72-unit section, so sections join without a seam.
Civilian `chain-link` and `barbed-wire` use alpha masking at a 0.5 cutoff; other surfaces
are opaque. No required glTF extensions are needed.

## Dimensions and repetition

- Straight sections are 72 units long. Arms run from the junction, 25 units from the centre (civilian 17.5),
  to the edge midpoint 36 units out.
- Military decks are 30 units wide; civilian decks are 21 units wide (70%).
- Military junctions measure 52 units across flats; civilian junctions measure 36.4.
  Civilian arms therefore start nearer the centre.
- Civilian posts repeat every 18 units; joining half-posts form a full post.
  Straight-section width including foot pads is 22.5 units.
- Castle Brian straight sections have 14.4-unit-wide pillars at ±18 along their length.
  Repeating sections maintains a 36-unit pillar pitch across joins. Each arm has one centered buttress.
- Floor top and bottom profiles match for vertical repetition. Straight-section end profiles
  join without transverse roof caps.

## Geometry budgets

Triangle counts per height-2 file (base + one floor + roof, arms included), **LOD0 / LOD1 / LOD2**:

| Family | Pier | Straight | Terminal |
|---|---:|---:|---:|
| Civilian | 3,920 / 1,736 / 168 | 2,796 / 852 / 38 | 3,940 / 1,756 / 172 |
| Light | 3,608 / 1,135 / 317 | 2,180 / 616 / 156 | 3,656 / 1,100 / 317 |
| Medium | 2,768 / 725 / 389 | 1,476 / 393 / 269 | 2,744 / 725 / 389 |
| Heavy | 2,656 / 827 / 314 | 1,624 / 410 / 156 | 2,704 / 827 / 314 |
| Hardened | 4,284 / 1,566 / 807 | 2,556 / 819 / 448 | 4,332 / 1,566 / 807 |
| Castle Brian | 3,852 / 1,027 / 609 | 2,152 / 506 / 268 | 3,864 / 1,029 / 611 |

A drawn pier or terminal is its core plus one arm per exit.
