"""objects.py [name ...] : the lunar base's roof machinery and its gate as board objects (data/models/board/scenery/<folder>/<name>.glb)."""
from parts import *
import random
from shapes import CHEQUER,CONCRETE,GREY,build
import roofs
FLOOR=tint(GUN,.62)
SKIN=tint(GUN,.78,.765,.69)     # A drum's shell: warm dark steel.
STAND=finish(LUNAR+'habitat-wall#deck',36,OLIVE)     # Machinery a unit stands on.
BLUE=finish('structures/buildings/tower-glass',12,(.22,.52,.86),(.025,.10,.22),True)

def kerbed(p,x,y,c,look=PALE,width=1.3,high=1.0,floor=FLOOR):
    """A dark bed with a pale kerb, its corners cut: what a machine stands in."""
    o=cut(-x,x,-y,y,c); p.prism(floor,inset(o,width*.6),0,.22,walls=False); p.kerb(look,o,0,high,width,.3,high-.22)

def shaft(p,y0,y1,w,h,look):
    """A flat drive housing from drum to drum, ribbed."""
    with p.at(turn=90):
        a,b=y0+(y1-y0)*.36,y0+(y1-y0)*.68; barrel(p,look,[(y0,w,h),(a-.3,w,h),(a,w+.45,h+.45),(a+.3,w,h),(b-.3,w,h),(b,w+.45,h+.45),(b+.3,w,h),(y1,w,h)] if not p.level else [(y0,w,h),(y1,w,h)],12)

# x, half the width, the crown's height over the sunk deck. Between its collars a drum is bowed: where the outer lamps lie it leans by 27 degrees, and they look a tenth narrower from above. Its heads beyond them are blunt.
RING=Cask([(0,12.9,11.1),(6,12.88,11.08),(11,12.8,10.93),(15,12.7,10.5),(18,12.6,9.85),(20,12.45,9.2),(22,12.3,8.32),(24,12.1,7.35),(26,11.95,6.85),(29,11.7,6.55),(31.5,11.2,6.05),(33.7,10.1,5.2),(35.4,8.4,4.05),(36.5,6.5,2.9)])
DRUM=Cask([(0,8.0,8.4),(5,8.0,8.33),(9,7.95,8.0),(11.5,7.85,7.5),(13,7.7,7.05),(15,7.2,6.25),(16.8,6.3,5.1),(17.9,5.1,3.9),(18.5,4.0,3.0)])
SHAFT=tint(GUN,.74,.73,.68)
def lit(low,high): return lambda t:low+(high-low)*max(0,min(1,(t-.15)/.85))**1.3     # A shell's own shade: dark flanks, one broad light band on the crown.

def seam(p,cask,look,s,wide,out,sides,upto=0,flat=False):
    """A soft band round a cask, a length `s` along its crown: a ridge, or `flat`."""
    if p.level<=upto: cask.skin(p,look,[s-wide/2,s-wide/2+.35,s+wide/2-.35,s+wide/2] if flat else [s-wide/2,s,s+wide/2],sides,lit(.8,1.0),[-.03,out,out,-.03] if flat else [-.03,out,-.03])

def stations(cask,shares): q=[cask.long*k for k in shares]; return [-v for v in q[:0:-1]]+q

def heads_of(p,cask,look):
    """The upright faces that close a cask's ends."""
    for x in (-1,1):
        v=[(x*cask.end,*cask.section(cask.end,math.pi*k/8)) for k in range(9)]; p.add(look,v,[list(range(9)) if x<0 else list(range(9))[::-1]],smooth=False)

def generator_ring(p):
    """A generator drum across the roof, seven lamps of one size in its bowed crown, a collar and a blunt head at either end. Its shafts reach half way to the next."""
    p.box(FLOOR,-36.5,36.5,-15.5,15.5,0,.25,omit='blrfk',keep=True)
    c=RING; xs=[(0,3.5,7,10.5,13.5,16,18.5,20.5,22.5,24.5,26.5,29,31.5,33.2,34.6,35.7,36.5),(0,8,15,20,24.5,30,34,36.5),(0,15,25,36.5)][min(p.level,2)]
    c.skin(p,SKIN,[-c.way(x) for x in xs[:0:-1]]+[c.way(x) for x in xs],20,lit(.70,1.22)); heads_of(p,c,tint(GUN,.6))
    for x in (-1,1):
        seam(p,c,tint(GUN,.62),c.way(x*26.2),2.4,.5,20,1,True); seam(p,c,tint(PALE,.8,.79,.70),c.way(x*24.4),.6,.3,20)
        c.lid(p,tint(GUN,.60),*sorted((x*29.0,x*33.0)),4.3,.22,0); c.lid(p,tint(BLOCK,.62,.62,.50),*sorted((x*29.7,x*32.3)),3.5,.4)
    for x in (-18.5,-11.1,-3.7,3.7,11.1,18.5): seam(p,c,tint(SKIN,.86,.845,.765),x,1.1,.26,20)
    for k in range(-3,4): c.slit(p,7.4*k,1.3,7.1,tint(GUN,.42))
    for s in (-1,1): a,b=sorted((s*12.0,s*15.5)); shaft(p,a,b,9.6,8.2,SHAFT)

def drive_wheel(p):
    """The flywheel that closes a row of drums: a steel rim, a dark well, its hub outwards along -y."""
    with p.at(turn=90):          # Stations run along -y from the drum's side.
        rim_,dark=tint(SILVER,.70,.71,.71),tint(GUN,.62)
        barrel(p,rim_,[(3.0,11.2,5.9),(2.6,12.4,6.5),(.6,12.4,6.5),(.2,11.9,6.2)],18,caps=False)
        barrel(p,dark,[(.6,11.9,6.2),(.5,11.8,6.1)],18)
        barrel(p,tint(GUN,1.0,.99,.93),[(4.2,9.4,5.2),(2.6,9.4,5.2)],12,upto=1)
        barrel(p,rim_,[(.7,8.4,4.5),(-.6,8.0,4.3),(-1.0,7.4,3.9)],16); barrel(p,dark,[(-.9,5.2,3.1),(-2.4,4.8,2.8)],12,upto=1); barrel(p,rim_,[(-2.3,3.0,1.9),(-3.2,2.6,1.6)],10,upto=1)
        if not p.level:
            for k in range(1,8):     # Spokes over the well.
                a=math.pi*k/8; y,z=-math.cos(a),math.sin(a); p.strip(GUN,(.35,y*7.9,z*4.2),(.35,y*11.8,z*6.1),(-1,0,0),1.0,.35)

def lamp_slot(p,cask,half,wide):
    """A lamp in a round-ended channel along a cask's crown, following its curve."""
    n=(11,7,5)[min(p.level,2)]; up=(0,.35,.8)[min(p.level,2)]; st=[half*math.sin(math.pi/2*(-1+2*k/(n-1))) for k in range(n)]     # A coarser shell's faces reach higher.
    def end(k): return max(0,abs(st[k])-half+wide)/wide                                                                       # How far a station lies into the round end.
    def rail(k,t,out): s=st[k]; f=max(.12,1-end(k)**2)**.5; return cask.point(s+math.copysign(max(0,abs(t)-wide)*(end(k)>0),s),t*f,out+up*(out>0))
    def strips(look,rows,disc=None):
        v=[rail(k,*r) for r in rows for k in range(n)]; f=[[i*n+k,i*n+k+1,i*n+n+k+1,i*n+n+k] for i in range(len(rows)-1) for k in range(n-1)]
        t=disc and [(.5+.5*r*max(.12,1-end(k)**2)**.5,.5+.42*math.copysign(end(k),st[k])) for r in disc for k in range(n)]; p.add(look,v,f,t and [[t[k] for k in q] for q in f],smooth=bool(disc))
    if p.level<2: strips(tint(GUN,.42),[(-wide-.8,-.05),(-wide-.65,.5),(-wide-.14,.5)]); strips(tint(GUN,.42),[(wide+.14,.5),(wide+.65,.5),(wide+.8,-.05)])
    if p.level<2: strips(LAMP,[(-wide-.14,.5),(-wide,.36),(0,.48),(wide,.36),(wide+.14,.5)],(-1,-.84,0,.84,1))
    else: strips(LAMP,[(-wide,.36),(0,.4),(wide,.36)],(-.84,0,.84))

def generator_slit(p,c=None,reach=10.9,lies=19.4,bands=13.2):
    """A generator drum across the roof, a lamp channel along its bowed crown, a satin band round its middle, blunt heads. Its shafts reach half way to the next."""
    p.box(FLOOR,-lies,lies,-9.6,9.6,0,.25,omit='blrfk',keep=True)
    c=c or DRUM; k=c.end/18.5; shell=finish(LUNAR+'habitat-pier#deck',12,(.66,.65,.59)); xs=[(0,4.7,8,10.5,12.5,14,15.4,16.6,17.6,18.2,18.5),(0,6,11,15,17.6,18.5),(0,10,16,18.5)][min(p.level,2)]
    xs=[x*k for x in xs]; c.skin(p,shell,[-c.way(x) for x in xs[:0:-1]]+[c.way(x) for x in xs],16,lit(.72,1.24)); heads_of(p,c,tint(GUN,.6))
    c.skin(p,tint(SILVER,.78,.79,.79),[v*k for v in ([-4.8,-4.6,0,4.6,4.8] if p.level<2 else [-4.8,4.8])],16,lit(.72,1.0),[-.03,.22,.22,.22,-.03] if p.level<2 else .4)
    for x in (-1,1): seam(p,c,tint(GUN,.85,.83,.77),c.way(x*bands),1.3,.3,16,1,True)
    lamp_slot(p,c,reach,.72)
    for s in (-1,1): a,b=sorted((s*7.0,s*9.6)); shaft(p,a,b,4.4,5.6,SHAFT)

