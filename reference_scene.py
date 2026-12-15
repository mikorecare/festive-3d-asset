"""Reference-inspired Florida facade. Coordinates in meters, front faces -Y."""
import math, random, bpy
from mathutils import Vector
from utils import box, mesh, collection, sphere, rod, light, curve
from materials.library import material, build
from lighting.holiday_landscape import bulb_mesh

PALETTES={'WARM_WHITE':[(1,.72,.40)],'PURE_WHITE':[(1,1,1)],'CHAMPAGNE':[(1,.83,.58)],'CANDY_CANE':[(1,.015,.01),(1,1,1)],'MULTICOLOR':[(1,.02,.01),(.025,.16,1),(1,.65,.015),(.035,1,.035)]}
MODES={'NONE':[], 'HOLIDAY':['C9','GROUND_STAKE','WREATH','BOW','MINI','BURST','PALM_TRUNK','PALM_FROND','EVERYDAY'], 'EVERYDAY':['EVERYDAY'], 'LANDSCAPE':['EVERYDAY'], 'PERMANENT':['PERMANENT'], 'FULL_SHOWCASE':['C9','GROUND_STAKE','WREATH','BOW','MINI','BURST','PALM_TRUNK','PALM_FROND','EVERYDAY','PERMANENT']}

def tag(o,g,role='GEOMETRY',fid=None):
    o['flp_group']=g;o['flp_role']=role;o['flp_id']=o.name;o['flp_controllable']=g!='BASE';o['flp_holiday']=g in {'C9','GROUND_STAKE','WREATH','BOW','MINI','BURST','PALM_TRUNK','PALM_FROND'}
    if fid:o['flp_fixture_id']=fid
    return o

