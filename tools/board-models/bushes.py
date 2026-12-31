"""Run: python tools/board-models/bushes.py [--out BOARD] [names...]

The field bushes of the scatter stand, data/models/board/scatter/bush-0.glb to bush-7.glb, each with its two far levels in
bush-N-levels.glb, the file the game draws; bush-N.glb holds the near mesh alone, which the scatter kit reads for its
size. Four dry ones (sagebrush, a low thorn bush, a broom, a half dead shrub) and four green ones (a round broadleaf
shrub, a box, a loose hazel, a whorled laurel).

A bush is grown from points where its twigs end. Each point in turn bends a twig to it from the nearest wood that
already stands, so the wood forks by itself out of one root crown and every stem is as thick as the twigs it feeds. The
points come in an order that spreads over the crown first, so a far level is the same bush with the first of them: the
same limbs, and fewer, larger sprays. A spray of leaves is a card cut from the plants' photographs (canopy-cutout), lit by
the round crown it belongs to. The same names always give the same bushes.

It prints each file's triangles and vertices for tools/board-models/manifest.json.
"""
import sys
from pathlib import Path

import numpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import face_overlaps  # noqa: E402
from glb_geometry import write_glb  # noqa: E402

BOARD = HERE.parents[1] / 'data/models/board'
HEIGHT = 2.4
UP = numpy.array([0, 0, 1.])


def unit(v):
    return v / max(numpy.linalg.norm(v), 1e-9)


def turned(v, axis, angle):
    axis = unit(axis)
    return v * numpy.cos(angle) + numpy.cross(axis, v) * numpy.sin(angle) + axis * (axis @ v) * (1 - numpy.cos(angle))


def spread(points, first=0):
    """The points in farthest-first order: any number of them, from the start, covers the whole crown."""
    chosen = [first]
    distance = numpy.linalg.norm(points - points[first], axis=1)
    while len(chosen) < len(points):
        chosen.append(int(distance.argmax()))
        distance = numpy.minimum(distance, numpy.linalg.norm(points - points[chosen[-1]], axis=1))
        distance[chosen] = -1
    return points[chosen]


def lobes(random, balls, count, low=.08, shell=.62):
    """Points in the outer shell of several balls (centre, radius, flatness), none inside a neighbouring one: a crown of
    lobes with hollows between them. Returns the points and the centre of each one's ball."""
    points, homes = [], []
    weights = numpy.array([r ** 2 for _, r, _ in balls])
    while len(points) < count * 5:
        k = random.choice(len(balls), p=weights / weights.sum())
        centre, radius, flat = balls[k]
        out = unit(random.normal(size=3))
        if out[2] < -.45:
            continue
        at = numpy.array(centre) + out * radius * random.uniform(shell, 1) * (1, 1, flat)
        if at[2] > low and all(numpy.linalg.norm((at - c) / (1, 1, f)) > .72 * r
                               for i, (c, r, f) in enumerate(balls) if i != k):
            points.append(at)
            homes.append(centre)
    points = numpy.array(points)
    order = spread(numpy.hstack((points, homes)), int(points[:, 2].argmax()))[:count]
    return order[:, :3], order[:, 3:]


