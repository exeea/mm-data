"""The civilian and Castle Brian hangars as connected building kits: their pieces GLBs and kit JSONs.

Run: blender -b --factory-startup --python hangar_civilian_castle_brian.py -- [civilian|castle-brian ...]
Writes data/models/buildings/standard/hangar-<weight>-pieces.glb and hangar-<weight>.json, for the game's bays kit
(GeneratedKit, BayKit), as hangar_kits.py writes the other four hangars. Then `python far_levels.py hangar-<weight>` (the
system Python) selects the visible panels for the distant level.

The user's picks (2026-12-11, from option sheets of pieces modelled in Blender): a civilian hangar is a timber `barn`
(weathered boards on posts, a lean-to, sliding plank doors; the default) or a `tin-shed` (galvanised sheets bought over
the years on a timber frame); a Castle Brian hangar is a `casemate` (ferrocrete on a battered glacis between gunmetal ribs;
the default) or an `exoskeleton` (gunmetal columns, beams and braces over ferrocrete), the gunmetal of the Castle Brian
walls. A hangar is a hall: no storey shows rooms' windows. Each kit has two roofs, either drawn by either variant: `vault`
(civilian a tin gable, Castle Brian an armoured arch with gunmetal ribs) and `flat`.
"""
import random  # noqa: F401  (the builders take an rng)
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import civic_blocks as c
import civic_habitat as h
import hangar_kits as hk
import standard_buildings as sb
import theme_kits as k
from civic_habitat import CAST, PAINT, STEEL, add, cuboid
from theme_kits import LEVEL, W

quad = sb.quad
PLANKS, FERRO = sb.PLANKS, sb.FERRO
TIN = hk.TIN_ROOF  # Corrugated sheet.
TIN_PAINTED = 'structures/common/corrugated-painted'
LOUVRE = h.SLATS
MATTE, ARMOUR, HAZARD = hk.MATTE, hk.ARMOUR, hk.HAZARD
KERB, DARK = sb.KERB, sb.DARK
GUNMETAL, GUN_DARK, PALE, SHADE = sb.GUNMETAL, sb.GUN_DARK, sb.PALE, sb.SHADE
LONE = k.LONE
DOOR_SILL = (CAST, KERB)

# -- Civilian: a timber barn -----------------------------------------------------------------------------------------
BOARD = (.94, .92, .88)  # Weathered boards, near white in their pigment: the building's tint colours them.
TRIMWOOD = (.62, .58, .52)  # Posts, casings and fascias: the same timber, older.
NEW_BOARD = (1.0, .90, .76)  # A board put in last year.
GALV = (.74, .75, .74)  # Galvanised gutters.
TIN_ROOF = (.70, .68, .65)  # The roof's sheets, weathered.
BOARD_REPEAT = 9.0  # The boards' texture: about a third of a metre a board.


def casing(x0, x1, z0, z1, width=.45, sill=True):
    """Boards round an opening; a sill under it."""
    for a, b in ((x0-width, x0), (x1, x1+width)):
        cuboid('casing', a, b, -.14, 0, z0, z1+width, PLANKS, TRIMWOOD, omit='bk')
    cuboid('casing', x0, x1, -.14, 0, z1, z1+width, PLANKS, TRIMWOOD, omit='bklr')
    if sill:
        cuboid('sill', x0-width-.15, x1+width+.15, -.4, 0, z0-.3, z0, PLANKS, TRIMWOOD, omit='k')


def barn_window(x, z, rng, w=3.4, height=3.4):
    """A four-pane window in a timber casing."""
    x0, x1 = x-w/2, x+w/2
    k.recess('window', x0, x1, z, z+height, .35, TRIMWOOD, PLANKS)
    sb.pane(x0, x1, z, z+height, .3, rng, .25)
    cuboid('glazing bar', x-.07, x+.07, .18, .3, z, z+height, PLANKS, TRIMWOOD, omit='kbt', detail=True)
    cuboid('glazing bar', x0, x1, .18, .3, z+height/2-.07, z+height/2+.07, PLANKS, TRIMWOOD, omit='klr', detail=True)
    casing(x0, x1, z, z+height)


