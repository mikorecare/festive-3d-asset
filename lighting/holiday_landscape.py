import math,random
from utils import collection,mesh,curve
from lighting.palette import lamps
from lighting.landscape_lights import SHRUB_X

def bulb_mesh(name,points,radius,mats,c):
    # One lightweight mesh of octahedral miniature bulbs, alternating palette.
    verts=[]; faces=[]
    for x,y,z in points:
        k=len(verts); r=radius
        verts.extend([(x+r,y,z),(x,y+r,z),(x-r,y,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)])
        faces.extend(tuple(k+j for j in f) for f in [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)])
    obj=mesh(name,verts,faces,None,c)
    for mat in mats:obj.data.materials.append(mat)
    for i,p in enumerate(obj.data.polygons):p.material_index=(i//8)%len(mats)
    return obj

def create_tree_wrap(m,config):
    c=collection('Holiday tree wraps'); pitch=config.TREE_WRAP_SPACING_IN*.0254; height=2.7
    turns=height/pitch; n=max(2,math.ceil(turns*14)); pts=[]
    for i in range(n+1):
        t=i/n; z=.12+height*t; u=z/2.9; a=t*turns*math.tau; r=.12-.035*u
        pts.append((-.65+.25*u*u+r*math.cos(a),-3.25+.12*u*u+r*math.sin(a),z))
    curve('Palm wrap wire',pts,.0025,m['wire'],c)
    bulb_mesh('Palm wrap mini LEDs',pts[::2],.013,lamps(config.TREE_WRAP_COLOR,10*config.TREE_WRAP_BRIGHTNESS,'Tree wrap'),c)

def create_bush_lights(config):
    c=collection('Holiday shrub lights'); rng=random.Random(config.SEED); pts=[]
    for x in SHRUB_X:
        for i in range(45):
            a=rng.uniform(0,math.tau); u=rng.uniform(-.5,1); s=math.sqrt(1-u*u)
            pts.append((x+.32*s*math.cos(a),-.74+.28*s*math.sin(a),.30+.25*u))
    bulb_mesh('Shrub mini LEDs',pts,.011,lamps(config.TREE_WRAP_COLOR,9*config.TREE_WRAP_BRIGHTNESS,'Bush wrap'),c)