class Wood:
    """The bush's wood as points with a parent each. A stem's thickness follows from the twigs beyond it."""

    def __init__(self, random, bow=.5, reach=.35, rise=.35, steps=4, crook=.0):
        self.random, self.bow, self.reach, self.rise, self.steps, self.crook = random, bow, reach, rise, steps, crook
        self.points, self.parents, self.away, self.tips = [numpy.zeros(3)], [-1], [0.], []

    def grow(self, target):
        """A twig from the wood that stands to this point, leaving its stem along it and bending up to the light."""
        points = numpy.array(self.points)
        gap = target - points
        # A long way round through the wood counts too, and a twig never grows back down toward the root.
        cost = numpy.linalg.norm(gap, axis=1) + self.reach * numpy.array(self.away) + 2 * numpy.maximum(0, -gap[:, 2])
        root = int(cost.argmin())
        start, length = points[root], numpy.linalg.norm(target - points[root])
        outward = unit(target * (1, 1, 0) + 1e-6)
        leave = (unit(start - points[self.parents[root]]) if root else unit(outward + self.rise * UP)) * length * self.bow
        arrive = unit(target - start + self.rise * length * UP) * length * self.bow
        at, previous = root, start
        for step in range(1, self.steps + 1):
            t = step / self.steps
            p = ((2 * t ** 3 - 3 * t ** 2 + 1) * start + (t ** 3 - 2 * t ** 2 + t) * leave
                 + (3 * t ** 2 - 2 * t ** 3) * target + (t ** 3 - t ** 2) * arrive)
            if step < self.steps:
                p = p + self.random.normal(size=3) * self.crook * length
                p[2] = max(p[2], .02)
            self.points.append(p)
            self.parents.append(at)
            self.away.append(self.away[at] + numpy.linalg.norm(p - previous))
            at, previous = len(self.points) - 1, p
        self.tips.append(at)

    def stems(self, count, tip, swell=2.3):
        """The wood that leads to the first `count` points, as lines of (point, radius), the thickest first. Each fork
        carries on in its thickest arm."""
        load, tips = numpy.zeros(len(self.points)), self.tips[:count]
        for k in tips:
            while k >= 0:
                load[k] += 1
                k = self.parents[k]
        radius = tip * load ** (1 / swell)
        children = {}
        for k in range(1, len(self.points)):
            if load[k]:
                children.setdefault(self.parents[k], []).append(k)
        lines, starts = [], [(0, k) for k in children.get(0, [])]
        while starts:
            root, k = starts.pop(0)
            line = [root, k]
            while k in children:
                k, *others = sorted(children[k], key=lambda c: -load[c])
                starts.extend((line[-1], other) for other in others)
                line.append(k)
            lines.append([(self.points[i], radius[line[1]] if n == 0 else radius[i]) for n, i in enumerate(line)])
        return sorted(lines, key=lambda line: -line[0][1])

    def direction(self, index):
        tip = self.tips[index]
        return unit(self.points[tip] - self.points[self.parents[tip]])


class Mesh:
    def __init__(self):
        self.rows, self.bark, self.leaf = [], [], []

    def corner(self, p, n, tone, uv):
        self.rows.append([*p, *n, *tone, 1, *uv])
        return len(self.rows) - 1

    def tube(self, line, sides, tone, stride=1, least=0, grain=1.6, roll=0):
        """A stem with bark along it that ends in a point."""
        line = [line[k] for k in range(0, len(line) - 1, stride)] + [line[-1]]
        across, rings, run = None, [], 0
        for k, (p, r) in enumerate(line):
            along = unit(line[min(k + 1, len(line) - 1)][0] - line[max(0, k - 1)][0])
            if across is None:
                across = turned(unit(numpy.cross(along, (.31, .17, 1))), along, roll)
            across = unit(across - along * (across @ along))
            side = numpy.cross(along, across)
            run += numpy.linalg.norm(p - line[max(0, k - 1)][0])
            shade = .62 + .38 * min(1, p[2] / .7)
            if k == len(line) - 1:
                rings.append([self.corner(p, along, tone * shade, (.5, -run * grain))])
                break
            angles = 2 * numpy.pi * numpy.arange(sides + 1) / sides
            rings.append([self.corner(p + n * max(r, least), n, tone * shade, (a / (2 * numpy.pi), -run * grain))
                          for a in angles for n in [across * numpy.cos(a) + side * numpy.sin(a)]])
        for a, b in zip(rings, rings[1:]):
            for k in range(sides):
                self.bark.extend((a[k], a[k + 1], b[0]) if len(b) == 1 else (a[k], a[k + 1], b[k + 1], a[k], b[k + 1], b[k]))

    def blade(self, line, across, normal, tone, grain=1.6):
        """A stem seen from afar: a strip of (point, half width) that ends in a point. One face shows both sides."""
        rows, run = [], 0
        for k, (p, half) in enumerate(line):
            run += numpy.linalg.norm(p - line[max(0, k - 1)][0])
            rows.append([self.corner(p + across * edge * half, unit(normal + across * edge * .5), tone * (.62 + .38 * min(1, p[2] / .7)),
                                     (.5 + edge * .25, -run * grain)) for edge in ((-1, 1) if half else (0,))])
        for a, b in zip(rows, rows[1:]):
            self.bark.extend((a[0], a[1], b[0]) if len(b) == 1 else (a[0], a[1], b[1], a[0], b[1], b[0]))

    def spray(self, foot, along, across, length, width, normal, tone):
        """A leaf card: its stem at the foot. The game draws a cutout's two sides from one face."""
        half = across * width / 2
        a, b, c, d = (self.corner(p, normal, tone, uv) for p, uv in (
            (foot - half, (0, .98)), (foot + half, (1, .98)), (foot + along * length + half, (1, .02)),
            (foot + along * length - half, (0, .02))))
        self.leaf.extend((a, b, c, a, c, d))


