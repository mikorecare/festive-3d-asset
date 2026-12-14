import random
from utils import box,mesh,collection

def create_driveway(m,seed=41):
    c=collection('Hardscape'); rng=random.Random(seed)
    # The driveway and entry path are non-overlapping rectangular paving zones.
    zones=[('Driveway',1.65,7.65,-10,0),('Walkway',-5.25,1.65,-2.60,-1.35),('Entry apron',-5.25,-3.25,-1.35,-.10)]
    for name,x0,x1,y0,y1 in zones:
        box(name+' base',((x0+x1)/2,(y0+y1)/2,.045),(x1-x0,y1-y0,.09),m['soil'],c)
        verts=[];faces=[];ids=[]; row=0; y=y0; w=.29; h=.19; gap=.009
        while y<y1-1e-5:
            x=x0-(w/2 if row%2 else 0); yy=min(y+h,y1)
            while x<x1-1e-5:
                a=max(x,x0)+gap/2; b=min(x+w,x1)-gap/2
                if b>a and yy-y>gap:
                    k=len(verts); verts.extend([(a,y+gap/2,.101),(b,y+gap/2,.101),(b,yy-gap/2,.101),(a,yy-gap/2,.101)]); faces.append((k,k+1,k+2,k+3)); ids.append(rng.randrange(len(m['pavers'])))
                x+=w
            y+=h; row+=1
        obj=mesh(name+' individual paver faces',verts,faces,None,c)
        for mat in m['pavers']: obj.data.materials.append(mat)
        for p,i in zip(obj.data.polygons,ids): p.material_index=i
