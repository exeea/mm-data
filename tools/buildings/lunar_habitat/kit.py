"""kit.py : the lunar base's hull as a bays kit: data/models/buildings/lunar_habitat/lunar_habitat{.json,-pieces.glb}.
A piece's x runs along its wall, its facade looks along -y with the wall line at y 0, z up from its storey's floor."""
import json,random
from parts import *
import rematerial
from glb_geometry import write_glb
import kit_json
W,LEVEL=24.0,18.0
OUT=DATA/'models/buildings/lunar_habitat'

TOPS=16.3   # Where a storey's armour ends: over it a dark joint, in the shade of what overhangs it.
BED=1.1     # How far the dark frame lies behind the wall line: the armour stands in it, the joints are deep.
FACE,PROUD=.3,.72       # How far the armour stands out, and what is bolted on it.

def shell(p,L):
    """What closes a storey behind its armour: the dark frame outside, a lining inside."""
    if p.level>1: return
    p.quad(BLACK,[(0,BED,0),(L,BED,0),(L,BED,LEVEL),(0,BED,LEVEL)])
    p.quad(tint(finish(LUNAR+'regolith-concrete',18),.55),[(L,2.2,0),(0,2.2,0),(0,2.2,LEVEL),(L,2.2,LEVEL)])

def rib(p,base=False,L=W,wide=1.4,out=1.6,foot=True):
    """Half a structural rib at each end of a bay, a gunmetal post before the armour, at the ground on a splayed foot: a bay is whole in itself, wherever a hex ends."""
    z=3.0 if base else 0
    for x0,x1,side,s in ((0,wide,'l',1),(L-wide,L,'r',-1)):
        if p.level>1: p.quad(GUN,[(x0,-out,z),(x1,-out,z),(x1,-out,LEVEL),(x0,-out,LEVEL)]); continue
        if p.level and wide<1: p.quad(GUN,[(x0,-out,z),(x1,-out,z),(x1,-out,LEVEL),(x0,-out,LEVEL)]); continue
        if p.level: p.box(GUN,x0,x1,-out,.2,z,LEVEL,0,omit='kbt'+side,keep=True); continue
        p.box(GUN,x0,x1,-out,BED,z,LEVEL,.4,omit='kbt'+side,keep=True)
        e=x0 if s>0 else x1; a,b=sorted((e,e+.55*s)); p.box(tint(GUN,.72),a,b,-out-.12,-out+.1,5.2 if base else 1.4,TOPS-1,0,omit='kbt'+side)
        if base and foot: a,b=sorted((e,e+(wide+.7)*s)); extrude(p,GUN,[(-out-1.9,0),(-out-1.9,1.5),(-out,6.2)],a,b,ends='r' if s>0 else 'l')

def skirt(p,L):
    """The ground storey's splayed foundation."""
    look=tint(GUN,.86,.84,.80); extrude(p,look,[(-2.4,0),(-2.4,1.0),(-.5,3.7),(BED,3.7)] if not p.level else [(-2.4,0),(-FACE,3.7)],0,L)

def plate(p,x0,x1,z0,z1,c=1.1,double=True,bolts=True):
    """An armour plate standing in the frame, its corners cut; with `double` a second one bolted on it."""
    if p.level: p.quad(HULL,[(x0,-FACE,z0),(x1,-FACE,z0),(x1,-FACE,z1),(x0,-FACE,z1)]); return
    onto(p,HULL,cut(x0,x1,z0,z1,c),-BED,FACE,.35)
    if double: onto(p,HULL,cut(x0+1.3,x1-1.3,z0+1.2,z1-1.2,c),FACE,PROUD)
    if bolts: d=2.6 if double else 1.3; heads(p,[(x,z) for x in (x0+d,x1-d) for z in (z0+d,z1-d)],(PROUD if double else FACE)+.01)

def hatch(p,x,z,wide=2.2,high=2.7):
    if not p.level: onto(p,GUN,cut(x-wide/2,x+wide/2,z-high/2,z+high/2,.35),PROUD,PROUD+.3,.2)

