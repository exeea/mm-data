"""The lunar base's finishes and the parts its hull and its roof machinery share (the shapes are tools/board-models/fittings/shapes.py)."""
import math,os,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; TOOLS=HERE.parents[1]; DATA=TOOLS.parent/'data'
sys.path[:0]=[str(TOOLS),str(TOOLS/'board-models'),str(TOOLS/'board-models/fittings'),str(TOOLS/'buildings')]
import rematerial  # noqa: E402
rematerial.BOARD=DATA/'models/board'; rematerial.TEXTURES=DATA/'models/board/textures'
import shapes  # noqa: E402
plain=shapes.material
shapes.material=lambda key,depth:{**plain(key.split('#')[0],depth),'id':key}     # `#deck` in a name marks what a unit stands on (GeneratedMesh.ROOF_DECK).
from shapes import COMMON,DARK,HAZARD,LUNAR,PAINT,SATIN,SLATS,Prop,bent,finish,flange,inset,louvre,ring,tint,unit  # noqa: E402,F401

Prop.bevel=lambda self,width: width if width>=(1.7 if self.level==1 else .8)*self.pixel else 0.0      # A middle level without the small bevels.
OLIVE=(.82,.81,.725)     # The hull's pale khaki enamel over the neutral armour.
HULL=finish(LUNAR+'habitat-wall#paint',36,OLIVE)   # What the building's colour tints.
PLATE=finish(LUNAR+'habitat-wall',36,OLIVE)        # The same enamel on machinery, which keeps its own colour.
PALE=tint(PLATE,.92,.905,.80)
BLOCK=tint(PLATE,.70,.705,.57)                     # The machine blocks' greener olive.
GUN=finish(LUNAR+'habitat-pier',12)
BLACK=tint(GUN,.42)
RUST=tint(PLATE,.52,.36,.27)                       # Red-brown primer strips.
SILVER=finish(COMMON+'matte-steel',14,(.90,.91,.91))
LAMP=finish(LUNAR+'lamp-glass',1)      # A lamp and its frame's lit inner edge, laid on a disc: its glass out to .84 (its light lies in the material).
TEAL=finish(COMMON+'painted-steel',14,(.36,.90,.84),(.10,.42,.38),True)   # Lit at night, bright enamelled glass by day.
CORE=finish(COMMON+'painted-steel',14,(.80,1.,.97),(.45,.95,.88),True)
NIGHT=float(os.environ.get('NIGHT','1'))    # 2 for the brighter windows by night.
WINDOW=finish(COMMON+'painted-steel',14,(.15,.42,.45),(.07*NIGHT,.235*NIGHT,.225*NIGHT),True)   # Dark teal glass by day.
YELLOW=finish(COMMON+'safety-yellow',12,(.95,.95,.7))
AMBER=finish(PAINT[0],14,(1.,.76,.16),(.52,.32,.04),True)


def cut(x0,x1,y0,y1,c):
    """A rectangle with cut corners, counter-clockwise."""
    return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]


def armour(p,look,outline,back,out,bevel=.55,**how):
    """A plate on a facade: its outline (x, z), from `back` behind the wall line out to `out` before it. One that lies on
    another is its bevel and its face alone: back = bevel-out."""
    with p.at(tilt=90):
        p.prism(look,outline,-back,out,bevel,smooth=False,**how)


def onto(p,look,outline,face,out,bevel=.3,**how):
    """A plate on a plate whose face stands at `face`: its slanted rim and its face, no wall under them."""
    if p.level>how.pop('upto',1): return
    with p.at(tilt=90):
        inner=inset(outline,bevel); n=len(outline); v=[(*q,face) for q in outline]+[(*q,out) for q in inner]
        p.add(look,v,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i for i in range(n)]],smooth=False)


