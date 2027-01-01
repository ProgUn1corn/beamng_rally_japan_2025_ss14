"""Retain only complete MapNG wire spans with two surviving poles.
Read the original twin ribbons as quad strips. Do not generate new utility
routes, move the terminals or flatten the sag over the park.
"""
import numpy as np
from scipy.spatial import cKDTree
import shapely as sh
from lxml import etree as et
from site_data import b,z,items,fields,json
from surfaces import stages3,inv,main,bridge,runout
from fabric import Mesh
from collections import Counter
from earthwork import xmin,xmax,ymin,ymax,sample
from skyhall import pregrid

def spans(n):
    doc=et.fromstring(z.read(n))
    mesh=doc.find('.//{*}geometry/{*}mesh')
    vert=np.fromstring(mesh.find('{*}source/{*}float_array').text,sep=' ').reshape(-1,3)
    f=np.fromstring(mesh.find('{*}triangles/{*}p').text,dtype=int,sep=' ').reshape(-1,4,3)
    a=vert[f[:,0,0]];c=vert[f[:,0,1]]
    starts=np.r_[0,np.flatnonzero(np.linalg.norm(a[1:]-c[:-1],axis=1)>.2)+1,len(a)]
    for i,j in zip(starts,starts[1:]):
        tr=vert[f[i:j]].reshape(-1,2,3,3)
        # Some outer tiles store coincident edge vertices separately.
        # Compare on the original five-decimal grid (one last-place step).
        shared=np.rint(tr[:,0,[0,2]]*1.e5)-np.rint(tr[:,1,:2]*1.e5)
        assert np.max(abs(shared))<=1
        p=np.concatenate((tr[:,0],tr[:,1,2:]),axis=1)
        yield np.vstack([a[i:j],c[j-1]]),p

def restore(ms,work,removed,changed):
    path=b+'main/MissionGroup/street_furniture/items.level.json'
    objects=[o for o in items(path) if o.get('name','').startswith('utility_pole_')]
    original=np.array([o['position'] for o in objects])
    active={json.loads(r).get('name') for r in changed.get(path,z.read(path)).splitlines() if r.strip()}
    ok=np.array([o['name'] in active for o in objects])
    tree=cKDTree(original[:,:2])
    st=stages3()[0]
    pre=pregrid(pregrid.samples(.52))
    route=np.vstack([st,bridge.P(bridge.samples(.52)),runout.P(runout.samples(.52)),np.c_[pre,work.surface(pre)],main.P(main.samples(.5,0.,44.))])
    road=cKDTree(route[:,:2])
    stats=Counter();minimum=1e4
    for source in fields:
        if not source.get('name','').startswith('power_wires_'):continue
        fn=source['shapeName'].lstrip('/')
        if fn not in removed:continue
        group=[]
        for line,p in spans(fn):
            d,k=tree.query(line[[0,-1],:2])
            if not ok[k].all() or k[0]==k[1] or d.max()>4.36:
                stats['missing terminals']+=1;continue
            # A little over a metre between tests also covers short sags.
            q=line[:-1,None,:]+np.diff(line,axis=0)[:,None,:]*np.linspace(0.,1.,12)[None,:,None]
            q=q.reshape(-1,3)
            x,y,h=q.T
            u,v=inv(q[:,:2]).T
            d0,j=road.query(q[:,:2])
            near=d0<11.75
            if np.any(near & (h-route[j,2]<5.65)):
                stats['course']+=1;continue
            if np.any((abs(v)<15.5)&(u>-195)&(u<389)) or np.any((x>-339)&(x<-163)&(y>-431)&(y<-270)) or np.any((x>295)&(x<594)&(y>-108)&(y<158)):
                stats['venues']+=1;continue
            g=(x>xmin+1)&(x<xmax-2)&(y>ymin+1)&(y<ymax-2)
            if g.any() and np.any(h[g]-sample(work.h,x[g],y[g])<4.3):
                stats['slope']+=1;continue
            if hasattr(work,'properties') and len(work.properties.query(sh.LineString(line[:,:2]),predicate='intersects')):
                stats['houses']+=1;continue
            if np.any(near):minimum=min(minimum,float(np.min((h-route[j,2])[near])))
            group.append(p)
            stats['pylon' if line[0,2]-original[k[0],2]>13 else 'utility']+=1
        if group:
            v=np.vstack(group);idx=np.arange(4*len(v)).reshape(-1,4)
            m=Mesh(source['name'],'None','ss14_utilities')
            m.add('iron',v,idx,np.tile([[0,0],[1,0],[1,1],[0,1]],(len(v),1)),False)
            ms.append(m)
    print('Original wire spans',dict(stats),'lowest crossing above road m',round(minimum,2))

if __name__=='__main__':
    from props_audit import load
    from package import cut_source
    ms,work=load()
    changed,removed=cut_source(work)
    restore(ms,work,removed,changed)

