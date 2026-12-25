"""The road's signs and signals (data/models/board/scenery/road, without the tunnels): one galvanised post for them all,
the signs' plates with their faces, the three-lamp signal head on its pole and on the mast arm, three levels each.
Measures are metres here and 2.8 units to the metre in the files; every front faces +y, every base stands at z = 0.

A sign's face is flat artwork in tools/board-models/road-<sign>-face.png, the STOP face's by hand and the others drawn
here in its colours and size (Pillow):
- give way (yield): an inverted triangle, a red border round a white field;
- no entry (do not enter): a red disc crossed by a white bar;
- one-way road: a blue square with a white arrow pointing ahead;
- no left turn and no right turn: a red ring round a white disc, a black arrow turning that way and a red bar across
  it;
- keep right (pass this side, Vienna Convention D,2): a blue disc with a white arrow pointing down to the right at 45
  degrees;
- direction to be followed (Vienna Convention D,1): a blue disc with a white stem rising to its centre and, from there,
  a white arrow along each way out of a hex junction the sign allows, at its true heading from straight up: hard left
  (120 degrees left), left (60 degrees left), ahead, right (60 degrees right) and hard right (120 degrees right). There
  is one for each of the 31 sets of those ways, direction-sign-<arrows> listing its arrows from the left as hl, l, a, r
  and hr: direction-sign-a, direction-sign-l-a, direction-sign-hl-r, ..., direction-sign-hl-l-a-r-hr.
Where the game places them: BoardFeatures#roadControls and #rampSigns.

Run: python road.py [name ...]     (none: all)
"""
import itertools
import math
import sys

from PIL import Image, ImageDraw

from shapes import COACH, PAINT, TOOLS, WHITE, inset, rounded, write

ARTWORK = TOOLS/'board-models'
METRE = 2.8
ZINC, DARK = (.60, .62, .63), (.105, .115, .125)  # Galvanised steel; the signal's housing.
# The plates: how high their middle stands, the STOP octagon's radius, the slab's back and front.
CENTRE, RADIUS, BACK, FRONT = 2.13, .455, .045, .095
FLATS = RADIUS*math.cos(math.pi/8)
AMBER = (1.0, .62, .04)  # GpuTrafficSignal blinks this lamp by its material's name.

# The STOP face's artwork: its red and the light ground round the octagon; its letters' white; a sign blue.
RED, GROUND, CLEAR, BLUE = (184, 9, 6, 255), (235, 238, 235, 255), (255, 255, 255, 255), (0, 87, 160, 255)
BLACK = (28, 28, 28, 255)
TEXEL, SUPERSAMPLE = 128, 8
BORDER = .035  # The STOP face's light rim round its red octagon, a share of the face's width.
# The ways out of a hex junction from the viewer's left, each at its true heading in degrees clockwise from straight up
# (ahead): hard left, left, ahead, right and hard right.
DIRECTIONS = {'hl': -120, 'l': -60, 'a': 0, 'r': 60, 'hr': 120}
DIRECTION_SIGNS = tuple('direction-sign-'+'-'.join(kept) for count in range(1, len(DIRECTIONS)+1)
                        for kept in itertools.combinations(DIRECTIONS, count))
ROUND = ('no-entry-sign', 'no-left-turn-sign', 'no-right-turn-sign', 'keep-right-sign', *DIRECTION_SIGNS)
SIGNS = ('stop-sign', 'give-way-sign', 'one-way-sign', *ROUND)
# The direction signs' arrows, in shares of the face's width: the stem's foot below the centre and the reach of every
# arrow's tip from it; the shafts' and the heads' widths and the heads' length. Neighbouring heads, 60 degrees apart,
# stay clear of each other and of the stem.
FOOT, REACH, SHAFT, BARB, HEAD = .37, .40, .11, .24, .13


# -- The faces --------------------------------------------------------------------------------------