def window(p,x0,x1,z0,z1,bars=(1/3,2/3)):
    """A lit slit in an armoured frame, barred."""
    if p.level: p.quad(GUN,[(x0,-.2,z0),(x1,-.2,z0),(x1,-.2,z1),(x0,-.2,z1)],upto=1); p.quad(WINDOW,[(x0+.5,-.32,z0+.5),(x1-.5,-.32,z0+.5),(x1-.5,-.32,z1-.5),(x0+.5,-.32,z1-.5)]); return
    p.quad(WINDOW,[(x0+.4,.4,z0+.4),(x1-.4,.4,z0+.4),(x1-.4,.4,z1-.4),(x0+.4,.4,z1-.4)])
    with p.at(tilt=90): p.kerb(GUN,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],-BED,.55,.55,0,1.0)
    for k in bars: x=x0+(x1-x0)*k; p.box(GUN,x-.2,x+.2,-.1,.4,z0+.4,z1-.4,0,omit='kbt')

SLIT=tint(LAMP,.16,.17,.19); DARKGLASS=finish(COMMON+'painted-steel',14,(.075,.165,.17))     # The lamps' own glass, dark by day, and one behind which nobody works.
def slit(p,z0,z1,lit=True,L=W,edge=2.2,y=.05):
    """A heavy wall's window: one long low band of thick panes in a dark frame, cut by broad mullions, near the face so that the plate over it hides none of it from above."""
    n,gap=(4,.8) if not p.level else (2,1.2) if p.level<2 else (1,0); wide=(L-2*edge-gap*(n-1))/n; look=SLIT if lit else DARKGLASS
    if p.level: y=-FACE-.1*p.level; p.quad(GUN,[(edge-.5,y+.06,z0-.5),(L-edge+.5,y+.06,z0-.5),(L-edge+.5,y+.06,z1+.5),(edge-.5,y+.06,z1+.5)],upto=1)
    else:
        with p.at(tilt=90): p.kerb(GUN,cut(edge-.55,L-edge+.55,z0-.55,z1+.55,.5),-BED,.5,.55,0,.9)
    for k in range(n):
        x=edge+k*(wide+gap); q=[(x,y,z0),(x+wide,y,z0),(x+wide,y,z1),(x,y,z1)]
        p.add(look,q,[[0,1,2,3]],[[(.5+.40*u,.5+.13*v) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]] if lit else None,smooth=False)
        if k and not p.level: p.box(GUN,x-gap,x,-.42,BED,z0-.1,z1+.1,0,omit='kbt')

def vent(p,x0,x1,z0,z1):
    """A louvre in its frame."""
    if not p.level: onto(p,GUN,cut(x0,x1,z0,z1,.6),-BED,FACE,.25)
    louvre(p,[(x0+.8,-FACE-.03,z0+.8),(x1-.8,-FACE-.03,z0+.8),(x1-.8,-FACE-.03,z1-.8),(x0+.8,-FACE-.03,z1-.8)],6,tint(SLATS,.36,.36,.33))

def far(p,L,base,**ribs):
    """Far off a bay is one face with its ribs; its dark parts lie on it."""
    p.quad(HULL,[(0,-FACE,3.6 if base else 0),(L,-FACE,3.6 if base else 0),(L,-FACE,LEVEL),(0,-FACE,LEVEL)]); rib(p,base,L,**ribs)
    if base: skirt(p,L)

def studs(p,xs):
    """The short posts in the dark joint between two storeys."""
    if not p.level:
        for x in xs: p.box(GUN,x-1.1,x+1.1,.1,BED,TOPS,LEVEL,0,omit='kbt')

SLIT_AT=(11.4,14.4)
def brow(p,z,L=W,x=1.75):
    """The armour over a slit, prouder than the plates under it."""
    if p.level: p.quad(HULL,[(x,-FACE,z),(L-x,-FACE,z),(L-x,-FACE,TOPS),(x,-FACE,TOPS)]); return
    onto(p,HULL,cut(x,L-x,z,TOPS,.45),-BED,PROUD,.3)

