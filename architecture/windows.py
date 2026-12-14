from utils import box

def create_window(x,y,z,width,height,m,c):
    box('Window frame',(x,y,z),(width+.12,.10,height+.12),m['metal'],c,.015)
    box('Window glass',(x,y-.065,z),(width,.025,height),m['glass'],c)
    box('Window center mullion',(x,y-.09,z),(.035,.035,height),m['metal'],c)
    for i in range(1,5):
        box('Window shutter slat',(x,y-.095,z-height/2+i*height/5),(width,.035,.035),m['trim'],c)