SHORT=Cask([(0,7.6,7.6),(3.2,7.6,7.52),(6,7.5,7.15),(7.8,7.35,6.65),(9.0,7.1,6.1),(10.3,6.6,5.3),(11.4,5.7,4.3),(12.1,4.7,3.35),(12.5,3.7,2.6)])
def generator_slit_short(p):
    """The same drum, as short as a hall one hex deep asks."""
    generator_slit(p,SHORT,7.0,12.8,9.4)

def valley_spine(p):
    """44 units of the valley between two rows of drums: a pale curb on either side, two silver lines in clamps, the feeds that cross to the drums."""
    p.box(FLOOR,-22,22,-5.4,5.4,0,.3,omit='b')
    for s in (-1,1): a,b=sorted((s*4.4,s*5.6)); p.box(tint(PLATE,.86,.85,.75),-22,22,a,b,0,3.4,.4 if not p.level else 0,omit='blr',keep=True)
    for y in (-1.5,1.5): p.tube(tint(SILVER,.80,.81,.81),[(-22,y,3.2),(22,y,3.2)],1.0,10 if not p.level else 6,caps=False,keep=True)
    for x in (-16.5,-5.5,5.5,16.5): p.box(GUN,x-.7,x+.7,-3.4,3.4,.2,4.6,.25 if not p.level else 0,omit='b',upto=1)
    for x,s in ((-11,1),(11,-1)): p.tube(tint(YELLOW,.80,.66,.34),bent([(x,0,3.2),(x,s*3.0,5.0),(x,s*7.2,5.0),(x,s*7.2,.4)],1.2,2),.5,8,caps=False,upto=0)

ROOF=finish(LUNAR+'habitat-roof#deck',48,WARM)     # The building's own roof plates: a unit stands on them.
def slab(p,outline,z=RISE):
    """A part of the roof at its border's height, over the deck the machines are sunk in."""
    p.prism(ROOF,outline,0,z-.05,.1,keep=True)       # A hair under the border it reaches below.
