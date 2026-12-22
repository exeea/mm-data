# Board material audit

This inventory compares the local UI branches at `mm-data 10e7072d` and `megamek 694a5382`.
Use the two UI_ambientcg checkouts together. The renderer reads additional material properties,
separate scalar maps, fitted details and live distant foliage.

[originals.json](originals.json) is the source register. Look up a game path under `materials` for
the choice, the reason and the file for every channel. A filename with an asset prefix comes from
that additional set. Under `assets`, each entry gives the source page, release date, technique or
authors, original download and SHA-256 for each image. An ambientCG download is a ZIP. Compare
the named PNG member with the installed file. The Poly Haven links point to individual PNGs.
The [authoring guide](README.md) describes the Material Maker projects and their export target.

## Decisions

The 261 original catalog entries break down as follows.

| Action | Entries | Evidence |
| --- | ---: | --- |
| Replace image inputs | 199 | 43 with generation documented in credits or tool notes, nine processed floor studies, 23 studies with no traceable photographer, 123 other unverified inputs and one sandbag material made from two reference views |
| Keep | 46 | 33 procedural graphs, seven documented handmade materials, two legacy incline masks, two light-kit renders, the diagnostic panels and the container fittings |
| Use the near materials at distance | 16 | Distant building sheets inherited mixed-origin pixels from their component materials |

We followed the image references in each graph, checked the corresponding resources, inspected
model bindings and traced the supporting scripts, credits and history. The developer spreadsheet
helped locate evidence. An unverified source is a reason to replace it here, without drawing a
conclusion about how it was made. The seven handmade resources are `light-cornices`, `light-frames`,
`light-walls`, `fortress-concrete`, `fortress-roof`, `fortress-wall` and `fortress-far`.
The two incline masks trace to Classic artwork in Git history at `4ad98f6713`.

Eighteen new entries cover 13 shared decal materials, cargo-crate paint, demolition hessian and
three additional plant cards. This leaves 263 resources, including 261 graphs and two resources
authored separately. Of these, 217 materials use 771 references to 553 distinct original PNGs
from 147 assets. The board texture directory contains about 1,968 MiB of PNGs, up from 294 MiB.
The separate graph inputs fell from 286 MiB to 4 MiB. Keeping original files increases the
installed size. Reused images have the same Git blob when the names differ.

## Source evidence and limits