def ledged_door(x, z, w=4.0, height=7.4):
    """A ledged and braced door of boards: two ledges and a brace between them."""
    x0, x1 = x-w/2, x+w/2
    k.recess('door', x0, x1, z, z+height, .3, TRIMWOOD, PLANKS)
    quad('door leaf', PLANKS, (.80, .76, .70), (x0, .25, z), (x1, .25, z), (x1, .25, z+height), (x0, .25, z+height))
    for ledge in (z+1.0, z+height-1.5):
        cuboid('door ledge', x0+.15, x1-.15, .05, .25, ledge, ledge+.5, PLANKS, TRIMWOOD, omit='k', detail=True)
    quad('door brace', PLANKS, TRIMWOOD, (x0+.2, .04, z+1.5), (x0+.9, .04, z+1.5), (x1-.2, .04, z+height-1.5), (x1-.9, .04, z+height-1.5),
         detail=True)
    casing(x0, x1, z, z+height, sill=False)


def lean_to(rng, foot):
    """A lean-to along the bay: tin on rafters from the wall down to a beam on two posts; firewood and drums under it."""
    x0, x1, out, high, low = 2.0, 22.0, -4.5, 9.6, 7.6
    quad('lean-to roof', TIN, TIN_ROOF, (x0-.4, out-.5, low-.25), (x1+.4, out-.5, low-.25), (x1+.4, 0, high), (x0-.4, 0, high))
    quad('lean-to boards', PLANKS, TRIMWOOD, (x0-.4, 0, high-.12), (x1+.4, 0, high-.12), (x1+.4, out-.5, low-.37), (x0-.4, out-.5, low-.37))
    cuboid('lean-to beam', x0, x1, out-.25, out+.35, low-1.2, low-.3, PLANKS, TRIMWOOD, omit='lr')
    for x in (x0+.3, x1-.3):
        cuboid('lean-to post', x-.25, x+.25, out-.2, out+.3, 0, low-1.2, PLANKS, TRIMWOOD, omit='bt')
    cuboid('woodpile', 3.0, 13.0, -2.4, -.1, foot, foot+3.2, PLANKS, (.74, .64, .52), omit='bk')
    for x, y in ((16.0, -1.6), (18.4, -2.2), (17.0, -3.6)):
        h.round_prism('drum', x, y, 0, 3.0, .95, PAINT, rng.choice(((.40, .44, .36), (.52, .30, .22), (.30, .36, .44))), 8)


def barn_bay(rng, kind, base):
    """A pole barn's wall between two posts: vertical boards on girts, a concrete curb under them. kind: `plain`,
    `window` (one on the ground, two up), `door` (a ledged door), `patched` (boards renewed and a tin sheet nailed over),
    `lean` (a lean-to)."""
    foot = 1.0 if base else 0.0
    windows = {'window': [(12, 9.8)] if base else [(6.5, 7.5), (17.5, 7.5)]}.get(kind, [])
    holes = [(x-1.7, x+1.7, z, z+3.4) for x, z in windows]
    if kind == 'door':
        holes.append((10.0, 14.0, foot, foot+7.4))
    k.facade('wall boards', holes, foot, LEVEL, colour=BOARD, du=6, dv=6, key=PLANKS, amount=.8, **({'foot': foot} if base else {}))
    for x, z in windows:
        barn_window(x, z, rng)
    for x0, x1, omit in ((0, .4, 'bkl'), (W-.4, W, 'bkr')):  # A post's face board: with the next bay's, a post.
        cuboid('post', x0, x1, -.3, 0, foot, LEVEL, PLANKS, TRIMWOOD, omit=omit+'t')
    cuboid('girt board', .4, W-.4, -.1, 0, 8.6, 9.0, PLANKS, TRIMWOOD, omit='klr', detail=True)
    if base:
        cuboid('curb', 0, W, -.45, 0, 0, foot, CAST, KERB, omit='bklr')
    if kind == 'door':
        ledged_door(12, foot)
        h.lamp(12, 0, foot+8.6)
    elif kind == 'lean':
        lean_to(rng, foot)
    elif kind == 'patched':
        for x, z0, z1 in ((4.2, foot, 11.0), (5.1, foot, 9.0), (15.6, 6.0, LEVEL), (19.4, foot, 13.0)):
            quad('wall board new', PLANKS, NEW_BOARD, (x, -.03, z0), (x+.9, -.03, z0), (x+.9, -.03, z1), (x, -.03, z1))
        quad('tin patch', TIN, (.62, .50, .42), (8.0, -.06, foot+.4), (12.2, -.06, foot+.4), (12.2, -.06, foot+5.2), (8.0, -.06, foot+5.2))
    k.back_wall(W, 0, LEVEL, depth=1.0)


