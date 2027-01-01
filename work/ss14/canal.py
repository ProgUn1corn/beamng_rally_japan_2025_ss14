"""Short school bridge, drainage channel and managed grass of the southern levee."""
from surfaces import *
from fabric import *
from ohashi import spacing,slab
# Smooth the turn through the absent culvert between MapNG stream_51 and stream_52.
survey=np.array([[-94.5,-563.8,6.32],[-101.03,-544.9,6.33],[-111.42,-516.75,6.4],
    [-117.94,-497.92,6.4],[-122.57,-478.14,6.4],[-123.73,-458.218,6.401],[-125.32,-439.,6.456],
    [-126.34,-419.,6.49],[-127.38,-408.35,6.49],[-129.,-388.42,6.49],[-130.6,-368.50,6.5],
    [-133.05,-348.69,6.5],[-137.95,-329.33,6.51],[-141.16,-319.88,6.52],[-145.2,-310.72,6.54],
    [-149.35,-301.4,6.548],[-155.18,-290.28,6.56],[-163.26,-275.08,6.58],
    [-177.27,-248.55,6.6],[-191.3,-222.03,6.6],[-205.33,-195.52,6.68],
    [-214.68,-177.84,6.77],[-224.03,-160.15,7.08],[-233.38,-142.47,7.45]])
curve=PchipInterpolator(survey[:,1],survey[:,0]);stage=PchipInterpolator(survey[:,1],survey[:,2])
def canal_ground(h,layers,colors,sm,X,Y,D):
    import channel_lot
    channel_lot.grade(h,layers,colors,sm,X,Y,curve)
    k=(X>-242)&(X<-79)&(Y>survey[0,1])&(Y<survey[-1,1])
    y=Y[k];d=(X[k]-curve(y))/np.hypot(1.,curve(y,1))
    fade=smooth((y-survey[0,1])/8.)*smooth((survey[-1,1]-y)/8.)
    v=stage(y)
    t=smooth((np.abs(d)-3.44)/1.82)
    w=fade*smooth((6.02-np.abs(d))/1.48)
    # Only lower terrain in the channel. Keep it under the concrete deck.
    h[k]+=w*np.minimum(0.,v-.319+t*2.694-h[k])
    mask=k.copy();mask[k]=(abs(d)<4.71)&(fade>.1)
    layers[mask]=7
    colors[mask]=[84,93,92]+sm[mask,None]
    # Mown grass on the levee and along the split between the two roads.
    # Limit it to the real bank. Don't recolor city lots or cross-streets.
    k=(X>-161)&(X<-22)&(Y<-2)&(Y>-573)
    x=X[k];y=Y[k];mid=np.interp(y,[-569,-535,-491,-432,-381,-332,-284,-193,-147,-92,-42,-3],
        [-50,-63,-73,-87,-98,-105,-109,-110,-110,-113,-124,-129])
    lo=np.interp(y,[-569,-535,-491,-440,-429,-386,-330,-283,-240,-215,-150,-56,-3],
        [-91.,-99.,-113.,-122.,-121.,-125.,-134.,-143.,-151.,-147.,-148.,-148.,-142.])
    hi=np.interp(y,[-569,-535,-446,-378,-333,-278,-223,-178,-133,-105,-44,-3],
        [-26.,-28.,-37.,-43.,-53.,-66.,-78.,-81.,-98.,-97.,-102.,-115.])
    m=(x>lo)&(x<hi)&(D[k]>2.27)&(abs(y+178.+.048*(x+140.))>14.4)
    # Do not obscure the service lane east of the Y-junction.
    d=(x-mid)
    m &= ~((abs(d)<4.6)&(y>-312.)&(y<-195.))
    grass=k.copy();grass[k]=m
    grass&=~mask
    layers[grass]=9
    colors[grass]=np.array([61,103,89])+(sm[grass]*1.48+np.sin(.47*Y[grass]+.084*X[grass])*2.1)[:,None]
def water(arr):
    a=next(q for q in arr if q.get('name')=='stream_51')
    b=next(q for q in arr if q.get('name')=='stream_52')
    for stream,i,j in [(a,-142.47,-438.7),(b,-438.2,-563.8)]:
        y=spacing(i,j,4.48)
        z=stage(y)
        nodes=np.c_[curve(y),y,z,np.full_like(y,5.66),np.broadcast_to([1.,0.,0.,1.],(len(y),4))].round(5).tolist()
        if stream is a:stream['nodes']=[v for v in stream['nodes'] if v[1]>i+.1]+nodes
        else:stream['nodes']=nodes+[v for v in stream['nodes'] if v[1]<j-.1]
        stream.update(position=stream['nodes'][0][:3],baseColor=[47,74,65,255],clarity=.21,
            depthGradientMax=1.,overallWaveMagnitude=.008,overallRippleMagnitude=.28,reflectivity=.19)
    return arr

