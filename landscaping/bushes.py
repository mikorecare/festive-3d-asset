import random,math
from utils import box,mesh,collection

def create_bushes(m,seed=41):
    c=collection('Planting beds'); r=random.Random(seed)
    beds=[(-6.8,-6.2),(-2.25,1.45)]
    for a,b in beds: box('Mulch bed',((a+b)/2,-.68,.035),(b-a,1.15,.07),m['soil'],c)
    for j,x in enumerate([-6.52,-2.05,-1.35,-.65,.05,.75,1.25]):
        verts=[];faces=[];ids=[]
        # Hundreds of little folded leaf polygons in an ellipsoidal shrub.
        for i in range(620):
            a=r.uniform(0,math.tau); u=r.uniform(-1,1); d=r.uniform(.55,1); s=math.sqrt(1-u*u)*d
            px=x+.30*s*math.cos(a); py=-.74+.26*s*math.sin(a); pz=.30+.24*u*d
            angle=r.uniform(0,math.tau); dx=math.cos(angle)*.065;dy=math.sin(angle)*.065;k=len(verts)
            verts.extend([(px-dx,py-dy,pz),(px-dy*.55,py+dx*.55,pz+.035),(px+dx,py+dy,pz+.025),(px+dy*.55,py-dx*.55,pz)])
            faces.append((k,k+1,k+2,k+3));ids.append(r.randrange(3))
        o=mesh('Shrub '+str(j),verts,faces,None,c)
        for mat in m['leaf']:o.data.materials.append(mat)
        for p,i in zip(o.data.polygons,ids):p.material_index=i