def timber_eave(rng, kind):
    """The roof's edge along every wall, either variant's: a fascia board on the rafters' ends, a galvanised gutter along its
    face (under a gable, the tie). A straight gutter front avoids a bright band of reflected sky."""
    cuboid('fascia', 0, W, -1.6, -1.3, -1.6, .1, PLANKS, TRIMWOOD, omit='klr')
    cuboid('fascia', 0, W, -1.6, 0, .1, .35, PLANKS, TRIMWOOD, omit='bklr')
    quad('gutter', MATTE, GALV, (0, -1.62, -.6), (W, -1.62, -.6), (W, -1.62, .1), (0, -1.62, .1))
    if kind == 'pipe':
        quad('downpipe head', MATTE, GALV, (11.5, -1.63, -1.6), (12.5, -1.63, -1.6), (12.5, -1.63, -.6), (11.5, -1.63, -.6), detail=True)


# -- Civilian: a tin shed on a timber frame --------------------------------------------------------------------------
# Sheets as a farm buys them over the years: mostly galvanised, some painted white, a few in faded red oxide.
SHEETS = ((TIN, (.80, .80, .78)),)*6+((TIN, (.72, .72, .70)),)*3+((TIN_PAINTED, (.90, .89, .86)),)*2+(
    (TIN, (.70, .56, .50)), (TIN, (.64, .52, .44)))
LAP = 9.6  # Where the upper row of sheets laps over the lower.


def sheet_row(z0, z1, y, holes, rng, ragged=.35, fibre=()):
    """A row of sheets a metre wide from z0 to z1 at y, their tops ragged below the storey's top; `fibre`: the indices of
    fibreglass sheets, lit dimly from inside at night."""
    x, index = 0.0, 0
    while x < W-1e-6:
        x1 = min(W, x+3.0)
        if not any(a <= x+.1 and b >= x1-.1 and za <= z0+.1 and zb >= z1-.1 for a, b, za, zb in holes):
            top = z1-(rng.uniform(0, ragged) if z1 < LEVEL else 0)
            if index in fibre:
                quad('fibreglass', TIN_PAINTED, (.94, .90, .66), (x, y, z0), (x1, y, z0), (x1, y, top), (x, y, top), light='dim')
            else:
                key, colour = rng.choice(SHEETS)
                quad('wall sheet', key, colour, (x, y, z0), (x1, y, z0), (x1, y, top), (x, y, top))
        x, index = x1, index+1


def tin_bay(rng, kind, base):
    """Corrugated sheets nailed to a timber frame, two rows lapped at LAP; posts at the bay's ends outside them. kind:
    `plain`, `light` (fibreglass sheets up high), `door` (a sheet door in a timber frame), `patched` (a sheet gone: the
    dark hall behind it, the girts across)."""
    foot = 1.2 if base else 0.0
    holes = []
    if kind == 'door':
        holes.append((9.0, 15.0, foot, LAP+.4))
    elif kind == 'patched':
        holes.append((15.0, 18.0, LAP, LEVEL))
    sheet_row(foot, LAP+.4, 0.0, holes, rng)
    sheet_row(LAP, LEVEL, -.06, holes, rng, fibre=(2, 5) if kind == 'light' else ())
    if kind == 'patched':
        quad('hole back', PAINT, (.16, .16, .15), (15.0, .8, LAP), (18.0, .8, LAP), (18.0, .8, LEVEL), (15.0, .8, LEVEL))
        for z in (LAP+2.6, LEVEL-3.0):
            cuboid('girt', 15.0, 18.0, .1, .5, z, z+.4, PLANKS, TRIMWOOD, omit='klr', detail=True)
    for x0, x1, omit in ((0, .45, 'bkl'), (W-.45, W, 'bkr')):
        cuboid('post', x0, x1, -.5, -.06, 0, LEVEL, PLANKS, TRIMWOOD, omit=omit+'t')
    if base:
        cuboid('block sill', 0, W, -.3, 0, 0, foot, CAST, KERB, omit='bklr')
    if kind == 'door':
        x0, x1 = 9.6, 14.4
        for a, b in ((9.0, x0), (x1, 15.0)):
            cuboid('door post', a, b, -.4, 0, foot, LAP+.4, PLANKS, TRIMWOOD, omit='bk')
        cuboid('door head', 9.0, 15.0, -.4, 0, LAP-.2, LAP+.4, PLANKS, TRIMWOOD, omit='k')
        quad('door leaf', TIN, (.70, .56, .50), (x0, .2, foot), (x1, .2, foot), (x1, .2, LAP-.2), (x0, .2, LAP-.2))
        h.lamp(12, 0, LAP+1.0)
    k.back_wall(W, 0, LEVEL, depth=1.0)


