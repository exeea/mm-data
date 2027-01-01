# Board materials

The board loads Godot resources under [data/models/board/textures](../../data/models/board/textures).
A Material Maker graph at `<folder>/<name>/<name>.ptex` authors the matching `<folder>/<name>.tres`.
The game reads the resource, its factors and the original maps. The shared container detail and diagnostic
panel are separate resources.

Keep export instructions and source notes here and in the source register. The editable
graphs contain the material controls, connected nodes and export settings.

For a material's file, source and use, start with [Common](COMMON.md) and add the table for
[Enhanced](ENHANCED.md) or [Classic](CLASSIC.md). A material appears in just one list. The tables
include uses outside the ground pass, such as bridge surfaces, building parts and unit finishes.

## Original maps

[originals.json](originals.json) links every migrated material and channel to its supplier, original filename,
download and SHA-256. The installed PNGs are the inputs to both the graph and the game. Each image node uses
a project-relative path. These graphs export with **Godot/Godot 4 Original Maps**, a template for the
resource descriptor.

The game reads 8 bits per channel, so a 16-bit map is installed as its high bytes: the same pixels in the game at a
third of the size. Install a supplied file with `python install_original.py <supplier.png> <folder/name_role.png>` and
record the hashes it prints: `sha256` is the supplier's file and `installedSha256` the 8-bit copy. An 8-bit file keeps
its bytes. Download the supplier's file again when you need its full depth.

Materials with the same supplied map share one file. The `.tres`, its template in the graph and the graph's image node
name the other material's map, such as `../common/safety-yellow_normal.png`. The game still applies each material's own
factors. Two kinds of map keep a file of their own: `<name>_albedo.png`, which tells the game which material a model
uses, and any map a GLB names directly.

Keep the colour space and alpha of the supplied maps. Never export a rendered map over them. A map that needs a repair
is the one exception: its supplied file lies in the family's `sources` folder, the graph repairs it, and an Export
node writes the installed PNG. The broadleaf, winter, sagebrush and orchard leaves use this to carry the leaf's colour over the pale outline of the studio photo.
A file such as `dirt-floor_albedo.png` differs from the supplier name only in its local path.

Use the MegaMek build of Material Maker. The native MCP starts with `material_maker --mcp`. Load the project in
a dedicated tab, set the Material node parameters, preview at the board's scale, save the graph and export
the Original Maps target. Use a fresh output directory for the descriptor. The target emits one
`.tres` and the maps of the graph's Export nodes. The graph preview is for inspection. Use the game to check any runtime effects.


Terrain surfaces are named `<surface>-<role>`: the ground type, then what the material does there:
`ground` (the hex surface), `debris` (loose stones at cliff feet, rims and slopes), `cliff` (walls and
bedrock), `bank` (soil on banks), `cap` (mesa cap plates) or `floor` (what gathers in sunken ground,
in place of the ground from level -1 down: every natural family but sand and snow has one; sand, snow and concrete keep their ground).
`temperate-*` is shared by grassland, dirt, rock, concrete, snow and tropical ground, `arid-*` by sand
and desert. `biome-soil` serves fields and marsh, `biome-mud` ponds and trenches. Other surfaces include
`concrete-mulch`, `ground-scorch` and `scatter-stone`.

The desert theme uses `desert-ground` at level zero and `desert-floor` for exposed hardpan
and hollows. Gameplay SAND adds the distinct ripples of `sand-ground` over the local geology, and MUD
the puddled earth of `mud-ground`.
A paved road across either has the same gravel shoulder. Snow covers that shoulder with `snow-ground`.

## The material

The Material node sets the factors. Original-map graphs bind the following channels directly.
Handmade and procedural graphs retain their own export profiles and node sizes.

| Material input | Map | Content |
| --- | --- | --- |
| Albedo | `<name>_albedo.png` | sRGB colour with optional opacity. |
| Opacity | `<name>_opacity.png` | Red channel via `metadata/mmOpacity` for cutouts. |
| Ambient occlusion, roughness, metallic | `<name>_orm.png` | Original packed R occlusion, G roughness and B metallic. |
| Separate channels | `<name>_ao.png`, `<name>_roughness.png`, `<name>_metallic.png` | Red channel of each supplied scalar map. |
| Normal | `<name>_normal.png` | Tangent normal, OpenGL convention (+Y up). |
| Depth | `<name>_heightmap.png` | Original height, white highest. The graph converts it to depth for the preview. |
| Emission | `<name>_emission.png` | sRGB glow colour. |
| SSS | `<name>_sss.png` | Subsurface scattering strength. |

Roughness and metallic maps multiply their factors. An omitted map leaves the factor alone.
On dusty terrain, the Dryness control (`metadata/mmDryness`) blends that roughness toward 1.
The preview, Blender importer and game apply the same blend. The height and colour stay unchanged.
The material can tint the incoming colour in linear light. Use the normal strength, roughness, metallic,
depth, transmission and emission controls in Material Maker. Keep the GLB's vertex colours at or below 1.
`glb_geometry.write_glb` fits stray values and `test_glb_materials` checks stored models.

