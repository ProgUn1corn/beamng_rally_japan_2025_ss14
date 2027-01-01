"""Check the elevation of lines and physically separate plates against road triangles."""
import numpy as np
from props_audit import load
import marking,furnish,road_detail
from collections import Counter
def audit():
    m,w=load()
    marking.make(m,[],w)
    furnish.side_rails(m,[])
    road_detail.surface(m,w)
    details=[]
    for o in m:
        if not o.name=='junction_hardware' and o.group!='ss14_paint':continue
        keys=[]
        for mat,p,f,n,uv in o.parts:
            if o.name=='junction_hardware' and mat not in ('paint','yellow'):continue
            q=p[f]
            a,b,c,d=q.transpose(1,0,2)
            pos=np.stack([a,b,c,d,(a+b)/2,(b+c)/2,(c+d)/2,(a+d)/2,(a+c)/2,(a+b+c)/3,(a+c+d)/3],axis=1)
            keys.append((mat,pos))
        if not keys:continue
        pts=np.vstack([b for a,b in keys])
        ids=np.repeat([a for a,b in keys],[len(b) for a,b in keys])
        v=(pts[:,:,2]-w.surface(pts,fallback=False))*1000
        bad=np.where((v.min(axis=1)<-.3)|(v.max(axis=1)>16.))[0]
        print(o.name,len(v),'deviation [mm]',np.round(np.percentile(v,[0,1,50,99,100]),2),'anomalies',len(bad),Counter(ids[bad].tolist()).most_common(4))
        for i in bad:details.append([o.name,ids[i],*pts[i].mean(axis=0).round(3),round(v[i].min(),3),round(v[i].max(),3)])
    import csv
    with open('paint_check.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(('object','material','x','y','z','min','max'));out.writerows(details)
if __name__=='__main__':audit()
