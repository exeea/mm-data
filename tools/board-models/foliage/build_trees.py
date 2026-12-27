"""python tools/board-models/foliage/build_trees.py [--out BOARD] [names]: the conifers', palms', cacti', shrubs' and bare trees' LOD0-2
and their manifest counts.

Every species here is grown from its parameters, the bare tree from a branching skeleton (bare_skeleton).
Every card face has its back, but for conifer sprays that rest on the ground or hang, whose other side is not seen. Every
card carries its crown's envelope normal (the game lights cards as proxies of the leaves around them, terrain-foliage.frag), and
vertex colours shade the crown dark inside and bright at its surface. Coarser levels keep the silhouette with fewer,
wider cards. Each level is scaled to the plants' common height of 30 units, standing at the origin.

Conifers: a straight, tapered trunk with a root flare and branches in whorls up the trunk, with smaller ones between,
their reach following the crown's cone. Each branch sags and turns up at its tip. The near level lays short sprays of
needles over every bough, drooping and overlapping in layers above one short card, and clothes the upper trunk. The
middle level keeps the main whorls and their directions, with one long card for each bough. pine is a Norway spruce, pine-tall a
forest-grown spruce with a bare lower trunk, pine-broad a silver fir, pine-slender a subalpine fir (kept full enough
to read as cover) and pine-layered a fir with open tiers.

Broadleaf and volcanic trees, birches and willows are exported from sources/forest.blend by build_forest.py.
Apple trees are exported from sources/orchards.blend by build_orchards.py. This generator retains only the
parameter-grown conifers, palms, cacti and ferns, and the bare tree.
Woody shrubs use sources/shrubs.blend, sources/desert-shrubs.blend and build_shrubs.py.

A conifer's winter form is a material variant (mmSnow): the snow cutout, with a colour scale that turns the
species' leaf tint grey. pine-tall-snow is its species' geometry with that variant applied, as a file of its own;
tree-dead-snow carries caps of snow (snow_cap) on its limbs. Afterwards refresh the quads with python
tools/prepare_tree_lods.py <names>. --out writes the GLBs into another board folder (its textures must resolve as ../textures from its
vegetation folder) and leaves the manifest alone.
"""
import json
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

MM = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(MM / 'tools'))
from glb_geometry import display, linear, read_glb, write_glb  # noqa: E402

BOARD = MM / 'data/models/board'
MANIFEST = MM / 'tools/board-models/manifest.json'
HEIGHT = 30.0
# Each family's triangle ceilings per level, about what its full design needs (a plant fills them only so far):
# broadleaf crowns carry twigs and side shoots on the two near levels. Shrubs and orchards set their own.
BUDGETS = {'broadleaf': (1600, 410, 96), 'conifer': (1600, 300, 96), 'palm': (1500, 410, 96),
           'cactus': (1000, 300, 96)}
# Each cutout's stem: U at its base on the bottom edge; V from the base to the tip (V runs down the image).
STEMS = {'conifer': .55, 'broadleaf': .42}
BASE_V, TIP_V = .985, .02
WINTER = ('pine-tall-snow', 'tree-dead-snow')

# Conifers: crown base and widest radius as shares of the height, the envelope's exponent (1 a cone, less is fuller),
# whorls, branches per whorl and between whorls, branch angles at the top and the bottom of the crown (degrees), sag
# and tip upturn (shares of the reach), the side shoots' droop at the stem and the tip at the top and the bottom of the
# crown (degrees), the card's width over its reach, trunk radius at the foot, bark and leaf tints (display RGB) and
# dead branch stubs below the crown.
CONIFERS = {
    'pine': dict(seed=1, base=.05, radius=.32, exponent=.85, whorls=13, per_whorl=5, between=2, angles=(42, -18),
                 sag=(.05, .32), upturn=(0, .3), droop=((18, 30), (40, 62)), width=.85, trunk=.55,
                 bark=(.44, .37, .33), leaves=(.78, .93, .7), stubs=0),
    'pine-tall': dict(seed=2, base=.28, radius=.28, exponent=.8, whorls=12, per_whorl=5, between=2, angles=(45, -12),
                      sag=(.05, .28), upturn=(0, .28), droop=((18, 28), (36, 58)), width=.82, trunk=.55,
                      bark=(.47, .39, .34), leaves=(.76, .88, .62), stubs=14),
    'pine-broad': dict(seed=3, base=.04, radius=.4, exponent=.92, whorls=12, per_whorl=6, between=2,
                       angles=(38, -6), sag=(.04, .14), upturn=(0, .12), droop=((10, 18), (18, 32)), width=.9,
                       trunk=.62, bark=(.52, .49, .46), leaves=(.72, .88, .8), stubs=0),
    'pine-slender': dict(seed=4, base=.03, radius=.26, exponent=.75, whorls=16, per_whorl=4, between=1,
                         angles=(48, -26), sag=(.06, .3), upturn=(0, .18), droop=((22, 34), (40, 60)), width=.85,
                         trunk=.42, bark=(.5, .45, .41), leaves=(.74, .9, .79), stubs=0),
    'pine-layered': dict(seed=5, base=.2, radius=.37, exponent=.75, whorls=8, per_whorl=7, between=0,
                         angles=(30, -4), sag=(.03, .12), upturn=(.05, .22), droop=((10, 16), (16, 28)), width=.9,
                         trunk=.6, bark=(.48, .4, .35), leaves=(.88, .98, .6), stubs=8),
}
# The two nearest levels grow the same whorls. The middle one drops every sixth main branch and the
# smaller shoots between tiers. From farther away a sparse spiral of wide sprays and two crossed cores
# covers the crown even when the horizontal branches turn edge-on. The renderer projects the last mesh at load time.
CONIFER_LEVELS = (
    dict(spiral=0, skip=0, width=1, sprays=True, sides=6, rings=7, core=3, leader=2, core_width=1.1),
    dict(spiral=0, skip=6, width=1.55, sprays=False, sides=5, rings=3, core=2, leader=1, core_width=1.6),
    dict(spiral=.3, skip=0, width=2.8, sprays=False, sides=4, rings=2, core=2, leader=1, core_width=2.1))

# Broadleaf trees: the fork's height and the crown ellipsoid's centre height, horizontal and vertical radii as shares
# of the height; trunk radius at the foot; limbs, their angle from the vertical (degrees) and how far above their
# origin they end (shares of the vertical radius); whether a leader runs to the top with the limbs along it; twigs per
# limb; leaf clumps at LOD0 and their size (share of the horizontal radius); how far the clumps hang (0 up, 1 down);
# how far the cards lie flat (0 any way, 1 level, beech sprays); whether curtains hang to near the ground; bark role,
# bark and leaf tints (display RGB). Optional: `floor`, the shade of the innermost clumps (.66; an open crown is
# lighter inside), `deep`, the share of clumps set deeper in the crown, `shell`, how far the limbs reach out,
# `lobes`, how far past the shell each limb's lobe reaches (1 to 1.15), `scatter`, how far cards turn from the crown's
# normal (.3), `even`, clumps spread evenly over a mound rather than in lobes about the limbs, and `far`, the middle
# level's card size (1; overlapping fine twig fans need less).
# A willow's dome of clumps reaches down to this height on its crown's unit ellipsoid.
WILLOW_DOME = .4
# How each level thins a broadleaf tree: clumps (share), crossed cards per clump, card size, twigs (share), forks per
# twig, limbs kept, limb and twig sides, limb segments, trunk sides and rings; with few clumps they spread evenly over
# the crown. A far level thinned to fit its budget widens its cards to keep the near level's cover. `reach`: how far
# (in card sizes) a spray's base may lie from the wood before a twig grows out to it.
BROADLEAF_LEVELS = (
    dict(clumps=2, cards=1, size=1, twigs=2, forks=1, limbs=99, limb_sides=4, twig_sides=3, segments=3, sides=6,
         rings=4, even=False, reach=.6),
    dict(clumps=.6, cards=1, size=1.8, twigs=.5, limbs=4, limb_sides=3, twig_sides=3, segments=2, sides=5, rings=2,
         even=False, cover=True, reach=1),
    dict(clumps=.17, cards=1, size=2.9, twigs=0, limbs=3, limb_sides=3, twig_sides=3, segments=1, sides=4, rings=1,
         even=True, cover=True))
# The bare tree: a grown skeleton of bleached wood (bare_skeleton);
# `radius`, its crown's widest radius as a share of the height, narrow enough for several to stand in a hex; `swell`,
# how much thicker each level draws the wood it keeps, standing in for the twigs it drops; `branches`, the far level's.
# Woody shrub families use the editable Blender sources and shared forest exporter (build_shrubs.py).
DRY = {
    'tree-dead': dict(source='tree-dead', budgets=(12000, 1800, 180), seed=51, radius=.5, swell=(1, 1.3, 1.8), branches=15,
                      bark_role='bark', bark_texture='dead-wood', bark_maps=('albedo', 'normal', 'orm'),
                      bark=(.8, .78, .74), leaves=(1, 1, 1), cutout='twig', far=.95),
}
# Cinder trees of the volcano biome, grown like ohia lehua on lava: a gnarled, buttressed trunk whose unequal forks
# divide at staggered heights, under a crown of rust and copper flush (bronze-olive inside). tree-volcano-crown is a
# mature open-grown ohia, tree-volcano-forked a many-trunked spreading one (after pohutukawa), tree-volcano-spire a
# young upright one. Optional keys used here: `gnarl`, `buttress`, `collar` (the root collar's reach), `stagger`,
# `palette` (inner and outer leaf tints).
# Palms: crown height, the trunk's bend (its bezier control and top offsets, shares of the height), foot and crown
# radii, fronds and their reach (share of the height), their elevations from the youngest to the oldest (degrees), sag
# (shares of the reach), the leaflets' fold (degrees: up in a V, or hanging below 0) and the card's width over its
# reach, dead fronds hanging under the crown and their tint, the radius of a frond's bare stalk where it leaves the
# trunk (a share of the crown's radius) and the `root` V where the scan's leaflets begin: below it lies only its
# hairline stem. palm is a date palm, palm-bent a coconut palm. The far levels' fewer fronds are wider (`mid_spread`,
# `far_spread`), to keep the crown's cover.
PALMS = {
    'palm': dict(seed=31, stalk=.27, root=.70, crown=.76, curve=(.054, .045), trunk=1.03, top=.76, fronds=32, reach=.48, elevations=(83, 6),
                 sag=(.08, .82), fold=18, width=.43, mid_spread=1.04, dead=7, dry=(1.16, .88, .57),
                 cutout='date-palm-frond', natural=True,
                 bark_role='bark-palm', bark_texture='palm-bark', bark_maps=('albedo', 'normal', 'orm'),
                 bark=(.98, .94, .87), leaves=(.901, .94, .863), winter=False),
    'palm-bent': dict(seed=32, stalk=.27, root=.90, crown=.77, curve=(.19, .27), trunk=.71, top=.46, fronds=25, reach=.54,
                      elevations=(76, 3), sag=(.13, 1.02), fold=-18, width=.34, mid_spread=1.38, dead=4,
                      dry=(1.16, .9, .6), natural=True,
                      cutout='palm-frond', bark_role='bark-palm', bark_texture='palm-bark',
                      bark_maps=('albedo', 'normal', 'orm'), bark=(.98, .95, .9), leaves=(.87, .915, .807),
                      winter=False),
    'palm-compact': dict(seed=231, stalk=.27, root=.70, crown=.79, curve=(.015, .029), trunk=.83, top=.58, fronds=27, reach=.45,
                         elevations=(85, 14), sag=(.07, .66), fold=22, width=.45, dead=5,
                         dry=(1.13, .90, .60), natural=True, cutout='date-palm-frond',
                         bark_role='bark-palm', bark_texture='palm-bark', bark_maps=('albedo', 'normal', 'orm'),
                         bark=(.98, .95, .89), leaves=(.872, .93, .844), winter=False),
    'palm-arching': dict(seed=232, stalk=.27, root=.90, crown=.77, curve=(-.08, .10), trunk=.73, top=.53, fronds=29, reach=.45,
                         elevations=(80, 5), sag=(.12, .94), fold=-12, width=.35, dead=4,
                         dry=(1.16, .90, .62), natural=True, cutout='palm-frond',
                         bark_role='bark-palm', bark_texture='palm-bark', bark_maps=('albedo', 'normal', 'orm'),
                         bark=(.97, .95, .89), leaves=(.879, .915, .826), winter=False),
    # The jungle's understory: a fern clump, fronds arching from a stub of rhizome. Its middle level keeps the near
    # crown at the near cards' width (`kept_crown`: level overrides), so it covers what the near level does.
    'foliage-jungle': dict(seed=69, height=18, budgets=(1300, 240, 96), crown=.03, curve=(0, 0), trunk=.35, top=.3,
                           fronds=36, reach=.62, elevations=(84, 10), sag=(.15, .95), fold=18, width=.58, dead=4, natural=True,
                           dry=(.95, .8, .55), cutout='fern', bark_role='bark', bark_maps=('albedo', 'normal', 'orm'),
                           bark=(.4, .35, .3), leaves=(.791, .916, .678), winter=False,
                           kept_crown={0: dict(segments=5)}, mid_spread=1.7),
}
PALM_LEVELS = (dict(fronds=1, segments=3, fold=True, dead=1, sides=8, rings=10, width=1),
               dict(fronds=.55, segments=2, fold=False, dead=.5, sides=6, rings=4, width=1.15),
               dict(fronds=.45, segments=1, fold=False, dead=.3, sides=4, rings=2, width=1.2))
