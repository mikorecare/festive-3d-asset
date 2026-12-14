import math,random
from utils import collection,curve,mesh
from holiday_decor.bows import create_bow
from lighting.holiday_landscape import bulb_mesh
from lighting.palette import lamps

def create_garland(m,seed=41,bows=True):
    c=collection('Holiday garlands');r=random.Random(seed)
    # U-shaped garland around the front entry door, outside facade and frame.
    x=-4.25;y=-.25;left=x-.83;right=x+.83;top=2.74
    pts=[(left,y,.28+i*(top-.28)/48) for i in range(49)]
    pts += [(left+i*(right-left)/32,y,top+.10*math.sin(math.pi*i/32)) for i in range(1,33)]
    pts += [(right,y,top-i*(top-.28)/48) for i in range(1,49)]
    curve('Garland core',pts,.045,m['wire'],c)
    verts=[];faces=[];ids=[]
    for x,y,z in pts:
        for _ in range(28):
            a=r.uniform(0,math.tau);dx=.095*math.cos(a);dz=.095*math.sin(a); k=len(verts); py=y+r.uniform(-.055,.03)
            verts.extend([(x,py,z),(x+dx-dz*.13,py-.04,z+dz+dx*.13),(x+dx+dz*.13,py,z+dz-dx*.13)]);faces.append((k,k+1,k+2));ids.append(r.randrange(3))
    o=mesh('Garland evergreen foliage',verts,faces,None,c)
    for mat in m['leaf']:o.data.materials.append(mat)
    for p,i in zip(o.data.polygons,ids):p.material_index=i
    bulb_mesh('Garland mini LEDs',[(x,y-.065,z) for x,y,z in pts[::2]],.014,lamps('WARM_WHITE',12,'Garland'),c)
    if bows:
        for x in (left,right):create_bow(m,(x,-.37,top-.10),1.15)