def build_scene(cfg,all_systems=False):
    rng=random.Random(cfg.SEED); m=build(); enabled=set(MODES[cfg.SCENE_STYLE]); active=lambda g: all_systems or g in enabled
    c=collection('Architecture'); stu=material('Cool gray stucco',(.42,.44,.46),texture=(65,.24,.012)); trim=material('Ivory trim',(.83,.82,.76)); roof=material('Charcoal shingles',(.08,.085,.095),texture=(180,.11,.004)); stone=material('Stacked charcoal stone',(.13,.14,.15),texture=(22,.16,.010)); garage=material('Graphite garage',(.12,.135,.15)); black=m['metal']; glass=material('Warm window',(.92,.63,.28),.24,emission=1.2)
    def B(n,loc,size,mat,bevel=0):return box(n,loc,size,mat,c,bevel)
    # Garage left, recessed central entrance, large picture window right.
    B('Garage wing',(-4.3,3,1.55),(6.8,6,3.1),stu);B('Living wing',(4.4,3,1.55),(6.2,6,3.1),stu);B('Central entry rear',(0,3.8,2.05),(2.8,4.4,4.1),stu)
    def hip(n,x0,x1,y0,y1,z,h):
        mid=(x0+x1)/2; ridge=(x1-x0)*.16; yy=(y0+y1)/2
        v=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(mid-ridge,yy,z+h),(mid+ridge,yy,z+h)]
        mesh(n,v,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],roof,c)
        # overlapping shingle courses on front slope, individually colored strips
        for j in range(1,22):
            t=j/22; a=Vector(v[0]).lerp(Vector(v[4]),t); b=Vector(v[1]).lerp(Vector(v[5]),t)
            aa=a+Vector((((j%2)*0.06)-0.03,0,0)); bb=b+Vector((((j%2)*0.06)-0.03,0,0))
            rod(n+' shingle course',aa,bb,.007,roof,c,6)
        B(n+' fascia',((x0+x1)/2,y0+.015,z-.09),(x1-x0,.15,.19),trim,.012)
        return ((x0,y0-.075,z+.015),(x1,y0-.075,z+.015))
    hip('Main high hip',-5.6,5.8,.65,6.5,3.45,2.25)
    lines=[hip('Garage hip',-8,-.65,-.42,6.3,3.28,1.85),hip('Living hip',.95,7.8,-.42,6.3,3.28,1.65),hip('Entry hip',-1.75,1.75,-.65,3.9,4.42,.82)]
    # Door and garage details
    B('Garage cream surround',(-4.3,-.07,1.45),(5.95,.18,2.75),trim,.025);B('Garage sectional door',(-4.3,-.19,1.42),(5.55,.12,2.52),garage,.015)
    for j in range(4):
        for i in range(8):
            x=-4.3+(i-3.5)*.68;z=.47+j*.62; B('Raised garage panel',(x,-.265,z),(.61,.035,.49),garage,.035)
    for x in (-1.25,1.25):
        B('Entry stone pillar',(x,-.27,1.95),(.47,.65,3.9),stone)
        for j in range(19):
            for k in range(2):B('Stacked stone',(x+(k-.5)*.21,-.61,.105+j*.2),(.20,.06,.175),material('Stone variation '+str((j+k)%4),(.11+.025*((j+k)%4),.12+.025*((j+k)%4),.13+.025*((j+k)%4))),.008)
    # Open doorway: fixed jambs and header, no solid panel behind the leaves.
    for x in (-.875,.875):
        B('Entry door jamb',(x,.46,1.42),(.10,.15,2.70),black,.008)
    B('Entry door header',(0,.46,2.72),(1.85,.15,.10),black,.008)
    B('Entry threshold',(0,.46,.105),(1.85,.26,.05),trim,.006)
    B('Recess floor',(0,1.04,.035),(1.9,1.08,.07),trim)
    for side, x in (('LEFT',-.43),('RIGHT',.43)):
        sign = -1 if side == 'LEFT' else 1
        hinge = bpy.data.objects.new('FLP_DOOR_'+side+'_HINGE',None)
        c.objects.link(hinge)
        hinge.location=(sign*.815,.35,.205)
        hinge.empty_display_type='PLAIN_AXES'; hinge.empty_display_size=.18
        tag(hinge,'BASE','DOOR_HINGE')
        hinge['flp_door_id']=side
        hinge['flp_open_angle_deg']=-sign*85.0
        hinge['flp_closed_angle_deg']=0.0
        hinge['flp_rotation_axis_gltf']='Y'
        hinge['flp_controllable']=True
        parts=[B('Double glass door '+side,(x,.35,1.43),(.77,.08,2.45),glass,.01),
               B('Door vertical rail '+side,(x,.29,1.43),(.045,.04,2.45),black),
               B('Door handle '+side,(x*.26,.23,1.25),(.035,.06,.34),m['metal'])]
        bpy.context.view_layer.update()
        for part in parts:
            world=part.matrix_world.copy()
            part.parent=hinge
            part.matrix_world=world
            tag(part,'BASE','DOOR_PANEL')
            part['flp_door_id']=side
    pts=[(1.12*math.cos(math.pi*i/32),-.65,2.75+.64*math.sin(math.pi*i/32)) for i in range(33)];curve('Entry arch trim',pts,.085,trim,c)
    B('Picture window surround',(4.4,-.08,1.72),(4.65,.16,2.15),trim,.02);B('Picture window frame',(4.4,-.18,1.72),(4.37,.12,1.9),black)
    for i in range(4):
        for j in range(3):B('Warm window pane',(4.4+(i-1.5)*1.05,-.26,1.72+(j-1)*.60),(.99,.035,.54),glass)
    for x in (-7.55,7.45):
        B('Stone base pier',(x,-.12,.4),(.47,.45,.8),stone)
    # brick driveway and path, lawn on right, curved planting island
    h=collection('Hardscape'); pavers=[material('Brick '+str(i),v,.87,texture=(32,.4,.015)) for i,v in enumerate([(.29,.16,.09),(.40,.24,.15),(.23,.18,.15),(.48,.29,.19)])]
    zones=[(-7.8,-.95,-10,0),(-.95,1.05,-5.2,.5)]
    for ix,(x0,x1,y0,y1) in enumerate(zones):
        box('Paving base',((x0+x1)/2,(y0+y1)/2,.035),(x1-x0,y1-y0,.07),m['soil'],h); v=[];f=[];ids=[];y=y0;row=0
        while y<y1-.02:
            x=x0-.12*(row%2)
            while x<x1-.02:
                a=max(x,x0)+.004;b=min(x+.24,x1)-.004;d=min(y+.12,y1)-.004
                if b>a and d>y+.004:
                    k=len(v);v.extend([(a,y+.004,.08),(b,y+.004,.08),(b,d,.08),(a,d,.08)]);f.append((k,k+1,k+2,k+3));ids.append(rng.randrange(4))
                x+=.24
            y+=.12;row+=1
        o=mesh('Brick pavers '+str(ix),v,f,None,h)
        for mat in pavers:o.data.materials.append(mat)
        for p,i in zip(o.data.polygons,ids):p.material_index=i
    g=collection('Grass');box('Site ground',(0,0,-.12),(45,45,.22),m['lawn'],g);v=[];f=[];ids=[]
    for _ in range(cfg.GRASS_BLADES):
        x=rng.uniform(-9,9);y=rng.uniform(-10,-.5)
        if any(a<=x<=b and d<=y<=e for a,b,d,e in zones) or (x>1.2 and y>-3.4):continue
        a=rng.random()*math.tau; k=len(v);w=.014;v.extend([(x-w*math.cos(a),y-w*math.sin(a),0),(x+w*math.cos(a),y+w*math.sin(a),0),(x+.03*math.sin(a),y,.06+rng.random()*.05)]);f.append((k,k+1,k+2));ids.append(rng.randrange(4))
    o=mesh('Lawn blades',v,f,None,g)
    for mat in m['grass']:o.data.materials.append(mat)
    for p,i in zip(o.data.polygons,ids):p.material_index=i
    garden=collection('Florida planting beds');box('Mulch island',(4.6,-1.7,.025),(6.6,3.2,.05),m['soil'],garden)
    shrubs=[(2,-1.15,.40,.46),(3,-2.5,.33,.43),(4.5,-2.6,.38,.5),(6.35,-2.25,.4,.58),(7,-1.1,.5,.55),(5.8,-1.1,.85,.7),(-8.1,-.8,.35,.4)]
    for ix,(x,y,z,r) in enumerate(shrubs):
        sphere('Shrub core '+str(ix),(x,y,z),(r,r,z),m['leaf'][0],garden,16,12)
        v=[];f=[];ids=[]
        for j in range(800):
            a=rng.random()*math.tau;u=rng.uniform(-.8,1);q=math.sqrt(1-u*u);px=x+r*q*math.cos(a);py=y+r*q*math.sin(a);pz=z+z*u;k=len(v);v.extend([(px-.04,py,pz),(px,py+.06,pz+.035),(px+.04,py,pz),(px,py-.035,pz+.02)]);f.append((k,k+1,k+2,k+3));ids.append(rng.randrange(3))
        o=mesh('Shrub foliage '+str(ix),v,f,None,garden)
        for mat in m['leaf']:o.data.materials.append(mat)
        for p,i in zip(o.data.polygons,ids):p.material_index=i
    # Florida accent plants, pointed agave leaves.
    for x,y in [(2.6,-1.9),(4,-1.3),(7.1,-2.7)]:
        for j in range(13):
            a=j*math.tau/13;d=Vector((math.cos(a),math.sin(a),0));s=Vector((-d.y,d.x,0));base=Vector((x,y,.12));mid=base+d*.28+Vector((0,0,.35));tip=base+d*.57+Vector((0,0,.45));mesh('Agave leaf',[base,mid+s*.075,tip,mid-s*.075],[(0,1,2,3)],m['leaf'][1],garden)
    from landscaping.coconut_tree import create_coconut
    palms=[(-8.5,-2.2,2.5),(7.7,-.9,2.8)]
    for x,y,hh in palms:create_coconut(m,(x,y,0),hh,cfg.SEED+int(hh*10),holiday=active('MINI'),cfg=cfg)
    # Product assets are implemented in their own module.
    from products import install_products
    install_products(cfg,m,lines,shrubs,active)
    if active('EVERYDAY'):
        lc=collection('Everyday lighting')
        for x in (-7.45,-1.05,1.55):
            tag(box('Wall lantern',(x,-.29,2.10),(.15,.17,.30),black,lc,.02),'EVERYDAY');tag(light('Wall lantern glow','POINT',(x,-.48,2.10),None,32,(1,.76,.45),lc,.09),'EVERYDAY','LIGHT')
        for x,y,z,r in shrubs:
            tag(light('Landscape accent','SPOT',(x,y-.6,.13),(x,y,z),7,(1,.75,.45),lc,.04,55),'EVERYDAY','LIGHT')
    if active('PERMANENT'):
        from lighting.permanent_lights import create_permanent
        create_permanent(lines,m,12,'WARM_WHITE',1)
        for o in collection('Permanent puck lights').objects:tag(o,'PERMANENT','LIGHT' if o.type=='LIGHT' else 'EMITTER' if 'puck' in o.name.lower() else 'GEOMETRY')
    for col in bpy.context.scene.collection.children:
        if col.name.startswith('FLP | '):
            for o in col.objects:
                if 'flp_group' not in o:tag(o,'BASE')
    return enabled
