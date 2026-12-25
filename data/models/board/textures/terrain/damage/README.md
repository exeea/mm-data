# Ground scar artwork

These materials are the 3D board's combat scars: Godot 4 Standard materials exported from the
procedural graphs in `tools/materials/terrain/damage/`.
The game loads them from `data/models/board/textures/terrain/damage/` when preparing a board.

| Material | Used for |
| --- | --- |
| `laser-gouge`, `laser-blast` | Smooth laser grooves and round fused impacts |
| `ppc-gouge`, `ppc-blast` | Fractured fused grooves and round impacts, selected by `F_PPC` |
| `ballistic-gouge`, `ballistic-blast` | Autocannon and other ballistic furrows and round impacts |
| `explosive-blast` | Missiles and artillery; damage controls size |
| `fire-burn` | Flamer scorch patches, without excavated relief |
| `plasma-splash` | Melted splashes, selected by `F_PLASMA` or `F_PLASMA_MFUK` |

## Editing

Change the graph in Material Maker and export it with `python tools/materials/export.py
terrain/damage/NAME/NAME.ptex`. Every graph has one `Mark` node. Its parameters set the shape,
such as pit depth, rim height, clods and soot, and `Seed` gives a new set of variants.

Each material holds four variants of its mark in 512-square maps. Round marks fill the four
quarters. Gouges run left to right in four rows, 4:1 each. The game picks a variant for every
hit, turns round marks and mirrors both kinds. A mark spans its whole quarter or row, and its
coverage must fade out before the edge.

| Map | Meaning |
| --- | --- |
| Albedo alpha | Coverage |
| Albedo gray | Brightness of the receiving ground: middle gray leaves it unchanged, darker values char it, lighter values are fresh debris. Grass shows its soil beneath the scar |
| Heightmap (optional) | Relief: middle gray is the undisturbed ground, darker is a pit, lighter a rim |
| ORM green (optional) | Roughness: 1 is loose earth, .3 fused glass |

The Material node's `depth_scale` sets the whole range of the heightmap. .5 spans half of a round
mark's radius, or a quarter of half a gouge's length. These are the proportions of a mark of
1.9 metres' radius. The game scales relief with the square root of the radius.
The renderer lights the relief. Do not paint light, shadow or highlights into the albedo.
Marks often display only 30 to 100 pixels wide, so broad forms matter more than fine grain.
Flamer burns have no glass or relief and use a fixed 90% opacity.

Damage, minimum size, impact placement, direction and grass clearing remain in the
renderer. Damage is clamped to one only for scar sizing. Base visible span is
`3 * sqrt(damage)` metres for gouge
length and burn width. Missile/artillery blasts and plasma splashes use the smooth
power curve `2.7 * damage^0.4634086426` metres: LRM is 2.7 metres across (10% smaller)
and Long Tom is 12 metres across (20% smaller), with all other damage values
following the same curve. A 10-damage plasma rifle leaves a 7.8-metre splash.
Perpendicular
laser/PPC/ballistic blast diameter is 40% of gouge length.
Flamer damage
changes size only, not opacity. Mipmap filtering is applied both when sampling the
source artwork and when displaying it at a distance. Runtime masks use eight-metre
tiles at 30 texels per metre, allocated only around impacts. Each 256-square image
has a 240-square interior and eight border pixels per edge. All tiles and their
directory share one GPU texture array and one sampler; larger boards do not reduce
scar resolution. These masks do not store terrain weathering or board decorations.

Lasers, PPCs and ballistics choose their round image when the incoming shot is
within 45 degrees of the receiving surface triangle's normal (including 45 degrees).
Shallower strikes keep the gouge. An AC/20 therefore leaves a 13.4-metre
gouge or a 5.4-metre blast. Both shapes preserve the weapon's material response.
Missed beams, projectiles, missiles, artillery, plasma and flames use their first
contact with the installed terrain or structure geometry. Curved flights check
32 bounded segments once at emission; straight projectiles check one. Contact
position, direction and arrival time are shared by the flight, impact and scar.
This is cosmetic and does not change the game's hit or damage result.

Cliffs and opaque structure walls use patches cut from the actual receiving mesh,
so scars follow deformed surfaces. Their sparse image tiles share the ground
mask's texture array, mipmaps and material channels. Further hits repaint existing
tiles instead of adding geometry per shot. Only newly damaged areas need patches;
terrain detail replacement rebuilds those patches while retaining the images.
Wall projection is limited to two queued impacts per frame. The shared GPU array
layer limit still bounds total history. Trees, foliage and transparent surfaces
are not wall scar receivers.

After editing, stage the data and reopen the board (or restart the client) to reload
the artwork. An absent or unreadable map logs a warning and disables that style;
it is not silently replaced with a different shape.