"""Product geometry and supplied catalog metadata; not certification verification."""
import math, random
from mathutils import Vector
from utils import collection,mesh,box,rod,sphere,curve,light
from materials.library import material
from reference_scene import PALETTES,tag
from lighting.holiday_landscape import bulb_mesh

SPECS={
'C9':{'product':'C-9 LED Premium Bulbs','base':'E17 nickel','lens':'diamond-cut polystyrene','technology':'SMD','kelvin':3000,'lumens':37,'voltage':120,'dimmable':True,'watts':.65,'diodes':3,'life_hours':60000,'rating':'Indoor / Outdoor'},
'WREATH':{'product':'24 inch Sequoia Fir Wreath','outer_diameter_in':24,'frame_diameter_in':14,'inner_diameter_in':6,'tips':200,'lights':50,'weight_lb':6,'rating':'Indoor / Outdoor','frame':'galvanized wire','material':'2-ply PVC'},
'BOW':{'product':'12 inch Nylon Red Bow','width_in':12,'color':'Red / Gold Trim','material':'3D nylon','loops':4},
'GROUND_STAKE':{'product':'Ground Stake Lights','maximum_run_ft':50,'bulb':'C9 LED','stake':'Heavy Duty Offset','compatible':'C7, C9'},
'MINI':{'product':'5mm Mini Lights (15)','sets':15,'length_ft':17,'spacing_in':4,'wire':'20 gauge green','rating':'IP67 WeatherPRO Commercial','voltage':120,'kelvin':3000,'life_hours':100000,'maximum_end_to_end_watts':432},
'BURST':{'product':'Light Bursts (6)','quantity':6,'height_in':36,'leds':140,'twinkle_fraction':.2,'lead_wire_in':120,'voltage':'Low voltage transformer'}}