# Saguaros: column radius at the foot, arms, their radius (share of the column's) and heights (shares of the height),
# the skin's ribs repeats around and whether they bloom (white flowers on the crown and arm tips). Every level keeps
# every arm, so the outline holds at a distance. cactus-young is a compact, asymmetrically branched form,
# cactus-old a many-armed veteran (`scatter`: its arms' uneven turn about the column); cactus-organ an organ pipe
# cactus, whose `stems` rise together from one foot instead of a column.
CACTI = {
    'cactus': dict(seed=41, trunk=1.17, arms=4, arm=.72, heights=(.24, .66), reach=(4.8, 8.1), around=3, flowers=False,
                   bark=(.94, .98, .93), weather=.72, tilt=5.3, gnarl=.21),
    'cactus-flowers': dict(seed=42, trunk=1.05, arms=4, arm=.75, heights=(.24, .68), reach=(4.6, 8.5), around=3, flowers=True,
                           bark=(.96, .98, .94), weather=.48, tilt=5.6, gnarl=.32),
    'cactus-young': dict(seed=43, trunk=.97, arms=3, arm=.73, heights=(.33, .58), reach=(3.5, 5.9), around=3, flowers=False,
                         bark=(.91, .98, .94), weather=.32, tilt=6.1, gnarl=.27),
    'cactus-old': dict(seed=44, trunk=1.36, arms=6, arm=.67, heights=(.12, .61), reach=(4.3, 9), forks=2,
                       scatter=.24, around=3, flowers=False,
                       bark=(.98, .96, .89), weather=1, tilt=7.1, gnarl=.43),
    'cactus-organ': dict(seed=45, trunk=.86, arms=0, arm=.7, heights=(.3, .6), around=2, flowers=False,
                         bark=(.91, .97, .93), weather=.56, tilt=5.3, gnarl=.32, stems=9),
}
for spec in CACTI.values():
    spec.update(bark_role='cactus', bark_texture='cactus-skin', bark_maps=('albedo', 'normal', 'orm'),
                canopy_role='flower-cutout', cutout='cactus-flower', leaves=(1, 1, 1), winter=False,
                budgets=(3600, 950, 420))
CACTUS_LEVELS = (dict(sides=24, rings=9, cap=3, arm_sides=16, arm_rings=9, arm_cap=3, blossoms=3),
                 dict(sides=10, rings=5, cap=2, arm_sides=8, arm_rings=5, arm_cap=2, blossoms=2),
                 dict(sides=6, rings=3, cap=1, arm_sides=5, arm_rings=3, arm_cap=1, blossoms=2))


def variants(plants):
    """Every shrub family grows three shapes, each its own seed: the second lower and wider, the third taller and
    narrower (a fern clump: its fronds longer or shorter)."""
    grown = {}
    for name, spec in plants.items():
        grown[name] = spec
        for k, wide in ((2, 1.15), (3, .88)) if name.startswith('foliage-') else ():
            if isinstance(spec['crown'], tuple):
                centre, rx, rz = spec['crown']
                shape = dict(crown=(centre / wide ** .5, rx * wide, rz / wide))
            else:
                shape = dict(reach=spec['reach'] * wide, fronds=round(spec['fronds'] / wide))
            grown[f'{name}-{k}'] = dict(spec, seed=spec['seed'] * 7 + k, **shape)
    return grown


DRY, PALMS = variants(DRY), variants(PALMS)
# The sword fern's photograph is a yellower green than the other ferns'.
PALMS['foliage-jungle-3'].update(cutout='fern-tall', leaves=(.66, .88, .68), far_spread=2.2)
# The wide clump's low fronds keep their arch at the far level: a straight card would lie on the ground.
PALMS['foliage-jungle-2'].update(budgets=(1300, 240, 176), far_spread=1.65,
                                 kept_crown={0: dict(segments=5), 2: dict(segments=2)})
SPECIES = {**CONIFERS, **DRY, **PALMS, **CACTI}


def species(name):
    """The species a file grows: its own, or a winter form's (pine-tall-snow) bare species."""
    return name if name in SPECIES else name.removesuffix('-snow')


def family(name):
    name = species(name)
    return 'conifer' if name in CONIFERS else 'palm' if name in PALMS else 'cactus' if name in CACTI else 'broadleaf'


def snow_scale(spec):
    """The linear factor that turns the species' leaf tint grey on the snow cutout, its brightest channel kept."""
    tint = [linear(c) for c in spec['leaves']]
    return [round(max(tint) / c, 6) for c in tint]


MAPS = {'albedo': 'DIFFUSE', 'normal': 'NORMAL', 'orm': 'AMBIENT'}


def plant_maps(name, suffixes=MAPS):
    """An AO-only image uses its own red channel. Leave missing occlusion unbound."""
    for suffix in suffixes:
        role = MAPS[suffix]
        if suffix == 'orm' and not (BOARD / f'textures/vegetation/{name}_orm.png').is_file():
            if not (BOARD / f'textures/vegetation/{name}_ao.png').is_file():
                continue
            suffix = 'ao'
        yield role, f'../textures/vegetation/{name}_{suffix}.png'


def materials(kind, spec, snow):
    """The bark (or cactus skin) and the canopy's cutout. A tree with a winter variant carries it on the canopy (its
    winter file is that variant); a plant without one keeps its own cutout in winter, its snowy cards still taking the
    snow's response."""
    winter = spec.get('winter', True)
    cutout = spec.get('cutout', kind)
    if snow and winter:
        cutout = spec.get('snow_cutout', kind) + '-snow'
    canopy = {'id': spec.get('canopy_role', 'canopy-snow-cutout' if snow else 'canopy-cutout'),
              'diffuse': [1, 1, 1], 'roughness': 1, 'metallic': 0, 'alphaTest': .5, 'textures': [
                  {'id': 'canopy', 'type': role, 'wrapS': 33071, 'wrapT': 33071, 'filename': path}
                  for role, path in plant_maps(cutout + '-cutout')]}
    if winter and not snow:
        snowy = spec.get('snow_cutout', kind)
        winter_roles = {'DIFFUSE': 'baseColor', 'NORMAL': 'normal', 'AMBIENT': 'occlusion'}
        bound = {m['type'] for m in canopy['textures']}
        canopy['extras'] = {'mmSnow': {
            'name': 'canopy-snow-cutout',
            'textures': {winter_roles[role]: path for role, path in plant_maps(snowy + '-snow-cutout') if role in bound},
            'colourScale': snow_scale(spec)}}
    role = spec.get('bark_role', 'bark')
    texture = spec.get('bark_texture', 'forest-bark')
    bark = {'id': role, 'diffuse': [1, 1, 1], 'roughness': 1, 'metallic': 0,
            'textures': [{'id': role, 'type': kind, 'filename': path}
                         for kind, path in plant_maps(texture, spec.get('bark_maps', ('albedo',)))]}
    return [bark, canopy]


def add(a, b, s=1.0):
    return [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s]


def sub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def length(v):
    return math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)


def normalized(v):
    size = length(v) or 1
    return [v[0] / size, v[1] / size, v[2] / size]


def dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def noise(*values):
    """A repeatable value in 0..1 from a position, the same at every level."""
    return math.sin(sum(v * k for v, k in zip(values, (127.1, 311.7, 74.7)))) * 43758.5453 % 1


def snow_uv(p, unit=1.0):
    """A cap of snow takes one level, opaque spot of the snowy leaf cutout for its pigment, never the leaf's outline.
    A small step along it keeps the texture frame defined."""
    return .801 + p[0] / unit * 2e-4, .687 + p[1] / unit * 2e-4


def snow_cap(points, corner, indices, unit=1.0):
    """Snow along the upper side of a branch, thick on level wood and thin or broken on steep wood. `points` are its
    centre line with radii, `corner` adds a vertex from its place and normal, `unit` is a board unit."""
    rows = []
    for i, point in enumerate(points):
        tangent = normalized(sub(points[min(i + 1, len(points) - 1)], points[max(0, i - 1)]))
        level = max(0, min(1, (.85 - abs(tangent[2])) / .45))
        share = level * (.7 + .5 * noise(*point[:3])) * (.35 if i == len(points) - 1 else 1)
        across = normalized([tangent[1], -tangent[0], 0]) if tangent[0] or tangent[1] else [1, 0, 0]
        up = cross(across, tangent)
        up = up if up[2] > 0 else [-c for c in up]
        # Narrower than the wood, whose dark flanks show on both sides of the snow.
        half, radius = (point[3] * .7 + .02 * unit) * share, point[3]
        crest = add(point, up, radius * .8 + (radius * .4 + .08 * unit) * share)
        left, right = ((add(add(point, across, half * s), up, radius * .45), add([c * s * .7 for c in across], up, .7))
                       for s in (-1, 1))
        rows.append((share, (left, (crest, up), right)))
    for (a, before), (b, after) in zip(rows, rows[1:]):
        if max(a, b) < .12:
            continue
        ring = [corner(p, normalized(n)) for p, n in (*before, *after)]
        places = [p for p, _ in (*before, *after)]
        for quad in ((0, 1, 4, 3), (1, 2, 5, 4)):
            i, j, k, m = quad
            if cross(sub(places[k], places[i]), sub(places[m], places[j]))[2] < 0:
                i, j, k, m = m, k, j, i
            indices.extend(ring[n] for n in (i, j, k, i, k, m))


