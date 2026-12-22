# Classic board materials

[Enhanced](ENHANCED.md) · [Shared](COMMON.md) · [Source register](originals.json) · [Audit](AUDIT.md)

Classic draws a flat hex top with the original tileset. Each cliff wall repeats the corresponding cross-section below the top. Two additional masks darken its upper edge. For bridges, road surfaces, ice and placed objects see [Common](COMMON.md).

The tables cover **12 materials**. Paths are relative to [data/models/board/textures](../../data/models/board/textures/). Each file links to the resource the game reads. Local sources link to the editable graph where one exists.

## terrain/classic

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| concrete | [terrain/classic/concrete.tres](../../data/models/board/textures/terrain/classic/concrete.tres) | [Handmade · Classic](terrain/classic/concrete/concrete.ptex) | Clads the vertical walls of paved columns. |
| dirt | [terrain/classic/dirt.tres](../../data/models/board/textures/terrain/classic/dirt.tres) | [Handmade · Classic](terrain/classic/dirt/dirt.ptex) | Shows cut soil on dirt columns and exposed earth below an incline. |
| fungus | [terrain/classic/fungus.tres](../../data/models/board/textures/terrain/classic/fungus.tres) | [Handmade · Classic](terrain/classic/fungus/fungus.ptex) | Wraps fungal columns in the purple terrain palette. |
| high-incline-dark | [terrain/classic/high-incline-dark.tres](../../data/models/board/textures/terrain/classic/high-incline-dark.tres) | [Handmade · Classic](terrain/classic/high-incline-dark/high-incline-dark.ptex) | Draws the heavier rim of a steep drop or a marked cliff. |
| incline-dark | [terrain/classic/incline-dark.tres](../../data/models/board/textures/terrain/classic/incline-dark.tres) | [Handmade · Classic](terrain/classic/incline-dark/incline-dark.ptex) | Darkens the lip of an ordinary drop in the tile artwork. |
| lunar | [terrain/classic/lunar.tres](../../data/models/board/textures/terrain/classic/lunar.tres) | [Handmade · Classic](terrain/classic/lunar/lunar.ptex) | Covers the vertical regolith wall between lunar hex levels. |
| mars | [terrain/classic/mars.tres](../../data/models/board/textures/terrain/classic/mars.tres) | [Handmade · Classic](terrain/classic/mars/mars.ptex) | Shows the red cross-section of a Martian column. |
| rock | [terrain/classic/rock.tres](../../data/models/board/textures/terrain/classic/rock.tres) | [Handmade · Classic](terrain/classic/rock/rock.ptex) | Exposes grey stone below grassland, tropical and rocky hex tops. It also lines molten pools. |
| sand | [terrain/classic/sand.tres](../../data/models/board/textures/terrain/classic/sand.tres) | [Handmade · Classic](terrain/classic/sand/sand.ptex) | Covers sand and desert drops and the dry edges of Classic waterways. |
| snow | [terrain/classic/snow.tres](../../data/models/board/textures/terrain/classic/snow.tres) | [Handmade · Classic](terrain/classic/snow/snow.ptex) | Covers the vertical cut at the edge of a snowfield. |
| volcano | [terrain/classic/volcano.tres](../../data/models/board/textures/terrain/classic/volcano.tres) | [Handmade · Classic](terrain/classic/volcano/volcano.ptex) | Shows dark volcanic rock below a lava-field hex. |
| water-bed | [terrain/classic/water-bed.tres](../../data/models/board/textures/terrain/classic/water-bed.tres) | [Handmade · Classic](terrain/classic/water-bed/water-bed.ptex) | Lines the recessed bed and bank visible through animated water. |

## Tile artwork and animation

The [Classic tileset](../../data/models/board/classic/tileset/classic.tileset) selects these 326 additional images directly. The [level recipes](../../data/models/board/classic/tileset/levels.json) adjust the colours for elevation. Paths below start in [data/models/board](../../data/models/board/).

<details>
<summary>effects/fire · 2 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| fire | [classic/effects/fire/fire.png](../../data/models/board/classic/effects/fire/fire.png) | Classic tileset · MegaMek | Shows fire or inferno on the tile. |
| inferno | [classic/effects/fire/inferno.png](../../data/models/board/classic/effects/fire/inferno.png) | Classic tileset · MegaMek | Shows fire or inferno on the tile. |

</details>

<details>
<summary>effects/limbs · 4 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| arm1 | [classic/effects/limbs/arm1.png](../../data/models/board/classic/effects/limbs/arm1.png) | Classic tileset · MegaMek | Shows a detached unit limb on the ground. |
| arm2 | [classic/effects/limbs/arm2.png](../../data/models/board/classic/effects/limbs/arm2.png) | Classic tileset · MegaMek | Shows a detached unit limb on the ground. |
| leg1 | [classic/effects/limbs/leg1.png](../../data/models/board/classic/effects/limbs/leg1.png) | Classic tileset · MegaMek | Shows a detached unit limb on the ground. |
| leg2 | [classic/effects/limbs/leg2.png](../../data/models/board/classic/effects/limbs/leg2.png) | Classic tileset · MegaMek | Shows a detached unit limb on the ground. |

</details>

<details>
<summary>effects/smoke · 2 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| heavy_smoke | [classic/effects/smoke/heavy_smoke.png](../../data/models/board/classic/effects/smoke/heavy_smoke.png) | Classic tileset · MegaMek | Layers smoke above the terrain. |
| light_smoke | [classic/effects/smoke/light_smoke.png](../../data/models/board/classic/effects/smoke/light_smoke.png) | Classic tileset · MegaMek | Layers smoke above the terrain. |

</details>

<details>
<summary>scenery/saxarba/misc · 9 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| fortified | [classic/scenery/saxarba/misc/fortified.png](../../data/models/board/classic/scenery/saxarba/misc/fortified.png) | Classic tileset · MegaMek | Depicts fortified directly on the hex. |
| geyser_magma | [classic/scenery/saxarba/misc/geyser_magma.png](../../data/models/board/classic/scenery/saxarba/misc/geyser_magma.png) | Classic tileset · MegaMek | Depicts geyser magma directly on the hex. |
| geyser_water_off | [classic/scenery/saxarba/misc/geyser_water_off.png](../../data/models/board/classic/scenery/saxarba/misc/geyser_water_off.png) | Classic tileset · MegaMek | Depicts geyser water off directly on the hex. |
| geyser_water_on | [classic/scenery/saxarba/misc/geyser_water_on.png](../../data/models/board/classic/scenery/saxarba/misc/geyser_water_on.png) | Classic tileset · MegaMek | Depicts geyser water on directly on the hex. |
| rubble_hardened | [classic/scenery/saxarba/misc/rubble_hardened.png](../../data/models/board/classic/scenery/saxarba/misc/rubble_hardened.png) | Classic tileset · MegaMek | Depicts rubble hardened directly on the hex. |
| rubble_heavy | [classic/scenery/saxarba/misc/rubble_heavy.png](../../data/models/board/classic/scenery/saxarba/misc/rubble_heavy.png) | Classic tileset · MegaMek | Depicts rubble heavy directly on the hex. |
| rubble_light | [classic/scenery/saxarba/misc/rubble_light.png](../../data/models/board/classic/scenery/saxarba/misc/rubble_light.png) | Classic tileset · MegaMek | Depicts rubble light directly on the hex. |
| rubble_medium | [classic/scenery/saxarba/misc/rubble_medium.png](../../data/models/board/classic/scenery/saxarba/misc/rubble_medium.png) | Classic tileset · MegaMek | Depicts rubble medium directly on the hex. |
| rubble_wall | [classic/scenery/saxarba/misc/rubble_wall.png](../../data/models/board/classic/scenery/saxarba/misc/rubble_wall.png) | Classic tileset · MegaMek | Depicts rubble wall directly on the hex. |

</details>

<details>
<summary>scenery/saxarba · 5 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| rubble_hardened_path | [classic/scenery/saxarba/rubble_hardened_path.png](../../data/models/board/classic/scenery/saxarba/rubble_hardened_path.png) | Classic tileset · MegaMek | Depicts rubble hardened path directly on the hex. |
| rubble_heavy_path | [classic/scenery/saxarba/rubble_heavy_path.png](../../data/models/board/classic/scenery/saxarba/rubble_heavy_path.png) | Classic tileset · MegaMek | Depicts rubble heavy path directly on the hex. |
| rubble_light_path | [classic/scenery/saxarba/rubble_light_path.png](../../data/models/board/classic/scenery/saxarba/rubble_light_path.png) | Classic tileset · MegaMek | Depicts rubble light path directly on the hex. |
| rubble_medium_path | [classic/scenery/saxarba/rubble_medium_path.png](../../data/models/board/classic/scenery/saxarba/rubble_medium_path.png) | Classic tileset · MegaMek | Depicts rubble medium path directly on the hex. |
| rubble_wall_path | [classic/scenery/saxarba/rubble_wall_path.png](../../data/models/board/classic/scenery/saxarba/rubble_wall_path.png) | Classic tileset · MegaMek | Depicts rubble wall path directly on the hex. |

</details>

<details>
<summary>terrain/fungus · 2 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| base | [classic/terrain/fungus/base.png](../../data/models/board/classic/terrain/fungus/base.png) | Classic tileset · MegaMek | Draws the base terrain variant. |
| base_low | [classic/terrain/fungus/base_low.png](../../data/models/board/classic/terrain/fungus/base_low.png) | Classic tileset · MegaMek | Draws the base low terrain variant. |

</details>