def rect(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

def edge_spike(p):
    """A short exhaust cone out over the roof's edge along +y: its hull-coloured saddle on the rim, 4 units in from the wall."""
    with p.at(z=-.6):       # The board stands it on the rim's top.
        p.prism(tint(PALE,.86,.85,.74),cut(-7.8,7.8,-3.7,1.7,.9),.3,1.35,.35,upto=0)      # Its foot, as long as a tray of the rim.
        p.prism(BLOCK,cut(-4.4,4.4,-5.2,3.6,1.1),-3.4,2.3,.55,keep=True); p.box(tint(GUN,.6),-2.6,2.6,-3.4,-.4,2.3,2.5,omit='b',upto=0)
        with p.at(0,3.4,-1.2,tilt=-90):
            p.lathe(tint(GUN,.95),[(3.7,0),(3.7,1.2),(3.3,1.6)],16,upto=0)
            p.lathe(tint(GUN,.62,.62,.58),[(3.1,.6),(3.1,3.2),(2.75,5.2),(2.15,7.3),(1.75,8.4),(1.2,8.9),(.5,9.1)] if not p.level else [(3.1,.0),(2.7,5.2),(1.2,8.9)],16 if not p.level else 8,keep=True)

def bench(p,x0,x1,y0,y1): slab(p,rect(x0,x1,y0,y1))

def machine_block(p):
    """A plant block in a dark well: two olive halves, a duct over their seam, a yellow lamp let in flush, an intake."""
    bench(p,-20.5,17.2,-15.6,17.4)
    with p.at(z=RISE):
        kerbed(p,16.6,15.4,3.0,floor=BLACK); tray=tint(STAND,.78*.7/.70,.80*.7/.70,.64)
        for y0,y1,high in ((-13.6,-.45,3.0),(.45,13.8,3.5)): p.prism(tint(STAND,*BLOCK[2]),cut(-14.2,14.2,y0,y1,1.9),0,high,1.0,keep=True)
        p.prism(tint(STAND,.78,.80,.64),cut(-12.0,4.2,-12.4,-2.4,1.2),2.9,3.2,.25,upto=1); p.prism(tint(STAND,.78,.80,.64),cut(-12.6,4.2,2.4,12.4,1.2),3.4,3.65,.2,upto=1)
        p.prism(tint(BLOCK,.64,.67,.52),cut(6.2,11.8,-14.6,9.0,.9),1.5,4.5,.7)       # The duct.
        for y in (-11.5,-4.0,3.5): p.box(GUN,5.9,12.1,y-.5,y+.5,1.5,4.7,.15,upto=1)
        p.kerb(GUN,rect(-11.6,-6.0,5.4,11.0),3.6,3.9,.55,.1,.2,upto=1); p.quad(AMBER,[(*q,3.74) for q in rect(-11.1,-6.5,5.9,10.5)])
        louvre(p,[(-9.6,-10.8,3.24),(1.2,-10.8,3.24),(1.2,-4.2,3.24),(-9.6,-4.2,3.24)],7,tint(SLATS,.42,.43,.36))
        if p.level<2: p.kerb(GUN,cut(-10.2,1.8,-11.4,-3.6,.6),3.1,3.6,.6,.12)

def transfer_block(p):
    """The low plant across the hall's other half: two flat olive bodies side to side, a pale duct out over the crew block's edge, a small valve bay."""
    bench(p,-18.4,18.4,-14.0,15.6)
    with p.at(z=RISE):
        for y0,y1,high,look in ((3.2,14.2,2.6,BLOCK),(-11.4,2.2,1.9,tint(BLOCK,.78,.78,.64))): p.prism(look,cut(-10.8,16.6,y0,y1,1.5),0,high,.7,keep=True)
        p.prism(tint(BLOCK,.66,.68,.54),cut(-8.4,14.4,5.2,12.2,.9),2.5,2.8,.2,upto=1); p.box(tint(GUN,.7),-9.6,15.4,2.2,3.2,0,1.2,omit='b',upto=1)
        p.prism(tint(PLATE,.86,.85,.76),cut(4.6,10.4,-17.0,1.4,.8),.6,3.0,.6)                                         # The duct south.
        for y in (-13.0,-6.0): p.box(GUN,4.3,10.7,y-.45,y+.45,.6,3.2,.12,upto=1)
        p.prism(FLOOR,rect(-17.6,-11.8,-11.4,13.4),0,.2,walls=False); p.kerb(PALE,rect(-17.6,-11.8,-11.4,13.4),0,.7,.8,.2,.4)
        p.box(tint(PLATE,.60,.30,.24),-16.4,-13.0,-9.6,-4.6,.2,1.0,.2,upto=2)
        for y in (0.0,4.0,8.0): p.tube(SILVER,bent([(-10.6,y,1.3),(-14.6,y,1.3),(-14.6,y,.2)],.9,2),.55,8,caps=False,upto=1)

def plate_deck(p):
    """A crew block's roof: pale plates between red-brown strips, a dark hatch, blue windows on its north side, red ticks along its east; the roof before it is a stand."""
    bench(p,-13.2,13.2,-24.0,16.0)
    x,y=12.9,13.6; o=cut(-x,x,-y,y,5.0); plate=tint(PLATE,1.0,.985,.87)
    with p.at(z=RISE):
        p.prism(RUST,o,-.1,.14,.05,upto=1); p.kerb(PALE,o,0,.5,1.0,.2,.3,upto=1)
        if p.level>1: p.prism(tint(plate,.92,.88,.76),o,0,.5); return
        def lay(q): p.prism(plate,q,.1,.42,.2)
        a,b=-6.2,4.4; m=-5.6
        lay([(-11.7,m+.6),(a-.55,m+.6),(a-.55,12.4),(-7.4,12.4),(-11.7,8.1)]); lay([(-7.4,-12.4),(a-.55,-12.4),(a-.55,m-.6),(-11.7,m-.6),(-11.7,-8.1)])
        lay(cut(a+.55,b-.2,-12.4,m-.6,.3)); lay([(b+.2,-12.4),(7.4,-12.4),(11.7,-8.1),(11.7,m-.6),(b+.2,m-.6)])
        lay(cut(a+.55,b-.2,m+.6,8.0,.3)); lay([(b+.2,m+.6),(11.7,m+.6),(11.7,8.0),(b+.2,8.0)])
        p.kerb(tint(GUN,.9),cut(-3.9,2.1,-1.4,5.6,.5),.3,1.2,.8,.2,.6); p.prism(BLACK,cut(-3.3,1.5,-.8,5.0,.2),.3,.55,walls=False)
        for k in range(3): p.box(tint(GUN,1.2),-3.3,1.5,.2+k*1.6,.55+k*1.6,.55,.75,omit='blr',upto=0)
        for x0 in (-4.6,3.0): p.box(GUN,x0-.4,x0+5.0,8.6,12.7,0,.8,.2,upto=2); p.quad(BLUE,[(x0,9.0,.83),(x0+4.6,9.0,.83),(x0+4.6,12.3,.83),(x0,12.3,.83)])
        for k in range(6): p.box(tint(PLATE,.62,.22,.15),12.7,14.1,-7.4+k*2.6,-6.0+k*2.6,0,.7,.12,upto=1)

def intake_deck(p):
    """An air plant: a pale housing across red-brown and olive trays, dark intakes, a pair of ducts along its east side; the roof before it is a stand."""
    bench(p,-13.2,13.2,-16.0,22.6)
    with p.at(z=RISE):
        x,y=12.9,13.6; p.prism(FLOOR,cut(-x+.8,x-.8,-y+.8,3.4,2.2),-.1,.1,walls=False); p.kerb(PALE,cut(-x,x,-y,4.2,2.6),0,.8,1.2,.25,.5,upto=1)
        for y0,y1,look in ((-.6,2.4,BLOCK),(-4.2,-1.4,RUST)): p.box(look,-11.2,5.0,y0,y1,.1,1.0,.3,upto=2)
        p.box(tint(GUN,.78),-11.2,5.0,-11.8,-5.0,.1,1.5,.4 if p.level<2 else 0); louvre(p,[(-10.4,-11.2,1.53),(-5.6,-11.2,1.53),(-5.6,-5.6,1.53),(-10.4,-5.6,1.53)],4,tint(SLATS,.34,.34,.30))
        p.prism(PALE,cut(-4.6,4.2,-11.0,-2.6,1.1),.1,2.9,.6,keep=True); p.box(tint(GUN,.62),-3.2,2.8,-9.8,-7.4,2.8,3.1,.12,upto=1)
        for k in range(4): p.box(BLACK,-2.8+k*1.5,-1.9+k*1.5,-9.4,-7.8,3.1,3.14,omit='b',upto=0)
        for x0 in (6.2,9.0): p.box(tint(GUN,.80,.72,.62),x0,x0+2.2,-12.0,2.6,.1,2.4,.5); p.box(tint(RUST,.42,.30,.23),x0+.6,x0+1.6,-11.2,1.8,2.4,2.5,omit='b',upto=0)
        for y0 in (-9.5,-3.5): p.box(GUN,5.8,11.6,y0,y0+1.0,.1,2.75,.15,upto=1)

GRATE=finish(COMMON+'grille#deck',8,(.21,.205,.19))
def catwalk(p):
    """A walkway built into the gap between two drums, from the roof's border to their shaft: a grating flush in a steel frame that fills the gap between the collars, level with the border, on cross beams over the dark bed."""
    x,z=14.4,RISE+.2; frame=tint(GUN,.95,.94,.86)
    p.prism(GRATE,rect(-x+.7,x-.7,-2.35,2.35),z-.45,z-.2,keep=True)
    for s in (-1,1): a,b=sorted((s*2.3,s*3.1)); p.box(frame,-x,x,a,b,z-2.4,z,.12,omit='blr',keep=True)          # The side beams, against the collars.
    for a in (-x,x-.8): p.box(frame,a,a+.8,-2.4,2.4,z-1.4,z,.1,omit='b',upto=1)
    for a in (-7.4,0,7.4): p.box(frame,a-.3,a+.3,-2.4,2.4,z-1.6,z-.12,0,omit='bfk',upto=0)
    for s in (-1,1):
        for a in (-10.8,-3.6,3.6,10.8): q=rect(a-1.5,a+1.5,*sorted((s*2.42,s*2.98))); p.quad(tint(HAZARD,.8,.78,.7),[(*c,z+.02) for c in q],[(0,0),(1,0),(1,.2),(0,.2)],upto=0)

def twin_pipes(p):
    """Two pipes along y beside a generator bank, round caps at their ends, two vessels across them (tools' own prop, in this base's colours)."""
    steel,pipe=GUN,tint(PLATE,.80,.79,.70); z=2.6
    p.box(FLOOR,-4.6,4.6,-44,44,0,.3,.1,omit='b',keep=True)
    for x in (-2.9,2.9):
        p.tube(pipe,[(x,-42,z),(x,42,z)],.95,12,caps=False)
        for y in (-42,42): p.lathe(pipe,[(1.75,0),(1.75,z+.4),(1.35,z+1.1),(0,z+1.3)],12,x,y)
        for y in (-37,-25,-13,-6,8,18,29): flange(p,steel,x,y,z,1.3,wide=.7,upto=0)
    for y in (-31.0,0.0):
        roofs.vessel(p,PALE,(-5.8,y,z),(5.8,y,z),2.1,16,.5)
        for x in (-4.6,0,4.6): p.tube(steel,[(x-.2,y,z),(x+.2,y,z)],2.25,16,caps=False,upto=0)
    for y in (-19,13,33): p.box(steel,-4.4,4.4,y-.7,y+.7,.2,2.6,.2,upto=1)

def vehicle_gate(p):
    """The lock where a corridor meets a building: an armoured housing with cut shoulders, collars round it, one door as wide as its mouth that lifts in sections between striped posts. The board stretches its depth to the road's end."""
    def body(half,tall,c): return [(-half,0),(half,0),(half,tall-c),(half-c*.9,tall),(-half+c*.9,tall),(-half,tall-c)]
    door=tint(PAINT,.54,.57,.58); rows,first,tall=5,.35,2.12
    with p.at(turn=180):       # Drawn as a facade, looking along +y once turned.
        armour(p,PLATE,body(11.2,13.4,4.4),0,9.2)
        for y0,y1,look,more in ((-.1,1.2,GUN,1.0),(4.0,5.2,GUN,.7),(8.0,9.9,GUN,1.0)): armour(p,look,body(11.2+more,13.4+more,4.4+more*.4),-y0,y1,.25,upto=2)
        armour(p,BLACK,rect(-8.3,8.3,0,11.0),-9.9,9.93,0,walls=False)
        for k in range(rows):  # The door's sections with a dark joint between them, their stiffening panels, one row of panes.
            z=first+k*tall; armour(p,door,rect(-8.2,8.2,z,z+tall-.16),-9.93,10.2,.14,keep=p.level<2)
            for x in (-6.0,-2.0,2.0,6.0):
                if k==3: p.quad(WINDOW,[(x-1.45,-10.24,z+.5),(x+1.45,-10.24,z+.5),(x+1.45,-10.24,z+1.5),(x-1.45,-10.24,z+1.5)],upto=2)
                else: onto(p,tint(door,.47,.50,.51),rect(x-1.7,x+1.7,z+.42,z+1.54),10.2,10.34,.14,upto=0)
        p.box(GUN,-8.3,8.3,-10.45,-9.9,0,.3,.08,omit='kb')
        for x in (-8.9,8.9): p.box(HAZARD,x-.6,x+.6,-10.4,-9.85,0,11.0,.1,omit='kb')
        p.box(HAZARD,-9.5,9.5,-10.4,-9.85,11.0,12.1,.1,omit='k')
        p.box(GUN,-3.4,3.4,-10.2,-9.9,12.4,13.5,.12,omit='k'); p.box(AMBER,-2.8,2.8,-10.3,-10.15,12.65,13.25,.06,omit='k')
        for x in (-10.7,10.7): p.prism(YELLOW,[(x+.45*math.cos(math.tau*k/8),-10.4+.2*math.sin(math.tau*k/8)) for k in range(8)],0,3.0,.08,upto=1)      # Bumper posts: round once the board has stretched the depth.
        if p.level<2:
            for x in (-4.4,4.4): p.box(GUN,x-2.0,x+2.0,-7.2,-5.9,13.3,14.1,.15); p.box(tint(PLATE,.8,.78,.68),x-2.2,x+2.2,-3.4,-1.8,13.3,14.2,.2)

def airlock(p):
    """A crew lock against a facade: a dark mouth in a pale housing with cut shoulders, a lamp over its double door, a step before it. What only a hall's open side gets, never the bay a corridor's gate fills."""
    with p.at(turn=180):       # Drawn as a facade, looking along +y once turned.
        armour(p,PALE,[(-5.4,0),(5.4,0),(5.4,12.4),(3.4,14.4),(-3.4,14.4),(-5.4,12.4)],-.2,3.4,.5)
        armour(p,BLACK,[(-3.6,.8),(3.6,.8),(3.6,10.8),(2.6,11.8),(-2.6,11.8),(-3.6,10.8)],-3.4,3.43,0,walls=False)
        for x0,x1 in ((-3.35,-.1),(.1,3.35)):
            armour(p,tint(PLATE,.62,.62,.56),cut(x0,x1,1.0,10.7,.5),-3.43,3.65,.12,keep=True); p.quad(WINDOW,[(x0+.7,-3.68,6.9),(x1-.7,-3.68,6.9),(x1-.7,-3.68,8.4),(x0+.7,-3.68,8.4)],upto=1)
        p.box(AMBER,-1.7,1.7,-3.75,-3.4,12.6,13.3,.08,omit='k',upto=2); p.box(GUN,-4.6,4.6,-6.0,-3.2,0,.8,.2,omit='bk')

def blast_door(p):
    """A shelter's vehicle entrance: two ribbed leaves deep in an armoured portal that fills one bay between the buttresses, over the battered plinth; a lamp over them, a worn hazard sill."""
    with p.at(turn=180):       # Drawn as a facade, looking along +y once turned.
        look=tint(PLATE,.80,.79,.70)
        armour(p,tint(GUN,.40),rect(-7.4,7.4,0,12.4),-3.0,3.3,0,walls=False)
        for s in (-1,1):          # The jambs and their shoulders.
            armour(p,look,rect(*sorted((s*7.2,s*10.2)),0,10.2),-.2,6.0,.5,keep=True)
            armour(p,look,[(s*x,z) for x,z in ((7.2,10.4),(10.2,10.4),(10.2,12.4),(7.6,16.2),(5.4,16.2),(5.4,12.2))][::s],-.2,6.0,.5,keep=True)
        armour(p,look,rect(-5.2,5.2,12.0,16.2),-.2,6.0,.55,keep=True)
        for s in (-1,1):
            a,b=sorted((s*.12,s*7.1)); armour(p,tint(PLATE,.52,.52,.47),rect(a,b,.5,12.2),-3.2,3.9,.2,keep=True)
            for z in (1.6,4.0,6.4,8.8): a,b=sorted((s*.9,s*6.3)); onto(p,tint(PLATE,.60,.60,.54),cut(a,b,z,z+1.7,.4),3.9,4.35,.25,upto=0)
        p.box(tint(HAZARD,.8,.78,.68),-7.0,7.0,-6.9,-3.4,0,.7,.1,omit='kb'); p.box(GUN,-3.2,3.2,-6.6,-5.9,13.3,14.7,.15,omit='k',upto=1); p.box(AMBER,-2.6,2.6,-6.75,-6.55,13.7,14.3,.05,omit='k',upto=2)
        heads(p,[(s*x,z) for s in (-1,1) for x,z in ((8.7,2.0),(8.7,6.5),(8.7,11.0),(6.6,14.2))],6.02,.4)

def conduit(p):
    """Two lines down a roof's middle in clamps, 44 units a length."""
    for x in (-1.3,1.3): p.tube(tint(PLATE,.80,.79,.70),[(x,-22,2.6),(x,22,2.6)],.8,10,caps=False,keep=True)
    for y in (-18.5,-7.5,3.5,14.5): p.box(GUN,-2.6,2.6,y-.6,y+.6,0,3.3,.2,upto=1)
    for y0,y1 in ((-22,-21),(21,22)): p.box(GUN,-2.6,2.6,y0,y1,0,3.6,.1,upto=1)

# The large hall: strips of roof between dark channels, a beam with two long lights, a landing pad. x runs along the hall's long side, y across it.
CREAM=tint(STAND,1.0,.985,.87); CELLS=finish(COMMON+'painted-steel',8,(.075,.165,.40)); GLASS=tint(LAMP,.62,.80,.88)     # The same lamp glass, deeper by day where there is much of it.
HALF=11.5                # Half the way from channel to channel.
def fields(p,plates,z,look=CREAM,rise=.3):
    """Plates seated on a body, a dark joint's width between them."""
    for q in plates: p.prism(look,q if isinstance(q,list) else cut(*q,.7),z-.05,z+rise,.22,upto=1)

def strip_body(p,y0,y1,end=0.0):
    """A strip of roof on its dark bed, a cable in the channel on its east side."""
    p.prism(tint(GUN,.40),rect(-HALF,HALF,y0,y1),0,.12,walls=False)
    p.prism(tint(STAND,.72,.70,.60),cut(-9.9,9.9,y0+.15,y1-.15,1.2),0,2.0,.75,keep=True)

def bank(p,wide,deep,columns,rows):
    """A framed bank of blue modules, centred on the frame, thin lines between the cells."""
    p.box(tint(GUN,.62),-wide/2,wide/2,-deep/2,deep/2,-.55,.05,.1,omit='',keep=True); x,y=wide/2-.35,deep/2-.35; rng=random.Random(3)
    if p.level>1: p.quad(CELLS,[(*q,.07) for q in rect(-x,x,-y,y)]); return
    for c in range(columns):
        for r in range(rows):
            x0,x1,y0,y1=-x+2*x*c/columns+.12,-x+2*x*(c+1)/columns-.12,-y+2*y*r/rows+.12,-y+2*y*(r+1)/rows-.12
            p.quad(tint(CELLS,*(v*rng.uniform(.88,1.1) for v in CELLS[2])),[(*q,.07) for q in rect(x0,x1,y0,y1)])
            for k in (1,2): q=x0+(x1-x0)*k/3; p.quad(tint(CELLS,.05,.08,.21),[(*w,.08) for w in rect(q-.07,q+.07,y0,y1)],upto=0)
            q=(y0+y1)/2; p.quad(tint(CELLS,.05,.08,.21),[(*w,.08) for w in rect(x0,x1,q-.07,q+.07)],upto=0)
    for q in [rect(-x+2*x*c/columns-.12,-x+2*x*c/columns+.12,-y,y) for c in range(1,columns)]+[rect(-x,x,-.12,.12)]: p.quad(tint(SILVER,.50,.54,.62),[(*w,.09) for w in q],upto=1)

def solar_bay(p):
    """The outer half of a roof strip: a framed panel bank on a rack, set askew as the sun asks, before it a plain field with a hatch."""
    strip_body(p,-23,23)
    fields(p,[(-9.0,9.0,2.2,12.2),(-9.0,-.2,12.6,22.2),(.2,9.0,12.6,22.2),(-9.0,9.0,-22.2,-19.0)],2.0)
    p.box(tint(GUN,.8),-7.4,-2.6,15.8,20.4,2.25,2.6,.2,upto=1); louvre(p,[(-6.8,16.3,2.63),(-3.2,16.3,2.63),(-3.2,19.9,2.63),(-6.8,19.9,2.63)],4,tint(SLATS,.42,.43,.38))
    steel=tint(GREY,.50,.51,.50)
    with p.at(0,-8.2,2.0,turn=60):
        for x in (-7.4,0,7.4):                   # Three trestles on two sills.
            for y,top in ((-4.6,1.0),(4.6,3.9)): p.box(steel,x-.35,x+.35,y-.35,y+.35,0,top,.08,omit='tb',keep=y>0,upto=2)
            p.tube(steel,[(x,-4.4,.4),(x,4.4,3.4)],.2,5,caps=False,upto=0)
        for y in (-4.6,4.6): p.box(GUN,-9.6,9.6,y-.55,y+.55,0,.35,.1,upto=1)
        with p.at(0,0,2.75,tilt=17.5):
            bank(p,21.5,12.3,4,2)
            for y in (-3.4,3.4): p.box(steel,-10.2,10.2,y-.25,y+.25,-.7,-.22,omit='tlr',upto=1)
        p.box(tint(PLATE,.92,.9,.8),8.0,10.2,4.0,5.6,0,2.4,.15,upto=1)                                      # The bank's switch box, its cable to the channel.
    p.tube(BLACK,[(9.2,1.4,2.5),(HALF,.6,2.2),(HALF,-23,.8)],.42,6,caps=False,upto=1)

def light_bay(p):
    """The inner half of a roof strip: a lit window in a kerb, plain fields before it."""
    strip_body(p,-23,23)
    grey=tint(STAND,.80,.80,.73)
    p.prism(grey,cut(-9.0,9.0,1.4,22.2,.9),1.95,2.25,.22,upto=1)
    fields(p,[(-9.0,9.0,-9.2,1.0),(-9.0,1.4,-22.2,-9.6),(1.8,9.0,-22.2,-16.6),(1.8,9.0,-16.2,-9.6)],2.0)
    light(p,-4.3,4.3,3.6,20.2,2.2)
    p.tube(BLACK,[(HALF,23,.8),(HALF,-20,.8),(HALF,-26,1.2),(HALF,-31.5,2.2)],.42,6,caps=False,upto=1)

def light(p,x0,x1,y0,y1,z):
    """A lit window in the roof: a kerb, two lights by three, each brightest in its middle."""
    p.kerb(tint(GUN,.62),cut(x0-1.0,x1+1.0,y0-1.0,y1+1.0,1.0),z-.1,z+.75,1.0,.2,.5)
    n=(3,3,1)[min(p.level,2)]; m=(2,2,1)[min(p.level,2)]
    for i in range(m):
        for j in range(n):
            a,b=x0+(x1-x0)*i/m,x0+(x1-x0)*(i+1)/m; c,d=y0+(y1-y0)*j/n,y0+(y1-y0)*(j+1)/n; pane(p,[(a,c,z+.35),(b,c,z+.35),(b,d,z+.35),(a,d,z+.35)])
    for j in range(1,n): y=y0+(y1-y0)*j/n; p.strip(tint(GUN,.62),(x0,y,z+.35),(x1,y,z+.35),(0,0,1),.45,.25,upto=1)
    if m>1: p.strip(tint(GUN,.62),((x0+x1)/2,y0,z+.35),((x0+x1)/2,y1,z+.35),(0,0,1),.45,.25,upto=1)

def pane(p,corners,share=.60):
    """A flat glass out of the middle of the lamps' disc: its corners lie in the dark towards the frame."""
    p.quad(GLASS,corners,[(.5+s*share/2,.5+t*share/2) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))])

