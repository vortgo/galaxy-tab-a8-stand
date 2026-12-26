from check08 import *
def verify45():
    a.matrices=pose;a.geo=geom
    l=a.labels('base','fixed','slide','drive','driveKnob','lift','liftKnob')
    r=a.labels('head','screen','key','tilt','device','jaw','latch')
    for h,q in ((120,0),(148,90),(160,0),(172,0),(184,0),(200,0)):
        a.verify(str((h,q)),l,r,[(h,t,q) for t in range(30,46)])
    a.verify('rotation',l,r,[(172,t,q,0,0,3.4) for t in range(30,46) for q in range(0,91,5)])
    a.verify('pinion', ['fork'],['tilt'],[(160,t,0) for t in np.linspace(30,45,151)])
    a.verify('crown',['driveCrown'],a.labels('driveKnob'),[(160,t,0,0,x) for t in range(30,46,5) for x in [0,1.3,2.7]])
    a.verify('gear vs support',['fork'],['slide','sideplate','endcap','pivot','driveCrown'],[(160,t,0) for t in range(30,46)])
if __name__=='__main__':verify45()