def artwork(name):
    """A face's flat artwork in the STOP face's square, drawn large and reduced so its edges are smooth."""
    size = TEXEL*SUPERSAMPLE
    image = Image.new('RGBA', (size, size), GROUND)
    draw = ImageDraw.Draw(image)

    def at(u, v):
        return u*size, v*size

    # Each design stops a little short of the plate's edge, which keeps the light rim the STOP face has.
    rim = BORDER

    def drawn_in(points, share):
        return [((x-size/2)*share+size/2, (y-size/2)*share+size/2) for x, y in points]

    def heading(angle, along, across=0.):
        """The point `along` from the face's centre on a heading `angle` degrees clockwise from straight up, `across`
        to its right."""
        bearing = math.radians(angle)
        return at(.5+along*math.sin(bearing)+across*math.cos(bearing), .5-along*math.cos(bearing)+across*math.sin(bearing))

    def arrow(angle, start, tip, shaft, barb, head):
        """A white arrow along a heading: its shaft from `start` to its head's base, then its head out to `tip`."""
        base = tip-head
        draw.polygon([heading(angle, start, -shaft/2), heading(angle, base, -shaft/2), heading(angle, base, shaft/2), heading(angle, start, shaft/2)], fill=CLEAR)
        draw.polygon([heading(angle, tip), heading(angle, base, barb/2), heading(angle, base, -barb/2)], fill=CLEAR)

    if name == 'give-way-sign':
        # Point down, inscribed in the circle the plate's corners lie on (outline); image rows run downwards.
        corners = [at(.5+.5*math.cos(math.radians(a)), .5-.5*math.sin(math.radians(a))) for a in (270, 30, 150)]
        draw.polygon(drawn_in(corners, 1-2*rim), fill=RED)
        draw.polygon(drawn_in(corners, .58), fill=CLEAR)
    elif name == 'no-entry-sign':
        draw.ellipse([*at(rim, rim), *at(1-rim, 1-rim)], fill=RED)
        draw.rectangle([*at(.16, .41), *at(.84, .59)], fill=CLEAR)
    elif name in ('no-left-turn-sign', 'no-right-turn-sign'):
        draw.ellipse([*at(rim, rim), *at(1-rim, 1-rim)], fill=RED)
        draw.ellipse([*at(.16, .16), *at(.84, .84)], fill=CLEAR)
        turn = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        pen = ImageDraw.Draw(turn)
        # Drawn turning left, then mirrored for the right turn: up the middle, then off to the left under an arrowhead.
        pen.rectangle([*at(.53, .40), *at(.63, .78)], fill=BLACK)
        pen.rectangle([*at(.36, .33), *at(.63, .43)], fill=BLACK)
        pen.polygon([at(.20, .38), at(.38, .22), at(.38, .54)], fill=BLACK)
        if name == 'no-right-turn-sign':
            turn = turn.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        image.alpha_composite(turn)
        # The bar runs from top left to bottom right across the arrow, as on each of these signs.
        draw.line([at(.27, .27), at(.73, .73)], fill=RED, width=round(.1*size))
    elif name == 'one-way-sign':
        draw.rectangle([*at(rim, rim), *at(1-rim, 1-rim)], fill=BLUE)
        draw.rectangle([*at(.42, .4), *at(.58, .86)], fill=CLEAR)
        draw.polygon([at(.5, .12), at(.78, .44), at(.22, .44)], fill=CLEAR)
    elif name == 'keep-right-sign':
        # Pass this side: one arrow pointing down to the right across the disc's centre.
        draw.ellipse([*at(rim, rim), *at(1-rim, 1-rim)], fill=BLUE)
        arrow(135, -.35, .35, .13, .38, .22)
    elif name in DIRECTION_SIGNS:
        # A stem up from the disc's foot to its centre, a round joint, and from there an arrow along each way out.
        draw.ellipse([*at(rim, rim), *at(1-rim, 1-rim)], fill=BLUE)
        draw.polygon([heading(0, -FOOT, -SHAFT/2), heading(0, 0, -SHAFT/2), heading(0, 0, SHAFT/2), heading(0, -FOOT, SHAFT/2)], fill=CLEAR)
        draw.ellipse([*at(.5-SHAFT/2, .5-SHAFT/2), *at(.5+SHAFT/2, .5+SHAFT/2)], fill=CLEAR)
        for code in name.removeprefix('direction-sign-').split('-'):
            arrow(DIRECTIONS[code], 0, REACH, SHAFT, BARB, HEAD)
    else:
        raise ValueError(name)
    return image.resize((TEXEL, TEXEL), Image.LANCZOS)