def vault_light(p):
    """Half of the hall's beam, square at both ends: pale plates, before them a long half-round light, eight equal bays of glass between ribs. What lies towards its sides looks narrower from above, no pane is smaller."""
    X=38.5; p.prism(tint(STAND,.72,.70,.60),cut(-X,X,-20,19.4,1.0),0,1.4,.7,keep=True)
    fields(p,[(X*(k-2)/2+.2,X*(k-1)/2-.2,-.1,18.6) for k in range(4)],1.4)
    y,w,h,z=-9.6,7.7,4.6,1.4; L=35.2; steel=tint(GUN,.60)
    p.kerb(CREAM,cut(-X+.5,X-.5,y-w-1.5,y+w+1.5,1.2),z-.1,z+.7,1.5,.3,.6,upto=1)
    n=(10,6,3)[min(p.level,2)]; bays=8 if p.level<2 else 1          # Its ends are upright, a steel cheek on each.
    def arch(x,grow=0.0): return [(x,y-(w+grow)*math.cos(math.pi*k/n),z+(h+grow)*math.sin(math.pi*k/n)) for k in range(n+1)]
    xs=[-L+2*L*k/bays for k in range(bays+1)]
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        q,r=arch(a),arch(b); v=q+r; f=[[k,n+1+k,n+2+k,k+1] for k in range(n)]; t=[]
        for k in range(n):       # Brightest along its crown, dark towards its foot; no two panes beside each other quite alike.
            u=[.5-.29*math.cos(math.pi*m/n) for m in (k,k,k+1,k+1)]; t.append([(.785+.015*(i%3),s) for s in u])
        p.add(GLASS,v,f,t,True)
    for s,x in ((-1,-L),(1,L)):          # The cheeks: a flat half round plate, a little larger than the glass.
        q=arch(x-.5,.55)+arch(x+.5,.55); m=n+1; p.add(steel,q,[[k,m+k,m+k+1,k+1] for k in range(n)],smooth=True,)
        p.add(steel,arch(x+s*.5,.55),[list(range(m))[::1 if s<0 else -1]],smooth=False)
    for k,x in enumerate(xs[1:-1]):
        main=k%2==1; wide=.75 if main else .3
        if main or not p.level:
            g=.42 if main else .22; q=[arch(x-wide),arch(x-wide+.15,g),arch(x+wide-.15,g),arch(x+wide)] if not p.level else [arch(x-wide,g),arch(x+wide,g)]; m=n+1
            p.add(steel,[c for r in q for c in r],[[i*m+j,i*m+m+j,i*m+m+j+1,i*m+j+1] for i in range(len(q)-1) for j in range(n)],smooth=True)
    for t in (.30,.70):                       # Two purlins along it.
        k=t*math.pi; c=(y-w*math.cos(k),z+h*math.sin(k)); p.strip(steel,(-L,*c),(L,*c),(0,-math.cos(k)*h,math.sin(k)*w),.4,.2,upto=0)

