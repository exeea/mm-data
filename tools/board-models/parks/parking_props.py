"""The car parks' props: a cantilevered shelter for four cars, with or without its marked floor, and a row of concrete
barriers along a hex's east side.

Run: blender -b --factory-startup --python parking_props.py -- [name ...]   (none: all)
Writes data/models/board/scenery/vehicles/<name>.glb with every level it draws at; parts and levels are park_props.py's.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import park_props as pp
from park_props import PAINT, add, box, f, la

CONCRETE = 'structures/common/cast-concrete'
SHEET, STRIPES = 'structures/common/corrugated-painted', 'structures/common/hazard-stripes'
FRAME, ROOF, FASCIA, LINE = (.33, .36, .38), (.62, .64, .63), (.18, .30, .38), (.86, .86, .82)
HALF, OPEN, BACK, POST = 13.0, -6.0, 6.0, 5.3  # The roof's half length, its open and its back edge, its posts' line.
HIGH, LOW, PITCH = 8.2, 6.8, 9.0  # The roof's height at those edges; the units its sheets' texture repeats over.


def under(y, below=0.0):
    """A height under the roof at y."""
    return HIGH+(LOW-HIGH)*(y-OPEN)/(BACK-OPEN)-.18-below


def arm(x):
    """A post on its base plate and the tapered beam it carries to the roof's open edge."""
    w = .16
    box('shelter post', x, POST, 0, -w, w, -.24, .24, 0, under(POST, .3), PAINT, FRAME, omit='bt')
    if not la.LOD:
        box('post plate', x, POST, 0, -.5, .5, -.6, .6, 0, .12, PAINT, pp.mixed(FRAME, .8))
    if la.LOD > 1:  # The roof hides its beam.
        return
    side = [(OPEN+.5, .12, .42), (POST+.35, .12, 1.15)]  # y, how far its top and its foot lie under the roof.
    ring = [(y, under(y, by)) for y, top, foot in side for by in (foot, top)]
    outline = [ring[0], ring[2], ring[3], ring[1]]
    verts = [(x+s*w, y, z) for s in (-1, 1) for y, z in outline]
    add('shelter beam', PAINT, FRAME, verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (3, 0, 4, 7)])
    if not la.LOD:
        la.rod('shelter brace', [(x, POST-.1, 3.9), (x, POST-2.6, under(POST-2.6, .75))], .12, PAINT, FRAME, 4, keep=True)


def shelter(rng, floor=False):
    """Five posts along the back with beams out over the bays, purlins, a roof of corrugated sheets that drains into a
    gutter at the back, a fascia round it."""
    top = [(-HALF, OPEN, HIGH), (HALF, OPEN, HIGH), (HALF, BACK, LOW), (-HALF, BACK, LOW)]
    uvs = [((x-HALF)/PITCH, (y-OPEN)/PITCH) for x, y, _ in top]
    pp.u.add_mesh('shelter roof', SHEET, ROOF, top, [(0, 1, 2, 3)], smooth=None, uvs=uvs)['own'] = True
    add('shelter ceiling', PAINT, pp.mixed(ROOF, .62), [(x, y, z-.1) for x, y, z in top], [(3, 2, 1, 0)])
    deep = .5
    for y, z, face in ((OPEN, HIGH, 'k'), (BACK, LOW, 'f')):  # The long sides' fascias, folded over the sheets' ends.
        y0, y1 = (y-.0, y+.12) if y < 0 else (y-.12, y)
        box('shelter fascia', 0, 0, 0, -HALF, HALF, y0, y1, z-deep, z+.06, PAINT, FASCIA, omit='' if la.LOD < 2 else 'b'+face)
    for x in (-HALF, HALF):
        x0, x1 = (x, x+.12) if x < 0 else (x-.12, x)
        v = [(px, y, z+dz) for dz in (-deep, .06) for px, y, z in ((x0, OPEN, HIGH), (x1, OPEN, HIGH), (x1, BACK, LOW), (x0, BACK, LOW))]
        add('shelter fascia', PAINT, FASCIA, v, [(3, 2, 1, 0), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)])
    for x in (-12.2, -6.1, 0, 6.1, 12.2):
        arm(x)
    if not la.LOD:
        for y in (-4.6, -1.9, .8, 3.5):
            box('shelter purlin', 0, y, 0, -HALF+.15, HALF-.15, -.09, .09, under(y, .16), under(y, -.02), PAINT, pp.mixed(FRAME, 1.15), omit='tlr')
    # The gutter and the pipe that empties it.
    box('shelter gutter', 0, 0, 0, -HALF, HALF, BACK, BACK+.2, LOW-.42, LOW-.14, PAINT, pp.mixed(FRAME, .8), omit='f')
    if not la.LOD:
        la.rod('shelter pipe', [(HALF-.5, BACK+.08, LOW-.4), (HALF-.5, BACK-.35, LOW-1.3), (HALF-.5, POST+.4, .1)], .12, PAINT, pp.mixed(FRAME, .8), 6, keep=True)
    if floor:
        la.block('shelter floor', -HALF, HALF, OPEN, BACK, 0, .3, CONCRETE, (.62, .62, .60), edge=.08)
        if la.LOD < 2:
            for k in range(5):
                x = max(-HALF+.35, min(HALF-.35, -HALF+26*k/4))
                f.cap('bay line', f.rect(x-.14, x+.14, OPEN+.3, 4.6), .31, pp.CLOTH, LINE)
            for k in range(4):
                x = -HALF+26*(k+.5)/4
                la.block('wheel stop', x-1.9, x+1.9, 4.55, 5.0, .3, .72, CONCRETE, (.80, .80, .76), edge=.1)


