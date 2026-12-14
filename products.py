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
    if active('WREATH'):
        col=collection('WREATH');x,y,z=0,-.72,3.04;R=.215
        mark(curve('Galvanized wreath frame',[(x+.182*math.cos(i*math.tau/120),y,z+.182*math.sin(i*math.tau/120)) for i in range(121)],.008,nickel,col),'WREATH')
        for i in range(320):
            a=i*math.tau/320;rad=rng.uniform(.12,.26);p=Vector((x+rad*math.cos(a),y+rng.uniform(-.040,.040),z+rad*math.sin(a)));tip=p+Vector((.052*math.cos(a+rng.uniform(-.4,.4)),-.022,.052*math.sin(a+rng.uniform(-.4,.4))));mark(rod('PVC tip',p,tip,.012+rng.random()*.004,m['leaf'][i%3],col,6),'WREATH')
        # inner foliage for fuller, more realistic wreath volume
        for i in range(110):
            a=i*math.tau/110;rad=rng.uniform(.08,.16);p=Vector((x+rad*math.cos(a),y+rng.uniform(-.028,.028),z+rad*math.sin(a)));tip=p+Vector((.030*math.cos(a),-.015,.030*math.sin(a)));mark(rod('Inner PVC tip',p,tip,.010,m['leaf'][(i+1)%3],col,6),'WREATH')
        pts=[(x+R*math.cos(i*math.tau/50),y-.07,z+R*math.sin(i*math.tau/50)) for i in range(50)];mark(bulb_mesh('50 wreath LEDs',pts,.005,[warm],col),'WREATH','EMITTER')
    if active('BOW'):
        col=collection('BOW');x,y,z=0,-.82,3.25
        for side in (-1,1):
            for upper in (-1,1):
                pts=[(x,y,z),(x+side*.105,y-.035,z+upper*.065),(x+side*.15,y,z+upper*.025),(x+side*.07,y+.018,z),(x,y,z)]
                mark(curve('Nylon ribbon loop',pts,.026,m['red'],col),'BOW');mark(curve('Gold ribbon edge',[(a,b-.018,c+.018) for a,b,c in pts],.003,gold,col),'BOW')
            mark(mesh('Ribbon tail',[(x+side*.01,y,z),(x+side*.055,y,z),(x+side*.10,y-.03,z-.17),(x+side*.055,y-.035,z-.14),(x+side*.025,y-.02,z-.18)],[(0,1,2,3,4)],m['red'],col),'BOW')
        mark(sphere('Bow knot',(x,y-.03,z),(.035,.026,.04),m['red'],col),'BOW')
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
