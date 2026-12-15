"""Festivo: procedural, articulated mascot, Blender Z-up, front -Y."""
import math
import bpy
from mathutils import Vector

PI = math.pi
PREFIX = 'Festivo_'

def material(name, hex_color, roughness=.3, metallic=0., coat=.2):
    # Convert sRGB brand swatches to Blender linear RGB.
    rgb = [int(hex_color[i:i+2], 16)/255 for i in (0,2,4)]
    rgb = [c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in rgb]
    m = bpy.data.materials.new(PREFIX+name)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*rgb,1)
    p.inputs['Roughness'].default_value = roughness
    p.inputs['Metallic'].default_value = metallic
    if 'Coat Weight' in p.inputs: p.inputs['Coat Weight'].default_value = coat
    m.diffuse_color = (*rgb,1)
    return m

class Builder:
    def __init__(self, collection):
        self.c = collection
        self.controls = {}
        self.mat = {k: material(k,*v) for k,v in {
            'orange':('FFA000',.23,0,.42), 'amber':('F49321',.27,0,.35),
            'navy':('123E62',.24,.48,.35), 'navy_dark':('09243C',.28,.35,.2),
            'white':('FFF9EE',.34,0,.16), 'sole':('E9E3D9',.48,0,.05),
            'stitch':('C8C0B3',.5,0,0), 'black':('130C10',.28,0,.1),
            'brow':('54230E',.31,0,.2), 'iris':('087BC4',.25,0,.3),
            'iris_dark':('06345E',.28,0,.2), 'iris_light':('3BA8E5',.3,0,.1),
            'tongue':('EF3846',.32,0,.25), 'teeth':('FFFDF3',.3,0,.2),
        }.items()}
    def link(self,o,parent,loc):
        for c in list(o.users_collection): c.objects.unlink(o)
        self.c.objects.link(o)
        o.parent=parent
        o.location=loc
        return o
    def pivot(self,name,parent=None,loc=(0,0,0),rot=(0,0,0)):
        o=bpy.data.objects.new(PREFIX+name,None)
        self.c.objects.link(o); o.parent=parent; o.location=loc
        o.rotation_mode='XYZ'; o.rotation_euler=rot
        o.empty_display_type='PLAIN_AXES'; o.empty_display_size=.06
        o['festivo_control']=name; self.controls[name]=o
        return o
    def mesh(self,name,verts,faces,parent,loc=(0,0,0),mat='orange',smooth=True):
        mesh=bpy.data.meshes.new(PREFIX+name); mesh.from_pydata(verts,[],faces); mesh.update()
        o=bpy.data.objects.new(PREFIX+name,mesh); self.c.objects.link(o)
        o.parent=parent; o.location=loc; mesh.materials.append(self.mat[mat])
        for p in mesh.polygons: p.use_smooth=smooth
        return o
    def ball(self,name,parent,loc,scale,mat='orange',rot=None,seg=24,rings=16):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,radius=1)
        o=bpy.context.object; o.name=PREFIX+name; self.link(o,parent,loc)
        o.scale=scale
        if rot is not None: o.rotation_euler=rot
        o.data.materials.append(self.mat[mat])
        for p in o.data.polygons: p.use_smooth=True
        return o
    def tube(self,name,parent,points,radii,mat='orange',sides=12):
        # Variable-radius tube with round cross section. Local coordinates.
        pts=[Vector(p) for p in points]; vs=[]; fs=[]
        for i,p in enumerate(pts):
            d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; d.normalize()
            ref=Vector((0,1,0))
            if abs(d.dot(ref))>.95: ref=Vector((1,0,0))
            u=d.cross(ref).normalized(); v=d.cross(u).normalized()
            for j in range(sides):
                a=2*PI*j/sides; vs.append(tuple(p+radii[i]*(u*math.cos(a)+v*math.sin(a))))
        for i in range(len(pts)-1):
            for j in range(sides):
                a=i*sides+j; b=i*sides+(j+1)%sides
                fs.append((a,b,b+sides,a+sides))
        fs.append(tuple(reversed(range(sides)))); fs.append(tuple((len(pts)-1)*sides+j for j in range(sides)))
        return self.mesh(name,vs,fs,parent,mat=mat)
    def capsule(self,name,parent,a,b,r,mat='orange'):
        a,b=Vector(a),Vector(b); d=b-a
        # Smooth capsule surface, with rounded ends and straight central shaft.
        length=d.length; n=8; profile=[]
        for i in range(n+1):
            t=-PI/2+(PI/2)*i/n; profile.append((-length/2+r*math.sin(t),max(.0001,r*math.cos(t))))
        for i in range(n+1):
            t=(PI/2)*i/n; profile.append((length/2+r*math.sin(t),max(.0001,r*math.cos(t))))
        o=self.lathe(name,parent,profile,mat,1,20,False)
        o.location=(a+b)/2; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
        return o
    def lathe(self,name,parent,profile,mat='orange',depth=1,segments=64,subdivide=True):
        # profile is (z,radius), ascending. Catmull-Rom interpolation for bulb.
        if subdivide:
            p=profile; profile=[]
            for i in range(len(p)-1):
                a,b,c,d=[p[max(0,min(len(p)-1,j))] for j in (i-1,i,i+1,i+2)]
                for k in range(6):
                    t=k/6; z=b[0]+(c[0]-b[0])*t
                    r=.5*((2*b[1])+(-a[1]+c[1])*t+(2*a[1]-5*b[1]+4*c[1]-d[1])*t*t+(-a[1]+3*b[1]-3*c[1]+d[1])*t*t*t)
                    profile.append((z,max(.0001,r)))
            profile.append(p[-1])
        vs=[]; fs=[]
        for z,r in profile:
            for j in range(segments):
                a=2*PI*j/segments; vs.append((r*math.cos(a),r*depth*math.sin(a),z))
        for i in range(len(profile)-1):
            for j in range(segments):
                a=i*segments+j; b=i*segments+(j+1)%segments
                fs.append((a,b,b+segments,a+segments))
        fs.append(tuple(reversed(range(segments)))); fs.append(tuple((len(profile)-1)*segments+j for j in range(segments)))
        return self.mesh(name,vs,fs,parent,mat=mat)
    def text(self,name,parent,loc,size,mat,rot=(PI/2,0,0)):
        c=bpy.data.curves.new(PREFIX+name,'FONT'); c.body='FLP'; c.align_x='CENTER'; c.align_y='CENTER'; c.size=size; c.extrude=.0006; c.bevel_depth=.0004
        o=bpy.data.objects.new(PREFIX+name,c); self.c.objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=rot; c.materials.append(self.mat[mat])
        bpy.context.view_layer.update()
        evaluated=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=bpy.data.meshes.new_from_object(evaluated)
        bpy.data.objects.remove(o,do_unlink=True)
        result=bpy.data.objects.new(PREFIX+name,mesh); self.c.objects.link(result)
        result.parent=parent; result.location=loc; result.rotation_euler=rot
        if not mesh.materials: mesh.materials.append(self.mat[mat])
        return result
    def build(self):
        root=self.pivot('Root'); root['festivo_ray_count']=9; root['festivo_asset']='Festivo_V1'; root['festivo_front']='-Y (Blender), +Z (glTF)'
        body=self.pivot('Body',root,(0,0,1.36))
        # Bulb body, relative to waist. Wide head, rounded lower cheeks, narrow neck.
        profile=[(.34,.31),(.39,.39),(.55,.41),(.76,.48),(.98,.62),(1.22,.72),(1.46,.75),(1.69,.70),(1.88,.57),(2.02,.38),(2.10,.15),(2.12,.001)]
        self.lathe('BulbBody',body,profile,'orange',.87)
        # Navy screw cap with four rounded thread ridges and bottom contact.
        self.lathe('SocketCore',body,[(-.18,.15),(-.14,.27),(-.06,.34),(.10,.36),(.28,.40),(.40,.39)],'navy_dark',.92)
        for i in range(4):
            z=-.035+i*.105; r=.34+i*.018
            self.lathe('SocketThread_%02d'%i,body,[(z-.052,r-.035),(z-.043,r),(z,r+.018),(z+.042,r),(z+.052,r-.035)],'navy',.92,48,True)
        self.lathe('SocketCollar',body,[(.34,.37),(.35,.40),(.405,.40),(.42,.37)],'navy',.92)
        # Exactly nine detached, pill-shaped orange rays in the reference pattern.
        for i,deg in enumerate((-120,-90,-60,-30,0,30,60,90,120),1):
            a=math.radians(deg); x,z=math.sin(a),math.cos(a)
            center=Vector((x*.99,-.01,1.39+z*.99)); v=Vector((x,0,z))
            o=self.capsule('Ray_%02d'%i,body,center-v*.11,center+v*.11,.052,'orange'); o['festivo_ray']=i
        # Face. Eye pivots scale vertically for independent blinks.
        for side,sign in [('L',-1),('R',1)]:
            x=sign*.235; eye=self.pivot('Eye_'+side,body,(x,-.595,1.39))
            self.ball('EyeOutline_'+side,eye,(0,0,0),(.177,.083,.227),'brow',seg=32,rings=20)
            self.ball('Sclera_'+side,eye,(0,-.022,.002),(.158,.076,.209),'white',seg=32,rings=20)
            self.ball('IrisRim_'+side,eye,(-sign*.012,-.089,-.025),(.105,.028,.126),'iris_dark')
            self.ball('Iris_'+side,eye,(-sign*.012,-.105,-.025),(.092,.022,.112),'iris')
            # Thin radial iris fibers give a recognizable blue iris in closeups.
            for j in range(24):
                a=2*PI*j/24; cx=-sign*.012; cz=-.025
                self.tube('IrisFiber_%s_%02d'%(side,j),eye,[(cx+.053*math.cos(a),-.127,cz+.064*math.sin(a)),(cx+.083*math.cos(a),-.12,cz+.099*math.sin(a))],[.0025,.001], 'iris_light' if j%3 else 'iris_dark',5)
            self.ball('Pupil_'+side,eye,(-sign*.012,-.126,-.025),(.052,.017,.068),'black')
            self.ball('Catchlight_'+side,eye,(.028-sign*.012,-.144,.021),(.025,.009,.029),'teeth',seg=16,rings=10)
            self.ball('CatchlightSmall_'+side,eye,(-.032-sign*.012,-.143,-.07),(.009,.005,.01),'teeth',seg=12,rings=8)
            brow=self.pivot('Brow_'+side,body,(x,-.52,1.69))
            self.tube('BrowShape_'+side,brow,[(-.155,.055,-.045),(-.12,-.008,.018),(-.065,-.034,.057),(0,-.046,.068),(.065,-.034,.055),(.12,-.008,.019),(.155,.055,-.033)],[.009,.045,.055,.056,.047,.03,.006],'brow',14)
        self.ball('Nose',body,(0,-.635,1.17),(.095,.088,.077),'orange',seg=32,rings=20)
        for sign in (-1,1): self.ball('Cheek_%s'%sign,body,(sign*.27,-.51,1.13),(.16,.075,.082),'orange')
        # Curved smile patch, slightly above front of bulb; separate animated mouth node.
        mouth=self.pivot('Mouth',body,(0,-.535,.98))
        outline=[(-.27,.075),(-.22,.035),(-.14,.005),(0,-.008),(.14,.005),(.22,.035),(.27,.075),(.23,-.04),(.18,-.145),(.10,-.217),(0,-.243),(-.10,-.217),(-.18,-.145),(-.23,-.04)]
        def surface_point(x,z,offset=0):
            height=.98+z
            for i in range(len(profile)-1):
                if profile[i][0]<=height<=profile[i+1][0]:
                    a,b,c,d=[profile[max(0,min(len(profile)-1,j))] for j in (i-1,i,i+1,i+2)]
                    t=(height-b[0])/(c[0]-b[0]); r=.5*((2*b[1])+(-a[1]+c[1])*t+(2*a[1]-5*b[1]+4*c[1]-d[1])*t*t+(-a[1]+3*b[1]-3*c[1]+d[1])*t*t*t)
                    return (x,-.87*math.sqrt(max(.001,r*r-x*x))+.535-.018+offset,z)
            raise ValueError('Mouth lies outside bulb profile')
        def smile_patch(name,outline,mat,depth_offset=0):
            def point(x,z): return surface_point(x,z,depth_offset)
            cx=sum(x for x,z in outline)/len(outline); cz=sum(z for x,z in outline)/len(outline)
            vs=[point(cx,cz)]+[point(x,z) for x,z in outline]; fs=[(0,1+(i+1)%len(outline),1+i) for i in range(len(outline))]
            return self.mesh(name,vs,fs,mouth,mat=mat,smooth=False)
        smile_patch('SmileCavity',outline,'black',-.012)
        smile_patch('UpperTeeth',[(-.226,.042),(-.16,.007),(0,-.008),(.16,.007),(.226,.042),(.195,-.035),(.12,-.064),(0,-.074),(-.12,-.064),(-.195,-.035)],'teeth',-.028)
        self.ball('TongueL',mouth,surface_point(-.048,-.172,-.027),(.084,.024,.052),'tongue',rot=(0,.15,0))
        self.ball('TongueR',mouth,surface_point(.043,-.177,-.027),(.076,.024,.048),'tongue',rot=(0,-.14,0))
        self.tube('LowerLip',mouth,[surface_point(x,z,-.022) for x,z in [(-.265,.07),(-.21,-.08),(-.12,-.211),(0,-.251),(.12,-.211),(.21,-.08),(.265,.07)]],[.005,.014,.022,.024,.022,.014,.005],'amber',12)
        # Articulated limbs: rigid segment hierarchy with overlapping joint geometry.
        for side,s in [('L',-1),('R',1)]:
            shoulder=self.pivot('Shoulder_'+side,body,(s*.46,0,.79),(0,-s*.28,0))
            self.ball('ShoulderJoint_'+side,shoulder,(0,0,0),(.115,.115,.115))
            self.capsule('UpperArm_'+side,shoulder,(0,0,-.045),(0,0,-.39),.083)
            elbow=self.pivot('Elbow_'+side,shoulder,(0,0,-.43))
            self.ball('ElbowJoint_'+side,elbow,(0,0,0),(.086,.086,.086))
            self.capsule('Forearm_'+side,elbow,(0,0,-.03),(0,0,-.36),.079)
            wrist=self.pivot('Wrist_'+side,elbow,(0,0,-.405))
            self.ball('GloveCuff_'+side,wrist,(0,0,-.022),(.13,.115,.07),'white')
            self.ball('GlovePalm_'+side,wrist,(0,-.005,-.14),(.137,.09,.145),'white')
            # Four fingers with two hinge segments each, plus articulated thumb.
            for i in range(4):
                fx=(i-1.5)*.063; length=[.126,.152,.146,.115][i]
                f=self.pivot('Finger_%s_%d_1'%(side,i+1),wrist,(fx,-.004,-.235),(0,(i-1.5)*.07,0))
                self.capsule('FingerBase_%s_%d'%(side,i+1),f,(0,0,0),(0,0,-length*.54),.035,'white')
                tip=self.pivot('Finger_%s_%d_2'%(side,i+1),f,(0,0,-length*.57))
                self.capsule('FingerTip_%s_%d'%(side,i+1),tip,(0,0,0),(0,0,-length*.37),.032,'white')
            thumb=self.pivot('Thumb_'+side+'_1',wrist,(-s*.103,-.025,-.095),(0,s*-.78,0))
            self.capsule('ThumbBase_'+side,thumb,(0,0,0),(0,0,-.09),.044,'white')
            tip=self.pivot('Thumb_'+side+'_2',thumb,(0,0,-.10))
            self.capsule('ThumbTip_'+side,tip,(0,0,0),(0,0,-.057),.039,'white')
            # Hip control parented to body: legs and sneakers follow body bounce.
            hip=self.pivot('Hip_'+side,body,(s*.17,0,-.10),(0,-s*.075,0))
            self.capsule('Thigh_'+side,hip,(0,0,-.03),(0,0,-.43),.083)
            knee=self.pivot('Knee_'+side,hip,(0,0,-.47))
            self.ball('KneeJoint_'+side,knee,(0,0,0),(.084,.084,.084))
            self.capsule('Shin_'+side,knee,(0,0,-.02),(0,0,-.44),.071)
            ankle=self.pivot('Ankle_'+side,knee,(0,0,-.48))
            self.shoe(ankle,side,s)
        return root,self.controls
    def shoe(self,parent,side,s):
        # Sneakers: layered sole, orange quarter panels, toe cap, tongue, laces and FLP marks.
        self.ball('Outsole_'+side,parent,(0,-.12,-.245),(.215,.33,.046),'amber',seg=32,rings=16)
        self.ball('Midsole_'+side,parent,(0,-.12,-.211),(.213,.328,.067),'sole',seg=32,rings=16)
        self.ball('ShoeUpper_'+side,parent,(0,-.115,-.105),(.195,.302,.145),'white',seg=32,rings=20)
        self.ball('HeelCollar_'+side,parent,(0,.035,.005),(.132,.14,.105),'white')
        self.ball('CollarInset_'+side,parent,(0,.032,.065),(.09,.09,.025),'navy_dark')
        self.ball('ToeCap_'+side,parent,(0,-.302,-.123),(.187,.118,.10),'white')
        self.ball('OrangeQuarter_'+side,parent,(s*.17,-.087,-.09),(.034,.17,.098),'amber')
        self.ball('InnerQuarter_'+side,parent,(-s*.17,-.087,-.09),(.028,.15,.087),'amber')
        self.ball('Tongue_'+side,parent,(0,-.10,.041),(.105,.055,.126),'white',rot=(.30,0,0))
        self.text('TongueLogo_'+side,parent,(0,-.19,.09),.066,'amber',(PI/2+.30,0,0))
        self.text('SideLogo_'+side,parent,(s*.205,-.09,-.086),.097,'white',(PI/2,0,s*PI/2))
        # Lace crossings, eyelets and toe seam.
        for i in range(4):
            y=-.14-i*.035; z=.012-i*.016
            for a in (-1,1):
                self.ball('Eyelet_%s_%d_%d'%(side,i,a),parent,(a*.087,y,z),(.014,.014,.008),'stitch',seg=12,rings=8)
            self.capsule('Lace_%s_%d'%(side,i),parent,(-.081,y,z+.006),(.081,y-.018,z+.002),.012,'white')
        self.tube('ToeSeam_'+side,parent,[(-.17,-.24,-.095),(-.12,-.29,-.055),(0,-.31,-.045),(.12,-.29,-.055),(.17,-.24,-.095)],[.004]*5,'stitch',8)