def barrier(rng):
    """Three concrete barriers in a row, narrowing upwards from a broad foot, their upper halves striped."""
    x = 24.0
    profile = [(1.4, 0), (1.4, .34), (.86, .86), (.58, 1.92), (.45, 2.1)] if la.LOD == 0 else [(1.4, 0), (.86, .86), (.45, 2.1)] if la.LOD == 1 else [(1.4, 0), (.45, 2.1)]
    for y0, y1 in ((-12.5, -4.3), (-4.1, 4.1), (4.3, 12.5)) if la.shows(.35) else ((-12.5, 12.5),):
        rim = lambda half, by=0.0: f.rect(x-half, x+half, y0+by, y1-by)
        rows = [pp.level(rim(half, .12*(i > 2)), z) for i, (half, z) in enumerate(profile)]
        split = 2-la.LOD
        if split:
            pp.loft('barrier', rows[:split+1], CONCRETE, (.84, .82, .76), 7, tones=[.72, .92, 1][la.LOD:], seam=1)
        for side in (-1, 1):  # The striped part: its two long faces and the top; plain ends.
            faces = []
            for (a, z0), (b, z1) in zip(profile[split:], profile[split+1:]):
                faces.append([(x+side*a, y0, z0), (x+side*a, y1, z0), (x+side*b, y1, z1), (x+side*b, y0, z1)])
            for quad in faces:
                quad = quad if side > 0 else quad[::-1]
                uvs = [(y/5.2, (abs(px-x)*side+pz)/5.2) for px, y, pz in quad]
                pp.u.add_mesh('barrier stripes', STRIPES, (.92, .90, .86), quad, [(0, 1, 2, 3)], smooth=None, uvs=uvs)['own'] = True
        half, z = profile[-1]
        top = pp.level(rim(half), z)
        pp.u.add_mesh('barrier top', STRIPES, (.92, .90, .86), top, [(0, 1, 2, 3)], smooth=None, uvs=[(y/5.2, (px-x+z)/5.2) for px, y, _ in top])['own'] = True
        for y, way in ((y0, 1), (y1, -1)):
            end = [(x+half, y, z) for half, z in profile[split:]]+[(x-half, y, z) for half, z in profile[split:][::-1]]
            add('barrier end', CONCRETE, (.70, .68, .63), end, [tuple(range(len(end)))[::way]])


PROPS = {'parking-shelter': lambda rng: shelter(rng, floor=True), 'parking-shelter-no-floor': shelter, 'parking-barrier': barrier}

if __name__ == '__main__' and '--' in sys.argv:
    wanted = [arg for arg in sys.argv[sys.argv.index('--')+1:] if arg in PROPS]
    for name, builder in PROPS.items():
        if not wanted or name in wanted:
            pp.write(name, builder, 'parking', 'small', la.SCENERY/'vehicles')
