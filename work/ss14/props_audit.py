from surfaces import *
import landscape as ls,paving,earthwork,contact
from install_ss14 import LIVE
import numpy as np
from types import SimpleNamespace
def check(props):
    points,s,lab=stages3();tree=cKDTree(points)
    p=np.array([o['position'] for o in props])
    d,i=tree.query(p)
    for k,o in enumerate(props):
        url=o['shapeName']
        x=np.array(o['rotationMatrix']).reshape(3,3)
        if 'spectator' in url:
            u=(2 if 'grid' in url else 5)*o['scale'][1]
            t,j=tree.query(p[k]-x[1]*np.linspace(0,u,12)[:,None])
            ix=np.argmin(t)
            if t[ix]<d[k]:d[k]=t[ix];i[k]=j[ix]
        if 'hedge' in url:d[k]-=.44
        if 'gazebo' in url:d[k]-=1.77
    for k in d.argsort():
        if d[k]<4.25:print(round(d[k],2),round(s[i[k]],1),props[k]['name'],p[k].round(2))
    print('min',round(d.min(),2))
def terrain_heights():
    from city_bounds import W,S,SIZE
    raw=(LIVE/'art/terrains/terrain.ter').read_bytes()
    size=int.from_bytes(raw[1:5],'little')
    assert size in (4096,SIZE)
    w,s=(W,S) if size==SIZE else (-2048,-2048)
    h=np.frombuffer(raw,offset=5,dtype='<u2',count=size**2).reshape(size,size)
    return h[earthwork.ymin-s:earthwork.ymax-s,earthwork.xmin-w:earthwork.xmax-w]*70./65536
def load():
    ms=paving.make()
    h=terrain_heights()
    work=SimpleNamespace(h=h,d=np.full_like(h,20.))
    work.surface=contact.Surface(ms,work)
    return ms,work
if __name__=='__main__':
    ms,g=load()
    props=[]
    ls.make(ms,props,g)
    check(props)