def face(name):
    """The face's own material round its artwork, which is written beside the STOP face's."""
    bare = name.replace('-sign', '', 1)
    path = ARTWORK/f'road-{bare}-face.png'
    if name != 'stop-sign':
        drawn = artwork(name)
        if not path.is_file() or Image.open(path).convert('RGBA').tobytes() != drawn.tobytes():  # A file's bytes vary with Pillow's version.
            drawn.save(path)
    key = bare.replace('-', ' ')+' face'
    return {'id': key, 'diffuse': [1, 1, 1], 'metallic': 0, 'roughness': .65,
            'textures': [{'id': key, 'type': 'DIFFUSE', 'filename': path.name, 'data': path.read_bytes(), 'wrapS': 33071, 'wrapT': 33071}]}


# -- The hardware ------------------------------------------------------------------------------------

def bolts(m, spots, z, size=.018):
    if m.near:
        for x, y in spots:
            m.rod(PAINT, (x, y, z), (x, y, z+.035), size, 6, (.42, .44, .45), caps='b')


def post(m, height, half=.14, radius=.05):
    """A tube on a bolted base plate with a welded collar."""
    if m.level == 2:
        m.box(PAINT, -half, half, -half, half, 0, .05, ZINC, omit='blrkf')
        m.rod(PAINT, (0, 0, 0), (0, 0, height), radius*1.1, 3, ZINC, caps='')
        return
    m.box(PAINT, -half, half, -half, half, 0, .05, tuple(.86*c for c in ZINC), bevel=.012)
    m.rod(PAINT, (0, 0, .04), (0, 0, height), radius, m.pick(12, 5), ZINC, caps='b' if m.near else '', bevel=.012)
    if m.near:
        m.turned(PAINT, (0, 0, .05), 'z', [(radius+.034, 0), (radius+.030, .035), (radius+.008, .10), (radius, .12)], 12, tuple(.8*c for c in ZINC))
        bolts(m, [(x*half*.72, y*half*.72) for x in (-1, 1) for y in (-1, 1)], .05)


def outline(name, level=0):
    """A plate's outline (x, z from its middle) and the half width of the square its face's artwork covers."""
    if name == 'stop-sign':
        return [(RADIUS*math.cos(math.radians(22.5+45*i)), RADIUS*math.sin(math.radians(22.5+45*i))) for i in range(8)], RADIUS
    if name == 'give-way-sign':  # About 900 mm a side, point down: the triangle inscribed in the artwork's circle.
        half = RADIUS*1.14
        return [(half*math.cos(math.radians(a)), half*math.sin(math.radians(a))) for a in (270, 30, 150)], half
    if name in ROUND:  # A disc as wide as the octagon across its flats.
        count = (28, 12, 8)[level]
        return [(FLATS*math.cos(math.tau*i/count), FLATS*math.sin(math.tau*i/count)) for i in range(count)], FLATS
    half = FLATS*.72
    return [(-half, -half), (half, -half), (half, half), (-half, half)], half