<details>
<summary>terrain/grass · 8 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| base_grass | [classic/terrain/grass/base_grass.png](../../data/models/board/classic/terrain/grass/base_grass.png) | Classic tileset · MegaMek | Draws the base grass terrain variant. |
| rough_grass_a | [classic/terrain/grass/rough_grass_a.png](../../data/models/board/classic/terrain/grass/rough_grass_a.png) | Classic tileset · MegaMek | Draws the rough grass a terrain variant. |
| rough_grass_b | [classic/terrain/grass/rough_grass_b.png](../../data/models/board/classic/terrain/grass/rough_grass_b.png) | Classic tileset · MegaMek | Draws the rough grass b terrain variant. |
| rough_grass_c | [classic/terrain/grass/rough_grass_c.png](../../data/models/board/classic/terrain/grass/rough_grass_c.png) | Classic tileset · MegaMek | Draws the rough grass c terrain variant. |
| rough_grass_d | [classic/terrain/grass/rough_grass_d.png](../../data/models/board/classic/terrain/grass/rough_grass_d.png) | Classic tileset · MegaMek | Draws the rough grass d terrain variant. |
| snow_light_grass | [classic/terrain/grass/snow_light_grass.png](../../data/models/board/classic/terrain/grass/snow_light_grass.png) | Classic tileset · MegaMek | Draws the snow light grass terrain variant. |
| snow_light_grassb | [classic/terrain/grass/snow_light_grassb.png](../../data/models/board/classic/terrain/grass/snow_light_grassb.png) | Classic tileset · MegaMek | Draws the snow light grassb terrain variant. |
| ultra_rough_grass | [classic/terrain/grass/ultra_rough_grass.png](../../data/models/board/classic/terrain/grass/ultra_rough_grass.png) | Classic tileset · MegaMek | Draws the ultra rough grass terrain variant. |

</details>

<details>
<summary>terrain/ground · 37 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| base_crust | [classic/terrain/ground/base_crust.png](../../data/models/board/classic/terrain/ground/base_crust.png) | Classic tileset · MegaMek | Draws the base crust terrain variant. |
| base_default | [classic/terrain/ground/base_default.png](../../data/models/board/classic/terrain/ground/base_default.png) | Classic tileset · MegaMek | Draws the base default terrain variant. |
| base_impassable | [classic/terrain/ground/base_impassable.png](../../data/models/board/classic/terrain/ground/base_impassable.png) | Classic tileset · MegaMek | Draws the base impassable terrain variant. |
| base_magma_anim | [classic/terrain/ground/base_magma_anim.gif](../../data/models/board/classic/terrain/ground/base_magma_anim.gif) | Classic tileset · MegaMek | Animates molten lava on Classic columns. |
| base_pavement | [classic/terrain/ground/base_pavement.png](../../data/models/board/classic/terrain/ground/base_pavement.png) | Classic tileset · MegaMek | Draws the base pavement terrain variant. |
| base_pavement_urban | [classic/terrain/ground/base_pavement_urban.png](../../data/models/board/classic/terrain/ground/base_pavement_urban.png) | Classic tileset · MegaMek | Draws the base pavement urban terrain variant. |
| base_sand | [classic/terrain/ground/base_sand.png](../../data/models/board/classic/terrain/ground/base_sand.png) | Classic tileset · MegaMek | Draws the base sand terrain variant. |
| base_sand_gray | [classic/terrain/ground/base_sand_gray.png](../../data/models/board/classic/terrain/ground/base_sand_gray.png) | Classic tileset · MegaMek | Draws the base sand gray terrain variant. |
| base_snow_deep | [classic/terrain/ground/base_snow_deep.png](../../data/models/board/classic/terrain/ground/base_snow_deep.png) | Classic tileset · MegaMek | Draws the base snow deep terrain variant. |
| base_snow_light | [classic/terrain/ground/base_snow_light.png](../../data/models/board/classic/terrain/ground/base_snow_light.png) | Classic tileset · MegaMek | Draws the base snow light terrain variant. |
| base_snow_lightb | [classic/terrain/ground/base_snow_lightb.png](../../data/models/board/classic/terrain/ground/base_snow_lightb.png) | Classic tileset · MegaMek | Draws the base snow lightb terrain variant. |
| base_tundra | [classic/terrain/ground/base_tundra.png](../../data/models/board/classic/terrain/ground/base_tundra.png) | Classic tileset · MegaMek | Draws the base tundra terrain variant. |
| deep_mud | [classic/terrain/ground/deep_mud.png](../../data/models/board/classic/terrain/ground/deep_mud.png) | Classic tileset · MegaMek | Draws the deep mud terrain variant. |
| field_a | [classic/terrain/ground/field_a.png](../../data/models/board/classic/terrain/ground/field_a.png) | Classic tileset · MegaMek | Draws the field a terrain variant. |
| field_b | [classic/terrain/ground/field_b.png](../../data/models/board/classic/terrain/ground/field_b.png) | Classic tileset · MegaMek | Draws the field b terrain variant. |
| field_c | [classic/terrain/ground/field_c.png](../../data/models/board/classic/terrain/ground/field_c.png) | Classic tileset · MegaMek | Draws the field c terrain variant. |
| field_d | [classic/terrain/ground/field_d.png](../../data/models/board/classic/terrain/ground/field_d.png) | Classic tileset · MegaMek | Draws the field d terrain variant. |
| field_e | [classic/terrain/ground/field_e.png](../../data/models/board/classic/terrain/ground/field_e.png) | Classic tileset · MegaMek | Draws the field e terrain variant. |
| field_f | [classic/terrain/ground/field_f.png](../../data/models/board/classic/terrain/ground/field_f.png) | Classic tileset · MegaMek | Draws the field f terrain variant. |
| ice | [classic/terrain/ground/ice.png](../../data/models/board/classic/terrain/ground/ice.png) | Classic tileset · MegaMek | Draws the ice terrain variant. |
| metal_deposit_a | [classic/terrain/ground/metal_deposit_a.png](../../data/models/board/classic/terrain/ground/metal_deposit_a.png) | Classic tileset · MegaMek | Draws the metal deposit a terrain variant. |
| metal_deposit_b | [classic/terrain/ground/metal_deposit_b.png](../../data/models/board/classic/terrain/ground/metal_deposit_b.png) | Classic tileset · MegaMek | Draws the metal deposit b terrain variant. |
| metal_deposit_c | [classic/terrain/ground/metal_deposit_c.png](../../data/models/board/classic/terrain/ground/metal_deposit_c.png) | Classic tileset · MegaMek | Draws the metal deposit c terrain variant. |
| mud | [classic/terrain/ground/mud.png](../../data/models/board/classic/terrain/ground/mud.png) | Classic tileset · MegaMek | Draws the mud terrain variant. |
| quicksand_a | [classic/terrain/ground/quicksand_a.png](../../data/models/board/classic/terrain/ground/quicksand_a.png) | Classic tileset · MegaMek | Draws the quicksand a terrain variant. |
| quicksand_b | [classic/terrain/ground/quicksand_b.png](../../data/models/board/classic/terrain/ground/quicksand_b.png) | Classic tileset · MegaMek | Draws the quicksand b terrain variant. |
| quicksand_c | [classic/terrain/ground/quicksand_c.png](../../data/models/board/classic/terrain/ground/quicksand_c.png) | Classic tileset · MegaMek | Draws the quicksand c terrain variant. |
| quicksand_d | [classic/terrain/ground/quicksand_d.png](../../data/models/board/classic/terrain/ground/quicksand_d.png) | Classic tileset · MegaMek | Draws the quicksand d terrain variant. |
| rough_a | [classic/terrain/ground/rough_a.png](../../data/models/board/classic/terrain/ground/rough_a.png) | Classic tileset · MegaMek | Draws the rough a terrain variant. |
| rough_b | [classic/terrain/ground/rough_b.png](../../data/models/board/classic/terrain/ground/rough_b.png) | Classic tileset · MegaMek | Draws the rough b terrain variant. |
| rough_c | [classic/terrain/ground/rough_c.png](../../data/models/board/classic/terrain/ground/rough_c.png) | Classic tileset · MegaMek | Draws the rough c terrain variant. |
| rough_d | [classic/terrain/ground/rough_d.png](../../data/models/board/classic/terrain/ground/rough_d.png) | Classic tileset · MegaMek | Draws the rough d terrain variant. |
| swamp_a | [classic/terrain/ground/swamp_a.png](../../data/models/board/classic/terrain/ground/swamp_a.png) | Classic tileset · MegaMek | Draws the swamp a terrain variant. |
| swamp_b | [classic/terrain/ground/swamp_b.png](../../data/models/board/classic/terrain/ground/swamp_b.png) | Classic tileset · MegaMek | Draws the swamp b terrain variant. |
| swamp_c | [classic/terrain/ground/swamp_c.png](../../data/models/board/classic/terrain/ground/swamp_c.png) | Classic tileset · MegaMek | Draws the swamp c terrain variant. |
| swamp_d | [classic/terrain/ground/swamp_d.png](../../data/models/board/classic/terrain/ground/swamp_d.png) | Classic tileset · MegaMek | Draws the swamp d terrain variant. |
| ultra_rough | [classic/terrain/ground/ultra_rough.png](../../data/models/board/classic/terrain/ground/ultra_rough.png) | Classic tileset · MegaMek | Draws the ultra rough terrain variant. |

</details>