# What each level draws: the share of the bush's points, the sides of its thick and thin stems, the least radius, and
# how many times the sprays grow. A far level's twigs are thicker: thinner than a pixel they break up into specks.
LEVELS = (dict(sides=(5, 4, 3), stride=1, least=0, grown=(1, 1)),
          dict(sides=(3, 3, 3), stride=2, least=.022, grown=(1.8, 2.6)),
          dict(sides=(3, 3, 3), stride=9, least=.035, grown=(2.2, 3.1)))
BARK, DEAD, STRAW = 'forest-bark', 'dead-wood', 'dry-grass'


def bush(**form):
    return dict(dict(tip=.0085, wood=(.52, .47, .42), bow=.5, reach=.35, rise=.35, crook=.03, steps=4, sprays=5,
                     length=.5, width=.5, leaf=(1, 1, 1), vary=.10, open=.55, dead=0, bark=BARK, top=.62), **form)


# Radius: the footprint the board places it by. Per level: the points that get wood, those that get leaves, and the
# sprays at each.
BUSHES = {
    # Sagebrush: gnarled grey stems under a dense silver mound of small upright sprays, dead flower stalks above it.
    'bush-0': bush(radius=1.452, seed=11, card='desert-shrub-cutout', points=(105, 5, 4), leaves=(105, 33, 28), sprays=(6, 2, 1),
                   length=.44, width=.22, leaf=(1, .78, .58), wood=(.55, .52, .50), bark=DEAD, crook=.07, stalks=(16, 4, 0),
                   balls=[((0, 0, .82), .80, .85)] + [((.72 * numpy.cos(a), .72 * numpy.sin(a), .55 + .12 * numpy.sin(3 * a)),
                                                      .60, .85) for a in numpy.arange(6) * 1.047 + .3]),
    # A low thorn bush: crooked limbs spread wide and flat, open under a thin cover of small leaves, with bare spines.
    'bush-1': bush(radius=1.525, seed=23, card='desert-shrub-cutout', points=(105, 7, 3), leaves=(105, 32, 30), sprays=(5, 2, 1),
                   length=.25, width=.15, leaf=(1, .68, .50), wood=(.50, .42, .36), crook=.07, thorns=130, reach=.8,
                   rise=.1, balls=[((.75 * numpy.cos(a), .75 * numpy.sin(a), z), .72, .30)
                                   for a, z in ((.4, .80), (2.3, 1.05), (4.1, .72), (5.4, .95))] + [((0, 0, 1.25), .50, .5)]),
    # A dry broom: many thin stems straight up out of one crown, forking near their ends.
    'bush-2': bush(radius=1.618, seed=37, broom=(166, 72, 24)),
    # Half dead: a few thick bleached limbs and bare twigs, with tan leaves left on one side.
    'bush-3': bush(radius=1.495, seed=41, card='sagebrush-cutout', points=(88, 9, 6), leaves=(88, 46, 44), sprays=(4, 2, 1),
                   length=.27, width=.18, leaf=(1, .74, .55), wood=(.62, .59, .55), bark=DEAD, crook=.07, steps=6, dead=.60,
                   tip=.0105, thorns=155,
                   balls=[((.75 * numpy.cos(a), .75 * numpy.sin(a), z), r, .8)
                          for a, z, r in ((.2, 1.15, .62), (1.7, .75, .55), (3.0, 1.45, .66), (4.6, .9, .62))] + [((0, 0, 1.6), .6, 1)]),
    # A round broadleaf shrub in soft lobes, the small brother of the foliage stand's.
    'bush-4': bush(radius=1.78, seed=53, card='forest-broadleaf-cutout', points=(113, 5, 3), leaves=(113, 36, 30), sprays=(7, 2, 1),
                   length=.50, width=.44, leaf=(.80, 1, .85), steps=3,
                   balls=[((0, 0, 1.10), .95, 1)] + [((.88 * numpy.cos(a), .88 * numpy.sin(a), .72 + .18 * numpy.cos(2 * a)), .72, .95)
                                                     for a in numpy.arange(5) * 1.257 + .5]),
    # A box: close and fine leaved, several upright heads grown into one another.
    'bush-5': bush(radius=1.78, seed=59, card='desert-shrub-cutout', points=(122, 5, 3), leaves=(122, 38, 32), sprays=(6, 2, 1),
                   length=.44, width=.27, leaf=(.80, .88, .50), steps=3, top=1.1,
                   balls=[((.62 * numpy.cos(a), .62 * numpy.sin(a), z), .78, 1.15)
                          for a, z in ((.2, 1.05), (1.9, .85), (3.4, 1.2), (4.9, .8))] + [((1.05 * numpy.cos(a), 1.05 * numpy.sin(a), .6), .55, 1)
                                                                                        for a in (1.0, 2.7, 4.2, 5.7)]),
    # A loose hazel: long arching stems from the ground, broad leaves in open tiers with light between them.
    'bush-6': bush(radius=1.78, seed=61, card='orchard-cutout', points=(100, 7, 4), leaves=(100, 34, 28), sprays=(6, 2, 1),
                   length=.48, width=.40, leaf=(.92, 1, .75), wood=(.60, .52, .44), rise=.8, bow=.7, reach=.75, top=.3,
                   balls=[((.80 * numpy.cos(a), .80 * numpy.sin(a), z), .80, .55)
                          for a, z in ((.1, 1.45), (1.4, .85), (2.6, 1.55), (3.9, .95), (5.1, 1.25))] + [((0, 0, 1.95), .60, .6)]),
    # A laurel: long dark glossy leaves in whorls that stand up at the twig ends.
    'bush-7': bush(radius=1.695, seed=67, card='creosote-cutout', points=(110, 6, 4), leaves=(110, 36, 30), sprays=(7, 2, 1),
                   length=.46, width=.36, leaf=(.88, .80, 1), steps=3, top=1.0,
                   balls=[((0, 0, 1.25), .85, 1)] + [((.85 * numpy.cos(a), .85 * numpy.sin(a), .80 + .25 * numpy.sin(a * 1.5)), .70, .9)
                                                     for a in numpy.arange(5) * 1.257 + 1.1]),
}