# -- Castle Brian: a casemate -----------------------------------------------------------------------------------------
FACE = -1.2  # The ferrocrete face, out of the wall line.
TOE = -6.0  # The glacis' foot: it leans back over the ground storey to FACE.
RIB = .55  # Half a gunmetal rib at each end of a bay.
RIB_OUT = 1.85  # How far a rib stands out of its wall, its flange included.


def glacis(z):
    """The glacis' y at height z."""
    return TOE+(FACE-TOE)*z/LEVEL
EDGE = -1.9  # The roof edge's front, either variant's: over the casemate's face and the exoskeleton's columns.


def shifted(build, dy):
    """Runs build() and moves what it added dy along y: facade() and recess() draw at the wall line."""
    before = {key: len(b['v']) for key, b in h.bins.items()}
    build()
    for key, b in h.bins.items():
        start = before.get(key, 0)
        b['v'][start:] = [(x, y+dy, z) for x, y, z in b['v'][start:]]


def ribs(base):
    """Half a gunmetal rib at each end of the bay: a web and its flange, bolted; on the ground storey leaning with the
    glacis."""
    for x0, x1 in ((0, RIB), (W-RIB, W)):
        if base:
            c.extrude('rib', [(0, 0), (-TOE+RIB_OUT-.25, 0), (-FACE+RIB_OUT-.25, LEVEL), (0, LEVEL)], k.front, x0, x1, STEEL, GUNMETAL)
            c.extrude('rib flange', [(-TOE+RIB_OUT-.25, 0), (-TOE+RIB_OUT, 0), (-FACE+RIB_OUT, LEVEL), (-FACE+RIB_OUT-.25, LEVEL)], k.front, x0, x1,
                      STEEL, GUN_DARK)
        else:
            cuboid('rib', x0, x1, FACE-RIB_OUT+.25, FACE, 0, LEVEL, STEEL, GUNMETAL, omit='bk')
            cuboid('rib flange', x0, x1, FACE-RIB_OUT, FACE-RIB_OUT+.25, 0, LEVEL, STEEL, GUN_DARK, omit='b')
    if not base:
        sb.bolts([(x, z) for x in (.3, W-.3) for z in range(2, int(LEVEL), 3)], FACE-RIB_OUT-.02, .12)


def louvre_band(x0, x1, z0, z1, depth=1.6):
    """An armoured louvre deep in the ferrocrete, in a gunmetal frame."""
    k.recess('louvre', x0, x1, z0, z1, depth, SHADE, FERRO)
    quad('louvre slats', LOUVRE, (.42, .45, .50), (x0, depth-.3, z0), (x1, depth-.3, z0), (x1, depth-.3, z1), (x0, depth-.3, z1))
    for za, zb in ((z1, z1+.4), (z0-.4, z0)):
        cuboid('louvre frame', x0-.4, x1+.4, -.2, 0, za, zb, STEEL, GUNMETAL, omit='k', detail=True)


PORCH = 7.6, 16.4, 10.0  # The porch's sides and top.


def casemate_door(rng):
    """A personnel blast door in a ferrocrete porch standing out of the glacis' foot, a gunmetal lintel over it."""
    (x0, x1, top), y = PORCH, TOE-.6
    a, b, head = 9.6, 14.4, 7.6
    for p, q, r, s in (((x0, 0), (a, 0), (a, top), (x0, top)), ((b, 0), (x1, 0), (x1, top), (b, top)), ((a, head), (b, head), (b, top), (a, top))):
        quad('wall porch', FERRO, PALE, *((x, y, z) for x, z in (p, q, r, s)))
    for x, flip in ((x0, False), (x1, True)):
        corners = [(x, y, 0), (x, TOE, 0), (x, glacis(top), top), (x, y, top)]
        quad('wall porch', FERRO, SHADE, *(corners if flip else corners[::-1]))
    quad('porch top', CAST, (.80, .80, .77), (x0, y, top), (x1, y, top), (x1, glacis(top), top), (x0, glacis(top), top))
    for x, flip in ((a, True), (b, False)):
        corners = [(x, y, 0), (x, y+1.0, 0), (x, y+1.0, head), (x, y, head)]
        quad('door reveal', FERRO, SHADE, *(corners if flip else corners[::-1]))
    quad('door soffit', FERRO, (.55, .55, .53), (a, y+1.0, head), (b, y+1.0, head), (b, y, head), (a, y, head))
    quad('blast door', ARMOUR, (1, 1, 1), (a, y+1.0, 0), (b, y+1.0, 0), (b, y+1.0, head), (a, y+1.0, head))
    cuboid('lintel', a-.8, b+.8, y-.25, y, head, head+1.2, STEEL, GUNMETAL, omit='k')
    sb.bolts([(x, head+.6) for x in (9.4, 10.9, 12.4, 13.9, 15.4)], y-.27)
    quad('door hazard', HAZARD, (1, 1, 1), (a, y-.02, head+1.3), (b, y-.02, head+1.3), (b, y-.02, head+2.1), (a, y-.02, head+2.1), detail=True)
    hk.work_light(12, 9.9, y-.02)