def beam_joint(p):
    """What joins the beam's two halves: a red-brown strip between them, a rib along its middle."""
    rust=tint(finish(LUNAR+'habitat-wall#deck',36),*RUST[2]); p.prism(tint(GUN,.62) if p.level<2 else rust,rect(-5.2,5.2,-20,19.4),0,.9,.2,keep=True)
    for x0,x1 in ((-4.7,-1.0),(1.0,4.7)): p.prism(rust,rect(x0,x1,-19.4,18.8),.85,1.25,.2,upto=1)
    p.box(tint(STAND,*GUN[2]),-.75,.75,-19.7,19.1,.8,1.6,.2,upto=1)

DEPTH=12.5               # How far the trench between the two halls lies under their roofs (kit.py's `trench`), a kerb on both its sides.
def trench_kerb(p):
    """Stands on the roof's edge. 44 units of one side of the trench between the halls: a raised kerb over its edge 1.5 units before its middle, the trench on -y; under it the wall's plates between dark posts."""
    with p.at(0,-1.5): kerb_and_wall(p)

def kerb_and_wall(p):
    look=tint(PLATE,.95,.935,.82); extrude(p,look,[(-.9,-1.2),(-.9,1.1),(-.3,1.9),(2.4,1.9),(3.2,1.1),(3.2,0)] if p.level<2 else [(-.9,-1.2),(-.9,1.9),(3.2,1.9),(3.2,0)],-22,22,ends='lr' if not p.level else '')
    if p.level<2: p.quad(tint(GUN,.42),[(-22,-.5,-1.2),(-22,-.9,-1.2),(22,-.9,-1.2),(22,-.5,-1.2)])
    for k in range(4):
        x=-22+11*k
        if not p.level: onto(p,tint(PLATE,.70,.69,.60),cut(x+.8,x+10.2,-DEPTH+1.0,-1.7,.9),.05,.55,.3); p.box(GUN,x-.5,x+.5,-1.2,3.4,.9,2.15,.12,omit='b'); 
        elif p.level<2: p.quad(tint(PLATE,.62,.61,.53),[(x+.8,-.12,-DEPTH+1),(x+10.2,-.12,-DEPTH+1),(x+10.2,-.12,-1.5),(x+.8,-.12,-1.5)])

def cable_trunk(p):
    """44 units of the trench's floor: the trunk that gathers the cables, two pipes, a frame across it every quarter. Its bed lies on the sunk roof."""
    w=10.2; p.prism(tint(GUN,.30),rect(-22,22,-w,w),0,.12,walls=False)
    p.box(tint(PLATE,.60,.59,.51),-22,22,1.6,7.2,.1,2.6,.5 if p.level<2 else 0,omit='blr',keep=True)
    for y in (-5.8,-2.6): p.tube(tint(PLATE,.66,.65,.57) if y<-5 else tint(SILVER,.62,.63,.63),[(-22,y,1.9),(22,y,1.9)],1.05,10 if not p.level else 6,caps=False,upto=1)
    for x in (-16.5,-5.5,5.5,16.5): p.box(tint(GUN,.72),x-.6,x+.6,-7.6,8.0,.1,3.1,.18,omit='b',upto=0)
    for x in (-11,11): p.box(tint(PLATE,.74,.73,.64),x-3.6,x+3.6,2.6,6.2,2.55,2.8,.12,upto=0)

def trench_end(p):
    """Where the trench between the halls comes out: a dark saddle over the roof's border, and down the wall a dark joint a storey deep in shade between two pale jambs, its pipes, down to the ground three levels under the roof. The wall looks along -y; the board stands it on the border's top, 4.5 units in from the wall."""
    with p.at(0,-4.5,-HIGH): saddle_and_joint(p)

def saddle_and_joint(p):
    drop=-3*18+3.7; dark=tint(GUN,.26,.26,.24)
    sec=[(-1.0,drop),(-1.0,-1.6),(-2.15,-1.6),(-2.15,1.2),(2.1,HIGH+.35),(RIM+.5,HIGH+.35),(RIM+.5,.6)]
    extrude(p,dark,sec,-9.6,9.6,ends='')
    for s in (-1,1):
        a,b=sorted((s*9.4,s*12.0)); extrude(p,PLATE if p.level else tint(PLATE,.95,.935,.82),[(-2.0,drop),(-2.0,-1.6),(-2.7,-1.6),(-2.7,1.4),(1.95,HIGH+.95),(RIM+.6,HIGH+.95),(RIM+.6,.6)],a,b,ends='lr' if p.level<2 else '')
    if p.level>1: return
    for x,r in ((-5.0,1.15),(-1.6,1.15),(4.4,1.7)):          # The pipes go on down the joint.
        path=[(x,RIM+.8,HIGH+1.6),(x,1.6,HIGH+1.6),(x,-3.4,1.4),(x,-3.4,drop)]; p.tube(tint(PLATE,.66,.65,.57) if x<4 else tint(SILVER,.60,.61,.61),bent(path,1.6,2) if not p.level else path,r,10 if not p.level else 6,caps=False)
    for z in (-6,-15,-24,-33,-42): p.box(tint(GUN,.8),-7.0,7.0,-3.9,-.9,z-.5,z+.5,.12,omit='k',upto=0)

def rim_housing(p):
    """A red-brown exhaust housing laid over the roof's edge along +y, dark fins at its mouth."""
    with p.at(z=-.6):       # The board stands it on the rim's top.
        p.prism(tint(PALE,.86,.85,.74),cut(-7.0,7.0,-3.7,2.4,.9),.3,1.3,.35,upto=1)
        p.prism(tint(RUST,.42,.27,.20),cut(-5.6,5.6,-5.6,5.4,1.0),.6,4.6,.8,keep=True); p.box(tint(GUN,.5),-4.3,4.3,4.2,8.0,-2.6,3.8,.4,omit='',keep=True)
        for x in (-3.2,-1.1,1.1,3.2): p.box(tint(GUN,.9),x-.35,x+.35,7.6,8.7,-2.4,3.6,0,upto=0,omit='bk')
        for y in (-3.6,-1.2,1.2): p.box(tint(GUN,.7),-4.0,4.0,y-.4,y+.4,4.55,4.95,.1,upto=1)