def heads(p,points,face,size=.32,look=GUN):
    """Bolt heads on a facade as dark flat pentagons: what shows of them."""
    if not p.level:
        for x,z in points: p.quad(look,[(x+size*math.sin(k*math.tau/5),-face,z+size*math.cos(k*math.tau/5)) for k in range(5)])


def extrude(p,look,section,x0,x1,smooth=False,ends='',upto=3):
    """A section (y, z), listed so that its outside lies on the left from point to point, run along x."""
    if p.level>upto: return
    n=len(section); verts=[(x,*q) for x in (x0,x1) for q in section]
    faces=[[i,n+i,n+i+1,i+1] for i in range(n-1)]
    run=np.cumsum([0]+[math.dist(a,b) for a,b in zip(section,section[1:])])
    uvs=[[(x0,-run[i]),(x1,-run[i]),(x1,-run[i+1]),(x0,-run[i+1])] for i in range(n-1)]
    for e,flip in ((0,'l'),(1,'r')):
        if flip in ends:
            f=[e*n+i for i in range(n)]; f=f if e else f[::-1]
            faces.append(f); uvs.append([(verts[i][1],-verts[i][2]) for i in f])
    p.add(look,verts,faces,uvs,smooth)


def barrel(p,look,stations,sides=14,power=2.7,lift=0.0,caps=True,slot=0,upto=3):
    """A machine drum lying along x, half its shell above the floor: `stations` (x, half width, height), its section a
    squared arch."""
    if p.level>upto: return
    n=max(6,sides if not p.level else round(sides*(.65 if p.level==1 else .45)))
    def arch(w,h):
        out=[]
        for k in range(n+1):
            t=math.pi*k/n; c,s=math.cos(t),math.sin(t)
            out.append((-w*math.copysign(abs(c)**(2/power),c),h*abs(s)**(2/power)+lift))
        return out
    stations=sorted(stations); rows=[[(x,*q) for q in arch(w,h)] for x,w,h in stations]; m=n+1
    verts=[v for r in rows for v in r]; faces=[]; uvs=[]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        run=np.cumsum([0]+[math.dist(q,r) for q,r in zip(a,a[1:])])
        for k in range(n):
            faces.append([i*m+k,i*m+m+k,i*m+m+k+1,i*m+k+1]); x0,x1=stations[i][0],stations[i+1][0]
            uvs.append([(x0,run[k]),(x1,run[k]),(x1,run[k+1]),(x0,run[k+1])])
    if caps:
        for e,flip in ((0,True),(len(rows)-1,False)):
            f=[e*m+k for k in range(m)]; f=f if flip else f[::-1]
            faces.append(f); uvs.append([(verts[i][1],-verts[i][2]) for i in f])
    p.add(look,verts,faces,uvs,True,slot=slot)


def flipped(p,look,verts,face):
    p.add(look,verts,[face],smooth=False)


def hoop(p,look,x,wide,w,h,out=.32,sides=14,upto=1,power=2.7,flat=False):
    """A strap round a drum at x: a ridge, or with `flat` a band with a face of its own."""
    if p.level<=upto:
        mid=[(x-wide/2+.12,w+out,h+out),(x+wide/2-.12,w+out,h+out)] if flat else [(x,w+out,h+out)]
        barrel(p,look,[(x-wide/2,w,h),*mid,(x+wide/2,w,h)],sides,power,caps=False)


def coupling(p,y0,y1,x,radius,look=GUN,z=0.0,sides=18):
    """A round shaft housing between two drums, half in the floor, its flanges bolted."""
    with p.at(x,y0,z,tilt=-90):
        long=y1-y0; half=dict(sides=sides,start=math.pi,turns=math.pi,caps='bt')
        p.lathe(look,[(radius*.82,0),(radius*.82,long)],**half)
        for h in ((.0,.55),(long-.55,long)) if long>2 else ((.2*long,.8*long),):
            p.lathe(tint(look,.75),[(radius*.84,h[0]),(radius,h[0]),(radius,h[1]),(radius*.84,h[1])],**{**half,'caps':''},upto=1,smooth=False)


