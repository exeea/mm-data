"""Plain solids for the authored buildings' scripts: each function adds one object to the open scene, finished by
authored_examples.finish. Z up, board units.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import authored_examples as shared

CONCRETE = shared.CONCRETE
STEEL = 'structures/common/steel'
CLADDING = (.847, .847, .831)
# On STEEL, whose atlas already holds its dark alloy colour: these only tint it.
TRIM = (.697036, .763647, .784305)
ALLOY = (1, 1, 1)


def mesh(name, verts, faces, key=CONCRETE, colour=CLADDING, detail=False, helper=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return shared.finish(obj, key, colour, detail, helper)


def prism(name, outline, bottom, top, key=CONCRETE, colour=CLADDING, detail=False, helper=False, caps=True):
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(outline,outline[1:]+outline[:1])) < 0:
        outline = list(reversed(outline))
    n = len(outline)
    v = [(x,y,z) for z in (bottom,top) for x,y in outline]
    f = [tuple(reversed(range(n))),tuple(range(n,n*2))] if caps else []
    f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,v,f,key,colour,detail,helper)


def box(name, pos, size, key=CONCRETE, colour=CLADDING, detail=False):
    x,y,z=pos; w,d,h=size
    o=prism(name,[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)],z-h/2,z+h/2,key,colour,detail)
    return o


def beam(name,a,b,width,depth=None,key=STEEL,colour=TRIM,detail=False):
    a,b=Vector(a),Vector(b)
    obj=box(name,(0,0,0),(width,depth or width,(b-a).length),key,colour,detail=detail)
    obj.matrix_world=Matrix.Translation((a+b)/2) @ (b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
    return obj


def cylinder(name,a,b,radius,key=STEEL,colour=ALLOY,sides=16,detail=False,caps=True):
    a,b=Vector(a),Vector(b)
    outline=[(radius*math.cos(i*math.tau/sides),radius*math.sin(i*math.tau/sides)) for i in range(sides)]
    obj=prism(name,outline,-(b-a).length/2,(b-a).length/2,key,colour,detail,caps=caps)
    obj['uv_projection']='cylinder'
    for face in obj.data.polygons:
        face.use_smooth=len(face.vertices)==4
    obj.matrix_world=Matrix.Translation((a+b)/2) @ (b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
    return obj


def inset_outline(poly,distance,closed=True):
    """Parallel left-hand contour, with mitered joins and square ends for open paths."""
    result=[]
    for i,(before,point,after) in enumerate(zip(poly[-1:]+poly[:-1],poly,poly[1:]+poly[:1])):
        p=Vector(point);a=(p-Vector(before)).normalized();b=(Vector(after)-p).normalized()
        if not closed and i==0:a=b
        if not closed and i==len(poly)-1:b=a
        n1=Vector((-a.y,a.x));n2=Vector((-b.y,b.x));bisector=n1+n2
        result.append(tuple(p+bisector*(distance/max(.001,bisector.dot(n1)))))
    return result


def outline_band(name,path,z,height,width,offset=0,key=CONCRETE,colour=CLADDING,closed=True,profile=None):
    """One closed solid with shared corner vertices, including every miter joint."""
    if closed and sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(path,path[1:]+path[:1]))<0:path=list(reversed(path))
    outer=inset_outline(path,-offset-width/2,closed)
    inner=inset_outline(path,-offset+width/2,closed)
    n=len(path)
    verts=[(x,y,zz+(profile(x,y) if profile else 0))
           for contour,zz in ((outer,z-height/2),(inner,z-height/2),(outer,z+height/2),(inner,z+height/2)) for x,y in contour]
    faces=[]
    for i in range(n if closed else n-1):
        j=(i+1)%n
        faces += [(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j),
                  (2*n+i,2*n+j,3*n+j,3*n+i),(j,i,n+i,n+j)]
    if not closed:faces += [(0,2*n,3*n,n),(n-1,2*n-1,4*n-1,3*n-1)]
    return mesh(name,verts,faces,key,colour)