def bezier(a, b, c, t):
    return [(1 - t) ** 2 * a[i] + 2 * (1 - t) * t * b[i] + t * t * c[i] for i in range(3)]


def along_line(points, share):
    """The point a share of the way along a polyline."""
    rest = share * sum(length(sub(b, a)) for a, b in zip(points, points[1:]))
    for a, b in zip(points, points[1:]):
        step = length(sub(b, a))
        if rest <= step or b is points[-1]:
            return add(a, sub(b, a), min(1.0, rest / step) if step else 0.0)
        rest -= step


@lru_cache(maxsize=None)
def bare_skeleton(seed, radius):
    """The bare tree's wood, grown from its seed: a short trunk with a flared foot forks low into crooked limbs that rise
    and spread to the crown (`radius`, a share of the height), each with side branches and those with twigs. Each branch is a polyline of [x, y, z, radius] starting on its parent (`parents`, -1 for the trunk), parents
    first."""
    rng = random.Random(seed)
    reach, fork = radius * HEIGHT, HEIGHT * .17
    branches, parents = [], []

    def envelope(z):
        """The crown's horizontal radius at height z: an ellipsoid widest at 0.6 of the height."""
        return reach * math.sqrt(max(.04, 1 - ((z - HEIGHT * .6) / (HEIGHT * .5)) ** 2))

    def grow(start, heading, span, radii, parent, segments, crook, rise):
        points, p, d = [[*start, radii[0]]], list(start), normalized(heading)
        for k in range(1, segments + 1):
            # Dead wood grows crooked: each stretch turns a little and rises toward the light.
            d = normalized(add(add(d, [rng.uniform(-crook, crook) for _ in range(3)]), [0, 0, rise]))
            q = add(p, d, span / segments)
            # The crown's envelope turns wood that reaches past it back in.
            radial, limit = math.hypot(q[0], q[1]), envelope(q[2])
            if radial > limit:
                q[0], q[1] = q[0] * limit / radial, q[1] * limit / radial
            q[2] = min(q[2], HEIGHT)
            d, p = normalized(sub(q, p)), q
            points.append([*p, radii[0] + (radii[1] - radii[0]) * k / segments])
        branches.append(points)
        parents.append(parent)
        return len(branches) - 1

    def along(points, share):
        """The point, direction and radius at `share` of a polyline's length, and its length."""
        lengths = [length(sub(b[:3], a[:3])) for a, b in zip(points, points[1:])]
        target = share * sum(lengths)
        for (a, b), span in zip(zip(points, points[1:]), lengths):
            if target <= span or b is points[-1]:
                s = min(1.0, target / (span or 1))
                return ([a[c] + (b[c] - a[c]) * s for c in range(3)], normalized(sub(b[:3], a[:3])),
                        a[3] + (b[3] - a[3]) * s, sum(lengths))
            target -= span

    def sprout(parent, count, spread, share, radius, depth):
        """`count` side branches along a parent, leaving it `spread` degrees apart round it, `share` of its length long
        (less toward its tip), `radius` of its radius there thick; with twigs of their own above depth 2."""
        points = branches[parent]
        phase = rng.uniform(0, math.tau)
        for c in range(count):
            place = .22 + .7 * (c + rng.uniform(.2, .8)) / count
            at, tangent, r, total = along(points, place)
            phase += 2.39996
            side = normalized(cross(tangent, [math.cos(phase), math.sin(phase), .3]))
            angle = math.radians(rng.uniform(*spread))
            heading = add([x * math.cos(angle) for x in tangent], side, math.sin(angle))
            child = grow(at, heading, max(1.2, total * (1.2 - place) * rng.uniform(*share)), (r * radius, max(.018, r * radius * .25)),
                         parent, (3, 2, 1)[depth - 1], (.2, .3, .4)[depth - 1], (.06, .03, .02)[depth - 1])
            if depth < 3:
                sprout(child, rng.randint(*((3, 5) if depth == 1 else (2, 4))), (30, 55), (.5, .8), .62, depth + 1)

    # The trunk, flared at its foot and leaning a little, forks at `fork`.
    lean = [rng.uniform(-.3, .3), rng.uniform(-.3, .3)]
    branches.append([[0, 0, 0, 1.35], [lean[0] * .3, lean[1] * .3, .9, 1.0], [lean[0], lean[1], fork, .82]])
    parents.append(-1)
    count = rng.randint(5, 6)
    azimuth = rng.uniform(0, math.tau)
    for k in range(count):
        azimuth += math.tau / count * rng.uniform(.8, 1.2)
        # Every other limb rises steeper, so the crown has a top.
        tilt = math.radians(rng.uniform(16, 28) if k % 2 else rng.uniform(32, 48))
        heading = [math.cos(azimuth) * math.sin(tilt), math.sin(azimuth) * math.sin(tilt), math.cos(tilt)]
        start, _, _, _ = along(branches[0], rng.uniform(.82, 1.0))
        limb = grow(start, heading, (HEIGHT - fork) * rng.uniform(.95, 1.05),
                    (rng.uniform(.5, .62), .08), 0, 5, .14, .05)
        sprout(limb, rng.randint(4, 6), (32, 55), (.45, .7), .55, 1)
    return {'branches': branches, 'parents': parents, 'seed': seed}


