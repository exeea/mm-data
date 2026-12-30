# Authored buildings

An authored building is a GLB containing visible geometry and invisible structural volumes. The game assembles it,
slices it by hex and generates its interior floors. There are two supported forms.

## Fixed building

Model the complete exterior at its intended height. Add separate structural solids for wings, towers and terraces
at different heights. Do not use base/floor/roof module names for this form.

Start from [debug_authored.py](debug_authored.py): a small, hollow building covering two hexes, with two- and
four-level sections. [authored_shapes.py](authored_shapes.py) holds the plain solids (boxes, prisms, beams, bands) the scripts share.
[hpg_headquarters.py](hpg_headquarters.py) builds the HPG headquarters of the HPG Complex map sheets, about 1,110 units long over 72 hexes:
the halls, decks, towers and generators under the great dish, with the finishes and bodies of [hpg_kit.py](hpg_kit.py). Its outlines are
both the drawn walls and the volumes, so that each hex has its printed level less the lawn's three. The reflector is
[hpg_dish.py](hpg_dish.py): one body on an axis that leans 15 degrees, its quarter built once and turned four times, so it is round and
symmetric whatever the sheet's drawing shows. The same surface gives the bowl's panels and the `building_surface` sheet units walk on, which
has air beneath it and no volume. Its `building_deck` volumes hold the bowl, the mount and the pedestal; each boom is a `building_mast`, and
the feed goes with the boom that stands nearest to the middle of a hex. The script needs no scene file; it writes the near level and drops what nobody can see.
[civic_buildings.py](civic_buildings.py) builds the brutalist `civic-church` and `civic-arena`, with an open roof
above a closed playing court. The earlier designs remain separate catalog assets: `classic-church` and `neo-futurist-arena`,
whose near levels [restored_buildings.py](restored_buildings.py) writes, repainted and weathered, from their GLBs in git.
[civic_citadel.py](civic_citadel.py) builds a 14-level tower with a lower podium and annexes. Its glazed shoulder
bays are decorative exterior geometry; the closed helpers define the occupied floors.
[civic_habitat.py](civic_habitat.py) builds a residential block with a 12-level slab, 80m
service cores, three stepped wings and a low rear annex. Its approximately 3.4m facade storeys are visual detail;
generated gameplay floors remain 18 units high. Its walls use `concrete-panels` with per-vertex grime: an object's
optional `weather` colour attribute darkens its pigment at each vertex, so stains never repeat with the texture.
[civic_blocks.py](civic_blocks.py) builds `civic-habitat2`, `civic-commercial-center`, `civic-offices`, `civic-industrial-works` and
`civic-medical-center` from their sheets, with civic-habitat's helpers. Each is a closed box with its facade laid on it. Where a sheet's
views disagree its ISO view wins. A hex with paving but no volume, like a courtyard, holds no floors.
[utopia_buildings.py](utopia_buildings.py) builds the seven `utopia-*` buildings from their sheets in `references/`, in
`white-stone`. Walls with openings are cut flat and then wrapped on the wall (`wrapped_skin`), plants are cutout cards, and
every level comes from the same code at its own detail. Its sheet shows faces the game culls in magenta.
The game draws a floor at every level inside `building_volume` solids, so they stay behind the glass; a solid one unit
tall at a level's top gives a roof its hexes without adding a floor.
[frontier_buildings.py](frontier_buildings.py) builds the seven `frontier-*` buildings from their sheets in `references/` out of
the Frontier kit's own pieces ([theme_kits.py](theme_kits.py)): each module is a box whose outline is laid with the kit's bays and
corner facets (`lay` clips each piece at the mitres) under a jointed steel rim, its roof the kit's plating along the module; hip
roofs, lanterns, control rooms, masts, radiators, glass vaults, gables, the landing deck and the roofs' plant, pipes and hatches
are modelled here in the same finishes. It writes the near level only. A volume stops under its building's lowest visible roof, so
no runtime floor stands through a pitched roof or glass.
[imperial_buildings.py](imperial_buildings.py) builds the seven `imperial-*` buildings from their sheets in `references/` out of
the Imperial kit's bays ([imperial_kit.py](imperial_kit.py)), each laid at its own width (a bay builder takes its length, so nothing
is stretched) with a pier closing every corner. Its `hip` makes their roofs: seamed, flared at the eave, the eave run out and
turned up to a tip at each corner (but those named `level`, where another roof takes over), a bronze lip along the eave, dark
ribs up the hips, a bronze fin at each end of a ridge; it closes in a ridge or stops at a ring, for a deck of pavers with the
plant behind a pale louvred screen, a lantern of glass, or a second tier. Ranges as deep as each other that meet (the
Courtyard Habitat's U) take a roof each from the same eave line: they share their planes at the corners and part in valleys.
Every build prints the hexes its volumes cover (`HEX` lines: a hex counts from half).

[heritage_buildings.py](heritage_buildings.py) builds the seven `heritage-*` landmarks likewise, out of the Heritage kit's
bays ([heritage_kit.py](heritage_kit.py)): Government Hall, Transit Terminal, Administrative Offices, Commercial Center,
Medical Center, Cathedral and Church. Its own parts are steep slate roofs (`pitched`, `gabled`), tower spires, a hall's great arched window
(`great`: round or pointed, with doors at its foot), glass vaults on iron ribs, and clock faces; the kit's own roofs (its
mansard, parapet and battlement) run round the lower blocks as kit pieces (`kit_roof`). The lineup's other buildings
(habitats, office tower, industrial works) are the kit's variants. The Cathedral (`cathedral`; French Gothic after Bourges, no transept: double aisles, five portals, two towers; ten
hexes, three columns wide) and the Church (`church`: one tower before a nave with low aisles and an apse; two hexes in
a column) add gabled portals in stepped orders, blind arcades (`gallery`), a rose and lancets of stained glass
(`stained`: dark jewel tones by day, glowing at night), pier and flying buttresses, a lead fleche. They carry no figures, crosses or emblems: finials are plain spikes.