# The roof: its deck lies in the building, behind the border; what stands on it stays within half a level, the most a unit is lifted.
DECK,HIGH=.6,5.2
RIM=7.9                  # How far the border reaches in from the wall.
RISE=HIGH-DECK           # From the deck to the border's top.
CROWN=9.0-DECK
WARM=(1.0,.966,.886)     # Today's grey-beige over the neutral roof plates, as the screen's colour.

def dyed(p,look,verts,faces,colours,uvs=None):
    """Smooth faces, each corner in a colour of its own (it stands for the finish's, the ground's shade included)."""
    key,_,_,glow,night=look; rows=p.parts.setdefault((key,glow,night,0),([],{},[]))[0]; first=len(rows)
    world=np.asarray(verts,float)@p.frame[:3,:3].T+p.frame[:3,3]; dye={tuple(np.round(q,4)):c for q,c in zip(world,colours)}
    p.add(look,verts,faces,uvs,True)
    for row in rows[first:]: row[6:9]=dye[tuple(np.round(row[:3],4))]


class Cask:
    """A drum lying along x, bulged both ways: half its width and its crown's height by x from `table` (x, width, height,
    mirrored), its section a squared arch. Its fittings lie in this surface: placed by the way along its crown and round it,
    so that seen from above what lies towards an end looks as narrow as the surface there leans."""
    def __init__(self,table,power=2.7):
        self.table=np.array(table,float); self.power=power; self.end=self.table[-1,0]
        x=np.linspace(0,self.end,400); run=np.concatenate([[0],np.cumsum(np.hypot(np.diff(x),np.diff(self.high(x))))]); self.xs,self.run=x,run
        self.long=run[-1]

    def _at(self,x,k):
        """A smooth curve through the table (monotone, as Fritsch and Carlson's)."""
        X,Y=self.table[:,0],self.table[:,k]; x=np.abs(x); d=np.diff(Y)/np.diff(X); m=np.concatenate([[0],[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d,d[1:])],[d[-1]]])
        i=np.clip(np.searchsorted(X,x,side='right')-1,0,len(X)-2); h=X[i+1]-X[i]; t=np.clip((x-X[i])/h,0,1)
        return (1+2*t)*(1-t)**2*Y[i]+t*(1-t)**2*h*m[i]+t*t*(3-2*t)*Y[i+1]+t*t*(t-1)*h*m[i+1]
    def wide(self,x): return self._at(x,1)
    def high(self,x): return self._at(x,2)

    def way(self,x): return float(np.sign(x)*np.interp(abs(x),self.xs,self.run))      # Along the crown to what lies at x.
    def along(self,s): return float(np.sign(s)*np.interp(abs(s),self.run,self.xs))
    def section(self,x,a):
        """The arch at x by its angle a (0 to pi)."""
        c,q=math.cos(a),math.sin(a); e=2/self.power; return -float(self.wide(x))*math.copysign(abs(c)**e,c),float(self.high(x))*abs(q)**e
    def round(self,x,t):
        """The arch's angle a length t round from its crown."""
        a=np.linspace(math.pi/2,math.pi if t>0 else 0,60); q=np.array([self.section(x,k) for k in a]); run=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(q,axis=0).T))])
        return float(np.interp(abs(t),run,a))
    def normal(self,x,a):
        e=.02; b=min(max(a,.02),math.pi-.02); u=np.array([(x+k*e,*self.section(x+k*e,b)) for k in (-1,1)]); v=np.array([(x,*self.section(x,b+k*e)) for k in (-1,1)])
        n=np.cross(u[1]-u[0],v[1]-v[0]); return unit(n if n[2]>0 or abs(n[2])<1e-6 and n[1]*(-math.cos(b))>0 else -n)
    def point(self,s,t,out=0.0):
        x=self.along(s); a=self.round(x,t); return np.array((x,*self.section(x,a)))+self.normal(x,a)*out

    def skin(self,p,look,stations,sides,shade,out=0.0,s0=None):
        """The shell between stations of the way along the crown, lit by `shade` of the height's share; `out` by station, a band's relief."""
        n=sides if not p.level else max(6,round(sides*(.5 if p.level==1 else .4))); out=out if isinstance(out,(list,tuple)) else [out]*len(stations)
        verts,uvs,col=[],[],[]
        for s,o in zip(stations,out):
            x=self.along(s); t=0; before=None
            for k in range(n+1):
                a=math.pi*k/n; y,z=self.section(x,a); q=np.array((x,y,z)); q=q+self.normal(x,a)*o if o else q
                if before is not None: t+=math.dist(before,q)
                before=q; verts.append(q); uvs.append((s,t)); f=shade(z/float(self.high(0))); col.append(tuple(c*f for c in look[2]))
        m=n+1; faces=[[i*m+k,i*m+m+k,i*m+m+k+1,i*m+k+1] for i in range(len(stations)-1) for k in range(n)]
        dyed(p,look,verts,faces,col,[[uvs[i] for i in f] for f in faces])

    def slit(self,p,s,half,reach,frame,wide=.55):
        """A lamp of one real size let into the surface: a raised frame, its inner edge, a glass that bulges a little."""
        n=(16,8,6)[min(p.level,2)]; turn=[math.tau*(k+(0 if n>6 else .5))/n for k in range(n)]; oval=[(math.copysign(abs(math.cos(a))**(2/2.5),math.cos(a)),math.copysign(abs(math.sin(a))**(2/2.5),math.sin(a))) for a in turn]
        rise=(0,.12,.45)[min(p.level,2)]        # A coarser shell's faces reach higher.
        def loop(grow,out,share=1.0): return [self.point(s+c*share*(half+grow),u*share*(reach+grow),out+rise*(out>0)) for c,u in oval]
        def disc(r): return [(.5+.5*r*math.cos(a),.5+.5*r*math.sin(a)) for a in turn]
        band=lambda a,b:[[a*n+k,a*n+(k+1)%n,b*n+(k+1)%n,b*n+k] for k in range(n)]
        lip=[loop(wide,-.05),loop(wide-.14,.32),loop(.13,.32)] if not p.level else [loop(wide,.12),loop(.0,.2)]
        if p.level<2: p.add(frame,[v for r in lip for v in r],[f for k in range(len(lip)-1) for f in band(k,k+1)],smooth=True)
        glass=[(loop(.13,.32),1.),(loop(0,.22),.84),(loop(0,.36,.55),.46)] if not p.level else  [(loop(.0,.2),.84)]
        v=[w for r,_ in glass for w in r]; t=[w for _,r in glass for w in disc(r)]; f=[k for a in range(len(glass)-1) for k in band(a,a+1)]+[[(len(glass)-1)*n+k for k in range(n)]]
        p.add(LAMP,v,f,[[t[k] for k in q] for q in f],True)

    def lid(self,p,look,x0,x1,half,out,upto=1):
        """A plate that lies on the surface, from x0 to x1 along it and `half` round to either side."""
        if p.level>upto: return
        a,b=sorted(self.way(x) for x in (x0,x1)); ts=[half*k/2 for k in range(-2,3)]; n=len(ts)
        v=[self.point(s,t,o) for o in (out,-.05) for s in (a,b) for t in ts]
        f=[[k,n+k,n+k+1,k+1] for k in range(n-1)]+[[2*n+k,k,k+1,2*n+k+1] for k in range(n-1)]+[[n+k,3*n+k,3*n+k+1,n+k+1] for k in range(n-1)]+[[0,2*n,3*n,n],[n-1,2*n-1,4*n-1,3*n-1]]
        p.add(look,v,f,smooth=False)


def rivets(p,points,look=GUN):
    p.bolts(look,points,.26,.16)