- [ambientCG](https://ambientcg.com/) contributed 77 sets. The [catalog](https://docs.ambientcg.com/api/v3/assets/)
  describes 37 as fully procedural, 31 as photogrammetry, one as photometric stereo and eight
  as approximated. For the latter, some surface channels were inferred from the colour image.
  See the [creation methods](https://docs.ambientcg.com/creation-methods/) and
  [CC0 terms](https://docs.ambientcg.com/license/).
- [Poly Haven](https://polyhaven.com/textures) contributed 70 assets, including individual
  textures distributed with models. The register includes the credited artists. The
  [production FAQ](https://docs.polyhaven.com/en/faq) describes their photographic workflow
  and excludes generative AI. See the [CC0 terms](https://polyhaven.com/license).

Where the supplier gave surface dimensions, `surfaceMetres` records width and height in metres.
The [Poly Haven API](https://api.polyhaven.com/api-docs/swagger.json) gives millimetres, rounded
here to the nearest millimetre. Model dimensions describe the object, so they are excluded.
For ambientCG, sizes such as [Concrete 046](https://ambientcg.com/view?id=Concrete046) refer
to the full material, including when a prop uses only part of it.

All 55 board spans in `materials.json` retain their original values. The game uses the board
span for its UVs. A photo can cover a different area in the field. On `dirt-floor`, for example,
the 1.3 m scan covers 12 m of board, keeping gravel visible at play distance. The map details
and CSV show both measurements so differences in the apparent size of features can be reviewed.

These are supplier attribution and process records. A checksum proves identity with the supplied
file. It cannot establish every step of an artist's production process. Supplier-packed ORM files
remain intact. Other scalar channels stay separate. Preview renders and game captures are for
review only. They never supply replacement texture files.

## Special cases

- The old floor preparation repeated features at half the image width and height. The nine floors
  now use continuous original surfaces. For example, [Brown Mud Rocks 01](https://polyhaven.com/a/brown_mud_rocks_01)
  supplies `dirt-floor`. The game blends rotated and translated samples anchored in world space,
  with a common projection for the surface channels and a matching rotation for normals.
  Linear features such as roads retain their directed UVs. The board hex overlay remains intentional.
- The sand uses [Aerial Beach 01](https://polyhaven.com/a/aerial_beach_01). Its wind ripples vary
  slightly in bearing between patches. Quarter-turns introduced visible right angles in those
  ridges. Single surfaces and mixed rock and sand now follow the same prevailing direction.
- [Ground037](https://ambientcg.com/view?id=Ground037) provides a scanned meadow with exposed soil.
  The 21 models with lawns, gardens and planted courtyards reference the separate occlusion map.
  Their UVs, mesh buffers and accessors are unchanged. The game reads roughness from the material.
  [Rock048](https://ambientcg.com/view?id=Rock048) breaks up exposed rock without imposing straight
  bands. [Rock022](https://ambientcg.com/view?id=Rock022) retains the horizontal beds on temperate cliffs.
- The lava material controls the response of [Lava005](https://ambientcg.com/view?id=Lava005) to
  heat and exposure independently. Its sRGB emission tint is applied in linear space before
  energy scaling. The visible melt and area lights use the same radiance. The darker
  [Lava002](https://ambientcg.com/view?id=Lava002) supplies both crust and glowing crevices.
- Ice fractures, floes, lava coverage, fissures, heat and emission use the game shaders and
  Material Maker parameters. Frost and translucency stay tied to the foliage. Fitted paint,
  glazing, lights, frames, hazard bands and openings use original model coordinates. The sandbag
  and demolition materials have distinct mesh assignments. The original geometry and card
  footprints determine the layout.
- The 112 plant variants no longer depend on stored distant colours or normal/depth sheets.
  The renderer projects the existing geometry into transient lookup data and samples the
  live materials. The 32 solid footprints include seven crystal cluster shapes. Visible leaf
  shapes and density change with the supplier species. Mesh-specific cutoffs control coverage
  across zoom levels.
- The fungus projects control colour, energy and the brightness of the lip, gills and pores.
  Emission samples the original colour map before tinting. The near mesh and its distant
  projection use the same UVs and light settings. Hanging mycelium keeps a separate cyan glow.
  On cliffs the shader confines the luminous crust to pale, raised features of the rock.
- An additional 26 authored buildings used distant image sheets outside the catalog. Together
  with the 16 catalog cases, 42 models now use visibility-selected geometry with original
  material bindings. This trades stored images for additional triangles at distance.
- Thirty projected decals now use runtime shapes and shared pigments. The remaining 127 local
  graphics, 326 Classic tiles and animations, 38 sign references, the two handmade proposal
  models and original crate lettering retain their artwork. The hard-building proposal and
  cargo crate now use the same source materials as their board counterparts.
- Five source proposals for hangars and buildings had broken relative links to the inspection
  panels. The URI repairs leave their 195 mesh accessors and binary chunks unchanged.
  The two HPG outline references and the Classic building contact sheet are layout guides.
- Eleven scenery stamp previews and 413 board-editor palette images illustrate selections.
  These unchanged UI references can still show the previous finish. The board does not sample
  them as materials. No editor thumbnails were rebaked. External artist working files are
  outside this checkout.
- The eight 128 px unit damage overlays are separate from the board material library. The
  unit README at `2541fde5c4` identifies them as authored art. The modelling guide at that
  revision calls the destroyed-armour finish approved. All eight remain unchanged.
  `armor-worn.png` and `body-damage-25.png` share the same bytes. The seven distinct PNGs
  have no creator information in their metadata. A metadata check cannot detect an invisible
  watermark. The full-resolution references are missing and authorship remains unverified.
  The unit overlay section shows each original and installed file.
  The unit models' board material references are included in the map checks. The separate HQ
  scene models, player-supplied camouflage and unrelated interface art are outside this review.

## Verification

The migration checked the original ZIP lengths and individual entries, plus Poly Haven's
reported file sizes and MD5s. It compared each installed PNG with the original bytes by SHA-256.
The same check on Git objects verified that every new or modified image in the data branch is
a supplier file. All 1,178 previous and 948 current board texture PNGs are in the comparison.
Of 620 original images stored beside the graphs, 33 remain unchanged. The report also links
18 superseded reference images from the tunnel, sandbag and vehicle tools.
The customized Material Maker native MCP validated all 261 saved graphs. A fresh descriptor-only
export for each of the 217 migrated graphs matched its installed resource, including metadata.
The game directory staged by Gradle contained the same 948 PNG paths. Each of the 771 supplied
images still matched its source hash and the 217 descriptors matched the data checkout.

From `mm-data/tools`, run the following integrity and geometry tests.

```console
python -B -m unittest test_original_materials test_plant_materials test_glb_materials test_glb_anchors test_distant_materials
python -B validate_board_assets.py
```

In MegaMek, run the board tests, shader build and Vulkan weather checks using the paired data checkout.
The weather checks require a Vulkan device and an interactive desktop.

```powershell
$env:MEGAMEK_LEGACY_CORPUS = '1'
.\gradlew.bat :megamek:test --tests 'megamek.client.ui.clientGUI.boardview.gpu.*' --tests '*BoardDecalArtTest' :megamek:checkstyleMain :megamek:checkstyleTest
.\gradlew.bat :megamek:vulkanBoard -PcheckWeather=true
.\gradlew.bat :megamek:vulkanBoard -PcheckUpdates=true
.\gradlew.bat :megamek:vulkanBoard -PcheckUnits=true
.\gradlew.bat :megamek:vulkanBoard -PcheckGame=true
.\gradlew.bat :megamek:vulkanBoard -PcheckNormals=true
.\gradlew.bat :megamek:vulkanBoard -PcheckNight=true
.\gradlew.bat :megamek:vulkanBoard -PcheckStorm=true
.\gradlew.bat :megamek:vulkanBoard -PcheckFireIce=true '-Pboard=unofficial/Drewbacca/16x17 Fire And Ice 2.board'
```

On Windows the 14 Python tests passed. The asset validator checked 144 features and 532 plant
levels. Both Checkstyle tasks passed. The board and decal suite passed 5,036 tests, including
the opt-in conversion checks for 2,439 boards and 3,792,317 hexes. The scenery checks covered
754 boards with 120,219 objects in 17,590 groups. Four tests skipped, two for
symbolic links unavailable to the process and one each for Linux and macOS dialog ownership.
The Vulkan checks covered weather, ice and lava, shadows, glass, blackout, foliage transitions,
normal and occlusion toggles, day and night, rain, lightning, terrain edits, decals, tunnel
openings, undo and redo, depth and picking, live updates and unit playback. The unit damage
preview changed 8,580 and 18,965 pixels in its two checks and left shadows, IDs and depth intact.
The live game check exercised late board loading, window resizing, the native HUD, resolution
and antialiasing changes, normal maps, settings retention, preview and editor switches, game
start and shutdown. It used an isolated preferences file.

### Visual checks

The Industrial Park comparison holds camera, light and maps fixed. It changes only terrain
sampling. In the 1280 × 850 overhead view, high-pass red minus green detail on interior grass
had correlations of 0.4961 to 0.5511 at the first five 12 m intervals along both axes. With varied
sampling the largest absolute correlation was 0.0076. Fine contrast held at 3.03 in both captures.
Separate comparisons switch the hex grid off and compare the original UI board with the full update.
The same check on uniform grassland and sunken grassland gave correlations of at most 0.0081
in magnitude after the change. These measurements test periodicity at the expected tile spacing.
They do not measure how noticeable an individual rock or clump is.

The calibration board supplied 204 pairs at 1920 × 1200. They cover two whole-board angles,
40 regions and three contacts at dawn, midday, dusk and midnight, plus 24 close views at 21 m.
All 204 updated views repeated exactly in colour, depth and hex ID. The original angled night
view changed colour at one pixel. A negative extrapolated tint near a lava edge also produced
unstable colours on Caustic Valley. The crust shader clamps negative weights in helper pixels
so that neighbouring highlights use a consistent normal. Replay checks include molten edges.

On a 256 m view, the former 64 m repeat in ash had a detail correlation of 0.976 on both axes.
Mud reached 0.236. Both now measure at most 0.001 in magnitude on interior ground. The two
procedural materials retain their original graphs and images. The Vulkan mineral ground check
exercises both axes on grass, sunken dirt, Mars, volcanic terrain, mud and ash. Restoring the
repeated grass or scorch projection triggered the regression check.

The midnight fungal cup check samples four bearings at each of four zoom levels. The cap
exceeded the stalk by 51 to 118 red levels on an 8-bit scale. Disabling the fitted emission
dropped the difference below the 30-level threshold. A cliff scene with 184 mounted fungi
also supplied 24 matching day and night views of the six largest clusters with hanging strands.

The review includes overhead and oblique views of the natural surfaces, close and distant
plant comparisons, lit and unlit buildings, vehicles, markings, wetlands, ice, lava, geysers and
roads. The eight-bearing plant sweep found no coverage change above 20% at any of the 336 outward
zoom transitions. This measures consistency across levels. It does not imply identical leaf shapes.
Against the previous art, the median footprint for the 93 foliage variants was about 99.7%, with
individual changes from about −10% to +21%. Some building details also differ from the earlier
painted facades. Visual checks cover these scenes and settings. They do not exhaust every board,
GPU, sun angle and camera position.

### Rendering cost

The Vulkan profiler measured two runs in opposite order on an RTX 4070 Laptop GPU, with Material
Maker closed. Each view used 30 warm-up frames and 300 measured frames at 1920 × 1080. Values
are the range of the two median offscreen GPU frame times, in milliseconds. They exclude board
loading, presentation and UI activity. Groves and Hollows are 18 × 18 review boards with nine
types of vegetation and sunken terrain respectively.

| Scene | UI overhead | Updated overhead | UI oblique | Updated oblique |
| --- | ---: | ---: | ---: | ---: |
| Industrial Park | 0.791–0.798 | 0.948–0.956 | 1.495–1.520 | 1.605–1.616 |
| Groves | 1.184–1.201 | 1.447–1.460 | 2.117–2.132 | 2.410–2.418 |
| Hollows | 0.596 | 0.837–0.839 | 0.960 | 1.219–1.221 |

The extra projections increase the cost of the soil pass. Device-local allocations reported by
the profiler were about 237, 316 and 160 MiB on the three updated boards. The 1080p Groves
scene took 5.17–5.24 s to load, compared with 4.41–4.68 s on UI. Industrial Park took
2.62–3.33 s compared with 2.66–2.67 s. Other hardware, cache state, larger scenes and
concurrent workloads can change these numbers.
