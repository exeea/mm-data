# Board material audit

Use the paired `UI_ambientcg` checkouts. The initial review compares the UI revisions
`mm-data 6c1a3acfe1` and `megamek ea1266886f`. They include the riverbank slopes,
welded mushroom cups, frozen-shore correction and snowline fix. The snowline regression
views keep their earlier UI control to show the change.

The later UI court update (`mm-data 1999342f60` and `ff2ecedbd3`, `megamek dd980f986b`) replaces
four court decals with two 3D models. They share procedural acrylic and netting. Material Maker’s
native MCP removed the two imported comment nodes and validated the graphs without changing
their controls. The models use this branch’s separate painted steel channels. Their mesh
buffers, transforms, UVs, colours and light positions match UI.

The later UI bridge update (`mm-data f700f2ae45` and `megamek 583a8b704b`) gives concrete bridges
their own material, `bridge-concrete`, and adds the military bridge from existing ones. UI bakes
ambientCG’s [Concrete 031](https://ambientcg.com/a/Concrete031) into 512-pixel maps. This branch binds
the four supplied 1K maps unchanged and sets the same mean colour through the graph’s tint.

The military bridge differs from UI in two materials. The scanned `timber-planks` carries old paint and
the chips of the scanned `weathered-paint` are as wide as the bridge’s beams. Here the deck uses the bare
boards of `bridge-planks`, [Brown Planks 03](https://polyhaven.com/a/brown_planks_03), tinted to the mean
colour of UI’s planks. The steel uses `painted-steel`, as the trusses do.

| Material list | Where the game uses it |
| --- | --- |
| [Common](COMMON.md) | 140 shared materials, including exposed bridge faces, plus decals, unit overlays and nine unbound structural resources |
| [Enhanced](ENHANCED.md) | 80 exclusive materials including nine combat brushes, plus three unbound resources |
| [Classic](CLASSIC.md) | 11 exclusive materials, plus the 326 original tiles and animations |

For either mode, read its own table together with Common. Every installed `.tres` occurs once.
We inspected the game bindings, captured both palettes on 23 boards and exercised the bridge
types with and without artwork from an adjacent bank. A material that the renderer allocates
but never draws in a mode is excluded from that mode's count. Of the 145 catalog materials
referenced by the models before the light fortress update, only `rubble-fines` was listed without a mesh primitive.
The Enhanced appendix records it alongside two unbound foliage resources.

[originals.json](originals.json) records the source for every migrated channel. Look up a
material by its path under `materials`. A filename prefixed with a different asset ID uses
that asset for just that channel. Under `assets`, each entry gives the source page, supplier
credits or creation method, download URL, original filename and SHA-256. For ambientCG, compare
the named PNG inside the downloaded ZIP. The Poly Haven links go directly to the PNG.
The [authoring guide](README.md) describes the Material Maker projects and export target.

## Decisions

We traced image inputs from the editable graphs and game descriptors to model bindings,
source studies, credits, authoring scripts and Git history. The supplied spreadsheet helped
locate evidence. An undocumented input was a replacement candidate. That designation alone
establishes nothing about how it was made.

| Initial decision on original catalog | Materials | Evidence |
| --- | ---: | --- |
| Change image inputs | 172 | 37 with documented generation, nine repeating floor studies, 22 unverified studies, 103 other undocumented inputs and a sandbag atlas from two views |
| Keep original art | 73 | 33 procedural graphs, 12 Classic projects, four handmade building materials, three geometry renders, one diagnostic resource, nine damage brushes and 11 additional requested exceptions |
| Share the near materials at distance | 16 | Distant building sheets inherited pixels of mixed origin from their component materials |
| Total | 261 | Original library |

Eight new materials separate three plant cards, car glass, car reflectors, crate paint,
demolition hessian and fine scorch detail. After the initial migration, twelve entries were folded
into existing materials and an unreachable road shoulder was retired. The migration left 240 resources
with 238 editable projects. The courts and bridges brought that to 244. Retiring the distant
fortress atlas leaves **243 installed materials and 241 editable projects**. The diagnostic
panel and shared container fittings are the two resources without a graph.

The 159 migrated materials, the two for bridges and the [nine replaced later](#later-replacements) use
**672 map paths, 531 distinct original PNGs
and 132 supplier assets**. Some paths use the same file. The board texture directory grew from 294.48 to
1,690.17 MiB of PNGs before the court update, 1,691.02 MiB with it, 1,703.48 MiB with the bridge
update and 1,807.87 MiB after the fortress changes. Images stored beside the projects fell from
286.47 to 13.20 MiB.
The additional installed size is the cost of retaining the supplied files at full resolution.

### Shared materials

The comparison covered 31,878 pairs in the 253-entry library. For exact matches we checked
the graph inputs, bound image bytes, shader parameters, UVs and scale. For similar materials
we also compared Vulkan samples and checked the model and terrain bindings.

| Former resource | Current use | Reason |
| --- | --- | --- |
| `structures/vehicles/car-hatchback`, `car-minivan`, `car-wagon` | `structures/vehicles/car` | The three finishes differed in roughness and metallic strength. Each shape retains its UVs, paint presets, glass, reflectors and wheels. |
| `vegetation/forest-broadleaf-snow-cutout` | `vegetation/broadleaf-snow-cutout` | The shared graph controls woodland coverage. Winter orchards keep their own glTF cutoff so the denser leaves cast the same shadows. |
| `terrain/classic/lunar` | `terrain/classic/rock` | The handmade source, exported image and settings matched. Only the Classic wall binding changed. |
| `scenery/tunnel-concrete` | `structures/common/cast-concrete` | Both used the same original maps. The shared finish is slightly cooler and less pronounced. The ground portal keeps its distinct facing and UV regions. |
| `terrain/surfaces/sand-verge` | Retired | Road shoulders use the underlying geology. SAND is a cover and never selected this road material. Its four maps remain in `desert-floor`. |
| `vegetation/bark` | `vegetation/forest-bark` | The pine, orchard and jungle trunks now use the same bark as 40 other models. The maps, settings and graph inputs were identical. |
| `vegetation/birch-bark` | `vegetation/forest-birch-bark` | All six birch models already used this version. The spare was identical. |
| `vegetation/volcano/cinder-bark` | `vegetation/forest-cinder-bark` | All eight volcanic models already used this version. The spare was identical. |
| `vegetation/broadleaf-cutout` | `vegetation/forest-broadleaf-cutout` | The woodland canopy keeps its existing alpha thresholds at all three mesh levels. |
| `vegetation/volcano/cinder-cutout` | `vegetation/forest-cinder-cutout` | The active volcanic canopy retains its distant silhouette and shadows. |
| `vegetation/willow-cutout` | `vegetation/forest-willow-cutout` | Willow and garden models keep the active leaf material shared by both modes. |

The two passes saved **98.31 MiB** by removing 48 duplicate runtime images and one
duplicate project input. Each pass retained every unique image. The six forest merges
account for 26 of these files and 44.44 MiB. The three unused leaf materials differed
only in alpha thresholds. Their live counterparts retain thresholds of 0.30, 0.30 and
0.12 from the nearest to the most distant mesh.

The final scan compared all 28,680 pairs, including 575 shortlisted pairs at full panel
resolution. No pair matched exactly, differed only in leaf coverage, or qualified as
a close finish with the same maps and mapping. For close finishes the only allowed
differences were tint, roughness, metallic strength and normal scale. Both mean and
95th percentile CIELAB ΔE76 had to be at most 5. There are still 48 materials in
21 groups sharing all maps. Different settings, scale or bindings justify keeping them.

The first pass checked 28 relinked GLBs against their previous binary chunks, mesh data, UVs and node trees.
All 240 tree comparisons (40 models at six distances) matched pixel for pixel. The same test
covered the cars and three tunnel forms at daytime and night, with 32 repeatable views.
Fifteen road views checked normal desert, gameplay SAND, their boundary and two sunken panels.
The road used gravel on both surfaces. SAND contributed 94% of the ground cover in the test
hexes, with the local geology still visible through wind-scoured patches.

The forest pass changed 33 image paths in 15 GLBs. All other JSON values and binary
chunks matched the previous models. Of the six former materials, only `bark` was in
use. All 729 vegetation captures matched byte for byte, covering 112 variants at six
daylight sizes and 19 variants at three night sizes. The 22 matching 3840 × 2400 views
of Alpine, Jungle and Industrial Park included overheads, oblique views and close-ups.
Both modes were traced again across 23 boards. The focused run passed 182 game tests
and 12 Python tests. The asset validator checked 144 features and 532 plant levels.

### Retained artwork and exceptions

- The four handmade building materials are `light-cornices`, `light-frames`, `light-walls` and
  `fortress-far`. The project owner confirmed that the Classic ridges are pixeled by hand. Sand was
  the exception and now recolours the Mars pigment. The two edge masks also trace to `4ad98f6713`.
- After UI switched to modelled courts, 153 board decal images remain, including 150 registered stamps and three
  diagnostic cards. Thirty decal origins remain unverified. The road markings graph remains
  procedural. The nine
  [damage brushes](../../data/models/board/textures/terrain/damage/README.md) were first kept by
  request despite their ImageGen credit. Procedural graphs with their own relief have since
  replaced them, without any image input.
- The habitat roof, pier and wall use their original projects, ten source images and
  ten installed maps. The original notes call these photographic studies without identifying
  a supplier. They remain unverified. The deck includes recessed grates, inspection hatches
  and hazard stripes. The original wall's alpha controls paint coverage. Its emission map
  lights the two window rows at different intensities.
- Heavy Industrial uses the original atlases for the pipes, process equipment, reactor,
  shafts, smelter, tower and works. Generic metal sheets placed grime and panel breaks
  across unrelated parts of the model. The seven restored projects keep the original
  image inputs, runtime maps, material settings and UVs. Their origin remains unverified.
- The other requested original is `hazard-stripes`. Its authorship remains unverified.
- The painted hazard strip on the ground is a projected decal. The renderer filters
  along the long axis of its pixel footprint and weights the colour by opacity. This
  preserves the stripe edges at a shallow viewing angle without changing the decal,
  the fitted structural bands or the `hazard-stripes` maps.
- The eight 128 × 128 unit damage overlays are outside the board material library. The
  old unit guide at `2541fde5c4` calls the art authored and the destroyed armour approved.
  The original references are absent. `armor-worn.png` and `body-damage-25.png` are identical.
  Google's [SynthID Detector](https://synthid.com/) could not resolve the shared file at
  this size. The other six distinct files returned errors. None of the seven received a
  positive or negative verdict. The eight files remain unchanged with origin marked unknown.

### Later replacements

The first migration kept seven terrain originals and called three fortress materials handmade. A later
search tied seven of these ten and Classic sand to generated images. The fortress colour maps match two
ChatGPT-tagged images embedded in `tools/buildings/art/fortress_light_a_52.glb` at `2aec33ef4d`.
The Classic sand matches an earlier
full-resolution image tagged `gpt-image`. The arid and temperate cliffs had no known origin. The fungal cliff
already used a supplier original and changed for its appearance.

| Material | Now uses | What changes |
| --- | --- | --- |
| `temperate-cliff` | [Rock 023](https://ambientcg.com/a/Rock023) | Level beds of grey rock broken by upright joints. The same choice affects loose rocks that share the cliff material. |
| `arid-cliff` | [Marble Cliff 03](https://polyhaven.com/a/marble_cliff_03) | Heavy sandstone beds split by long joints. |
| `lunar-cliff` | [Rock 026](https://ambientcg.com/a/Rock026) | Rugged pale rock with deep hollows. It is much brighter than before. |
| `volcano-cliff` | [Marble Cliff 01](https://polyhaven.com/a/marble_cliff_01) | Upright cracked columns, tinted to cooled basalt. |
| `fungus-cliff` | [Marble Cliff 06](https://polyhaven.com/a/marble_cliff_06) | Broken rock in the violet of the fungal ground, shared with `arid-stone`. |
| `lava-flow` | [Lava 005](https://ambientcg.com/a/Lava005) | One emission map sets the light and the exposed melt. |
| `fortress-concrete`, `fortress-wall` | [Concrete Wall 008](https://polyhaven.com/a/concrete_wall_008) | Faint casting joints. The wall uses a darker tint. |
| `fortress-roof` | [Large Floor Tiles 02](https://polyhaven.com/a/large_floor_tiles_02) | Heavy weathered slabs with open joints, sunlit concrete in tone. |
| Classic `sand` | The handmade `mars` pigment | Hue, saturation and value keep the mean colour of the previous sand at 128 pixels. |

The generated `desert-cap` is installed again at its original 12 m span. It serves as the visual reference until a
supplier material matches its pale slabs and sand-filled joints. The totals above still count it as replaced.

The tints were set from the mean colour of the earlier maps and then adjusted on the calibration board.

The [workshop fortress](../buildings/art/fortress_light_a_52.glb) links directly to the installed
concrete, roof, steel, dark trim and glass maps. Commit `3f9d0cbd9c` removed the obsolete distant
model and its baked facade. The four detailed meshes retain their transforms, UVs and all 20
geometry accessors. Their data matches `2f311c9b37` byte for byte.

The game kit used a separate distant atlas, `fortress-light-far`, rendered from the mixed inputs.
Its six distant pieces now use the same live materials as the near walls. The doors, night-lit
panes and stepped parapet follow the measured hull.
The 36 near modules and the 30 other distant modules retain their original geometry and bindings.

## Source evidence and limits

- [ambientCG](https://ambientcg.com/) contributed 64 sets. The [catalog](https://docs.ambientcg.com/api/v3/assets/)
  describes 28 as fully procedural, 26 as photogrammetry, one as photometric stereo and eight
  as approximated. For the latter, some surface channels were inferred from the colour image.
  See the [creation methods](https://docs.ambientcg.com/creation-methods/) and
  [CC0 terms](https://docs.ambientcg.com/license/).
- [Poly Haven](https://polyhaven.com/textures) contributed 68 assets, including individual
  textures distributed with models. The register includes the credited artists. The
  [production FAQ](https://docs.polyhaven.com/en/faq) describes their photographic workflow
  and excludes generative AI. See the [CC0 terms](https://polyhaven.com/license).

Where the supplier gave surface dimensions, `surfaceMetres` records width and height in metres.
The [Poly Haven API](https://api.polyhaven.com/api-docs/swagger.json) gives millimetres, rounded
here to the nearest millimetre. Model dimensions describe the object, so they are excluded.
For ambientCG, sizes such as [Concrete 046](https://ambientcg.com/view?id=Concrete046) refer
to the full material, including when a prop uses only part of it.

All 54 surviving spans from the original `materials.json` retain their values. The game uses the board
span for its UVs. A photo can cover a different area in the field. On `dirt-floor`, for example,
the 1.3 m scan covers 12 m of board, keeping gravel visible at play distance. The map details
and CSV show both measurements so differences in the apparent size of features can be reviewed.

These are supplier attribution and process records. A checksum proves identity with the supplied
file. It cannot establish every step of an artist's production process. Supplier-packed ORM files
remain intact. Other scalar channels stay separate. Preview renders and game captures are for
review only. They never supply replacement texture files.

## Surface and model behaviour

- The retired floor preparation repeated the same features after half an image width and
  height. The nine floors now use whole supplier maps. Overlapping world-space projections
  vary the position and orientation together for colour, relief and finish. The shader
  rotates sampled normals back into a common frame. Road markings, fitted features and
  model UVs keep their direction. The board hex overlay is independent of the material.
- [Grass 004](https://ambientcg.com/view?id=Grass004) gives the meadow its yellow and
  green blades. The renderer places clusters in one-metre cells. New blades fill out each
  cluster as the camera moves closer. The ground colour and the shading around each root
  follow the same positions. [Marble Rock 01](https://polyhaven.com/a/marble_rock_01)
  provides fractured exposed stone. [Ground 079 L](https://ambientcg.com/view?id=Ground079L)
  supplies sand grain. Wind and shoreline ridges follow metres on the board.
- Lunar dust and scree have separate sources. Impact bowls and ejecta follow the crater
  geometry. [Pitted mossy rock](https://polyhaven.com/a/rock_pitted_mossy) breaks up the
  volcanic rim while the lower ash surface keeps its own source. [Burned Ground 01](https://polyhaven.com/a/burned_ground_01)
  adds close detail to the 64 m procedural scorch field. Its severity and rules are unchanged.
- The road uses [Asphalt 015](https://ambientcg.com/a/Asphalt015) beneath the wheel wear and
  paint. [Gravel 036 S](https://ambientcg.com/a/Gravel036S) breaks through the asphalt at
  worn ends. The wheel tracks and gravel continue across the mesh join. The scatter
  stays within the graded shoulder to keep the stone on the ground through a ramp.
- [Sand 03](https://polyhaven.com/a/sand_03) keeps the upper beach matte. The graph
  uses a normal strength of 0.56. Water darkens the sand above the wash line and reveals
  gravel in the shallows. Cactus stems use fine surface detail from the scan
  [Bark 007](https://ambientcg.com/a/Bark007). The renderer follows the stem UVs to place
  ribs and offset rows of spine clusters.
- Natural spans expose layered rock under the arch. The slope controls the transition
  from deck soil to the lip. The same weights drive colour, normal and roughness.
  At Kozice 1012 the ramp meets the widening bank. At 1013 the buried edge follows the
  bank surface between the two approach heights. Built bridges keep their own geometry.
- The solid lava project uses [Cracked dry mud 03](https://polyhaven.com/a/mud_cracked_dry_03)
  as a field of cooled plates. Heat and glow read the same height image at different thresholds.
  The solid and liquid passes sample the same stationary fragments along the cooling margin,
  including local light at night. Flowing lava uses Lava 005 and keeps its moving coordinates.
  The coverage threshold accounts for the changed relief of the solid plates. The ice sheet
  reads its crack mask from displacement and keeps its procedural floe boundaries.
- Damage and decal art remains separate from the ground underneath. Decorative
  shrubs and stones use the same projected alpha test as the reed beds. A rotated
  sign can clear the next hex while leaving its transparent corners open to growth.
- [The UI snowline fix](https://github.com/exeea/megamek/commit/ea1266886f317920f50a9608cdf894ccbbd109cf)
  keeps the contributions of up to four ground types at a bank. The bed stays below the
  ice. Empty frozen hexes also receive an ice sheet in Classic.
- The four passenger cars have separate bodies, shaped windows and interiors, lamps, mirrors,
  wheel wells and wheels. Geometry was reviewed through Blender MCP. The reproducible model
  source is [car_body.py](../vehicle-assets/car_body.py). All three mesh levels keep the
  19 colour presets. Industrial vehicles and parking structures retain their fitted UV details.
- Plant cutouts use supplier opacity and the original model placement. Each mesh level
  has a cutoff for the number of leaf sprays. All 112 plant variants use geometry and
  live materials in distant views. The 32 solid footprints include seven crystal shapes.
  Changes in leaf shape and projected coverage can change automatic planting.
- Mushroom lips, gills, pores and hanging mycelium have independent emission controls.
  The shader lights raised veins in the cliff crust. The underlying map of a violet floor
  can be green moss. The final appearance depends on the tint, relief and lighting.
- Another 26 buildings used distant image sheets outside the catalog. Together with the
  16 catalog entries, 42 now use visibility-selected geometry and the near bindings.
  This adds triangles at distance. The sandbag and demolition materials use distinct
  mesh assignments. The light building proposal and original crate lettering remain.
- Five hangar and building proposals had broken relative links to the inspection panels.
  The URI repairs leave their 195 mesh accessors and binary chunks unchanged. The two
  HPG outline references and Classic building contact sheet are layout guides.
- The 38 sign references, eleven scenery stamp previews and 413 editor palette pictures
  are unchanged. The eleven scenery previews have unverified origins. Some thumbnails still show the old finish. The renderer does not use them
  as replacement texture maps. The unit models' board material references were checked.
  The unrelated HQ scenes, player camouflage and external artist workspaces are outside
  the board material library.

## Verification

### Integrated board materials

At `mm-data 7d668d31ae` and `megamek 6770b1b79e`, all 894 installed PNGs matched Git and
the staged game data. All 671 external map bindings matched the SHA-256 values of the
530 original files. The three mode lists cover all 243 descriptors exactly once. None of the
241 editable board graphs contains a comment node.

The seven focused building and material test classes passed all 87 tests. Twelve Python
tests checked source files, GLB materials and distant models. The asset validator checked
144 features and 532 plant levels. Rebuilding the distant light fortress twice gave identical
GLB files. A three-storey hex used 1,161 triangles on its own and 816 in a straight run.
The maximum across 64 neighbouring layouts and 12 seeds was 1,161, within the 1,200 limit.
The room test uses the same translated two-storey building as the game regression test.

### Enhanced terrain and mapsheets

#### Soil and stone at `dfdb23a234`

The comparison holds the migrated ground maps fixed and uses the terrain from
`2354e88c08` as its control. This pass keeps texture files, graphs, UVs and gameplay elevations unchanged.
The camera has no effect on the choice of soil or loose stone.

| Place to inspect | Result |
| --- | --- |
| Alpine 1811–1912 and Grasslands Open Terrain 2 | Exposed soil and turf meet at the rounded foot. No sampled bank pixel received half its colour from loose stone on either board. |
| Rock Slopes and Cliffs | Loose stone covered 7.15% of the sampled rock banks, down from 22.20%. The dirt panel had none. The grass panel had two pixels at the join with rock. Marked and tall cliffs retain their exposed walls. |
| Lunar BattleMat 1302–1303 | Dust lightens on the high ground. Pockets of chips cover 9.06% of the sampled inclines, down from 29.75%. Depth and hex IDs at the notch matched across all three lighting runs. |
| Solaris Dunes of Doom 2023–2124 | Sand follows gentle banks and meets the dry shore at the same grain scale. Over 344 crossings of the join, the median brightness difference five pixels apart fell from 17.1 to 6.9 at 13:00. |

The stone figures count pixels where loose material contributes at least half the final
blend. Placed rocks are separate. At 13:00 the upper face was over three brightness
points lighter than the lower face on 117 of the 126 one- and two-level slopes,
previously 105. The same count rose from 110 to 119 on the colour sheet and from
106 to 114 in grayscale. The counts use median brightness on each half of a 12 m strip
in the centre of each edge on a scale of 0–255. At 1706–1707, the upper face was
six points darker overhead in shadow. Its adjacent plateau was still 17 points
lighter. Neither digital sheet had a reversed difference exceeding three points.

The 14-board review covers 68 close views. Six boards also have 07:30 and 17:30
comparisons. All 292 pairs used matching cameras at 3840 × 2400. Each frame
replayed with identical colour, depth and picking on its own build. The 52 colour
and grayscale pairs are 200 DPI game exports. No physical prints were tested.
All 254 focused tests in 16 suites passed, along with Checkstyle on the changed Java files.

On the RTX 4070 Laptop GPU, the comparison covered 36,000 frames across
30 views on six boards at 3840 × 2400. Two runs reversed build order and
sampled 300 frames per view on each build. The mean of the per-view medians
went from 13.61 to 12.99 ms. At the Solaris shore in isometric view,
537 of 600 frames took over 33 ms, up from 415. This was the only camera
to exceed that threshold. The timing excludes loading and presentation.

#### Earlier terrain review at `2354e88c08`

The comparison uses MegaMek `5594b9a1b8` at the start of the terrain pass and
`2354e88c08` for the updated ground. The previous review used `5e1df859d1`.
The two additional close views of the earlier terrain use `b63d3689e4`, which
has the same terrain shaders. All views use the migrated mm-data assets from
`211ce31450`. The first build predates the UI bridge integration.

| Area | Visible change | Where to check |
| --- | --- | --- |
| Slopes | The dry shoulder fades into slightly darker soil within the slope. The effect ends at both joins and fades out as the bank meets a cliff. It uses height and the terrain material at the same strength from every camera. | Alpine 2303 to 2304 and Rock Slopes and Cliffs 0705 to 0806 |
| Woods | Leaf litter gathers close to trunks and under overlapping crowns. The grass and litter share a soft boundary. Tufts stay shorter where grass is sparse. | Terrain Material Calibration 2616, Alpine 1409, The Jungle 1612 |
| Water | Bends vary between gravel bars and eroded banks. Ripples turn with the flow. Shallow and deep chemical water scatter light differently. Fitted crossings keep their bank clearances. | The Jungle 1909, Industrial Park 1 0804, Kozice Valley |
| Snow | Wind uncovers patches of rock across the rim. Snow drifts and loose stone meet the slope without a straight line at the foot. | Tundra 2108 and Terrain Material Calibration 2302 |
| Built ground | Slab joints run across hexes. Recessed drains and wear at walls and court edges follow the paved ground. | Industrial Park 1 and HPG Complex |
| Magma | Solid crust forms plates of different sizes. The broken rim varies along the boundary with flowing lava. | Lava Fall 0413 and Terrain Material Calibration |
| Print | Each label stays in its own hex even when a model spans several hexes. Interactive height placement is unchanged. | Kozice Valley 1013 shows the number, level, depth and bridge height on separate lines. |

That shader build passed 182 targeted tests in 12 suites covering terrain,
planting, cameras and print. The earlier terrain pass passed 729 tests in 45 suites,
Spotless and Checkstyle. Its live Kozice export verified all four corners, north-up
output, identical JPEGs during terrain replacement, cancellation and release of GPU
allocations.

The ten-board review has 37 close views plus a whole view per board. Each has a
3840 × 2400 isometric and overhead capture. Each fixed frame reproduced identical
colour, depth and object IDs within its build. Colour and grayscale mapsheets come
from the game at 200 DPI. These are digital proofs.

On Rock Slopes and Cliffs, measurements cover 126 one- or two-level banks and 84
steeper drops in rock, grass and dirt. A comparison with the slope effect disabled
found no changed pixels in 227,819 samples inside cliff faces or 276,844 samples on
flat ground beside the banks. This replaces the earlier test that rewarded darkening
the ground outside the slope.

At 13:00, the median upper-minus-lower difference **on the sloping faces** fell from
20.9 to 9.8 points overhead, 20.3 to 9.6 on the colour sheet and 20.5 to 9.5 in
grayscale on a 0–255 brightness scale. In two overhead samples, three colour samples
and two grayscale samples, the upper portion was darker by more than three points.
Read the terrain shape and level labels together where texture or sun shadows dominate.
Additional checks covered 07:30 and 17:30. Tilting the camera from 0° to 60° in eight
steps at 2606–2607 left the surrounding ground unchanged against the control.
The maximum darkening on the bank is now 12% of linear reflectance, down from 43%
overhead. These changes affect the renderer only. All material source files are unchanged.

The earlier performance check at `5e1df859d1` covered 30 fixed 1920 × 1080 views
across six boards. Two runs in opposite orders sampled 300 GPU frames each after 30
warm-up frames. The mean of the per-view medians rose from 3.458 to 3.692 ms relative
to the start of the terrain pass. The slowest frame took 7.633 ms on the RTX 4070
Laptop GPU. These measurements predate the slope and woodland revision and exclude
presentation, loading and the desktop UI.

The data verification covered all 899 installed board PNGs and 244 material descriptors.
All 637 supplied map paths matched the SHA-256 values in [the source register](originals.json).
The customized Material Maker native MCP validated all 242 projects. No comment nodes remain.

### Original migration checks

The source checks covered ambientCG ZIP lengths and entries plus the Poly Haven file sizes
and published MD5 values. Every installed supplier image matched the original by SHA-256.
The same comparison on the Git blobs checked every new or modified tracked image. Other
retained material images matched UI. The comparison covers all 1,178 former and 886 current
board texture PNGs. Of 620 images previously stored beside the projects, 104 remain unchanged.
The source register in the review also covers 18 superseded tool references.

The customized Material Maker native MCP validated all 238 graphs. A descriptor-only
export of each of the 159 migrated projects matched its installed resource, including
custom parameters. The staged game matched the data checkout by SHA-256 for all 886 PNGs,
240 descriptors, three Godot shaders, the catalog and the damage notes.

The native MCP removed 253 comment nodes, including six inside subgraphs. A separate
description was removed from the vent project. At that stage a structural comparison of all 245
`.ptex` files in the data repository, including the freight truck project outside this
library, found no changes to connections, shader code, image references, exports or
parameters from that cleanup.

From `mm-data/tools`, run the following integrity and geometry tests.

```console
python -B -m unittest test_original_materials test_plant_materials test_glb_materials test_glb_anchors test_distant_materials test_car_models
python -B validate_board_assets.py
```

In MegaMek, run the board tests, shader build and Vulkan weather checks using the paired data checkout.
The weather checks require a Vulkan device and an interactive desktop.

```powershell
$env:MEGAMEK_LEGACY_CORPUS = '1'
.\gradlew.bat :megamek:test --tests 'megamek.client.ui.clientGUI.boardview.gpu.*' --tests '*BoardDecalArtTest' :megamek:checkstyleMain :megamek:checkstyleTest :megamek:checkstyleVulkanSmoke
.\gradlew.bat :megamek:vulkanBoard -PcheckWeather=true
.\gradlew.bat :megamek:vulkanBoard -PcheckUpdates=true
.\gradlew.bat :megamek:vulkanBoard -PcheckUnits=true
.\gradlew.bat :megamek:vulkanBoard -PcheckGame=true
.\gradlew.bat :megamek:vulkanBoard -PcheckNormals=true
.\gradlew.bat :megamek:vulkanBoard -PcheckNight=true
.\gradlew.bat :megamek:vulkanBoard -PcheckStorm=true
.\gradlew.bat :megamek:vulkanBoard -PcheckFireIce=true '-Pboard=unofficial/Drewbacca/16x17 Fire And Ice 2.board'
```

Before the forest merges, all 16 Python tests passed on Windows. The asset validator checked 144 features and 532 plant
levels. Game checks include full-board previews, close-ups at matched camera positions,
material-specific probes, and repeated frames with depth and hex picking enabled.

### Initial migration checks and comparison cameras

Before the forest merges, the GPU board and decal suite ran 5,122 cases. 5,118 passed and four were skipped on
this Windows host. Two exercise symlink handling and two require macOS or Linux window
ownership. Checkstyle passed for the game, tests and Vulkan smoke checks.
The Enhanced corpus covered 2,439 boards
and 3,792,317 hexes. A separate conversion check covered 754 legacy boards, 120,219 objects
and 17,590 groups.

The live check exercised map loading, preview, game and editor windows, resolution changes,
SMAA, normal maps, HUD and close behaviour. The weather check included light spilling from
a night colony onto violet ground. In the 18,691-pixel ground sample the original and updated
mean RGB values were (87, 72, 92) and (87, 71, 92). The number of warm pixels was 651 and 881
respectively. Both passed the same 500-pixel threshold. The nine restored combat impacts
each appeared in the expected area in both overhead and oblique views.

| Scene | Result |
| --- | --- |
| 23 shipped boards | All passed on the updated build. The UI control passed 21. Its Volcanic Research Facility preview differed by one colour level and the Lava Fall preview stopped at the liquid depth check. The comparison uses the separate 4K stills for both. |
| Board views | 187 pairs at 3840 × 2400, including three night views of the lunar habitat. Each new view repeated exactly. In the UI Caustic Valley overhead view, three pixels differed by one colour level. |
| Graphics changes | 53 matched 4K views in ten groups. The groupings reuse board details alongside additional cameras for the arch, roads, grass, shoreline, cactus skin, lava, industrial plant, painted areas, snow and lunar habitat. All 53 pairs repeated exactly. |
| Calibration | 208 pairs per mode at 1920 × 1200. All Enhanced and Classic views repeated exactly in both builds, including the four Rise views in a separate run. |
| Surface close-ups | 90 pairs at 3840 × 2400 with the grid hidden and the same 90 with the grid visible. All repeated exactly. The level −1 and level zero tests isolate floor and ground respectively. |
| Material index | 228 active materials open on board or model comparisons. The 12 unbound resources use labeled panels. Twenty-two model fixtures supply 44 views. Editor examples add 13 views of a hangar, test building, lift and mineral deposits. |

When testing consolidation alone, all 416 calibration views matched the versions before
sharing when replayed in the same order. Four Enhanced Rise views varied slightly at the
end of a combined run. The earlier review preserved their separate capture sequence.

Exact replay means the same build at the same clock time produced identical colour, depth
and hex IDs. The two builds can differ visually. All matched 4K and calibration views
preserved depth and picking on replay. The liquid check follows the grade of sloping water
and verifies the identity of the adjacent surface before accepting a change along the
view ray. The frozen-bank test covers five terrain detail levels. The published UI fix
is [d7bc3b6e33](https://github.com/exeea/megamek/commit/d7bc3b6e3375e622e9c4ea8a08d37755e26182f1).
A separate Classic case covers frozen water without a road or object.

Across the 23 boards the renderer counted 25,420 features on UI and 25,426 after the
changes. Only automatic tree placement changed, in 507 hexes. The plant sweep checked
each of 336 distance transitions from eight bearings. The projected area remained within
20% across each switch. This test permits changes in individual leaves and silhouettes.

### Repetition and seams

The old dirt floor repeated a near-identical half image along both axes. With a half-width
shift 81.26% of albedo pixels matched exactly. With a half-height shift 83.41% matched.
The new image matched at 0.0067% and 0.0063%. Across all nine floors, all 72 old channel
and axis comparisons had correlations above 0.983. With the new files, the largest absolute
half-image correlation was 0.347 for the desert height field and 0.073 for albedo.

We compared mean absolute channel jumps at the wrap with the mean interior step in the same
direction. Across 40 floor maps the largest ratio was 1.38 or less. Extending the test to
217 supplier maps on 49 world-space materials found one material with ratios above two.
[Concrete Wall 009](https://polyhaven.com/a/concrete_wall_009) has deliberate formwork
joints at its borders, visible on the concrete cut in calibration view C05.

The 4K Industrial Park test held the board, maps, camera and sunlight fixed. Only the
terrain sampling function changed. It compared red–green detail in 2,513,017 grass
pixels common to both views. The game camera projected 12 m to 60.317 pixels. Measuring
both axes at 12, 24, 36, 48 and 60 m gave the following results. The varied views of
Industrial Park matched the standard overhead and angled game captures byte for byte.

| Scene | Peak absolute correlation, fixed | Varied | Fine contrast, fixed | Varied |
| --- | ---: | ---: | ---: | ---: |
| Industrial Park 1 | 0.4319 | 0.0090 | 2.94 | 2.90 |
| Uniform grass | 0.4649 | 0.0065 | 2.95 | 2.91 |
| Sunken grass | 0.6433 | 0.0290 | 4.03 | 4.05 |

The 4K checks compare complete builds. They measure fine luminance after subtracting a
three-pixel Gaussian average, clipping outliers and excluding the outer 2.5% of each edge.
The axial test covers half to twice each span where the two fields have sufficient overlap.
A separate two-dimensional search compares all whole-pixel shifts between 3 and 28 m
on the 99 m views, including diagonals. It divides the product sum by the overlap and
the variance of the field. The regular grass and tropical peaks of 0.779 and 0.937 dropped
to 0.032 and 0.015. The strongest updated peak across the nine floors was 0.045 on rock.
Some individual floor peaks increased, including rock and fungus. UI already varied its floor
coordinates, so the duplication in a source file did not always produce a large peak at a fixed
screen offset. The independent 256 m views showed the sand peak at the expected intervals
falling from 0.485 to 0.006, mud from 0.273 to 0.015 and scorch from 0.984 to 0.002.
The same measurement fell from 0.850 to 0.006 for snow and 0.996 to 0.011 for concrete.
A low score cannot rule out every recognizable rock, shadow or colour patch.

For grass in motion we compared this branch before and after the meadow changes. At each
of six camera widths on the Alpine board (234, 138, 87, 54, 27 and 16 m), we moved the
camera by one pixel in two half steps. We measured how far the middle image departed from
the average of its neighbours in 8-bit RGB levels. The mean error fell at every width, for
example from 4.27 to 3.30 at 87 m. The 99th percentile improved at the three wider settings
and rose at the three closest ones (24 to 27 at 54 m). Some close blades can still shimmer.

### Rendering cost

The RTX 4070 Laptop GPU ran each fixed view twice in opposite build orders. Each run warmed
up for 30 frames and measured 300 offscreen frames at 1920 × 1080. The table gives the mean
of the two medians and the higher 95th percentile, in milliseconds. These GPU times exclude
presentation, loading and the desktop UI.

| View | UI median | Updated median | UI p95 | Updated p95 |
| --- | ---: | ---: | ---: | ---: |
| Industrial Park, isometric | 1.476 | 1.665 | 1.628 | 1.810 |
| Industrial Park, overhead | 0.802 | 1.019 | 0.830 | 1.031 |
| Groves, isometric | 2.090 | 2.505 | 2.318 | 2.800 |
| Groves, overhead | 1.188 | 1.534 | 1.202 | 1.555 |
| Hollows, isometric | 0.921 | 1.187 | 4.688 | 1.292 |
| Hollows, overhead | 0.584 | 0.885 | 0.599 | 0.916 |

The slowest of the 7,200 measured frames took 7.934 ms. Industrial Park loaded in
5.16–5.70 s versus 4.34–4.67 s on UI. The 18 × 18 review boards Groves and Hollows
cover vegetation and sunken floors. Groves loaded in 6.15–8.19 s versus 7.13–7.46 s.
Hollows took 4.44–4.74 s versus 3.26–5.46 s. The updated device-local allocations were
about 238, 316 and 160 MiB respectively. Cache state, other processes, larger boards and
different GPUs can change these figures.
