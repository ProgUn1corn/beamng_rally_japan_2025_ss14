"""Low-rise infill on the city side of Kuzumi Bridge.
Approximate occupied plots and two open parking courts from the GSI aerial.
The existing city models and the event pavement take precedence.
"""
import numpy as np
import shapely as sh
from fabric import Mesh,Z,unit
from surfaces import smooth
from earthwork import sample
from landscape import Garden,SMALL,BUSH
from service_park import Stand, vehicle
import neighborhood as hood

E=unit([1.,-.093,0.])
N=np.cross(Z,E)
# East, north, ground centre, gradient, number of 2.6 m bays per row.
lots=[(-301.,-145.8,9.522,.008,-.015,11),(-362.,-266.,9.077,-.013,-.002,9)]
def courts(ground,x,y,d,layers,source,noise):
    # Reuse the terrain for both car parks. Leave the approaching streets alone.
    for cx,cy,h,gx,gy,count in lots:
        k=(np.abs(x-cx)<23)&(np.abs(y-cy)<16)&(d>2.7)
        dx=x[k]-cx;dy=y[k]-cy
        u=E[0]*dx+E[1]*dy
        v=N[0]*dx+N[1]*dy
        dist=np.maximum(abs(u)-count*1.3,abs(v)-8.15)
        a=smooth((4.75-dist)/3.2)*smooth((d[k]-2.7)/1.21)
        ground[k]+=(h+gx*dx+gy*dy-ground[k])*a
        mask=k.copy();mask[k]=dist<.79
        layers[mask]=7
        source[mask]=np.array([99.,102.,105.])+noise[mask,None]*.42
    # Narrow forecourts between the houses and sidewalk.
    k=(x<-344)&(x>-409)&(y<-201)&(y>-295)&(d>5.)
    layers[k]=7
    source[k]=np.array([116.,118.,119.])+noise[k,None]*.56

def make(ms,work):
    city=Mesh('link_frontages','None','ss14_neighborhood')
    city.lod=Mesh('link_frontages_far')
    city.threshold=158
    raw,streets=hood.existing()
    taken=[work.properties,raw,streets]
    bases=[]
    def rect(x,y,w,d):
        p=[x,y]+np.array([[-w,-d],[w,-d],[w,d],[-w,d]])@np.stack([E[:2],N[:2]])*.5
        return sh.Polygon(p)
    for cx,cy,h,gx,gy,count in lots:bases.append(rect(cx,cy,count*2.6+1.4,17.55))
    # Long apartment blocks face the main road. The smaller houses follow
    # the side streets and leave the two existing alleys open.
    plots=[
        (-391,-133,13,10,7.2),(-374,-134,13,11,7.2),(-356,-134,12,10,6.8),
        (-343,-137,9,11,6.6),(-396,-146,12,10,6.6),(-377,-147,19,10,10.1),
        (-356,-149,11,11,7.6),(-343,-150,9,10,7.3),(-382,-165,11,9,7.1),
        (-401,-211,11,12,6.9),(-386,-211,14,12,10.1),(-369,-212,14,13,7.3),
        (-352,-213,13,13,10.6),(-402,-231,10,17,6.9),(-387,-232,14,18,7.54),
        (-369,-235,15,13,7.6),(-353,-237,12,16,8.68),(-402,-264,13,13,6.8),
        (-402,-281,13,13,7.6),(-385,-263,10,13,7.22),(-385,-281,13,13,6.8),
        (-372,-286,9,13,7.1),(-360,-286,9,12,6.65),(-349.7,-285,7,13,7.4),
        (-308,-105,14,11,7.0),(-346,-107,15,15,6.8),(-366,-108,12,15,7.3)]
    for i,(x,y,w,d,h) in enumerate(plots):
        q=rect(x,y,w,d)
        if any(len(t.query(q,predicate='dwithin',distance=.96)) for t in taken):continue
        if any(q.distance(u)<.87 for u in bases):continue
        z=sample(work.h,*np.asarray(q.exterior.coords)[:-1].T)
        if np.ptp(z)>1.68:continue
        hood.building(city,571+i,q,h,np.median(z)+.058,z.min()-.417)
        bases.append(q)
    if len(city):ms.append(city)
    work.properties=sh.STRtree([*work.properties.geometries,*bases])
    court=Mesh('link_carpark','None','ss14_neighborhood')
    ms.append(court)
    old=work.plantings
    g=Garden(work);g.out=work.plantings=old
    r=g.rng=np.random.default_rng(40341)
    parked=0
    for j,(cx,cy,h,gx,gy,count) in enumerate(lots):
        def at(o,f):
            t=Stand(court,o,f)
            slope=np.array([gx,gy,0.])
            t.a=t.x+(t.x@slope)*Z;t.b=t.y+(t.y@slope)*Z
            return t
        t=at([cx,cy,h],E)
        for sign in [-1,1]:
            xs=np.arange(count+1)*2.6-count*1.3
            t.box('old_paint',xs,5.64*sign,.012,.104,5.03,.008)
            t.box('old_paint',0.,8.16*sign,.012,count*2.6+.10,.094,.008)
            t.box('concrete',xs[1:]-1.3,7.44*sign,.077,1.39,.171,.153)
            for i,x in enumerate(xs[1:]-1.3):
                if r.random()>.38:continue
                o=t.at(x+r.uniform(-.13,.13),5.57*sign)
                body=r.choice(['porcelain','porcelain','service_navy','iron','alloy','service_ink'])
                vehicle(at(o,N*sign*(1 if i%4==0 else -1)),body,van=i%5==1)
                parked+=1
        v=t.at(np.linspace(-1.26*count,1.26*count,23),-9.52)[:,:2]
        g.add(BUSH,v,(.31,.48),2.91)
        g.add(SMALL,v[3::9],(.55,.73),3.66)
    print('Kuzumi west streetscape',len(bases)-len(lots),'infill buildings,',parked,'parked cars',flush=True)