def armoured(p,kind,base=False,L=W):
    """A heavy building's bay: two double plates side to side between buttresses, over some of them one long window slit under a proud brow (`slot`: dark behind)."""
    foot=4.3 if base else .7; m=L/2; a,b=(1.75,m-.25),(m+.25,L-1.75)
    if p.level>1:
        far(p,L,base)
        if kind in('slit','slot'): slit(p,*SLIT_AT,kind=='slit')
        elif kind=='vent': p.quad(BLACK,[(b[0]+.6,-.5,9.6),(b[1]-.6,-.5,9.6),(b[1]-.6,-.5,15.8),(b[0]+.6,-.5,15.8)])
        return
    shell(p,L); rib(p,base,L)
    if base: skirt(p,L)
    if kind=='plate':
        for q in (a,b): plate(p,*q,foot,TOPS)
        hatch(p,b[1]-4.5,foot+5.3)
    elif kind in('slit','slot'):
        for q in (a,b): plate(p,*q,foot,SLIT_AT[0]-.8)
        slit(p,*SLIT_AT,kind=='slit'); brow(p,SLIT_AT[1]+.75)
    elif kind=='vent': plate(p,*a,foot,TOPS); plate(p,*b,foot,8.6); vent(p,*b,9.1,TOPS)
    if kind!='vent': studs(p,(a[0]+4.5,b[0]+4.5))

LIGHT=dict(wide=.8,out=1.0,foot=False)     # A lighter building's posts are slim.
def panelled(p,kind,base=False,L=W):
    """A lighter building's bay: single panels between slim posts, broad windows, a pale sill that runs on over them."""
    foot=4.0 if base else .5; top=15.7; A=1.05
    if p.level>1:
        far(p,L,base,**LIGHT)
        if kind=='window': p.quad(WINDOW,[(2.0,-.5,8.6),(L-2.0,-.5,8.6),(L-2.0,-.5,14.6),(2.0,-.5,14.6)])
        elif kind=='vent': p.quad(BLACK,[(15.6,-.5,8.4),(L-1.8,-.5,8.4),(L-1.8,-.5,14.8),(15.6,-.5,14.8)])
        return
    shell(p,L); rib(p,base,L,**LIGHT); extrude(p,HULL,[(BED,16.2),(-.9,16.5),(-.9,17.5),(BED,LEVEL)] if not p.level else [(-.9,16.2),(-.6,LEVEL)],0,L)
    if base: skirt(p,L)
    if kind=='plain': plate(p,A,8.9,foot,top,.9,False); plate(p,9.3,L-A,foot,top,.9,True,False)
    elif kind=='window':
        m=L/2; z=8.1; window(p,A+.2,m-.35,z,top-.2,(1/2,)); window(p,m+.35,L-A-.2,z,top-.2,(1/2,)); plate(p,A,m-.2 if not p.level else L-A,foot,z-.4,.9,False); p.level or plate(p,m+.2,L-A,foot,z-.4,.9,False,False)
    elif kind=='vent': m=14.6; plate(p,A,m-.2,foot,top,.9,True,False); plate(p,m+.2,L-A,foot,7.6,.9,False,False); vent(p,m+.2,L-A,8.0,top)

