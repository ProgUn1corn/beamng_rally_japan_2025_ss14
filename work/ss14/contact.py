"""Query the same indexed triangles used at runtime, with separate vertical levels."""
from fabric import *
from earthwork import sample
import shapely
class Surface:
    def __init__(self,meshes,work,extra=()):
        allp=[]
        for m in meshes:
            if not (m.group in ('ss14_surface','ss14_edge') or m.name=='ohashi_junction' or m.name in extra):continue
            for mat,p,f,n,uv in m.parts:
                allp.append(p[f[:,[0,1,2,0,2,3]]].reshape(-1,3,3))
        self.work=work
        t=np.vstack(allp)
        lo=t[:,:,:2].min(axis=1);hi=t[:,:,:2].max(axis=1)
        self.tree=shapely.STRtree(shapely.box(*lo.T,*hi.T))
        self.a=t[:,0];self.u=t[:,1]-t[:,0];self.v=t[:,2]-t[:,0]
        self.det=self.u[:,0]*self.v[:,1]-self.u[:,1]*self.v[:,0]
        assert np.min(self.det)>1e-9
    def __call__(self,p,guess=None,fallback=True):
        coords=np.asarray(p)
        shape=coords.shape[:-1]
        if coords.shape[-1]==3 and guess is None:guess=coords[...,2]
        if guess is None:guess=11.9
        xy=coords[...,:2].reshape(-1,2)
        h=np.broadcast_to(guess,shape).reshape(-1)
        i,j=self.tree.query(shapely.points(xy))
        u,v,a=self.u[j],self.v[j],self.a[j]
        dx,dy=(xy[i]-a[:,:2]).T
        f=(v[:,1]*dx-v[:,0]*dy)/self.det[j]
        g=(u[:,0]*dy-u[:,1]*dx)/self.det[j]
        z=a[:,2]+u[:,2]*f+v[:,2]*g
        ok=(f>=-1.e-7)&(g>=-1.e-7)&(f+g<1.0000001)
        i=i[ok];z=z[ok]
        err=np.abs(z-h[i])
        best=np.full(len(xy),np.inf)
        np.minimum.at(best,i,err)
        keep=(err<=best[i]+1.e-6)
        out=sample(self.work.h,*xy.T) if fallback else h.copy()
        out[i[keep]]=z[keep]
        return out.reshape(shape)