def casemate_bay(rng, kind, base):
    """A ferrocrete wall standing FACE out between gunmetal ribs; on the ground the glacis, leaning back from TOE. kind:
    `plain`, `louvre` (an armoured louvre band up high), `slit` (armoured glass behind shutters), `lamp`; on the ground
    `plain`, `marked` (hazard stripes along the toe), `lamp`, `door` (a blast door in a ferrocrete porch) and `intake` (an
    armoured intake at the glacis' foot). Most ground kinds keep the glacis clear."""
    ribs(base)
    holes = []
    if kind == 'louvre':
        holes.append((4.0, 20.0, 10.0, 13.4))
    elif kind == 'slit':
        holes.append((4.0, 20.0, 9.6, 12.4))
    if not base:
        shifted(lambda: k.facade('wall ferrocrete', holes, 0.0, LEVEL, colour=PALE, du=6, dv=6, key=FERRO, amount=.7), FACE)
    else:
        x0, x1, top = PORCH
        parts = ((RIB, x0, 0), (x0, x1, top), (x1, W-RIB, 0)) if kind == 'door' else ((RIB, W-RIB, 0),)
        for a, b, z in parts:
            quad('wall glacis', FERRO, PALE, (a, glacis(z), z), (b, glacis(z), z), (b, FACE, LEVEL), (a, FACE, LEVEL))
        if kind == 'door':
            casemate_door(rng)
        elif kind == 'marked':
            quad('glacis stripe', HAZARD, (1, 1, 1), (RIB, glacis(.6)-.03, .6), (W-RIB, glacis(.6)-.03, .6), (W-RIB, glacis(2.0)-.03, 2.0),
                 (RIB, glacis(2.0)-.03, 2.0), detail=True)
        elif kind == 'lamp':
            hk.work_light(12, 10.0, glacis(10.0)-.05)
        elif kind == 'intake':
            cuboid('intake hood', 7.0, 17.0, TOE-.6, TOE+2.4, 1.0, 5.4, FERRO, SHADE, omit='bk')
            quad('intake louvre', LOUVRE, (.42, .45, .50), (7.6, TOE-.62, 1.6), (16.4, TOE-.62, 1.6), (16.4, TOE-.62, 4.6), (7.6, TOE-.62, 4.6))
            cuboid('intake frame', 7.3, 16.7, TOE-.75, TOE-.6, 1.3, 4.9, STEEL, GUNMETAL, omit='k', detail=True)
    if kind == 'louvre':
        z0, z1 = holes[0][2:]
        shifted(lambda: louvre_band(4.0, 20.0, z0, z1), FACE)
    elif kind == 'slit':
        shifted(lambda: (k.recess('band', 4.0, 20.0, 9.6, 12.4, 1.2, SHADE, FERRO), sb.strip(9.6, 12.4, rng, .45, 4.0, 20.0, 1.15, .3)), FACE)
    elif kind == 'lamp' and not base:
        hk.work_light(12, 14.0, FACE-.02)
    k.back_wall(W, 0, LEVEL, depth=2.0)


# -- Castle Brian: an exoskeleton ----------------------------------------------------------------------------------------

