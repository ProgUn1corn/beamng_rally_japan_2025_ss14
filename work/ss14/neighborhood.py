"""Fill the gaps behind the west embankment using PLATEAU Toyota 2023.
Only absent buildings are added. Footprints and height fields come from LOD1.
Roof form, wall colours, balconies and openings are visual approximations.
"""
from fabric import *
from surfaces import *
from site_data import z,fields,b,items,xy
from lxml import etree as et
from earthwork import sample
import shapely as sh
from collections import Counter,defaultdict
from pathlib import Path

def existing(area=None):
    # The scene uses 256 m tiles. Remove any new footprint coming within
    # half a metre of an existing MapNG wall or roof, including the LODs.
    seen=[];roads=[]
    for o in fields:
        x,y,_=o['position']
        if not o['name'].startswith('buildings_'):continue
        if area is None:
            if not (-430<x<0 and -500<y<685):continue
        else:
            if not (area[0]-145<x<area[2]+145 and area[1]-145<y<area[3]+145):continue
            # Special MapNG landscape tiles include the whole playing
            # field and stadium. Those plots are reserved separately.
            if o['name'].startswith(('buildings_x','buildings_y')):continue
        path=o['shapeName'].lstrip('/')
        d=et.fromstring(z.read(path))
        g=d.find('.//{*}mesh')
        m=g.find('{*}vertices/{*}input[@semantic="POSITION"]').get('source')[1:]
        v=np.fromstring(g.find('{*}source[@id="'+m+'"]/{*}float_array').text,sep=' ').reshape(-1,3)+o['position']
        ix=np.concatenate([np.fromstring(a.findtext('{*}p'),sep=' ',dtype=int) for a in g.findall('{*}triangles')])
        f=v[ix.reshape(-1,3),:2]
        sel=(f[:,:,0].max(axis=1)>-451)&(f[:,:,1].min(axis=1)<596)&(f[:,:,0].min(axis=1)<-82)
        if area is not None:
            sel=(f[:,:,0].max(axis=1)>area[0])&(f[:,:,1].min(axis=1)<area[3])&(f[:,:,0].min(axis=1)<area[2])&(f[:,:,1].max(axis=1)>area[1])
        polys=sh.polygons(f[sel])
        seen.extend(polys[sh.area(polys)>1.e-6])
    for n in z.namelist():
        if not n.endswith('items.level.json'):continue
        for o in items(n):
            if o['class']!='DecalRoad' or o['material'] not in ('road_asphalt_2lane','road_invisible'):continue
            a=np.array(o['nodes'])
            w,s,e,north=area or (-451,-545,-80,600)
            if len(a)<2 or a[:,0].max()<w or a[:,0].min()>e or a[:,1].max()<s or a[:,1].min()>north:continue
            roads.append(sh.LineString(a[:,:2]).buffer(.475*np.median(a[:,3]),cap_style='flat'))
    return sh.STRtree(seen),sh.STRtree(roads)
def records(bounds=(-256.,-330.,-85.,571.),tiles=('52375103','52374193')):
    west,south,east,north=bounds
    for code in tiles:
        doc=et.parse(str(Path('../plateau')/(code+'_bldg_6697_op.gml')))
        ns=doc.getroot().nsmap
        for o in doc.findall('.//bldg:Building',ns):
            edges=o.findall('.//bldg:lod0RoofEdge//gml:exterior//gml:posList',ns)
            if not edges:continue
            name=o.findtext('.//uro:buildingID','',ns)
            if not name:continue
            for edge in edges:
                p=np.fromstring(edge.text,sep=' ').reshape(-1,3)
                v=np.array(xy(p[:,1],p[:,0])).T
                x,y=v[:-1].mean(axis=0)
                if not (west<x<east and south<y<north):continue
                poly=sh.Polygon(v).simplify(.108,preserve_topology=True)
                # Some outbuildings inherit the main property's measuredHeight.
                # Read the actual geometric span of the highest available LOD.
                rings=o.findall('.//bldg:lod2MultiSurface//gml:posList',ns) or o.findall('.//bldg:lod1Solid//gml:posList',ns)
                alt=np.fromstring(' '.join(v.text for v in rings),sep=' ').reshape(-1,3)
                if not len(alt):continue
                h=float(np.ptp(alt[:,2]))
                if poly.is_valid and poly.area>9.:yield name,sh.orient_polygons(poly),h