BUNKER=dict(wide=1.7,out=2.0); SHELTER_AT=(10.9,13.9)
def bunker(p,kind,base=False,L=W):
    """A shielded shelter's bay: one long slab a storey between broad buttresses, over some of them a window slit (`slot`: dark behind)."""
    if p.level>1:
        far(p,L,base,**BUNKER)
        if kind in('slit','slot'): slit(p,*SHELTER_AT,kind=='slit',edge=2.6)
        return
    shell(p,L); rib(p,base,L,**BUNKER)
    if base:                             # A battered plinth in the ground storey.
        extrude(p,tint(HULL,.74,.73,.65),[(-3.0,0),(-3.0,1.4),(-.9,10.2),(BED,10.2)] if not p.level else [(-3.0,0),(-.9,10.2),(BED,10.2)],1.7,L-1.7,upto=1)
        if not p.level:
            for x in (6.8,12.0,17.2): p.quad(BLACK,[(x-.2,-2.82,2.2),(x+.2,-2.82,2.2),(x+.2,-.98,9.9),(x-.2,-.98,9.9)])
        if kind=='slit': slit(p,*SHELTER_AT,edge=2.6); brow(p,SHELTER_AT[1]+.75,L,2.0)
        else: plate(p,2.0,L-2.0,10.8,TOPS,1.2,True,False)
        return
    if kind=='slab': plate(p,2.0,L-2.0,.7,TOPS,1.7,True)
    elif kind in('slit','slot'): plate(p,2.0,L-2.0,.7,SHELTER_AT[0]-.8,1.2); slit(p,*SHELTER_AT,kind=='slit',edge=2.6); brow(p,SHELTER_AT[1]+.75,L,2.0)
    elif kind=='ribbed':
        for z0,z1 in ((.7,5.5),(6.1,10.9),(11.5,TOPS)): plate(p,2.0,L-2.0,z0,z1,.8,False,False)

def corner(p,base=False,L=12.0,style='armoured'):
    """The cut corner: a gunmetal post a storey high with one armour facet on it."""
    foot=(10.8 if style=='bunker' else 4.3) if base else .7
    if base: skirt(p,L)
    if p.level>1: p.quad(HULL,[(0,-FACE,3.6 if base else 0),(L,-FACE,3.6 if base else 0),(L,-FACE,LEVEL),(0,-FACE,LEVEL)]); return
    shell(p,L)
    if style=='bunker' and base: extrude(p,tint(HULL,.74,.73,.65),[(-3.0,0),(-3.0,1.4),(-.9,10.2),(BED,10.2)] if not p.level else [(-3.0,0),(-.9,10.2),(BED,10.2)],.3,L-.3,upto=1)
    if style=='panelled': extrude(p,HULL,[(BED,16.2),(-.9,16.5),(-.9,17.5),(BED,LEVEL)] if not p.level else [(-.9,16.2),(-.6,LEVEL)],0,L)
    if not p.level: p.box(GUN,.1,L-.1,-.15,BED,3.6 if base else 0,LEVEL,0,omit='kbt')
    top=15.7 if style=='panelled' else TOPS
    if p.level: p.quad(HULL,[(.9,-FACE,foot),(L-.9,-FACE,foot),(L-.9,-FACE,top),(.9,-FACE,top)]); return
    onto(p,HULL,cut(1.2,L-1.2,foot,top,1.3),.15,1.0,.45); onto(p,HULL,cut(2.7,L-2.7,foot+(1.0 if base and style=='bunker' else 1.6),top-1.4,.9),1.0,1.35)

