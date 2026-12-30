# Building kits

An asset `buildings/<family>/<name>` names its file here. A building without a look draws the standard kit of its
class and weight (`TilesetScenery.genericBuilding`), a fuel tank `fuel_tanks/fuel_tank_<weight>`
(`TilesetScenery.genericFuelTank`).

| Folder | Holds | Built by (`tools/buildings/`) |
| --- | --- | --- |
| `standard/` | `<class>-<weight>.json` and `<class>-<weight>-pieces.glb`: classes `building` and `hangar` (a fortress-class building draws its weight's `building` kit: the class is a rule, not a look); weights `civilian`, `light`, `medium`, `heavy`, `hard`, `castle-brian`. `gun-emplacement-<weight>.glb`: modelled kits, one hex and one level, their deck the roof's lowest surface, in the materials and tints of the wall of their weight; their core walls take the building colour and are closed from inside | see [Kits](#kits); the gun emplacements are modelled in Blender |
| `civic/`, `utopia/`, `frontier/`, `imperial/`, `heritage/`, `lunar_habitat/` | a look's kit, `<look>.json` and `<look>-pieces.glb` | see [Kits](#kits) |
| `fuel_tanks/` | `fuel_tank_<weight>.glb`, modelled connected kits, three levels of detail | `fuel_tanks.py [weight ...]` |
| `mobile/` | `mobile-structure.json` and its pieces GLB: the body of every mobile structure, whatever its type and class (`BoardFeatures#mobile`). Each hex is a module: joints, seams and chamfered corners. What it moves on is a board object under each hex, turned to its facing: `board/scenery/military/mobile-tracks` (tracked, its two undercarriage levels) and `mobile-jets` (VTOL in flight, one level). A vessel has none | `mobile_structures.py`; the board objects `../vehicle-assets/build.py model mobile-tracks mobile-jets` |
| `walls/` | wall kits by weight | `walls/README.md` |
| `authored/`, `debug/` | fixed models with `building_volumes` helpers; `debug/debug-authored.glb` is a two-hex demo (a two-level wing and a four-level tower), `debug/debug-surface.glb` one with a walkable surface | `README-authored.md`, `debug_authored.py`, `debug_surface.py` |
| `fittings/` | `aviation-light.glb` | `aviation_light.py` |
| `multihex/` | `lunar-equipment.glb` | `lunar_equipment.py` |

There are two kinds of kit: **modelled** (every module a mesh in one GLB) and **generated** (a JSON spec that lays
pieces of a pieces GLB along the footprint's walls). Both are connected kits.

## Modelled kits

- One building a file: a group `<name>-lod0` and, normally, `<name>-lod1` (a `-lod2` is used when present). A kit
  under 200 triangles needs only `lod0`.
- Each group holds mesh nodes ending in `-base#`, `-floor#` and `-roof#`, at least one of each, numbered from 0 (gaps
  allowed), the same roles in every level of detail. Optional `-top#` modules are the storey under the roof.
- A building N levels tall draws one base, N-1 floors and one roof, each chosen by placement; with `top` modules, one
  replaces the highest floor of a building two or more levels tall. Changing the height keeps the storeys below.
- Base and floor modules are exactly 18 units high, Z up. All modules and levels of detail share one XY origin; a
  module's saved Z is ignored: it stands on its lowest point.
- Enterable buildings have hollow walls. Interior floors are generated from the roof's outline cut by the closed
  mid-storey walls, so keep notches and courtyards in those surfaces.
- Names are checked on load: Blender's `.001` suffixes and unknown tags are errors.

## Connections

Buildings and fuel tanks connect across the hexsides their exits name; a lower neighbour ends the connection at its
top. A kit that changes shape with its connections tags its nodes after the module:
`<name>-lod0-<module>[-<tag>[-<tag>]]`, each tag `link-<dir>` or `end-<dir>`, `dir` one of `n`, `ne`, `se`, `s`, `sw`,
`nw` (for example `pier-lod0-floor0-link-n`).

- A node without tags always draws. `link-<dir>` draws where the hex connects that way, `end-<dir>` where it does
  not; both tags of a two-tag node must hold.
- A node tagged for all six directions is a whole-hex piece: it stands alone, in place of its module's other pieces,
  for exactly those connections.
- A piece stacks through the levels where its tags hold: a base on the ground (a floor where it starts higher), then
  its own roof where it stops.
- A symmetric kit tags `n` only (one-tag pieces) or `n` and `ne` (corner pieces, in all four link/end states); the
  runtime turns them in 60-degree steps. Any other kit tags all six directions for every piece.
- Every variant of a module type and every level of detail has the same tagged pieces. A type may have none.
- The hex is 72 across its flats and 83.125 across its corners (Blender: X east, Y north, Z up, one unit a board
  unit). A one-tag `link` piece ends on its edge line, within one unit.

An isolated building can pivot about Z in the editor; any connection disables that. A core-only authored GLB switches
to the standard kit of its class and weight when connected.

## Footprints

A building kit has two footprints, chosen per connected building (editor: Footprint; hex appearance `footprint`):

- **Angled** (default): a linked hexside opens from corner to corner; an unlinked one closes with two walls meeting two
  thirds of the way to its midpoint. A lone hex and a hex with one link are whole-hex pieces.
- **Square** (generated kits only): a hex's core, the rectangle between its north and south hexsides as wide as a
  hexside, always stands; the cell beside each slanted hexside fills where the hex connects that way.

An isolated generated kit is a compact square (Square) or an inset hex (Angled), its details inside the hex; the
editor's padding shrinks it further.

## Generated kits

One JSON spec per pieces GLB (`GeneratedKit`). A field the style does not know is an error on load. Heritage, shortened:

```json
{
  "style": "bays",
  "pieces": "heritage-pieces.glb",
  "shared": {"bay": 12.0, "sidewalk": {"width": 4.0}},
  "roofs": {
    "mansard": {"material": "structures/heritage/slate", "runs": [{"bays": ["mansard"], "far": {"bays": ["mansard-far"]}}]},
    "parapet": {"material": "structures/heritage/slate", "runs": [{"bays": ["parapet"]}]},
    "vault": {"material": "structures/heritage/copper", "vault": {"shape": "bow", "rise": 9.0}, "runs": [{"bays": ["cornice"]}]}
  },
  "variants": [
    {"name": "habitat", "roof": "mansard", "base": [{"bays": ["shop"], "entrance": "porch"}], "floor": [{"bays": ["sash"]}]},
    {"name": "hangar", "class": "hangar", "roof": "parapet", "vaulted": "vault", "base": [{"bays": ["hall"]}], "floor": [{"bays": ["hall"]}]}
  ]
}
```

| Field | Meaning |
| --- | --- |
| `style` | `bays` (`BayKit`) |
| `pieces` | the pieces GLB beside the file |
| `variants` | the kit's named looks, the first the default. Editor: Variant; stored as the appearance's `kitVariant`; an unknown name draws the first |
| `shared` | written like a variant and lying under every variant: objects merge key by key, other values replace. A role's object (`base`, `floor`, `top`) lies under each of that role's runs |
| `roofs` | the kit's roofs by name |
| variant `roof`, `vaulted` | the roof it draws, and its other one for a hangar-class building (see [Vaults](#vaults)) |
| variant `class` | `hangar` or `gun-emplacement`: the variant a building of that class draws where its author chose none. Standard kits need none |

Colours are `tint`s written `#rrggbb` (sRGB). A surface is a board `material` with its `repeat` (units a repeat),
textured from the board position, so floors run on across pieces without a seam. A flat roof's texture follows the
building as a real roof's courses do: each wing along its run, turning in valleys and hips at bends, and on the board's
axes only at corners inside a wider building.

### `bays` variants

| Field | Meaning |
| --- | --- |
| `base`, `floor`, `top` | the storeys by role, each a list of runs the game picks among by placement: the ground storey, those above, and the storey under the roof of a building two or more levels tall |
| `lone`, `bandEnd` | the Angled lone hex's outline (counter-clockwise from its front) and the end of a one-link band |
| `floors` | the interior slab: `material`, `repeat`, `inset` off the walls, `heights` per level of detail |
| `sidewalk` | `width`, `kerb` along the ground storey |
| `varyBays` | lay a bay fewer or more by the wall's place where both stretch between 0.7 and 1.5 |
| `cornerRadius`, `cornerSegments` | round convex corners into facets, each laid with the run's `round` stretch |
| `wallInsets` | per level of detail, where facade skins sit behind the wall line (default 0) |
| `largeDoor` | see [Large doors](#large-doors) |
| `hull` | its far level is a closed outer hull ([Far levels](#far-levels)): past the near level no roof body is laid |

A roof has the slab fields of `floors`, its own `runs`, and optionally `underlay` (a surface just under a glass roof),
`fittings` or a `plan`, `aviationLights` and `vault`; `way`, a direction on the board that a flat roof's plates follow whatever a hex's links; and `trench`
(`towards`, `from`, `depth`): each hex's part more than `from` units off its middle that way lies `depth` lower.

| Run field | Meaning |
| --- | --- |
| `bays`, `bay` | the pieces laid (several: chosen by the wall's place) and a bay's length; whole bays, the nearest count, stretched to fit each side of the outline |
| `margin`, `ends` | room kept at each end of a wall, and the stretch (`piece`, `length`) that fills it. A wall too short for a bay is laid with `ends` alone |
| `under` | one stretch along the whole wall |
| `planar` | materials textured along the wall's line (units a repeat) |
| `entrance` | the ground storey's piece in a hub face's first bay and beside the middle of a whole hex's front |
| `solid` | a windowless piece of the same width for bays blocked by a slope, windowless in all its storeys: the bank covers the whole level. Without one the kit generates a plain wall panel. |
| `round`, `shallow` | the stretch at a rounded corner, and the one used where the walls turn less than 75 degrees |
| `joints` | for a kit of modules, one per hex's storey: `start` and `end` pieces (`length`) where a wall ends its module |
| `seam` | a roof run's stretch along each joint |
| `far` | the whole run the second level of detail lays; without one, every level lays the same |

Walls are split where they cross a corner piece's cut, each end a cut, joint, mitred corner, round or open end; bands
along a wall (sidewalk, skirt, parapet, eave) are mitred where it turns. A roof closes above lower neighbours
(`-closed-N`); where its edge meets the next hex at an inside corner it is mitred, meets in a valley (`-valley`) or
runs into the taller wall (`-wall`). A storey carries a sill (`-sill`) over a hex corner it turns only where it
closes links.

Roof `fittings` are a list of layouts, one drawn per hex by its place: each names pieces and where they stand
(`{"chimney": [[x, y], [x, y, turn in degrees]]}`; `{}` a bare roof), about the hex's middle with y along the building;
the game turns the layout the way the building runs. `{"square": [...], "angled": [...]}` where the footprints differ. A kit without fittings or a vault has its Angled corner pieces built once and turned.
The civilian and light buildings' and the hangars' layouts are clusters (`roof_fittings.py`): one plant yard, a garden court or bare roof with its
drains, sections of other tones and walks, so that the hexes of a wide roof differ. A layout is a model of its own beside the
roof's pieces, and a second one drawn in for a compact building by itself.

In place of `fittings`, a roof's `plan` equips a whole building at once, along its longest wall, and where it bends each
arm of eight hexes or more along its own: a strip on the arm's longest straight run of hexes, its main feature, parted
by courts; the other rows of hexes in patches, two rows wide and as long as the strip's parts, each a field of one kind,
its equipment between its two rows, or, one in three, the bare deck. `courts` is how many joints apart the lines stand
that part strip and fields (0 none), `walls` how many hexes the pieces along the walls keep between them (0 none). Every
piece lies on its own hex: a hex that falls takes its own and changes nothing beside it. `layouts` are the pieces by
name, each laid out as one of the fittings:

- `strip-N-<end>-<end>`, `field-N-<end>-<wide|wall>-<end>-<wide|wall>`: the half of a hex to its north edge, first how
  it ends on the right, then on the left. `on` goes on in the next hex, `cut` stops before a line between two courts or
  fields, `edge` at the edge of a linked hex or a wing's front, `notch` beside a linked side, `slant` between two
  unlinked ones. `wide` carries the equipment, toward its patch's other row, `wall` is narrow and flat.
- `court-N` and `joint-N` before the line at a strip's and a field's end (each hex has its own), `bay-N` in the hex's
  east corner between a patch's two rows, `wall-N` along a wall in the east, `alone-N` on a building of one hex.

`N` numbers the kinds: each arm has one strip; everything else is picked by its place. Hexes with objects placed by hand
carry nothing of a plan; a strip or field ends before them and at the next arm. A roof with a plan names three `runs`,
one for each way a building can lie (north, northeast, southeast): the game lays each hex's deck along its arm.
`roof_fields.py` makes the fields and strips.

### Vaults

A roof's `vault` spans its hall in place of the flat slab: a hexside wide, rising `rise` (at most 9, half a level) in
the `shape` of a `gable`, `bow`, `arch` or `plates`, in `segments` facets a side per level of detail.

- A Square hex's vault runs north to south along its column; columns side by side meet in level valleys. An Angled
  hex's runs out along each link: two links meet in a valley, unlinked sides are hipped. Three mutually linked hexes
  of one height keep the crown's height at their shared corner (`-crown`). A lone hex's runs north to south.
- Walls under it are filled up to it in the `gable` surface (`material`, which may carry `#paint`, `repeat`, `tint`),
  with a `verge` high band of the `trim` surface; ribs of the trim cross it every `ribPitch` (`ribWidth`,
  `ribHeight`, 0: none). The four standard hangars' ribs and verge are pale and their gutter takes the roof's colour: dark ones read as rows
  of dark pixels along the roof at a far zoom.
- The heavier standard hangars differ in outline from above: a heavy one is folded of flat plates between broad ribs on
  buttress heads, a hardened one an arch behind a notched parapet, a Castle Brian's has armoured blocks along its eaves.
  All of it stands above the gutter, clear of large doors and wall mounts.
- A variant's `vaulted` roof is drawn for a hangar-class building unless its author chooses the flat one
  (`building.appearance.roof`: `vaulted` or `flat`; editor: Roof). Other classes keep the variant's `roof`.

### Pieces GLB

- Each level of detail is a root `<name>-pieces-lod<n>` holding nodes `<piece>-lod<n>`. A node's position only lays
  the pieces out; its rotation and scale apply.
- A piece's x runs along its wall, left to right seen from outside; its facade faces -y, the wall line at y 0; z up
  from its storey's floor. Board units.
- Materials are named as board materials with their finish (`#paint`, `#emission-...`, `#night`, `#emission-off`);
  each finish draws as its own material. Vertex colours are linear shades.
- A cutout (alpha mode MASK) stays alpha tested. Glass on a blending board material is BLEND: drawn blended, casting
  no sun shadow.

### Far levels

A kit draws three levels of detail: the near one, one while a hex is under 100 pixels wide and one under 24. The two far
ones are made from the near one with its own materials, tints and lights, without any image of their own. Run
`python tools/buildings/far_levels.py building-hard` after rebuilding that kit in Blender, or give a folder and a name as
in `civic/civic`; `--out <folder>` writes copies for inspection.

- `lod1` is the near mesh without what no view shows and what is thinner than half a pixel, its corners joined while no
  surface moves half a pixel and no shade changes visibly. Lamps and panels lit at night stay.
- `lod2` is one flat face a wall bay, with its windows, bands and doors as at most seven areas on it, and the roofs' edges
  and fittings reduced further.
- Both hide the roof slab's body (`hull`), so walls and roof edges must close the building by themselves.
- Faces of two looks in one plane flicker: the script sets them apart at all three levels (`tools/face_overlaps.py`).
  It sees each piece alone: a flat roof's `inset` of at least .15 keeps its slab's body out of the plane of the walls under it.

The light building's walls at `lod2` are hand-made flat pictures, and its battlements' at `lod1` are fitted to the distant
hull. A `lod1` wall must stand where the near one does: the shadow map can draw it while the near one shows, and a flat
one 2.4 units before it put whole buildings in shadow at night as the levels changed. The
fittings on its roofs come from `art/building_light_roof.glb` (`standard_buildings.py light`).

Walls, gun emplacements and turrets' parts are modelled in Blender: `far_modules.py` makes their missing levels the same
way, module by module. The civilian walls' and the turrets' middle levels are modelled too, and stay. It also gives the
heavier gun emplacements the corners of their class (`CORNERS`: round bastions, a star fort's arrowheads, towers with
merlons) in place of the square ones Blender holds, inside the same box.

## Kits

A kit's variants and roofs are those its JSON lists.

| Kit | Style | Built by |
| --- | --- | --- |
| `standard/building-light` | bays | hand-made art in `art/building_light_00.glb` and the battlements variant from `art/fortress_light_a_52.glb`. The fittings on both roofs: `standard_buildings.py light`, then `far_levels.py building-light` |
| the other `standard/building-<weight>` | bays | `standard_buildings.py`, which models every piece and says what tells the weights apart; their far levels `far_levels.py` |
| `standard/hangar-light`, `-medium`, `-heavy`, `-hard` | bays | `hangar_kits.py`, from `art/hangar_<weight>_a-proposal.glb`; their far levels `far_levels.py` |
| `standard/hangar-civilian`, `-castle-brian` | bays | `hangar_civilian_castle_brian.py`, its pieces modelled from Blender option prototypes; their far levels `far_levels.py` |
| `civic/civic`, `utopia/utopia`, `frontier/frontier` | bays | `theme_kits.py`; their far levels `far_levels.py` |
| `imperial/imperial` | bays | `imperial_kit.py`; its far levels `far_levels.py` |
| `heritage/heritage` | bays | `heritage_kit.py`; its far levels `far_levels.py` |
| `lunar_habitat/lunar_habitat` | bays | `lunar_habitat/kit.py`; its roof machinery, gates and doors `lunar_habitat/objects.py` |
| `mobile/mobile-structure` | bays | `mobile_structures.py`; its far levels `far_levels.py mobile/mobile-structure` |

Every surface is a board material (Material Maker projects in `tools/materials/structures/`).

## Tint and lights

- A building's tint is colour slot 0 of its appearance; it multiplies only materials marked `mmBuildingPaint`. A mixed
  atlas's `.tres` sets `metadata/mmPaintMask` to protect its unpainted regions. Connected hexes share the tint.
- Untinted walls and roofs are neutral, the hardened building's sandy. From light to Castle Brian they darken with the weight; civilian ones are patched together
  from render, brick and boards.
- `.board2` stores rotation, tint, footprint and kit variant under `components.building.appearance`.
- A window `.tres` carries `metadata/mmEmission = "night"`; a model's material overrides it with `mmEmission`
  (`always`, `night`, `off`, `blink`). Mixed wall and window atlases emit only through their window mask.
- `"aviationLights": true` (a roof's) stands `fittings/aviation-light.glb` on every outer corner
  of a roof 7 levels high or more (`ConnectedKit.LIT_LEVELS`), each roof twin's lights a node of their own
  (`<twin>-aol`).
- A unit on a generated kit's roof stands on the roof's own surface (parts keyed `<material>#deck`), up to half a
  level over the roof's game height; parapets, fittings and lights never raise it.

## Large doors

A building hex may have a large door on any hexside its building does not continue across
(`building.appearance.doors`: a height in levels by direction, `{"n": 3, "se": 2}`; `doorLinks`: each linked door's
group, `{"n": 1, "ne": 1}`). Only generated kits draw them (`KitDoors`); rules and the 2D views ignore them. A
hangar-class building has no interior floors by default.

- A door stands in the longest straight stretch of wall within its sixth of the hex, with up to 12.5 of wall beside
  it. Linked doors side by side along a straight wall are one wide door with jambs only at its ends.
- The hex's pieces are cut open from the ground to the door's top level less the `lintel`, through the wall's `depth`
  and 9 out of the wall line.
- A variant's `largeDoor` is its look, every value optional: `leaf` and `frame` surfaces (`material`, `repeat`,
  `tint`, `paint`, `glow`); the frame's `jamb`, `header`, `out` and `depth`; the leaf's `recess`, `panel` height and
  `section` width (joints in the `seam` surface); `lintel`; `margin`; a `stripe` of `stripeHeight`; `windows` (`glass`,
  `width`, `height`, `sill`, `pitch`); a `threshold` reaching `apron` out; and `pieces` standing in for the generated
  frame: `jamb`, `header` (in stretches of `headerLength`) and `crown`.

## Multi-hex buildings and lunar equipment

- `buildings/multihex/dome` and `biodome` are generated over a whole building (`BoardMultiHexBuilding`), with no model
  per hex. Their surfaces are the board materials in `structures/lunar/`.
- `multihex/lunar-equipment.glb` holds their support pieces, one node per piece and level (`<piece>-lod0`,
  `<piece>-lod1`, `<piece>-lod2`), each on its origin with its front to +Y: the domes' rims, decks, towers and the floor
  under the glass. `tools/buildings/lunar_equipment.py` lists and builds them.
- The board objects of the editor's Buildings > Rooftop (`board/scenery/roofs/`) and Buildings > Colony
  (`board/scenery/colony/`) sections are built by `tools/board-models/fittings/build.py`.

## Heavy industry

Heavy-industrial hexes are laid out by `BoardIndustrial` from the pieces in `industrial/plant-pieces.glb`: machines
stacked from a base, courses and a top to the hex's height, pipes to neighbouring industrial hexes, no interior floors.
The GLB holds one node per piece and level (`<piece>-lod0` to `-lod2`), each on its origin. Its materials are the
`structures/industrial/plant-*` materials with UV-based fittings for `pipes`, `process`, `reactor`, `shafts`, `smelter`, `tower` and `works`.
