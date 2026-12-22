# Ground scar artwork

The game samples original rock, ash and soil textures inside impact footprints.
Each style has its own Material Maker resource under `tools/materials/terrain/damage/`.
The pigment supplies grain. Combat events and the receiving geometry supply shape and scale.

| Material | Used for |
| --- | --- |
| `laser-gouge`, `laser-blast` | Smooth laser grooves and round fused impacts |
| `ppc-gouge`, `ppc-blast` | Fractured fused grooves and round impacts, selected by `F_PPC` |
| `ballistic-gouge`, `ballistic-blast` | Autocannon and other ballistic furrows and round impacts |
| `explosive-blast` | Missiles and artillery; damage controls size |
| `fire-burn` | Flamer scorch patches, without excavated relief |
| `plasma-splash` | Melted splashes, selected by `F_PLASMA` or `F_PLASMA_MFUK` |

## Surface and footprint

Keep each provider file byte-identical. The [supplier manifest](../../../../../tools/materials/originals.json)
identifies all nine sources. The graph controls the colour and intensity of the grain.
For opaque material samples, `GpuGroundDamage.impactCoverage` supplies the irregular feathered boundary.
Gouges have rounded ends and a 5:1 aspect ratio. Blasts are round with chipped edges. Laser edges are
smoother than fragmented ballistic or plasma impacts. Flamer burns use a broader fade. The runtime still
honours a cutout's own alpha when a material supplies one.

The renderer computes coverage, luminance, glass and shallow relief in the damage buffer. PPC and
plasma impacts are glassy, plasma relief is shallow and flamer burns have no depression. Burns use
65% opacity. Grass reveals the underlying soil where the impact removes the blades.

Damage, minimum size, impact placement, direction and grass clearing remain in the
renderer. Damage is clamped to one only for scar sizing. Base visible span is
`3 * sqrt(damage)` metres, measured after removing empty margins, for gouge
length and burn width. Missile/artillery blasts and plasma splashes use the smooth
power curve `2.7 * damage^0.4634086426` metres: LRM is 2.7 metres across (10% smaller)
and Long Tom is 12 metres across (20% smaller), with all other damage values
following the same curve. A 10-damage plasma rifle leaves a 7.8-metre splash.
Perpendicular
laser/PPC/ballistic blast diameter is twice gouge width (40% of its length).
Flamer damage
changes size only, not opacity. Mipmap filtering is applied both when sampling the
source artwork and when displaying it at a distance. Runtime masks use eight-metre
tiles at 30 texels per metre, allocated only around impacts. Each 256-square image
has a 240-square interior and eight border pixels per edge. All tiles and their
directory share one GPU texture array and one sampler; larger boards do not reduce
scar resolution. These masks do not store terrain weathering or board decorations.

Lasers, PPCs and ballistics choose their round image when the incoming shot is
within 45 degrees of the receiving surface triangle's normal (including 45 degrees).
Shallower strikes keep the gouge. An AC/20 therefore leaves a 13.4-by-2.7-metre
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

After changing the material, stage the data and reopen the board. An unreadable material logs a warning
and disables that style. The original artwork and the runtime mask remain separate.
