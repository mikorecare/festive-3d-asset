from utils import box,collection
from architecture.door import create_door
from architecture.windows import create_window
from architecture.garage import create_garage
from architecture.roof import create_roof

def create_house(m):
    c=collection('Architecture')
    # Front faces negative Y. Door/window panels are outside the facade.
    box('Foundation',(0,3,.07),(15,6.2,.14),m['trim'],c)
    box('Main residence',(-2.55,3.1,1.60),(9.1,6.2,3.0),m['stucco'],c,.018)
    box('Garage wing',(4.75,3.1,1.54),(5.5,6.2,2.86),m['stone'],c,.018)
    # Projecting entry canopy with two vertical columns; no wall across doorway.
    for x in (-5.85,-2.65):
        box('Entry column',(x,-.62,1.84),(.49,.72,3.48),m['stone'],c,.015)
    box('Porch floor',(-4.25,-.60,.13),(3.7,1.45,.20),m['trim'],c,.018)
    create_door(-4.25,-.07,m,c)
    for x in (-1.75,-.48): create_window(x,-.07,1.65,.78,1.75,m,c)
    create_window(-6.48,-.07,1.67,.55,1.55,m,c)
    create_garage(4.75,-.07,m,c)
    return create_roof(m,c)