def select():
    raw,public=existing()
    street=sh.LineString(stages3()[0][:,:2])
    limit=sh.LineString(br([-222,-94]))
    route301=sh.LineString([[-267,-171.],[-140,-177.7],[-103.,-179.2]])
    kept=[];counts=Counter()
    for name,q,h in records():
        x,y=q.centroid.coords[0]
        n=1.+q.area
        # The park, equipment and abutments are dealt with separately.
        if x>-118.-.24*(350.-y) and y>=228 or x>-142 and y<224:
            counts['venue']+=1;continue
        if any(a.distance(q)<margin for a,margin in ((street,9.),(limit,12.59),(route301,15.5))):
            counts['course']+=1;continue
        if len(raw.query(q,predicate='dwithin',distance=.41)):
            counts['existing']+=1;continue
        ix=public.query(q)
        if len(ix) and sh.area(sh.intersection(public.geometries.take(ix),q)).sum()>.022*n:
            counts['street']+=1;continue
        if h>45 or h<1.42:
            counts['height']+=1;continue
        for _,other,_ in kept:
            if q.intersects(other):
                q=q.difference(other.buffer(.06)).simplify(.095,preserve_topology=True)
        if q.geom_type!='Polygon' or q.is_empty or len(q.interiors) or q.area<9.:
            counts['overlap']+=1;continue
        kept.append((name,sh.orient_polygons(q),h))
    return kept,counts
if __name__=='__main__':
    q,s=select();print('new',len(q),dict(s))
    print('per 100 m strip',Counter(int(np.floor(p.centroid.y*.01)) for n,p,h in q))
    for n,p,h in sorted(q,key=lambda t:-t[1].area)[:12]:
        print(n,np.round(p.bounds,1),round(p.area),h)


def roof_panels(q,z):
    import mapbox_earcut as ear
    from annex import merge
    corners=np.array(q.exterior.coords)[:-1]
    v=xyz(corners,z)
    i=ear.triangulate_float64(corners,np.array([len(v)],dtype='uint32')).reshape(-1,3)
    assert len(i)==len(v)-2
    for f in merge(v[i]):
        if len(f)==4:yield f
        else:
            mid=.5*(f+np.roll(f,-1,axis=0))
            for k in range(3):yield np.array([f[k],mid[k],f.mean(axis=0),mid[k-1]])
def add_panels(m,mat,arr,uv):
    p=np.asarray(arr)
    m.add(mat,p,np.arange(len(p)*4).reshape(-1,4),uv,False)
