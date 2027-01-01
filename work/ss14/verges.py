"""Model the grassy banks between adjacent roads at two different levels.
No displacement or filtering is applied to wheel contact meshes.
"""
from surfaces import *
def boundary(desc,ys):
    lane,first,last,side=desc
    s=np.linspace(first,last,int(abs(last-first)/.17)+2)
    p=lane.P(s,lane.edge(s,side))
    if lane is ramp and first==bank_out and side>0:
        from bank_corner import branch
        extra=branch(np.linspace(1.,0.,48,endpoint=False),side)
        p=np.vstack((np.c_[extra,crest_height(extra)],p))
    if p[0,1]>p[-1,1]:p=p[::-1]
    assert np.diff(p[:,1]).min()>0
    return np.stack([np.interp(ys,p[:,1],p[:,i]) for i in (0,2)])
def slopes(ground,X,Y):
    def between(a,b,y0,y1,feather=8.):
        i=np.where((Y[:,0]>=y0)&(Y[:,0]<=y1))[0]
        x=X[0];y=Y[i,0]
        x0,h0=boundary(a,y)
        x1,h1=boundary(b,y)
        span=x1-x0
        assert (span>0).all()
        j=np.where((x>=x0.min()-.2)&(x<=x1.max()+.2))[0]
        dist=x[j][None,:]-x0[:,None]
        ext=span[:,None]
        # Keep the drains and both shoulders flush. Fill the central
        # wedge with a nearly planar slope, rounded over its top and toe.
        margin=np.minimum(1.19,ext*.25)
        u=np.clip((dist-margin)/(ext-2.*margin),0,1.)
        t=.68*u+.32*smooth(u)
        h=(1.-t)*h0[:,None]+t*h1[:,None]-.071
        w=smooth((y-y0)/feather)*smooth((y1-y)/feather)
        intensity=(dist>=0)&(dist<=ext)
        blk=np.ix_(i,j)
        ground[blk]+=(h-ground[blk])*(w[:,None]*intensity)
    # Inside the first hairpin, the descent to Shirahama and the two
    # faces of the embankment beside the final kick.
    between((main,128.,228.,1),(main,261.,355.,1),-528.,-439.,11.)
    between((main,637.,789.,-1),(main,808.,936.,-1),-132.,-14.,14.)
    between((ramp,bank_out,197.,1),(ramp,2.,bank_in,1),253.,323.,5.)
    between((ramp,30.,bank_in,-1),(north,540.,591.,-1),282.,323.,7.)
if __name__=='__main__':
    from props_audit import load
    from earthwork import X,Y,sample
    ms,w=load()
    slopes(w.h,X,Y)
    for s in range(26,76,6):
        e=ramp.edge(s,1)
        p=ramp(s,e+np.arange(11))
        print(s,*np.round(sample(w.h,*p.T)-ramp.z(s,e),2))

