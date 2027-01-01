"""Kuzumi bridge western approach and the channel crossing by Sky Hall.
The two east end cross sections are shared with the existing river spans.
The lower-level SS14 stays on its own independent pavement.
"""
from ohashi import *
from scipy.interpolate import PchipInterpolator
from paving import mapping
cx=PchipInterpolator([-280.,-260.,-242.,-229.,-219.,-208.,-194.,-169.,-140.,-116.,-95.],
                     [-178.5,-177.15,-175.98,-175.28,-174.8,-174.69,-175.13,-176.28,-177.7,-178.84,-179.87])
grade=PchipInterpolator([-280.,-269.,-262.,-257.,-248.,-235.,-223.,-213.,-194.,-181.,-159.,-140.,-126.,-116.,-106.],
                        [10.08,10.235,10.32,10.46,10.88,11.834,12.79,13.406,14.486,15.14,16.28,17.24,17.89,18.21,18.28])
def prepare(ground,layers,x,y):
    box=(x>=-269)&(x<=-109)&(y>-198)&(y<-150)
    X=x[box];Y=y[box]
    d=np.abs(Y-cx(X))
    w=smooth((X+266)/4)*smooth((-110-X)/5)*smooth((14.3-d)/2.15)
    # Keep the cut and the stream open. Suppress the earthen caps that
    # previously met the upper bridge at the wrong height.
    bound=grade(X)-.184*smooth((X+262.)/5.)-.005
    target=np.minimum(ground[box],bound)
    w0=smooth((X+267.)/5.)*smooth((-246.-X)/8.)*smooth((13.1-d)/2.)
    target=target*(1.-w0)+bound*w0
    ground[box]+=(target-ground[box])*w
    idx=layers[box]
    idx[(w>.4)&(d<11.4)&(X<-234)]=5
    layers[box]=idx
anchors=[
  [(-116.8976,-177.2723,18.1308),(-116.3417,-168.4899,18.1308)],
  [(-115.9126,-188.0928,18.2404),(-115.4351,-178.2876,18.2404)]]
def strip(direction):
    side=0 if direction>0 else 1
    x=np.r_[np.linspace(-262.,-246.,9)[:-1],np.linspace(-246.,-116.,66)]
    y=cx(x);h=grade(x)
    blend=smooth((x+136.)/20.)
    w=PchipInterpolator([-262.,-239.,-217.,-190.,-151.,-116.],
                        [9.57,9.76,9.58,9.73,9.35,9.60])(x)
    a=[]
    for j,e in enumerate(anchors[side]):
        d=(np.full_like(x,.525) if j==side else w)*direction
        s=x+blend*(e[0]+116.)
        z=h+blend*(e[2]-grade(-116.))
        a.append(np.c_[s,y+d+blend*(e[1]-cx(-116.)-d[-1]),z])
    return x,np.stack(a,axis=1)
def end_return(points,extension):
    p=points.copy()
    p[0]+=unit(points[0]-points[1])*extension
    p[-1]+=unit(points[-1]-points[-2])*extension
    return p
def build(ms,m,detail):
    surf=Mesh('kuzumi_carriageways','Visible Mesh','ss14_crossings')
    ms.append(surf)
    med=[]
    for sign in [1,-1]:
        x,v=strip(sign)
        a,b=np.moveaxis(v,1,0)
        med.append(a if sign==1 else b)
        p=np.stack([a,(a+b)*.5,b],axis=1)
        surf.grid('city',p,mapping(p))
        curb=b if sign>0 else a
        lateral=unit(np.cross(Z,np.gradient(curb,axis=0)))
        def paint(p,width):
            return np.stack([p+.012*Z-width*.5*lateral,p+.012*Z+width*.5*lateral],axis=1)
        for d in [.064,.933]:
            detail.grid('paint',paint(a*(1-d)+b*d,.125))
        dash=paint(p[:,1],.134)
        for j in range(0,len(a)-2,4):detail.grid('paint',dash[j:j+3])
        # Open the footways at the two levee streets.
        curb=curb[:-4]
        lateral=lateral[:-4]
        # Recess the concrete behind the exposed lower metal fascia.
        for layer,outer in ((m,2.29),(m.col,2.35)):
            layer.sweep('concrete',curb,lateral,Z,slab(*sorted([sign*-.108,sign*outer]),-.84,.144),caps=True)
        rim=curb+sign*2.18*lateral
        m.sweep('parapet',end_return(rim,.058),lateral,Z,slab(-.20,.20,-.66,.37),caps=True)
        m.sweep('alloy',end_return(rim,.024),lateral,Z,slab(-.17,.17,-.82,-.68),caps=True)
        for hi in [.56,.89,1.238]:
            detail.sweep('porcelain',rim+hi*Z,lateral,Z,ellipse(.064,.067,7),smooth=True)
        detail.beam('porcelain',rim+.27*Z,rim+1.28*Z,.116)
        m.col.sweep('concrete',rim,lateral,Z,slab(-.162,.162,-.42,1.25),caps=True)
        # The channel crosses diagonally. The ends of the retaining walls
        # follow the channel and leave the R301 underpass open.
        west,east=(-232.,-213.) if sign>0 else (-218.,-199.5)
        for left,right in [(-262.,west),(east,-145.45),(-134.56,-124.)]:
            xx=spacing(left,right,3.)
            c=np.stack([np.interp(xx,x[:len(rim)],arr) for arr in rim.T],axis=1)
            k=unit(np.cross(Z,np.gradient(c,axis=0)))
            for obj in [m,m.col]:
                obj.sweep('concrete',c,k,Z,slab(-.138,.132,-6.73,-.523),caps=True)
            detail.sweep('concrete_dim',end_return(c,.042),k,Z,slab(-.153,.151,-1.25,-1.13),caps=True)
    center=(med[0]+med[1])*.5
    n=unit(np.cross(Z,np.gradient(center,axis=0)))
    for obj in (m,m.col):
        obj.sweep('concrete_dim',center,n,Z,slab(-.624,.624,-.22,.18),caps=True)
        obj.sweep('concrete',center,n,Z,slab(-10.08,10.08,-.937,-.147),caps=True)
    m.sweep('parapet',center+.49*Z,n,Z,slab(-.123,.123,-.163,.166),caps=True)
    detail.beam('alloy',center+.15*Z,center+.74*Z,.101)
    m.col.sweep('concrete',center,n,Z,slab(-.121,.121,.175,.736),caps=True)
    # Cap and girders underneath the two lanes where they cross the channel.
    for d in [-9.2,-6.3,-3.65,-.94,.94,3.65,6.3,9.2]:
        start=-223.62-.545*d;end=-205.22-.545*d
        x=spacing(start,end,2.)
        p=np.c_[x,cx(x)+d,grade(x)]
        m.sweep('concrete_dim',p,np.array([0.,1.,0.]),Z,slab(-.221,.221,-1.34,-.905),caps=True)
    for x in [-223.7,-205.24]:
        d=np.linspace(-12.,12.,13)
        xx=x-.545*d
        p=np.c_[xx,cx(xx)+d,grade(xx)]
        f=unit(np.cross(Z,np.gradient(p,axis=0)))
        for obj in (m,m.col):obj.sweep('concrete',p,f,Z,slab(-.32,.32,-6.15,-.88),caps=True)
        m.sweep('concrete_dim',end_return(p,.084),f,Z,slab(-.5,.5,-1.86,-1.38),caps=True)

