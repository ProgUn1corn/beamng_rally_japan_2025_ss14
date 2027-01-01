from ortho import pix
from site_data import *
from surfaces import *
from functools import lru_cache
from scipy.ndimage import map_coordinates
import cv2
@lru_cache(None)
def get(a,c,z):
    f=Path('../mapng/scratch/gsi')/f'{z}_{a}_{c}.png'
    if not f.exists():return np.full((256,256),np.nan)
    img=cv2.imread(str(f))[:,:,::-1]
    n=img.astype(float)@np.array([65536.,256.,1])
    n[n>8388608]-=16777216
    n[n==8388608]=np.nan
    return n/100.
def from_gsi(p,z=17):
    q=p.reshape(-1,2)
    i,j=pix(*q.T,z)
    out=np.full(len(i),np.nan)
    a0,a1=int(i.min()//256),int(i.max()//256)
    b0,b1=int(j.min()//256),int(j.max()//256)
    for a in range(a0,a1+1):
        for c in range(b0,b1+1):
            m=(i//256==a)&(j//256==c)
            if not np.any(m):continue
            out[m]=map_coordinates(get(a,c,z),[j[m]%256,i[m]%256],order=1,mode='nearest')
    return out.reshape(p.shape[:-1])
def terrain(p):return map_coordinates(grid,(p[...,::-1]+2048).reshape(-1,2).T,order=1).reshape(p.shape[:-1])
if __name__=='__main__':
    s=np.arange(16,77,1.)
    p=ramp(s[:,None],np.array([-1.33,-.58,0,.58,1.33]))
    for h in [from_gsi(p),from_gsi(p,15),terrain(p)]:
        print('count ',np.isfinite(h).sum(),np.round(h[14],2))
    g=from_gsi(p);l=terrain(p);z=ramp.z(s);offset=np.nanmedian((g-l)[:,2]);print('offset',offset)
    for t,a,b,c in zip(s,g-offset,l,z):
        if t<24 or (t>39 and t%5): continue
        print(t,'gsi',*a.round(2),'mesh',round(c,2),'map',round(b[2],2))