def sign(name):
    """The builder of a sign: the plate in its rolled rim, on two rails clamped to the post."""
    material = face(name)

    def build(m):
        m.finishes[material['id']] = material
        with m.placed((0, 0, 0, 0, METRE)):
            post(m, 2.13 if name != 'give-way-sign' else 2.05)
            edge, half = outline(name, m.level)
            front = inset(edge, .011) if m.near else edge
            rings = [(front, BACK), (edge, BACK+.011), (edge, FRONT-.011), (front, FRONT)] if m.near else [(edge, BACK), (edge, FRONT)]
            rings = [[(x, y, CENTRE+z) for x, z in ring] for ring, y in rings]
            if m.middle:
                m.loft(PAINT, rings, ZINC, caps='a', crease=30)
            else:
                m.add(PAINT, rings[0], [tuple(range(len(edge)))], ZINC)
            m.add(material['id'], rings[-1], [tuple(range(len(front)))[::-1]],
                  uvs=[[(.5-x/(2*half), .5-z/(2*half)) for x, z in front[::-1]]])
            if m.near:
                for z in (-.13, .15) if name != 'give-way-sign' else (.0, .17):
                    reach = .34*half/RADIUS*(.75 if name == 'give-way-sign' and not z else 1)
                    m.box(PAINT, -reach, reach, BACK-.022, BACK, CENTRE+z-.022, CENTRE+z+.022, tuple(.88*c for c in ZINC), omit='f')
                    m.box(PAINT, -.072, .072, -.062, BACK-.02, CENTRE+z-.03, CENTRE+z+.03, tuple(.72*c for c in ZINC), bevel=.01, omit='')
                    for x in (-reach*.86, reach*.86):
                        m.rod(PAINT, (x, BACK-.022, CENTRE+z), (x, BACK-.036, CENTRE+z), .013, 6, (.42, .44, .45), caps='b')
    return build


def lens(m, key, colour, z):
    """One lamp of a signal head: its glass in a rim under a visor."""
    if not m.near:
        count = m.pick(8, 8, 4)
        m.add(key, [(.126*math.cos(math.tau*(i+.5)/count), .137 if m.middle else .207, z+.126*math.sin(math.tau*(i+.5)/count)) for i in range(count)], [tuple(range(count))[::-1]], colour)
        if m.middle:  # The visor's roof.
            m.box(PAINT, -.15, .15, .125, .262, z+.135, z+.165, DARK, omit='bk')
        return
    m.turned(PAINT, (0, 0, z), 'y', [(.158, .120), (.158, .142), (.128, .142)], 14, DARK)
    m.turned(key, (0, 0, z), 'y', [(.127, .130), (.108, .148), (.062, .160), (0, .164)], 14, colour, crease=60)
    m.turned(PAINT, (0, 0, z), 'y', [(.156, .135), (.150, .262), (.142, .262), (.148, .135)], 10, tuple(1.25*c for c in DARK), start=-12, arc=204)


def head(m):
    """A three-lamp signal head about its middle: a housing of three lamp boxes before a backplate with a pale border."""
    m.finishes['Amber'] = {'id': 'Amber', 'diffuse': list(AMBER), 'metallic': 0, 'roughness': .4, 'emissive': list(AMBER)}
    if m.near:
        plate = rounded(-.25, .25, -.60, .60, .05, 3)
        m.prism(PAINT, plate, 'y', -.124, -.098, DARK, bevel=.006)
        ring, hole = inset(plate, .008), inset(plate, .036)
        count = len(plate)
        m.add(PAINT, [(x, -.095, z) for x, z in ring+hole], [(count+k, count+(k+1) % count, (k+1) % count, k) for k in range(count)], (.76, .76, .70))
        for z in (.38, 0, -.38):
            m.box(PAINT, -.212, .212, -.10, .125, z-.184, z+.184, DARK, bevel=.022, omit='k')
        m.box(PAINT, -.10, .10, -.138, -.12, -.42, .42, tuple(1.4*c for c in DARK), bevel=.012, omit='f')  # The bracket on its back.
    else:
        m.box(PAINT, -.25, .25, -.124, -.098, -.60, .60, DARK, omit='bt' if m.middle else 'btlr')
        m.box(PAINT, -.215, .215, -.10, .135 if m.middle else .205, -.57, .57, DARK, omit='bk')
    # The red and the green are dark: their glass shows its own colour, in the shade of its visor.
    for key, colour, z in ((COACH, (.62, .045, .03), .35), ('Amber', WHITE, 0), (COACH, (.03, .47, .21), -.35)):
        lens(m, key, colour, z)


