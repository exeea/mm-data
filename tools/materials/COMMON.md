# Shared board materials

[Enhanced](ENHANCED.md) · [Classic](CLASSIC.md) · [Source register](originals.json) · [Audit](AUDIT.md)

These materials serve both Classic and Enhanced. The two modes share structure kits, placed objects, road paint, units and damage. A shared model can use a material even when Classic depicts the surrounding terrain with a flat tile.

The tables cover **150 materials**. A separate table lists [another 9 resources with no active binding](#no-active-binding). Paths are relative to [data/models/board/textures](../../data/models/board/textures/). Each file links to the resource the game reads. Local sources link to the editable graph where one exists.

In Classic a natural bridge normally takes its top artwork from an adjoining bank. Its exposed sides still use the corresponding rock. A missing land tile leaves the full deck material visible. Built bridges use concrete and steel. The shared ice sheet covers frozen water in both modes. Scorch marks and terrain damage appear when a map or game event calls for them. The original damage brushes and decals are retained by request.

## terrain/surfaces

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| arid-cliff | [terrain/surfaces/arid-cliff.tres](../../data/models/board/textures/terrain/surfaces/arid-cliff.tres) | [Original UI · origin unverified](terrain/surfaces/arid-cliff/arid-cliff.ptex) | Forms the sandstone walls and exposed banks of sand and desert terrain. Also covers the sides of natural bridges. |
| biome-mud | [terrain/surfaces/biome-mud.tres](../../data/models/board/textures/terrain/surfaces/biome-mud.tres) | [Procedural · Material Maker](terrain/surfaces/biome-mud/biome-mud.ptex) | Adds wet mud and quicksand to the ground. Also covers pond basins and earthworks. |
| biome-soil | [terrain/surfaces/biome-soil.tres](../../data/models/board/textures/terrain/surfaces/biome-soil.tres) | [Poly Haven · Farm Soil](https://polyhaven.com/a/farm_soil) | Exposes worked soil in fields and marshes, planters and excavation sites. |
| concrete-bank | [terrain/surfaces/concrete-bank.tres](../../data/models/board/textures/terrain/surfaces/concrete-bank.tres) | [Poly Haven · Concrete Wall 009](https://polyhaven.com/a/concrete_wall_009) | Clads concrete cuts and exposed piers and bridge terminals. |
| concrete-ground | [terrain/surfaces/concrete-ground.tres](../../data/models/board/textures/terrain/surfaces/concrete-ground.tres) | [Poly Haven · Rough Concrete](https://polyhaven.com/a/rough_concrete) | Forms paved ground and concrete support surfaces. |
| concrete-mulch | [terrain/surfaces/concrete-mulch.tres](../../data/models/board/textures/terrain/surfaces/concrete-mulch.tres) | [Poly Haven · Wood Chips](https://polyhaven.com/a/wood_chips) | Fills planting beds and tree openings among paved surfaces. |
| desert-ground | [terrain/surfaces/desert-ground.tres](../../data/models/board/textures/terrain/surfaces/desert-ground.tres) | [ambientCG · Ground 062 L](https://ambientcg.com/a/Ground062L) | Covers desert plateaus with warm weathered earth. Classic also uses it on natural bridge tops without a matching bank tile. |
| dirt-ground | [terrain/surfaces/dirt-ground.tres](../../data/models/board/textures/terrain/surfaces/dirt-ground.tres) | [Poly Haven · Rock Ground 02](https://polyhaven.com/a/rock_ground_02) | Covers exposed earth, trench floors, construction sites and the soil below tropical growth. Classic also uses it on natural bridge tops without a matching bank tile. |
| fungus-cliff | [terrain/surfaces/fungus-cliff.tres](../../data/models/board/textures/terrain/surfaces/fungus-cliff.tres) | [ambientCG · Rock 045](https://ambientcg.com/a/Rock045) | Shows indigo growth on steep fungal walls. Also covers the sides of natural bridges. |
| fungus-ground | [terrain/surfaces/fungus-ground.tres](../../data/models/board/textures/terrain/surfaces/fungus-ground.tres) | [ambientCG · Rock 046 L](https://ambientcg.com/a/Rock046L) | Forms the mottled upper fungal crust and its tinted living surface. Classic also uses it on natural bridge tops without a matching bank tile. |
| grassland-ground | [terrain/surfaces/grassland-ground.tres](../../data/models/board/textures/terrain/surfaces/grassland-ground.tres) | [ambientCG · Grass 004](https://ambientcg.com/a/Grass004) | Shades the turf beneath the meadow blades and tree canopy, including lawns on garden models. Classic also uses it on natural bridge tops without a matching bank tile. |
| ground-scorch | [terrain/surfaces/ground-scorch.tres](../../data/models/board/textures/terrain/surfaces/ground-scorch.tres) | [Procedural · Material Maker](terrain/surfaces/ground-scorch/ground-scorch.ptex) | Controls the extent and intensity of large burns across a 64 m span. |
| lunar-cliff | [terrain/surfaces/lunar-cliff.tres](../../data/models/board/textures/terrain/surfaces/lunar-cliff.tres) | [Original UI · origin unverified](terrain/surfaces/lunar-cliff/lunar-cliff.ptex) | Clads lunar cliff faces and exposed lunar boulders. Also covers the sides of natural bridges. |
| lunar-ground | [terrain/surfaces/lunar-ground.tres](../../data/models/board/textures/terrain/surfaces/lunar-ground.tres) | [ambientCG · Ground 058](https://ambientcg.com/a/Ground058) | Covers the terrain surrounding lunar craters with regolith. Classic also uses it on natural bridge tops without a matching bank tile. |
| mars-cliff | [terrain/surfaces/mars-cliff.tres](../../data/models/board/textures/terrain/surfaces/mars-cliff.tres) | [Poly Haven · Cliff Side](https://polyhaven.com/a/cliff_side) | Exposes iron-rich rock strata along steep Martian faces. Also covers the sides of natural bridges. |
| mars-ground | [terrain/surfaces/mars-ground.tres](../../data/models/board/textures/terrain/surfaces/mars-ground.tres) | [Poly Haven · Rocks Ground 08](https://polyhaven.com/a/rocks_ground_08) | Shades the dusty red plateau and its loose surface stone. Classic also uses it on natural bridge tops without a matching bank tile. |
| rock-ground | [terrain/surfaces/rock-ground.tres](../../data/models/board/textures/terrain/surfaces/rock-ground.tres) | [Poly Haven · Marble Rock 01](https://polyhaven.com/a/marble_rock_01) | Shows fractured bedrock between outcrops and through sand drifts. Classic also uses it on natural bridge tops without a matching bank tile. |
| sand-ground | [terrain/surfaces/sand-ground.tres](../../data/models/board/textures/terrain/surfaces/sand-ground.tres) | [ambientCG · Ground 079 L](https://ambientcg.com/a/Ground079L) | Forms wind-blown sand on open ground and wind ridges that follow the coast. Classic also uses it on natural bridge tops without a matching bank tile. |
| scatter-stone | [terrain/surfaces/scatter-stone.tres](../../data/models/board/textures/terrain/surfaces/scatter-stone.tres) | [Poly Haven · Rock 04](https://polyhaven.com/a/rock_04) | Gives loose stones and rock garden models their grain and relief. |
| scorch-detail | [terrain/surfaces/scorch-detail.tres](../../data/models/board/textures/terrain/surfaces/scorch-detail.tres) | [Poly Haven · Burned Ground 01](https://polyhaven.com/a/burned_ground_01) | Adds close-up ash and char inside the large burn pattern. |
| snow-ground | [terrain/surfaces/snow-ground.tres](../../data/models/board/textures/terrain/surfaces/snow-ground.tres) | [ambientCG · Snow 006](https://ambientcg.com/a/Snow006) | Covers exposed snowfields and the snow draped over their rims. Classic also uses it on natural bridge tops without a matching bank tile. |
| temperate-cliff | [terrain/surfaces/temperate-cliff.tres](../../data/models/board/textures/terrain/surfaces/temperate-cliff.tres) | [Original UI · origin unverified](terrain/surfaces/temperate-cliff/temperate-cliff.ptex) | Supplies rock faces under grass, dirt, rock, snow and tropical terrain. Also covers the sides of natural bridges. |
| tropical-ground | [terrain/surfaces/tropical-ground.tres](../../data/models/board/textures/terrain/surfaces/tropical-ground.tres) | [Poly Haven · Mud Forest](https://polyhaven.com/a/mud_forest) | Provides moist earth and leaf litter under tropical vegetation. Classic also uses it on natural bridge tops without a matching bank tile. |
| volcano-cliff | [terrain/surfaces/volcano-cliff.tres](../../data/models/board/textures/terrain/surfaces/volcano-cliff.tres) | [Original UI · origin unverified](terrain/surfaces/volcano-cliff/volcano-cliff.ptex) | Covers volcanic cliffs and columnar boulders. Also covers the sides of natural bridges. |
| volcano-ground | [terrain/surfaces/volcano-ground.tres](../../data/models/board/textures/terrain/surfaces/volcano-ground.tres) | [Poly Haven · Rock Ground](https://polyhaven.com/a/rock_ground) | Covers the volcanic field with cooler loose material around the cap. Classic also uses it on natural bridge tops without a matching bank tile. |

## terrain/ice

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| ice-sheet | [terrain/ice/ice-sheet.tres](../../data/models/board/textures/terrain/ice/ice-sheet.tres) | [ambientCG · Ice 002](https://ambientcg.com/a/Ice002) | Covers frozen water, ice on land and icy roads. Cracks, scattering, broken floes and snow have separate controls. |

## roads

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| asphalt | [roads/asphalt.tres](../../data/models/board/textures/roads/asphalt.tres) | [Poly Haven · Asphalt 01](https://polyhaven.com/a/asphalt_01) | Surfaces paved carriageways and their approaches. |
| colony-slabs | [roads/colony-slabs.tres](../../data/models/board/textures/roads/colony-slabs.tres) | [ambientCG · Concrete 046](https://ambientcg.com/a/Concrete046) | Draws modular colony roads with joints and crossing details at the original 10.8 m pitch. |
| dirt | [roads/dirt.tres](../../data/models/board/textures/roads/dirt.tres) | [ambientCG · Ground 088](https://ambientcg.com/a/Ground088) | Covers unpaved tracks in compacted earth. |
| gravel | [roads/gravel.tres](../../data/models/board/textures/roads/gravel.tres) | [Poly Haven · Gravel Floor 03](https://polyhaven.com/a/gravel_floor_03) | Surfaces loose gravel roads and worn approaches. |
| markings | [roads/markings.tres](../../data/models/board/textures/roads/markings.tres) | [Procedural · Material Maker](roads/markings/markings.ptex) | Supplies the paint for lane markings on the road mesh. |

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

## crystal

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| ruby-crystal | [crystal/ruby-crystal.tres](../../data/models/board/textures/crystal/ruby-crystal.tres) | [Procedural · Material Maker](crystal/ruby-crystal/ruby-crystal.ptex) | Shades red crystal clusters and transmits light through their edges. |

## scenery

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| cargo-crate | [scenery/cargo-crate.tres](../../data/models/board/textures/scenery/cargo-crate.tres) | [ambientCG · Painted Metal 012](https://ambientcg.com/a/PaintedMetal012) | Coats the cargo crate panels beneath the paint slot, trim and edge wear. |
| pool-water | [scenery/pool-water.tres](../../data/models/board/textures/scenery/pool-water.tres) | [ambientCG · Ice 001](https://ambientcg.com/a/Ice001) | Adds glossy water and refracted light to fountains, ponds and ornamental pools. |
| tunnel-concrete | [scenery/tunnel-concrete.tres](../../data/models/board/textures/scenery/tunnel-concrete.tres) | [Poly Haven · Concrete Wall 009](https://polyhaven.com/a/concrete_wall_009) | Clads tunnel walls, retaining walls and covered road spans. |
| tunnel-portal | [scenery/tunnel-portal.tres](../../data/models/board/textures/scenery/tunnel-portal.tres) | [Poly Haven · Concrete Layers](https://polyhaven.com/a/concrete_layers) | Shows construction joints on arched entrances and their wing walls. |

## structures/buildings

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| building-light-far | [structures/buildings/building-light-far.tres](../../data/models/board/textures/structures/buildings/building-light-far.tres) | [Local render of the near kit](structures/buildings/building-light-far/building-light-far.ptex) | Shows the lightweight building kit beyond the detailed mesh range. |
| debug-panels | [structures/buildings/debug-panels.tres](../../data/models/board/textures/structures/buildings/debug-panels.tres) | Local panel alignment graphic | Marks panel boundaries during building alignment checks. |
| fortress-concrete | [structures/buildings/fortress-concrete.tres](../../data/models/board/textures/structures/buildings/fortress-concrete.tres) | [Handmade · building kit](structures/buildings/fortress-concrete/fortress-concrete.ptex) | Surfaces structural concrete in the fortress kit. |
| fortress-dark | [structures/buildings/fortress-dark.tres](../../data/models/board/textures/structures/buildings/fortress-dark.tres) | [Procedural · Material Maker](structures/buildings/fortress-dark/fortress-dark.ptex) | Shades recessed bays, joints and deep trim. |
| fortress-glass | [structures/buildings/fortress-glass.tres](../../data/models/board/textures/structures/buildings/fortress-glass.tres) | [Procedural · Material Maker](structures/buildings/fortress-glass/fortress-glass.ptex) | Shades fortress windows and reflected light. |
| fortress-light-far | [structures/buildings/fortress-light-far.tres](../../data/models/board/textures/structures/buildings/fortress-light-far.tres) | [Local render of the near kit](structures/buildings/fortress-light-far/fortress-light-far.ptex) | Carries the lighter fortress elevations into the distant view. |
| fortress-roof | [structures/buildings/fortress-roof.tres](../../data/models/board/textures/structures/buildings/fortress-roof.tres) | [Handmade · building kit](structures/buildings/fortress-roof/fortress-roof.ptex) | Covers the upper decks of the fortress kit. |
| fortress-steel | [structures/buildings/fortress-steel.tres](../../data/models/board/textures/structures/buildings/fortress-steel.tres) | [Procedural · Material Maker](structures/buildings/fortress-steel/fortress-steel.ptex) | Finishes exposed steel sections of the fortress frame. |
| fortress-wall | [structures/buildings/fortress-wall.tres](../../data/models/board/textures/structures/buildings/fortress-wall.tres) | [Handmade · building kit](structures/buildings/fortress-wall/fortress-wall.ptex) | Clads the heavy outer walls of the fortress kit. |
| light-cornices | [structures/buildings/light-cornices.tres](../../data/models/board/textures/structures/buildings/light-cornices.tres) | [Handmade · building kit](structures/buildings/light-cornices/light-cornices.ptex) | Defines projecting ledges and roofline mouldings on light buildings. |
| light-frames | [structures/buildings/light-frames.tres](../../data/models/board/textures/structures/buildings/light-frames.tres) | [Handmade · building kit](structures/buildings/light-frames/light-frames.ptex) | Frames openings and carries the kit’s lit details. |
| light-roof | [structures/buildings/light-roof.tres](../../data/models/board/textures/structures/buildings/light-roof.tres) | [Procedural · Material Maker](structures/buildings/light-roof/light-roof.ptex) | Covers the sloping roofs of the light building kit. |
| light-sidewalk | [structures/buildings/light-sidewalk.tres](../../data/models/board/textures/structures/buildings/light-sidewalk.tres) | [Procedural · Material Maker](structures/buildings/light-sidewalk/light-sidewalk.ptex) | Provides the paved strip at the foot of the building. |
| light-walls | [structures/buildings/light-walls.tres](../../data/models/board/textures/structures/buildings/light-walls.tres) | [Handmade · building kit](structures/buildings/light-walls/light-walls.ptex) | Covers the main elevations of light buildings. |
| tower-glass | [structures/buildings/tower-glass.tres](../../data/models/board/textures/structures/buildings/tower-glass.tres) | [Procedural · Material Maker](structures/buildings/tower-glass/tower-glass.ptex) | Shades glazed tower elevations. |

## structures/common

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| barbed-wire | [structures/common/barbed-wire.tres](../../data/models/board/textures/structures/common/barbed-wire.tres) | [Procedural · Material Maker](structures/common/barbed-wire/barbed-wire.ptex) | Defines the strands and barbs of wire barriers. |
| cast-concrete | [structures/common/cast-concrete.tres](../../data/models/board/textures/structures/common/cast-concrete.tres) | [Poly Haven · Concrete Wall 009](https://polyhaven.com/a/concrete_wall_009) | Shows faint shutter lines on poured structural concrete. |
| chain-link | [structures/common/chain-link.tres](../../data/models/board/textures/structures/common/chain-link.tres) | [Procedural · Material Maker](structures/common/chain-link/chain-link.ptex) | Draws the open diamond mesh of chain-link fences. |
| chrome | [structures/common/chrome.tres](../../data/models/board/textures/structures/common/chrome.tres) | [ambientCG · Metal 061 B](https://ambientcg.com/a/Metal061B) | Gives bright metal fittings and cylinders a polished reflection. |
| clapboard | [structures/common/clapboard.tres](../../data/models/board/textures/structures/common/clapboard.tres) | [ambientCG · Wood Siding 009](https://ambientcg.com/a/WoodSiding009) | Shows the overlapping boards beneath the facade paint. |
| concrete-panels | [structures/common/concrete-panels.tres](../../data/models/board/textures/structures/common/concrete-panels.tres) | [Poly Haven · Concrete Slab Wall](https://polyhaven.com/a/concrete_slab_wall) | Draws horizontal joints on large cast walls. |
| container-details | [structures/common/container-details.tres](../../data/models/board/textures/structures/common/container-details.tres) | Local render of the container fittings | Places hinges, locking bars and fittings on shipping containers. |
| corrugated | [structures/common/corrugated.tres](../../data/models/board/textures/structures/common/corrugated.tres) | [Procedural · Material Maker](structures/common/corrugated/corrugated.ptex) | Forms ridges in unpainted corrugated metal cladding. |
| corrugated-painted | [structures/common/corrugated-painted.tres](../../data/models/board/textures/structures/common/corrugated-painted.tres) | [Procedural · Material Maker](structures/common/corrugated-painted/corrugated-painted.ptex) | Carries paint across the ridges of corrugated panels. |
| diamond-plate | [structures/common/diamond-plate.tres](../../data/models/board/textures/structures/common/diamond-plate.tres) | [Procedural · Material Maker](structures/common/diamond-plate/diamond-plate.ptex) | Gives walkways and vehicle steps a raised anti-slip pattern. |
| ferrocrete | [structures/common/ferrocrete.tres](../../data/models/board/textures/structures/common/ferrocrete.tres) | [Poly Haven · Concrete Brick Wall 001](https://polyhaven.com/a/concrete_brick_wall_001) | Forms the masonry bond of reinforced walls. |
| grille | [structures/common/grille.tres](../../data/models/board/textures/structures/common/grille.tres) | [ambientCG · Metal Walkway 006](https://ambientcg.com/a/MetalWalkway006) | Adds a dark mesh pattern to recessed grilles. |
| hazard-stripes | [structures/common/hazard-stripes.tres](../../data/models/board/textures/structures/common/hazard-stripes.tres) | [Original UI · origin unverified](structures/common/hazard-stripes/hazard-stripes.ptex) | Marks hazardous edges on model geometry with black and yellow bands. The ground chevron is a separate decal. |
| hollow-brick | [structures/common/hollow-brick.tres](../../data/models/board/textures/structures/common/hollow-brick.tres) | [Poly Haven · Red Brick](https://polyhaven.com/a/red_brick) | Shows courses of warm fired brick on lighter structures. |
| iron | [structures/common/iron.tres](../../data/models/board/textures/structures/common/iron.tres) | [Procedural · Material Maker](structures/common/iron/iron.ptex) | Shades exposed iron members and fittings. |
| louvre | [structures/common/louvre.tres](../../data/models/board/textures/structures/common/louvre.tres) | [Procedural · Material Maker](structures/common/louvre/louvre.ptex) | Draws parallel ventilation slats and their recesses. |
| matte-steel | [structures/common/matte-steel.tres](../../data/models/board/textures/structures/common/matte-steel.tres) | [ambientCG · Metal 044 B](https://ambientcg.com/a/Metal044B) | Gives structural trim a subdued metal finish. |
| painted-render | [structures/common/painted-render.tres](../../data/models/board/textures/structures/common/painted-render.tres) | [Poly Haven · White Plaster 02](https://polyhaven.com/a/white_plaster_02) | Adds plaster grain beneath the building colour tint. |
| painted-steel | [structures/common/painted-steel.tres](../../data/models/board/textures/structures/common/painted-steel.tres) | [ambientCG · Metal 044 B](https://ambientcg.com/a/Metal044B) | Carries the paint tint of trusses, rails and metal panels. |
| reflective-glass | [structures/common/reflective-glass.tres](../../data/models/board/textures/structures/common/reflective-glass.tres) | [ambientCG · Metal 049 C](https://ambientcg.com/a/Metal049C) | Reflects light in fixed opaque glazing. |
| roofing-felt | [structures/common/roofing-felt.tres](../../data/models/board/textures/structures/common/roofing-felt.tres) | [Poly Haven · Roof Slates 03](https://polyhaven.com/a/roof_slates_03) | Covers membrane roofs in overlapping dark courses. |
| rusted-steel | [structures/common/rusted-steel.tres](../../data/models/board/textures/structures/common/rusted-steel.tres) | [Poly Haven · Rusty Metal Sheet](https://polyhaven.com/a/rusty_metal_sheet) | Shows corrosion across tanks and steel sheeting. |
| safety-yellow | [structures/common/safety-yellow.tres](../../data/models/board/textures/structures/common/safety-yellow.tres) | [ambientCG · Painted Metal 001](https://ambientcg.com/a/PaintedMetal001) | Marks machinery and safety equipment with worn yellow enamel. |
| satin-steel | [structures/common/satin-steel.tres](../../data/models/board/textures/structures/common/satin-steel.tres) | [ambientCG · Metal 061 B](https://ambientcg.com/a/Metal061B) | Gives wall fittings and handrails a soft metallic highlight. |
| sectional-door | [structures/common/sectional-door.tres](../../data/models/board/textures/structures/common/sectional-door.tres) | [Procedural · Material Maker](structures/common/sectional-door/sectional-door.ptex) | Divides large rolling doors into articulated sections. |
| steel | [structures/common/steel.tres](../../data/models/board/textures/structures/common/steel.tres) | [Procedural · Material Maker](structures/common/steel/steel.ptex) | Shades bare steel framing and hardware. |
| timber-planks | [structures/common/timber-planks.tres](../../data/models/board/textures/structures/common/timber-planks.tres) | [Poly Haven · Worn Planks](https://polyhaven.com/a/worn_planks) | Shows vertical boards and dark joints in exposed timber. |
| timber-shingles | [structures/common/timber-shingles.tres](../../data/models/board/textures/structures/common/timber-shingles.tres) | [ambientCG · Wood Siding 013](https://ambientcg.com/a/WoodSiding013) | Covers roofs in staggered wood shakes. |
| vent-slots | [structures/common/vent-slots.tres](../../data/models/board/textures/structures/common/vent-slots.tres) | [Procedural · Material Maker](structures/common/vent-slots/vent-slots.ptex) | Marks the long narrow openings of ventilation panels. |
| weathered-paint | [structures/common/weathered-paint.tres](../../data/models/board/textures/structures/common/weathered-paint.tres) | [ambientCG · Painted Metal 012](https://ambientcg.com/a/PaintedMetal012) | Shows chipped enamel and oxidised metal on tanks. |
| white-stone | [structures/common/white-stone.tres](../../data/models/board/textures/structures/common/white-stone.tres) | [ambientCG · Concrete 046](https://ambientcg.com/a/Concrete046) | Clads pale Utopia building facades. |
| worn-diamond-plate | [structures/common/worn-diamond-plate.tres](../../data/models/board/textures/structures/common/worn-diamond-plate.tres) | [Procedural · Material Maker](structures/common/worn-diamond-plate/worn-diamond-plate.ptex) | Shows wear on raised anti-slip decking. |

## structures/frontier

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| dusty-glass | [structures/frontier/dusty-glass.tres](../../data/models/board/textures/structures/frontier/dusty-glass.tres) | [Poly Haven · Rusty Metal Sheet](https://polyhaven.com/a/rusty_metal_sheet) | Shades dusty, translucent greenhouse panes. |
| plating | [structures/frontier/plating.tres](../../data/models/board/textures/structures/frontier/plating.tres) | [ambientCG · Metal Plates 003](https://ambientcg.com/a/MetalPlates003) | Covers Frontier buildings with riveted steel panels. |

## structures/heritage

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| brick | [structures/heritage/brick.tres](../../data/models/board/textures/structures/heritage/brick.tres) | [Poly Haven · Brick Wall 001](https://polyhaven.com/a/brick_wall_001) | Clads heritage street buildings in red brick. |
| copper | [structures/heritage/copper.tres](../../data/models/board/textures/structures/heritage/copper.tres) | [ambientCG · Metal 058 C](https://ambientcg.com/a/Metal058C) | Adds weathered copper to pitched roofs and ornaments. |
| limestone | [structures/heritage/limestone.tres](../../data/models/board/textures/structures/heritage/limestone.tres) | [Poly Haven · Sandstone Blocks 08](https://polyhaven.com/a/sandstone_blocks_08) | Defines pale dressed masonry and its cut joints. |
| slate | [structures/heritage/slate.tres](../../data/models/board/textures/structures/heritage/slate.tres) | [Poly Haven · Grey Roof Tiles 02](https://polyhaven.com/a/grey_roof_tiles_02) | Covers heritage roofs in blue-grey slate courses. |

## structures/imperial

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| roof-pavers | [structures/imperial/roof-pavers.tres](../../data/models/board/textures/structures/imperial/roof-pavers.tres) | [Poly Haven · Concrete Tiles 02](https://polyhaven.com/a/concrete_tiles_02) | Surfaces flat roof decks with jointed paving. |
| standing-seam | [structures/imperial/standing-seam.tres](../../data/models/board/textures/structures/imperial/standing-seam.tres) | [Poly Haven · Corrugated Iron](https://polyhaven.com/a/corrugated_iron) | Defines raised metal seams running down the roof pitch. |
| stone-cladding | [structures/imperial/stone-cladding.tres](../../data/models/board/textures/structures/imperial/stone-cladding.tres) | [Poly Haven · White Sandstone Blocks 02](https://polyhaven.com/a/white_sandstone_blocks_02) | Wraps formal elevations in weathered cut stone. |

## structures/industrial

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| fan | [structures/industrial/fan.tres](../../data/models/board/textures/structures/industrial/fan.tres) | [ambientCG · Metal 011](https://ambientcg.com/a/Metal011) | Finishes the vanes, hub and guard of the industrial fan. |
| plant-pipes | [structures/industrial/plant-pipes.tres](../../data/models/board/textures/structures/industrial/plant-pipes.tres) | [ambientCG · Metal 062 B](https://ambientcg.com/a/Metal062B) | Marks pipe runs, insulation and flanges along the pipe rack. |
| plant-process | [structures/industrial/plant-process.tres](../../data/models/board/textures/structures/industrial/plant-process.tres) | [ambientCG · Metal 062 C](https://ambientcg.com/a/Metal062C) | Surfaces process tanks and their inspection bands. |
| plant-reactor | [structures/industrial/plant-reactor.tres](../../data/models/board/textures/structures/industrial/plant-reactor.tres) | [ambientCG · Metal Plates 014](https://ambientcg.com/a/MetalPlates014) | Shades reactor vessels, service sections and recessed seams. |
| plant-shafts | [structures/industrial/plant-shafts.tres](../../data/models/board/textures/structures/industrial/plant-shafts.tres) | [Poly Haven · Corrugated Iron](https://polyhaven.com/a/corrugated_iron) | Defines fluted service shafts and identification bands. |
| plant-smelter | [structures/industrial/plant-smelter.tres](../../data/models/board/textures/structures/industrial/plant-smelter.tres) | [ambientCG · Metal Plates 004](https://ambientcg.com/a/MetalPlates004) | Covers heat-exposed panels, inspection covers and expansion joints. |
| plant-tower | [structures/industrial/plant-tower.tres](../../data/models/board/textures/structures/industrial/plant-tower.tres) | [ambientCG · Painted Metal 012](https://ambientcg.com/a/PaintedMetal012) | Clads cooling towers and highlights their weathered shoulders. |
| plant-works | [structures/industrial/plant-works.tres](../../data/models/board/textures/structures/industrial/plant-works.tres) | [ambientCG · Metal Plates 003](https://ambientcg.com/a/MetalPlates003) | Shades the factory shell, panel fixings and safety markings. |

## structures/lunar

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| biodome-garden | [structures/lunar/biodome-garden.tres](../../data/models/board/textures/structures/lunar/biodome-garden.tres) | [ambientCG · Moss 001](https://ambientcg.com/a/Moss001) | Fills the hydroponic beds inside a biodome. |
| colony-panel | [structures/lunar/colony-panel.tres](../../data/models/board/textures/structures/lunar/colony-panel.tres) | [ambientCG · Concrete 008](https://ambientcg.com/a/Concrete008) | Defines repeating cast bays in the colony shell. |
| dome-cladding | [structures/lunar/dome-cladding.tres](../../data/models/board/textures/structures/lunar/dome-cladding.tres) | [ambientCG · Metal Plates 001](https://ambientcg.com/a/MetalPlates001) | Covers the exterior dome plates and their fasteners. |
| dome-deck | [structures/lunar/dome-deck.tres](../../data/models/board/textures/structures/lunar/dome-deck.tres) | [Procedural · Material Maker](structures/lunar/dome-deck/dome-deck.ptex) | Surfaces the platform at the base of a dome. |
| dome-frame | [structures/lunar/dome-frame.tres](../../data/models/board/textures/structures/lunar/dome-frame.tres) | [ambientCG · Metal Plates 003](https://ambientcg.com/a/MetalPlates003) | Gives the exposed dome supports a painted finish. |
| dome-glass | [structures/lunar/dome-glass.tres](../../data/models/board/textures/structures/lunar/dome-glass.tres) | [Procedural · Material Maker](structures/lunar/dome-glass/dome-glass.ptex) | Transmits light through the transparent shell of a dome. |
| dome-light | [structures/lunar/dome-light.tres](../../data/models/board/textures/structures/lunar/dome-light.tres) | [Procedural · Material Maker](structures/lunar/dome-light/dome-light.ptex) | Provides emissive lighting on the dome structure. |
| dome-marker | [structures/lunar/dome-marker.tres](../../data/models/board/textures/structures/lunar/dome-marker.tres) | [Procedural · Material Maker](structures/lunar/dome-marker/dome-marker.ptex) | Lights exterior navigation and warning markers. |
| dome-trim | [structures/lunar/dome-trim.tres](../../data/models/board/textures/structures/lunar/dome-trim.tres) | [Procedural · Material Maker](structures/lunar/dome-trim/dome-trim.ptex) | Accents the outer edges of the dome panels. |
| dome-window | [structures/lunar/dome-window.tres](../../data/models/board/textures/structures/lunar/dome-window.tres) | [Procedural · Material Maker](structures/lunar/dome-window/dome-window.ptex) | Provides lit window strips on the dome structure. |
| habitat-pier | [structures/lunar/habitat-pier.tres](../../data/models/board/textures/structures/lunar/habitat-pier.tres) | [Poly Haven · Corrugated Iron](https://polyhaven.com/a/corrugated_iron) | Covers structural piers with dark vertical ribs. |
| habitat-roof | [structures/lunar/habitat-roof.tres](../../data/models/board/textures/structures/lunar/habitat-roof.tres) | [ambientCG · Metal Plates 014](https://ambientcg.com/a/MetalPlates014) | Surfaces the pressurised roof deck. |
| habitat-wall | [structures/lunar/habitat-wall.tres](../../data/models/board/textures/structures/lunar/habitat-wall.tres) | [ambientCG · Metal Plates 004](https://ambientcg.com/a/MetalPlates004) | Marks pressure panels, wall bands and lights on a lunar habitat. |
| regolith-concrete | [structures/lunar/regolith-concrete.tres](../../data/models/board/textures/structures/lunar/regolith-concrete.tres) | [Poly Haven · Concrete Tiles](https://polyhaven.com/a/concrete_tiles) | Defines slab joints in the colony foundation. |
| skylight-glass | [structures/lunar/skylight-glass.tres](../../data/models/board/textures/structures/lunar/skylight-glass.tres) | [Poly Haven · Blue Metal Plate](https://polyhaven.com/a/blue_metal_plate) | Shades the blue reflective skylights of a colony building. |
| solar-cells | [structures/lunar/solar-cells.tres](../../data/models/board/textures/structures/lunar/solar-cells.tres) | [ambientCG · Solar Panel 003](https://ambientcg.com/a/SolarPanel003) | Shows photovoltaic cells and their connecting conductors. |

## structures/turret

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| turret-dark | [structures/turret/turret-dark.tres](../../data/models/board/textures/structures/turret/turret-dark.tres) | [ambientCG · Metal 060 C](https://ambientcg.com/a/Metal060C) | Shades recessed components and dark turret housings. |
| turret-edge | [structures/turret/turret-edge.tres](../../data/models/board/textures/structures/turret/turret-edge.tres) | [ambientCG · Metal 062 C](https://ambientcg.com/a/Metal062C) | Highlights exposed metal along the edges of the housing. |
| turret-paint | [structures/turret/turret-paint.tres](../../data/models/board/textures/structures/turret/turret-paint.tres) | [Procedural · Material Maker](structures/turret/turret-paint/turret-paint.ptex) | Carries the turret’s main paint colour. |

## structures/vehicles

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| bulldozer | [structures/vehicles/bulldozer.tres](../../data/models/board/textures/structures/vehicles/bulldozer.tres) | [ambientCG · Painted Metal 001](https://ambientcg.com/a/PaintedMetal001) | Covers the dozer body, working blade, cab and track detail. |
| car | [structures/vehicles/car.tres](../../data/models/board/textures/structures/vehicles/car.tres) | [ambientCG · Metal 049 C](https://ambientcg.com/a/Metal049C) | Carries the sedan paint colour and surface reflections. |
| car-glass | [structures/vehicles/car-glass.tres](../../data/models/board/textures/structures/vehicles/car-glass.tres) | [ambientCG · Metal 049 C](https://ambientcg.com/a/Metal049C) | Glazes the windscreen, side windows and rear window over the passenger compartment. |
| car-hatchback | [structures/vehicles/car-hatchback.tres](../../data/models/board/textures/structures/vehicles/car-hatchback.tres) | [ambientCG · Metal 049 C](https://ambientcg.com/a/Metal049C) | Carries the short hatchback’s paint colour and reflections. |
| car-minivan | [structures/vehicles/car-minivan.tres](../../data/models/board/textures/structures/vehicles/car-minivan.tres) | [ambientCG · Metal 049 C](https://ambientcg.com/a/Metal049C) | Carries the minivan’s body paint and clear highlights. |
| car-reflector | [structures/vehicles/car-reflector.tres](../../data/models/board/textures/structures/vehicles/car-reflector.tres) | [ambientCG · Metal 049 C](https://ambientcg.com/a/Metal049C) | Highlights the lamp guides and rings around the headlamp projectors. |
| car-wagon | [structures/vehicles/car-wagon.tres](../../data/models/board/textures/structures/vehicles/car-wagon.tres) | [ambientCG · Metal 049 C](https://ambientcg.com/a/Metal049C) | Carries the estate car’s body paint and reflections. |
| car-wheel | [structures/vehicles/car-wheel.tres](../../data/models/board/textures/structures/vehicles/car-wheel.tres) | [ambientCG · Metal 061 B](https://ambientcg.com/a/Metal061B) | Shades the alloy rims, spokes, wheel hubs and brake discs. The tyre tread has its own material. |
| crawler-crane | [structures/vehicles/crawler-crane.tres](../../data/models/board/textures/structures/vehicles/crawler-crane.tres) | [ambientCG · Painted Metal 001](https://ambientcg.com/a/PaintedMetal001) | Finishes the crane, lattice openings, rigging and hook. |
| heavy-wheel | [structures/vehicles/heavy-wheel.tres](../../data/models/board/textures/structures/vehicles/heavy-wheel.tres) | [ambientCG · Metal 011](https://ambientcg.com/a/Metal011) | Covers the bolted steel hubs and tyres on heavy equipment. |
| parking-barrier | [structures/vehicles/parking-barrier.tres](../../data/models/board/textures/structures/vehicles/parking-barrier.tres) | [ambientCG · Concrete 046](https://ambientcg.com/a/Concrete046) | Marks the raised edges of the cast parking divider. |
| parking-shelter | [structures/vehicles/parking-shelter.tres](../../data/models/board/textures/structures/vehicles/parking-shelter.tres) | [ambientCG · Metal 061 B](https://ambientcg.com/a/Metal061B) | Surfaces the ribbed canopy and uprights of the parking bays. |
| reach-stacker | [structures/vehicles/reach-stacker.tres](../../data/models/board/textures/structures/vehicles/reach-stacker.tres) | [ambientCG · Painted Metal 001](https://ambientcg.com/a/PaintedMetal001) | Paints the lift body, chassis and operator cab. |
| straddle-carrier | [structures/vehicles/straddle-carrier.tres](../../data/models/board/textures/structures/vehicles/straddle-carrier.tres) | [ambientCG · Painted Metal 001](https://ambientcg.com/a/PaintedMetal001) | Finishes the gantry, warning bands and lifting rails. |
| tyre-tread | [structures/vehicles/tyre-tread.tres](../../data/models/board/textures/structures/vehicles/tyre-tread.tres) | [Poly Haven · Old Tyre](https://polyhaven.com/a/old_tyre) | Wraps the rolling surface of the vehicle tyres. |
| yard-truck | [structures/vehicles/yard-truck.tres](../../data/models/board/textures/structures/vehicles/yard-truck.tres) | [ambientCG · Metal 062 B](https://ambientcg.com/a/Metal062B) | Shades the terminal tractor cab, glazing and load frame. |

## units

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| armour-primer | [units/armour-primer.tres](../../data/models/board/textures/units/armour-primer.tres) | [Procedural · Material Maker](units/armour-primer/armour-primer.ptex) | Coats the armour panels of the modular Marauder body beneath the unit paint. |

## vegetation

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| cactus-flower-cutout | [vegetation/cactus-flower-cutout.tres](../../data/models/board/textures/vegetation/cactus-flower-cutout.tres) | [ambientCG · Flower Set 001](https://ambientcg.com/a/FlowerSet001) | Shades cactus blooms and flower clusters in planters. |
| creosote-cutout | [vegetation/creosote-cutout.tres](../../data/models/board/textures/vegetation/creosote-cutout.tres) | [Poly Haven · Pachira Aquatica 01](https://polyhaven.com/a/pachira_aquatica_01) | Cuts out small leaf clusters in dry landscaping. |
| desert-shrub-cutout | [vegetation/desert-shrub-cutout.tres](../../data/models/board/textures/vegetation/desert-shrub-cutout.tres) | [ambientCG · Leaf Set 002](https://ambientcg.com/a/LeafSet002) | Supplies sparse foliage on arid shrubs and pond-edge landscaping. |
| forest-willow-cutout | [vegetation/forest-willow-cutout.tres](../../data/models/board/textures/vegetation/forest-willow-cutout.tres) | [ambientCG · Leaf Set 026](https://ambientcg.com/a/LeafSet026) | Supplies hanging leaves on willows and garden plants. |
| hedge-foliage | [vegetation/hedge-foliage.tres](../../data/models/board/textures/vegetation/hedge-foliage.tres) | [Procedural · Material Maker](vegetation/hedge-foliage/hedge-foliage.ptex) | Gives clipped garden hedges a dense green surface. |

## No active binding

The catalog includes these resources, but the shipped models and tested boards have no active reference to them. The descriptions give their intended roles. They are excluded from the mode counts.

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| fortress-far | [structures/buildings/fortress-far.tres](../../data/models/board/textures/structures/buildings/fortress-far.tres) | [Handmade · building kit](structures/buildings/fortress-far/fortress-far.ptex) | Supplies the distant view of the fortress kit. |
| aluminium-plate | [structures/common/aluminium-plate.tres](../../data/models/board/textures/structures/common/aluminium-plate.tres) | [Procedural · Material Maker](structures/common/aluminium-plate/aluminium-plate.ptex) | Covers exposed light metal panels and fittings. |
| facade-fortress | [structures/facades/facade-fortress.tres](../../data/models/board/textures/structures/facades/facade-fortress.tres) | [ambientCG · Concrete 041 A](https://ambientcg.com/a/Concrete041A) | Clads fortress bays with dark shuttered concrete. |
| facade-hangar | [structures/facades/facade-hangar.tres](../../data/models/board/textures/structures/facades/facade-hangar.tres) | [ambientCG · Metal Plates 007](https://ambientcg.com/a/MetalPlates007) | Fills wide hangar openings with ribbed metal doors. |
| facade-hard | [structures/facades/facade-hard.tres](../../data/models/board/textures/structures/facades/facade-hard.tres) | [ambientCG · Concrete 044 A](https://ambientcg.com/a/Concrete044A) | Surfaces hardened bays in reinforced concrete. |
| facade-heavy | [structures/facades/facade-heavy.tres](../../data/models/board/textures/structures/facades/facade-heavy.tres) | [ambientCG · Concrete 008](https://ambientcg.com/a/Concrete008) | Gives heavy buildings a modular industrial elevation. |
| facade-industrial | [structures/facades/facade-industrial.tres](../../data/models/board/textures/structures/facades/facade-industrial.tres) | [ambientCG · Metal Walkway 010](https://ambientcg.com/a/MetalWalkway010) | Clads workshops and plant buildings. |
| facade-light | [structures/facades/facade-light.tres](../../data/models/board/textures/structures/facades/facade-light.tres) | [ambientCG · Facade 018 A](https://ambientcg.com/a/Facade018A) | Covers the repeating bays of light buildings. |
| facade-medium | [structures/facades/facade-medium.tres](../../data/models/board/textures/structures/facades/facade-medium.tres) | [Poly Haven · Concrete Slab Wall](https://polyhaven.com/a/concrete_slab_wall) | Forms the panel courses on medium building walls. |

## Decals and diagnostic cards

The [decal registry](../../data/models/board/decals/decals.json) names 154 stamps. Three extra billboard cards check sign layouts. The stamps use their own colour and transparency. The ground chevron and the hazard stripes on objects are separate assets. Paths start in [data/models/board](../../data/models/board/).

<details>
<summary>decals/billboards · 3 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| test-card | [decals/billboards/2_1/test-card.png](../../data/models/board/decals/billboards/2_1/test-card.png) | Local test graphic | Checks framing on a 2 × 1 billboard. |
| test-card | [decals/billboards/2_3/test-card.png](../../data/models/board/decals/billboards/2_3/test-card.png) | Local test graphic | Checks framing on a 2 × 3 billboard. |
| test-card | [decals/billboards/3_1/test-card.png](../../data/models/board/decals/billboards/3_1/test-card.png) | Local test graphic | Checks framing on a 3 × 1 billboard. |

</details>

<details>
<summary>decals/car-park · 8 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| diagonal-3 | [decals/car-park/diagonal-3.png](../../data/models/board/decals/car-park/diagonal-3.png) | Procedural parking layout | Marks 3 diagonal parking bays. |
| diagonal-6 | [decals/car-park/diagonal-6.png](../../data/models/board/decals/car-park/diagonal-6.png) | Procedural parking layout | Marks 6 diagonal parking bays. |
| diagonal-9 | [decals/car-park/diagonal-9.png](../../data/models/board/decals/car-park/diagonal-9.png) | Procedural parking layout | Marks 9 diagonal parking bays. |
| parallel-3 | [decals/car-park/parallel-3.png](../../data/models/board/decals/car-park/parallel-3.png) | Procedural parking layout | Marks 3 parallel parking bays. |
| parallel-6 | [decals/car-park/parallel-6.png](../../data/models/board/decals/car-park/parallel-6.png) | Procedural parking layout | Marks 6 parallel parking bays. |
| straight-12 | [decals/car-park/straight-12.png](../../data/models/board/decals/car-park/straight-12.png) | Procedural parking layout | Marks 12 straight parking bays. |
| straight-4 | [decals/car-park/straight-4.png](../../data/models/board/decals/car-park/straight-4.png) | Procedural parking layout | Marks 4 straight parking bays. |
| straight-8 | [decals/car-park/straight-8.png](../../data/models/board/decals/car-park/straight-8.png) | Procedural parking layout | Marks 8 straight parking bays. |

</details>

<details>
<summary>decals/damage · 8 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| autocannon-pockmarks | [decals/damage/autocannon-pockmarks.png](../../data/models/board/decals/damage/autocannon-pockmarks.png) | Original UI · origin unverified | Applies the autocannon pockmarks stamp with its original alpha edge. |
| blast-scorch | [decals/damage/blast-scorch.png](../../data/models/board/decals/damage/blast-scorch.png) | Original UI · origin unverified | Applies the blast scorch stamp with its original alpha edge. |
| cleared-rubble-gravel | [decals/damage/cleared-rubble-gravel.png](../../data/models/board/decals/damage/cleared-rubble-gravel.png) | Legacy Saxarba artwork | Applies the cleared rubble gravel stamp with its original alpha edge. |
| glass-scatter | [decals/damage/glass-scatter.png](../../data/models/board/decals/damage/glass-scatter.png) | Original UI · origin unverified | Applies the glass scatter stamp with its original alpha edge. |
| laser-scoring | [decals/damage/laser-scoring.png](../../data/models/board/decals/damage/laser-scoring.png) | Original UI · origin unverified | Applies the laser scoring stamp with its original alpha edge. |
| rubble-light-path | [decals/damage/rubble-light-path.png](../../data/models/board/decals/damage/rubble-light-path.png) | Legacy Saxarba artwork | Applies the rubble light path stamp with its original alpha edge. |
| rubble-scatter | [decals/damage/rubble-scatter.png](../../data/models/board/decals/damage/rubble-scatter.png) | Original UI · origin unverified | Applies the rubble scatter stamp with its original alpha edge. |
| shattered-concrete | [decals/damage/shattered-concrete.png](../../data/models/board/decals/damage/shattered-concrete.png) | Original UI · origin unverified | Applies the shattered concrete stamp with its original alpha edge. |

</details>

<details>
<summary>decals/elevator · 21 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| level-0 | [decals/elevator/level-0.png](../../data/models/board/decals/elevator/level-0.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 0. |
| level-1 | [decals/elevator/level-1.png](../../data/models/board/decals/elevator/level-1.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 1. |
| level-10 | [decals/elevator/level-10.png](../../data/models/board/decals/elevator/level-10.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 10. |
| level-2 | [decals/elevator/level-2.png](../../data/models/board/decals/elevator/level-2.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 2. |
| level-3 | [decals/elevator/level-3.png](../../data/models/board/decals/elevator/level-3.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 3. |
| level-4 | [decals/elevator/level-4.png](../../data/models/board/decals/elevator/level-4.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 4. |
| level-5 | [decals/elevator/level-5.png](../../data/models/board/decals/elevator/level-5.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 5. |
| level-6 | [decals/elevator/level-6.png](../../data/models/board/decals/elevator/level-6.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 6. |
| level-7 | [decals/elevator/level-7.png](../../data/models/board/decals/elevator/level-7.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 7. |
| level-8 | [decals/elevator/level-8.png](../../data/models/board/decals/elevator/level-8.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 8. |
| level-9 | [decals/elevator/level-9.png](../../data/models/board/decals/elevator/level-9.png) | Procedural level plates · Exo 2 Bold | Marks elevator level 9. |
| level-minus-1 | [decals/elevator/level-minus-1.png](../../data/models/board/decals/elevator/level-minus-1.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 1. |
| level-minus-10 | [decals/elevator/level-minus-10.png](../../data/models/board/decals/elevator/level-minus-10.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 10. |
| level-minus-2 | [decals/elevator/level-minus-2.png](../../data/models/board/decals/elevator/level-minus-2.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 2. |
| level-minus-3 | [decals/elevator/level-minus-3.png](../../data/models/board/decals/elevator/level-minus-3.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 3. |
| level-minus-4 | [decals/elevator/level-minus-4.png](../../data/models/board/decals/elevator/level-minus-4.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 4. |
| level-minus-5 | [decals/elevator/level-minus-5.png](../../data/models/board/decals/elevator/level-minus-5.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 5. |
| level-minus-6 | [decals/elevator/level-minus-6.png](../../data/models/board/decals/elevator/level-minus-6.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 6. |
| level-minus-7 | [decals/elevator/level-minus-7.png](../../data/models/board/decals/elevator/level-minus-7.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 7. |
| level-minus-8 | [decals/elevator/level-minus-8.png](../../data/models/board/decals/elevator/level-minus-8.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 8. |
| level-minus-9 | [decals/elevator/level-minus-9.png](../../data/models/board/decals/elevator/level-minus-9.png) | Procedural level plates · Exo 2 Bold | Marks elevator level minus 9. |

</details>

<details>
<summary>decals/emblems · 13 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| capellan-confederation | [decals/emblems/capellan-confederation.png](../../data/models/board/decals/emblems/capellan-confederation.png) | Assembled Saxarba artwork | Places the capellan confederation insignia. |
| comstar | [decals/emblems/comstar.png](../../data/models/board/decals/emblems/comstar.png) | Assembled Saxarba artwork | Places the comstar insignia. |
| draconis-combine | [decals/emblems/draconis-combine.png](../../data/models/board/decals/emblems/draconis-combine.png) | Assembled Saxarba artwork | Places the draconis combine insignia. |
| federated-suns | [decals/emblems/federated-suns.png](../../data/models/board/decals/emblems/federated-suns.png) | Assembled Saxarba artwork | Places the federated suns insignia. |
| free-worlds-league | [decals/emblems/free-worlds-league.png](../../data/models/board/decals/emblems/free-worlds-league.png) | Assembled Saxarba artwork | Places the free worlds league insignia. |
| lyran-commonwealth | [decals/emblems/lyran-commonwealth.png](../../data/models/board/decals/emblems/lyran-commonwealth.png) | Assembled Saxarba artwork | Places the lyran commonwealth insignia. |
| magistracy-of-canopus | [decals/emblems/magistracy-of-canopus.png](../../data/models/board/decals/emblems/magistracy-of-canopus.png) | Assembled Saxarba artwork | Places the magistracy of canopus insignia. |
| outworlds-alliance | [decals/emblems/outworlds-alliance.png](../../data/models/board/decals/emblems/outworlds-alliance.png) | Assembled Saxarba artwork | Places the outworlds alliance insignia. |
| red-cross | [decals/emblems/red-cross.png](../../data/models/board/decals/emblems/red-cross.png) | Assembled Saxarba artwork | Places the red cross insignia. |
| rim-worlds-republic | [decals/emblems/rim-worlds-republic.png](../../data/models/board/decals/emblems/rim-worlds-republic.png) | Assembled Saxarba artwork | Places the rim worlds republic insignia. |
| star-league | [decals/emblems/star-league.png](../../data/models/board/decals/emblems/star-league.png) | Assembled Saxarba artwork | Places the star league insignia. |
| taurian-concordat | [decals/emblems/taurian-concordat.png](../../data/models/board/decals/emblems/taurian-concordat.png) | Assembled Saxarba artwork | Places the taurian concordat insignia. |
| terran-hegemony | [decals/emblems/terran-hegemony.png](../../data/models/board/decals/emblems/terran-hegemony.png) | Assembled Saxarba artwork | Places the terran hegemony insignia. |

</details>

<details>
<summary>decals/geysers · 4 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| magma-b | [decals/geysers/magma-b.png](../../data/models/board/decals/geysers/magma-b.png) | Original UI · origin unverified | Blends the magma b vent apron into the ground. |
| magma | [decals/geysers/magma.png](../../data/models/board/decals/geysers/magma.png) | Original UI · origin unverified | Blends the magma vent apron into the ground. |
| water-b | [decals/geysers/water-b.png](../../data/models/board/decals/geysers/water-b.png) | Original UI · origin unverified | Blends the water b vent apron into the ground. |
| water | [decals/geysers/water.png](../../data/models/board/decals/geysers/water.png) | Original UI · origin unverified | Blends the water vent apron into the ground. |

</details>

<details>
<summary>decals/industrial · 8 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| cargo-drop-zone | [decals/industrial/cargo-drop-zone.png](../../data/models/board/decals/industrial/cargo-drop-zone.png) | Original UI · origin unverified | Places the cargo drop zone marking on an industrial floor. |
| coolant-service-zone | [decals/industrial/coolant-service-zone.png](../../data/models/board/decals/industrial/coolant-service-zone.png) | Original UI · origin unverified | Places the coolant service zone marking on an industrial floor. |
| coolant-spill | [decals/industrial/coolant-spill.png](../../data/models/board/decals/industrial/coolant-spill.png) | Original UI · origin unverified | Places the coolant spill marking on an industrial floor. |
| drain-grate | [decals/industrial/drain-grate.png](../../data/models/board/decals/industrial/drain-grate.png) | Original UI · origin unverified | Places the drain grate marking on an industrial floor. |
| hazard-chevron-strip | [decals/industrial/hazard-chevron-strip.png](../../data/models/board/decals/industrial/hazard-chevron-strip.png) | Original UI · origin unverified | Places the hazard chevron strip marking on an industrial floor. |
| maintenance-hatch | [decals/industrial/maintenance-hatch.png](../../data/models/board/decals/industrial/maintenance-hatch.png) | Original UI · origin unverified | Places the maintenance hatch marking on an industrial floor. |
| mech-service-bay | [decals/industrial/mech-service-bay.png](../../data/models/board/decals/industrial/mech-service-bay.png) | Original UI · origin unverified | Places the mech service bay marking on an industrial floor. |
| oil-spill | [decals/industrial/oil-spill.png](../../data/models/board/decals/industrial/oil-spill.png) | Original UI · origin unverified | Places the oil spill marking on an industrial floor. |

</details>

<details>
<summary>decals/landing-pads · 13 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| aero-asphalt | [decals/landing-pads/aero-asphalt.png](../../data/models/board/decals/landing-pads/aero-asphalt.png) | Original pads and project outlines | Defines the aero asphalt landing zone. |
| aero-concrete | [decals/landing-pads/aero-concrete.png](../../data/models/board/decals/landing-pads/aero-concrete.png) | Original pads and project outlines | Defines the aero concrete landing zone. |
| aero-lit-asphalt | [decals/landing-pads/aero-lit-asphalt.png](../../data/models/board/decals/landing-pads/aero-lit-asphalt.png) | Original pads and project outlines | Defines the aero lit asphalt landing zone. |
| aero-lit-concrete | [decals/landing-pads/aero-lit-concrete.png](../../data/models/board/decals/landing-pads/aero-lit-concrete.png) | Original pads and project outlines | Defines the aero lit concrete landing zone. |
| dropship-asphalt | [decals/landing-pads/dropship-asphalt.png](../../data/models/board/decals/landing-pads/dropship-asphalt.png) | Original pads and project outlines | Defines the dropship asphalt landing zone. |
| dropship-concrete | [decals/landing-pads/dropship-concrete.png](../../data/models/board/decals/landing-pads/dropship-concrete.png) | Original pads and project outlines | Defines the dropship concrete landing zone. |
| dropship-ring-asphalt | [decals/landing-pads/dropship-ring-asphalt.png](../../data/models/board/decals/landing-pads/dropship-ring-asphalt.png) | Original pads and project outlines | Defines the dropship ring asphalt landing zone. |
| dropship-ring-concrete | [decals/landing-pads/dropship-ring-concrete.png](../../data/models/board/decals/landing-pads/dropship-ring-concrete.png) | Original pads and project outlines | Defines the dropship ring concrete landing zone. |
| heli-pad | [decals/landing-pads/heli-pad.png](../../data/models/board/decals/landing-pads/heli-pad.png) | Original pads and project outlines | Defines the heli pad landing zone. |
| medic-asphalt | [decals/landing-pads/medic-asphalt.png](../../data/models/board/decals/landing-pads/medic-asphalt.png) | Original pads and project outlines | Defines the medic asphalt landing zone. |
| medic-concrete | [decals/landing-pads/medic-concrete.png](../../data/models/board/decals/landing-pads/medic-concrete.png) | Original pads and project outlines | Defines the medic concrete landing zone. |
| vtol-asphalt | [decals/landing-pads/vtol-asphalt.png](../../data/models/board/decals/landing-pads/vtol-asphalt.png) | Original pads and project outlines | Defines the vtol asphalt landing zone. |
| vtol-concrete | [decals/landing-pads/vtol-concrete.png](../../data/models/board/decals/landing-pads/vtol-concrete.png) | Original pads and project outlines | Defines the vtol concrete landing zone. |

</details>

<details>
<summary>decals/lettering · 36 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| digit-0 | [decals/lettering/digit-0.png](../../data/models/board/decals/lettering/digit-0.png) | Original board mask | Paints the tintable digit 0 mask. |
| digit-1 | [decals/lettering/digit-1.png](../../data/models/board/decals/lettering/digit-1.png) | Original board mask | Paints the tintable digit 1 mask. |
| digit-2 | [decals/lettering/digit-2.png](../../data/models/board/decals/lettering/digit-2.png) | Original board mask | Paints the tintable digit 2 mask. |
| digit-3 | [decals/lettering/digit-3.png](../../data/models/board/decals/lettering/digit-3.png) | Original board mask | Paints the tintable digit 3 mask. |
| digit-4 | [decals/lettering/digit-4.png](../../data/models/board/decals/lettering/digit-4.png) | Original board mask | Paints the tintable digit 4 mask. |
| digit-5 | [decals/lettering/digit-5.png](../../data/models/board/decals/lettering/digit-5.png) | Original board mask | Paints the tintable digit 5 mask. |
| digit-6 | [decals/lettering/digit-6.png](../../data/models/board/decals/lettering/digit-6.png) | Original board mask | Paints the tintable digit 6 mask. |
| digit-7 | [decals/lettering/digit-7.png](../../data/models/board/decals/lettering/digit-7.png) | Original board mask | Paints the tintable digit 7 mask. |
| digit-8 | [decals/lettering/digit-8.png](../../data/models/board/decals/lettering/digit-8.png) | Original board mask | Paints the tintable digit 8 mask. |
| digit-9 | [decals/lettering/digit-9.png](../../data/models/board/decals/lettering/digit-9.png) | Original board mask | Paints the tintable digit 9 mask. |
| letter-a | [decals/lettering/letter-a.png](../../data/models/board/decals/lettering/letter-a.png) | Original board mask | Paints the tintable letter a mask. |
| letter-b | [decals/lettering/letter-b.png](../../data/models/board/decals/lettering/letter-b.png) | Original board mask | Paints the tintable letter b mask. |
| letter-c | [decals/lettering/letter-c.png](../../data/models/board/decals/lettering/letter-c.png) | Original board mask | Paints the tintable letter c mask. |
| letter-d | [decals/lettering/letter-d.png](../../data/models/board/decals/lettering/letter-d.png) | Original board mask | Paints the tintable letter d mask. |
| letter-e | [decals/lettering/letter-e.png](../../data/models/board/decals/lettering/letter-e.png) | Original board mask | Paints the tintable letter e mask. |
| letter-f | [decals/lettering/letter-f.png](../../data/models/board/decals/lettering/letter-f.png) | Original board mask | Paints the tintable letter f mask. |
| letter-g | [decals/lettering/letter-g.png](../../data/models/board/decals/lettering/letter-g.png) | Original board mask | Paints the tintable letter g mask. |
| letter-h | [decals/lettering/letter-h.png](../../data/models/board/decals/lettering/letter-h.png) | Original board mask | Paints the tintable letter h mask. |
| letter-i | [decals/lettering/letter-i.png](../../data/models/board/decals/lettering/letter-i.png) | Original board mask | Paints the tintable letter i mask. |
| letter-j | [decals/lettering/letter-j.png](../../data/models/board/decals/lettering/letter-j.png) | Original board mask | Paints the tintable letter j mask. |
| letter-k | [decals/lettering/letter-k.png](../../data/models/board/decals/lettering/letter-k.png) | Original board mask | Paints the tintable letter k mask. |
| letter-l | [decals/lettering/letter-l.png](../../data/models/board/decals/lettering/letter-l.png) | Original board mask | Paints the tintable letter l mask. |
| letter-m | [decals/lettering/letter-m.png](../../data/models/board/decals/lettering/letter-m.png) | Original board mask | Paints the tintable letter m mask. |
| letter-n | [decals/lettering/letter-n.png](../../data/models/board/decals/lettering/letter-n.png) | Original board mask | Paints the tintable letter n mask. |
| letter-o | [decals/lettering/letter-o.png](../../data/models/board/decals/lettering/letter-o.png) | Original board mask | Paints the tintable letter o mask. |
| letter-p | [decals/lettering/letter-p.png](../../data/models/board/decals/lettering/letter-p.png) | Original board mask | Paints the tintable letter p mask. |
| letter-q | [decals/lettering/letter-q.png](../../data/models/board/decals/lettering/letter-q.png) | Original board mask | Paints the tintable letter q mask. |
| letter-r | [decals/lettering/letter-r.png](../../data/models/board/decals/lettering/letter-r.png) | Original board mask | Paints the tintable letter r mask. |
| letter-s | [decals/lettering/letter-s.png](../../data/models/board/decals/lettering/letter-s.png) | Original board mask | Paints the tintable letter s mask. |
| letter-t | [decals/lettering/letter-t.png](../../data/models/board/decals/lettering/letter-t.png) | Original board mask | Paints the tintable letter t mask. |
| letter-u | [decals/lettering/letter-u.png](../../data/models/board/decals/lettering/letter-u.png) | Original board mask | Paints the tintable letter u mask. |
| letter-v | [decals/lettering/letter-v.png](../../data/models/board/decals/lettering/letter-v.png) | Original board mask | Paints the tintable letter v mask. |
| letter-w | [decals/lettering/letter-w.png](../../data/models/board/decals/lettering/letter-w.png) | Original board mask | Paints the tintable letter w mask. |
| letter-x | [decals/lettering/letter-x.png](../../data/models/board/decals/lettering/letter-x.png) | Original board mask | Paints the tintable letter x mask. |
| letter-y | [decals/lettering/letter-y.png](../../data/models/board/decals/lettering/letter-y.png) | Original board mask | Paints the tintable letter y mask. |
| letter-z | [decals/lettering/letter-z.png](../../data/models/board/decals/lettering/letter-z.png) | Original board mask | Paints the tintable letter z mask. |

</details>

<details>
<summary>decals/rail · 1 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| level-crossing | [decals/rail/level-crossing.png](../../data/models/board/decals/rail/level-crossing.png) | Original crossing artwork | Paints the level crossing at the track. |

</details>

<details>
<summary>decals/runway · 26 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| centreline | [decals/runway/centreline.png](../../data/models/board/decals/runway/centreline.png) | Redrawn runway art · Noto Sans | Marks the runway centreline. |
| number-06 | [decals/runway/number-06.png](../../data/models/board/decals/runway/number-06.png) | Redrawn runway art · Noto Sans | Marks the runway number 06. |
| number-06c | [decals/runway/number-06c.png](../../data/models/board/decals/runway/number-06c.png) | Redrawn runway art · Noto Sans | Marks the runway number 06c. |
| number-06l | [decals/runway/number-06l.png](../../data/models/board/decals/runway/number-06l.png) | Redrawn runway art · Noto Sans | Marks the runway number 06l. |
| number-06r | [decals/runway/number-06r.png](../../data/models/board/decals/runway/number-06r.png) | Redrawn runway art · Noto Sans | Marks the runway number 06r. |
| number-12 | [decals/runway/number-12.png](../../data/models/board/decals/runway/number-12.png) | Redrawn runway art · Noto Sans | Marks the runway number 12. |
| number-12c | [decals/runway/number-12c.png](../../data/models/board/decals/runway/number-12c.png) | Redrawn runway art · Noto Sans | Marks the runway number 12c. |
| number-12l | [decals/runway/number-12l.png](../../data/models/board/decals/runway/number-12l.png) | Redrawn runway art · Noto Sans | Marks the runway number 12l. |
| number-12r | [decals/runway/number-12r.png](../../data/models/board/decals/runway/number-12r.png) | Redrawn runway art · Noto Sans | Marks the runway number 12r. |
| number-18 | [decals/runway/number-18.png](../../data/models/board/decals/runway/number-18.png) | Redrawn runway art · Noto Sans | Marks the runway number 18. |
| number-18c | [decals/runway/number-18c.png](../../data/models/board/decals/runway/number-18c.png) | Redrawn runway art · Noto Sans | Marks the runway number 18c. |
| number-18l | [decals/runway/number-18l.png](../../data/models/board/decals/runway/number-18l.png) | Redrawn runway art · Noto Sans | Marks the runway number 18l. |
| number-18r | [decals/runway/number-18r.png](../../data/models/board/decals/runway/number-18r.png) | Redrawn runway art · Noto Sans | Marks the runway number 18r. |
| number-24 | [decals/runway/number-24.png](../../data/models/board/decals/runway/number-24.png) | Redrawn runway art · Noto Sans | Marks the runway number 24. |
| number-24c | [decals/runway/number-24c.png](../../data/models/board/decals/runway/number-24c.png) | Redrawn runway art · Noto Sans | Marks the runway number 24c. |
| number-24l | [decals/runway/number-24l.png](../../data/models/board/decals/runway/number-24l.png) | Redrawn runway art · Noto Sans | Marks the runway number 24l. |
| number-24r | [decals/runway/number-24r.png](../../data/models/board/decals/runway/number-24r.png) | Redrawn runway art · Noto Sans | Marks the runway number 24r. |
| number-30 | [decals/runway/number-30.png](../../data/models/board/decals/runway/number-30.png) | Redrawn runway art · Noto Sans | Marks the runway number 30. |
| number-30c | [decals/runway/number-30c.png](../../data/models/board/decals/runway/number-30c.png) | Redrawn runway art · Noto Sans | Marks the runway number 30c. |
| number-30l | [decals/runway/number-30l.png](../../data/models/board/decals/runway/number-30l.png) | Redrawn runway art · Noto Sans | Marks the runway number 30l. |
| number-30r | [decals/runway/number-30r.png](../../data/models/board/decals/runway/number-30r.png) | Redrawn runway art · Noto Sans | Marks the runway number 30r. |
| number-36 | [decals/runway/number-36.png](../../data/models/board/decals/runway/number-36.png) | Redrawn runway art · Noto Sans | Marks the runway number 36. |
| number-36c | [decals/runway/number-36c.png](../../data/models/board/decals/runway/number-36c.png) | Redrawn runway art · Noto Sans | Marks the runway number 36c. |
| number-36l | [decals/runway/number-36l.png](../../data/models/board/decals/runway/number-36l.png) | Redrawn runway art · Noto Sans | Marks the runway number 36l. |
| number-36r | [decals/runway/number-36r.png](../../data/models/board/decals/runway/number-36r.png) | Redrawn runway art · Noto Sans | Marks the runway number 36r. |
| threshold | [decals/runway/threshold.png](../../data/models/board/decals/runway/threshold.png) | Redrawn runway art · Noto Sans | Marks the runway threshold. |

</details>

<details>
<summary>decals/spaceport · 4 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| approach-chevrons | [decals/spaceport/approach-chevrons.png](../../data/models/board/decals/spaceport/approach-chevrons.png) | Original UI · origin unverified | Paints the approach chevrons at a spaceport. |
| blast-exclusion-ring | [decals/spaceport/blast-exclusion-ring.png](../../data/models/board/decals/spaceport/blast-exclusion-ring.png) | Original UI · origin unverified | Paints the blast exclusion ring at a spaceport. |
| cargo-pad | [decals/spaceport/cargo-pad.png](../../data/models/board/decals/spaceport/cargo-pad.png) | Original UI · origin unverified | Paints the cargo pad at a spaceport. |
| vtol-landing-pad | [decals/spaceport/vtol-landing-pad.png](../../data/models/board/decals/spaceport/vtol-landing-pad.png) | Original UI · origin unverified | Paints the vtol landing pad at a spaceport. |

</details>

<details>
<summary>decals/sport · 4 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| basketball-court-blue | [decals/sport/basketball-court-blue.png](../../data/models/board/decals/sport/basketball-court-blue.png) | Redrawn court lines | Marks the playing area for basketball court blue. |
| basketball-court-green | [decals/sport/basketball-court-green.png](../../data/models/board/decals/sport/basketball-court-green.png) | Redrawn court lines | Marks the playing area for basketball court green. |
| tennis-court-blue | [decals/sport/tennis-court-blue.png](../../data/models/board/decals/sport/tennis-court-blue.png) | Redrawn court lines | Marks the playing area for tennis court blue. |
| tennis-court-green | [decals/sport/tennis-court-green.png](../../data/models/board/decals/sport/tennis-court-green.png) | Redrawn court lines | Marks the playing area for tennis court green. |

</details>

<details>
<summary>decals/urban · 8 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| crosswalk-worn | [decals/urban/crosswalk-worn.png](../../data/models/board/decals/urban/crosswalk-worn.png) | Original UI · origin unverified | Paints the crosswalk worn street marking. |
| keep-clear-box | [decals/urban/keep-clear-box.png](../../data/models/board/decals/urban/keep-clear-box.png) | Original UI · origin unverified | Paints the keep clear box street marking. |
| lane-arrow-left | [decals/urban/lane-arrow-left.png](../../data/models/board/decals/urban/lane-arrow-left.png) | Original UI · origin unverified | Paints the lane arrow left street marking. |
| lane-arrow-right | [decals/urban/lane-arrow-right.png](../../data/models/board/decals/urban/lane-arrow-right.png) | Original UI · origin unverified | Paints the lane arrow right street marking. |
| lane-arrow-straight-left | [decals/urban/lane-arrow-straight-left.png](../../data/models/board/decals/urban/lane-arrow-straight-left.png) | Original UI · origin unverified | Paints the lane arrow straight left street marking. |
| lane-arrow-straight | [decals/urban/lane-arrow-straight.png](../../data/models/board/decals/urban/lane-arrow-straight.png) | Original UI · origin unverified | Paints the lane arrow straight street marking. |
| loading-bay | [decals/urban/loading-bay.png](../../data/models/board/decals/urban/loading-bay.png) | Original UI · origin unverified | Paints the loading bay street marking. |
| stop-line-worn | [decals/urban/stop-line-worn.png](../../data/models/board/decals/urban/stop-line-worn.png) | Original UI · origin unverified | Paints the stop line worn street marking. |

</details>

## Unit damage overlays

The original overlays are separate from the terrain brushes. Google’s SynthID Detector returned no conclusive result for the seven distinct files. Two paths use the same bytes. Paths start in [data/models](../../data/models/).

<details>
<summary>Unit surfaces · 8 files</summary>

| Material | Path and file | Source | What it does |
| --- | --- | --- | --- |
| armor-stripped | [units/textures/armor-stripped.png](../../data/models/units/textures/armor-stripped.png) | Original UI · origin unverified | Shows an armour section after its plating is stripped. |
| armor-worn | [units/textures/armor-worn.png](../../data/models/units/textures/armor-worn.png) | Original UI · origin unverified | Adds wear to remaining armour. |
| body-damage-100 | [units/textures/body-damage-100.png](../../data/models/units/textures/body-damage-100.png) | Original UI · origin unverified | Marks the 100% body-damage stage. |
| body-damage-25 | [units/textures/body-damage-25.png](../../data/models/units/textures/body-damage-25.png) | Original UI · origin unverified | Marks the 25% body-damage stage. |
| body-damage-50 | [units/textures/body-damage-50.png](../../data/models/units/textures/body-damage-50.png) | Original UI · origin unverified | Marks the 50% body-damage stage. |
| body-damage-75 | [units/textures/body-damage-75.png](../../data/models/units/textures/body-damage-75.png) | Original UI · origin unverified | Marks the 75% body-damage stage. |
| destroyed-armor | [units/textures/destroyed-armor.png](../../data/models/units/textures/destroyed-armor.png) | Approved local unit art | Shows the approved destroyed armour finish. |
| structure-battered | [units/textures/structure-battered.png](../../data/models/units/textures/structure-battered.png) | Original UI · origin unverified | Marks damage to exposed internal structure. |

</details>
