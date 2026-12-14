import math,random
from utils import collection,curve,mesh,sphere
from holiday_decor.bows import create_bow
from lighting.holiday_landscape import bulb_mesh
from lighting.palette import lamps

def create_wreath(m,center=(-4.25,-.22,1.85),radius=.34,seed=41,bow=True):
    c=collection('Holiday decor'); r=random.Random(seed); x,y,z=center
    curve('Wreath base',[(x+radius*math.cos(i*math.tau/96),y,z+radius*math.sin(i*math.tau/96)) for i in range(97)],.043,m['wire'],c)
    verts=[];faces=[];ids=[]
    for i in range(1600):
        a=r.uniform(0,math.tau); rr=radius+r.uniform(-.065,.065); px=x+rr*math.cos(a); pz=z+rr*math.sin(a); py=y+r.uniform(-.04,.04); b=a+r.uniform(-1,1);dx=.065*math.cos(b);dz=.065*math.sin(b);k=len(verts)
        verts.extend([(px,py,pz),(px+dx-dz*.12,py-.018,pz+dz+dx*.12),(px+dx+dz*.12,py+.008,pz+dz-dx*.12)]);faces.append((k,k+1,k+2));ids.append(r.randrange(3))
    obj=mesh('Wreath foliage',verts,faces,None,c)
    for mat in m['leaf']:obj.data.materials.append(mat)
    for p,i in zip(obj.data.polygons,ids):p.material_index=i
    pts=[(x+radius*math.cos(i*math.tau/44),y-.05,z+radius*math.sin(i*math.tau/44)) for i in range(44)]
    bulb_mesh('Wreath mini LEDs',pts,.012,lamps('WARM_WHITE',10,'Wreath'),c)
    if bow:create_bow(m,(x,y-.09,z-radius+.02),radius/.34)