class Tree:
    """One level's geometry: interleaved vertices and the bark and canopy index lists."""

    def __init__(self, kind, spec, rng, snow=False):
        self.kind, self.spec, self.rng, self.snow = kind, spec, rng, snow
        self.vertices, self.parts = [], {'bark': [], 'canopy': []}
        # A slight lean, or a strong one (`tilt`, an old orchard tree).
        self.lean = [rng.uniform(-.25, .25) * spec.get('tilt', 1) for _ in range(2)]
        self.stem = STEMS.get(spec.get('cutout', kind), .5)
        # A gnarled trunk wanders about its lean (`gnarl`, units), each tree its own way.
        self.gnarl = [rng.uniform(0, math.tau) for _ in range(2)] if spec.get('gnarl') else None
        if kind == 'conifer':
            # The sprays must not advance the random stream shared by the two near levels.
            self.needles = random.Random(spec['seed'] * 1291)
            self.crown_base = spec['base'] * HEIGHT
        elif kind == 'broadleaf' and not spec.get('source'):
            centre, rx, rz = spec['crown']
            self.centre = [0, 0, centre * HEIGHT]
            self.radii = (rx * HEIGHT, rz * HEIGHT)
            self.fork = spec['fork'] * HEIGHT

    def vertex(self, p, n, color, uv):
        self.vertices.extend([*p, *n, *color, 1.0, *uv])
        return len(self.vertices) // 12 - 1

    def axis(self, z):
        """The trunk's centre at height z: straight, with a slight lean that grows toward the top."""
        t = (z / HEIGHT) ** 2
        x, y = self.lean[0] * t, self.lean[1] * t
        if self.gnarl:
            # Broad bends rather than kinks, none at the foot.
            bend = self.spec['gnarl'] * min(1, z / 3)
            x += bend * math.sin(z * .32 + self.gnarl[0])
            y += bend * math.sin(z * .27 + self.gnarl[1])
        return [x, y, z]

    def trunk_radius(self, z):
        foot = self.spec['trunk']
        if self.kind == 'conifer':
            return foot * max(0.0, 1 - z / (HEIGHT * .97)) ** 1.6 * (1 + .55 * math.exp(-z / .7)) + .03
        return foot * (1 - .4 * min(1, z / max(self.fork, 1))) * (1 + .55 * math.exp(-z / .7))

    def surface(self, grid, normals, colors, uvs, above=None):
        """Both faces of a canopy grid of rows of points, or only the one on the side of `above`; each cell is two
        triangles a face."""
        # Both faces share position, foliage normal, tint and UV. Reverse just the winding.
        ids = [[self.vertex(p, normals[i][j], colors[i][j], uvs[i][j]) for j, p in enumerate(row)]
               for i, row in enumerate(grid)]
        faces = (1, -1)
        if above:
            a, b, c = grid[0][0], grid[0][1], grid[1][1]
            faces = (1 if sum(m * n for m, n in zip(cross(sub(b, a), sub(c, a)), above)) > 0 else -1,)
        for face in faces:
            for i in range(len(grid) - 1):
                for j in range(len(grid[0]) - 1):
                    a, b, c, d = ids[i][j], ids[i][j + 1], ids[i + 1][j + 1], ids[i + 1][j]
                    self.parts['canopy'].extend((a, b, c, a, c, d) if face == 1 else (a, c, b, a, d, c))

    def trunk(self, sides, rings, top, shade_from):
        """The trunk up to `top`, rings crowding at the flare; above `shade_from` it stands in the crown's shade."""
        spec = self.spec
        heights = [top * (k / rings) ** 1.6 for k in range(rings + 1)]
        lobes = self.rng.uniform(0, math.tau)
        circumference = math.tau * spec['trunk']
        ids = []
        for z in heights:
            centre, radius = self.axis(z), self.trunk_radius(z)
            flare = math.exp(-z / spec.get('collar', .7))
            # The root collar is darker with soil and moss.
            shade = (.8 + .2 * min(1, z / 2.5)) * (1 - .4 * min(1, max(0, z - shade_from) / 3))
            row = []
            for k in range(sides + 1):
                angle = math.tau * k / sides
                # The flare spreads into root buttresses.
                r = radius * (1 + spec.get('buttress', .22) * flare * math.cos(3 * angle + lobes))
                if 'buttress' in spec:
                    # Uneven lobes: a fifth harmonic breaks the three into a gnarled foot.
                    r *= 1 + .4 * spec['buttress'] * flare * math.cos(5 * angle + 2 * lobes)
                direction = [math.cos(angle), math.sin(angle), 0]
                row.append(self.vertex([centre[0] + direction[0] * r, centre[1] + direction[1] * r, z],
                                       normalized([direction[0], direction[1], .15 + .6 * flare]),
                                       [c * shade for c in spec['bark']], [k / sides * 2, -z / (circumference * 1.6)]))
            ids.append(row)
        # The trunk is closed: its outside faces alone.
        for i in range(rings):
            for j in range(sides):
                a, b, c, d = ids[i][j], ids[i][j + 1], ids[i + 1][j + 1], ids[i + 1][j]
                self.parts['bark'].extend((a, b, c, a, c, d))

    def tube(self, points, radii, sides, shade, around=1, cap=0, cactus_skin=False, aspect=1.6, tint=(1, 1, 1)):
        """A bark tube along points, its rings turned by a parallel frame so it never twists, its texture repeating
        `around` times about it. Its last `cap` rings close it as a dome, their normals turning up the tube's end."""
        circumference = math.tau * self.spec['trunk']
        tangent = normalized(sub(points[1], points[0]))
        side = normalized(cross(tangent, [0, 0, 1] if abs(tangent[2]) < .9 else [1, 0, 0]))
        travelled, ids = 0.0, []
        for i, (point, radius) in enumerate(zip(points, radii)):
            if i:
                travelled += length(sub(point, points[i - 1]))
                tangent = normalized(sub(points[min(i + 1, len(points) - 1)], points[i - 1]))
                side = normalized(cross(cross(tangent, side), tangent))
            other = cross(tangent, side)
            tilt = math.pi / 2 * max(0, i - (len(points) - 1 - cap)) / cap if cap else 0
            row = []
            for k in range(sides + 1):
                angle = math.tau * k / sides
                direction = add([c * math.cos(angle) for c in side], other, math.sin(angle))
                normal = normalized(add([c * math.cos(tilt) for c in direction], tangent, math.sin(tilt)))
                color = [c * shade * t for c, t in zip(self.spec['bark'], tint)]
                u = k / sides * around
                r = radius
                if self.kind == 'palm' and self.spec.get('natural'):
                    along = point[2] / (HEIGHT * self.spec['crown'])
                    damp = .77 + .23 * math.sin(along * math.pi)
                    # Weathered bark is grey-brown; soil and moss darken its foot, which spreads unevenly.
                    foot = math.exp(-point[2] / 1.2)
                    damp *= 1 - .24 * foot
                    color = [min(1, c * damp * tone) for c, tone in zip(color, (1.0, .955, .87))]
                    r *= 1 + .06 * foot * math.cos(3 * angle + self.spec['seed'])
                    u += .023 * math.sin(2 * angle + point[2] * .44)
                if cactus_skin:
                    # The cactus material shades four ribs per repeat with their crests at (i + .5) / 4.
                    # Only the near meshes need those valleys in the silhouette.
                    if sides >= around * 8:
                        r *= .94 + .06 * math.cos(k / sides * around * 4 * math.tau)
                    u += .125
                    # The axils receive less skylight where an arm meets the trunk.
                    if points[0][2] > 0:
                        shade_at_joint = 1 - .32 * math.exp(-travelled / (self.spec['trunk'] * 1.6))
                        color = [c * shade_at_joint for c in color]
                    # Corking belongs to the old foot, not to a repeating patch up every arm. The irregular boundary
                    # and slow pigmentation changes keep the stem from reading as a manufactured green extrusion.
                    age = self.spec['weather'] * math.exp(-max(0, point[2]) / 5.8)
                    age *= .82 + .18 * math.sin(3 * angle + self.spec['seed'])
                    pigment = 1.0 + .105 * math.sin(point[2] * .58 + 2 * angle + self.spec['seed'])
                    pigment *= 1 - .21 * math.exp(-max(0, point[2]) * .85)
                    color = [min(1, pigment * (c * (1 - age) + old * age))
                             for c, old in zip(color, (1, .60, .32))]
                row.append(self.vertex(add(point, direction, r), normal, color,
                                       [u, -travelled * around / (circumference * aspect)]))
            ids.append(row)
        for i in range(len(points) - 1):
            for j in range(sides):
                a, b, c, d = ids[i][j], ids[i][j + 1], ids[i + 1][j + 1], ids[i + 1][j]
                self.parts['bark'].extend((a, b, c, a, c, d))

    def stubs(self, count, draw):
        """Dead branch stubs on the trunk below the crown: thin three-sided spikes angled down."""
        rng = self.rng
        for _ in range(count):
            z = rng.uniform(2.5, self.crown_base * 1.05)
            azimuth = rng.uniform(0, math.tau)
            direction = [math.cos(azimuth), math.sin(azimuth), 0]
            centre, radius = self.axis(z), self.trunk_radius(z)
            reach = rng.uniform(.8, 2.0) * (1 - .4 * z / max(self.crown_base, 1))
            tip = add(add(centre, direction, radius + reach), [0, 0, -reach * rng.uniform(.2, .6)])
            side = [-direction[1], direction[0], 0]
            thick = .07 + .03 * rng.random()
            if not draw:
                continue
            ring = [add(add(add(centre, direction, radius * .7), side, thick * math.cos(a)),
                        [0, 0, thick * math.sin(a)]) for a in (0, math.tau / 3, 2 * math.tau / 3)]
            color = [c * .82 for c in self.spec['bark']]
            for k in range(3):
                a, b = ring[k], ring[(k + 1) % 3]
                n = normalized(cross(sub(b, a), sub(tip, a)))
                self.parts['bark'].extend(self.vertex(p, n, color, uv)
                                          for p, uv in ((a, (0, 0)), (b, (.25, 0)), (tip, (.12, -.4))))

    # Conifers

    def reach(self, z):
        """The conifer crown's radius at height z."""
        t = (HEIGHT - z) / (HEIGHT - self.crown_base)
        if t <= 0:
            return 0
        t = min(t, 1)
        # Open-grown crowns round off a little at their lowest whorls.
        return self.spec['radius'] * HEIGHT * t ** self.spec['exponent'] * (1 - .18 * max(0, t - .88) / .12)

    def cone_normal(self, p):
        """The conifer crown's outward normal at p: the cone's normal near its surface, turning up toward the trunk."""
        centre = self.axis(p[2])
        dx, dy = p[0] - centre[0], p[1] - centre[1]
        r = math.hypot(dx, dy)
        slope = self.spec['radius'] * HEIGHT / (HEIGHT - self.crown_base)
        w = min(1, r / max(self.reach(p[2]), 1e-3))
        cone = normalized([dx / (r or 1), dy / (r or 1), slope + .25])
        return normalized([cone[0] * w, cone[1] * w, cone[2] * w + (1 - w)])

    def branch(self, z, azimuth, reach, t, level, keep):
        """A bough from the trunk at height z, its relative crown depth t (0 at the top, 1 at the base)."""
        spec, rng = self.spec, self.rng
        lerp = lambda pair: pair[0] + (pair[1] - pair[0]) * t  # noqa: E731
        elevation = math.radians(lerp(spec['angles']) + rng.uniform(-6, 6))
        sag, upturn = lerp(spec['sag']) * rng.uniform(.8, 1.2), lerp(spec['upturn']) * rng.uniform(.7, 1.3)
        # The flat card keeps a little of the droop as a lowered stem line.
        droop = [math.radians(lerp((a, b)) + rng.uniform(-5, 5)) * .35 for a, b in zip(*spec['droop'])]
        roll = math.radians(rng.uniform(-10, 10))
        mirror = rng.random() < .5
        direction = [math.cos(azimuth), math.sin(azimuth), 0]
        # The spray's narrow base passes behind the trunk, so its full width starts at the trunk.
        start = add(self.axis(z), direction, -.1 * reach)
        reach *= 1.1
        half = reach * level['width'] * spec['width'] * .5
        tint = self.tint()
        # Even a culled branch consumes the same draws so the next whorl grows in the same direction.
        if not keep:
            return

        def spine(s):
            """The bough's centre line at share s of its reach: the point, its heading, its side and its upper side."""
            rise = reach * (math.tan(elevation) * s - sag * s * s + upturn * s ** 3)
            slope = math.tan(elevation) - 2 * sag * s + 3 * upturn * s * s
            tangent = normalized(add(direction, [0, 0, slope]))
            side = normalized(cross([0, 0, 1], tangent))
            up = normalized(cross(tangent, side))
            side = add([c * math.cos(roll) for c in side], up, math.sin(roll))
            return add(add(start, direction, reach * s), [0, 0, rise]), tangent, side, normalized(cross(tangent, side))

        # The inner crown is dark: shade by the distance from the trunk and the depth in the crown.
        inner = .66 + .1 * (1 - t)
        # Near by, sprays grow along the bough and only a short card under them is rooted on the trunk.
        share = 1
        if level['sprays']:
            share = .62
            self.sprays(spine, reach, tint, inner - .1)
        edges = (0.0, 1.0) if not mirror else (1.0, 0.0)
        rows, normals, colors, uvs = [], [], [], []
        for along, v in ((0, BASE_V), (1, TIP_V)):
            s = along * share
            point, _, side, up = spine(s)
            wide, angle = half * share, droop[along]
            # The lowest branches rest on the ground rather than passing through it.
            row = [[p[0], p[1], max(p[2], .05)] for p in
                   (add(add(point, side, wing * math.cos(angle)), up, -wide * math.sin(angle)) for wing in (wide, -wide))]
            rows.append(row)
            # Out along the branch its top faces the sky, so whorl tops catch the sun from above.
            normals.append([normalized(add([c * (1 - .6 * s) for c in self.cone_normal(p)], up, .6 * s))
                            for p in row])
            # New growth lightens the tips.
            shade = (inner + (1 - inner) * s) * (1 + .15 * s ** 2)
            colors.append([[c * shade for c in tint]] * 2)
            uvs.append([[edge, v] for edge in edges])
        self.surface(rows, normals, colors, uvs, [0, 0, 1] if level['sprays'] and elevation < 0 else None)

    def sprays(self, spine, reach, tint, inner):
        """Needle sprays at their natural size along a bough: pairs that overlap toward its tip and hang to both
        sides, and one that ends it."""
        rng = self.needles
        pairs, size = max(1, round(reach * self.density / 1.5)), self.density ** -.4
        shoots = [(.16 + .72 * (k + .5) / pairs, turn) for k in range(pairs) for turn in (1, -1)] + [(.8, 0)]
        for s, turn in shoots:
            s += rng.uniform(-.03, .03)
            angle = math.radians(62 - 30 * s + rng.uniform(-8, 8)) * turn
            hang = math.radians(rng.uniform(8, 26)) if turn else math.radians(rng.uniform(-4, 10))
            span = size * (max(1.4, reach * (.56 - .33 * s) * rng.uniform(.85, 1.15)) if turn else max(1.5, reach * .34))
            # No spray reaches out past its bough, so the crown keeps its width.
            s = max(0, min(s, 1 - span * math.cos(angle) / reach))
            point, tangent, side, up = spine(s)
            heading = add([c * math.cos(angle) for c in tangent], side, math.sin(angle))
            self.spray(point, add(heading, up, -math.tan(hang)), up, span, tint,
                       [inner + (1 - inner) * min(1, s + along * span / reach) for along in (0, 1)])

    def spray(self, point, heading, up, span, tint, shades):
        """One needle spray that lies on the side of `up`, dark at its foot. One that hangs shows the camera only
        its upper face."""
        stem, heading = STEMS['conifer'], normalized(heading)
        across = normalized(cross(up, heading))
        above = normalized(cross(heading, across))
        wide = span * .84
        flip = self.needles.random() < .5
        # Sprays that rest on the ground lie over one another, never in one plane.
        floor = .05 + .5 * self.needles.random()
        rows, normals, colors, uvs = [], [], [], []
        # A foot below V .97 marks a spray of a bough, not one rooted on the trunk.
        for along, v, shade in zip((0, 1), (.965, TIP_V), shades):
            centre = add(point, heading, span * along)
            row = [add(centre, across, wide * k) for k in ((-stem, 1 - stem) if flip else (stem - 1, stem))]
            rows.append([[p[0], p[1], max(p[2], floor)] for p in row])
            normals.append([normalized(add([c * .5 for c in self.cone_normal(p)], above, .7)) for p in row])
            colors.append([[c * shade * (.8 + .2 * along) for c in tint]] * 2)
            uvs.append([[0, v], [1, v]] if flip else [[1, v], [0, v]])
        self.surface(rows, normals, colors, uvs, above if heading[2] < .1 else None)

    def upright(self, z0, z1, width, azimuth, shade):
        """A vertical card standing on the axis (the leader and the dark core), the spray pointing up."""
        side = [math.cos(azimuth), math.sin(azimuth), 0]
        stem = STEMS['conifer']
        rows, normals, colors, uvs = [], [], [], []
        for z, v in ((z0, BASE_V), (z1, TIP_V)):
            centre = self.axis(z)
            row = [add(centre, side, width * stem), add(centre, side, -width * (1 - stem))]
            rows.append(row)
            normals.append([normalized(add([0, 0, 1], self.cone_normal(p), .5)) for p in row])
            colors.append([[c * shade for c in self.spec['leaves']]] * 2)
            uvs.append([[0, v], [1, v]])
        self.surface(rows, normals, colors, uvs)

    def conifer(self, level, thinning):
        spec, rng = self.spec, self.rng
        self.trunk(level['sides'], level['rings'], HEIGHT * .95, self.crown_base)
        if level['sprays']:
            # Over its budget the near crown takes fewer, larger sprays; it keeps every bough.
            self.density, thinning = thinning, 1
        if level['spiral']:
            whorls = max(6, round(spec['whorls'] * spec['per_whorl'] * level['spiral'] * thinning))
            per_whorl, between = 1, 0
        else:
            self.stubs(spec['stubs'], level['sprays'])
            whorls = max(3, round(spec['whorls'] * thinning ** .6))
            per_whorl = max(3, round(spec['per_whorl'] * thinning ** .4))
            between = spec['between']
        leader = HEIGHT * .07
        top = HEIGHT - leader * .7
        # Internodes shorten toward the top, where the newest whorls sit.
        span = top - self.crown_base
        heights = [self.crown_base + span * (1 - (1 - k / whorls) ** 1.25) for k in range(whorls)]
        phase = rng.uniform(0, math.tau)

        canopy = self.parts['canopy']
        tiers = []

        def grow(z, azimuth, scale, keep):
            t = (top - z) / span
            reach = (self.reach(z) * rng.uniform(.82, 1.06) + .4) * scale
            self.branch(z, azimuth, reach, t, level, keep)

        ordinal = 0
        for k, z in enumerate(heights):
            first = len(canopy)
            z += rng.uniform(-.15, .15) * span / whorls
            phase += 2.39996
            count = per_whorl if (top - z) / span > .12 or per_whorl == 1 else max(3, per_whorl - 1)
            for b in range(count):
                keep = not level['skip'] or ordinal % level['skip'] != 2
                grow(z, phase + math.tau * (b + rng.uniform(-.18, .18)) / count, 1, keep)
                ordinal += 1
            # Smaller branches grow between the whorls.
            gap = (heights[k + 1] if k + 1 < whorls else top) - z
            for b in range(between):
                grow(z + gap * rng.uniform(.35, .65), phase + rng.uniform(0, math.tau), rng.uniform(.6, .78), level['sprays'])
            tiers.append(canopy[first:])
        core_start = len(canopy)
        if level['sprays']:
            # Short sprays clothe the trunk between the boughs, closer together where these are too small to hide it.
            for k in range(44):
                z = self.crown_base + span * (.06 + .92 * (k / 44) ** .8)
                angle = phase + k * 2.39996
                out = [math.cos(angle), math.sin(angle), 0]
                self.spray(add(self.axis(z), out, .06), add(out, [0, 0, 1], .8), [-c * .6 for c in out[:2]] + [.8],
                           1.7 + .17 * (top - z), self.tint(), (.6, .95))
        # A dark core of upright cards fills the crown between the branches.
        cores = level['core']
        for k in range(cores):
            z0 = self.crown_base + span * k / max(cores, 1) * .8
            z1 = z0 + span * (.38 if cores > 2 else .55)
            for turn in (0, math.pi / 2):
                self.upright(z0, z1, self.reach(z0) * level['core_width'], phase + k * 1.1 + turn, .64)
        leader_start = len(canopy)
        # The leader: the top shoot, crossed upright sprays reaching exactly the full height.
        for k in range(level['leader']):
            self.upright(HEIGHT - leader, HEIGHT, leader * .55, phase + k * math.pi / 2, 1.0)

        # Draw the upper crown first. Keep both faces of each spray together for mesh deduplication.
        if not level['spiral']:
            canopy[:] = (canopy[leader_start:] + [i for tier in reversed(tiers) for i in tier]
                         + canopy[core_start:leader_start])

    def tint(self):
        """The species' leaf tint, varied in value alone: the snow variant's colour scale must turn every card grey."""
        value = self.rng.uniform(.94, 1.06)
        return [c * value for c in self.spec['leaves']]

    # Broadleaf trees

    def depth(self, p):
        """How far p lies from the crown's centre toward its ellipsoid: 0 at the centre, 1 on it."""
        rx, rz = self.radii
        q = sub(p, self.centre)
        return math.sqrt((q[0] / rx) ** 2 + (q[1] / rx) ** 2 + (q[2] / rz) ** 2)

    def ellipsoid_normal(self, p):
        rx, rz = self.radii
        q = sub(p, self.centre)
        return normalized([q[0] / rx ** 2, q[1] / rx ** 2, q[2] / rz ** 2])

    def inside(self, p, limit):
        """p pulled toward the crown's centre until it lies within `limit` of the ellipsoid."""
        d = self.depth(p)
        return p if d <= limit else add(self.centre, sub(p, self.centre), limit / d)

    def shell(self, azimuth, z, share):
        """The point at `share` of the ellipsoid's horizontal radius at height z, toward azimuth."""
        rx, rz = self.radii
        h = max(0.0, 1 - ((z - self.centre[2]) / rz) ** 2)
        r = rx * math.sqrt(h) * share
        return [self.centre[0] + math.cos(azimuth) * r, self.centre[1] + math.sin(azimuth) * r, z]

    def skeleton(self, level, thinning=1.0):
        """Limbs from the fork (or along a leader) and their twigs, fewer as the level thins: lists of points with radii
        and ends for clumps."""
        spec, rng = self.spec, self.rng
        rx, rz = self.radii
        top = self.centre[2] + rz * .92
        fork = self.axis(self.fork)
        branches, tips = [], []
        phase = rng.uniform(0, math.tau)
        count = spec['limbs']
        limbs = []
        if spec['leader']:
            points = [self.axis(self.fork + (top - self.fork) * k / 3) for k in range(4)]
            radius = self.trunk_radius(self.fork)
            branches.append((points, [radius * (1 - .85 * k / 3) for k in range(4)], 'limb'))
        for i in range(count):
            phase += 2.39996
            azimuth = phase + rng.uniform(-.3, .3)
            if spec['leader']:
                origin = self.axis(self.fork + (top - self.fork) * (i + rng.uniform(.1, .7)) / count * .85)
            elif spec.get('stagger'):
                # Forks divide at different heights up the trunk, not all from one point.
                origin = self.axis(self.fork + rz * spec['stagger'] * rng.random())
            else:
                origin = fork
            lift = rz * rng.uniform(*spec['rise'])
            z = min(origin[2] + lift, self.centre[2] + rz * .8)
            end = self.shell(azimuth, z, rng.uniform(*spec.get('shell', (.72, .92))))
            span = length(sub(end, origin))
            angle = math.radians(rng.uniform(*spec['spread']))
            start = [math.sin(angle) * math.cos(azimuth), math.sin(angle) * math.sin(azimuth), math.cos(angle)]
            control = add(origin, start, span * .5)
            if spec['curtain']:
                # Willow limbs arch up and over before their curtains fall.
                control = add(control, [0, 0, span * .3])
            radius = self.trunk_radius(self.fork) * (.62 if count > 2 else .78) * (.5 if spec['leader'] else 1)
            if spec.get('stagger'):
                radius *= rng.uniform(.75, 1.1)
            limbs.append((origin, control, end, radius, span))
        limbs.sort(key=lambda limb: -limb[3] * limb[4])
        for origin, control, end, radius, span in limbs[:level['limbs']]:
            segments = level['segments']
            points = [bezier(origin, control, end, k / segments) for k in range(segments + 1)]
            radii = [max(.06, radius * (1 - .8 * k / segments)) for k in range(segments + 1)]
            branches.append((points, radii, 'limb'))
            tips.append((end, 1.0))
            twigs = round(spec['twigs'] * level['twigs'] * thinning)
            for _ in range(twigs):
                s = rng.uniform(.35, .85)
                base = bezier(origin, control, end, s)
                azimuth = math.atan2(end[1] - self.centre[1], end[0] - self.centre[0]) + rng.uniform(-1.2, 1.2)
                z = base[2] + rz * rng.uniform(-.25, .45)
                z = max(self.centre[2] - rz * .7, min(z, self.centre[2] + rz * .85))
                tip = self.inside(self.shell(azimuth, z, rng.uniform(.82, .98)), .95)
                middle = add(bezier(base, base, tip, .5), [0, 0, length(sub(tip, base)) * .12])
                twig = max(.04, radius * (1 - .8 * s) * .5)
                branches.append(([base, middle, tip], [twig, twig * .6, .03], 'twig'))
                tips.append((tip, .8))
                for _ in range(level.get('forks', 0)):
                    # A side shoot leaves the twig's outer half for its own part of the shell, so the gaps between
                    # the leaf clumps show wood branching all the way out.
                    shoot = bezier(base, middle, tip, rng.uniform(.4, .7))
                    turn = azimuth + rng.choice((-1, 1)) * rng.uniform(.35, .8)
                    z = shoot[2] + rz * rng.uniform(-.15, .35)
                    z = max(self.centre[2] - rz * .7, min(z, self.centre[2] + rz * .85))
                    end = self.inside(self.shell(turn, z, rng.uniform(.8, .97)), .95)
                    bend = add(bezier(shoot, shoot, end, .5), [0, 0, length(sub(end, shoot)) * .1])
                    branches.append(([shoot, bend, end], [twig * .6, twig * .4, .03], 'twig'))
                    tips.append((end, .6))
        return branches, tips

    def clump(self, centre, size, cards, hang, curtain, value=1.0):
        """A clump of leaf cards around centre, facing out of the crown so the iso and top views see their faces, the
        twig in each running up (or, as clumps hang, down) the crown's surface; shaded as a dome, times value. A
        curtain hangs straight down from centre instead. Returns where its sprays start."""
        spec, rng = self.spec, self.rng
        out = self.ellipsoid_normal(centre)
        if spec['flat']:
            # Beech sprays lie level.
            out = normalized(add(out, [0, 0, 1], spec['flat'] * 2))
        # Cards tip up a little so the rim's clumps still show their faces from above.
        facing = normalized(add(add(out, [0, 0, .35]), [rng.gauss(0, spec.get('scatter', .3)) for _ in range(3)]))
        if spec['twigs'] and out[2] > .6:
            # A tree's top clumps lie open to the sky, none standing proud of the crown.
            facing = normalized(add(facing, [0, 0, 1], 3 * (out[2] - .6)))
        if curtain:
            facing = normalized([out[0], out[1], 0]) if math.hypot(out[0], out[1]) > .1 else [1, 0, 0]
        # The twig runs along the card: up the surface, or down it as the clumps hang.
        along = add([0, 0, 1 - 2 * hang], [rng.gauss(0, .5) for _ in range(3)])
        along = sub(along, [c * sum(a * b for a, b in zip(along, facing)) for c in facing])
        if length(along) < 1e-3:
            along = cross(facing, [1, 0, 0])
        along = normalized(along)
        if curtain:
            along = [0, 0, -1]
        # A clump low in a shrub stands on its card's height, never lying flat on the ground.
        centre = [centre[0], centre[1], max(centre[2], size * .55)]
        tint = self.tint()
        depth = self.depth(centre)
        if 'palette' in spec:
            # A crown of mixed flush: bronze-olive inside, copper toward its outer tips, each clump its own share.
            inner, outer = spec['palette']
            mix = min(1, max(0, (depth - .45) / .55 + rng.uniform(-.25, .25)))
            value = tint[1] / spec['leaves'][1]
            tint = [(a + (b - a) * mix) * value for a, b in zip(inner, outer)]
        rz = self.radii[1]
        # Inner and lower clumps are darker (less so in an open crown); each clump varies a little, so they read apart.
        floor = spec.get('floor', .66)
        shade = (floor + .4 * min(1, max(0, (depth - .35) / .65)) ** 1.2) * rng.uniform(.9, 1.08) * value
        shade *= 1 - .15 * min(1, max(0, (self.centre[2] - centre[2]) / rz))
        dome = sub(centre, [c * size * .45 for c in out])
        tall = size
        if curtain:
            # A curtain falls from the shell toward the ground, never touching it.
            tall = min(size * 2.6 * rng.uniform(.8, 1.5), centre[2] - HEIGHT * .08)
        stem = self.stem
        for k in range(cards):
            # Further cards of a clump turn about the twig, giving it depth.
            turn = k * math.radians(rng.uniform(50, 70))
            across = normalized(add([c * math.cos(turn) for c in cross(facing, along)], facing, math.sin(turn)))
            base = add(centre, along, 0 if curtain else -tall * .5)
            rows, normals, colors, uvs = [], [], [], []
            mirror = rng.random() < .5
            for s, v in ((0, BASE_V), (1, TIP_V)):
                middle = add(base, along, tall * s)
                # Low cards rest on the ground rather than passing through it.
                row = [[p[0], p[1], max(p[2], .05)]
                       for p in (add(middle, across, size * stem), add(middle, across, -size * (1 - stem)))]
                rows.append(row)
                normals.append([normalized(add(self.ellipsoid_normal(p), normalized(sub(p, dome)))) for p in row])
                lit = shade * (1 - .12 * (1 - s) if not curtain else .85 + .15 * (1 - s))
                colors.append([[tint[0] * lit, tint[1] * lit, tint[2] * lit]] * 2)
                uvs.append([[1, v], [0, v]] if mirror else [[0, v], [1, v]])
            self.surface(rows, normals, colors, uvs)
        return base

    def broadleaf(self, level, thinning):
        spec, rng = self.spec, self.rng
        branches, tips = self.skeleton(level, thinning)
        trunk_top = self.fork + (1.5 if not spec['leader'] else 0)
        self.trunk(level['sides'], level['rings'], trunk_top, self.fork)
        for points, radii, role in branches:
            sides = level['limb_sides'] if role == 'limb' else level['twig_sides']
            self.tube(points, radii, sides, .72)
        count = max(8, round(spec['clumps'] * level['clumps'] * thinning))
        size = spec['leaf'] * self.radii[0] * level['size']
        if level.get('cover'):
            # Level sprays (the beech's) already cover more from above than upright cards do.
            size *= (1 if level['even'] else spec.get('far', 1)) * (1 - .3 * spec['flat']) / math.sqrt(thinning)
        rx, rz = self.radii
        # Clumps cover the crown's shell in lobes around the branches' directions, and its top. Each lobe reaches out
        # its own way past the shell (never inside it, which would open the crown), so crowns are unevenly lobed.
        lobes = [(normalized([(tip[0] - self.centre[0]) / rx, (tip[1] - self.centre[1]) / rx,
                              (tip[2] - self.centre[2]) / rz]), weight, rng.uniform(*spec.get('lobes', (1, 1.15))))
                 for tip, weight in tips]
        lobes.append(([0, 0, 1], 3, 1.0))
        # A crown of `lumps` gathers most clumps that tightly about its limbs' ends, uneven sub-crowns with narrow gaps
        # between; the rest keep the even lobes and fill its middle.
        lumps = spec.get('lumps') if not level['even'] else None
        limb_lobes = [lobe for lobe in lobes if lobe[1] == 1.0]
        weights = [w for _, w, _ in lobes]
        # A crown grown with twigs leaves no clump floating at the near levels (see below).
        grown = spec['twigs'] and not level['even'] and not spec['curtain']
        # Sprays grow from the twigs and the limbs' outer parts, never from low on the limbs by the trunk.
        wood = [along_line(points, k / 6) for points, _, role in branches
                for k in range(1 if role == 'twig' else 2, 7)] if grown else []
        phase = rng.uniform(0, math.tau)
        for k in range(count):
            # A willow's top is a dome of larger drooping clumps over its arched limbs, spread evenly so the top view
            # sees a closed crown; every other clump hangs from the shell below as a curtain.
            curtain = spec['curtain'] and k % 2 == 1
            dome = spec['curtain'] and not curtain
            extent = 1.0
            if dome:
                # A Fibonacci spiral over the dome.
                j = k // 2
                z = 1 - (1 - WILLOW_DOME) * (j + .5) / ((count + 1) // 2)
                ring = math.sqrt(1 - z * z)
                direction = [ring * math.cos(phase + j * 2.39996), ring * math.sin(phase + j * 2.39996), z]
            elif level['even'] or spec.get('even'):
                # A Fibonacci spiral over the crown, from its top down to its flattened base (a mound's every level).
                z = 1 - 1.6 * (k + .5) / count
                ring = math.sqrt(1 - z * z)
                direction = [ring * math.cos(phase + k * 2.39996), ring * math.sin(phase + k * 2.39996), z]
            else:
                lumped = lumps and rng.random() < .65
                lobe, _, extent = rng.choice(limb_lobes) if lumped else rng.choices(lobes, weights)[0]
                direction = normalized(add(lobe, [rng.gauss(0, lumps if lumped else .45) for _ in range(3)]))
            # Open-grown crowns are flatter beneath, a twigged crown's sprays never hanging far below its limbs;
            # excurrent crowns reach down their leader.
            direction[2] = max(direction[2], -.95 if spec['leader'] else -.5 if grown else -.7)
            # Some clumps sit deeper, more of them under the top, so the top view finds no hollow rings; a dense
            # shrub fills its mound with them.
            outer = 1 - spec.get('deep', .25 if direction[2] > .3 else .15)
            depth = rng.uniform(.72, 1.0) if rng.random() < outer else rng.uniform(.4, .72)
            centre = add(self.centre, [direction[0] * rx, direction[1] * rx, direction[2] * rz], depth * extent)
            if curtain:
                centre[2] = max(centre[2], self.centre[2] - rz * .2)
            if wood:
                # A spray far out from all wood comes in to a twig's length of it.
                near = min(wood, key=lambda p: length(sub(p, centre)))
                gap = length(sub(centre, near))
                if gap > size * 1.4:
                    centre = add(near, sub(centre, near), size * 1.4 / gap)
            # Far curtains are fewer, so wider (their length is bounded by the ground).
            scale = (1.35 if dome else 1.3 if curtain and level.get('cover') else 1) * rng.uniform(.85, 1.15)
            # The dome's strands fall every way over it, a little darker than the curtains catching the light.
            base = self.clump(centre, size * scale, level['cards'], .5 if dome else spec['hang'], curtain,
                              .9 if dome else 1)
            if wood:
                # The wood grows out to a spray it does not reach yet, so no leaves float in the air: a twig arching
                # from the nearest wood to the spray's base, which also carries the sprays beside it.
                near = min(wood, key=lambda p: length(sub(p, base)))
                reach = length(sub(base, near))
                if reach > size * level['reach']:
                    bow = add(bezier(near, near, base, .5), [0, 0, reach * .12])
                    # A longer one is a side branch, thicker at its foot.
                    foot = .04 + reach * .012
                    self.tube([near, bow, base], [foot, foot * .6, .03], level['twig_sides'], .72)
                    wood += [along_line([near, bow, base], k / 3) for k in range(1, 4)]

    def authored_tube(self, points, sides, tint, broken=False):
        """Parallel-transport rings keep branch grain and normals continuous around bends."""
        rings=[]
        distance=0
        axis=normalized(sub(points[1], points[0]))
        across=normalized(cross(axis, [0, 0, 1] if abs(axis[2]) < .95 else [0, 1, 0]))
        for j, point in enumerate(points):
            tangent=normalized(sub(points[min(j+1, len(points)-1)], points[max(0, j-1)]))
            across=normalized(add(across, tangent, -dot(across, tangent)))
            other=cross(tangent, across)
            if j:
                delta=sub(point, points[j-1])
                distance+=math.sqrt(dot(delta, delta))
            span=math.sqrt(dot(sub(points[min(j+1,len(points)-1)], points[max(0,j-1)]),
                               sub(points[min(j+1,len(points)-1)], points[max(0,j-1)]))) or 1
            slope=(points[min(j+1,len(points)-1)][3]-points[max(0,j-1)][3])/span
            ring=[]
            shade=.83+.17*min(1, max(0, point[2])/2)
            for k in range(sides+1):
                angle=math.tau*k/sides
                radial=add([x*math.cos(angle) for x in across], other, math.sin(angle))
                normal=normalized(add(radial, tangent, -slope))
                p=add(point, radial, max(.003, point[3]))
                if broken and j == len(points)-1:
                    p=add(p, tangent, point[3]*(.12+.3*math.sin(k*5.7)))
                ring.append(self.vertex(p, normal, [c*shade for c in tint],
                                        (k/sides*max(.15, math.tau*points[0][3]/3.5), -distance/4.5)))
            rings.append(ring)
        for a,b in zip(rings, rings[1:]):
            for k in range(sides):
                self.parts['bark'].extend((a[k],a[k+1],b[k+1],a[k],b[k+1],b[k]))
        # Weathered end grain closes a broken limb, with an irregular rim.
        if broken:
            p=points[-1]
            centre=self.vertex(p[:3], tangent, [c*.8 for c in tint], (.5,.5))
            for k in range(sides):
                self.parts['bark'].extend((centre,rings[-1][k],rings[-1][k+1]))


    def authored(self, index, thinning):
        data=bare_skeleton(self.spec['seed'], self.spec['radius'])
        dry=self.spec['source']=='tree-dead'
        branches=data['branches']
        # Near: rounded stems and fine branchlets. Far: retain the same dominant scaffold.
        cutoff=((.018,.12,.07) if dry else (.075,.24,.5))[index]
        chosen=[i for i,p in enumerate(branches) if max(q[3] for q in p)>=cutoff/thinning]
        if index==2:
            chosen=sorted(chosen, key=lambda i:max(q[3] for q in branches[i]), reverse=True)[:self.spec.get('branches', 5)]
        retained=set(chosen)
        for i in chosen:
            parent=data['parents'][i]
            while parent>=0:
                retained.add(parent)
                parent=data['parents'][parent]
        chosen=sorted(retained)
        rng=random.Random(data['seed'])
        simplified={}
        for branch_id in chosen:
            points=[list(p) for p in branches[branch_id]]
            radius=max(p[3] for p in points)
            sides=(10 if radius>.7 else 7 if radius>.25 else 5) if index==0 else 4 if index==1 else 3
            if index:
                count=4 if index==1 else 3 if dry else 2
                keep=sorted({round(j*(len(points)-1)/(count-1)) for j in range(count)})
                points=[points[j] for j in keep]
                parent=data['parents'][branch_id]
                if dry and parent>=0:
                    # A child's root follows the simplified parent, not the omitted curve points.
                    candidates=[]
                    for a,b in zip(simplified[parent], simplified[parent][1:]):
                        edge=sub(b,a)
                        t=max(0,min(1,dot(sub(points[0],a),edge)/(dot(edge,edge) or 1)))
                        candidates.append(add(a,edge,t))
                    points[0][:3]=min(candidates,key=lambda p:length(sub(p,points[0])))
            simplified[branch_id]=points
            # A broken end keeps its centreline: shortening it could detach a child.
            broken=dry and radius < .12 and rng.random()<.3
            if broken:
                points=[list(p) for p in points]
                points[-1][3]=max(points[-1][3], points[-2][3]*.35)
            if index==0:
                curved=[]
                for j in range(len(points)-1):
                    a,b,c,d=points[max(0,j-1)],points[j],points[j+1],points[min(len(points)-1,j+2)]
                    curved.append(b)
                    # Interpolating the authored centres rounds bends without moving their forks.
                    curved.append([.5*((2*b[k])+(-a[k]+c[k])*.5+
                                       (2*a[k]-5*b[k]+4*c[k]-d[k])*.25+
                                       (-a[k]+3*b[k]-3*c[k]+d[k])*.125) for k in range(4)])
                points=curved+[points[-1]]
            tint=(.86,.83,.77) if dry else (.92,.88,.8)
            swell=self.spec.get('swell', (1, 1, 1))[index]
            points = [[*q[:3], q[3]*swell] for q in points]
            self.authored_tube(points, sides, tint, broken)
            if self.snow:
                snow_cap(points, lambda p, n: self.vertex(p, n, (1, 1, 1), snow_uv(p)), self.parts['canopy'])

    def frond(self, base, azimuth, elevation, reach, sag, fold, segments, folded, color, centre, wide=1.0,
              sweep=0, twist=0, mirror=None, stalk=0):
        """One frond card from base: it leaves at `elevation` degrees and arches down by sag (a share of its reach);
        folded, its leaflets rise from the rachis in a V (fold > 0) or hang from it (fold < 0) by fold degrees.
        `stalk` is the radius of its solid leaf base: a card alone would leave the crown's centre see-through."""
        heading = [math.cos(azimuth), math.sin(azimuth), 0]
        side = [-heading[1], heading[0], 0]
        rise, run = math.sin(math.radians(elevation)), math.cos(math.radians(elevation))
        half = reach * self.spec['width'] * wide * .5
        fold = math.radians(fold if folded else 0)
        mirror = self.rng.random() < .5 if mirror is None else mirror
        stem = 1 - self.stem if mirror else self.stem
        edges = (1.0, 0.0) if mirror else (0.0, 1.0)
        rows, normals, colors, uvs = [], [], [], []
        natural = self.spec.get('natural', False)
        # A palm's stiff leaf base gives way to a more flexible tip. Keep the same endpoints at every LOD.
        bend = .38 if natural else 0

        def rachis(s):
            drop = sag * s * s * (1 - bend + bend * s)
            return add(add(add(base, heading, reach * run * s), side, reach * sweep * s * s),
                       [0, 0, reach * (rise * s - drop)])

        if stalk:
            joints = [0, .13, .30] if folded else [0, .30]
            # The middle level's stalk is a flat strip, facing up and down.
            self.tube([rachis(s) for s in joints], [stalk * (1 - 2.75 * s) for s in joints], 3 if folded else 2, 1,
                      tint=(.88, 1.03, .80))
        for i in range(segments + 1):
            # The lowest leaflets stand clear of the trunk.
            s = (.09 if stalk else 0) + (.91 if stalk else 1) * i / segments
            slope = sag * s * (2 - 2 * bend + 3 * bend * s)
            point = rachis(s)
            tangent = normalized(add(add([c * run for c in heading], side, 2 * sweep * s),
                                     [0, 0, rise - slope]))
            up = normalized(cross(tangent, side))
            roll = twist * s
            width = half
            if natural and segments > 1:
                width *= .72 + .34 * math.sin(s * 2.7)
            left = add(add(point, side, width * math.cos(fold + roll)), up, width * math.sin(fold + roll))
            right = add(add(point, side, -width * math.cos(fold - roll)), up, width * math.sin(fold - roll))
            row = [[p[0], p[1], max(p[2], .05)] for p in ([left, point, right] if folded else [left, right])]
            rows.append(row)
            # The crown shades as a dome: lit on top, dark beneath and toward the trunk.
            if natural:
                # Folded fronds catch light along one side of the rachis. Inner leaflets see less sky.
                normals.append([normalized(add(normalized(sub(p, centre)), up, .59)) for p in row])
                # A single span has no central vertices. Let it carry some of the sunlit middle to the base.
                light = .84 + .16 * s if segments == 1 else .68 + .32 * s ** .8
                colors.append([[c * light for c in color]] * len(row))
            else:
                normals.append([normalized(add(normalized(sub(p, centre)), [0, 0, .5])) for p in row])
                colors.append([[c * (.8 + .2 * s) for c in color]] * len(row))
            root = self.spec.get('root', BASE_V)
            v = root + (TIP_V - root) * i / segments
            uvs.append([[edges[0], v], [stem, v], [edges[1], v]] if folded else [[edges[0], v], [edges[1], v]])
        self.surface(rows, normals, colors, uvs)

    def palm(self, level, thinning):
        spec, rng = self.spec, self.rng
        natural = spec.get('natural', False)
        top = spec['crown'] * HEIGHT
        azimuth = rng.uniform(0, math.tau)
        heading = [math.cos(azimuth), math.sin(azimuth), 0]
        # The trunk leans by its bezier's control and comes back toward the vertical at the crown.
        control = add([0, 0, top * .5], heading, spec['curve'][0] * HEIGHT)
        end = add([0, 0, top], heading, spec['curve'][1] * HEIGHT)
        rings = level['rings']
        # A natural trunk's rings crowd at its foot, where the mat of roots flares into the soil.
        shares = [(k / rings) ** (1.7 if natural else 1) for k in range(rings + 1)]
        points = [bezier([0, 0, 0], control, end, t) for t in shares]
        foot, crown = spec['trunk'], spec['top']
        flare = (.42, 1.1) if natural else (.35, 1.2)
        radii = [crown + (foot - crown) * (1 - t) ** 2 + flare[0] * foot * math.exp(-point[2] / flare[1])
                 for t, point in zip(shares, points)]
        if natural and level.get('collar', True):
            # Persistent leaf bases form a rough collar around the growing point.
            points[-1] = add(end, [0, 0, -1.55 * crown])
            points.extend(add(end, [0, 0, crown * z]) for z in (-.68, .45, 1.9))
            radii[-1] = crown * 1.14
            radii.extend((crown * 1.38, crown * .92, crown * .06))
        self.tube(points, radii, level['sides'], .99 if natural else .9, cap=1 if natural else 0,
                  aspect=.67 if natural else 1.6)
        reach = spec['reach'] * HEIGHT
        centre = add(end, [0, 0, -reach * .35])
        tint = spec['leaves']
        count = max(5, round(spec['fronds'] * level['fronds'] * thinning))
        available = spec['fronds'] if natural or level.get('kept') else count
        selected = {round(k * (available - 1) / (count - 1)) for k in range(count)}
        phase = rng.uniform(0, math.tau)
        for k in range(available):
            # A spiral from the youngest frond, nearly upright in the crown's centre, to the oldest, drooping outside.
            age = (k + .5) / available
            elevation = spec['elevations'][0] + (spec['elevations'][1] - spec['elevations'][0]) * age ** .8
            sag = spec['sag'][0] + (spec['sag'][1] - spec['sag'][0]) * age
            length = reach * (.52 + .48 * min(1, age * 3) if natural else .7 + .3 * min(1, age * 3))
            length *= rng.uniform(.8, 1.15) if natural else rng.uniform(.9, 1.08)
            direction = phase + k * 2.39996 + (rng.uniform(-.24, .24) if natural else 0)
            base = add(end, [math.cos(direction), math.sin(direction), 0], crown * (.35 if natural else .6))
            if natural:
                base[2] += crown * (1 - 2 * age)
            shade = (1.05 - .15 * age) * rng.uniform(.94, 1.04)
            if natural:
                sag *= 1 + .21 * math.sin(3.3 * k + phase)
                base[2] -= age ** 4 * .79 * crown
            sweep = rng.uniform(-.23, .23) if natural else 0
            twist = rng.uniform(-.72, .72) if natural else 0
            segments = level['segments'] + (1 if natural and level['fold'] and age > .35 else 0)
            elevation += rng.uniform(-6, 6)
            mirror = rng.random() < .5
            # Generate the same botanical crown at every level, then retain a spread of its fronds. Changing detail
            # must not reroll the trunk's bend, crown outline or the ages and directions of the retained fronds.
            if k in selected:
                color = [c * shade for c in tint]
                if natural:
                    color = [min(1, color[0] + .035 + .10 * age), color[1] * (1.055 - .18 * age ** 3),
                             color[2] * (1 - .23 * age ** 2)]
                width = level['width']
                if natural:
                    width *= 1 + .16 * math.sin(phase - k * 4.7)
                self.frond(base, direction, elevation, length, sag, spec['fold'], segments, level['fold'],
                           color, centre, width, sweep, twist, mirror,
                           crown * spec.get('stalk', 0) if level.get('collar', True) else 0)
        # Dead fronds hang down the trunk under the crown, dry and tan.
        for k in range(round(spec['dead'] * level['dead'])):
            direction = phase + rng.uniform(0, math.tau)
            base = add(end, [math.cos(direction), math.sin(direction), -.4], crown * .7)
            dry = [t * d * rng.uniform(.8, 1) for t, d in zip(tint, spec['dry'])]
            if natural:
                dry = [min(1, dry[0] * 1.19), dry[1] * .73, dry[2] * .72]
                self.frond(base, direction, rng.uniform(-76, -47), reach * rng.uniform(.28, .62), .27, -23,
                           2 if level['fold'] else 1, False, dry, centre, 1.35, sweep=.15, twist=.39)
            else:
                self.frond(base, direction, rng.uniform(-86, -74), reach * rng.uniform(.55, .7), 0, 0, 1,
                           level['fold'], dry, centre)

    # Cacti

    def column(self, points, radius, sides, cap):
        """A ribbed cactus stem along points, closed by a dome of `cap` rings around its end (open without one)."""
        tip, axis = points[-1], normalized(sub(points[-1], points[-2]))
        path = points[:-1] + [add(tip, axis, -radius)] if cap else list(points)
        # A mature column swells above the narrower, corked foot, then tapers into a small growing tip. A broad,
        # hemispherical cap on a constant radius cylinder is the characteristic toy-cactus failure.
        radii = [radius * (.81 + .25 * math.sin(math.pi * i / max(1, len(path) - 1))
                           - .13 * i / max(1, len(path) - 1)) for i in range(len(path))]
        cap_radius = radii[-1]
        for k in range(1, cap + 1):
            angle = math.pi / 2 * k / cap
            path.append(add(path[len(points) - 1], axis, radius * math.sin(angle)))
            radii.append(max(cap_radius * math.cos(angle), .012))
        if not cap:
            radii[-1] *= .12
        around = self.spec['around'] if radius >= self.spec['trunk'] * .85 else 2
        # cactusSkin uses the same UV aspect to keep spine clusters round along the stem.
        self.tube(path, radii, sides, 1.0, around, cap, cactus_skin=True, aspect=2.71)

    def flower(self, tip, radius, count):
        """White blossoms in a ring around a stem's crown: small cards leaning out from its dome, so the iso view sees
        them as flowers on the stem rather than a disc on its top."""
        phase = self.rng.uniform(0, math.tau)
        size = radius * 1.02
        for k in range(count):
            azimuth = phase + k * math.tau / count
            out, across = [math.cos(azimuth), math.sin(azimuth), 0], [-math.sin(azimuth), math.cos(azimuth), 0]
            up = normalized(add([0, 0, 1], out, .7))
            # Root the petals within this stem's tapered cap. An arm is narrower than the main trunk.
            base = add(add(tip, out, radius * .21), [0, 0, -radius * .39])
            rows = [[add(add(base, up, size * s), across, -size / 2), add(add(base, up, size * s), across, size / 2)]
                    for s in (0, 1)]
            normal = normalized(add([0, 0, 1], out))
            self.surface(rows, [[normal] * 2] * 2, [[[1, 1, 1]] * 2] * 2,
                         [[[0, BASE_V], [1, BASE_V]], [[0, TIP_V], [1, TIP_V]]])

    def cactus(self, level, thinning):
        spec, rng = self.spec, self.rng
        radius = spec['trunk']
        if spec.get('stems'):
            # An organ pipe: columns leave one foot, lean out a little and turn up, to unequal heights.
            rings = max(2, round(level['arm_rings'] * thinning))
            phase = rng.uniform(0, math.tau)
            for k in range(spec['stems']):
                azimuth = phase + math.tau * (k + rng.uniform(-.25, .25)) / spec['stems']
                out = [math.cos(azimuth), math.sin(azimuth), 0]
                stem = radius * rng.uniform(.72, 1.09)
                top = HEIGHT * (1 if k == 0 else rng.uniform(.24, .92))
                reach = radius * (.35 if k == 0 else rng.uniform(4.5, 9.1))
                foot = add(self.axis(0), out, radius * (0 if k == 0 else 1.1))
                bend = add(self.axis(top * .22), out, reach * .9)
                end = add(self.axis(top), out, reach)
                self.column([bezier(foot, bend, end, j / rings) for j in range(rings + 1)], stem, level['arm_sides'],
                            level['arm_cap'])
            return
        rings = level['rings']
        self.column([self.axis(HEIGHT * k / rings) for k in range(rings + 1)], radius, level['sides'], level['cap'])
        tips = [(self.axis(HEIGHT), radius)]
        phase = rng.uniform(0, math.tau)
        for k in range(spec['arms']):
            # An arm leaves the column level, turns up at its elbow and rises beside it.
            # New arms appear at uneven intervals around the stem. Their bearings stay fixed across detail levels.
            scatter = spec.get('scatter', .37)
            direction = phase + k * 2.39996 + rng.uniform(-scatter, scatter)
            out = [math.cos(direction), math.sin(direction), 0]
            arm = radius * spec['arm'] * rng.uniform(.79, 1.13)
            low = HEIGHT * rng.uniform(*spec['heights'])
            # Larger shoulders turn upward beside the oldest stem. Young arms may end just above the elbow.
            height = rng.uniform(.22, .51) if k % 3 != 1 else rng.uniform(.11, .26)
            high = min(HEIGHT * rng.uniform(.82, .96), low + HEIGHT * height)
            reach = rng.uniform(*spec['reach']) * min(1, .45 + 2.1 * height)
            origin = self.axis(low)
            corner = add(self.axis(low + arm * rng.uniform(-1.4, .9)), out, reach)
            end = add(self.axis(high), out, reach * rng.uniform(.84, 1.27))
            end = add(end, [-out[1], out[0], 0], reach * rng.uniform(-.42, .42))
            # A many-armed saguaro over its budget bends its arms in fewer rings.
            count = max(2, round(level['arm_rings'] * thinning))
            # Spend the arm's rings at its curved shoulder; the upper column is almost straight.
            self.column([bezier(origin, corner, end, (j / count) ** 1.4) for j in range(count + 1)], arm, level['arm_sides'],
                        level['arm_cap'])
            tips.append((end, arm))
            if k < spec.get('forks', 0):
                # A veteran's secondary arm grows from the parent, not from a detached cluster. Keep it shorter
                # and slimmer, with a different bearing and the same connection at every LOD.
                start = bezier(origin, corner, end, .57)
                bearing = direction + (1 if k % 2 == 0 else -1) * rng.uniform(.65, 1.0)
                outward = [math.cos(bearing), math.sin(bearing), 0]
                elbow = add(start, outward, rng.uniform(2.6, 3.5))
                tip = add(elbow, [0, 0, 1], rng.uniform(4.5, 7.5))
                self.column([bezier(start, elbow, tip, j / count) for j in range(count + 1)], arm * .57,
                            level['arm_sides'], level['arm_cap'])
                tips.append((tip, arm * .57))
        if spec['flowers']:
            for tip, thickness in tips:
                self.flower(tip, thickness, level['blossoms'])

    # Levels

    def fit(self, scale):
        """Scale the level to the common height, or by the near level's `scale`, its foot at the origin; nothing reaches
        below the ground (a leaning trunk's first ring tilts with it) or above that height (a coarse level's straight
        young frond)."""
        height = self.spec.get('height', HEIGHT)
        self.scale = scale = scale or height / max(self.vertices[i] for i in range(2, len(self.vertices), 12))
        # A shrub's footprint can spread wider than its height alone gives (`xy`), to cover as level-one woods.
        spread = self.spec.get('xy', 1)
        for i in range(0, len(self.vertices), 12):
            for c in range(3):
                self.vertices[i + c] *= scale * (spread if c < 2 else 1)
            self.vertices[i + 2] = min(height, max(0.0, self.vertices[i + 2]))


def grow(kind, spec, index, thinning, snow, scale):
    # Saguaros and mature palms share one seed: the same arms and fronds at every distance; so do a plant's levels
    # that keep its near crown.
    kept = spec.get('kept_crown', {}).get(index)
    shared = kind == 'cactus' or (kind == 'conifer' and index < 2) or spec.get('natural') or kept
    tree = Tree(kind, spec, random.Random(spec['seed'] * 101 + (0 if shared else index)), snow)
    if spec.get('source'):
        tree.authored(index, thinning)
    elif kind == 'conifer':
        tree.conifer(CONIFER_LEVELS[index], thinning)
    elif kind == 'palm':
        level = PALM_LEVELS[index]
        if kept:
            # The near crown, thinned to the level's share of its fronds.
            level = dict(level, kept=True, **kept)
        if spec.get('natural') and index:
            if index == 1:
                level = dict(level, fronds=.8, width=spec.get('mid_spread', 1.22))
            else:
                # Reuse the hidden collar's triangles. The open date palm still shows its dry skirt.
                skirt = level['dead'] if spec['cutout'] == 'date-palm-frond' else 0
                level = dict(level, fronds=.8, width=spec.get('far_spread', 1.43), collar=False, dead=skirt)
        tree.palm(level, thinning)
    elif kind == 'cactus':
        tree.cactus(CACTUS_LEVELS[index], thinning)
    else:
        level = BROADLEAF_LEVELS[index]
        tree.broadleaf({**level, **spec['near']} if index == 0 and 'near' in spec else level, thinning)
    tree.fit(scale)
    return tree


def model(name, index, scale=None):
    """The level's model and the scale that fitted it."""
    kind, snow = family(name), species(name) != name
    spec = SPECIES[species(name)]
    # A crown over its level's budget loses branches or clumps until it fits.
    thinning = 1.0
    tree = grow(kind, spec, index, thinning, snow, scale)
    budget = spec.get('budgets', BUDGETS[kind])[index]
    while sum(map(len, tree.parts.values())) // 3 > budget:
        thinning *= .95
        if thinning < .1:
            raise ValueError(f'{name}-lod{index} cannot fit {budget} triangles')
        tree = grow(kind, spec, index, thinning, snow, scale)
    vertices = list(tree.vertices)
    tint = spec['leaves']
    if spec.get('winter', True):
        # Canopy shades scale the species' tint in linear light, so its winter colour scale greys every card exactly.
        for i in set(tree.parts['canopy']):
            value = min(linear(vertices[i * 12 + 7] / tint[1]), 1 / linear(max(tint)))
            for c in range(3):
                vertices[i * 12 + 6 + c] = display(linear(tint[c]) * value)
        if snow:
            # The winter file applies its variant's colour scale (linear) to the canopy's vertex colours.
            scale = snow_scale(spec)
            for i in set(tree.parts['canopy']):
                for c in range(3):
                    vertices[i * 12 + 6 + c] = display(min(1.0, linear(vertices[i * 12 + 6 + c]) * scale[c]))
    asset = f'{name}-lod{index}'
    roles = [(role, material) for role, material in zip(('bark', 'canopy'), materials(kind, spec, snow))
             if tree.parts[role]]
    parts = [{'id': f'{asset}-{role}', 'type': 'TRIANGLES', 'indices': tree.parts[role]} for role, _ in roles]
    return {'id': asset, 'meshes': [{'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'],
                                     'vertices': vertices, 'parts': parts}],
            'nodes': [{'id': asset, 'parts': [{'meshpartid': part['id'], 'materialid': material['id']}
                                              for part, (_, material) in zip(parts, roles)]}],
            'materials': [material for _, material in roles]}, tree.scale


