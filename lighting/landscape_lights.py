from utils import collection,rod,sphere,light,points_along
from lighting.palette import lamps,colors

SHRUB_X=(-6.52,-2.05,-1.35,-.65,.05,.75,1.25)
def create_landscape(m,config,flags):
    c=collection('Landscape lights'); color=colors(config.PATH_LIGHT_COLOR)[0]; glow=lamps(config.PATH_LIGHT_COLOR,4,'Path')[0]
    warm=(1,.72,.40); strength=config.LANDSCAPE_BRIGHTNESS
    if flags['SHOW_PATH_LIGHTS']:
        for p in points_along((-5.15,-2.76,0),(1.4,-2.76,0),config.PATH_LIGHT_SPACING_FT*.3048):
            x,y=p.x,p.y; rod('Path stem',(x,y,0),(x,y,.34),.015,m['metal'],c)
            sphere('Path cap',(x,y,.35),(.085,.085,.025),m['metal'],c)
            sphere('Path lens',(x,y,.315),(.055,.055,.015),glow,c)
            light('Path pool','SPOT',(x,y,.30),(x,y+.25,0),5*config.PATH_LIGHT_BRIGHTNESS,color,c,.035,105)
        # driveway edge, on lawn side, away from the paving surface
        for p in points_along((1.48,-4,0),(1.48,-9.3,0),config.PATH_LIGHT_SPACING_FT*.3048):
            x,y=p.x,p.y; rod('Drive path stem',(x,y,0),(x,y,.32),.012,m['metal'],c)
            sphere('Drive path cap',(x,y,.33),(.075,.075,.025),m['metal'],c)
            light('Drive path pool','SPOT',(x,y,.29),(x+.3,y,0),4*config.PATH_LIGHT_BRIGHTNESS,color,c,.03,100)
    if flags['SHOW_TREE_UPLIGHTS']:
        light('Palm trunk uplight','SPOT',(-1.05,-3.65,.11),(-.53,-3.19,1.6),18*strength,warm,c,.04,38)
    if flags['SHOW_PALM_UPLIGHTS']:
        light('Palm crown uplight','SPOT',(-.15,-3.8,.14),(-.4,-3.13,2.9),28*strength,colors(config.PALM_CROWN_COLOR)[0],c,.045,48)
    if flags['SHOW_BUSH_UPLIGHTS']:
        for x in SHRUB_X[::2]:
            rod('Shrub fixture',(x,-1.19,.02),(x,-1.19,.10),.035,m['metal'],c)
            light('Shrub accent','SPOT',(x,-1.19,.12),(x,-.69,.35),5*strength,warm,c,.035,65)
