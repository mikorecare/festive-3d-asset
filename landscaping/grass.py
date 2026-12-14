import random,math
from utils import box,mesh,collection

def create_grass(m,count=24000,seed=41):
    c=collection('Grass'); r=random.Random(seed)
    box('Site ground',(0,1,-.12),(60,60,.22),m['lawn'],c)
    verts=[]; faces=[]; ids=[]
    # Front lawn, excluding hardscape, porch and planting strip.
    for _ in range(max(0,count)):
        x=r.uniform(-8.6,1.65); y=r.uniform(-10,-.3)
        if (-5.25<=x<=1.65 and -2.60<=y<=-1.35) or (-5.25<=x<=-3.25 and -1.35<y<-.1) or (-7<x<1.5 and y>-1.35) or (-6.2<x<-2.3 and y>-1.35): continue
        a=r.uniform(0,math.tau); w=r.uniform(.008,.023); h=r.uniform(.035,.095); lean=r.uniform(.015,.045); dx=math.cos(a); dy=math.sin(a); k=len(verts)
        verts.extend([(x-dy*w/2,y+dx*w/2,0),(x+dy*w/2,y-dx*w/2,0),(x+dx*lean,y+dy*lean,h)])
        faces.append((k,k+1,k+2)); ids.append(r.randrange(len(m['grass'])))
    obj=mesh('Grass blades',verts,faces,None,c)
    for mat in m['grass']: obj.data.materials.append(mat)
    for p,i in zip(obj.data.polygons,ids): p.material_index=i
