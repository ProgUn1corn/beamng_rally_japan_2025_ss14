"""Estimate the effect of taking a wider line at the drum. Coordinates in metres."""
from surfaces import *
from pathlib import Path
import json
def wheel_path(radius=6.45):
    # Leave a wider circle for a car that is not using the handbrake.
    # The footprint and the race reference line in the map are unchanged.
    r=radius
    sweep=Line('around_hub',[br(x,y) for x,y in [(27,-17),(27,-10),(25.6,-3),(21.8,1.1),(15,3.4),(8,3.68),(1.,3.73),(-7,4.58),(-15,r-.2),(-20,r),*arc(*hub,r,90,630,49)[1:],(-15,-r+.2),(-7,-4.51),(1,-3.78),(8,-3.65),(15,-3.7),(25,-3.4),(31.2,-1.4),(35.5,2.3),(37.7,8.5),(38,18)]],first=bn,last=bn)
    pos=sweep(sweep.samples(.3))
    return np.c_[pos,base_z(pos)]
def compare():
    blocks=json.loads(Path('block_layout.json').read_text())
    p=inv(np.array([x[1:3] for x in blocks if 'arch_south' in x[0]]))
    x=hub[0]
    v=[a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(p,p[1:]) if min(a[0],b[0])<=x<max(a[0],b[0])]
    # Lower wall width 0.454 m. Use 0.33 m for the radius of the drum.
    mid=(np.mean(np.abs(v))-.227+.33)*.5
    print('Wall offsets',np.round(v,3),'mean half lane radius',round(mid,3))
    p,s,l=stages3()
    i=np.flatnonzero(l=='donut')
    print('Reference line',round(s[-1],3),'min/max Z',p[:,2].min(),p[:,2].max())
    for r in (5.76,6.45,7.2,mid):
        d=dist(np.vstack((p[:i[0]],wheel_path(r),p[i[-1]+1:])))[-1]
        print('R %.3f m   %.2f m    delta from 3050 m %+.2f m'%(r,d,d-3050.))
if __name__=='__main__':
    compare()