def exo_bay(rng, kind, base):
    """Ferrocrete between gunmetal columns (the Castle Brian building's exoskeleton), a girt beam at mid height and the
    edge beam; braces across some bays. kind: `plain`, `band` (an armoured clerestory band), `brace-up`, `brace-down`; on
    the ground also `vault` (a round vault door). The columns stand out from the wall and cast shadows at both distances."""
    sb.frame(base)
    holes = [(2.8, 21.2, 11.4, 14.8)] if kind == 'band' else []
    k.facade('wall ferrocrete', holes, 0, LEVEL, colour=PALE, du=4, dv=4.5, key=FERRO, amount=.7)
    if kind == 'band':
        sb.band(11.4, 14.8, rng, .5)
    sb.beam(LEVEL-1.5, LEVEL, 1.2)
    sb.beam(8.4, 9.3, 1.0)
    if kind in ('brace-up', 'brace-down'):
        shifted(lambda: sb.brace(kind == 'brace-up', .8, LEVEL-2.3), .15)
    if base:
        if kind == 'vault':
            sb.vault_door(rng)
        else:
            c.extrude('wall plinth', [(0, 0), (1.4, 0), (1.1, .8), (0, 3.4)], k.front, sb.COLUMN+.5, W-sb.COLUMN-.5, FERRO, SHADE)
    k.back_wall(W, 0, LEVEL, depth=3.0)


