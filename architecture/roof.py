from utils import box,mesh

def create_roof(m,c):
    # roof slabs rest directly on walls, with shallow parapet and front fascia
    for name,x,y,w,d,z in [('Main',-2.55,3.1,9.7,6.8,3.22),('Garage',4.75,3.1,6.1,6.8,3.07),('Entry',-4.25,-.20,3.9,2.15,3.65)]:
        box(name+' soffit',(x,y,z),(w,d,.20),m['trim'],c,.015)
        box(name+' roof cap',(x,y,z+.15),(w,d,.13),m['roof'],c,.012)
    # A low hip roof behind the front modern canopy.
    verts=[(-6.8,.45,3.38),(1.4,.45,3.38),(1.4,6.0,3.38),(-6.8,6.0,3.38),(-4.2,3.2,4.05),(-1.2,3.2,4.05)]
    mesh('Low hip roof',verts,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],m['roof'],c)
    # Front-facing eave endpoints for optional lighting, in meters.
    return [((-6.95,-.31,3.12),(-6.20,-.31,3.12)),((-2.30,-.31,3.12),(2.30,-.31,3.12)),((1.75,-.31,2.97),(7.70,-.31,2.97)),((-6.10,-1.27,3.55),(-2.40,-1.27,3.55))]