def landing_deck(p):
    """The hall's landing pad: dark worn plates in a pale kerb, hazard paint along two sides and in the corners, an amber lamp in each."""
    x,y,c=28.5,33.0,7.0; o=cut(-x,x,-y,y,c); floor=tint(finish(LUNAR+'regolith-concrete#deck',24),.40,.385,.35)
    p.prism(tint(GUN,.35),o,0,.14,walls=False); p.kerb(CREAM,o,0,1.1,2.0,.35,.8)
    i=inset(o,2.4); fx=[-26.1,-8.8,8.8,26.1]; fy=[-30.6,-10.2,10.2,30.6]; rng=random.Random(5)
    for a,(x0,x1) in enumerate(zip(fx,fx[1:])):
        for b,(y0,y1) in enumerate(zip(fy,fy[1:])):
            q=rect(x0+.15,x1-.15,y0+.15,y1-.15); k=6.8
            if a!=1 and b!=1: q={(0,0):[(x0+k,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0+k)],(2,0):[(x0,y0),(x1-k,y0),(x1,y0+k),(x1,y1),(x0,y1)],(2,2):[(x0,y0),(x1,y0),(x1,y1-k),(x1-k,y1),(x0,y1)],(0,2):[(x0,y0),(x1,y0),(x1,y1),(x0+k,y1),(x0,y1-k)]}[a,b]; q=inset(q,.15)
            shade=rng.uniform(.88,1.12); p.prism(tint(floor,*(v*shade for v in floor[2])),q,.1,.3,.1,upto=1)
    if p.level>1: p.prism(floor,i,.1,.3,walls=False)
    yellow=tint(HAZARD,.9,.88,.8); worn,faint=tint(finish(PAINT[0],14),.50,.49,.42),tint(finish(PAINT[0],14),.36,.35,.31)
    n=(48,24,12)[min(p.level,2)]; ring_=lambda r0,r1,look,q0,q1: p.add(look,[(r*math.cos(t),r*math.sin(t),.33) for r in (r0,r1) for t in [math.tau*(q0+(q1-q0)*k/max(2,round(n*(q1-q0)))) for k in range(max(2,round(n*(q1-q0)))+1)]],[[k,m+k,m+k+1,k+1] for m in [max(2,round(n*(q1-q0)))+1] for k in range(m-1)],smooth=False)
    for q0,q1,look in ((.02,.17,worn),(.175,.23,faint),(.27,.40,worn),(.42,.48,faint),(.52,.73,worn),(.77,.86,faint),(.865,.98,worn)): ring_(13.2,14.6,look,q0,q1)      # The touchdown ring, rubbed through where the gear comes down.
    for sx in (-1,1):
        for sy in (-1,1): a,b=sx*19.6,sy*23.2; p.quad(worn,[(*q,.33) for q in rect(*sorted((a,a-sx*6.4)),*sorted((b,b-sy*1.1)))],upto=1); p.quad(worn,[(*q,.33) for q in rect(*sorted((a,a-sx*1.1)),*sorted((b-sy*1.1,b-sy*6.4)))],upto=1)      # Corner marks round it.
    for s in (-1,1):
        for y0 in (-21.5,-7.0,7.5): a,b=sorted((s*23.4,s*25.6)); p.quad(yellow,[(a,y0,.33),(b,y0,.33),(b,y0+12,.33),(a,y0+12,.33)],[(0,0),(0,.383),(1.6,.383),(1.6,0)],upto=2)
    for sx in (-1,1):
        for sy in (-1,1):
            with p.at(sx*(x-c/2-1.0),sy*(y-c/2-1.0),turn=math.degrees(math.atan2(-sx,sy))):
                p.box(tint(PLATE,.62,.47,.12),-3.6,3.6,-1.1,1.1,.9,1.5,.2,upto=1); p.box(AMBER,-1.5,1.5,-.5,.5,1.5,1.8,.08,omit='b' if p.level<2 else 'blrfk',upto=2)

def service_field(p):
    """Beside the pad: a long dark tray with its braces in a pale kerb, a louvred hatch on a pale plate before it."""
    p.prism(tint(GUN,.55),cut(-9.6,9.6,-9.0,36.0,1.4),0,.12,walls=False); p.kerb(CREAM,cut(-10.4,10.4,-9.8,36.8,1.8),0,.8,1.3,.25,.6,upto=1)
    p.prism(tint(finish(LUNAR+'regolith-concrete#deck',24),.50,.50,.47),cut(-8.2,8.2,-7.6,34.6,1.2),.1,.35,.15,keep=True)
    for a,b in (((-7.4,-6.8),(7.4,13.2)),((7.4,-6.8),(-7.4,13.2)),((-7.4,13.8),(7.4,33.8)),((7.4,13.8),(-7.4,33.8)),((-8.2,13.5),(8.2,13.5))): p.strip(tint(GUN,.8),(*a,.35),(*b,.35),(0,0,1),.55,.22,upto=1)
    p.prism(CREAM,cut(-10.0,10.0,-33.0,-12.6,2.2),0,1.0,.45,keep=True)
    p.kerb(tint(GUN,.75),cut(-6.2,6.2,-28.6,-17.0,3.0),.9,1.7,1.0,.2,.6,upto=1); p.prism(BLACK,cut(-5.6,5.6,-28.0,-17.6,2.7),.95,1.05,walls=False)
    louvre(p,[(-4.4,-27.4,1.1),(4.4,-27.4,1.1),(4.4,-18.2,1.1),(-4.4,-18.2,1.1)],7,tint(SLATS,.40,.41,.37))

def vent_run(p):
    """A long pale duct on the roof, slats let into its top, a dark joint every quarter."""
    p.prism(tint(PLATE,1.0,.985,.90),cut(-2.9,2.9,-33,33,1.0),0,1.5,.55,keep=True)
    for y in (-24.75,-8.25,8.25,24.75): louvre(p,[(-1.5,y-6.4,1.53),(1.5,y-6.4,1.53),(1.5,y+6.4,1.53),(-1.5,y+6.4,1.53)],12,tint(SLATS,.52,.52,.47))
    for y in (-16.5,0,16.5): p.box(GUN,-3.2,3.2,y-.55,y+.55,0,1.75,.15,upto=1)

def channel_bridge(p):
    """A cover plate over a channel, where a unit stands between two strips."""
    p.prism(tint(STAND,.90,.885,.78),cut(-3.6,3.6,-6.4,6.4,.6),1.7,2.4,.2,keep=True)
    for y in (-4.4,4.4): p.box(tint(GUN,.8),-3.2,3.2,y-.3,y+.3,2.35,2.48,omit='b',upto=0)

GABLE=[(-21.6,-22),(6.5,-22),(6.5,12),(-7.6,12),(-24.6,-18.4)]      # The end of a hall whose wall runs aslant to its rows.
def gable_plant(p):
    """The plant at such an end: an olive body as slanted as the wall, a second on it, a yellow lamp let in flush, an intake, a duct along the side of the drums. A unit stands on it."""
    slab(p,GABLE); body=tint(STAND,*BLOCK[2])
    with p.at(z=RISE):
        p.prism(FLOOR,inset(GABLE,1.2),0,.2,walls=False); p.kerb(PALE,inset(GABLE,.6),0,1.0,1.3,.3,.8,upto=1)
        p.prism(body,[(-22.2,-19.6),(1.0,-19.6),(2.4,-18.2),(2.4,-6.6),(-15.2,-6.6)],0,2.7,.9,keep=True); p.prism(tint(STAND,.74,.76,.61),[(-13.9,-5.4),(2.4,-5.4),(2.4,8.6),(1.2,9.8),(-5.4,9.8)],0,3.1,.9,keep=True)
        p.prism(tint(STAND,.78,.80,.64),[(-9.2,-3.4),(.6,-3.4),(.6,7.6),(-3.2,7.6)],3.0,3.3,.25,upto=1)
        p.prism(tint(BLOCK,.64,.67,.52),cut(2.9,5.6,-20.0,10.0,.8),.2,3.7,.6); 
        for y in (-15.5,-6.0,3.5): p.box(GUN,2.7,5.8,y-.5,y+.5,.2,3.9,.15,upto=1)
        p.kerb(GUN,rect(-17.0,-11.4,-17.6,-12.0),2.6,3.0,.55,.1,.2,upto=1); p.quad(AMBER,[(*q,2.85) for q in rect(-16.5,-11.9,-17.1,-12.5)])
        if p.level<2: p.kerb(GUN,cut(-8.4,.4,-17.6,-9.4,.6),2.6,3.1,.6,.12)
        louvre(p,[(-7.8,-17.0,2.8),(-.2,-17.0,2.8),(-.2,-10.0,2.8),(-7.8,-10.0,2.8)],6,tint(SLATS,.42,.43,.36))

def gable_yard(p):
    """The other end: flat plates between red-brown strips, a long dark tray and a lid towards the drums, all low enough to walk on."""
    slab(p,GABLE); plate=tint(STAND,1.0,.985,.87)
    with p.at(z=RISE):
        o=inset(GABLE,1.2); p.prism(RUST,o,-.1,.12,.05,upto=1); p.kerb(PALE,inset(GABLE,.5),0,.7,1.0,.2,.5,upto=1)
        if p.level>1: p.prism(tint(plate,.86,.80,.68),o,0,.4); return
        for q in ([(-22.6,-19.6),(-12.6,-19.6),(-12.6,-13.2),(-18.9,-13.2)],[(-18.2,-12.0),(-12.6,-12.0),(-12.6,-2.5)],[(-11.8,-19.6),(-.2,-19.6),(-.2,-3.0),(-11.8,-3.0)],[(-11.8,-1.8),(-1.4,-1.8),(-1.4,9.8),(-5.1,9.8)]): p.prism(plate,q,.05,.4,.2)
        p.kerb(tint(GUN,.9),cut(.8,4.9,-19.4,-2.4,.6),.1,1.0,.8,.2,.6); p.prism(BLACK,cut(1.4,4.3,-18.8,-3.0,.4),.1,.35,walls=False)
        for k in range(6): p.box(tint(RUST,.62,.42,.31),1.5,4.2,-18.0+k*2.6,-17.2+k*2.6,.35,.6,omit='blr',upto=0)
        p.kerb(tint(PLATE,.80,.78,.68),cut(-.4,4.9,-.6,9.4,.8),.1,1.3,1.1,.25,.7); louvre(p,[(.6,.4,.7),(3.9,.4,.7),(3.9,8.4,.7),(.6,8.4,.7)],6,tint(SLATS,.40,.41,.36))