def traffic_signal(m):
    """The signal on its pole, a push button for those on foot."""
    with m.placed((0, 0, 0, 0, METRE)):
        post(m, 2.40)
        with m.placed((0, 0, 2.73)):
            head(m)
        if m.near:
            m.turned(PAINT, (0, 0, 2.06), 'z', [(.052, 0), (.075, .03), (.075, .10)], 12, DARK)
            m.box(PAINT, -.045, .045, .04, .125, .98, 1.18, (.72, .56, .13), bevel=.012, omit='k')
            m.rod(PAINT, (0, .12, 1.05), (0, .138, 1.05), .02, 8, DARK, caps='b')


# The mast arm's own measures; BoardFeatures stretches it along x to the lane it spans.
REACH_ARM, BEAM, CURVE, BASE = 4.0, 6.25, .80, .21
HEADS, REPEATER = (2.00, 3.20), 2.70


def gantry(m):
    """A curved, tapering mast arm over the lane with two heads, and a smaller one on the mast at the driver's height."""
    steps = m.pick(8, 4, 2)
    path = [(0, 0, .045 if m.near else 0), (0, 0, BEAM-CURVE)]
    for i in range(1, steps+1):
        angle = math.pi-i/steps*math.pi/2
        path.append((CURVE+CURVE*math.cos(angle), 0, BEAM-CURVE+CURVE*math.sin(angle)))
    path.append((REACH_ARM, 0, BEAM))
    radii = [.110, .090]+[.090-.012*i/steps for i in range(1, steps+1)]+[.070]
    dark = tuple(.62*c for c in ZINC)
    with m.placed((0, 0, 0, 0, METRE)):
        m.box(PAINT, -BASE, BASE, -BASE, BASE, 0, .045, tuple(.86*c for c in ZINC), bevel=.012, omit='b' if m.middle else 'blrkf')
        m.pipe(PAINT, path, radii, m.pick(12, 6, 4), ZINC, caps='b' if m.near else '')
        if m.near:
            for x in (-.155, .155):
                for y in (-.155, .155):
                    m.rod(PAINT, (x, y, .045), (x, y, .053), .034, 10, ZINC, caps='b')
                    m.rod(PAINT, (x, y, .05), (x, y, .108), .021, 6, dark, caps='b')
            for turn in range(4):  # The gussets that stiffen the foot.
                c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
                side = [(.09, .045), (.195, .045), (.09, .36)]
                points = [(c*a-s*b, s*a+c*b, z) for b in (-.011, .011) for a, z in side]
                m.solid(PAINT, points, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], tuple(.86*c for c in ZINC), 0)
            m.box(PAINT, -.05, .05, .08, .118, .70, .94, dark, bevel=.01, omit='k')  # The service door.
            m.rod(PAINT, (CURVE+.03, 0, BEAM), (CURVE+.09, 0, BEAM), .098, 14, dark, bevel=.01)  # The arm's joint.
        for x in HEADS:
            if m.near:
                m.rod(PAINT, (x-.055, 0, BEAM), (x+.055, 0, BEAM), .105, 14, dark, bevel=.01)
                m.box(PAINT, x-.08, x+.08, .07, .135, 6.12, 6.28, dark, bevel=.01, omit='')
            if m.middle:
                m.box(PAINT, x-.033, x+.033, 0, .21, 5.99, 6.24, ZINC, omit='')
        with m.placed(*((x, .10, 5.63, 0, .85) for x in HEADS), (0, .26, REPEATER, 0, .75)):
            head(m)
        for z in (REPEATER-.28, REPEATER+.28):
            if m.near:
                m.rod(PAINT, (0, 0, z-.033), (0, 0, z+.033), .126, 14, dark, bevel=.01)
            if m.middle:
                m.box(PAINT, -.035, .035, .07, .20, z-.033, z+.033, ZINC, omit='kf')


PIECES = {'traffic-signal': traffic_signal, 'traffic-signal-gantry': gantry}

if __name__ == '__main__':
    for piece in sys.argv[1:] or (*PIECES, *SIGNS):
        write('scenery/road/'+piece, PIECES.get(piece) or sign(piece))
