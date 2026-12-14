from utils import collection,points_along,inches,rod,sphere,curve,light
from lighting.palette import colors,lamps

def create_c9(lines,m,spacing=15,palette='WARM_WHITE',scale=1.25,brightness=1.8,power=.65):
    c=collection('C9 holiday lights'); mats=lamps(palette,12*brightness,'C9'); rgb=colors(palette); count=0
    for a,b in lines:
        # Visible upright bulbs above front fascia, slightly forward of roof cap.
        a=(a[0],a[1]-.055,a[2]+.29); b=(b[0],b[1]-.055,b[2]+.29)
        curve('C9 wire',[a,b],.005,m['wire'],c)
        for p in points_along(a,b,inches(spacing)):
            rod('C9 socket',p,(p.x,p.y,p.z+.025),.014*scale,m['socket'],c)
            sphere('C9 upright bulb',(p.x,p.y,p.z+.025+.031*scale),(.022*scale,.022*scale,.036*scale),mats[count%len(mats)],c,12,8)
            if power>0: light('C9 warm reflection','POINT',(p.x,p.y-.035,p.z+.07),None,power*brightness,rgb[count%len(rgb)],c,.025)
            count+=1
    return count