[kit_blocks.py](kit_blocks.py) holds what the looks' building files share: `block` and `run` lay a look's bays along walls
(the look names its pieces with `use`), `volume` and the hexes report, the plant screen, steps, paving and planters, and
the export of the three levels of detail.

[look_accessories.py](look_accessories.py) builds each look's accessories: small props in the look's own finishes (gates,
lanterns, benches, fountains, street lights...), written to `data/models/board/scenery/<look>/<name>.glb`, each level of
detail built for the size it is drawn at. (The frontier look's are built by
[fittings/build.py](../board-models/fittings/build.py).) They are decoration only: no volumes, no building hexes. The
editor lists them under the look's buildings (blueprint section `buildings/<look>-accessories`); a new one takes its id
from `tools/move_model.py --stamp`.

## Building with repeated floors

Create visible modules named `base0`, `floor0` and `roof0`, or names ending in `-base0`, `-floor0` and `-roof0`.
Additional numbered variants are supported; `level0` is an alias for `floor0`.

For N levels, the game chooses one base, N-1 floor modules and one roof. Base and floor modules each represent
18 units of height. All modules share the same XY origin; the game aligns each module's lowest visible point to
its storey's elevation. Keep decorative parts within that alignment convention.

Associate each helper with its module by parenting it beneath that module or naming it, for example,
`building_volume-west-floor0`. Supply closed structural volumes for the base and every floor variant.
The base/floor/roof set enables assembly automatically.

Use the shared `role` field and `export_model()` in [authored_examples.py](authored_examples.py) to assign modules.

## Requirements for both

- **Scale:** Blender Z-up, one Blender unit per model unit. A hex is **83.125 units across corners and 72 across
  flats**; columns advance 62.34375, rows 72, with alternating columns offset by 36. One building level is **18**.
  Ground-relative Z=0 is the building's base; do not bake the map's terrain elevation into the model.
- **Structural helpers:** export a `building_volumes` group containing closed, outward-facing solids. Individual
  helper names begin with `building_volume`. Overlapping solids are unioned; leave courtyards and openings empty.
  Use horizontal, level-aligned structural tops. Helpers must be included in the GLB even though they never render.
- **Walkable surfaces:** a big dish or landing plate with only air beneath it gets no volume, which would fill that air
  with floors. Put helpers whose names begin with `building_surface` into `building_volumes`: open sheets, faces up,
  that follow the visible top. They may slope and curve. A hex has the surface
  when at least half of it is covered; its height is the area mean of the sheet over the hex, rounded to the nearest level,
  so keep neighbouring hexes within two levels for Meks (one for vehicles) where they should walk from one to the next. Each
  helper counts by itself, so make one surface one mesh; where two cover a hex, the higher one counts, and one at or below
  the building's roof is ignored.
  Units stand on the drawn surface at the hex's centre. [debug_surface.py](debug_surface.py) is a small example.
