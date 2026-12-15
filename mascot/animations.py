"""Named, in-place motion clips. Values are offsets from the neutral rig.
Pure Python so clip data can be verified without Blender.
"""
import math

FPS=30
# name: (seconds, looping)
CLIPS={
    'Idle':(3.0,True), 'Walk':(1.1,True), 'Run':(.72,True),
    'Jump':(1.15,False), 'Wave':(2.0,False), 'Talk':(2.4,True),
    'TalkGesture':(2.4,True), 'Blink':(.22,False),
    'Grip_L':(.45,False), 'Grip_R':(.45,False),
    'Release_L':(.45,False), 'Release_R':(.45,False),
    'Point_L':(1.5,False), 'Point_R':(1.5,False),
    'Welcome':(2.0,False), 'Listen':(2.0,True), 'ReferencePose':(1.0,True),
}

def smooth(x):
    x=max(0,min(1,x)); return x*x*(3-2*x)

def envelope(u, edge=.2):
    return smooth(u/edge)*smooth((1-u)/edge)

def pose(name,u):
    """Return dict of (control, glTF channel path) -> Blender-local offset.
    Rotation is Euler XYZ radians; translation is relative to rest; scale is a multiplier.
    Each clip only touches its own controls, allowing Blink/Talk over locomotion.
    """
    p={}; a=2*math.pi*u
    def r(n,x=0,y=0,z=0): p[n,'rotation']=tuple(math.radians(v) for v in (x,y,z))
    def t(n,x=0,y=0,z=0): p[n,'translation']=(x,y,z)
    def s(n,x=1,y=1,z=1): p[n,'scale']=(x,y,z)
    def fingers(side,amount,point=False):
        for i in range(1,5):
            curl=0 if point and i==(1 if side=='R' else 4) else amount
            r('Finger_%s_%d_1'%(side,i),-62*curl)
            r('Finger_%s_%d_2'%(side,i),-68*curl)
        r('Thumb_'+side+'_1',-25*amount,12*amount if side=='L' else -12*amount)
        r('Thumb_'+side+'_2',-35*amount)
    if name=='Idle':
        t('Body',z=.014*(1-math.cos(a)))
        r('Body',y=1.4*math.sin(a))
    elif name in ('Walk','Run'):
        run=name=='Run'; swing=43 if run else 23
        # In-place cycle; caller advances the scene root if desired.
        t('Body',z=(.075 if run else .027)*(1-math.cos(2*a)))
        r('Body',x=10 if run else 2,y=2*math.sin(a),z=3*math.sin(a))
        for side,phase in [('L',a),('R',a+math.pi)]:
            f=math.sin(phase); rear=max(0,-f)
            r('Hip_'+side,x=swing*f)
            r('Knee_'+side,x=-(65 if run else 36)*rear)
            r('Ankle_'+side,x=-.38*swing*f+16*rear)
            r('Shoulder_'+side,x=-swing*f)
            r('Elbow_'+side,x=(63 if run else 13)+(15 if run else 8)*math.cos(phase))
            r('Wrist_'+side,x=4*math.sin(phase))
    elif name=='Jump':
        # Crouch, takeoff, airborne tuck, landing, recovery.
        crouch=math.sin(math.pi*min(1,u/.22)) if u<.22 else (math.sin(math.pi*(u-.77)/.23) if u>.77 else 0)
        flight=math.sin(math.pi*max(0,min(1,(u-.22)/.55))) if .22<u<.77 else 0
        t('Body',z=.70*flight-.17*crouch)
        r('Body',x=9*crouch)
        for side,sign in [('L',-1),('R',1)]:
            r('Hip_'+side,x=25*crouch+18*flight)
            r('Knee_'+side,x=-55*crouch-30*flight)
            r('Ankle_'+side,x=25*crouch+10*flight)
            r('Shoulder_'+side,x=25*crouch,y=-sign*105*flight)
            r('Elbow_'+side,x=15*flight)
    elif name=='Wave':
        e=envelope(u,.21)
        r('Shoulder_R',y=-75*e,x=8*e)
        r('Elbow_R',y=-65*e)
        r('Wrist_R',y=20*math.sin(a*3)*e,z=8*e)
        fingers('R',0)
    elif name=='Talk':
        # Silent, stylized speech cycle: mouth opens/closes on varying syllable beats.
        # Independent of eyes and body. Not audio-synchronized phoneme lip sync.
        v=.28+.72*(.5+.5*math.sin(a*5+.55*math.sin(a*2)))
        s('Mouth',x=.94+.06*v,y=1,z=.35+.65*v)
    elif name=='TalkGesture':
        for side,sign in [('L',-1),('R',1)]:
            f=.5+.5*math.sin(a*2+(0 if side=='R' else 1.8))
            r('Shoulder_'+side,x=14+10*f,y=-sign*(20+17*f))
            r('Elbow_'+side,x=35+20*f)
            r('Wrist_'+side,y=sign*9*math.sin(a*2))
    elif name=='Blink':
        close=smooth(u/.36) if u<.36 else 1-smooth((u-.42)/.58)
        for side in ('L','R'): s('Eye_'+side,z=max(.035,1-.965*close))
    elif name.startswith(('Grip_','Release_')):
        side=name[-1]; amount=smooth(u)
        fingers(side,amount if name.startswith('Grip') else 1-amount)
    elif name.startswith('Point_'):
        side=name[-1]; sign=1 if side=='R' else -1; e=envelope(u,.23)
        r('Shoulder_'+side,y=-sign*72*e,x=8*e)
        r('Elbow_'+side,x=18*e)
        r('Wrist_'+side,y=sign*5*e)
        fingers(side,e,True)
    elif name=='Welcome':
        e=envelope(u,.25)
        for side,sign in [('L',-1),('R',1)]:
            r('Shoulder_'+side,y=-sign*66*e,x=12*e)
            r('Elbow_'+side,y=-sign*24*e,x=18*e)
            r('Wrist_'+side,z=sign*15*e)
            fingers(side,0)
    elif name=='ReferencePose':
        # Left glove at the waist, right hand raised in the reference greeting.
        r('Shoulder_L',y=29); r('Elbow_L',y=-110,x=12); r('Wrist_L',y=18); fingers('L',.85)
        r('Shoulder_R',y=-70); r('Elbow_R',y=-69,x=10); r('Wrist_R',y=-10); fingers('R',0)
    elif name=='Listen':
        r('Body',y=4+2*math.sin(a),x=2*math.sin(a))
        for side in ('L','R'): r('Brow_'+side,y=3*math.sin(a))
    else: raise KeyError(name)
    return p

def samples(name):
    duration=CLIPS[name][0]; count=max(2,round(duration*FPS)+1)
    times=[duration*i/(count-1) for i in range(count)]
    poses=[pose(name,i/(count-1)) for i in range(count)]
    # Make loop seams exact even when floating-point trig differs at 2pi.
    if CLIPS[name][1]: poses[-1]=poses[0].copy()
    assert all(set(p)==set(poses[0]) for p in poses), name
    return times,poses