def make(ms,props,work):
    from earthwork import sample
    m=Mesh('school_canal','None','ss14_crossings')
    detail=Mesh('school_canal_detail','None','ss14_crossings')
    ms.extend([m,detail])
    y=spacing(-560.,-144.5,3.26)
    p=xyz(np.stack([curve(y),y],axis=-1),stage(y))
    n=xyz(unit(np.stack([-np.ones_like(y),curve(y,1)],axis=-1)),0)
    for sign in (-1,1):
        q=p+n*sign*5.62
        heights=sample(work.h,*q[:,:2].T)
        h=np.clip(heights,stage(y)+2.01,stage(y)+3.045)
        # Raised abutments at the bridge. The two walls stop just short of
        # the underside of the slab. The towpath level is lower outside.
        h+=smooth((8.9-np.abs(y+436.8))/4.3)*(9.21-h)
        h+=smooth((8.2-np.abs(y+290.+sign*1.99))/3.04)*(8.884-h)
        h-=stage(y)
        sec=np.array([[[1.964,-.723],[3.828,-.723],[5.31,t-.112],[3.513,t]] for t in h])
        sec[:,:,0]*=sign
        m.sweep('concrete_dim',p,n,Z,sec[:,::sign],caps=True)
        m.col.sweep('concrete',p,n,Z,sec[:,::sign],caps=True)
        top=p+n*(sign*3.684)+Z*h[:,None]
        detail.sweep('concrete',top,n,Z,slab(-.245,.245,-.06,.053),caps=True)
        low=p+n*(sign*2.275)+.016*Z
        detail.beam('underside',low,top,.042,.055)
        for d in [.22,.45,.696]:
            q=low+(top-low)*d-n*(sign*.02)
            detail.sweep('concrete_dim',q,n,Z,slab(-.026,.026,-.03,.03))
        # Protection around the channel edges. Leave two gaps at the bridges.
        for lo,hi in [(-313.8,-294.87-sign*1.98),(-285.3-sign*1.98,-191.5),(-157.5,-145.8)]:
            yp=spacing(lo,hi,2.45)
            r=np.stack([np.interp(yp,y,x) for x in top.T],axis=1)
            f=unit(np.cross(Z,np.gradient(r,axis=0)))
            detail.beam('green_rail',r+.035*Z,r+1.086*Z,.063)
            for dz in [.43,.74,1.06]:
                detail.sweep('green_rail',r+dz*Z,f,Z,slab(-.029,.029,-.028,.028),caps=True)
    # Beam seats and slab underside below the actual asphalt.
    s=spacing(108.91,130.28,.75)
    p=main.P(s);lat=xyz(main.N(s),0)
    m.sweep('concrete',p,lat,Z,slab(-3.705,3.705,-.623,-.092),caps=True)
    m.col.sweep('concrete',p,lat,Z,slab(-3.679,3.679,-.623,-.123),caps=True)
    for d in [-2.82,0.,2.82]:
        m.sweep('underside',p+lat*d,lat,Z,slab(-.29,.29,-.78,-.62),caps=True)
    for s0 in [113.76,124.34]:
        t=xyz(main.T(s0),0);n=xyz(main.N(s0),0)
        p=main.P(s0)
        m.box('concrete',p-2.368*Z,.744*t,7.46*n,3.514*Z)
        m.col.box('concrete',p-2.368*Z,.744*t,7.46*n,3.514*Z)
    # The shallow channel wall sits below a simple safety fence on the
    # school bank. The original bridge rails carry over the gap.
    for lo,hi in [(-535.,-451.),(-425.,-327.)]:
        y=spacing(lo,hi,2.42)
        n=xyz(unit(np.stack([-np.ones_like(y),curve(y,1)],axis=-1)),0)
        xy=np.stack([curve(y),y],axis=1)+n[:,:2]*4.49
        q=xyz(xy,np.minimum(stage(y)+2.956,np.maximum(sample(work.h,*(xy+n[:,:2]*.975).T),stage(y)+2.12)))
        detail.tube('green_rail',q-.4*Z,q+1.14*Z,.038,6)
        for dz in [.37,.68,1.079]:
            detail.sweep('green_rail',q+Z*dz,n,Z,slab(-.028,.028,-.025,.025),caps=True)