- **What goes with a surface:** a surface and the building under it fall apart from each other, hex by hex, so the game must
  know which triangles belong to which. Two more kinds of helper in `building_volumes` say it, for a model with a
  `building_surface` only. Both are closed, convex and outward-facing, never drawn, and no building: they add no level, floor
  or footprint. A triangle goes whole to the helper round its middle, masts before decks, else to the building.
  - `building_deck...`: what the surface's hexes share, such as the bowl with its underside, a mount or a pedestal. Each hex
    draws and loses the part nearest to its middle. Use several convex helpers for a hollow or bent body.
  - `building_mast...`: something that stands on the surface and leans over other hexes, such as a boom. It falls whole with
    the surface's hex nearest to its foot; the foot is the node's origin (`translation`). Where two masts overlap, the first in
    the group has the triangle.
  Without these helpers the whole model belongs to the building: the surface can still be walked on and fall in the rules, but
  nothing of the model comes down with it, and all of it goes with the building's hexes. A helper decides for every level of
  detail, so check them all: nothing of the surface may stay with the building, nothing of the roof below may go. A mast's
  neighbours are not cut when it falls: what rested on it alone stays in the air unless it is in the same helper.
- **Exterior:** use hollow walls and omit baked interior floors. Put antennas, dishes and rooftop equipment only
  in the visible geometry unless they form usable building space. Do not model tabletop hex markings.
  Grass clearance follows the visible mesh near the ground, so include real foundations and low overhangs.
- **Gameplay footprint:** at least half a hex must be structurally covered. The roof covering the largest area in
  that hex determines its height; ties choose the taller roof. Interior policy controls access and generated floors.
  Placement supports X/Y/Z rotation. X/Y tilt forces no interior floors; upward structural faces supply per-hex
  roofs in 18-unit height bands. Buried portions do not contribute coverage. Full turns count as upright.
- **Materials:** reuse [existing finishes](../../data/models/board/textures/structures/common). New textures must be
  **512x512 or smaller**. Use Blender MCP for modeling and Material Maker MCP for procedural material work;
  existing material graphs are in [tools/materials](../materials).
- **Brightness:** concrete walls average about 0.30 linear albedo in the exported GLB, texture times pigment and grime,
  in the range of real weathered concrete. The shared concrete finishes are bright enough for that with pigments at 1 or
  below. `CONCRETE_WEATHER` in [authored_examples.py](authored_examples.py) sets how rundown each building is:
  [weathering.py](weathering.py) cuts concrete along a grid of planes on export and darkens the vertices. Fully metallic
  finishes read near black under the board's light, so keep them off large faces.
- **Tint:** mark only intended walls and panels. The example exporter reads `obj['building_paint'] = True` and writes
  material extras `mmBuildingPaint: true`. Windows, machinery and other fixed finishes use separate, unmarked
  materials. For a mixed atlas, its `.tres` sets `metadata/mmPaintMask = true`, with albedo alpha storing paint
  coverage, not opacity. An image embedded in the GLB uses material extras `mmPaintMask: true` instead.