def building(m,seed,q,h,level,foot):
    p=np.array(q.exterior.coords)[:-1]
    wall='render_'+('cool','ivory','sand','ivory','ash','cool','ivory','sand','ash','ivory')[seed%10]
    top=level+h
    t=np.roll(p,-1,axis=0)-p
    size=np.linalg.norm(t,axis=1)
    # Keep measured height at the ridge. Small rectangular properties
    # receive a low hipped roof. Complex roof outlines remain horizontal.
    hip=len(p)==4 and seed%6!=1 and abs((unit(t)*unit(np.roll(t,-1,axis=0))).sum(axis=1)).max()<.18 and 2.4<size.min()<14.6 and h<10.5
    if hip:
        if size[0]<size[1]:
            p=np.roll(p,-1,axis=0)
            t=np.roll(t,-1,axis=0)
            size=np.roll(size,-1)
        drop=min(.144*size.min(),h*.201,1.796)
    else:drop=.119
    eave=top-drop
    upper=xyz(p,eave)
    bottom=xyz(p,foot)
    upper_next=np.roll(upper,-1,axis=0)
    spine=np.stack([bottom,np.roll(bottom,-1,axis=0),upper_next,upper],axis=1)
    uv=np.zeros((len(p),4,2));uv[:,1:3,0]=size[:,None]/4.
    uv[:,2:,1]=(eave-foot)/4.
    add_panels(m,wall,spine,uv)
    add_panels(m.lod,wall,spine,uv)
    add_panels(m.col,'concrete',spine,uv)
    if hip:
        ridge=unit(t[0]-t[2])
        normal=left(ridge)
        run=max(.27,(size[0]+size[2])*.25-.39*size.min())
        peak=xyz(p.mean(axis=0)+np.array([[-1,-1],[1,-1],[1,1],[-1,1]])@np.array([ridge*run,normal*.123]),top)
        slope=np.stack([upper,upper_next,np.roll(peak,-1,axis=0),peak],axis=1)
        u=unit(upper_next-upper);v=unit(np.cross(unit(np.cross(u,peak-upper)),u))
        uv=np.stack([np.einsum('ijk,ik->ij',slope-upper[:,None,:],k) for k in [u,v]],axis=-1)/3.26
        material='slate_roof' if seed%7<5 else 'metal_roof'
        for piece in (m,m.lod,m.col):
            add_panels(piece,material,slope,uv)
            add_panels(piece,material,[peak],peak[:,:2]/3.26)
    else:
        cap=np.array(list(roof_panels(q,eave)))
        for piece in (m,m.lod,m.col):add_panels(piece,'membrane_roof',cap,cap[:,:,:2]/4.2)
    # Ground floors, timber cladding and rooflines. Quads face out of
    # the footprint. Only the exterior walls and roof carry collision.
    u=unit(upper_next-upper);n=np.cross(u,Z)
    tile=np.stack([upper+Z*(top-eave if not hip else .016)-.058*n,upper_next+Z*(top-eave if not hip else .016)-.058*n,upper_next+Z*(top-eave if not hip else .016)+.089*n,upper+Z*(top-eave if not hip else .016)+.089*n],axis=1)
    add_panels(m,'iron' if hip else 'aluminium',tile[:,::-1],tile[:,::-1,:2]/4.)
    add_panels(m,'iron' if hip else 'jamb',np.stack([upper-.178*Z+.09*n,upper_next-.178*Z+.09*n,tile[:,2],tile[:,3]],axis=1),uv[:,:4] if not hip else tile[:,:,:2])
    if h<2.38 or q.area<19.:return
    heights=eave-level
    floors=max(1,int(round(heights/3.05)))
    pitch=heights/floors
    d_idx=int(size.argmax())
    win=[];panes=[];sills=[];midbars=[]
    def quad(c,f,w,h):
        return [c-f*w*.5-Z*h*.5,c+f*w*.5-Z*h*.5,c+f*w*.5+Z*h*.5,c-f*w*.5+Z*h*.5]
    for j,l in enumerate(size):
        if l<2.35:continue
        count=max(1,int(l/(2.88+seed%5*.15)))
        width=min(2.37,l/count*.554)
        tall=min(1.67,pitch*.486)
        a=upper[j]-Z*heights
        for k in range(floors):
            for g in range(count):
                v=a+(g+.5)*u[j]*(l/count)+Z*(k+.54)*pitch+n[j]*.031
                if k==0 and j==d_idx and g==0 and pitch>2.16:
                    c=v+Z*(1.061-.54*pitch)
                    start,end=[(.504,.653),(.660,.824),(.831,.995)][seed%3]
                    add_panels(m,'doors',[quad(c,u[j],1.03,2.135)],[[start,.507],[end,.507],[end,.887],[start,.887]])
                    continue
                if g>0 and seed%5==1 and j%2==0 and (g+1)%2==0:continue
                win.append(quad(v,u[j],width+.103,tall+.10))
                panes.append(quad(v+.022*n[j],u[j],width,tall))
                midbars.append(quad(v+.037*n[j],u[j],.047,tall))
                sills.append(quad(v-(.5*tall+.046)*Z+.066*n[j],u[j],width+.18,.084))
        if (not hip and l>6.2 and floors>1 and seed%3!=0 and u[j,1]>.46):
            for k in range(1,floors):
                c=a+u[j]*.5*l+n[j]*.32+Z*(k*pitch-.036)
                m.box('concrete',c,u[j]*l*.91,-n[j]*.705,.135*Z)
                m.box('aluminium',c+.347*n[j]+.54*Z,u[j]*l*.91,-n[j]*.043,1.047*Z)
    glaze=['curtain_sky','curtain_warm','curtain_slate','curtain_sky'][seed%4]
    for mat,faces in [('window_border',win),(glaze,panes),('aluminium',midbars),('jamb',sills)]:
        if faces:
            uv=np.tile([[0,0],[1,0],[1,1],[0,1]],(len(faces),1))
            add_panels(m,mat,faces,uv)
    if panes:
        add_panels(m.lod,glaze,panes,np.tile([[0,0],[1,0],[1,1],[0,1]],(len(panes),1)))
def make(ms,props,work):
    bygrid={}
    polys=[]
    for name,q,h in select()[0]:
        x,y=q.centroid.coords[0]
        k=int(np.floor((y+355.)/112.))
        p=np.array(q.exterior.coords)[:-1]
        z0=sample(work.h,*p.T)
        if np.ptp(z0)>3.1:continue
        if k not in bygrid:
            m=Mesh('nishi_'+str(k),'None','ss14_neighborhood')
            m.lod=Mesh('far_'+str(k))
            m.threshold=199
            ms.append(m);bygrid[k]=m
        building(bygrid[k],int(name.split('-')[-1]),q,h,np.median(z0)+.067,z0.min()-.469)
        polys.append(q)
    work.properties=sh.STRtree(polys)
    print('West embankment infill',len(polys),'buildings',len(bygrid),'tiles',sum(len(m) for m in bygrid.values()),'quads',flush=True)