<details>
<summary>terrain/lunar · 22 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| base_lunar | [classic/terrain/lunar/base_lunar.png](../../data/models/board/classic/terrain/lunar/base_lunar.png) | Classic tileset · MegaMek | Draws the base lunar terrain variant. |
| base_lunarb | [classic/terrain/lunar/base_lunarb.png](../../data/models/board/classic/terrain/lunar/base_lunarb.png) | Classic tileset · MegaMek | Draws the base lunarb terrain variant. |
| base_lunarc | [classic/terrain/lunar/base_lunarc.png](../../data/models/board/classic/terrain/lunar/base_lunarc.png) | Classic tileset · MegaMek | Draws the base lunarc terrain variant. |
| base_lunard | [classic/terrain/lunar/base_lunard.png](../../data/models/board/classic/terrain/lunar/base_lunard.png) | Classic tileset · MegaMek | Draws the base lunard terrain variant. |
| base_lunare | [classic/terrain/lunar/base_lunare.png](../../data/models/board/classic/terrain/lunar/base_lunare.png) | Classic tileset · MegaMek | Draws the base lunare terrain variant. |
| base_lunarf | [classic/terrain/lunar/base_lunarf.png](../../data/models/board/classic/terrain/lunar/base_lunarf.png) | Classic tileset · MegaMek | Draws the base lunarf terrain variant. |
| field_lunar_a | [classic/terrain/lunar/field_lunar_a.png](../../data/models/board/classic/terrain/lunar/field_lunar_a.png) | Classic tileset · MegaMek | Draws the field lunar a terrain variant. |
| field_lunar_b | [classic/terrain/lunar/field_lunar_b.png](../../data/models/board/classic/terrain/lunar/field_lunar_b.png) | Classic tileset · MegaMek | Draws the field lunar b terrain variant. |
| field_lunar_c | [classic/terrain/lunar/field_lunar_c.png](../../data/models/board/classic/terrain/lunar/field_lunar_c.png) | Classic tileset · MegaMek | Draws the field lunar c terrain variant. |
| quicksand_lunar_a | [classic/terrain/lunar/quicksand_lunar_a.png](../../data/models/board/classic/terrain/lunar/quicksand_lunar_a.png) | Classic tileset · MegaMek | Draws the quicksand lunar a terrain variant. |
| quicksand_lunar_b | [classic/terrain/lunar/quicksand_lunar_b.png](../../data/models/board/classic/terrain/lunar/quicksand_lunar_b.png) | Classic tileset · MegaMek | Draws the quicksand lunar b terrain variant. |
| quicksand_lunar_c | [classic/terrain/lunar/quicksand_lunar_c.png](../../data/models/board/classic/terrain/lunar/quicksand_lunar_c.png) | Classic tileset · MegaMek | Draws the quicksand lunar c terrain variant. |
| quicksand_lunar_d | [classic/terrain/lunar/quicksand_lunar_d.png](../../data/models/board/classic/terrain/lunar/quicksand_lunar_d.png) | Classic tileset · MegaMek | Draws the quicksand lunar d terrain variant. |
| rough_lunar_a | [classic/terrain/lunar/rough_lunar_a.png](../../data/models/board/classic/terrain/lunar/rough_lunar_a.png) | Classic tileset · MegaMek | Draws the rough lunar a terrain variant. |
| rough_lunar_b | [classic/terrain/lunar/rough_lunar_b.png](../../data/models/board/classic/terrain/lunar/rough_lunar_b.png) | Classic tileset · MegaMek | Draws the rough lunar b terrain variant. |
| rough_lunar_c | [classic/terrain/lunar/rough_lunar_c.png](../../data/models/board/classic/terrain/lunar/rough_lunar_c.png) | Classic tileset · MegaMek | Draws the rough lunar c terrain variant. |
| rough_lunar_d | [classic/terrain/lunar/rough_lunar_d.png](../../data/models/board/classic/terrain/lunar/rough_lunar_d.png) | Classic tileset · MegaMek | Draws the rough lunar d terrain variant. |
| swamp_lunar_a | [classic/terrain/lunar/swamp_lunar_a.png](../../data/models/board/classic/terrain/lunar/swamp_lunar_a.png) | Classic tileset · MegaMek | Draws the swamp lunar a terrain variant. |
| swamp_lunar_b | [classic/terrain/lunar/swamp_lunar_b.png](../../data/models/board/classic/terrain/lunar/swamp_lunar_b.png) | Classic tileset · MegaMek | Draws the swamp lunar b terrain variant. |
| swamp_lunar_c | [classic/terrain/lunar/swamp_lunar_c.png](../../data/models/board/classic/terrain/lunar/swamp_lunar_c.png) | Classic tileset · MegaMek | Draws the swamp lunar c terrain variant. |
| swamp_lunar_d | [classic/terrain/lunar/swamp_lunar_d.png](../../data/models/board/classic/terrain/lunar/swamp_lunar_d.png) | Classic tileset · MegaMek | Draws the swamp lunar d terrain variant. |
| ultra_rough_lunar | [classic/terrain/lunar/ultra_rough_lunar.png](../../data/models/board/classic/terrain/lunar/ultra_rough_lunar.png) | Classic tileset · MegaMek | Draws the ultra rough lunar terrain variant. |

</details>

<details>
<summary>terrain/mars · 14 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| base_mars | [classic/terrain/mars/base_mars.png](../../data/models/board/classic/terrain/mars/base_mars.png) | Classic tileset · MegaMek | Draws the base mars terrain variant. |
| quicksand_mars_a | [classic/terrain/mars/quicksand_mars_a.png](../../data/models/board/classic/terrain/mars/quicksand_mars_a.png) | Classic tileset · MegaMek | Draws the quicksand mars a terrain variant. |
| quicksand_mars_b | [classic/terrain/mars/quicksand_mars_b.png](../../data/models/board/classic/terrain/mars/quicksand_mars_b.png) | Classic tileset · MegaMek | Draws the quicksand mars b terrain variant. |
| quicksand_mars_c | [classic/terrain/mars/quicksand_mars_c.png](../../data/models/board/classic/terrain/mars/quicksand_mars_c.png) | Classic tileset · MegaMek | Draws the quicksand mars c terrain variant. |
| quicksand_mars_d | [classic/terrain/mars/quicksand_mars_d.png](../../data/models/board/classic/terrain/mars/quicksand_mars_d.png) | Classic tileset · MegaMek | Draws the quicksand mars d terrain variant. |
| rough_mars_a | [classic/terrain/mars/rough_mars_a.png](../../data/models/board/classic/terrain/mars/rough_mars_a.png) | Classic tileset · MegaMek | Draws the rough mars a terrain variant. |
| rough_mars_b | [classic/terrain/mars/rough_mars_b.png](../../data/models/board/classic/terrain/mars/rough_mars_b.png) | Classic tileset · MegaMek | Draws the rough mars b terrain variant. |
| rough_mars_c | [classic/terrain/mars/rough_mars_c.png](../../data/models/board/classic/terrain/mars/rough_mars_c.png) | Classic tileset · MegaMek | Draws the rough mars c terrain variant. |
| rough_mars_d | [classic/terrain/mars/rough_mars_d.png](../../data/models/board/classic/terrain/mars/rough_mars_d.png) | Classic tileset · MegaMek | Draws the rough mars d terrain variant. |
| swamp_mars_a | [classic/terrain/mars/swamp_mars_a.png](../../data/models/board/classic/terrain/mars/swamp_mars_a.png) | Classic tileset · MegaMek | Draws the swamp mars a terrain variant. |
| swamp_mars_b | [classic/terrain/mars/swamp_mars_b.png](../../data/models/board/classic/terrain/mars/swamp_mars_b.png) | Classic tileset · MegaMek | Draws the swamp mars b terrain variant. |
| swamp_mars_c | [classic/terrain/mars/swamp_mars_c.png](../../data/models/board/classic/terrain/mars/swamp_mars_c.png) | Classic tileset · MegaMek | Draws the swamp mars c terrain variant. |
| swamp_mars_d | [classic/terrain/mars/swamp_mars_d.png](../../data/models/board/classic/terrain/mars/swamp_mars_d.png) | Classic tileset · MegaMek | Draws the swamp mars d terrain variant. |
| ultra_rough_mars | [classic/terrain/mars/ultra_rough_mars.png](../../data/models/board/classic/terrain/mars/ultra_rough_mars.png) | Classic tileset · MegaMek | Draws the ultra rough mars terrain variant. |

</details>

<details>
<summary>terrain/pavement · 2 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| Pavement00 | [classic/terrain/pavement/Pavement00.png](../../data/models/board/classic/terrain/pavement/Pavement00.png) | Classic tileset · MegaMek | Fills the paved hex top. |
| SaxStd_1 | [classic/terrain/pavement/SaxStd_1.png](../../data/models/board/classic/terrain/pavement/SaxStd_1.png) | Classic tileset · MegaMek | Fills the paved hex top. |

</details>

<details>
<summary>terrain/sky · 1 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| sky | [classic/terrain/sky/sky.png](../../data/models/board/classic/terrain/sky/sky.png) | Classic tileset · MegaMek | Shows the sky behind elevated play. |

</details>

