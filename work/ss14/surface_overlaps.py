"""Find coincident surfaces in the visible quad source, excluding collision proxies."""
import numpy as np
import shapely as sh
import csv,sys
from collections import defaultdict
from pathlib import Path

def read_obj(path):
    verts=[];faces=[];ids=[]
    for line in Path(path).open(encoding='utf8'):
        if line.startswith('o '):name=line.strip()[7:]
        elif line.startswith('usemtl '):mat=line.strip()[12:]
        elif line.startswith('v '):verts.append(line.split()[1:])
        elif line.startswith('f '):
            faces.append([int(i.partition('/')[0])-1 for i in line.split()[1:]])
            ids.append((name,mat))
    return np.array(verts,float)[np.array(faces)],ids

def scan(quads,ids,filename,maxgap=.001):
    # Test both triangles per exported quad. Filter 3-D boxes before
    # measuring distance between the two planes over their shared area.
    p=quads[:,[0,1,2,0,2,3]].reshape(-1,3,3)
    cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    mag=np.linalg.norm(cr,axis=1)
    n=cr/np.maximum(mag,1e-15)[:,None]
    axis=np.argmax(abs(n),axis=1)
    lo,hi=p.min(axis=1),p.max(axis=1)
    out=[];summary=defaultdict(float)
    for k in range(3):
        uv=[(k+1)%3,(k+2)%3]
        take=np.where((axis==k)&(mag>.00001))[0]
        bounds=sh.box(*(lo[take][:,uv]-.00001).T,*(hi[take][:,uv]+.00001).T)
        tree=sh.STRtree(bounds)
        for start in range(0,len(take),14000):
            i,j=tree.query(bounds[start:start+14000])
            i=take[start+i];j=take[j]
            keep=(i//2<j//2)&(lo[i,k]-hi[j,k]<maxgap*2.)&(lo[j,k]-hi[i,k]<maxgap*2.)
            i,j=i[keep],j[keep]
            cosine=np.sum(n[i]*n[j],axis=1)
            keep=np.abs(cosine)>.9995
            i,j=i[keep],j[keep]
            # A coincident pair must be close over a nonzero portion of both triangles.
            dist=np.einsum('ijk,ik->ij',p[j]-p[i,0:1],n[i])
            keep=(dist.min(axis=1)<maxgap)&(dist.max(axis=1)>-maxgap)
            i,j=i[keep],j[keep]
            if not len(i):continue
            shared=sh.intersection(sh.polygons(p[i][:,:,uv]),sh.polygons(p[j][:,:,uv]))
            area=sh.area(shared)/abs(n[i,k])
            use=np.where(area>.000012)[0]
            if not len(use):continue
            xy,which=sh.get_coordinates(shared[use],return_index=True)
            def height(t):
                a=t[use[which]]
                return p[a,0,k]-np.sum((xy-p[a,0][:,uv])*n[a][:,uv],axis=1)/n[a,k]
            dz=(height(i)-height(j))*abs(n[i[use[which]],k])
            gap=np.zeros(len(use))
            np.maximum.at(gap,which,abs(dz))
            for t in np.flatnonzero(gap<maxgap):
                r=use[t];a=i[r];b=j[r]
                u,v=ids[a//2],ids[b//2]
                side='same' if n[a]@n[b]>0 else 'back'
                mid=sh.get_coordinates(sh.centroid(shared[r]))[0]
                center=np.zeros(3)
                center[uv]=mid
                center[k]=p[a,0,k]-(mid-p[a,0,uv])@n[a,uv]/n[a,k]
                label=(side,*u,*v)
                vals=[*label,round(float(area[r]),7),round(gap[t]*1000,5),*center.round(4),int(a//2),int(b//2)]
                out.append(vals)
                summary[label]+=area[r]
    with open(filename,'w',newline='') as f:
        w=csv.writer(f)
        w.writerow(('orientation','object1','mat1','object2','mat2','area_m2','gap_mm','x','y','z','face1','face2'))
        w.writerows(out)
    print(len(quads),'quads',len(out),'overlap fragments')
    for key,area in sorted(summary.items(),key=lambda x:-x[1]):
        if area>=.001 and key[0]=='same':print(round(area,5),*key[1:])
    return out
if __name__=='__main__':
    src=read_obj('ss14_quads.obj')
    scan(*src,'tmp/'+(sys.argv[1] if len(sys.argv)>1 else 'overlaps')+'.csv')
