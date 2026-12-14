from utils import collection,points_along,inches,box,rod,light
from lighting.palette import colors,lamps

def create_permanent(lines,m,spacing=12,palette='WARM_WHITE',brightness=1.0):
    c=collection('Permanent puck lights'); mats=lamps(palette,4*brightness,'Puck'); rgb=colors(palette); count=0
    for a,b in lines:
        # Horizontal eaves, matching cream track; separate downward fixtures.
        box('Color matched track',((a[0]+b[0])/2,a[1],a[2]-.023),(abs(b[0]-a[0]),.055,.046),m['trim'],c,.003)
        for p in points_along(a,b,inches(spacing)):
            z=p.z-.048; i=count%len(mats)
            rod('LED puck',(p.x,p.y,z),(p.x,p.y,z-.009),.024,mats[i],c,20)
            light('Individual downlight','SPOT',(p.x,p.y,z-.015),(p.x,p.y+.11,z-1),2.8*brightness,rgb[i],c,.012,48)
            count+=1
    return count
