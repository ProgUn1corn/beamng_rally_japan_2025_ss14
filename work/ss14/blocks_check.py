from surfaces import *
from pathlib import Path
import json
from collections import defaultdict
def audit():
    data=json.loads(Path('block_layout.json').read_text())
    p=np.array([x[1:] for x in data]);o=p[:,:3];u=p[:,3:6];names=[x[0] for x in data]
    h=p[:,6]*.5
    ps,s,label=stages3()
    tree=cKDTree(ps)
    a=np.linspace(-1.,1.,9)
    q=o[:,None,:]+a[None,:,None]*h[:,None,None]*u[:,None,:]
    d,j=tree.query(q)
    width=d.min(axis=-1)-.23
    out=defaultdict(list)
    for i,n in enumerate(names):
        out[n.rsplit('_',1)[0]].append(i)
    print('narrowest points (centre to face)')
    for name in out:
        indexes=out[name];idx=indexes[np.argmin(width[indexes])]
        k=j[idx,d[idx].argmin()]
        if width[idx]<2.09:print(names[idx],round(width[idx],2),label[k],round(s[k],1))
    print('unusual slopes',[(names[i],round(z,2)) for i,z in enumerate(u[:,2]) if abs(z)>.109][:30])
    # Intersections beyond the interlocking tabs
    from shapely import polygons,STRtree
    x=u[:,:2]*h[:,None];y=left(unit(u[:,:2]))*.224
    pg=polygons(o[:,None,:2]+np.stack([x+y,x-y,-x-y,-x+y],axis=1));index=STRtree(pg)
    i,k=index.query(pg,predicate='intersects');count=0
    for l,r in zip(i,k):
        if r>=l or abs(o[l,2]-o[r,2])>1.:continue
        overlap=pg[l].intersection(pg[r]).area
        if overlap>.054:
            print('overlap',names[l],names[r],round(overlap,2));count+=1
            if count>21:break
if __name__=='__main__':audit()

