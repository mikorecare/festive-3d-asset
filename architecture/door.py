from utils import box

def create_door(x,y,m,c,width=1.15,height=2.45):
    box('Entry door',(x,y,height/2+.10),(width,.09,height),m['wood'],c,.012)
    for side in (-1,1):
        box('Door jamb',(x+side*(width/2+.045),y-.02,height/2+.10),(.09,.15,height+.12),m['metal'],c)
    box('Door header',(x,y-.02,height+.15),(width+.18,.15,.10),m['metal'],c)
    box('Door handle',(x+width*.36,y-.09,1.18),(.035,.055,.48),m['metal'],c,.008)