def plant_slim(p):
    """A slim olive plant body on a hall's roof, a yellow lamp let into it."""
    with p.at(z=RISE):
        p.prism(FLOOR,cut(-5.0,5.0,-12.4,12.4,1.2),0,.15,walls=False,upto=1); p.prism(BLOCK,cut(-4.4,4.4,-11.8,11.8,1.6),0,3.3,.9,keep=True); p.prism(tint(PLATE,.78,.80,.64),cut(-2.9,2.9,-10.0,1.0,.9),3.2,3.5,.2,upto=1)
        p.kerb(GUN,rect(-2.7,2.7,3.6,9.0),3.2,3.6,.55,.1,.2,upto=1); p.quad(AMBER,[(*q,3.45) for q in rect(-2.2,2.2,4.1,8.5)])
        for y in (-8.4,-5.6,-2.8): p.box(tint(GUN,.6),-1.9,1.9,y-.35,y+.35,3.45,3.7,omit='b',upto=0)

# The radar station's and the observatory hall's pieces: they stand on a closed deck, flush with its border.
KHAKI=tint(PLATE,.62,.615,.44); TRAY=(SLATS[0]+'#deck',*tint(SLATS,.60,.575,.50)[1:]); LINES=tint(GUN,.62,.62,.58)
def radar_table(p):
    """The radar's turntable, let into the roof: a pale ring round a worn disc, a dark joint, spokes, its hub's lid. A unit stands on it."""
    n=48; ground=tint(STAND,.74,.725,.645)
    p.lathe(tint(GUN,.45),[(23.2,0),(23.2,.35),(22.6,.5)],n,caps='',upto=0); p.lathe(CREAM,[(22.6,.0),(22.4,.95),(19.9,.95),(19.6,.5)] if not p.level else [(22.6,.0),(22.4,.95),(19.6,.9)],n,caps='',keep=True)
    p.lathe(tint(GUN,.40),[(19.6,.5),(18.3,.5)],n,caps='',upto=1); p.lathe(ground,[(18.3,.5),(18.1,.85),(0,.85)] if not p.level else [(18.3 if p.level<2 else 19.6,.6),(0,.6)],n,caps='',keep=True)
    for r in (13.4,7.2): p.lathe(LINES,[(r+.16,.87),(r-.16,.87)],n,caps='',upto=0)
    for k in range(12): c,s=math.cos(k*math.tau/12),math.sin(k*math.tau/12); p.strip(LINES,(c*(7.3 if k%2 else 4.2),s*(7.3 if k%2 else 4.2),.87),(c*18.1,s*18.1,.87),(0,0,1),.3 if k%2 else .55,.02,upto=0)
    p.lathe(tint(GUN,.8),[(4.2,.85),(4.0,1.15),(0,1.15)] if not p.level else [(4.1,.9),(0,.9)],16,caps='',upto=1)
    for k in range(4):       # Hazard paint where the carriage's rollers pass, a bolt circle on the ring.
        a=(k+.5)*math.tau/4; q=[(r*math.cos(t),r*math.sin(t),.88) for r,t in ((16.0,a-.21),(17.8,a-.21),(17.8,a+.21),(16.0,a+.21))]; p.quad(tint(HAZARD,.8,.78,.68),q,[(0,0),(0,.3),(1.3,.3),(1.3,0)],upto=0)
    p.bolts(GUN,[(21.2*math.cos(k*math.tau/24),21.2*math.sin(k*math.tau/24),.95) for k in range(24)],.3,.16)

def girder(p,look,a,b,side,wide,upto=0):
    """A flat lattice strut from a to b, `side` the way its two chords lie apart; one plain tube further off."""
    a,b,side=(np.asarray(v,float) for v in (a,b,side))
    if p.level>upto: p.tube(look,[tuple(a),tuple(b)],wide*.32,4,caps=False,upto=1); return
    side=side/np.linalg.norm(side); out=np.cross(b-a,side); n=9
    for s in (-1,1): p.tube(look,[tuple(a+side*s*wide/2),tuple(b+side*s*wide*.32)],.17,5,caps=False)
    for k in range(n):
        s=1 if k%2 else -1; u=lambda t:a+(b-a)*t; w=lambda t:wide/2+(wide*.32-wide/2)*t
        p.strip(look,tuple(u(k/n)+side*s*w(k/n)),tuple(u((k+1)/n)-side*s*w((k+1)/n)),tuple(out),.24,.12)

R_DISH,FOCUS=22.0,17.6
def radar_dish(p):
    """A round reflector on its carriage: a drum that turns, a fork, the dish leaning back out of a unit's way with its face to +y and 60 degrees up, its feed in the middle of four like girders, two weights behind."""
    steel=tint(GREY,.50,.52,.53); arm=tint(PLATE,.93,.92,.82)
    p.lathe(tint(GUN,.7),[(9.4,.4),(9.4,1.6),(8.8,1.9)],28,caps='',upto=0); p.lathe(arm,[(8.8,1.9),(8.6,3.3),(8.1,3.7),(0,3.7)] if not p.level else [(8.9,0),(8.4,3.6),(0,3.7)],28,caps='',keep=True)
    for k in range(10): a=k*math.tau/10; p.strip(tint(GUN,.8),(8.85*math.cos(a),8.85*math.sin(a),1.9),(8.65*math.cos(a),8.65*math.sin(a),3.3),(math.cos(a),math.sin(a),0),.5,.2,upto=0)
    p.prism(tint(BLOCK,.72,.73,.60),cut(-4.8,4.8,-5.6,5.0,1.2),3.7,9.4,.7,upto=2); 
    if not p.level: louvre(p,[(2.9,5.03,4.6),(-2.9,5.03,4.6),(-2.9,5.03,8.2),(2.9,5.03,8.2)],6,tint(SLATS,.42,.43,.38))
    axis,z0=-6.2,14.6
    for s in (-1,1):          # The fork's arms, cheeks of plate that lean back to their bearings.
        with p.at(s*8.6,0,0,turn=90): armour(p,arm,[(-7.2,3.4),(5.6,3.4),(5.0,5.6),(-2.6,15.8),(-4.6,17.6),(-8.4,17.6),(-9.6,15.4)],1.25,1.25,.35)
        with p.at(s*8.6,0,0,turn=90): armour(p,tint(GUN,.6),[(-5.6,5.0),(1.6,5.0),(-3.8,11.2)],1.3,1.3,0,upto=0)
        with p.at(s*10.0,axis,z0,turn=-90*s,tilt=0):
            with p.at(tilt=90): p.lathe(tint(GUN,.85),[(2.9,-.6),(2.9,.9),(2.3,1.3),(0,1.3)],14,caps='',upto=0)
    p.tube(steel,[(-8,axis,z0),(8,axis,z0)],1.7,10,caps=False,upto=1)
    with p.at(0,axis,z0,tilt=-30):
        deep=R_DISH**2/(4*FOCUS); bowl=lambda r:3.0+deep*(r/R_DISH)**2; n=48; steps=(0,4.0,9.2,14.6,18.6,21.4) if not p.level else (0,11.0,R_DISH); ink=tint(KHAKI,.40,.42,.28)
        p.lathe(tint(KHAKI,.60,.61,.47),[(2.6,2.9),*((r,bowl(r)-.25) for r in (9.2,14.6)),(R_DISH,bowl(R_DISH)-.35)] if not p.level else [(5.0,3.0),(R_DISH,bowl(R_DISH)-.1)],n,caps='',keep=True)                                          # Its back.
        p.lathe(tint(KHAKI,.86,.86,.68),[(R_DISH,bowl(R_DISH)-.35),(R_DISH+.12,bowl(R_DISH)+.12),(21.4,bowl(21.4))],n,caps='',upto=0,smooth=False)                               # Its lip.
        p.lathe(KHAKI,[(r,bowl(r)) for r in steps[::-1]] if p.level<2 else [(R_DISH,bowl(R_DISH)),(9.2,bowl(9.2)),(0,3.0)],n,caps='',keep=True)
        p.lathe(steel,[(6.6,0),(7.5,1.7),(7.5,bowl(7.5)-.2)],16,caps='b',upto=2)
        for k in range(12):       # The back's ribs and, over them, the panels' joints.
            c,q=math.cos(k*math.tau/12),math.sin(k*math.tau/12); rs=(9.2,14.6,21.4)
            for u,v in zip(rs,rs[1:]): p.strip(steel,(u*c,u*q,bowl(u)-.3),(v*c,v*q,bowl(v)-.4),(c*.3,q*.3,-1),.7,1.0,upto=0)
            rs=(4.0,9.2,14.6,18.6,21.4)
            for u,v in zip(rs,rs[1:]): p.strip(ink,(u*c,u*q,bowl(u)+.02),(v*c,v*q,bowl(v)+.02),(0,0,1),.2,.05,upto=0)
        for r in (9.2,14.6): p.lathe(ink,[(r+.12,bowl(r)+.09),(r-.12,bowl(r)+.07)],n,caps='',upto=0)
        p.lathe(steel,[(1.1,3.0),(.7,8.0),(0,8.3)],10,caps='',upto=0)
        tip=3.0+FOCUS
        for k in range(4):        # Four girders, alike, to the feed in the axis.
            c,q=math.cos((k+.5)*math.tau/4),math.sin((k+.5)*math.tau/4); girder(p,steel,(20.6*c,20.6*q,bowl(20.6)),(1.6*c,1.6*q,tip-.2),(-q,c,0),1.9)
        p.lathe(tint(PALE,1.0,.97,.84),[(1.1,tip-3.6),(2.5,tip-1.9),(2.5,tip+.2),(1.7,tip+1.1),(0,tip+1.1)] if not p.level else [(1.1,tip-3.4),(2.6,tip-.8),(0,tip+1.1)],14,caps='b' if not p.level else '',keep=p.level<2)      # The feed's horn.
        for s in (-1,1): p.prism(tint(GUN,.72),cut(-2.6+s*4.6,2.6+s*4.6,-3.4,3.4,.7) if not p.level else rect(-2.6+s*4.6,2.6+s*4.6,-3.4,3.4),-7.6,-2.4,.4,upto=2)       # Its weights.
        p.box(tint(GUN,.9),-6.4,6.4,-1.3,1.3,-2.6,.8,.2,upto=0)