RIM_SECTION=[(1.0,-1.5),(-1.7,-1.5),(-1.7,1.1),(2.3,HIGH),(7.3,HIGH),(RIM,HIGH-.5),(RIM,DECK-.05)]
FAR_RIM=[(-1.7,-1.5),(-1.7,1.1),(2.3,HIGH),(RIM,HIGH),(RIM,DECK-.05)]
def rim(p,kind='plain',L=W):
    """The roof's edge: an armoured shoulder over the wall's joint, chamfered up to a border with one long tray or plate a
    bay, clamped by dark straps."""
    extrude(p,HULL,(RIM_SECTION,FAR_RIM,[(-1.7,-.6),(2.3,HIGH),(RIM,HIGH),(RIM,DECK-.05)])[p.level],0,L)
    slope=math.degrees(math.atan2(HIGH-1.1,4.0)); high=math.hypot(HIGH-1.1,4.0)
    def on(x): return p.at(x,.3,1.1+(HIGH-1.1)/2,tilt=slope)      # The chamfer's plane, about its middle.
    if kind=='corner':
        for x in (.5,L-.5): strap(p,x,1.0)
        with on(L/2): onto_flat(p,cut(-3.4,3.4,-high/2+.9,high/2-.7,.8),upto=0)
        return
    if kind=='end': return               # What runs on past a wall's ends, to be cut on a corner's mitre: bare.
    strap(p,.35,.7,'r'); strap(p,L-.35,.7,'l')
    if not p.level: p.box(BLACK,L/2-.16,L/2+.16,2.3,7.3,HIGH-.1,HIGH+.02,omit='blrfk',upto=0)
    with on(L/2):
        if not p.level: p.quad(BLACK,[(-.15,-high/2,.02),(.15,-high/2,.02),(.15,high/2,.02),(-.15,high/2,.02)])
        if kind=='lamp' and p.level<2: p.box(GUN,-3.4,3.4,-1.0,1.0,-.1,.4,.15,upto=0); p.box(TEAL,-2.8,2.8,-.42,.42,.4,.52,omit='b' if not p.level else 'blrfk',keep=True)
    if kind=='block':                    # An armoured shoulder over the edge.
        x=L/2; ends='lr' if p.level<2 else ''; extrude(p,GUN,[(-2.7,-1.5),(-2.7,1.6),(1.7,HIGH+.75),(6.6,HIGH+.75),(6.6,HIGH)],x-3.6,x+3.6,ends=ends,upto=1)
        extrude(p,HULL,[(-3.0,-.9),(-3.0,1.75),(1.55,HIGH+1.0),(5.7,HIGH+1.0),(5.7,HIGH+.7)],x-2.7,x+2.7,ends=ends); return
    o=cut(5.0,L-5.0,2.7,7.1,1.0)     # Off the ends by what a hex's slanted cut takes across the rim.
    if kind=='tray':                     # A sunk tray in a pale kerb.
        dark=tint(SLATS,.40,.40,.36)
        if p.level: q=[(5.8,3.4),(L-5.8,3.4),(L-5.8,6.4),(5.8,6.4)]; p.add(dark,[(*c,HIGH+.05) for c in q],[[0,1,2,3]],[[(x/12,(7-y)*.42) for x,y in q]],smooth=False); return
        bed=inset(o,.5); p.add(dark,[(*q,HIGH+.06) for q in bed],[list(range(len(bed)))],[[(x/12,(7-y)*.42) for x,y in bed]],smooth=False)
        p.kerb(PALE,o,HIGH-.05,HIGH+.55,.8,0,.45)
    elif kind=='lamp': onto_flat(p,o,HIGH,upto=0)      # The plain length stays bare: 

def onto_flat(p,outline,z=0.0,rise=.35,bevel=.3,upto=1):
    """A plate lying on armour in the frame's plane."""
    if p.level<=upto:
        n=len(outline); v=[(*q,z) for q in outline]+[(*q,z+rise) for q in inset(outline,bevel)]
        p.add(HULL,v,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i for i in range(n)]],smooth=False)

def strap(p,x,wide=1.4,ends='lr'):
    s=.32; w=wide/2
    if p.level: extrude(p,GUN,[(-1.7-s,1.1),(2.3-s*.4,HIGH+s),(RIM,HIGH+s)],x-w,x+w,upto=1); return
    extrude(p,GUN,[(-1.7-s,-1.7),(-1.7-s,1.1+s*.4),(2.3-s*.4,HIGH+s),(7.3+s*.4,HIGH+s),(RIM+.25,HIGH-.4),(RIM+.25,DECK-.05)],x-w,x+w,ends=ends)

