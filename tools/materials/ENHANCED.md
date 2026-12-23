# Enhanced board materials

[Classic](CLASSIC.md) · [Shared](COMMON.md) · [Source register](originals.json) · [Audit](AUDIT.md)

These materials are exclusive to Enhanced. The renderer chooses the ground, wall, rim, debris and basin materials independently. The [shared ground and cliff table](COMMON.md#terrainsurfaces) contains the main surface of each terrain family, because Classic also uses those materials on bridges and props.

The tables cover **83 materials**. A separate table lists [another 8 resources with no active binding](#no-active-binding). Paths are relative to [data/models/board/textures](../../data/models/board/textures/). Each file links to the resource the game reads. Local sources link to the editable graph where one exists.

Classic can allocate some of the same floor, beach and riverbed textures while preparing the terrain palette. The sculpted surfaces that display those layers belong to Enhanced. Classic uses its own tiles for geysers, rubble and fortifications. The nine terrain damage brushes paint impacts during Enhanced combat. Classic disables new impact marks. Both modes can display the [original map decals](COMMON.md#decals-and-diagnostic-cards).

## terrain/surfaces

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| arid-debris | [terrain/surfaces/arid-debris.tres](../../data/models/board/textures/terrain/surfaces/arid-debris.tres) | [ambientCG · Rocks 025](https://ambientcg.com/a/Rocks025) | Adds loose fragments to desert rims and the foot of sandy slopes. |
| arid-stone | [terrain/surfaces/arid-stone.tres](../../data/models/board/textures/terrain/surfaces/arid-stone.tres) | [Poly Haven · Marble Cliff 06](https://polyhaven.com/a/marble_cliff_06) | Textures individual stones scattered in arid terrain. |
| beach-ground | [terrain/surfaces/beach-ground.tres](../../data/models/board/textures/terrain/surfaces/beach-ground.tres) | [ambientCG · Ground 056](https://ambientcg.com/a/Ground056) | Covers the shore between the dry margin and submerged gravel. |
| desert-cap | [terrain/surfaces/desert-cap.tres](../../data/models/board/textures/terrain/surfaces/desert-cap.tres) | [Original UI · origin unverified](terrain/surfaces/desert-cap/desert-cap.ptex) | Breaks the dry plateau rim into pale, cracked plates. |
| desert-floor | [terrain/surfaces/desert-floor.tres](../../data/models/board/textures/terrain/surfaces/desert-floor.tres) | [Poly Haven · Dry Ground Rocks](https://polyhaven.com/a/dry_ground_rocks) | Exposes dusty hardpan and small stones in desert hollows. |
| dirt-debris | [terrain/surfaces/dirt-debris.tres](../../data/models/board/textures/terrain/surfaces/dirt-debris.tres) | [ambientCG · Ground 108](https://ambientcg.com/a/Ground108) | Adds loose grit to weathered soil and river margins. |
| dirt-floor | [terrain/surfaces/dirt-floor.tres](../../data/models/board/textures/terrain/surfaces/dirt-floor.tres) | [Poly Haven · Brown Mud Rocks 01](https://polyhaven.com/a/brown_mud_rocks_01) | Fills low dirt basins with compacted soil and pebbles. |
| fungus-bank | [terrain/surfaces/fungus-bank.tres](../../data/models/board/textures/terrain/surfaces/fungus-bank.tres) | [ambientCG · Rock 040](https://ambientcg.com/a/Rock040) | Forms the fibrous violet bank under a fungal plateau. |
| fungus-debris | [terrain/surfaces/fungus-debris.tres](../../data/models/board/textures/terrain/surfaces/fungus-debris.tres) | [ambientCG · Rocks 024 L](https://ambientcg.com/a/Rocks024L) | Deposits pale blue fragments around fungal shelves. |
| fungus-floor | [terrain/surfaces/fungus-floor.tres](../../data/models/board/textures/terrain/surfaces/fungus-floor.tres) | [ambientCG · Moss 001](https://ambientcg.com/a/Moss001) | Covers sunken fungal ground with cool violet and blue-green growth. |
| grassland-floor | [terrain/surfaces/grassland-floor.tres](../../data/models/board/textures/terrain/surfaces/grassland-floor.tres) | [Poly Haven · Forest Leaves 02](https://polyhaven.com/a/forest_leaves_02) | Shows damp litter and moss below the grassland surface. |
| lunar-debris | [terrain/surfaces/lunar-debris.tres](../../data/models/board/textures/terrain/surfaces/lunar-debris.tres) | [ambientCG · Ground 110](https://ambientcg.com/a/Ground110) | Adds scattered mineral chips to the regolith and crater lips. |
| lunar-floor | [terrain/surfaces/lunar-floor.tres](../../data/models/board/textures/terrain/surfaces/lunar-floor.tres) | [ambientCG · Gravel 010](https://ambientcg.com/a/Gravel010) | Fills low lunar basins with fine mineral fragments. |
| mars-cap | [terrain/surfaces/mars-cap.tres](../../data/models/board/textures/terrain/surfaces/mars-cap.tres) | [Poly Haven · Cracked Red Ground](https://polyhaven.com/a/cracked_red_ground) | Shows fissured red clay on the rims of Martian mesas. |
| mars-floor | [terrain/surfaces/mars-floor.tres](../../data/models/board/textures/terrain/surfaces/mars-floor.tres) | [Poly Haven · Terrain Red 01](https://polyhaven.com/a/terrain_red_01) | Fills low Martian basins with rust-coloured scree. |
| rock-floor | [terrain/surfaces/rock-floor.tres](../../data/models/board/textures/terrain/surfaces/rock-floor.tres) | [ambientCG · Rocks 006](https://ambientcg.com/a/Rocks006) | Fills rocky hollows and exposed stone depressions. |
| sand-verge | [terrain/surfaces/sand-verge.tres](../../data/models/board/textures/terrain/surfaces/sand-verge.tres) | [Poly Haven · Dry Ground Rocks](https://polyhaven.com/a/dry_ground_rocks) | Adds a stony transition at the edge of loose sand. |
| temperate-bank | [terrain/surfaces/temperate-bank.tres](../../data/models/board/textures/terrain/surfaces/temperate-bank.tres) | [ambientCG · Ground 112](https://ambientcg.com/a/Ground112) | Exposes compact soil where a grass, dirt or jungle bank wears through. |
| temperate-debris | [terrain/surfaces/temperate-debris.tres](../../data/models/board/textures/terrain/surfaces/temperate-debris.tres) | [Poly Haven · Gray Rocks](https://polyhaven.com/a/gray_rocks) | Scatters angular debris at the foot of temperate cliffs. |
| tropical-floor | [terrain/surfaces/tropical-floor.tres](../../data/models/board/textures/terrain/surfaces/tropical-floor.tres) | [Poly Haven · Forest Leaves 03](https://polyhaven.com/a/forest_leaves_03) | Covers sunken jungle ground with wet leaves. |
| tundra-crust | [terrain/surfaces/tundra-crust.tres](../../data/models/board/textures/terrain/surfaces/tundra-crust.tres) | [ambientCG · Ground 058](https://ambientcg.com/a/Ground058) | Forms a low mineral crust on barren tundra. |
| tundra-ground | [terrain/surfaces/tundra-ground.tres](../../data/models/board/textures/terrain/surfaces/tundra-ground.tres) | [Poly Haven · Aerial Grass Rock](https://polyhaven.com/a/aerial_grass_rock) | Supplies the primary tundra carpet beneath short grass and tussocks. |
| tundra-ground-variant | [terrain/surfaces/tundra-ground-variant.tres](../../data/models/board/textures/terrain/surfaces/tundra-ground-variant.tres) | [Poly Haven · Forest Leaves 02](https://polyhaven.com/a/forest_leaves_02) | Adds seasonal copper and brown patches to tundra vegetation. |
| tundra-mat | [terrain/surfaces/tundra-mat.tres](../../data/models/board/textures/terrain/surfaces/tundra-mat.tres) | [ambientCG · Moss 001](https://ambientcg.com/a/Moss001) | Spreads pale low growth over fungal tundra. |
| volcano-cap | [terrain/surfaces/volcano-cap.tres](../../data/models/board/textures/terrain/surfaces/volcano-cap.tres) | [Poly Haven · Rock Pitted Mossy](https://polyhaven.com/a/rock_pitted_mossy) | Forms the cooled, fractured cap on top of volcanic ground. |
| volcano-floor | [terrain/surfaces/volcano-floor.tres](../../data/models/board/textures/terrain/surfaces/volcano-floor.tres) | [ambientCG · Gravel 040](https://ambientcg.com/a/Gravel040) | Fills low volcanic basins with charcoal grit and cinders. |

## terrain/lava

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| lava-crust | [terrain/lava/lava-crust.tres](../../data/models/board/textures/terrain/lava/lava-crust.tres) | [Poly Haven · Mud Cracked Dry 03](https://polyhaven.com/a/mud_cracked_dry_03) | Forms solid walkable plates and the cooled banks of magma flows. The deepest fissures emit light. |
| lava-flow | [terrain/lava/lava-flow.tres](../../data/models/board/textures/terrain/lava/lava-flow.tres) | [Original UI · origin unverified](terrain/lava/lava-flow/lava-flow.ptex) | Animates moving melt, falls and their radiance. Emission and crust coverage retain separate maps. |

## terrain/damage

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| ballistic-blast | [terrain/damage/ballistic-blast.tres](../../data/models/board/textures/terrain/damage/ballistic-blast.tres) | [ImageGen · original UI brush](terrain/damage/ballistic-blast/ballistic-blast.ptex) | Stamps a compact projectile strike on the impact surface. |
| ballistic-gouge | [terrain/damage/ballistic-gouge.tres](../../data/models/board/textures/terrain/damage/ballistic-gouge.tres) | [ImageGen · original UI brush](terrain/damage/ballistic-gouge/ballistic-gouge.ptex) | Draws a glancing projectile scar along its trajectory. |
| explosive-blast | [terrain/damage/explosive-blast.tres](../../data/models/board/textures/terrain/damage/explosive-blast.tres) | [ImageGen · original UI brush](terrain/damage/explosive-blast/explosive-blast.ptex) | Leaves a radial blast crater and scattered ejecta. |
| fire-burn | [terrain/damage/fire-burn.tres](../../data/models/board/textures/terrain/damage/fire-burn.tres) | [ImageGen · original UI brush](terrain/damage/fire-burn/fire-burn.ptex) | Darkens the ground after combustion or a fuel-air event. |
| laser-blast | [terrain/damage/laser-blast.tres](../../data/models/board/textures/terrain/damage/laser-blast.tres) | [ImageGen · original UI brush](terrain/damage/laser-blast/laser-blast.ptex) | Leaves a concentrated thermal impact at a steep angle. |
| laser-gouge | [terrain/damage/laser-gouge.tres](../../data/models/board/textures/terrain/damage/laser-gouge.tres) | [ImageGen · original UI brush](terrain/damage/laser-gouge/laser-gouge.ptex) | Cuts a heated line along a grazing laser strike. |
| plasma-splash | [terrain/damage/plasma-splash.tres](../../data/models/board/textures/terrain/damage/plasma-splash.tres) | [ImageGen · original UI brush](terrain/damage/plasma-splash/plasma-splash.ptex) | Spreads a thermal splash around the point of impact. |
| ppc-blast | [terrain/damage/ppc-blast.tres](../../data/models/board/textures/terrain/damage/ppc-blast.tres) | [ImageGen · original UI brush](terrain/damage/ppc-blast/ppc-blast.ptex) | Marks a near-normal particle cannon impact. |
| ppc-gouge | [terrain/damage/ppc-gouge.tres](../../data/models/board/textures/terrain/damage/ppc-gouge.tres) | [ImageGen · original UI brush](terrain/damage/ppc-gouge/ppc-gouge.ptex) | Draws the elongated scar of a glancing particle cannon strike. |

## scenery

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| demolition-hessian | [scenery/demolition-hessian.tres](../../data/models/board/textures/scenery/demolition-hessian.tres) | [Poly Haven · Rough Linen](https://polyhaven.com/a/rough_linen) | Shows the woven cloth of earthwork sacks. |
| demolition-materials | [scenery/demolition-materials.tres](../../data/models/board/textures/scenery/demolition-materials.tres) | [Poly Haven · Worn Planks](https://polyhaven.com/a/worn_planks) | Shades the planks and timber supports of a field fortification. |
| deposit-ore | [scenery/deposit-ore.tres](../../data/models/board/textures/scenery/deposit-ore.tres) | [ambientCG · Metal 053 C](https://ambientcg.com/a/Metal053C) | Picks out exposed mineral seams with oxidised metal. |
| deposit-rock | [scenery/deposit-rock.tres](../../data/models/board/textures/scenery/deposit-rock.tres) | [ambientCG · Rock 048](https://ambientcg.com/a/Rock048) | Forms the fractured host rock around an ore seam. |
| fortified-sandbag | [scenery/fortified-sandbag.tres](../../data/models/board/textures/scenery/fortified-sandbag.tres) | [Poly Haven · Rough Linen](https://polyhaven.com/a/rough_linen) | Wraps the folded sacks of the sandbag fortification. |
| gem-crystal | [scenery/gem-crystal.tres](../../data/models/board/textures/scenery/gem-crystal.tres) | [Procedural · Material Maker](scenery/gem-crystal/gem-crystal.ptex) | Shades crystalline inclusions in mineral deposits. |
| geyser-sinter | [scenery/geyser-sinter.tres](../../data/models/board/textures/scenery/geyser-sinter.tres) | [Poly Haven · Marble Cliff 05](https://polyhaven.com/a/marble_cliff_05) | Clads the pale mineral collar of the first water vent. |
| geyser-sinter-b | [scenery/geyser-sinter-b.tres](../../data/models/board/textures/scenery/geyser-sinter-b.tres) | [ambientCG · Rock 045](https://ambientcg.com/a/Rock045) | Clads the broad second water vent in coarser mineral deposits. |
| geyser-spatter | [scenery/geyser-spatter.tres](../../data/models/board/textures/scenery/geyser-spatter.tres) | [ambientCG · Rock 058](https://ambientcg.com/a/Rock058) | Forms the dark spatter cone around a glowing magma vent. |
| geyser-spatter-b | [scenery/geyser-spatter-b.tres](../../data/models/board/textures/scenery/geyser-spatter-b.tres) | [Poly Haven · Seaside Rock](https://polyhaven.com/a/seaside_rock) | Forms the alternate magma vent and its weathered rim. |
| rubble-brick | [scenery/rubble-brick.tres](../../data/models/board/textures/scenery/rubble-brick.tres) | [Poly Haven · Red Bricks 02](https://polyhaven.com/a/red_bricks_02) | Shows damaged brickwork in collapsed walls and light buildings. |
| rubble-debris-concrete | [scenery/rubble-debris-concrete.tres](../../data/models/board/textures/scenery/rubble-debris-concrete.tres) | [Poly Haven · Rubble](https://polyhaven.com/a/rubble) | Covers concrete fragments and loose debris around a collapse. |
| rubble-debris-masonry | [scenery/rubble-debris-masonry.tres](../../data/models/board/textures/scenery/rubble-debris-masonry.tres) | [Poly Haven · Concrete Debris](https://polyhaven.com/a/concrete_debris) | Picks out broken masonry and mortar in ruined walls. |
| rubble-debris-timber | [scenery/rubble-debris-timber.tres](../../data/models/board/textures/scenery/rubble-debris-timber.tres) | [Poly Haven · Wood Chip Path](https://polyhaven.com/a/wood_chip_path) | Fills gaps under the larger beams with splintered wood. |
| rubble-slab | [scenery/rubble-slab.tres](../../data/models/board/textures/scenery/rubble-slab.tres) | [Poly Haven · Concrete Floor Worn 001](https://polyhaven.com/a/concrete_floor_worn_001) | Covers the broad faces of broken concrete slabs. |
| rubble-steel | [scenery/rubble-steel.tres](../../data/models/board/textures/scenery/rubble-steel.tres) | [Poly Haven · Rust Coarse 01](https://polyhaven.com/a/rust_coarse_01) | Gives exposed wreckage and reinforcing metal a corroded finish. |
| rubble-timber | [scenery/rubble-timber.tres](../../data/models/board/textures/scenery/rubble-timber.tres) | [Poly Haven · Old Planks 02](https://polyhaven.com/a/old_planks_02) | Shows the grain on broken structural timbers. |
| timber-bark | [scenery/timber-bark.tres](../../data/models/board/textures/scenery/timber-bark.tres) | [Poly Haven · Pine Bark](https://polyhaven.com/a/pine_bark) | Wraps the sides of felled trunks, logs and stumps. |
| timber-endgrain | [scenery/timber-endgrain.tres](../../data/models/board/textures/scenery/timber-endgrain.tres) | [ambientCG · Tree End 002](https://ambientcg.com/a/TreeEnd002) | Shows growth rings on the sawn ends of logs and stumps. |

## vegetation

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| apple-skin | [vegetation/apple-skin.tres](../../data/models/board/textures/vegetation/apple-skin.tres) | [Procedural · Material Maker](vegetation/apple-skin/apple-skin.ptex) | Gives the apples on orchard trees a red blush, small pores and a waxy surface. |
| bark | [vegetation/bark.tres](../../data/models/board/textures/vegetation/bark.tres) | [ambientCG · Bark 004](https://ambientcg.com/a/Bark004) | Wraps woody stems, palms and small branches with bark grain. |
| broadleaf-snow-cutout | [vegetation/broadleaf-snow-cutout.tres](../../data/models/board/textures/vegetation/broadleaf-snow-cutout.tres) | [ambientCG · Leaf 003](https://ambientcg.com/a/Leaf003) | Replaces the leaf cards on all six orchard crowns when snow covers the trees. |
| cactus-skin | [vegetation/cactus-skin.tres](../../data/models/board/textures/vegetation/cactus-skin.tres) | [ambientCG · Bark 005](https://ambientcg.com/a/Bark005) | Covers the ribbed surface of cactus pads and stems. |
| conifer-cutout | [vegetation/conifer-cutout.tres](../../data/models/board/textures/vegetation/conifer-cutout.tres) | [Poly Haven · Fir Tree 01](https://polyhaven.com/a/fir_tree_01) | Defines evergreen sprays on small shrubs. |
| conifer-snow-cutout | [vegetation/conifer-snow-cutout.tres](../../data/models/board/textures/vegetation/conifer-snow-cutout.tres) | [Poly Haven · Fir Tree 01](https://polyhaven.com/a/fir_tree_01) | Supplies snow-bearing sprays on small evergreens. |
| date-palm-frond-cutout | [vegetation/date-palm-frond-cutout.tres](../../data/models/board/textures/vegetation/date-palm-frond-cutout.tres) | [Poly Haven · Fern 02](https://polyhaven.com/a/fern_02) | Makes long segmented crowns on date palms. |
| dead-wood | [vegetation/dead-wood.tres](../../data/models/board/textures/vegetation/dead-wood.tres) | [Poly Haven · Rough Wood](https://polyhaven.com/a/rough_wood) | Shows weathered trunk and limb surfaces on bare trees. |
| dry-grass | [vegetation/dry-grass.tres](../../data/models/board/textures/vegetation/dry-grass.tres) | [Poly Haven · Withered Grass](https://polyhaven.com/a/withered_grass) | Gives dry meadow cover its straw colour and surface grain. |
| fern-cutout | [vegetation/fern-cutout.tres](../../data/models/board/textures/vegetation/fern-cutout.tres) | [Poly Haven · Fern 02](https://polyhaven.com/a/fern_02) | Separates individual leaflets on low fern clumps. |
| fern-tall-cutout | [vegetation/fern-tall-cutout.tres](../../data/models/board/textures/vegetation/fern-tall-cutout.tres) | [Poly Haven · Fern 02](https://polyhaven.com/a/fern_02) | Defines the longer fronds of upright jungle ferns. |
| forest-bark | [vegetation/forest-bark.tres](../../data/models/board/textures/vegetation/forest-bark.tres) | [ambientCG · Bark 004](https://ambientcg.com/a/Bark004) | Wraps woodland trunks and branches with continuous grain. |
| forest-birch-bark | [vegetation/forest-birch-bark.tres](../../data/models/board/textures/vegetation/forest-birch-bark.tres) | [ambientCG · Bark 009](https://ambientcg.com/a/Bark009) | Adds pale patches and dark scars to forest birches. |
| forest-broadleaf-cutout | [vegetation/forest-broadleaf-cutout.tres](../../data/models/board/textures/vegetation/forest-broadleaf-cutout.tres) | [ambientCG · Leaf 003](https://ambientcg.com/a/Leaf003) | Defines the leaves and open spaces of deciduous crowns. |
| forest-broadleaf-snow-cutout | [vegetation/forest-broadleaf-snow-cutout.tres](../../data/models/board/textures/vegetation/forest-broadleaf-snow-cutout.tres) | [ambientCG · Leaf 003](https://ambientcg.com/a/Leaf003) | Carries the winter deciduous crowns beneath the snow layer. |
| forest-cinder-bark | [vegetation/forest-cinder-bark.tres](../../data/models/board/textures/vegetation/forest-cinder-bark.tres) | [Poly Haven · Bark Willow 02](https://polyhaven.com/a/bark_willow_02) | Darkens trunks in volcanic woodland. |
| forest-cinder-cutout | [vegetation/forest-cinder-cutout.tres](../../data/models/board/textures/vegetation/forest-cinder-cutout.tres) | [ambientCG · Leaf Set 015](https://ambientcg.com/a/LeafSet015) | Defines the sparse sprays of cinder trees. |
| forest-conifer-cutout | [vegetation/forest-conifer-cutout.tres](../../data/models/board/textures/vegetation/forest-conifer-cutout.tres) | [ambientCG · Leaf Set 019](https://ambientcg.com/a/LeafSet019) | Shapes needle sprays on full-size conifers. |
| forest-conifer-snow-cutout | [vegetation/forest-conifer-snow-cutout.tres](../../data/models/board/textures/vegetation/forest-conifer-snow-cutout.tres) | [ambientCG · Leaf Set 019](https://ambientcg.com/a/LeafSet019) | Supports snow-covered sprays on full-size conifers. |

## vegetation/fungus

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| fungus-atlas | [vegetation/fungus/fungus-atlas.tres](../../data/models/board/textures/vegetation/fungus/fungus-atlas.tres) | [ambientCG · Ground 084](https://ambientcg.com/a/Ground084) | Supplies surface variation for fungal caps, stalks and luminous cups. |
| mycelium | [vegetation/fungus/mycelium.tres](../../data/models/board/textures/vegetation/fungus/mycelium.tres) | [Poly Haven · Curly Teddy Natural](https://polyhaven.com/a/curly_teddy_natural) | Shows pale, fibrous growth at the feet of fungal colonies. |

## vegetation/mars

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| mars-coral-atlas | [vegetation/mars/mars-coral-atlas.tres](../../data/models/board/textures/vegetation/mars/mars-coral-atlas.tres) | [Poly Haven · Coral Mud 01](https://polyhaven.com/a/coral_mud_01) | Gives mineral coral clusters their porous branching surface. |

## vegetation

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| marsh-sedge | [vegetation/marsh-sedge.tres](../../data/models/board/textures/vegetation/marsh-sedge.tres) | [Poly Haven · Grass Bermuda 01](https://polyhaven.com/a/grass_bermuda_01) | Defines reed blades and gaps in the wetland vegetation. |
| orchard-cutout | [vegetation/orchard-cutout.tres](../../data/models/board/textures/vegetation/orchard-cutout.tres) | [ambientCG · Leaf Set 005](https://ambientcg.com/a/LeafSet005) | Shows the attached leaves of pruned fruit trees. |
| palm-bark | [vegetation/palm-bark.tres](../../data/models/board/textures/vegetation/palm-bark.tres) | [Poly Haven · Palm Tree Bark](https://polyhaven.com/a/palm_tree_bark) | Wraps the ringed stems of palms. |
| palm-frond-cutout | [vegetation/palm-frond-cutout.tres](../../data/models/board/textures/vegetation/palm-frond-cutout.tres) | [Poly Haven · Fern 02](https://polyhaven.com/a/fern_02) | Cuts out leaflets on arching palm fronds. |
| sagebrush-cutout | [vegetation/sagebrush-cutout.tres](../../data/models/board/textures/vegetation/sagebrush-cutout.tres) | [ambientCG · Leaf 003](https://ambientcg.com/a/Leaf003) | Separates small leaves on sagebrush twigs. |

## No active binding

The catalog includes these resources, but the shipped models and tested boards have no active reference to them. The descriptions give their intended roles. They are excluded from the mode counts.

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| rubble-fines | [scenery/rubble-fines.tres](../../data/models/board/textures/scenery/rubble-fines.tres) | [ambientCG · Gravel 010](https://ambientcg.com/a/Gravel010) | Intended for mortar powder below rubble. Ten models list the texture, but none assigns it to a mesh primitive. |
| birch-bark | [vegetation/birch-bark.tres](../../data/models/board/textures/vegetation/birch-bark.tres) | [ambientCG · Bark 009](https://ambientcg.com/a/Bark009) | Provides an alternate pale birch finish for trunk geometry. |
| broadleaf-cutout | [vegetation/broadleaf-cutout.tres](../../data/models/board/textures/vegetation/broadleaf-cutout.tres) | [ambientCG · Leaf 003](https://ambientcg.com/a/Leaf003) | Supplies a broadleaf spray with transparent gaps. |
| snow | [vegetation/snow.tres](../../data/models/board/textures/vegetation/snow.tres) | [ambientCG · Snow 006](https://ambientcg.com/a/Snow006) | Covers patches of snow on winter vegetation. |
| twig-cutout | [vegetation/twig-cutout.tres](../../data/models/board/textures/vegetation/twig-cutout.tres) | [Poly Haven · Wild Rooibos Bush](https://polyhaven.com/a/wild_rooibos_bush) | Defines thin twigs and their leaf tips. |
| cinder-bark | [vegetation/volcano/cinder-bark.tres](../../data/models/board/textures/vegetation/volcano/cinder-bark.tres) | [Poly Haven · Bark Willow 02](https://polyhaven.com/a/bark_willow_02) | Provides the bark finish for the earlier cinder tree material set. |
| cinder-cutout | [vegetation/volcano/cinder-cutout.tres](../../data/models/board/textures/vegetation/volcano/cinder-cutout.tres) | [ambientCG · Leaf Set 015](https://ambientcg.com/a/LeafSet015) | Provides the cutout spray for the earlier cinder tree material set. |
| willow-cutout | [vegetation/willow-cutout.tres](../../data/models/board/textures/vegetation/willow-cutout.tres) | [ambientCG · Leaf Set 026](https://ambientcg.com/a/LeafSet026) | Provides a hanging willow spray for foliage cards. |