def crown(name, form):
    random = numpy.random.default_rng(form['seed'])
    points, homes = lobes(random, form['balls'], form['points'][0])
    wood = Wood(random, *(form[k] for k in ('bow', 'reach', 'rise', 'steps', 'crook')))
    for p in points:
        wood.grow(p)
    return random, points, homes, wood


def leafy(name, index):
    form, level = BUSHES[name], LEVELS[index]
    random, points, homes, wood = crown(name, form)
    mesh, count = Mesh(), form['points'][index]
    tone = numpy.array(form['wood'])
    lines = wood.stems(count, form['tip'] * (points.shape[0] / count) ** .4)
    for line in lines:
        thick = line[0][1]
        # A thin twig needs fewer rings and sides.
        fine = int(thick < .035) + int(thick < .018)
        mesh.tube(line, level['sides'][fine], tone, level['stride'] * (1, 1, 2)[fine], level['least'])
    middle = points.mean(axis=0) * (1, 1, .55)
    tint = numpy.array(form['leaf'], float)
    # The dead side has no leaves: the points farthest along one bearing keep them.
    bearing = points @ numpy.array([.8, .6, .25])
    alive = bearing >= numpy.quantile(bearing, form['dead']) if form['dead'] else numpy.ones(len(points), bool)
    span = numpy.linalg.norm((points - middle) / (1, 1, .8), axis=1).max()
    for k in range(form['leaves'][index]):
        tip, along, home = points[k], wood.direction(k), homes[k]
        # Every point draws its own numbers, so a level's sprays are the near ones.
        own = numpy.random.default_rng((form['seed'], k))
        if not alive[k]:
            continue
        out = unit(unit(tip - home) * .55 + unit(tip - middle) * .45)
        deep = numpy.linalg.norm((tip - middle) / (1, 1, .8)) / span
        light = (.50 + .50 * deep) * (.70 + .30 * min(1, tip[2] / 1.5))
        turn = own.uniform(0, 6.3)
        for n in range(form['sprays'][index]):
            # The first spray ends the twig, the others stand off it all round.
            lean = 0 if n == 0 else own.uniform(.45, 1.05)
            course = unit(turned(along, numpy.cross(along, turned(unit(numpy.cross(along, (.3, .2, 1))), along, turn + n * 2.4)), lean)
                          + .45 * out + form['top'] * .35 * UP)
            face = unit(out + .5 * own.normal(size=3))
            across = unit(numpy.cross(face, course))
            size = own.uniform(.75, 1.2)
            # A larger far spray reaches back into the crown, not out of it.
            foot = tip - along * own.uniform(0, .30) * (n > 0) - course * form['length'] * size * (level['grown'][0] - 1) * .7
            normal = unit(numpy.cross(course, across) * numpy.sign(numpy.cross(course, across) @ out or 1) * .22 + out * .6 + .35 * UP)
            shade = light * own.uniform(1 - form['vary'], 1 + form['vary'])
            mesh.spray(foot, course, across, form['length'] * size * level['grown'][0],
                       form['width'] * size * level['grown'][1], normal,
                       numpy.clip(tint * shade * (1 + own.normal(size=3) * .02), 0, 1))
    trims(mesh, wood, lines, tone, random, form.get('stalks', (0, 0, 0))[index], form.get('thorns', 0) * (index == 0), level['least'])
    return mesh, form