KERB=10.0     # How far a shelter's border reaches in from the wall.
def shelter_rim(p,kind='kerb',L=W):
    """A shelter's border: broad pale kerb stones, a groove round in each, dark joints between; inside them a ledge with a dashed line along the fill."""
    i=7.8; sec=[(1.0,-1.5),(-2.1,-1.5),(-2.1,1.0),(2.3,HIGH),(i,HIGH),(i,3.7),(KERB,3.7),(KERB,2.4)]
    extrude(p,tint(GUN,.80,.79,.72),sec if not p.level else sec[1:-1] if p.level<2 else [(-2.1,-1.0),*sec[3:-1]],0,L)
    if kind=='end': return
    slope=math.degrees(math.atan2(HIGH-1.0,4.4)); high=math.hypot(HIGH-1.0,4.4); x0,x1=.35,L-.35
    if p.level<2:
        with p.at(L/2,.1,1.0+(HIGH-1.0)/2,tilt=slope): onto_flat(p,cut(x0-L/2+.2,x1-L/2-.2,-high/2+.5,high/2-.4,.6))
    if kind=='corner':          # One stone, narrow at its inner side, cut on the mitre with its neighbours.
        p.prism(HULL,[(.3,2.7),(L-.3,2.7),(L-1.9,i-.3),(1.9,i-.3)],HIGH-.05,HIGH+.42,.25,upto=1); return
    if p.level>1: p.quad(HULL,[(x0,2.6,HIGH+.2),(x1,2.6,HIGH+.2),(x1,i-.2,HIGH+.2),(x0,i-.2,HIGH+.2)]); p.quad(YELLOW,[(x0,8.6,3.76),(x1,8.6,3.76),(x1,9.2,3.76),(x0,9.2,3.76)]); return
    p.prism(HULL,cut(x0,x1,2.7,i-.3,1.0),HIGH-.05,HIGH+.42,.25,upto=1)
    if not p.level: p.kerb(tint(GUN,.62,.61,.55),cut(x0+1.3,x1-1.3,4.0,i-1.6,.5),HIGH+.40,HIGH+.45,.4,0,.02)
    for k in range(4): x=1.2+k*6.0; p.quad(YELLOW,[(x,8.55,3.74),(x+3.6,8.55,3.74),(x+3.6,9.3,3.74),(x,9.3,3.74)])

def lid(p,L=W):
    """The eave under a hall's vaulted roof."""
    extrude(p,HULL,[(1.0,-1.5),(-1.7,-1.5),(-1.7,.3),(1.0,.3)],0,L)

STYLES={'':(panelled,('plain','window','vent')),'armour-':(armoured,('plate','slit','slot','vent')),'shelter-':(bunker,('slab','slit','slot','ribbed'))}
PIECES={b+style+k:(lambda p,f=f,k=k,b=b:f(p,k,bool(b))) for style,(f,kinds) in STYLES.items() for b in ('','base-') for k in kinds}
PIECES={k:v for k,v in PIECES.items() if k not in('base-armour-slot','base-shelter-slot','base-shelter-ribbed')}
PIECES|={b+style+'corner':(lambda p,b=b,n=f.__name__:corner(p,bool(b),12.0,n)) for style,(f,_) in STYLES.items() for b in ('','base-')}
PIECES|={'shelter-kerb':shelter_rim,'shelter-kerb-corner':lambda p:shelter_rim(p,'corner',12.0),'shelter-kerb-end':lambda p:shelter_rim(p,'end',8.0),'lid':lid,'lid-corner':lambda p:lid(p,12.0),
 'rim-plain':rim,'rim-tray':lambda p:rim(p,'tray'),'rim-lamp':lambda p:rim(p,'lamp'),'rim-block':lambda p:rim(p,'block'),'rim-corner':lambda p:rim(p,'corner',12.0),'rim-end':lambda p:rim(p,'end',8.0),
}
LIFT=100.0   # The toolkit shades what stands near the ground; a storey is drawn over it, and set back.