def install_products(cfg,m,lines,shrubs,active):
    palette=PALETTES[cfg.COLOR_THEME];rng=random.Random(cfg.SEED); mats=[material('Product LED '+str(i),rgb,.22,emission=cfg.EMISSION) for i,rgb in enumerate(palette)]; mini_mats=[material('Mini LED '+str(i),rgb,.20,emission=cfg.EMISSION*1.45) for i,rgb in enumerate(palette)]; burst_mats=[material('Burst LED '+str(i),rgb,.18,emission=cfg.EMISSION*1.75) for i,rgb in enumerate(palette)]; frond_mats=[material('Frond LED '+str(i),rgb,.18,emission=cfg.EMISSION*1.35) for i,rgb in enumerate(PALETTES['MULTICOLOR'])]; green_mats=[material('Palm frond green '+str(i),rgb,.18,emission=cfg.EMISSION*1.4) for i,rgb in enumerate(PALETTES['MULTICOLOR'] if cfg.COLOR_THEME=='MULTICOLOR' else PALETTES['WARM_WHITE'])];warm=material('Wreath warm LEDs',(1,.72,.4),.2,emission=cfg.EMISSION*1.25); gold=material('Gold trim',(.7,.43,.07),.38,.65);nickel=material('Nickel',(.45,.48,.5),.25,.8)
    def mark(o,g,role='GEOMETRY',fid=None):
        tag(o,g,role,fid);o['flp_product']=SPECS[g]['product'];return o
    def c9(p,g,i,col):
        x,y,z=p;fid=f'{g}_{i:04d}';rgb=palette[(i//3)%len(palette)];mat=mats[(i//3)%len(mats)]
        # 12-sided alternating ring lens, tapered tip, upright E17 socket.
        mark(rod(fid+' socket',(x,y,z),(x,y,z+.030),.014,m['socket'],col),g,fid=fid)
        mark(rod(fid+' nickel base',(x,y,z+.030),(x,y,z+.041),.009,nickel,col),g,fid=fid)
        vs=[];fs=[];rings=[(.040,.011),(.053,.015),(.068,.018),(.084,.016),(.100,.010),(.107,.001)]
        for j,(hh,rr) in enumerate(rings):
            for k in range(12):
                a=(k+.5*(j%2))*math.tau/12;vs.append((x+rr*math.cos(a),y+rr*math.sin(a),z+hh))
        for j in range(len(rings)-1):
            for k in range(12):
                a=j*12+k;b=j*12+(k+1)%12;fs.extend([(a,b,b+12),(a,b+12,a+12)])
        o=mark(mesh(fid+' faceted lens',vs,fs,mat,col),g,'EMITTER',fid);o['flp_default_emission']=cfg.EMISSION
        if cfg.REAL_C9_LIGHTS:mark(light(fid+' reflection','POINT',(x,y-.045,z+.082),None,cfg.C9_RENDER_POWER,rgb,col,.040),g,'LIGHT',fid)
    def run(g,paths):
        col=collection(g);i=0
        for a,b in paths:
            a,b=Vector(a),Vector(b);d=b-a;n=int(d.length/(cfg.C9_SPACING_IN*.0254));direction=d.normalized();start=(d.length-n*cfg.C9_SPACING_IN*.0254)/2
            for j in range(n+1):
                p=a+direction*(start+j*cfg.C9_SPACING_IN*.0254);i+=1
                if g=='GROUND_STAKE':mark(rod('Offset stake',p-Vector((0,0,.12)),p+Vector((0,0,.005)),.007,m['socket'],col),g,fid=f'{g}_{i:04d}')
                c9(p,g,i,col)
            mark(curve(g+' wire',[a,b],.003,m['wire'],col),g)
    if active('C9'):run('C9',lines)
    if active('GROUND_STAKE'):
        # Match actual paving rectangles: driveway x=-7.8..-.95, y=-10..0;
        # walkway x=-.95..1.05, y=-5.2...5. Mulch x=1.3..7.9, y=-3.3..-.1.
        # Offset stakes sit just outside the hardscape. No diagonal across lawn.
        run('GROUND_STAKE', [((-7.90,-9.8,.10),(-7.90,-.30,.10)),
            ((-.85,-9.8,.10),(-.85,-5.30,.10)),
            ((-.85,-5.30,.10),(1.15,-5.30,.10)),
            ((1.15,-5.30,.10),(1.15,-.20,.10)),
            ((1.30,-3.40,.10),(7.99,-3.40,.10)),
            ((7.99,-3.40,.10),(7.99,-.20,.10))])
    # Use an independent RNG and keep the original downstream random sequence.
    wreath_rng=random.Random(cfg.SEED+24050)
    x,y,z=0,-.72,3.04
    if active('WREATH'):
        col=collection('WREATH'); fid='WREATH_0001'
        # Open wire-frame wreath: no solid torus or visible green filler.
        center=Vector((x,y,z)); v=[]; f=[]; ids=[]
        greens=[material('Sequoia needle '+str(i),c,.79) for i,c in enumerate([
            (.025,.095,.018),(.038,.145,.026),(.065,.205,.035),(.10,.265,.055)])]
        def needle(base,tip,width,mi):
            d=tip-base
            if d.length<1e-6:return
            d.normalize();u=d.cross(Vector((0,1,0)))
            if u.length<1e-6:u=d.cross(Vector((1,0,0)))
            u.normalize();w=d.cross(u).normalized();mid=base.lerp(tip,.30);k=len(v)
            v.extend([base,mid+u*width,mid+w*width*.48,mid-u*width,mid-w*width*.48,tip])
            for j in range(4):
                aa=k+1+j;bb=k+1+(j+1)%4
                f.extend([(k,bb,aa),(aa,bb,k+5)]);ids.extend([mi,mi])
        def clipped(p):
            delta=Vector((p.x-x,0,p.z-z));r=delta.length
            if r<.0762 or r>.3048:
                p=Vector((x,p.y,z))+delta.normalized()*max(.0762,min(.3048,r))
            return p
        # 40 angular stations, five staggered sprays per station.
        # Cross-section layers fill the front, outer and inner edges with
        # actual overlapping evergreen foliage, including the silhouette.
        for i in range(200):
            layer=i%5; station=i//5
            a=math.tau*(station+layer*.20)/40+wreath_rng.uniform(-.028,.028)
            radial=Vector((math.cos(a),0,math.sin(a)))
            tang=Vector((-math.sin(a),0,math.cos(a)))
            forward=Vector((0,-1,0))
            # (base radius, front depth, radial direction, forward direction)
            rr,depth,dr,df=[(.188,.008,1,.25),(.186,.018,-1,.25),(.165,.026,-.50,.87),(.215,.020,.57,.81),(.190,-.018,.18,.94)][layer]
            base=center+radial*(rr+wreath_rng.uniform(-.009,.009))+forward*depth
            direction=(radial*dr+forward*df+tang*wreath_rng.uniform(.22,.50)).normalized()
            length=wreath_rng.uniform(.078,.105)
            end=clipped(base+direction*length)
            needle(base,end,.0025,0)
            u=direction.cross(tang).normalized(); w=direction.cross(u).normalized()
            # Dense needles around every stem, with irregular lengths and twist.
            for j in range(30):
                t=.10+.84*(j//3)/9
                stem=base.lerp(end,t)
                phi=j*2.399963+wreath_rng.uniform(-.22,.22)
                spread=u*math.cos(phi)+w*math.sin(phi)
                nd=(direction*.55+spread*.83).normalized()
                tip=clipped(stem+nd*wreath_rng.uniform(.027,.044)*(1-.42*t))
                needle(stem,tip,wreath_rng.uniform(.0015,.0027),wreath_rng.choices(range(4),[2,5,5,2])[0])
        foliage=mark(mesh('Sequoia fir 200 dense branch sprays',v,f,None,col),'WREATH',fid=fid)
        for mat in greens:foliage.data.materials.append(mat)
        for face,mi in zip(foliage.data.polygons,ids):face.material_index=mi
        # Separate visible LED mesh, placed ahead of the foliage surface.
        pts=[]
        for i in range(50):
            a=math.tau*(i+wreath_rng.uniform(-.30,.30))/50
            rr=wreath_rng.uniform(.137,.257)
            pts.append((x+rr*math.cos(a),y-wreath_rng.uniform(.125,.145),z+rr*math.sin(a)))
        mark(bulb_mesh('50 wreath LEDs',pts,.006,[warm],col),'WREATH','EMITTER',fid)
        # Preserve downstream randomness from V5's previous wreath generation.
        for _ in range(320*5+110*2):rng.random()
    if active('BOW'):
        col=collection('BOW');fid='BOW_0001';bx,by,bz=x,y-.152,z+.222
        red=material('Nylon ribbon red',(.48,.008,.018),.68)
        # Ribbon is a flat, thickened fabric strip with gold on both long edges.
        def ribbon(name,centers,widths):
            verts=[];faces=[];mi=[]
            for j,(p,width) in enumerate(zip(centers,widths)):
                d=centers[min(j+1,len(centers)-1)]-centers[max(0,j-1)]
                lateral=Vector((-d.z,0,d.x))
                if lateral.length<1e-8:lateral=Vector((1,0,0))
                lateral.normalize()
                # Four across-width vertices create narrow integral gold borders.
                for u in (-.5,-.44,.44,.5):
                    q=p+lateral*(width*u)+Vector((0,-.003*(1-4*u*u),0))
                    verts.append(q)
            for j in range(len(centers)-1):
                for k in range(3):
                    a=j*4+k;faces.append((a,a+1,a+5,a+4));mi.append(1 if k!=1 else 0)
            # Solidify gives the fabric two visible sides and a thin physical edge.
            o=mark(mesh(name,verts,faces,None,col),'BOW',fid=fid)
            o.data.materials.append(red);o.data.materials.append(gold)
            for face,k in zip(o.data.polygons,mi):face.material_index=k
            mod=o.modifiers.new('Nylon fabric thickness','SOLIDIFY');mod.thickness=.0012
            return o
        # Four full folded loops, two per side, pinched into the center knot.
        for side in (-1,1):
            for upper in (-1,1):
                centers=[];widths=[]
                for j in range(33):
                    t=j/32;s=math.sin(math.pi*t)
                    centers.append(Vector((bx+side*.142*s,by-.010-.025*s-.032*math.sin(math.tau*t),bz+upper*.068*s+.034*math.sin(math.tau*t))))
                    widths.append(.018+.036*s**.65)
                ribbon('Folded nylon bow loop',centers,widths)
        # Flowing tapered tails follow the upper sides of the wreath, not the door.
        for side in (-1,1):
            centers=[];widths=[]
            for j in range(21):
                t=j/20
                centers.append(Vector((bx+side*(.022+.095*t+.013*math.sin(math.pi*t)),by-.012-.019*math.sin(math.pi*t),bz-.014-.155*t)))
                widths.append(.030+.020*math.sin(math.pi*t/2))
            ribbon('Draped gold edged ribbon tail',centers,widths)
        ribbon('Gathered nylon center wrap',[Vector((bx,by-.040-.012*math.sin(math.pi*j/8),bz-.025+.050*j/8)) for j in range(9)],[.036+.009*math.sin(math.pi*j/8) for j in range(9)])
    if active('MINI'):
        col=collection('MINI'); # 15 sets, 51 lamps per 17 ft nominal run, 4 inch pitch
        for i in range(15):
            x,y,z,r=shrubs[i%len(shrubs)];pts=[]
            count=68 if i < 8 else 51
            for j in range(count):
                a=j*.1016/max(r,.15)+i*1.8;u=-.72+1.72*j/max(count-1,1);q=math.sqrt(max(0,1-u*u));pts.append((x+(r+.025)*q*math.cos(a),y+(r+.025)*q*math.sin(a),z+z*u+.02))
            mark(curve('Mini string wire '+str(i+1),pts,.0015,m['wire'],col),'MINI',fid=f'MINI_{i+1:02d}');mark(bulb_mesh('5mm string '+str(i+1),pts,.0065,mini_mats,col),'MINI','EMITTER',f'MINI_{i+1:02d}')
    if active('BURST'):
        col=collection('BURST')
        for i,(x,y) in enumerate([(2.2,-2.8),(3.7,-3.0),(5.2,-2.95),(7.0,-2.35),(-8.05,-1.55),(6.85,-1.05)]):
            fid=f'BURST_{i+1:02d}';steady=[];twinkle=[]
            for j in range(14):
                a=j*math.tau/14;h=.78+.24*rng.random();pts=[]
                for k in range(11):
                    t=k/10;pts.append((x+.34*t*t*math.cos(a),y+.34*t*t*math.sin(a),.025+h*t))
                mark(curve('Brown burst branch',pts,.004,m['bark'],col),'BURST',fid=fid)
                for k,p in enumerate(pts[1:]):(twinkle if (j*10+k)%5==0 else steady).append(p)
            for role,pts in [('STEADY',steady),('TWINKLE',twinkle)]:
                o=mark(bulb_mesh(fid+' '+role,pts,.008,burst_mats,col),'BURST','EMITTER',fid);o['flp_twinkle']=role=='TWINKLE'
            mark(rod('Burst stake',(x,y,-.12),(x,y,.12),.008,m['socket'],col),'BURST',fid=fid)
