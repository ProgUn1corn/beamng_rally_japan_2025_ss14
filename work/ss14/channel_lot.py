"""Sky Hall north parking and the access bridge. Match the two banks to a
single little deck. The driveway has its own grade and is outside the stage.
"""
from ohashi import *
from paving import mapping
from earthwork import sample
C=np.array([-155.26,-290.09])
T=unit([1.,.528])
L=left(T)
def hf(u):
    return 9.375-.0031*u
def bridge_point(u,v):
    u,v=np.broadcast_arrays(u,v)
    return xyz(C+np.asarray(u)[...,None]*T+np.asarray(v)[...,None]*L,hf(u))
def lot(x,y):
    return 9.406+.0023*(y+250.)+.0068*(x+157.)
def border(y):
    return -144.98-.0805*(y+193.)
def grade(h,layers,colors,noise,X,Y,curve):
    k=(X>=-212)&(X<=-130.)&(Y>-313.)&(Y<-183.)
    x=X[k];y=Y[k];delta=x-curve(y)
    H=h[k]
    g=smooth((y+306.)/15.)*smooth((-185.-y)/7.)*smooth((border(y)+2.44-x)/3.16)*smooth((delta-1.3)/2.83)
    H+=g*(lot(x,y)-H)
    r=(x-C[0])*T[0]+(y-C[1])*T[1]
    v=(x-C[0])*L[0]+(y-C[1])*L[1]
    a=smooth((16.2-np.abs(r))/5.2)*smooth((8.23-np.abs(v))/2.41)
    H+=a*(hf(r)-.152*smooth((10.97-np.abs(r))/2.36)-H)
    h[k]=H
    mask=k.copy();mask[k]=(g>.39)|(a>.24)
    colors[mask]=np.array([77.,78.,79.])+noise[mask,None]
    layers[mask]=5
    island=k.copy()
    island[k]=(abs(x+157.4)<5.9)&(abs(y+253.25)<5.72)
    layers[island]=6
    colors[island]=np.array([90,100,117])+noise[island,None]
def make(ms,props,work):
    m=Mesh('service_channel_crossing','None','ss14_crossings')
    detail=Mesh('service_parking','None','ss14_landscape')
    ms.extend([m,detail])
    u=np.array([-11.,-9.35,-6.,-4.07,0.,4.07,6.,9.35,11.])
    points=bridge_point(u[:,None],np.array([-4.02,-1.92,0.,1.92,4.02])[None,:])
    for o in (m,m.col):o.grid('city',points,mapping(points))
    t=xyz(T,0.);n=xyz(L,0.)
    for o in (m,m.col):
        o.sweep('concrete',bridge_point(u,0.),n,Z,slab(-4.17,4.17,-.523,-.04),caps=True)
        for pos in [-4.36,4.36]:
            o.box('concrete',bridge_point(pos,0.)-1.878*Z,t*.75,n*8.33,Z*3.)
    a=np.linspace(-5.87,5.87,8)
    for sign in [-1.,1.]:
        edge=bridge_point(a,4.03*sign)
        for o in (m,m.col):
            o.sweep('concrete',edge,n,Z,slab(-.24,.24,-.38,.16),caps=True)
        m.col.sweep('concrete',edge,n,Z,slab(-.059,.059,.159,1.161),caps=True)
        for dz in [.46,.77,1.105]:
            detail.sweep('green_rail',edge+Z*dz,n,Z,slab(-.039,.039,-.036,.036),caps=True)
        m.beam('green_rail',edge+.129*Z,edge+1.14*Z,.094)
        paint=bridge_point(a[:,None],(3.505+np.array([-.059,.059]))[None,:]*sign)
        detail.grid('old_paint',paint+.009*Z,reverse=sign<0)
    parking(detail,work)


def parking(m,w):
    from canal import curve
    def stroke(a,b,width=.083):
        t=unit(b-a);n=left(t)
        pts=np.linspace(a,b,int(np.linalg.norm(b-a)/.58)+2)
        strip=pts[:,None,:]+width*np.array([-.5,.5])[None,:,None]*n
        p=xyz(strip,sample(w.h,*np.moveaxis(strip,-1,0))+.012)
        m.grid('old_paint',p,mapping(p,2.2))
    def row(points,depth):
        keep=[]
        for i,p in enumerate(points):
            q=p+depth
            a,b=np.array([p,q]).T
            good=np.min(a-curve(b))>5.95 and np.max(a-border(b))< -1.83 and max(b)<-192.
            good&=not np.any(np.max(abs(np.linspace(p,q,4)-[-157.4,-253.3]),axis=1)<6.85)
            if not good:continue
            stroke(p,q)
            if keep and keep[-1]==i-1:stroke(points[i-1],p)
            keep.append(i)
    x=np.arange(-198.2,-149.,2.55)
    row(np.c_[x,np.full_like(x,-193.41)],np.array([0.,-4.89]))
    for u,u2 in [(6.06,11.28),(18.,23.22),(23.22,28.44),(35.26,40.48),(40.48,45.7)]:
        p=bridge_point(u,np.arange(11.38,99.,2.53))[:,:2]
        p=p[(p[:,1]<-202.)&(p[:,0]<border(p[:,1])-11.9)]
        row(p,(u2-u)*T)
    y=np.arange(-241.,-203.,2.57)
    row(np.c_[border(y)-2.2,y],np.array([-5.04,-.4]))
    # The pylon is real. The metal perimeter follows the gravel margin.
    c=np.array([-157.4,-253.25]);t=unit([1.,.1139]);n=left(t)
    offsets=np.array([[5.81,5.49],[-5.81,5.49],[-5.81,-5.49],[5.81,-5.49],[5.81,5.49]])
    points=c+t*offsets[:,:1]+n*offsets[:,1:]
    for start,end in zip(points,points[1:]):
        xy=np.linspace(start,end,7)
        pos=xyz(xy,sample(w.h,*xy.T))
        m.beam('alloy',pos[:-1]-.079*Z,pos[:-1]+.92*Z,.071)
        for z in [.42,.86]:
            m.beam('alloy',pos[0]+z*Z,pos[-1]+z*Z,.054)
        m.col.beam('concrete',pos[0]+.431*Z,pos[-1]+.431*Z,.061,.93)
    for x in [-3.46,3.46]:
        for y in [-3.46,3.46]:
            p=c+t*x+n*y
            m.box('concrete',xyz(p,lot(*p)-.136),xyz(t*1.15,0),xyz(n*1.15,0),.40*Z)
    y=spacing(-263.,-196.,2.4);x=border(y)-1.08
    p=xyz(np.c_[x,y],sample(w.h,x,y))
    f=unit(np.cross(Z,np.gradient(p,axis=0)))
    m.sweep('concrete',p,f,Z,slab(-.149,.149,-.275,.124),caps=True)
    m.col.sweep('concrete',p,f,Z,slab(-.145,.145,-.25,.118),caps=True)