def vent_cowl(rng):
    """An armoured vent: a ferrocrete block under a gunmetal hood."""
    cuboid('vent block', -4, 4, -3, 3, 0, 3.0, FERRO, SHADE, omit='b')
    add('vent cowl', STEEL, GUNMETAL, [(-4.6, -3.6, 3.0), (4.6, -3.6, 3.0), (4.6, 3.6, 3.0), (-4.6, 3.6, 3.0), (-3.2, -2.4, 4.4), (3.2, -2.4, 4.4),
                                      (3.2, 2.4, 4.4), (-3.2, 2.4, 4.4)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    for wall, a0, a1 in (((0, -3, c.SOUTH), -3.2, 3.2), ((0, 3, c.NORTH), -3.2, 3.2)):
        c.quad('vent louvre', wall, a0, a1, .7, 2.5, .05, h.SLATS, (.42, .45, .50))


def armoured_hatch(rng):
    cuboid('hatch kerb', -3, 3, -3, 3, 0, 1.2, FERRO, SHADE, omit='b')
    h.deck('hatch lid', -2.7, 2.7, -2.7, 2.7, 1.22, STEEL, GUNMETAL)


def gunmetal_eave(rng, kind):
    """The roof's edge along every wall, either variant's: a gunmetal edge beam over the casemate's face and the
    exoskeleton's columns, bolted (under a gable, the tie), and an armoured block with sloped sides astride it, which
    sets this hall's outline apart from above."""
    cuboid('edge beam', 0, W, EDGE, .3, -1.4, .4, STEEL, GUNMETAL, omit='lr')
    cuboid('edge beam flange', 0, W, EDGE-.25, EDGE, -1.4, -1.0, STEEL, GUN_DARK, omit='klr')
    sb.bolts([(x, -.5) for x in (4, 20)], EDGE-.02)
    # No deeper than this: the roof would cut it to slivers over a single hex's gable.
    foot, top = [(6, EDGE-.3), (18, EDGE-.3), (18, 3.0), (6, 3.0)], [(7.4, EDGE+.9), (16.6, EDGE+.9), (16.6, 2.4), (7.4, 2.4)]
    add('armoured block', FERRO, PALE, [(x, y, .3) for x, y in foot]+[(x, y, 5.0) for x, y in top], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    add('block lid', STEEL, GUNMETAL, [(x, y, 5.0) for x, y in top], [(0, 1, 2, 3)])
    if kind == 'lamps':
        for x in (3, 21):
            hk.work_light(x, -2.4, EDGE-.27)


def gunmetal_parapet(rng, kind):
    """The flat roof's edge: a ferrocrete parapet out to the edge beam's line under a gunmetal coping."""
    cuboid('wall parapet', 0, W, EDGE, .6, 0, 3.0, FERRO, PALE, omit='blr')
    cuboid('edge beam', 0, W, EDGE, .3, -1.4, 0, STEEL, GUNMETAL, omit='lrt')
    cuboid('coping', 0, W, EDGE-.2, .8, 3.0, 3.4, STEEL, GUNMETAL, omit='blr')
    sb.bolts([(x, -.7) for x in (4, 8, 12, 16, 20)], EDGE-.02)
    if kind == 'lamps':
        for x in (6, 18):
            hk.work_light(x, 1.4, EDGE-.02)


# -- Kits -----------------------------------------------------------------------------------------------------------------

def bays(prefix, builder, base, floor):
    """Pieces <prefix>-base-<kind> and <prefix>-<kind>, each built by builder(rng, kind, base)."""
    result = {}
    for kind in base:
        result[f'{prefix}-base-{kind}'] = lambda rng, kind=kind: builder(rng, kind, True)
    for kind in floor:
        result[f'{prefix}-{kind}'] = lambda rng, kind=kind: builder(rng, kind, False)
    return result


def variant(name, prefix, base, upper, planar, fittings, large_door, inset, door='door'):
    """A variant: its ground storey's runs (its side `door` piece among each), its upper storeys', its large doors."""
    run = lambda names, entrance=None: k.run([f'{prefix}-{n}' for n in names], planar, entrance and f'{prefix}-{entrance}')
    return {'name': name, 'roof': 'flat', 'vaulted': 'vault', 'lone': LONE, 'bandEnd': 1.75, 'varyBays': True,
            'floors': {'material': CAST, 'repeat': 12.0, 'inset': inset, 'heights': [0.05]}, 'fittings': fittings, 'largeDoor': large_door,
            'base': [run(['base-'+n for n in names], 'base-'+door) for names in base], 'floor': [run(names) for names in upper]}


def roof(material, repeat, edges, planar, lights, vault=None):
    """A roof: its slab, its edge's run, its vault if it has one."""
    return {'material': material, 'repeat': repeat, 'inset': 0.0 if vault else k.OFF_WALL, 'heights': [0.3], 'aviationLights': lights, **({'vault': vault} if vault else {}),
            'runs': [k.run(edges, planar)]}


def civilian():
    barn = {PLANKS: BOARD_REPEAT, TIN: 12.0}
    tin = {TIN: 12.0, TIN_PAINTED: 12.0, PLANKS: BOARD_REPEAT}
    pieces = {
        **bays('barn', barn_bay, ('plain', 'window', 'door', 'patched', 'lean'), ('plain', 'window', 'patched')),
        **bays('tin', tin_bay, ('plain', 'door', 'patched'), ('plain', 'light', 'patched')),
        'eave': lambda rng: timber_eave(rng, 'plain'), 'eave-pipe': lambda rng: timber_eave(rng, 'pipe'),
        'ridge-vent': hk.light_ridge_vent, 'skylight': hk.light_skylight, 'stovepipe': sb.stovepipe,
    }
    fittings = [{'ridge-vent': [[0, 13, 0], [0, -13, 0]]}, {'skylight': [[0, -12, 0], [0, 12, 0]]}, {'stovepipe': [[-11, 10, 0]], 'skylight': [[6, -12, 0]]},
                {'ridge-vent': [[-3, 13, 0]], 'stovepipe': [[11, -10, 0]]}, {'skylight': [[12, 0, 90], [-12, 0, 90]]},
                {'ridge-vent': [[13, 0, 90]], 'stovepipe': [[-12, -8, 0]]}]
    edges = ['eave', 'eave-pipe', 'eave']
    vault = k.vault('gable', 6.0, TIN_ROOF, (PLANKS+'#paint', BOARD, BOARD_REPEAT), (PLANKS, TRIMWOOD, BOARD_REPEAT), rib=(1.0, 0.0), segments=(1,))
    roofs = {'vault': roof(TIN, 12.0, edges, barn, False, vault), 'flat': roof(sb.FELT, 24.0, edges, barn, False)}
    variants = [
        variant('barn', 'barn', (['plain', 'lean', 'plain', 'window'], ['window', 'plain', 'patched', 'lean']),
                (['plain', 'window', 'patched', 'plain'], ['window', 'plain', 'plain', 'patched']), barn, fittings,
                k.door((PLANKS, (.58, .50, .42), BOARD_REPEAT), (PLANKS, TRIMWOOD, BOARD_REPEAT), jamb=1.2, header=1.6, out=.6, depth=2.0, recess=.5,
                       lintel=.8, panel=4.5, section=8.0, seam=(PLANKS, (.40, .36, .32), BOARD_REPEAT), threshold=DOOR_SILL, apron=3.0), 1.0),
        variant('tin-shed', 'tin', (['plain', 'patched', 'plain'], ['patched', 'plain', 'plain']),
                (['light', 'plain', 'patched', 'plain'], ['plain', 'light', 'plain', 'patched']), tin, fittings,
                k.door((TIN, (.56, .60, .58), 12.0), (PLANKS, TRIMWOOD, BOARD_REPEAT), jamb=1.0, header=1.4, out=.5, depth=2.0, recess=.5,
                       lintel=.8, panel=4.5, section=6.0, seam=(PLANKS, (.40, .36, .32), BOARD_REPEAT), threshold=DOOR_SILL, apron=3.0), 1.0),
    ]
    return pieces, roofs, variants


def castle_brian():
    planar = {FERRO: 18.0}
    pieces = {
        **bays('casemate', casemate_bay, ('plain', 'marked', 'lamp', 'intake', 'door'), ('plain', 'louvre', 'slit', 'lamp')),
        **bays('exo', exo_bay, ('plain', 'brace-up', 'vault', 'brace-down'), ('band', 'brace-up', 'plain', 'brace-down')),
        'eave': lambda rng: gunmetal_eave(rng, 'plain'), 'eave-lamps': lambda rng: gunmetal_eave(rng, 'lamps'),
        'parapet': lambda rng: gunmetal_parapet(rng, 'plain'), 'parapet-lamps': lambda rng: gunmetal_parapet(rng, 'lamps'),
        'vent-cowl': vent_cowl, 'hatch': armoured_hatch, 'plant': lambda rng: c.plant_box('plant', -9, 9, -5, 5, 0, 6, 2, rows=2),
    }
    fittings = [{'vent-cowl': [[-9, 11, 0]], 'hatch': [[9, -12, 0]]}, {'plant': [[0, 11, 0]], 'hatch': [[0, -14, 0]]}, {'vent-cowl': [[12, 5, 90], [-9, -11, 0]]},
                {'hatch': [[-10, 11, 0]], 'vent-cowl': [[9, 11, 0]]}, {'plant': [[-11, 0, 90]], 'vent-cowl': [[11, 8, 0]]}, {'hatch': [[-9, -12, 0], [12, 7, 0]]}]
    # The arch keeps its six facets a side far: with three its bands of light moved at the switch.
    vault = k.vault('arch', 9.0, (1, 1, 1), (FERRO+'#paint', PALE, 18.0), (STEEL, GUNMETAL), rib=(2.2, .9), segments=(6, 3, 2))
    roofs = {'vault': roof(hk.DARK_ROOF, 24.0, ['eave', 'eave-lamps', 'eave'], planar, True, vault),
             'flat': roof(hk.DARK_ROOF, 24.0, ['parapet', 'parapet-lamps', 'parapet'], planar, True)}
    stripe = (HAZARD, (1, 1, 1), 6.0)
    variants = [
        variant('casemate', 'casemate', (['plain', 'marked', 'intake', 'lamp'], ['lamp', 'plain', 'marked', 'intake']),
                (['louvre', 'plain', 'slit', 'lamp'], ['plain', 'slit', 'plain', 'louvre']), planar, fittings,
                k.door((ARMOUR, (1, 1, 1), 18.0), (FERRO, PALE, 18.0), jamb=2.6, header=3.0, out=3.0, depth=4.2, recess=1.0, lintel=.8, panel=6.0,
                       section=10.0, seam=(hk.YELLOW, (.75, .70, .55), 6.0), stripe=stripe, stripeHeight=2.0, threshold=DOOR_SILL, apron=6.0), 2.0),
        variant('exoskeleton', 'exo', (['plain', 'brace-up', 'plain', 'brace-down'], ['brace-down', 'plain', 'brace-up', 'plain']),
                (['band', 'brace-up', 'plain', 'brace-down'], ['brace-down', 'band', 'brace-up', 'plain']), planar, fittings,
                k.door((k.SECTIONAL, (.52, .55, .58), 12.0), (STEEL, GUNMETAL, 12.0), jamb=2.4, header=2.6, out=2.2, depth=4.0, recess=.8, lintel=.8,
                       panel=3.0, section=12.0, seam=(STEEL, GUN_DARK, 12.0), stripe=stripe, stripeHeight=2.0, threshold=DOOR_SILL, apron=5.0), 3.0, 'vault'),
    ]
    return pieces, roofs, variants


KITS = {'civilian': civilian, 'castle-brian': castle_brian}


def build(weight):
    name = f'hangar-{weight}'
    k.KITS[name] = KITS[weight]()
    # Walls take a building's tint; frames, ribs, trims, roofs and equipment keep theirs.
    k.build(name, folder='standard', painted=lambda obj: obj.name.startswith('wall'))


if __name__ == '__main__' and '--' in sys.argv:
    for weight in sys.argv[sys.argv.index('--')+1:] or list(KITS):
        build(weight)