- **Lights:** set `obj['building_emission'] = (r, g, b)` on separate lamp/display surfaces, using display-space RGB
  values in 0..1. Keep them outside tint regions. Shared window emission maps are exported with their material.
  For windows that illuminate after dusk, use `emissive(obj, colour, night=True)` or also set
  `obj['building_night_emission'] = True`. The exporter writes `mmEmission: "night"`; the game fades that
  emission with daylight while preserving the unlit glass colour. Ordinary lights remain independent.
  Shared window materials can instead set `metadata/mmEmission = "night"` in their `.tres`; this also works
  on generated modular kits and mixed atlases whose emission image contains only the windows. A GLB material's
  `mmEmission` (`always`, `night` or `off`) overrides that, and its emissive factor replaces the shared glow's colour
  (linear RGB: warm, cold or anything), tinting its emission map or glowing evenly without one. A night light's colour is
  a uniform, so this needs no new program and no light per pixel: use it freely for lights in numbers.
  The material exporter preserves this metadata.
  For a permanently dark surface, use `emission_off(obj)` (or `obj['building_emission_off'] = True`).
  This exports material extras `mmEmission: "off"` without duplicating textures or erasing the original glow.
  In the GLB editor, **Materials → Emission** changes the same override for the selected surface. Inherit removes it
  and restores the material's normal day/night behaviour.
  To illuminate nearby surfaces, fixed buildings may also export root extras `mmNightLights`: a list of
  `{position: [x,y,z], color: [r,g,b], power: number, size: number}`. Positions use **glTF Y-up** model units;
  colours are linear RGB. These finite point lights fade with daylight and reach zero at twice `size`.
  Use a few emitters at real fixtures; they illuminate terrain and models but do not cast obstacle shadows.
  [civic_night_lighting.py](civic_night_lighting.py) supplies the arenas' fixtures and metadata. Lights follow
  scaling, clipping and hex ownership, and wait for the final installed position during dragging.
- **LOD:** optional roots are `<name>-lod0`, `<name>-lod1`, etc., with identity transforms; an ungrouped model also works.
  Keep module names, placement, material finishes and tint regions consistent between LODs. Export helpers once,
  outside the visible LOD roots. Stay within 65,535 visible vertices per LOD, including duplicated double-sided faces.
  The game cuts these buildings into hexes and picks their level by the width of a hex on screen (`BoardIndustrial.level`):
  LOD1 under 100 pixels a hex, LOD2 under 24, so a building of three hexes still covers some 300 and 70 pixels when it changes.
  A model placed as scenery instead takes its level from its larger side, counting at most five hexes of it (`TreeLod.prop`).
  Shadows are cast by the near level, so a far shape need not enclose it.
  [authored_far.py](authored_far.py) makes both distant levels of the buildings it lists out of the near level in the GLB: run it
  after the building's own script. [far_simplify.py](far_simplify.py) does the work. It compares pictures of the near level
  from all round, at the size each level first shows at, with those of ever coarser versions of every connected piece, and spends
  the triangles where they show. Small windows become fewer larger ones with the same materials and lit area, and what goes
  leaves its colour on what stays. It writes no textures and renders no image to disk.
  For a lattice whose members are far thinner than a pixel it takes solid bays (`closed_mast`). Pieces the pictures undervalue, dark on
  a dark floor or shallow on a roof, go by their shape alone within the boxes of `MACHINES`; finishes in `PLAIN` keep their own colour.
  Two faces in one plane flicker on the board: `python tools/face_overlaps.py --fix <name>` parts them. Run it before
  authored_far.py, whose simplification they disturb; the far levels that writes are parted already.
  For other models `export_model(level=1 or 2)` derives both through [building_lod.py](building_lod.py): each connected piece
  merges with itself on a grid, thin pieces go and leave their colour on what they sat on, sheets keep both faces, windows and
  lamps stay. Overlapping plates and lattices shred that way.
- **Floors:** a volume more than one level tall gets the game's own tan floor at each level, 18 units apart. Keep visible
  decks above a floor that falls inside their volume, or the floor lies over the deck and buries what stands on it.

## Export and register

Use `export_model()` in [authored_examples.py](authored_examples.py) and `write_glb()` in
[glb_geometry.py](../glb_geometry.py) as the export reference. They preserve the helper groups, material metadata,
UVs and colour-space conversion. Export the visible LODs through `levels` and helpers through
`groups={'building_volumes': helpers}`: the volumes, the walkable sheets and what goes with them, told apart by name.

Save the GLB under `data/models/buildings/<folder>/<name>.glb`; its asset ID is `buildings/<folder>/<name>`.
Keep editable Blender sources under `tools/buildings/authored/`.
Add a stable ID in [uids.json](../../data/models/board/uids.json) and an entry in
[blueprint.json](../../data/board-editor/blueprint.json) with `kind: "prop"` and `section: "buildings/authored"`
to expose it under **Specials**. Follow the existing authored entries.

Check the exported model in the editor: hex alignment, generated floors at each height, every LOD, selective tint,
rotation and scaling. Also check partial placement beyond the map edge: at least 10% of the structural footprint
must remain inside; the game clips and seals the exterior at the boundary.