def trims(mesh, wood, lines, tone, random, stalks, thorns, least):
    """Dead flower stalks above the crown and bare spines along the outer wood."""
    tops = sorted(wood.tips, key=lambda k: -wood.points[k][2])
    for k in range(stalks):
        foot = wood.points[tops[k * 2]]
        course = unit(foot * (.35, .35, 0) + (random.normal() * .12, random.normal() * .12, 1))
        length = random.uniform(.45, .8)
        bend = foot + course * length * .6
        mesh.tube([(foot, .009), (bend, .008), (bend + unit(course + .25 * random.normal(size=3)) * length * .4, .0)], 3,
                  tone * (1.25, 1.12, .88), least=least)
    if not thorns:
        return
    outer = [(a, b) for line in lines if line[0][1] < .03 for (a, _), (b, _) in zip(line[1:], line[2:])]
    for _ in range(thorns):
        a, b = outer[random.integers(len(outer))]
        foot, along = a + (b - a) * random.random(), unit(b - a)
        course = unit(along + turned(unit(numpy.cross(along, (.3, .2, 1))), along, random.uniform(0, 6.3)) * 1.1 + .2 * UP)
        mesh.tube([(foot, .008), (foot + course * random.uniform(.12, .26), 0)], 3, tone * random.uniform(.85, 1.15))


def broom(name, index):
    """Stems in a sheaf, each arching a little outward, with side shoots over its upper half; far levels draw fewer, flat
    and wider ones."""
    form = BUSHES[name]
    mesh, count = Mesh(), form['broom'][index]
    for k in range(count):
        own = numpy.random.default_rng((form['seed'], k))
        # A golden spiral over the sheaf: any number of stems fills it evenly.
        lean, angle = ((k * .618034) % 1) ** .62, k * 2.39996 + own.normal() * .15
        side = numpy.array([numpy.cos(angle), numpy.sin(angle), 0])
        height = own.uniform(1.45, 2.25) * (1 - .38 * lean ** 2)
        foot = side * lean * .26
        end = side * lean * 1.45 + height * UP + own.normal(size=3) * (.07, .07, 0)
        bend = foot * .5 + end * .5 + side * -.10 * lean + UP * .16 * height * lean + own.normal(size=3) * .03
        # Old stems stand grey in the middle and low, the young ones straw to olive.
        old = own.random()
        tone = numpy.array((.62, .60, .50) if old < .25 else (.80, .82, .56) if old < .5 else (.95, .86, .60)) * own.uniform(.82, 1.05)
        if index:
            # Widest where the near stem's side shoots stand.
            half, turn = (.05, .16)[index - 1], own.uniform(0, 2 * numpy.pi)
            x, y = numpy.cos(turn), numpy.sin(turn)
            mesh.blade([(foot, half * .5), (bend, half), (end, 0)], numpy.array((x, y, 0)), numpy.array((-y, x, .5)), tone)
            continue
        r = own.uniform(.011, .017)
        mesh.tube([(foot, r), (bend, r * .8), (end, 0)], 3, tone, roll=k)
        for turn in range(3):
            t = own.uniform(.35, .85)
            a = bend + (end - bend) * (t - .5) * 2 if t > .5 else foot + (bend - foot) * t * 2
            course = unit(unit(end - bend) + .38 * own.normal(size=3))
            mesh.tube([(a, .0075), (a + course * own.uniform(.3, .6) * (1.2 - t), 0)], 3, tone * 1.04, roll=k + turn)
    return mesh, dict(form, bark=STRAW, card='desert-shrub-cutout')


