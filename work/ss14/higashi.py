"""East-bank infill, using 2023 Toyota City PLATEAU footprints and heights.
Retain the agricultural blocks. Outbuildings on the edges are deliberately
sparse. House colours, roof profiles and windows are approximations.
"""
import json
from collections import Counter,defaultdict
import numpy as np
import shapely as sh
from fabric import Mesh,Z,unit,xyz
from earthwork import sample
from site_data import data,path
from landscape import Garden,BUSH,NAMES,SMALL,SCRUB
from ohashi import spacing
import neighborhood as hood
import kamo_road as k
import kamo_river as river
import liaison as l

bounds=(191.,-774.,1279.,723.)
tiles=('52375103','52374193','52374194','52375104')

def vicinity():
    return sh.union_all([sh.LineString(k.spine(k.rows())[:,:2]),
        sh.LineString(l.park.path(spacing(0,l.park.L,3.))),
        sh.LineString(l.section(spacing(174.,391.,3.))[:,:2]),
        sh.LineString(k.runout(k.runout.samples(3.))),
        *[sh.LineString(a(a.rows())[:,:2]) for a in k.branches()]])

def select(work,records=None):
    raw,public=hood.existing(bounds)
    work.east_frontages=raw,public
    scenery=vicinity()
    osm=json.loads((data/'osm.json').read_text(encoding='utf8'))
    park=next(sh.Polygon(path(o)).buffer(.78) for o in osm if str(o['id'])=='1431925679')
    stats=Counter()
    if records is None:records=hood.records(bounds,tiles)
    keep=[];occupied=defaultdict(list)
    for name,q,h in records:
        key=int(name.rsplit('-',1)[1])
        x,y=q.centroid.coords[0]
        d=q.distance(scenery)
        # Beyond the first streets, keep just the skyline of the distant
        # high ground. The original 2 km map boundary is unchanged.
        if d>435. or x>1190. or y<-651. or y>632. or x<216.:
            stats['distant']+=1;continue
        if key in {176695,175235,177479} or q.intersects(park):
            stats['venue']+=1;continue
        if h<1.805 or h>34. or (q.area<18. and d>205.):
            stats['size']+=1;continue
        if len(raw.query(q,predicate='dwithin',distance=.53)):
            stats['existing']+=1;continue
        if len(public.query(q,predicate='dwithin',distance=.17)):
            stats['street']+=1;continue
        # Reserve the actual road and apron grids, not just the OSM axes.
        samples=np.array(q.segmentize(1.04).exterior.coords)
        if sample(work.d,*samples.T).min()<2.45:
            stats['curb']+=1;continue
        px,py=q.bounds[:2];to,up=q.bounds[2:]
        cells=[(i,j) for i in range(int(px//36),int(to//36)+1)
                     for j in range(int(py//36),int(up//36)+1)]
        if any(q.distance(other)<.093 for c in cells for other in occupied[c]):
            stats['touching']+=1;continue
        z=sample(work.h,*samples.T)
        if np.ptp(z)>min(3.55,.61*h):
            stats['slope']+=1;continue
        if sh.minimum_clearance(q)<.045:
            stats['sliver']+=1;continue
        for c in cells:occupied[c].append(q)
        keep.append((key,q,h,float(np.median(z))+.064,float(z.min())-.597,d))
    return keep,stats

def houses(ms,work,records=None):
    chosen,stats=select(work,records)
    blocks={}
    outlines=[]
    for key,poly,h,base,foot,station in chosen:
        x,y=poly.centroid.coords[0]
        cell=int(x//132),int((y+660.)//132)
        if cell not in blocks:
            suffix='%02d_%02d'%cell
            m=Mesh('higashi_'+suffix,'None','ss14_neighborhood')
            m.lod=Mesh('distant_higashi_'+suffix)
            m.threshold=211
            blocks[cell]=m
        m=blocks[cell]
        if key==178340:
            # The narrow white three-storey frontage opposite the traffic
            # signals has a sky-coloured fascia visible over the guard rail.
            hood.building(m,178341,poly,h,base,foot)
            nose=np.array([395.1,-250.7,base+h])
            along=unit([.565,.825,0.]);out=np.cross(Z,along)
            p=nose+along*4.16
            for obj in (m,m.lod):
                obj.box('porcelain',p+Z*.884,along*8.37,out*4.91,Z*1.838)
                obj.box('kamo_sign',p+Z*.886+out*2.47,along*8.2,out*.045,Z*1.53)
                obj.box('kamo_sign',p+Z*.886-along*4.2,along*.047,out*4.85,Z*1.53)
            m.box('porcelain',p+2.507*out+.474*Z,along*7.99,out*.044,Z*.106)
            m.box('porcelain',p-4.235*along+.474*Z,along*.044,out*4.76,Z*.106)
            m.box('aluminium',p+Z*1.843,along*8.45,out*4.97,Z*.091)
        elif station>247.:
            # The second and third streets need only the actual silhouettes
            # and window strips. One mesh per block, no extra LOD.
            house=Mesh('outer')
            house.lod=Mesh('silhouette')
            hood.building(house,key,poly,h,base,foot)
            m.parts.extend(house.lod.parts)
            m.lod.parts.extend(house.lod.parts)
            m.col.parts.extend(house.col.parts)
        else:
            hood.building(m,key,poly,h,base,foot)
        outlines.append(poly)
    for cell,m in blocks.items():
        if len(m)==len(m.lod):
            m.lod=None
        ms.append(m)
    work.properties=sh.STRtree([*work.properties.geometries,*outlines])
    print('Toyota east bank',len(chosen),'PLATEAU roof outlines',len(blocks),
          'blocks',sum(len(m) for m in blocks.values()),'quads',stats,flush=True)
    return outlines


def edges(work):
    # Seen from the paddocks, deep stands of broadleaf trees read as a
    # boundary behind the fields, not a line of houses on every parcel.
    from service_park import outline,U,V,SO
    old=work.plantings
    g=Garden(work)
    g.out=work.plantings=old
    rng=g.rng=np.random.default_rng(11082025)
    taken,roads=work.east_frontages
    n0=sum(map(len,old.values()))
    def add(group,p,scale,margin=4.8):
        p=np.asarray(p).reshape(-1,2)
        x,y=p.T
        ok=(x>189.)&(x<1252.)&(y>-728.)&(y<705.)
        tall=group is NAMES or group is SMALL
        for tree,r in [(work.properties,2.1 if tall else .79),
                       (taken,2.05 if tall else .51),(roads,2.34 if tall else .95)]:
            ix,j=tree.query(sh.points(p),predicate='dwithin',distance=r)
            ok[ix]=False
        g.add(group,p[ok],scale,margin)
    def grove(x,y,a,b,n,size=(.647,1.13),density=.88):
        theta=rng.uniform(0.,np.pi*2.,n)
        radius=rng.uniform(.0,1.,n)**.52
        p=np.stack([x+np.cos(theta)*a*radius,y+np.sin(theta)*b*radius],axis=1)
        # Avoid clusters of trees sprouting from the same square metre.
        keep=[]
        for q in p:
            if all((z-q)@(z-q)>21.6 for z in keep):keep.append(q)
        p=np.array(keep)
        c=rng.random(len(p))<density
        add(NAMES,p[c],size)
        add(SMALL,p[~c],(.689,1.12))
        add(BUSH,p[::2]+rng.uniform(-3.,3.,(len(p[::2]),2)),(.53,.87),3.88)
    # Stands behind Route 301, the shrine hill and the outside of the bend.
    for zone in [(504,-267,38,36,93),(488,-240,18,26,23),
                 (557,-283,55,18,47),(618,-336,38,21,34),(494,-350,20,63,43),
                 (513,-473,34,69,79),(703,-432,54,39,63),
                 (806,-528,61,63,82),(893,-522,59,26,48),
                 (971,45,49,40,69),(966,-35,22,39,38),
                 (1091,-112,59,48,83),(1128,-200,37,112,103),
                 (1046,-323,32,94,80),(995,-404,40,47,44),
                 (1112,478,36,86,81),(397,403,20,22,20),
                 (634,389,29,19,16),(582,372,52,12,24),
                 (235,-269,25,42,24),(263,-358,17,68,36)]:
        grove(*zone)
    # East and south service perimeter, leaving the access lane and
    # sight triangles clear. Follow the tapering parking apron.
    for left,lo,hi in [(True,49.,165.),(False,47.,181.)]:
        col=1 if left else 2
        sign=-1 if left else 1
        for group,step,dist,sc in [(NAMES,12.7,6.82,(.61,.883)),(BUSH,1.24,3.32,(.38,.664))]:
            s=spacing(lo,hi,step)
            x=np.interp(s,*outline[:,[0,col]].T)+sign*dist
            p=np.stack([x,s],axis=1)+rng.uniform(-.58,.58,(len(s),2))
            add(group,p,sc,4.59 if group is NAMES else 2.08)
    for side in [-1.,1.]:
        for group,step,dist,sc in [(SMALL,13.6,53.13,(.687,.993)),(BUSH,1.35,50.45,(.4,.612))]:
            u=spacing(-43.,31.,step)[:,None]
            p=SO[:2]+u*U[:2]+side*dist*V[:2]
            add(group,p+rng.uniform(-.48,.48,p.shape),sc,4.38 if group is SMALL else 2.32)
    for a,b in [(-43.,5.3),(29.44,41.)]:
        v=spacing(a,b,1.39)
        u=np.interp(v,[-47.,-38.,30.,43.,47.],[29.,37.,55.,54.,48.])+3.63
        p=SO[:2]+u[:,None]*U[:2]+v[:,None]*V[:2]
        add(BUSH,p+rng.uniform(-.43,.43,p.shape),(.418,.621),2.42)
        add(SMALL,p[4::10]+U[:2]*2.14,(.649,.795),4.67)
    for u in [(-163.,-97.),(-92.,-34.)]:
        t=spacing(*u,10.7)
        p=np.stack([232.+.111*(t+110.),t],axis=1)
        add(NAMES,p,(.548,.81))
    for z0 in [(697.,159.,12.,31.,15),(703.,79.,10.,28.,12),
               (655.,200.,24.,8.,12),(610.,207.,25.,8.,11),
               (646.,297.,14.,48.,20),(619.,343.,30.,12.,17),
               (618.,34.,8.,14.,6),(601.,12.,9.,18.,8),
               (357.,-142.,7.,19.,8),(239.,-193.,15.,10.,7),
               (451.,-180.,11.,17.,14),(473.,-213.,7.,21.,12),
               (407.,-187.,11.,12.,9)]:
        grove(*z0,(.516,.827),.63)
    # Low, discontinuous reed beds. The two bridge openings remain clear.
    for sign in [-1.,1.]:
        for a,b in [(301.,317.),(349.,724.),(780.,946.)]:
            u=rng.uniform(a,b,int((b-a)*.30))
            v=rng.uniform(3.82,10.45,len(u))*sign
            heading=river.course(u,1)
            p=np.stack([u,river.course(u)],axis=1)+v[:,None]*unit(np.stack([-heading,np.ones_like(u)],axis=1))
            for j in range(2):
                add(SCRUB,p+rng.uniform(-1.05,1.05,p.shape),(.395,.77),3.01)
            add(BUSH,p[::6],(.338,.628),4.24)
    for x,y in [(703.,-47.),(661.,-113.),(580.,-154.),(544.,-194.),
                (887.,-145.),(912.,-198.),(942.,-66.),(924.,-295.),(827.,-366.)]:
        grove(x,y,8.,9.,5,(.51,.697),.43)
    print('Kamo plantings',sum(map(len,old.values()))-n0,flush=True)