<details>
<summary>terrain/transitions · 25 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| Mars_Transition_B_10 | [classic/terrain/transitions/Mars_Transition_B_10.png](../../data/models/board/classic/terrain/transitions/Mars_Transition_B_10.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Mars_Transition_B_11 | [classic/terrain/transitions/Mars_Transition_B_11.png](../../data/models/board/classic/terrain/transitions/Mars_Transition_B_11.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Mars_Transition_B_12 | [classic/terrain/transitions/Mars_Transition_B_12.png](../../data/models/board/classic/terrain/transitions/Mars_Transition_B_12.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Mars_Transition_B_13 | [classic/terrain/transitions/Mars_Transition_B_13.png](../../data/models/board/classic/terrain/transitions/Mars_Transition_B_13.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Mars_Transition_B_9 | [classic/terrain/transitions/Mars_Transition_B_9.png](../../data/models/board/classic/terrain/transitions/Mars_Transition_B_9.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Moon_Transition_49 | [classic/terrain/transitions/Moon_Transition_49.png](../../data/models/board/classic/terrain/transitions/Moon_Transition_49.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Moon_Transition_50 | [classic/terrain/transitions/Moon_Transition_50.png](../../data/models/board/classic/terrain/transitions/Moon_Transition_50.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Moon_Transition_51 | [classic/terrain/transitions/Moon_Transition_51.png](../../data/models/board/classic/terrain/transitions/Moon_Transition_51.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Moon_Transition_52 | [classic/terrain/transitions/Moon_Transition_52.png](../../data/models/board/classic/terrain/transitions/Moon_Transition_52.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| Moon_Transition_53 | [classic/terrain/transitions/Moon_Transition_53.png](../../data/models/board/classic/terrain/transitions/Moon_Transition_53.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toDesert_100 | [classic/terrain/transitions/toDesert_100.png](../../data/models/board/classic/terrain/transitions/toDesert_100.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toDesert_20 | [classic/terrain/transitions/toDesert_20.png](../../data/models/board/classic/terrain/transitions/toDesert_20.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toDesert_40 | [classic/terrain/transitions/toDesert_40.png](../../data/models/board/classic/terrain/transitions/toDesert_40.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toDesert_60 | [classic/terrain/transitions/toDesert_60.png](../../data/models/board/classic/terrain/transitions/toDesert_60.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toDesert_80 | [classic/terrain/transitions/toDesert_80.png](../../data/models/board/classic/terrain/transitions/toDesert_80.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toGrass_100 | [classic/terrain/transitions/toGrass_100.png](../../data/models/board/classic/terrain/transitions/toGrass_100.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toGrass_20 | [classic/terrain/transitions/toGrass_20.png](../../data/models/board/classic/terrain/transitions/toGrass_20.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toGrass_40 | [classic/terrain/transitions/toGrass_40.png](../../data/models/board/classic/terrain/transitions/toGrass_40.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toGrass_60 | [classic/terrain/transitions/toGrass_60.png](../../data/models/board/classic/terrain/transitions/toGrass_60.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toGrass_80 | [classic/terrain/transitions/toGrass_80.png](../../data/models/board/classic/terrain/transitions/toGrass_80.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toTropical_100 | [classic/terrain/transitions/toTropical_100.png](../../data/models/board/classic/terrain/transitions/toTropical_100.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toTropical_20 | [classic/terrain/transitions/toTropical_20.png](../../data/models/board/classic/terrain/transitions/toTropical_20.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toTropical_40 | [classic/terrain/transitions/toTropical_40.png](../../data/models/board/classic/terrain/transitions/toTropical_40.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toTropical_60 | [classic/terrain/transitions/toTropical_60.png](../../data/models/board/classic/terrain/transitions/toTropical_60.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |
| toTropical_80 | [classic/terrain/transitions/toTropical_80.png](../../data/models/board/classic/terrain/transitions/toTropical_80.png) | Classic tileset · MegaMek | Blends neighbouring terrain palettes along the hex edge. |

</details>

<details>
<summary>terrain/tropical · 1 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| base_tropical | [classic/terrain/tropical/base_tropical.png](../../data/models/board/classic/terrain/tropical/base_tropical.png) | Classic tileset · MegaMek | Draws the base tropical terrain variant. |

</details>

<details>
<summary>terrain/ultra-sublevel · 1 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| ultra_sublevel | [classic/terrain/ultra-sublevel/ultra_sublevel.png](../../data/models/board/classic/terrain/ultra-sublevel/ultra_sublevel.png) | Classic tileset · MegaMek | Marks the bottom of an ultra-sublevel hex. |

</details>

<details>
<summary>terrain/ulysses/rough · 4 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| Rough-Fluff-BurnedFelledWoods1 | [classic/terrain/ulysses/rough/Rough-Fluff-BurnedFelledWoods1.png](../../data/models/board/classic/terrain/ulysses/rough/Rough-Fluff-BurnedFelledWoods1.png) | Classic tileset · MegaMek | Shows cleared or fire-damaged woodland. |
| Rough-Fluff-BurnedFelledWoods2 | [classic/terrain/ulysses/rough/Rough-Fluff-BurnedFelledWoods2.png](../../data/models/board/classic/terrain/ulysses/rough/Rough-Fluff-BurnedFelledWoods2.png) | Classic tileset · MegaMek | Shows cleared or fire-damaged woodland. |
| Rough-Fluff-BurnedFelledWoods3 | [classic/terrain/ulysses/rough/Rough-Fluff-BurnedFelledWoods3.png](../../data/models/board/classic/terrain/ulysses/rough/Rough-Fluff-BurnedFelledWoods3.png) | Classic tileset · MegaMek | Shows cleared or fire-damaged woodland. |
| Rough-Fluff-DragonsTeeth | [classic/terrain/ulysses/rough/Rough-Fluff-DragonsTeeth.png](../../data/models/board/classic/terrain/ulysses/rough/Rough-Fluff-DragonsTeeth.png) | Classic tileset · MegaMek | Shows cleared or fire-damaged woodland. |

</details>

<details>
<summary>terrain/volcano · 17 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| base_volcano | [classic/terrain/volcano/base_volcano.png](../../data/models/board/classic/terrain/volcano/base_volcano.png) | Classic tileset · MegaMek | Draws the base volcano terrain variant. |
| field_volcano_a | [classic/terrain/volcano/field_volcano_a.png](../../data/models/board/classic/terrain/volcano/field_volcano_a.png) | Classic tileset · MegaMek | Draws the field volcano a terrain variant. |
| field_volcano_b | [classic/terrain/volcano/field_volcano_b.png](../../data/models/board/classic/terrain/volcano/field_volcano_b.png) | Classic tileset · MegaMek | Draws the field volcano b terrain variant. |
| field_volcano_c | [classic/terrain/volcano/field_volcano_c.png](../../data/models/board/classic/terrain/volcano/field_volcano_c.png) | Classic tileset · MegaMek | Draws the field volcano c terrain variant. |
| quicksand_volcano_a | [classic/terrain/volcano/quicksand_volcano_a.png](../../data/models/board/classic/terrain/volcano/quicksand_volcano_a.png) | Classic tileset · MegaMek | Draws the quicksand volcano a terrain variant. |
| quicksand_volcano_b | [classic/terrain/volcano/quicksand_volcano_b.png](../../data/models/board/classic/terrain/volcano/quicksand_volcano_b.png) | Classic tileset · MegaMek | Draws the quicksand volcano b terrain variant. |
| quicksand_volcano_c | [classic/terrain/volcano/quicksand_volcano_c.png](../../data/models/board/classic/terrain/volcano/quicksand_volcano_c.png) | Classic tileset · MegaMek | Draws the quicksand volcano c terrain variant. |
| quicksand_volcano_d | [classic/terrain/volcano/quicksand_volcano_d.png](../../data/models/board/classic/terrain/volcano/quicksand_volcano_d.png) | Classic tileset · MegaMek | Draws the quicksand volcano d terrain variant. |
| rough_volcano_a | [classic/terrain/volcano/rough_volcano_a.png](../../data/models/board/classic/terrain/volcano/rough_volcano_a.png) | Classic tileset · MegaMek | Draws the rough volcano a terrain variant. |
| rough_volcano_b | [classic/terrain/volcano/rough_volcano_b.png](../../data/models/board/classic/terrain/volcano/rough_volcano_b.png) | Classic tileset · MegaMek | Draws the rough volcano b terrain variant. |
| rough_volcano_c | [classic/terrain/volcano/rough_volcano_c.png](../../data/models/board/classic/terrain/volcano/rough_volcano_c.png) | Classic tileset · MegaMek | Draws the rough volcano c terrain variant. |
| rough_volcano_d | [classic/terrain/volcano/rough_volcano_d.png](../../data/models/board/classic/terrain/volcano/rough_volcano_d.png) | Classic tileset · MegaMek | Draws the rough volcano d terrain variant. |
| swamp_volcano_a | [classic/terrain/volcano/swamp_volcano_a.png](../../data/models/board/classic/terrain/volcano/swamp_volcano_a.png) | Classic tileset · MegaMek | Draws the swamp volcano a terrain variant. |
| swamp_volcano_b | [classic/terrain/volcano/swamp_volcano_b.png](../../data/models/board/classic/terrain/volcano/swamp_volcano_b.png) | Classic tileset · MegaMek | Draws the swamp volcano b terrain variant. |
| swamp_volcano_c | [classic/terrain/volcano/swamp_volcano_c.png](../../data/models/board/classic/terrain/volcano/swamp_volcano_c.png) | Classic tileset · MegaMek | Draws the swamp volcano c terrain variant. |
| swamp_volcano_d | [classic/terrain/volcano/swamp_volcano_d.png](../../data/models/board/classic/terrain/volcano/swamp_volcano_d.png) | Classic tileset · MegaMek | Draws the swamp volcano d terrain variant. |
| ultra_rough_volcano | [classic/terrain/volcano/ultra_rough_volcano.png](../../data/models/board/classic/terrain/volcano/ultra_rough_volcano.png) | Classic tileset · MegaMek | Draws the ultra rough volcano terrain variant. |

</details>

<details>
<summary>terrain/water · 7 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| anim_water_0 | [classic/terrain/water/anim_water_0.gif](../../data/models/board/classic/terrain/water/anim_water_0.gif) | Classic tileset · MegaMek | Animates the water depth variant 0. |
| anim_water_1 | [classic/terrain/water/anim_water_1.gif](../../data/models/board/classic/terrain/water/anim_water_1.gif) | Classic tileset · MegaMek | Animates the water depth variant 1. |
| anim_water_2 | [classic/terrain/water/anim_water_2.gif](../../data/models/board/classic/terrain/water/anim_water_2.gif) | Classic tileset · MegaMek | Animates the water depth variant 2. |
| anim_water_3 | [classic/terrain/water/anim_water_3.gif](../../data/models/board/classic/terrain/water/anim_water_3.gif) | Classic tileset · MegaMek | Animates the water depth variant 3. |
| anim_water_4 | [classic/terrain/water/anim_water_4.gif](../../data/models/board/classic/terrain/water/anim_water_4.gif) | Classic tileset · MegaMek | Animates the water depth variant 4. |
| rapids_anim | [classic/terrain/water/rapids_anim.gif](../../data/models/board/classic/terrain/water/rapids_anim.gif) | Classic tileset · MegaMek | Animates fast water and rapids. |
| torrent_anim | [classic/terrain/water/torrent_anim.gif](../../data/models/board/classic/terrain/water/torrent_anim.gif) | Classic tileset · MegaMek | Animates fast water and rapids. |

</details>

<details>
<summary>tileset · 1 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| blank | [classic/tileset/blank.png](../../data/models/board/classic/tileset/blank.png) | Classic tileset · MegaMek | Leaves the tile transparent when another layer supplies the visible art. |

</details>

<details>
<summary>vegetation/foliage · 12 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| grass_lvl1fol01 | [classic/vegetation/foliage/grass_lvl1fol01.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1fol01.png) | Classic tileset · MegaMek | Layers grass lvl1fol01 over the foliage tile. |
| grass_lvl1fol02 | [classic/vegetation/foliage/grass_lvl1fol02.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1fol02.png) | Classic tileset · MegaMek | Layers grass lvl1fol02 over the foliage tile. |
| grass_lvl1fol03 | [classic/vegetation/foliage/grass_lvl1fol03.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1fol03.png) | Classic tileset · MegaMek | Layers grass lvl1fol03 over the foliage tile. |
| grass_lvl1fol04 | [classic/vegetation/foliage/grass_lvl1fol04.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1fol04.png) | Classic tileset · MegaMek | Layers grass lvl1fol04 over the foliage tile. |
| grass_lvl1fol05 | [classic/vegetation/foliage/grass_lvl1fol05.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1fol05.png) | Classic tileset · MegaMek | Layers grass lvl1fol05 over the foliage tile. |
| grass_lvl1fol06 | [classic/vegetation/foliage/grass_lvl1fol06.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1fol06.png) | Classic tileset · MegaMek | Layers grass lvl1fol06 over the foliage tile. |
| grass_lvl1hfol01 | [classic/vegetation/foliage/grass_lvl1hfol01.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1hfol01.png) | Classic tileset · MegaMek | Layers grass lvl1hfol01 over the foliage tile. |
| grass_lvl1hfol02 | [classic/vegetation/foliage/grass_lvl1hfol02.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1hfol02.png) | Classic tileset · MegaMek | Layers grass lvl1hfol02 over the foliage tile. |
| grass_lvl1hfol03 | [classic/vegetation/foliage/grass_lvl1hfol03.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1hfol03.png) | Classic tileset · MegaMek | Layers grass lvl1hfol03 over the foliage tile. |
| grass_lvl1hfol04 | [classic/vegetation/foliage/grass_lvl1hfol04.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1hfol04.png) | Classic tileset · MegaMek | Layers grass lvl1hfol04 over the foliage tile. |
| grass_lvl1hfol05 | [classic/vegetation/foliage/grass_lvl1hfol05.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1hfol05.png) | Classic tileset · MegaMek | Layers grass lvl1hfol05 over the foliage tile. |
| grass_lvl1hfol06 | [classic/vegetation/foliage/grass_lvl1hfol06.png](../../data/models/board/classic/vegetation/foliage/grass_lvl1hfol06.png) | Classic tileset · MegaMek | Layers grass lvl1hfol06 over the foliage tile. |

</details>

<details>
<summary>vegetation/fungus · 9 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| hvywoods_a | [classic/vegetation/fungus/hvywoods_a.png](../../data/models/board/classic/vegetation/fungus/hvywoods_a.png) | Classic tileset · MegaMek | Layers hvywoods a over the fungus tile. |
| hvywoods_b | [classic/vegetation/fungus/hvywoods_b.png](../../data/models/board/classic/vegetation/fungus/hvywoods_b.png) | Classic tileset · MegaMek | Layers hvywoods b over the fungus tile. |
| hvywoods_c | [classic/vegetation/fungus/hvywoods_c.png](../../data/models/board/classic/vegetation/fungus/hvywoods_c.png) | Classic tileset · MegaMek | Layers hvywoods c over the fungus tile. |
| hvywoods_d | [classic/vegetation/fungus/hvywoods_d.png](../../data/models/board/classic/vegetation/fungus/hvywoods_d.png) | Classic tileset · MegaMek | Layers hvywoods d over the fungus tile. |
| lightwoods_a | [classic/vegetation/fungus/lightwoods_a.png](../../data/models/board/classic/vegetation/fungus/lightwoods_a.png) | Classic tileset · MegaMek | Layers lightwoods a over the fungus tile. |
| lightwoods_b | [classic/vegetation/fungus/lightwoods_b.png](../../data/models/board/classic/vegetation/fungus/lightwoods_b.png) | Classic tileset · MegaMek | Layers lightwoods b over the fungus tile. |
| lightwoods_c | [classic/vegetation/fungus/lightwoods_c.png](../../data/models/board/classic/vegetation/fungus/lightwoods_c.png) | Classic tileset · MegaMek | Layers lightwoods c over the fungus tile. |
| lightwoods_d | [classic/vegetation/fungus/lightwoods_d.png](../../data/models/board/classic/vegetation/fungus/lightwoods_d.png) | Classic tileset · MegaMek | Layers lightwoods d over the fungus tile. |
| ultwoods | [classic/vegetation/fungus/ultwoods.png](../../data/models/board/classic/vegetation/fungus/ultwoods.png) | Classic tileset · MegaMek | Layers ultwoods over the fungus tile. |

</details>

<details>
<summary>vegetation/grass · 12 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| orchard_grass | [classic/vegetation/grass/orchard_grass.png](../../data/models/board/classic/vegetation/grass/orchard_grass.png) | Classic tileset · MegaMek | Layers orchard grass over the grass tile. |
| woods_heavy_grass_a | [classic/vegetation/grass/woods_heavy_grass_a.png](../../data/models/board/classic/vegetation/grass/woods_heavy_grass_a.png) | Classic tileset · MegaMek | Layers woods heavy grass a over the grass tile. |
| woods_heavy_grass_b | [classic/vegetation/grass/woods_heavy_grass_b.png](../../data/models/board/classic/vegetation/grass/woods_heavy_grass_b.png) | Classic tileset · MegaMek | Layers woods heavy grass b over the grass tile. |
| woods_heavy_grass_c | [classic/vegetation/grass/woods_heavy_grass_c.png](../../data/models/board/classic/vegetation/grass/woods_heavy_grass_c.png) | Classic tileset · MegaMek | Layers woods heavy grass c over the grass tile. |
| woods_heavy_grass_d | [classic/vegetation/grass/woods_heavy_grass_d.png](../../data/models/board/classic/vegetation/grass/woods_heavy_grass_d.png) | Classic tileset · MegaMek | Layers woods heavy grass d over the grass tile. |
| woods_light_grass_a | [classic/vegetation/grass/woods_light_grass_a.png](../../data/models/board/classic/vegetation/grass/woods_light_grass_a.png) | Classic tileset · MegaMek | Layers woods light grass a over the grass tile. |
| woods_light_grass_b | [classic/vegetation/grass/woods_light_grass_b.png](../../data/models/board/classic/vegetation/grass/woods_light_grass_b.png) | Classic tileset · MegaMek | Layers woods light grass b over the grass tile. |
| woods_light_grass_c | [classic/vegetation/grass/woods_light_grass_c.png](../../data/models/board/classic/vegetation/grass/woods_light_grass_c.png) | Classic tileset · MegaMek | Layers woods light grass c over the grass tile. |
| woods_light_grass_d | [classic/vegetation/grass/woods_light_grass_d.png](../../data/models/board/classic/vegetation/grass/woods_light_grass_d.png) | Classic tileset · MegaMek | Layers woods light grass d over the grass tile. |
| woods_light_grass_e | [classic/vegetation/grass/woods_light_grass_e.png](../../data/models/board/classic/vegetation/grass/woods_light_grass_e.png) | Classic tileset · MegaMek | Layers woods light grass e over the grass tile. |
| woods_light_grass_f | [classic/vegetation/grass/woods_light_grass_f.png](../../data/models/board/classic/vegetation/grass/woods_light_grass_f.png) | Classic tileset · MegaMek | Layers woods light grass f over the grass tile. |
| woods_ultra_grass | [classic/vegetation/grass/woods_ultra_grass.png](../../data/models/board/classic/vegetation/grass/woods_ultra_grass.png) | Classic tileset · MegaMek | Layers woods ultra grass over the grass tile. |

</details>

<details>
<summary>vegetation/lunar · 23 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| jungle_heavy_lunar_a | [classic/vegetation/lunar/jungle_heavy_lunar_a.png](../../data/models/board/classic/vegetation/lunar/jungle_heavy_lunar_a.png) | Classic tileset · MegaMek | Layers jungle heavy lunar a over the lunar tile. |
| jungle_heavy_lunar_b | [classic/vegetation/lunar/jungle_heavy_lunar_b.png](../../data/models/board/classic/vegetation/lunar/jungle_heavy_lunar_b.png) | Classic tileset · MegaMek | Layers jungle heavy lunar b over the lunar tile. |
| jungle_heavy_lunar_c | [classic/vegetation/lunar/jungle_heavy_lunar_c.png](../../data/models/board/classic/vegetation/lunar/jungle_heavy_lunar_c.png) | Classic tileset · MegaMek | Layers jungle heavy lunar c over the lunar tile. |
| jungle_heavy_lunar_d | [classic/vegetation/lunar/jungle_heavy_lunar_d.png](../../data/models/board/classic/vegetation/lunar/jungle_heavy_lunar_d.png) | Classic tileset · MegaMek | Layers jungle heavy lunar d over the lunar tile. |
| jungle_light_lunar_a | [classic/vegetation/lunar/jungle_light_lunar_a.png](../../data/models/board/classic/vegetation/lunar/jungle_light_lunar_a.png) | Classic tileset · MegaMek | Layers jungle light lunar a over the lunar tile. |
| jungle_light_lunar_b | [classic/vegetation/lunar/jungle_light_lunar_b.png](../../data/models/board/classic/vegetation/lunar/jungle_light_lunar_b.png) | Classic tileset · MegaMek | Layers jungle light lunar b over the lunar tile. |
| jungle_light_lunar_c | [classic/vegetation/lunar/jungle_light_lunar_c.png](../../data/models/board/classic/vegetation/lunar/jungle_light_lunar_c.png) | Classic tileset · MegaMek | Layers jungle light lunar c over the lunar tile. |
| jungle_light_lunar_d | [classic/vegetation/lunar/jungle_light_lunar_d.png](../../data/models/board/classic/vegetation/lunar/jungle_light_lunar_d.png) | Classic tileset · MegaMek | Layers jungle light lunar d over the lunar tile. |
| jungle_light_lunar_e | [classic/vegetation/lunar/jungle_light_lunar_e.png](../../data/models/board/classic/vegetation/lunar/jungle_light_lunar_e.png) | Classic tileset · MegaMek | Layers jungle light lunar e over the lunar tile. |
| jungle_light_lunar_f | [classic/vegetation/lunar/jungle_light_lunar_f.png](../../data/models/board/classic/vegetation/lunar/jungle_light_lunar_f.png) | Classic tileset · MegaMek | Layers jungle light lunar f over the lunar tile. |
| jungle_ultra_lunar | [classic/vegetation/lunar/jungle_ultra_lunar.png](../../data/models/board/classic/vegetation/lunar/jungle_ultra_lunar.png) | Classic tileset · MegaMek | Layers jungle ultra lunar over the lunar tile. |
| orchard_lunar | [classic/vegetation/lunar/orchard_lunar.png](../../data/models/board/classic/vegetation/lunar/orchard_lunar.png) | Classic tileset · MegaMek | Layers orchard lunar over the lunar tile. |
| woods_heavy_lunar_a | [classic/vegetation/lunar/woods_heavy_lunar_a.png](../../data/models/board/classic/vegetation/lunar/woods_heavy_lunar_a.png) | Classic tileset · MegaMek | Layers woods heavy lunar a over the lunar tile. |
| woods_heavy_lunar_b | [classic/vegetation/lunar/woods_heavy_lunar_b.png](../../data/models/board/classic/vegetation/lunar/woods_heavy_lunar_b.png) | Classic tileset · MegaMek | Layers woods heavy lunar b over the lunar tile. |
| woods_heavy_lunar_c | [classic/vegetation/lunar/woods_heavy_lunar_c.png](../../data/models/board/classic/vegetation/lunar/woods_heavy_lunar_c.png) | Classic tileset · MegaMek | Layers woods heavy lunar c over the lunar tile. |
| woods_heavy_lunar_d | [classic/vegetation/lunar/woods_heavy_lunar_d.png](../../data/models/board/classic/vegetation/lunar/woods_heavy_lunar_d.png) | Classic tileset · MegaMek | Layers woods heavy lunar d over the lunar tile. |
| woods_light_lunar_a | [classic/vegetation/lunar/woods_light_lunar_a.png](../../data/models/board/classic/vegetation/lunar/woods_light_lunar_a.png) | Classic tileset · MegaMek | Layers woods light lunar a over the lunar tile. |
| woods_light_lunar_b | [classic/vegetation/lunar/woods_light_lunar_b.png](../../data/models/board/classic/vegetation/lunar/woods_light_lunar_b.png) | Classic tileset · MegaMek | Layers woods light lunar b over the lunar tile. |
| woods_light_lunar_c | [classic/vegetation/lunar/woods_light_lunar_c.png](../../data/models/board/classic/vegetation/lunar/woods_light_lunar_c.png) | Classic tileset · MegaMek | Layers woods light lunar c over the lunar tile. |
| woods_light_lunar_d | [classic/vegetation/lunar/woods_light_lunar_d.png](../../data/models/board/classic/vegetation/lunar/woods_light_lunar_d.png) | Classic tileset · MegaMek | Layers woods light lunar d over the lunar tile. |
| woods_light_lunar_e | [classic/vegetation/lunar/woods_light_lunar_e.png](../../data/models/board/classic/vegetation/lunar/woods_light_lunar_e.png) | Classic tileset · MegaMek | Layers woods light lunar e over the lunar tile. |
| woods_light_lunar_f | [classic/vegetation/lunar/woods_light_lunar_f.png](../../data/models/board/classic/vegetation/lunar/woods_light_lunar_f.png) | Classic tileset · MegaMek | Layers woods light lunar f over the lunar tile. |
| woods_ultra_lunar | [classic/vegetation/lunar/woods_ultra_lunar.png](../../data/models/board/classic/vegetation/lunar/woods_ultra_lunar.png) | Classic tileset · MegaMek | Layers woods ultra lunar over the lunar tile. |

</details>

<details>
<summary>vegetation/mars · 12 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| orchard_mars | [classic/vegetation/mars/orchard_mars.png](../../data/models/board/classic/vegetation/mars/orchard_mars.png) | Classic tileset · MegaMek | Layers orchard mars over the mars tile. |
| woods_heavy_mars_a | [classic/vegetation/mars/woods_heavy_mars_a.png](../../data/models/board/classic/vegetation/mars/woods_heavy_mars_a.png) | Classic tileset · MegaMek | Layers woods heavy mars a over the mars tile. |
| woods_heavy_mars_b | [classic/vegetation/mars/woods_heavy_mars_b.png](../../data/models/board/classic/vegetation/mars/woods_heavy_mars_b.png) | Classic tileset · MegaMek | Layers woods heavy mars b over the mars tile. |
| woods_heavy_mars_c | [classic/vegetation/mars/woods_heavy_mars_c.png](../../data/models/board/classic/vegetation/mars/woods_heavy_mars_c.png) | Classic tileset · MegaMek | Layers woods heavy mars c over the mars tile. |
| woods_heavy_mars_d | [classic/vegetation/mars/woods_heavy_mars_d.png](../../data/models/board/classic/vegetation/mars/woods_heavy_mars_d.png) | Classic tileset · MegaMek | Layers woods heavy mars d over the mars tile. |
| woods_light_mars_a | [classic/vegetation/mars/woods_light_mars_a.png](../../data/models/board/classic/vegetation/mars/woods_light_mars_a.png) | Classic tileset · MegaMek | Layers woods light mars a over the mars tile. |
| woods_light_mars_b | [classic/vegetation/mars/woods_light_mars_b.png](../../data/models/board/classic/vegetation/mars/woods_light_mars_b.png) | Classic tileset · MegaMek | Layers woods light mars b over the mars tile. |
| woods_light_mars_c | [classic/vegetation/mars/woods_light_mars_c.png](../../data/models/board/classic/vegetation/mars/woods_light_mars_c.png) | Classic tileset · MegaMek | Layers woods light mars c over the mars tile. |
| woods_light_mars_d | [classic/vegetation/mars/woods_light_mars_d.png](../../data/models/board/classic/vegetation/mars/woods_light_mars_d.png) | Classic tileset · MegaMek | Layers woods light mars d over the mars tile. |
| woods_light_mars_e | [classic/vegetation/mars/woods_light_mars_e.png](../../data/models/board/classic/vegetation/mars/woods_light_mars_e.png) | Classic tileset · MegaMek | Layers woods light mars e over the mars tile. |
| woods_light_mars_f | [classic/vegetation/mars/woods_light_mars_f.png](../../data/models/board/classic/vegetation/mars/woods_light_mars_f.png) | Classic tileset · MegaMek | Layers woods light mars f over the mars tile. |
| woods_ultra_mars | [classic/vegetation/mars/woods_ultra_mars.png](../../data/models/board/classic/vegetation/mars/woods_ultra_mars.png) | Classic tileset · MegaMek | Layers woods ultra mars over the mars tile. |

</details>

<details>
<summary>vegetation/snow · 24 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| orchard_snow | [classic/vegetation/snow/orchard_snow.png](../../data/models/board/classic/vegetation/snow/orchard_snow.png) | Classic tileset · MegaMek | Layers orchard snow over the snow tile. |
| snow_lvl1fol01 | [classic/vegetation/snow/snow_lvl1fol01.png](../../data/models/board/classic/vegetation/snow/snow_lvl1fol01.png) | Classic tileset · MegaMek | Layers snow lvl1fol01 over the snow tile. |
| snow_lvl1fol02 | [classic/vegetation/snow/snow_lvl1fol02.png](../../data/models/board/classic/vegetation/snow/snow_lvl1fol02.png) | Classic tileset · MegaMek | Layers snow lvl1fol02 over the snow tile. |
| snow_lvl1fol03 | [classic/vegetation/snow/snow_lvl1fol03.png](../../data/models/board/classic/vegetation/snow/snow_lvl1fol03.png) | Classic tileset · MegaMek | Layers snow lvl1fol03 over the snow tile. |
| snow_lvl1fol04 | [classic/vegetation/snow/snow_lvl1fol04.png](../../data/models/board/classic/vegetation/snow/snow_lvl1fol04.png) | Classic tileset · MegaMek | Layers snow lvl1fol04 over the snow tile. |
| snow_lvl1fol05 | [classic/vegetation/snow/snow_lvl1fol05.png](../../data/models/board/classic/vegetation/snow/snow_lvl1fol05.png) | Classic tileset · MegaMek | Layers snow lvl1fol05 over the snow tile. |
| snow_lvl1fol06 | [classic/vegetation/snow/snow_lvl1fol06.png](../../data/models/board/classic/vegetation/snow/snow_lvl1fol06.png) | Classic tileset · MegaMek | Layers snow lvl1fol06 over the snow tile. |
| snow_lvl1hfol01 | [classic/vegetation/snow/snow_lvl1hfol01.png](../../data/models/board/classic/vegetation/snow/snow_lvl1hfol01.png) | Classic tileset · MegaMek | Layers snow lvl1hfol01 over the snow tile. |
| snow_lvl1hfol02 | [classic/vegetation/snow/snow_lvl1hfol02.png](../../data/models/board/classic/vegetation/snow/snow_lvl1hfol02.png) | Classic tileset · MegaMek | Layers snow lvl1hfol02 over the snow tile. |
| snow_lvl1hfol03 | [classic/vegetation/snow/snow_lvl1hfol03.png](../../data/models/board/classic/vegetation/snow/snow_lvl1hfol03.png) | Classic tileset · MegaMek | Layers snow lvl1hfol03 over the snow tile. |
| snow_lvl1hfol04 | [classic/vegetation/snow/snow_lvl1hfol04.png](../../data/models/board/classic/vegetation/snow/snow_lvl1hfol04.png) | Classic tileset · MegaMek | Layers snow lvl1hfol04 over the snow tile. |
| snow_lvl1hfol05 | [classic/vegetation/snow/snow_lvl1hfol05.png](../../data/models/board/classic/vegetation/snow/snow_lvl1hfol05.png) | Classic tileset · MegaMek | Layers snow lvl1hfol05 over the snow tile. |
| snow_lvl1hfol06 | [classic/vegetation/snow/snow_lvl1hfol06.png](../../data/models/board/classic/vegetation/snow/snow_lvl1hfol06.png) | Classic tileset · MegaMek | Layers snow lvl1hfol06 over the snow tile. |
| woods_heavy_snow_a | [classic/vegetation/snow/woods_heavy_snow_a.png](../../data/models/board/classic/vegetation/snow/woods_heavy_snow_a.png) | Classic tileset · MegaMek | Layers woods heavy snow a over the snow tile. |
| woods_heavy_snow_b | [classic/vegetation/snow/woods_heavy_snow_b.png](../../data/models/board/classic/vegetation/snow/woods_heavy_snow_b.png) | Classic tileset · MegaMek | Layers woods heavy snow b over the snow tile. |
| woods_heavy_snow_c | [classic/vegetation/snow/woods_heavy_snow_c.png](../../data/models/board/classic/vegetation/snow/woods_heavy_snow_c.png) | Classic tileset · MegaMek | Layers woods heavy snow c over the snow tile. |
| woods_heavy_snow_d | [classic/vegetation/snow/woods_heavy_snow_d.png](../../data/models/board/classic/vegetation/snow/woods_heavy_snow_d.png) | Classic tileset · MegaMek | Layers woods heavy snow d over the snow tile. |
| woods_light_snow_a | [classic/vegetation/snow/woods_light_snow_a.png](../../data/models/board/classic/vegetation/snow/woods_light_snow_a.png) | Classic tileset · MegaMek | Layers woods light snow a over the snow tile. |
| woods_light_snow_b | [classic/vegetation/snow/woods_light_snow_b.png](../../data/models/board/classic/vegetation/snow/woods_light_snow_b.png) | Classic tileset · MegaMek | Layers woods light snow b over the snow tile. |
| woods_light_snow_c | [classic/vegetation/snow/woods_light_snow_c.png](../../data/models/board/classic/vegetation/snow/woods_light_snow_c.png) | Classic tileset · MegaMek | Layers woods light snow c over the snow tile. |
| woods_light_snow_d | [classic/vegetation/snow/woods_light_snow_d.png](../../data/models/board/classic/vegetation/snow/woods_light_snow_d.png) | Classic tileset · MegaMek | Layers woods light snow d over the snow tile. |
| woods_light_snow_e | [classic/vegetation/snow/woods_light_snow_e.png](../../data/models/board/classic/vegetation/snow/woods_light_snow_e.png) | Classic tileset · MegaMek | Layers woods light snow e over the snow tile. |
| woods_light_snow_f | [classic/vegetation/snow/woods_light_snow_f.png](../../data/models/board/classic/vegetation/snow/woods_light_snow_f.png) | Classic tileset · MegaMek | Layers woods light snow f over the snow tile. |
| woods_ultra_snow | [classic/vegetation/snow/woods_ultra_snow.png](../../data/models/board/classic/vegetation/snow/woods_ultra_snow.png) | Classic tileset · MegaMek | Layers woods ultra snow over the snow tile. |

</details>

<details>
<summary>vegetation/temperate · 23 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| jungle_heavy_a | [classic/vegetation/temperate/jungle_heavy_a.png](../../data/models/board/classic/vegetation/temperate/jungle_heavy_a.png) | Classic tileset · MegaMek | Layers jungle heavy a over the temperate tile. |
| jungle_heavy_b | [classic/vegetation/temperate/jungle_heavy_b.png](../../data/models/board/classic/vegetation/temperate/jungle_heavy_b.png) | Classic tileset · MegaMek | Layers jungle heavy b over the temperate tile. |
| jungle_heavy_c | [classic/vegetation/temperate/jungle_heavy_c.png](../../data/models/board/classic/vegetation/temperate/jungle_heavy_c.png) | Classic tileset · MegaMek | Layers jungle heavy c over the temperate tile. |
| jungle_heavy_d | [classic/vegetation/temperate/jungle_heavy_d.png](../../data/models/board/classic/vegetation/temperate/jungle_heavy_d.png) | Classic tileset · MegaMek | Layers jungle heavy d over the temperate tile. |
| jungle_light_a | [classic/vegetation/temperate/jungle_light_a.png](../../data/models/board/classic/vegetation/temperate/jungle_light_a.png) | Classic tileset · MegaMek | Layers jungle light a over the temperate tile. |
| jungle_light_b | [classic/vegetation/temperate/jungle_light_b.png](../../data/models/board/classic/vegetation/temperate/jungle_light_b.png) | Classic tileset · MegaMek | Layers jungle light b over the temperate tile. |
| jungle_light_c | [classic/vegetation/temperate/jungle_light_c.png](../../data/models/board/classic/vegetation/temperate/jungle_light_c.png) | Classic tileset · MegaMek | Layers jungle light c over the temperate tile. |
| jungle_light_d | [classic/vegetation/temperate/jungle_light_d.png](../../data/models/board/classic/vegetation/temperate/jungle_light_d.png) | Classic tileset · MegaMek | Layers jungle light d over the temperate tile. |
| jungle_light_e | [classic/vegetation/temperate/jungle_light_e.png](../../data/models/board/classic/vegetation/temperate/jungle_light_e.png) | Classic tileset · MegaMek | Layers jungle light e over the temperate tile. |
| jungle_light_f | [classic/vegetation/temperate/jungle_light_f.png](../../data/models/board/classic/vegetation/temperate/jungle_light_f.png) | Classic tileset · MegaMek | Layers jungle light f over the temperate tile. |
| jungle_ultra | [classic/vegetation/temperate/jungle_ultra.png](../../data/models/board/classic/vegetation/temperate/jungle_ultra.png) | Classic tileset · MegaMek | Layers jungle ultra over the temperate tile. |
| orchard | [classic/vegetation/temperate/orchard.png](../../data/models/board/classic/vegetation/temperate/orchard.png) | Classic tileset · MegaMek | Layers orchard over the temperate tile. |
| woods_heavy_a | [classic/vegetation/temperate/woods_heavy_a.png](../../data/models/board/classic/vegetation/temperate/woods_heavy_a.png) | Classic tileset · MegaMek | Layers woods heavy a over the temperate tile. |
| woods_heavy_b | [classic/vegetation/temperate/woods_heavy_b.png](../../data/models/board/classic/vegetation/temperate/woods_heavy_b.png) | Classic tileset · MegaMek | Layers woods heavy b over the temperate tile. |
| woods_heavy_c | [classic/vegetation/temperate/woods_heavy_c.png](../../data/models/board/classic/vegetation/temperate/woods_heavy_c.png) | Classic tileset · MegaMek | Layers woods heavy c over the temperate tile. |
| woods_heavy_d | [classic/vegetation/temperate/woods_heavy_d.png](../../data/models/board/classic/vegetation/temperate/woods_heavy_d.png) | Classic tileset · MegaMek | Layers woods heavy d over the temperate tile. |
| woods_light_a | [classic/vegetation/temperate/woods_light_a.png](../../data/models/board/classic/vegetation/temperate/woods_light_a.png) | Classic tileset · MegaMek | Layers woods light a over the temperate tile. |
| woods_light_b | [classic/vegetation/temperate/woods_light_b.png](../../data/models/board/classic/vegetation/temperate/woods_light_b.png) | Classic tileset · MegaMek | Layers woods light b over the temperate tile. |
| woods_light_c | [classic/vegetation/temperate/woods_light_c.png](../../data/models/board/classic/vegetation/temperate/woods_light_c.png) | Classic tileset · MegaMek | Layers woods light c over the temperate tile. |
| woods_light_d | [classic/vegetation/temperate/woods_light_d.png](../../data/models/board/classic/vegetation/temperate/woods_light_d.png) | Classic tileset · MegaMek | Layers woods light d over the temperate tile. |
| woods_light_e | [classic/vegetation/temperate/woods_light_e.png](../../data/models/board/classic/vegetation/temperate/woods_light_e.png) | Classic tileset · MegaMek | Layers woods light e over the temperate tile. |
| woods_light_f | [classic/vegetation/temperate/woods_light_f.png](../../data/models/board/classic/vegetation/temperate/woods_light_f.png) | Classic tileset · MegaMek | Layers woods light f over the temperate tile. |
| woods_ultra | [classic/vegetation/temperate/woods_ultra.png](../../data/models/board/classic/vegetation/temperate/woods_ultra.png) | Classic tileset · MegaMek | Layers woods ultra over the temperate tile. |

</details>

<details>
<summary>vegetation/tropical · 24 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| orchard_tropical | [classic/vegetation/tropical/orchard_tropical.png](../../data/models/board/classic/vegetation/tropical/orchard_tropical.png) | Classic tileset · MegaMek | Layers orchard tropical over the tropical tile. |
| trop_lvl1fol01 | [classic/vegetation/tropical/trop_lvl1fol01.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1fol01.png) | Classic tileset · MegaMek | Layers trop lvl1fol01 over the tropical tile. |
| trop_lvl1fol02 | [classic/vegetation/tropical/trop_lvl1fol02.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1fol02.png) | Classic tileset · MegaMek | Layers trop lvl1fol02 over the tropical tile. |
| trop_lvl1fol03 | [classic/vegetation/tropical/trop_lvl1fol03.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1fol03.png) | Classic tileset · MegaMek | Layers trop lvl1fol03 over the tropical tile. |
| trop_lvl1fol04 | [classic/vegetation/tropical/trop_lvl1fol04.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1fol04.png) | Classic tileset · MegaMek | Layers trop lvl1fol04 over the tropical tile. |
| trop_lvl1fol05 | [classic/vegetation/tropical/trop_lvl1fol05.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1fol05.png) | Classic tileset · MegaMek | Layers trop lvl1fol05 over the tropical tile. |
| trop_lvl1fol06 | [classic/vegetation/tropical/trop_lvl1fol06.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1fol06.png) | Classic tileset · MegaMek | Layers trop lvl1fol06 over the tropical tile. |
| trop_lvl1hfol01 | [classic/vegetation/tropical/trop_lvl1hfol01.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1hfol01.png) | Classic tileset · MegaMek | Layers trop lvl1hfol01 over the tropical tile. |
| trop_lvl1hfol02 | [classic/vegetation/tropical/trop_lvl1hfol02.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1hfol02.png) | Classic tileset · MegaMek | Layers trop lvl1hfol02 over the tropical tile. |
| trop_lvl1hfol03 | [classic/vegetation/tropical/trop_lvl1hfol03.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1hfol03.png) | Classic tileset · MegaMek | Layers trop lvl1hfol03 over the tropical tile. |
| trop_lvl1hfol04 | [classic/vegetation/tropical/trop_lvl1hfol04.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1hfol04.png) | Classic tileset · MegaMek | Layers trop lvl1hfol04 over the tropical tile. |
| trop_lvl1hfol05 | [classic/vegetation/tropical/trop_lvl1hfol05.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1hfol05.png) | Classic tileset · MegaMek | Layers trop lvl1hfol05 over the tropical tile. |
| trop_lvl1hfol06 | [classic/vegetation/tropical/trop_lvl1hfol06.png](../../data/models/board/classic/vegetation/tropical/trop_lvl1hfol06.png) | Classic tileset · MegaMek | Layers trop lvl1hfol06 over the tropical tile. |
| woods_heavy_tropical_a | [classic/vegetation/tropical/woods_heavy_tropical_a.png](../../data/models/board/classic/vegetation/tropical/woods_heavy_tropical_a.png) | Classic tileset · MegaMek | Layers woods heavy tropical a over the tropical tile. |
| woods_heavy_tropical_b | [classic/vegetation/tropical/woods_heavy_tropical_b.png](../../data/models/board/classic/vegetation/tropical/woods_heavy_tropical_b.png) | Classic tileset · MegaMek | Layers woods heavy tropical b over the tropical tile. |
| woods_heavy_tropical_c | [classic/vegetation/tropical/woods_heavy_tropical_c.png](../../data/models/board/classic/vegetation/tropical/woods_heavy_tropical_c.png) | Classic tileset · MegaMek | Layers woods heavy tropical c over the tropical tile. |
| woods_heavy_tropical_d | [classic/vegetation/tropical/woods_heavy_tropical_d.png](../../data/models/board/classic/vegetation/tropical/woods_heavy_tropical_d.png) | Classic tileset · MegaMek | Layers woods heavy tropical d over the tropical tile. |
| woods_light_tropical_a | [classic/vegetation/tropical/woods_light_tropical_a.png](../../data/models/board/classic/vegetation/tropical/woods_light_tropical_a.png) | Classic tileset · MegaMek | Layers woods light tropical a over the tropical tile. |
| woods_light_tropical_b | [classic/vegetation/tropical/woods_light_tropical_b.png](../../data/models/board/classic/vegetation/tropical/woods_light_tropical_b.png) | Classic tileset · MegaMek | Layers woods light tropical b over the tropical tile. |
| woods_light_tropical_c | [classic/vegetation/tropical/woods_light_tropical_c.png](../../data/models/board/classic/vegetation/tropical/woods_light_tropical_c.png) | Classic tileset · MegaMek | Layers woods light tropical c over the tropical tile. |
| woods_light_tropical_d | [classic/vegetation/tropical/woods_light_tropical_d.png](../../data/models/board/classic/vegetation/tropical/woods_light_tropical_d.png) | Classic tileset · MegaMek | Layers woods light tropical d over the tropical tile. |
| woods_light_tropical_e | [classic/vegetation/tropical/woods_light_tropical_e.png](../../data/models/board/classic/vegetation/tropical/woods_light_tropical_e.png) | Classic tileset · MegaMek | Layers woods light tropical e over the tropical tile. |
| woods_light_tropical_f | [classic/vegetation/tropical/woods_light_tropical_f.png](../../data/models/board/classic/vegetation/tropical/woods_light_tropical_f.png) | Classic tileset · MegaMek | Layers woods light tropical f over the tropical tile. |
| woods_ultra_tropical | [classic/vegetation/tropical/woods_ultra_tropical.png](../../data/models/board/classic/vegetation/tropical/woods_ultra_tropical.png) | Classic tileset · MegaMek | Layers woods ultra tropical over the tropical tile. |

</details>

<details>
<summary>vegetation/volcano · 23 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| jungle_heavy_volcano_a | [classic/vegetation/volcano/jungle_heavy_volcano_a.png](../../data/models/board/classic/vegetation/volcano/jungle_heavy_volcano_a.png) | Classic tileset · MegaMek | Layers jungle heavy volcano a over the volcano tile. |
| jungle_heavy_volcano_b | [classic/vegetation/volcano/jungle_heavy_volcano_b.png](../../data/models/board/classic/vegetation/volcano/jungle_heavy_volcano_b.png) | Classic tileset · MegaMek | Layers jungle heavy volcano b over the volcano tile. |
| jungle_heavy_volcano_c | [classic/vegetation/volcano/jungle_heavy_volcano_c.png](../../data/models/board/classic/vegetation/volcano/jungle_heavy_volcano_c.png) | Classic tileset · MegaMek | Layers jungle heavy volcano c over the volcano tile. |
| jungle_heavy_volcano_d | [classic/vegetation/volcano/jungle_heavy_volcano_d.png](../../data/models/board/classic/vegetation/volcano/jungle_heavy_volcano_d.png) | Classic tileset · MegaMek | Layers jungle heavy volcano d over the volcano tile. |
| jungle_light_volcano_a | [classic/vegetation/volcano/jungle_light_volcano_a.png](../../data/models/board/classic/vegetation/volcano/jungle_light_volcano_a.png) | Classic tileset · MegaMek | Layers jungle light volcano a over the volcano tile. |
| jungle_light_volcano_b | [classic/vegetation/volcano/jungle_light_volcano_b.png](../../data/models/board/classic/vegetation/volcano/jungle_light_volcano_b.png) | Classic tileset · MegaMek | Layers jungle light volcano b over the volcano tile. |
| jungle_light_volcano_c | [classic/vegetation/volcano/jungle_light_volcano_c.png](../../data/models/board/classic/vegetation/volcano/jungle_light_volcano_c.png) | Classic tileset · MegaMek | Layers jungle light volcano c over the volcano tile. |
| jungle_light_volcano_d | [classic/vegetation/volcano/jungle_light_volcano_d.png](../../data/models/board/classic/vegetation/volcano/jungle_light_volcano_d.png) | Classic tileset · MegaMek | Layers jungle light volcano d over the volcano tile. |
| jungle_light_volcano_e | [classic/vegetation/volcano/jungle_light_volcano_e.png](../../data/models/board/classic/vegetation/volcano/jungle_light_volcano_e.png) | Classic tileset · MegaMek | Layers jungle light volcano e over the volcano tile. |
| jungle_light_volcano_f | [classic/vegetation/volcano/jungle_light_volcano_f.png](../../data/models/board/classic/vegetation/volcano/jungle_light_volcano_f.png) | Classic tileset · MegaMek | Layers jungle light volcano f over the volcano tile. |
| jungle_ultra_volcano | [classic/vegetation/volcano/jungle_ultra_volcano.png](../../data/models/board/classic/vegetation/volcano/jungle_ultra_volcano.png) | Classic tileset · MegaMek | Layers jungle ultra volcano over the volcano tile. |
| orchard_volcano | [classic/vegetation/volcano/orchard_volcano.png](../../data/models/board/classic/vegetation/volcano/orchard_volcano.png) | Classic tileset · MegaMek | Layers orchard volcano over the volcano tile. |
| woods_heavy_volcano_a | [classic/vegetation/volcano/woods_heavy_volcano_a.png](../../data/models/board/classic/vegetation/volcano/woods_heavy_volcano_a.png) | Classic tileset · MegaMek | Layers woods heavy volcano a over the volcano tile. |
| woods_heavy_volcano_b | [classic/vegetation/volcano/woods_heavy_volcano_b.png](../../data/models/board/classic/vegetation/volcano/woods_heavy_volcano_b.png) | Classic tileset · MegaMek | Layers woods heavy volcano b over the volcano tile. |
| woods_heavy_volcano_c | [classic/vegetation/volcano/woods_heavy_volcano_c.png](../../data/models/board/classic/vegetation/volcano/woods_heavy_volcano_c.png) | Classic tileset · MegaMek | Layers woods heavy volcano c over the volcano tile. |
| woods_heavy_volcano_d | [classic/vegetation/volcano/woods_heavy_volcano_d.png](../../data/models/board/classic/vegetation/volcano/woods_heavy_volcano_d.png) | Classic tileset · MegaMek | Layers woods heavy volcano d over the volcano tile. |
| woods_light_volcano_a | [classic/vegetation/volcano/woods_light_volcano_a.png](../../data/models/board/classic/vegetation/volcano/woods_light_volcano_a.png) | Classic tileset · MegaMek | Layers woods light volcano a over the volcano tile. |
| woods_light_volcano_b | [classic/vegetation/volcano/woods_light_volcano_b.png](../../data/models/board/classic/vegetation/volcano/woods_light_volcano_b.png) | Classic tileset · MegaMek | Layers woods light volcano b over the volcano tile. |
| woods_light_volcano_c | [classic/vegetation/volcano/woods_light_volcano_c.png](../../data/models/board/classic/vegetation/volcano/woods_light_volcano_c.png) | Classic tileset · MegaMek | Layers woods light volcano c over the volcano tile. |
| woods_light_volcano_d | [classic/vegetation/volcano/woods_light_volcano_d.png](../../data/models/board/classic/vegetation/volcano/woods_light_volcano_d.png) | Classic tileset · MegaMek | Layers woods light volcano d over the volcano tile. |
| woods_light_volcano_e | [classic/vegetation/volcano/woods_light_volcano_e.png](../../data/models/board/classic/vegetation/volcano/woods_light_volcano_e.png) | Classic tileset · MegaMek | Layers woods light volcano e over the volcano tile. |
| woods_light_volcano_f | [classic/vegetation/volcano/woods_light_volcano_f.png](../../data/models/board/classic/vegetation/volcano/woods_light_volcano_f.png) | Classic tileset · MegaMek | Layers woods light volcano f over the volcano tile. |
| woods_ultra_volcano | [classic/vegetation/volcano/woods_ultra_volcano.png](../../data/models/board/classic/vegetation/volcano/woods_ultra_volcano.png) | Classic tileset · MegaMek | Layers woods ultra volcano over the volcano tile. |

</details>