def texture(role, stem, kinds):
    return [dict(id=role, type=kind, filename=f'../textures/vegetation/{stem}_{part}.png') for kind, part in kinds]


def level(name, index):
    return (broom if 'broom' in BUSHES[name] else leafy)(name, index)


def build(name, board):
    meshes, levels = [level(name, index) for index in range(len(LEVELS))], {}
    # One size for all levels: the near bush stands exactly this high on this footprint.
    near = numpy.array(meshes[0][0].rows)
    tall, wide = HEIGHT / near[:, 2].max(), BUSHES[name]['radius'] / numpy.hypot(near[:, 0], near[:, 1]).max()
    for index, (mesh, form) in enumerate(meshes):
        rows = numpy.array(mesh.rows)
        rows[:, :3] *= wide, wide, tall
        rows[:, 2] = numpy.clip(rows[:, 2], 0, HEIGHT)
        far = numpy.hypot(rows[:, 0], rows[:, 1])
        rows[:, :2] *= numpy.minimum(1, BUSHES[name]['radius'] / numpy.maximum(far, 1e-9))[:, None]
        rows[:, 3:6] /= numpy.array((wide, wide, tall))
        rows[:, 3:6] /= numpy.linalg.norm(rows[:, 3:6], axis=1, keepdims=True)
        node = f'{name}-lod{index}'
        maps = [('DIFFUSE', 'albedo'), ('NORMAL', 'normal'), ('AMBIENT', 'ao' if form['bark'] == BARK else 'orm')]
        parts = {'bark': mesh.bark, 'canopy-cutout': mesh.leaf}
        materials = {'bark': dict(id='bark', diffuse=[1, 1, 1], roughness=1, metallic=0, textures=texture('bark', form['bark'], maps)),
                     'canopy-cutout': dict(id='canopy-cutout', diffuse=[1, 1, 1], roughness=1, metallic=0, alphaTest=.3,
                                           textures=texture('canopy', form['card'], [('DIFFUSE', 'albedo'), ('NORMAL', 'normal')]))}
        used = [part for part in parts if parts[part]]
        levels[index] = {
            'id': node, 'meshes': [{'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': rows.reshape(-1).tolist(),
                                    'parts': [{'id': f'{node}-{part}', 'type': 'TRIANGLES', 'indices': parts[part]} for part in used]}],
            'nodes': [{'id': f'{node}-mesh', 'parts': [{'meshpartid': f'{node}-{part}', 'materialid': part} for part in used]}],
            'materials': [materials[part] for part in used]}
    write_glb(board / f'scatter/{name}-levels.glb', levels=levels, linear_colors=True)
    levels[0]['nodes'][0]['id'] = f'{name}-lod0'
    write_glb(board / f'scatter/{name}.glb', levels[0], linear_colors=True)
    for path in (board / f'scatter/{name}-levels.glb', board / f'scatter/{name}.glb'):
        face_overlaps.check(path, fix=True)
    print(name, [(sum(len(p['indices']) for p in m['meshes'][0]['parts']) // 3, len(m['meshes'][0]['vertices']) // 12)
                 for m in levels.values()], 'bark', [len(m.bark) // 3 for m, _ in meshes])


if __name__ == '__main__':
    arguments, target = sys.argv[1:], BOARD
    if arguments[:1] == ['--out']:
        target, arguments = Path(arguments[1]), arguments[2:]
    for each in arguments or BUSHES:
        build(each, target)