def build(name, board):
    levels, scale = {}, None
    for index in range(3):
        levels[index], fitted = model(name, index, scale)
        if SPECIES[species(name)].get('natural'):
            # The levels share one crown. Fitted alone, a level without its tallest frond would stretch out of place.
            scale = fitted
    # Keep the fitted quad until prepare_tree_lods refreshes its bounds.
    shipped = BOARD / f'vegetation/{name}.glb'
    if shipped.exists():
        old = read_glb(shipped, 3)
        old['materials'] = [material for material in old['materials'] if material['id'] == 'impostor']
        levels[3] = old
    write_glb(Path(board) / f'vegetation/{name}.glb', levels=levels)
    counts = [{'node': f'{name}-lod{index}',
               'triangles': sum(len(p['indices']) // 3 for p in levels[index]['meshes'][0]['parts']),
               'vertices': len(levels[index]['meshes'][0]['vertices']) // 12} for index in range(3)]
    if Path(board).resolve() == BOARD.resolve():
        manifest = json.loads(MANIFEST.read_text())
        # prepare_tree_lods adds the fourth level of new plants.
        manifest.setdefault(f'vegetation/{name}', {'mesh': f'vegetation/{name}.glb', 'lods': []})
        # The bare file's entry and its winter variant's (which reads the same file) share its levels.
        for key in (f'vegetation/{name}', f'vegetation/{name}-snow'):
            entry = manifest.get(key)
            if entry and entry['mesh'] == f'vegetation/{name}.glb':
                stem = key.rsplit('/', 1)[-1]
                entry['lods'][:3] = [{**lod, 'node': f'{stem}-lod{index}'} for index, lod in enumerate(counts)]
                entry.update(source='tools/board-models/foliage/build_trees.py', triangles=counts[0]['triangles'],
                             vertices=counts[0]['vertices'])
                # Its textures are named in the GLB.
                entry.pop('texture', None)
        MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n')
    print(name, [lod['triangles'] for lod in counts])


if __name__ == '__main__':
    arguments = sys.argv[1:]
    board = BOARD
    if arguments[:1] == ['--out']:
        board, arguments = Path(arguments[1]), arguments[2:]
    for name in arguments or [*SPECIES, *WINTER]:
        build(name, board)