def model(draws,level,depth):
    meshes,nodes,materials=[],[],{}; tris={}
    for name,draw in draws.items():
        p=Prop(level,83.125*88/80 if level==1 else 83.125*26.4/24)   # A hex 80 and 24 pixels wide, as tools/buildings/far_levels.py.
        with p.at(0,0,LIFT): draw(p)
        vertices,parts,used=[],[],[]
        for (key,glow,night,slot),(rows,_,indices) in p.parts.items():
            if not indices: continue
            paint='#paint' if key.endswith('#paint') else ''; board=key.removesuffix('#paint')
            mat=board+paint+('#emission-'+'-'.join(f'{c:g}' for c in glow) if glow else '')+('#night' if night else '')
            base=len(vertices); part=f'{name}-lod{level}-{len(parts)}'
            parts.append({'id':part,'type':'TRIANGLES','indices':[i+base for i in indices]}); used.append({'meshpartid':part,'materialid':mat})
            vertices+=[[r[0],r[1],r[2]-LIFT,*r[3:]] for r in rows]
            entry={**rematerial.material(board,depth),'id':mat}
            if glow: entry['emissive']=list(glow)
            extras={**({'mmEmission':'night'} if night else {}),**({'mmBuildingPaint':True} if paint else {})}
            if extras: entry['extras']=extras
            materials[mat]=entry
        tris[name]=sum(len(q['indices'])//3 for q in parts)
        meshes.append({'attributes':['POSITION','NORMAL','COLOR','TEXCOORD0'],'vertices':[v for row in vertices for v in row],'parts':parts})
        nodes.append({'id':f'{name}-lod{level}','parts':used})
    return {'meshes':meshes,'nodes':nodes,'materials':list(materials.values())},tris

PLANAR={LUNAR+'habitat-wall':36.0,LUNAR+'habitat-pier':12.0}
def run(bays,**more): return {'bays':bays,'bay':W,'planar':PLANAR,**more}
R=lambda piece:{'round':{'piece':piece,'length':12.0}}
OLD={'leaf': {'material': 'structures/common/sectional-door', 'repeat': 12.0, 'tint': '#6b7585'}, 'frame': {'material': 'structures/lunar/habitat-pier', 'repeat': 18.0, 'tint': '#ffffff'}, 'seam': {'material': 'structures/lunar/habitat-pier', 'repeat': 18.0, 'tint': '#959595'}, 'stripe': {'material': 'structures/common/hazard-stripes', 'repeat': 4.0, 'tint': '#ffffff'}, 'threshold': {'material': 'structures/lunar/regolith-concrete', 'repeat': 12.0, 'tint': '#ffffff'}, 'windows': {'glass': {'material': 'structures/buildings/fortress-glass', 'repeat': 12.0, 'tint': '#ffffff', 'glow': [0.03, 0.05, 0.06]}, 'width': 3.4, 'height': 1.2, 'sill': 7.4, 'pitch': 6.0}, 'jamb': 2.0, 'header': 2.6, 'out': 1.0, 'depth': 3.4, 'recess': 0.7, 'lintel': 1.6, 'panel': 3.0, 'section': 12.0, 'stripeHeight': 1.4, 'apron': 3.0}
LONE=[[-20.78125,-34.25],[20.78125,-34.25],[20.78125,34.25],[-20.78125,34.25]]
# The kit steps through a run by fives: a run of five would lay one piece all along a wall. A hair of a margin makes it lay
# `ends`, not the next bay, past a wall's ends: no cut tray on an inside corner.
TINT='#'+''.join('%02x'%round(255*c) for c in WARM)
BORDER={**R('rim-corner'),'margin':.01,'ends':{'piece':'rim-end','length':8.0}}
ROOF={'material':LUNAR+'habitat-roof','repeat':90.0,'tint':TINT,'inset':RIM,'heights':[HIGH-.7],'way':[0.0,1.0],'aviationLights':True,
      'runs':[run(['rim-plain','rim-tray','rim-tray',k,'rim-tray','rim-tray'],**BORDER) for k in ('rim-lamp','rim-block')]}
A=[.5,.8660254]; ALONG=[-.8660254,.5]     # The large hall's own axes on the board: across it to the north-east, along it.
WIDE={**ROOF,'material':LUNAR+'hall-roof','repeat':108.0,'way':ALONG}
def trench(sign): return {**WIDE,'trench':{'towards':[sign*v for v in A],'from':20.7846,'depth':12.5}}
VAULT={'material':LUNAR+'habitat-roof','repeat':48.0,'inset':0.0,'heights':[.3],'vault':{'shape':'arch','rise':9.0,'segments':[6,3],'gable':{'material':LUNAR+'habitat-wall','repeat':36.0,'tint':TINT},'trim':{'material':LUNAR+'habitat-pier','repeat':12.0,'tint':'#ffffff'},'verge':.9,'ribPitch':24.0,'ribWidth':2.4,'ribHeight':.6,'tint':TINT},'runs':[run(['lid'],**R('lid-corner'))]}
FILL={'material':'roads/gravel','repeat':30.0,'tint':'#7b7978','inset':KERB,'heights':[3.4],'aviationLights':True,'runs':[run(['shelter-kerb'],**R('shelter-kerb-corner'),margin=.01,ends={'piece':'shelter-kerb-end','length':8.0})]}
ROOFS={'deck':ROOF,'pit':{**ROOF,'repeat':48.0,'heights':[DECK]},'wide':WIDE,'wide-north':trench(-1),'wide-south':trench(1),'fill':FILL,'vault':VAULT}
COMMONS={'lone':LONE,'bandEnd':1.75,'cornerRadius':8.0,'cornerSegments':1,'largeDoor':OLD,'floors':{'material':LUNAR+'regolith-concrete','repeat':18.0,'inset':2.2,'heights':[.05]},'fittings':[{}]}
def walls(style,base,floor): return {'base':[run(['base-'+style+k for k in q],**R('base-'+style+'corner')) for q in base],'floor':[run([style+k for k in q],**R(style+'corner')) for q in floor]}
LIGHTER=walls('',(('plain','window','plain','vent'),('window','plain','window','plain')),(('window','window','plain','window'),('window','plain','window','vent')))
ARMOURED=walls('armour-',(('plate','slit','vent','slit'),('slit','plate','slit','plate')),(('slit','plate','slit','vent'),('slot','slit','plate','slit'),('slit','vent','slit','slot'),('plate','slit','slot','slit')))
SHELTER=walls('shelter-',(('slab','slit'),),(('slab','slit','ribbed','slit'),('slit','slab','slit','slot'),('ribbed','slit','slot','slit'),('slit','ribbed','slit','slab')))
VARIANTS=[{'name':'habitat','roof':'deck',**LIGHTER},{'name':'hall','roof':'wide',**LIGHTER},{'name':'hall-north','roof':'wide-north',**LIGHTER},{'name':'hall-south','roof':'wide-south',**LIGHTER},
 {'name':'armoured','roof':'deck',**ARMOURED},{'name':'machinery','roof':'pit',**ARMOURED},{'name':'shelter','roof':'fill',**SHELTER,'cornerRadius':12.0},{'name':'hangar','class':'hangar','roof':'deck','vaulted':'vault',**LIGHTER}]
if __name__=='__main__':
    levels={}; count={}
    for level in (0,1,2): levels[level],count[level]=model(PIECES,level,'../../board/')
    write_glb(OUT/'lunar_habitat-pieces.glb',levels=levels)
    kit_json.write(OUT/'lunar_habitat.json','bays','lunar_habitat-pieces.glb',ROOFS,[{**v,**{k:c for k,c in COMMONS.items() if k not in v}} for v in VARIANTS])
    for level in levels:      # A storey's pieces fill it exactly, or the game refuses the kit.
        for mesh,node in zip(levels[level]['meshes'],levels[level]['nodes']):
            z=np.array(mesh['vertices']).reshape(-1,12)[:,2]
            if not any(k in node['id'] for k in ('rim','kerb','lid')) and (z.min()<-1e-4 or z.max()>LEVEL+1e-4): print('NOT A STOREY HIGH',node['id'],z.min(),z.max())
    for n in PIECES: print(f'{n:14s}',*(count[l][n] for l in count))