- **Emission** uses the texture and colour with the authored energy. It remains visible without sunlight.
- **SSS** softens the terminator on thick materials and transmits light through foliage.
- **Height** drives terrain blending and parallax. The Original Maps target multiplies the Material
  node's Depth scale by 25 to get `heightmap_scale` in percent of a repeat. Zero disables relief.
  Buildings, props and roads take Godot's deep parallax settings. Sculpted terrain takes one
  step when blending several materials in a pixel. In the GPU tuning panel, Normal maps
  turns buildings', props' and roads' parallax off with the normal maps, and Terrain Parallax
  turns the terrain's off on its own.
- Ground damage, scorch and mud bury a material: they show none of its metal, glow or
  scattering.

To inspect a resource in Godot, open `data/models/board/textures` as the project root so resource paths resolve.
The game reads the material parameters directly. It implements geometry, animation and lighting in Vulkan.

### ShaderMaterials

The lava and ice projects export a `ShaderMaterial` pointing to the adjacent `.gdshader`. Multiple parameters
can read the same original file. The renderer interprets each value at load or draw time.

| Project | Original input | Additional controls |
| --- | --- | --- |
| `terrain/lava/lava-flow` | [Lava 005](https://ambientcg.com/a/Lava005) emission supplies both light and exposed melt | `emission_power`, `emission_tint` and `emission_energy` set the glow. `mask_power` sets how far the crust opens. The game animates the flow. |
| `terrain/lava/lava-crust` | [Cracked dry mud 03](https://polyhaven.com/a/mud_cracked_dry_03) height supplies both heat and glow | `heat_height` and `emission_power` place heat in deep cracks. `glow_height` and `mask_power` soften the edge of each plate. |
| `terrain/ice/ice-sheet` | Ice002 displacement also supplies `texture_cracks` | `crack_depth` selects fissures. The existing procedural `_floes.png` preserves shard boundaries. |

### Fitted details

`uv1_offset`, `uv1_scale` and `metadata/mmQuarterTurns` select a whole sprig on a supplier atlas. The game
uses the same selection for colour, depth, shadow and planting. Winter variants retain their GLB `mmSnow`
overrides. The optional Near, Middle and Far cutoff controls export as `metadata/mmMeshCutoffs`.
They compensate for changes in spray count between the three mesh levels. The quad keeps its own glTF cutoff.
Winter woodland and orchard trees share `vegetation/broadleaf-snow-cutout` with its thresholds of 0.30, 0.30 and 0.12.
At a distance, the game projects depth, normals, coverage and UVs from the plant mesh and samples
the live pigment. Changing a leaf does not require new views.

`metadata/mmFittings` selects the fitted surface in MegaMek's `model-fittings.glsl` or its matching CPU path.
The remaining vector components come from the graph's controls. They place paint, rims, glazing, structural
bands and lights in the model's original UV space. `metadata/mmCutout` marks fitted openings.
The cactus skin controls the depth of the ribs and the spacing and size of the spine clusters.
The heavy industrial kit uses the original artwork fitted to each component.
The four passenger cars use model geometry for their panels, glazing, lamps, rims and trim.
The four bodies share `structures/vehicles/car`. Each model keeps its own UVs and Paint slot
with 19 colour presets. Glazing, reflectors, wheels and tread use their own materials.
Projected decals and ground damage use their own brushes, opacity and placement.
The [damage notes](../../data/models/board/textures/terrain/damage/README.md) describe impact shapes.

## Loose and constrained materials

`data/models/board/textures/materials.json` sorts every material:

- **Loose** materials repeat across the board: terrain surfaces, roads, lava, ice and
  industrial plating.
- **Constrained** materials fit a footprint: facades, turret plating, classic tiles, scars,
  scenery and plant cutouts. Their texture size never changes what they cover.

## Shared surfaces

The sports courts use two procedural materials. The vertex colours tint the silica grain of
`court-acrylic` and the open mesh of `sports-net`. The latter covers the tennis nets and
basketball hoops. The models supply the court markings, paint wear and lamp locations.

The common metals, industrial paint and corrugated finishes live in `structures/common`.
`container-details` is the existing seaport geometry render of the procedural paint and hardware.
The cargo crate uses its original model coordinates and a painted steel scan. The renderer applies corner
metal, ribs, labels and warning bands.

Keep the handmade artwork in `structures/buildings` intact. These projects are `light-cornices`,
`light-walls`, `light-frames` and `fortress-far`. The light building's art is ochre; its graphs take the colour out
(`NeutralAlbedo`), so a building's tint gives it its colour like every other.
The two light-kit distant sheets also keep their original geometry-derived images. Other migrated distant
buildings select the visible panels of the near model with their original UVs, glazing, tint and window lights.
See [building tools](../buildings/README-authored.md).

The lunar structures retain procedural deck panels, trim, glass, markers and lamps. The cladding and
frames use original plates. See the [dome projects](structures/lunar/dome-cladding/README.md).
The glass keeps its premultiplied transparency and the roof retains its own panel spacing.

The lunar habitat's [roof](structures/lunar/habitat-roof/habitat-roof.ptex),
[wide roof](structures/lunar/hall-roof/hall-roof.ptex), [frame](structures/lunar/habitat-pier/habitat-pier.ptex) and
[armour](structures/lunar/habitat-wall/habitat-wall.ptex) are own patterns in a shader node, worn by two ambientCG scans
(`structures/lunar/sources` and `structures/common/weathered-paint`). The armour carries no windows or colours: the kit's
pieces do, and its windows light at night by their own glow. [Lamp glass](structures/lunar/lamp-glass/lamp-glass.ptex)
is one lamp to a tile with a night emission map.

`vegetation/apple-skin` is procedural: its spherical field blends red blush and yellow-green
ground colour, fine longitudinal striation and pale lenticels without a UV seam. It supplies
the orchard fruit's shallow pore normal and waxy roughness. The model fixes the physical
apple size; one texture repeat wraps one fruit.

Keep corrugated weathering broad and its finish variation small: fine, high-contrast metallic and roughness streaks
turn into bright trails under grazing light. Its graph limits weathering's metallic blend to 0.10 and roughness blend
to 0.15, with three noise octaves across 12 by 2 features per repeat; the ten straight ribs remain in normal and height.
The painted variant has metallic zero throughout. Do not add randomly tiled bright chips: convincing wear belongs
on the model's corners, seams and handling points and needs geometry-aware placement.

## Physical scale and repeats

A loose material spans `metres × actual width / pixels` per period. `pixels` is the catalogued width.
Set it to the supplier's width when replacing a material at the same physical scale. Keep the original
`metres`, or leave it absent where the shader supplies scale. Asphalt, dirt roads, gravel and grassland
each use 1024 pixels over 12 metres. Colony slabs follow the road at 10.8 metres per period.

Seamless edges alone cannot hide a repeated pebble or tuft. The sculpted ground shaders sample overlapping
patches with stable offsets and orientations in world coordinates. They share the same positions for colour,
height, roughness and normal detail. Directional road markings, fitted panels and model UVs stay aligned.
The game checks the catalogue in `GpuBoardMaterialsTest`. Reload assets in the tuning panel to check changes.

`roads/colony-slabs` draws its slabs, joints, drains and borders; the road shader places its guide lamps. U runs across the width and V follows the course. `roads/markings` generates its own fine
grain in Material Maker. The renderer masks and tints it for lines, arrows and junctions. Edit
`terrain/surfaces/concrete-ground` for pavement and the exposed concrete base beneath a poured road.
Bridge deck edges, parapets, arch rings and recessed spandrels use `structures/common/cast-concrete`.
The underside uses `structures/common/bridge-concrete`. The poured finish on abutment walls and pier
shafts shares `terrain/surfaces/concrete-bank` with the banks beside them.
The truss colour tints `structures/common/painted-steel`.
The military bridge that units build in play takes the same painted steel for its panels, treadways and
pontoons, `structures/common/bridge-planks` for its deck and `hazard-stripes` at its ends. Precast retaining
walls, tunnel linings and the bridge portal use `structures/common/cast-concrete`. The two ground portals
retain `scenery/tunnel-portal`.

`vegetation/hedge-foliage` covers clipped hedges, shrubs and the foliage under flowers.
`vegetation/dry-grass` supplies the dry grass tufts. The palm cutouts have their own artwork.

The lip, gill and pore controls on `vegetation/fungus/fungus-atlas` set emission inside the
existing tissue UVs (`metadata/mmFittings` number 26). The stem stays dark. Both this project
and `vegetation/fungus/mycelium` let you set the emitted colour and energy independently
of the diffuse tint. In game the same controls apply to all three mesh levels and the projected
colony. The pulse follows the board clock.

The shared [armour primer](units/armour-primer/armour-primer.ptex) is a constrained material for
paintable unit panels. A model opts in by using the `units/armour-primer` maps on its `paint`
material. UV0 carries surface grain, wear and exposed metal. MegaMek applies the unit or owner
camouflage separately.

## Exporting

Use Material Maker 1.8-mm.2 or later and Pillow. To export an individual project from the data root, run

```text
python tools/materials/export.py terrain/surfaces/dirt-floor/dirt-floor.ptex
```

The script detects the target from the graph. An Original Maps export writes the descriptor and the maps of the
graph's Export nodes, rejects any other output and leaves all other images alone. Procedural and legacy graphs
have their own image-export paths. Running with no argument also exports those graphs.

From `tools`, run the following checks without launching the editor.

```text
python -m unittest test_original_materials test_plant_materials test_glb_materials test_distant_materials test_glb_anchors test_car_models
```

See MegaMek's `docs/gpu-board-materials.md` for the runtime layout.