def slat_deck(p):
    """A wing's end: three ribbed trays in pale frames, their outer corners cut, two blue windows on the north side, a slim vent in the middle. A unit stands on it."""
    x,y0,y1=12.4,-9.0,27.4; o=[(-x,y0),(x,y0),(x,y1-4.6),(x-4.6,y1),(-x+4.6,y1),(-x,y1-4.6)]; frame=tint(STAND,1.0,.985,.87)
    p.add(TRAY,[(*q,.42) for q in o],[list(range(len(o)))],[[(y/12,x*.30) for x,y in o]],smooth=False)       # Fine ribs along the trays.
    if p.level>1: return
    p.prism(frame,o,0,.42,top=False,upto=0); p.kerb(frame,o,0,.75,1.0,.2,.33)
    for a in (-4.1,4.1): p.box(frame,a-.5,a+.5,y0+.9,y1-.9,.4,.75,.12,omit='bfk')
    p.kerb(frame,rect(-1.6,1.6,13.0,22.6),.4,1.1,.7,.15,.4); p.quad(tint(GUN,.35),[(*q,.6) for q in rect(-1,1,13.6,22)],upto=1)
    for a in (-6.6,4.4): p.box(GUN,a-.4,a+3.4,23.6,28.0,.2,1.1,.2,upto=1); p.quad(BLUE,[(*q,1.13) for q in rect(a,a+3.0,24.0,27.6)])
    p.box(RUST,8.4,11.3,14.0,20.4,.4,.7,.1,upto=1); p.prism(RUST,rect(-x,x,y0-1.9,y0-.2),0,.3,.1,upto=1)

def hatch_row(p):
    """Two dark hatches and a grey light in a row along y, in pale kerbs."""
    look=tint(PLATE,.86,.85,.76)
    p.prism(tint(PLATE,.92,.90,.79),cut(-6.0,6.0,-17.6,17.6,.9) if not p.level else rect(-6,6,-17.6,17.6),0,.35,0 if p.level else .15,upto=1)
    for y in (11.6,-.2):
        q=cut(-4.9,4.9,y-4.9,y+4.9,.9) if not p.level else rect(-4.9,4.9,y-4.9,y+4.9); p.kerb(look,q,.2,1.35,1.3,.25,.8); p.quad(tint(GUN,.16),[(*c,.5) for c in rect(-3.8,3.8,y-3.8,y+3.8)])
        for k in range(3): p.box(tint(GUN,.5),-3.6,3.6,y-2.3+k*2.1,y-1.9+k*2.1,.6,.8,omit='blr',upto=0)
    p.kerb(tint(GUN,.85),cut(-4.9,4.9,-16.4,-8.4,1.4) if not p.level else rect(-4.9,4.9,-16.4,-8.4),.2,1.2,1.0,.25,.5); p.quad(GLASS,[(*c,.95) for c in rect(-4.1,4.1,-15.6,-9.2)],[(.5+a,.5+b) for a,b in ((-.3,-.3),(.3,-.3),(.3,.3),(-.3,.3))])

def pump_set(p):
    """A pump house: a pale block, its round-cornered motor under a grey lid, three lines out along -y and down through the roof, a flanged branch to its side."""
    p.prism(tint(PLATE,.80,.78,.68),cut(-6.4,6.4,-3.4,9.4,.9),0,.5,.2,upto=0)
    p.prism(PALE,cut(-5.4,5.4,-2.4,8.6,1.2),.3,4.6,0 if p.level else .7,keep=True); p.prism(tint(GREY,.60,.61,.63),cut(-3.6,3.6,-.6,6.2,1.7),4.5,6.2,.6,upto=2)
    if not p.level: louvre(p,[(-2.4,.6,6.23),(2.4,.6,6.23),(2.4,5.0,6.23),(-2.4,5.0,6.23)],5,tint(SLATS,.48,.49,.48))
    for x in (-3.4,0,3.4): p.tube(tint(PLATE,.72,.71,.62),bent([(x,-2.2,2.4),(x,-9.4-abs(x)*.5,2.4),(x,-9.4-abs(x)*.5,0)],1.3,2) if not p.level else [(x,-2.2,2.4),(x,-10.4,2.0)],.75,8,caps=False,upto=1); flange(p,GUN,x,-4.6,2.4,1.1,wide=.6)
    p.tube(tint(GUN,.9),[(-5.2,5.4,2.4),(-8.6,5.4,2.4)],1.1,10,upto=0)
    with p.at(turn=90): flange(p,GUN,5.4,7.2,2.4,1.7,wide=.7)

def hood_row(p):
    """Three pale air hoods side by side in dark slots, sloping down along -y, two blue windows behind them, all in a kerb."""
    x,y=12.2,10.6; o=cut(-x,x,-y,y,1.6); p.prism(tint(GUN,.30),o,0,.2,walls=False); p.kerb(tint(PLATE,.95,.935,.82),o,0,1.2,1.3,.3,1.0)
    for a in (-7.3,0,7.3):
        w=2.25; sec=[(-w,.2),(w,.2)]; v=[(a+s*w,yy,z) for yy,z in ((-8.8,.2),(-8.8,1.7),(-6.6,3.6),(5.2,4.4),(6.0,3.9),(6.0,.2)) for s in (-1,1)]
        p.add(PALE,v,[[2*k+1,2*k+3,2*k+2,2*k] for k in range(5)],smooth=False); p.add(tint(PALE,.8),v,[[10,8,6,4,2,0],[1,3,5,7,9,11]],smooth=False)
        p.quad(tint(GUN,.3),[(a-w+.4,-8.84,.4),(a+w-.4,-8.84,.4),(a+w-.4,-8.84,1.5),(a-w+.4,-8.84,1.5)],upto=0)
    for a in (-3.65,3.65): p.box(tint(GUN,.62),a-.5,a+.5,-8.6,8.4,.2,2.2,.15,upto=0,omit='b')
    p.box(tint(PLATE,.72,.71,.62),-10.8,10.8,7.0,9.2,.2,2.4,.3,upto=1,omit='b')
    for a in (-7.3,5.0): p.quad(BLUE,[(*q,2.43) for q in rect(a,a+2.4,7.2,9.0)],upto=1)

def sky_cabin(p):
    """A low house on the roof: pale plates, a turquoise skylight in the half towards -y, blue windows in pairs over both its ends. A unit stands beside the light."""
    x,y=12.4,20.0; o=cut(-x,x,-y,y,4.2); p.prism(tint(STAND,.72,.70,.60),o,0,3.0,1.0,keep=True); z=3.0
    p.kerb(tint(STAND,.90,.89,.79),inset(o,1.1),z-.1,z+.45,1.0,.2,.2,upto=0)
    fields(p,[[(-9.6,2.8),(-.15,2.8),(-.15,17.2),(-7.4,17.2),(-9.6,15.0)],[(.15,2.8),(9.6,2.8),(9.6,15.0),(7.4,17.2),(.15,17.2)],[(-7.4,-17.4),(7.4,-17.4),(8.9,-15.9),(-8.9,-15.9)]],z,rise=.3)
    light(p,-6.2,6.2,-14.0,.6,z+.1)
    for s in (-1,1): p.box(tint(PLATE,.80,.78,.68),*sorted((s*8.2,s*10.2)),-13.0,-1.0,z,z+.6,.2,upto=0)
    for s in (-1,1):
        for a in (-6.4,3.0): p.box(GUN,a-.4,a+3.8,*sorted((s*17.3,s*19.6)),z-1.0,z+.75,.2,upto=0); p.quad(BLUE,[(*q,z+.78) for q in rect(a,a+3.4,*sorted((s*17.6,s*19.3)))],upto=1)


ROOFS={'gable-plant':gable_plant,'gable-yard':gable_yard,'plant-slim':plant_slim,'radar-table':radar_table,'space-dish':radar_dish,'slat-deck':slat_deck,'hatch-row':hatch_row,'pump-set':pump_set,'hood-row':hood_row,'sky-cabin':sky_cabin,
 'cask-slit-short':generator_slit_short,'valley-spine':valley_spine,'trench-kerb':trench_kerb,'trench-end':trench_end,'catwalk':catwalk,'transfer-block':transfer_block,'conduit':conduit,'cask-slit':generator_slit,'cask-ring':generator_ring,'drive-wheel':drive_wheel,'rim-cone':edge_spike,'machine-block':machine_block,'plate-deck':plate_deck,'intake-deck':intake_deck,'rim-pipes':twin_pipes,
 'solar-bay':solar_bay,'light-bay':light_bay,'vault-light':vault_light,'beam-joint':beam_joint,'rim-housing':rim_housing,'landing-deck':landing_deck,'service-field':service_field,'vent-run':vent_run,'cable-trunk':cable_trunk,'channel-bridge':channel_bridge}
OBJECTS={**{'roofs/'+k:v for k,v in ROOFS.items()},'colony/vehicle-gate':vehicle_gate,'colony/airlock':airlock,'colony/blast-door':blast_door}
if __name__=='__main__':
    for name in sys.argv[1:] or OBJECTS:
        r=build('scenery/'+name,OBJECTS[name],None,DATA/'models/board'); print(f'{name:22s}',[a[0] for a in r],r[0][1].round(1),r[0][2].round(1))
