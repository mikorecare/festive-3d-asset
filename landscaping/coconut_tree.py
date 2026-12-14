import math,random
from mathutils import Vector
from utils import rod,mesh,sphere,collection

def create_coconut(m,location=(-.65,-3.25,0),height=2.9,seed=41,holiday=False,cfg=None):
    c=collection('Coconut palm'); r=random.Random(seed); base=Vector(location)
    def center(t): return base+Vector((.25*t*t,.12*t*t,height*t))
    for i in range(28):
        a=center(i/28); b=center((i+1)/28); rod('Trunk segment',a,b,.105-.035*i/28,m['bark'],c,12)
    if holiday:
        from materials.library import material
        from lighting.holiday_landscape import bulb_mesh
        from utils import curve,light
        from reference_scene import tag
        tc=collection('Palm trunk holiday');fc=collection('Palm frond holiday')
        warm=material('Palm trunk warm white',(1,.72,.40),.25,emission=cfg.EMISSION*1.5)
        green=material('Palm frond green',(.035,1,.055),.25,emission=cfg.EMISSION*1.6)
        fid=f'PALM_{seed}'
        turns=height/.075; count=max(2,int(turns*9)); points=[]
        for i in range(count+1):
            t=i/count; a=t*turns*math.tau; radius=.12-.035*t
            points.append(center(t)+Vector((radius*math.cos(a),radius*math.sin(a),0)))
        tag(curve(fid+' trunk wire',points,.0018,m['wire'],tc),'PALM_TRUNK','GEOMETRY',fid)
        tag(bulb_mesh(fid+' trunk LEDs',points,.008,[warm],tc),'PALM_TRUNK','EMITTER',fid)
        for side in (-1,1):
            tag(light(fid+' crown green wash','SPOT',base+Vector((side*.55,-.45,.16)),center(1),22,(.035,1,.08),fc,.08,65),'PALM_FROND','LIGHT',fid)
    top=center(1)
    verts=[];faces=[];ids=[]
    for j in range(12):
        ang=j*math.tau/12+r.uniform(-.15,.15); direction=Vector((math.cos(ang),math.sin(ang),0)); side=Vector((-direction.y,direction.x,0)); length=r.uniform(1.15,1.65)
        def point(t):return top+direction*(length*t)+Vector((0,0,.54*math.sin(math.pi*t)-.45*t*t))
        if holiday:
            pts=[point(i/15)+Vector((0,0,.018)) for i in range(16)]
            tag(curve(fid+' frond wire',pts,.0014,m['wire'],fc),'PALM_FROND','GEOMETRY',fid)
            tag(bulb_mesh(fid+' frond LEDs',pts,.007,[green],fc),'PALM_FROND','EMITTER',fid)
        for i in range(12):rod('Frond midrib',point(i/12),point((i+1)/12),.012*(1-i/15),m['leaf'][1],c,6)
        for i in range(1,22):
            t=i/23; p=point(t); width=.34*math.sin(math.pi*t)**.7
            for sign in (-1,1):
                tip=p+side*(sign*width)+direction*.17+Vector((0,0,-.13)); mid=(p+tip)/2+Vector((0,0,.045));k=len(verts)
                verts.extend([p,mid-direction*.036,tip,mid+direction*.036,mid+Vector((0,0,.025))]);faces.extend([(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)]);ids.extend([r.randrange(3)]*4)
    obj=mesh('Palm leaflets',verts,faces,None,c)
    for mat in m['leaf']:obj.data.materials.append(mat)
    for p,i in zip(obj.data.polygons,ids):p.material_index=i
    for i in range(4):
        a=i*math.tau/4; sphere('Coconut',top+Vector((.13*math.cos(a),.13*math.sin(a),-.13)),(.10,.085,.12),m['bark'],c)
