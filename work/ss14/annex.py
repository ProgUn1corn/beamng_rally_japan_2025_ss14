"""Sky Hall auxiliary gym. Adapted from PLATEAU Toyota 2023 CityGML 2 OP.
Building 23211-bldg-188847. Preserve the source UV seams and roof elevations.
"""
from fabric import *
from site_data import xy
import mapbox_earcut as ear
from lxml import etree as et
src=Path('../plateau/52374193_bldg_6697_op.gml')
bnum='23211-bldg-188847'
def read():
    doc=et.parse(str(src))
    ns=doc.getroot().nsmap
    obj=next(c for c in doc.findall('.//bldg:Building',ns) if c.findtext('.//uro:buildingID','',ns)==bnum)
    tex=next(p for p in doc.findall('.//app:ParameterizedTexture',ns) if p.findtext('app:imageURI','',ns).endswith(bnum+'.jpg'))
    uv={t.attrib['ring'][1:]:np.fromstring(t.text,sep=' ').reshape(-1,2) for t in tex.findall('.//app:textureCoordinates',ns)}
    out=[]
    for ring in obj.findall('.//bldg:lod2MultiSurface//gml:LinearRing',ns):
        u=uv[ring.attrib['{'+ns['gml']+'}id']]
        v=np.fromstring(ring.findtext('gml:posList','',ns),sep=' ').reshape(-1,3)
        assert len(v)==len(u) and np.allclose(v[0],v[-1])
        p=np.c_[np.stack(xy(v[:,1],v[:,0]),axis=1),v[:,2]-24.34375,u][:-1]
        if len(p)==3:
            out.append(p);continue
        # Use a stable local projection for concave roof and plinth rings.
        d=p[:,:3]-p[:,:3].mean(axis=0)
        n=np.cross(d,np.roll(d,-1,axis=0)).sum(axis=0)
        i=np.argmax(np.abs(n))
        q=d[:,[(i+1)%3,(i+2)%3]]
        f=ear.triangulate_float64(q,np.array([len(q)],dtype=np.uint32)).reshape(-1,3)
        assert len(f)==len(p)-2
        out.extend(p[f if n[i]>0 else f[:,::-1]])
    return np.array(out)
def orient_faces(p):
    ed=defaultdict(list)
    for i,face in enumerate(p):
        for j in range(3):
            v,w=map(tuple,face[[j,(j+1)%3],:3].round(6))
            ed[tuple(sorted((v,w)))].append((i,j,v<w))
    adj=defaultdict(list)
    assert all(len(e)==2 for e in ed.values())
    for (a,i,x),(b,j,y) in ed.values():
        adj[a].append((b,x==y))
        adj[b].append((a,x==y))
    flip={}
    for i in range(len(p)):
        if i in flip:continue
        flip[i]=False
        chain=[i]
        for a in chain:
            for b,d in adj[a]:
                if b in flip:assert flip[a]^d==flip[b]
                else:flip[b]=flip[a]^d;chain.append(b)
        for a in chain:
            if flip[a]:p[a]=p[a,::-1]
        a,b,c=p[chain,:,:3].transpose(1,0,2)
        vol=np.einsum('ij,ij->',np.cross(b-a,c-a),a)/6.
        if vol<0:p[chain]=p[chain,::-1]
    # A pair of collinear plinth vertices project to nearly zero-area
    # ears. Flip the diagonal in the same floor atlas island and keep
    # the midpoint shared by the adjacent wall. No vertex is discarded.
    a,b,c=p[:,:,:3].transpose(1,0,2)
    for k in np.flatnonzero(np.linalg.norm(np.cross(b-a,c-a),axis=1)<1.e-7):
        f=p[k]
        edge=np.argmax(np.linalg.norm(np.roll(f[:,:3],-1,axis=0)-f[:,:3],axis=1))
        r,s,t=np.roll(f,-int((edge+1)%3),axis=0)
        matches=[]
        for j,q in enumerate(p):
            for h in range(3):
                if np.array_equal(q[h],r) and np.array_equal(q[(h+1)%3],t):
                    matches.append((j,q[(h+2)%3].copy()))
        assert len(matches)==1
        j,w=matches[0]
        p[k],p[j]=np.array([r,s,w]),np.array([s,t,w])
    return p
def merge(p):
    # Prefer square panels. Never merge separate photos across atlas borders.
    cut=defaultdict(list)
    for i,f in enumerate(p):
        for j in range(3):
            a,b=map(tuple,f[[j,(j+1)%3]].round(6))
            cut[tuple(sorted((a,b)))].append((i,j))
    opts=[]
    for pairs in cut.values():
        if len(pairs)!=2:continue
        (a,i),(b,j)=pairs
        face=np.stack((p[a,i],p[b,(j+2)%3],p[a,(i+1)%3],p[a,(i+2)%3]))
        x=face[:,:3]
        v=unit(np.roll(x,-1,axis=0)-x)
        n=np.cross(v,np.roll(v,-1,axis=0))
        nn=unit(np.mean(n,axis=0))
        angle=np.min(n@nn)
        if angle<.08 or (unit(n)@nn).min()<.99997:continue
        opts.append((angle,a,b,face))
    used=set()
    for _,a,b,f in sorted(opts,key=lambda a:-a[0]):
        if a in used or b in used:continue
        used.update((a,b))
        yield f
    yield from (f for i,f in enumerate(p) if i not in used)

def model():
    m=Mesh('sky_hall_east','Visible Mesh','ss14_venues')
    faces=list(merge(orient_faces(read())))
    # One edge midpoint shared by both adjacent panels. Preserve hard edges
    # and separate UV loops, with no displacement or curved subdivision.
    v=[]
    for f in faces:
        g=(f+np.roll(f,-1,axis=0))*.5
        v.append(np.stack((f,g,np.broadcast_to(f.mean(axis=0),f.shape),np.roll(g,1,axis=0)),axis=1))
    q=np.vstack(v)
    m.add('auxiliary_gym',q[:,:,:3],np.arange(q.shape[0]*4).reshape(-1,4),q[:,:,3:],False)
    return m
def make(ms,props,work):
    ms.append(model())
    work.files[ART+'sky_hall_east.color.dds']=Path(bnum+'.dds').read_bytes()
if __name__=='__main__':
    m=model()
    p,n,u,f=m.collect()
    print(len(m),'quad panels. World AABB',p.min(axis=0),p.max(axis=0),'u/v',u.min(axis=0),u.max(axis=0))
    print('original triangles',len(read()),'faces after pairing',len(list(merge(orient_faces(read())))))
