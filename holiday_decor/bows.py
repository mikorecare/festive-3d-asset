from utils import sphere,mesh,collection

def create_bow(m,center,scale=1):
    c=collection('Holiday bows');x,y,z=center;s=scale
    for sign in (-1,1):
        o=sphere('Ribbon loop',(x+sign*.12*s,y,z),(.15*s,.055*s,.07*s),m['red'],c);o.rotation_euler.y=sign*.25
        mesh('Ribbon tail',[(x,y-.01,z),(x+sign*.075*s,y-.01,z),(x+sign*.17*s,y,z-.24*s),(x+sign*.09*s,y,z-.20*s)],[(0,1,2,3)],m['red'],c)
    sphere('Ribbon knot',(x,y-.03*s,z),(.055*s,.045*s,.06*s),m['red'],c)
