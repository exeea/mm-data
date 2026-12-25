# Container geometry and LODs

`source/container.glb` holds the editable detailed and medium container meshes, their paint slot and
valid links to the Material Maker exports. `container-placements.json` records the existing 17 models' container
positions, rotations, colours, slots and exposed faces. It was recovered from their original box geometry.
Fully hidden interior containers need no geometry. The port's machines that carry containers (quay crane, reach
stacker, straddle carrier, yard truck) take them from this builder: `tools/vehicle-assets/build.py` builds those.

Run the generator from the mm-data root with Python, NumPy and Pillow.

```text
python tools/board-models/seaport/build_container_lods.py
```

Use `--output PATH` for a separate board-model directory and `--report FILE.json` for counts. The build uses the
existing rigid GLB exporter and writes only the container, its two stacks, the ten yards and the four shared
`container-details` maps/material. Afterwards rebuild the four machines, and the rail and maglev cars that carry copies.

Individual containers, stacks and carried containers retain detailed LOD0 corner posts, rails, casting plates,
door leaves, locking rods, handles and hinges, with walls and roof folded along the relief of `corrugated-painted`
(`ribbed`). The posts run to the edges of the rails and castings. The build
reads each prop's active LOD groups so it keeps the existing distance switches. The farther levels wear the atlas:
recessed faces with four rim strips, then a closed box of 12 triangles per container, in the same paint slots.
Suspended containers have a bottom quad.

The ten yard compositions have `yard/<name>` entries in `scenery/layouts.json`. Each budget covers the complete
yard mesh at that level.

- LOD0 uses recessed walls with top and bottom rail profiles, six triangles per exposed wall and two per roof.
- LOD1 retains the top rail profile with four triangles per exposed wall and two per roof.
- LOD2 uses flat exposed box faces with two triangles each.

All yard levels use the same padded 512-pixel atlas of sides, doors, back and roof. Vertical corner posts, castings
and door hardware use baked shading. Stack heights come from the roofs so a fully enclosed container still hides
its neighbours' interior walls. Every tier starts and ends at the full footprint. Recessed panels meet at the
same edge along rows and around corners, including where two stacks touch only at a corner.
The atlas bakes albedo, tangent normals and ORM from the detailed source without lighting. Its albedo alpha masks
paint tint on neutral metal hardware, never transparency.

The build enforces whole-yard mesh ceilings of 3,000/2,000/1,100 triangles.

| Asset | LOD0 | LOD1 | LOD2 |
| --- | ---: | ---: | ---: |
| Light rows | 1,268 | 860 | 452 |
| Heavy rows | 1,508 | 1,024 | 540 |
| Ultra rows | 2,268 | 1,532 | 796 |
| Ultra yard gantry containers | 1,656 | 1,120 | 584 |

These yard mesh counts exclude cranes and vehicles placed separately by the layout.
The build checks each yard mesh at export precision. Every directed triangle edge above ground must have a
matching reverse edge, even where the paint, UVs or normals change. Ground-facing bottoms are intentionally open.

Re-export `corrugated-painted` and `steel` through Material Maker first when changing those surfaces, then rebuild
this atlas so its distant finish agrees with the near geometry. The unpainted wall material is independent.

The ten compositions use LOD0 through LOD2. The container and its stacks skip LOD1. The game reuses
the preceding mesh at a missing level. For a native render review use MegaMek's `GpuContainerYardSmokeTest`.
