from utils import box

def create_garage(x,y,m,c,width=4.8,height=2.4):
    box('Garage frame',(x,y,height/2+.08),(width+.16,.13,height+.16),m['metal'],c)
    box('Garage door',(x,y-.08,height/2+.08),(width,.07,height),m['garage'],c,.01)
    for i in range(1,5):
        box('Garage panel seam',(x,y-.125,.08+i*height/5),(width-.03,.012,.012),m['metal'],c)
