"""Spectator galleries and event staff. See the 2025 Shirahama seating
plan (p.2), the views from the south lawn and the Kuzumi bridge photograph.
The diagram identifies the occupied edges and chair rows, not a head count.
"""
from dataclasses import dataclass
from collections import Counter
from scipy.spatial import cKDTree
from pathlib import Path
import numpy as np
import json
from surfaces import main,stages3,br,bd,bn,unit,left,inv,dist
from fabric import ART,Z,Mesh,xyz,shape,orient,key,uid
from furnish import place,asset,ground
from people import actor,texture,STYLES

PUBLIC='ss14_public'
@dataclass
class Lineup:
    name:str
    path:object
    face:int
    fence:str='tape'
    seats:int=2
    rear:int=1
    fill:float=.75
    bank:bool=False

def borders():
    from skyhall import loc
    def forecourt(path):return loc(*np.array(path).T)
    def west(path):return br(*np.array(path).T)
    # Follow the barriers at the gym and on both sides of the warming
    # loop. The regroup lanes and the opening by the plaza stay vacant.
    yield Lineup('sky_access',forecourt([(-79.65,34.),(-79.65,-39.7),(-18.,-39.7)]),1,'grid',0,0)
    yield Lineup('sky_plaza_w',forecourt([(-76.,31.84),(-49.36,31.84)]),-1,'tape',0,5,0.92)
    yield Lineup('sky_plaza_e',forecourt([(-37.9,31.84),(-11.,31.84)]),-1,'tape',0,5,0.92)
    yield Lineup('sky_warm_w',forecourt([(-6.37,6.1),(-6.37,31.2),(-5.5,40.2),(-2.84,46.59)]),-1,'grid',0,5,0.95)
    yield Lineup('sky_warm_e',forecourt([(5.77,-38.56),(5.77,19.38),(8.61,21.55),(22.36,21.55)]),1,'grid',0,5,0.95)
    yield Lineup('sky_hall',forecourt([(-18.,55.98),(17.7,55.98)]),-1,'grid',0,5,0.95)
    yield Lineup('sky_exit',forecourt([(9.46,-36.44),(24.32,-26.27),(53.11,-26.32)]),-1,'tape',0,5,0.91)
    yield Lineup('sky_start',main(np.array([58.,67.,74.,80.,86.]),np.array([8.19,8.11,7.83,7.61,7.16])),-1,'tape',0,5,0.93,True)
    # Two oblique chair runs seen from the footbridge, and the short
    # cross row facing the oval. Leave room for the paths on the perimeter.
    yield Lineup('south_wing_w',[(-86.,-60.),(-76.05,-91.02),(-62.26,-126.84)],-1,'tape',2,5,0.96)
    yield Lineup('south_wing_e',[(-53.16,-123.51),(-45.7,-99.03),(-38.63,-88.53),(-27.23,-80.76),(-24.,-64.25)],-1,'tape',2,5,0.971)
    yield Lineup('south_oval',[(-83.95,-53.5),(-52.21,-53.75),(-24.43,-56.3)],1,'tape',2,6,0.957)
    # The public stands on the closed crown of the levee. The sloping
    # blockwork is below the tape on the east and the paths stay empty.
    yield Lineup('descent',[(-116.98,-142.),(-117.10,-133.8),(-118.34,-109.),(-120.01,-86.),(-121.42,-68.8)],-1,'tape',2,5,0.961)
    # The five spectator frontages below are continuous turf. Leave the
    # west walking path and equipment bay clear. No public on the stairs.
    yield Lineup('oval_north',[(-79.7,99.7),(-62.4,100.4),(-37.,100.7),(-13.1,101.6),(-1.05,105.57)],-1,'grid',2,6,0.964)
    yield Lineup('river_south',[(3.9,112.),(6.45,132.2),(9.8,155.),(11.82,174.42)],-1,'tape',2,6,0.972)
    yield Lineup('lawn_rail',west([(-83.72,-29.45),(-73.28,-29.45)]),1,'grid',0,6,0.973)
    yield Lineup('lawn',west([(-72.06,-30.88),(-60.68,-30.94),(-43.,-29.2),(-34.,-26.62),(-12.,-25.61),(8.95,-25.91)]),1,'tape',2,8,0.993)
    # North enclosure. Two gaps near the first-aid canopies and one at
    # the far gate. The long east row is visible in the side camera.
    yield Lineup('north_lawn',[(-47.35,264.3),(-25.82,262.33),(-2.2,260.16),(21.7,259.71),(26.22,265.4)],-1,'grid',2,8,0.989)
    yield Lineup('north_river_a',[(28.64,272.25),(35.45,301.),(43.6,330.42),(53.22,367.66)],-1,'tape',2,6,0.974)
    yield Lineup('north_river_b',[(54.82,374.73),(63.4,408.),(64.83,439.57),(62.6,460.6)],-1,'tape',2,6,0.969)
    yield Lineup('north_turn',[(60.26,467.3),(43.2,476.95),(22.9,485.64)],-1,'grid',2,7,0.977)
    yield Lineup('north_infield_a',[(14.75,483.2),(-1.27,448.3),(-18.5,404.03),(-29.2,370.72)],-1,'tape',2,6,0.963)
    yield Lineup('north_infield_b',[(-31.72,362.77),(-39.5,338.9),(-51.8,317.16),(-52.56,289.1),(-51.,272.28)],-1,'tape',2,7,0.984)
    yield Lineup('north_bank',[(-71.5,352.85),(-58.45,387.32),(-38.74,439.29),(-10.33,499.75)],-1,'tape',2,6,0.951)
    yield Lineup('north_outer',[(19.7,525.6),(43.2,516.11),(67.1,505.54)],-1,'tape',2,6,0.958)

def barriers(ms,props,work):
    from landscape import fence
    ribbon=Mesh('spectator_ribbon','None',PUBLIC)
    for run in borders():
        if not (run.seats and run.fence=='tape'):
            fence(props,work,run.path,run.fence,run.bank,.66 if run.seats else 1.)
            continue
        # The park's low spectator tape clears the seated sightline. Each
        # run stops before the next walkway. Do not bridge the access gaps.
        poles=[run.path[0]]
        for x,y in zip(run.path,run.path[1:]):
            count=max(1,int(round(np.linalg.norm(np.subtract(y,x))/4.7)))
            poles.extend(np.linspace(x,y,count+1)[1:])
        p=xyz(np.array(poles),terrain(work,poles))
        ribbon.beam('stake',p-Z*.046,p+Z*.81,.028)
        a,b=p[:-1]+Z*.514,p[1:]+Z*.514
        k=np.linspace(0.,1.,5)[None,:,None]
        line=a[:,None,:]*(1.-k)+b[:,None,:]*k-Z*(.23*k*(1.-k))
        side=unit(np.cross(Z,b-a))
        # A continuous tape across the sag, with two tightly folded ends.
        for curve,t in zip(line,side):
            ribbon.sweep('spectator_green',curve,t,Z,[(-.005,-.029),(.005,-.029),
                (.005,.029),(-.005,.029)],caps=True)
        ribbon.beam('white_shell',p+Z*.461,p+Z*.543,.038)
    ms.append(ribbon)

def staffing():
    from skyhall import loc,E,N
    for u,v in [(-51.53,-7.82),(-51.67,-6.39),(-51.62,-5.24),(-51.72,-4.15),
                (-52.01,2.96),(-52.13,4.18),(-52.93,5.83),(-52.54,7.02)]:
        yield br(u,v),-bd
    for x,y in [(-59.38,262.77),(-58.,262.32),(-50.3,265.24),(-47.73,265.84),
                (-83.4,-133.2),(-81.91,-133.02),(-37.5,257.42),(-36.5,257.12)]:
        yield np.array([x,y]),-bn
    for x,y in [(-8.7,3.84),(-10.8,4.),(-40.3,27.8),(-40.3,26.6),(-16.47,4.2)]:
        yield loc(x,y),-E if x<-30. else -N
    for s,d in [(41.36,4.46),(43.12,4.67),(46.67,4.61),(48.4,4.77)]:
        yield main(s,d),-main.N(s)
    for u,v in [(371.25,5.73),(373.29,5.76),(377.68,5.62)]:
        yield br(u,v),-bn

def candidates():
    rng=np.random.default_rng(2025110801)
    out=[]
    # Protect seats and the first row before filling gaps behind them.
    for i,(x,t) in enumerate(staffing()):
        out.append(('crew','staff',i%6,x,t,rng.uniform(.945,1.055),0.,i,False))
    for run in borders():
        p=np.array(run.path)
        line=dist(p)
        full=line[-1]
        for row in range(run.seats+run.rear):
            sitting=row<run.seats
            back=row-run.seats
            depth=1.13+1.03*row if sitting else (.68 if run.fence=='grid' else .76)+1.14*run.seats+.721*back
            sep=.705 if sitting else .651
            count=int((full-1.35)/sep)
            last=-1
            stagger=0. if sitting else (.16 if row%2 else -.16)
            for i,k in enumerate(np.linspace(.73,full-.73,count)):
                # Keep real cross-aisles and gaps at the ends of each run.
                if k>16. and k%27.5<1.69 and full-k>3.1:continue
                # Small groups on the back edge leave an uneven outline.
                w=.5+.5*np.sin(k*.536+full*.071)
                prob=.991 if sitting else run.fill-(.047+.312*w if back==run.rear-1 else .028*w)
                if rng.random()>prob:continue
                kind=('empty' if rng.random()<.022 else 'seat') if sitting else 'stand'
                q=k+stagger+rng.uniform(-1.,1.)*(.01 if sitting else .033)
                j=np.searchsorted(line,q)-1
                t=unit(p[j+1]-p[j]);n=run.face*left(t)
                pos=p[j]+t*(q-line[j])-n*(depth+rng.uniform(-1.,1.)*(.033 if sitting else .079))
                angle=rng.uniform(-.127,.127) if sitting else rng.uniform(-.297,.297)
                n=n*np.cos(angle)+left(n)*np.sin(angle)
                total=STYLES['seat' if sitting else 'stand']
                index=int(rng.integers(total))
                if index==last:index=(index+9)%total
                last=index
                height=rng.uniform(.936,1.047) if sitting else rng.uniform(.878,1.066)
                out.append((run.name,kind,index,pos,n,height,depth,row,run.bank))
    # A rear standing group must not displace the adjacent front seats
    # where the triangle and the legs of the northern loop come together.
    out.sort(key=lambda c:(0 if c[1]=='staff' else 2 if c[1]=='stand' else 1,c[7]))
    return out

def space(c,props,work):
    # Cull candidates against the actual stage, folded furniture, hedge
    # islands and tree trunks. Chairs use their complete occupied footprint.
    from skyhall import pregrid
    q=np.array([v[3] for v in c])
    refs=np.vstack([stages3()[0][:,:2],pregrid(pregrid.samples(.31))])
    road=cKDTree(refs).query(q)[0]
    barrier=[]
    for entry in json.loads(Path('block_layout.json').read_text()):
        name,x,y,z,u,v,w,d=entry
        if z>15. and y>145:continue
        barrier.extend(((x+a*u,y+a*v) for a in [-.61,0,.61]))
    wall=cKDTree(barrier).query(q)[0]
    clear=np.ones(len(c),bool)
    pts=cKDTree(q)
    for path,trees in work.plantings.items():
        if not trees:continue
        margin=1.79 if 'bush' in path or 'fern' in path else 1.47
        nearby=pts.query_ball_point([o['pos'][:2] for o in trees],margin)
        for k in nearby:clear[k]=False
    for o in props:
        path=Path(o.get('shapeName','')).stem
        if (path.startswith('s_spectator_') or not o.get('position') or
                o['__parent']=='ss14_ohashi_line'):continue
        if path.startswith('s_rally_gazebo_'):r=2.54
        elif 'floodlight' in path or 'pole_light' in path:r=1.19
        elif 'hedge' in path:r=1.97
        elif path=='toilet':r=1.35
        elif 'guardrail' in path:r=.87
        elif 'water_' in path:continue
        else:r=.81
        clear[pts.query_ball_point(o['position'][:2],r)]=False
    # The routes have different elevations at the bridge. The riverbank
    # stations are below the eastbound deck, so only check the ground here.
    u,v=inv(q).T
    dual=(abs(v)<31.)&(u>-97.)&(u<67.)
    low=stages3()[0]
    road[dual]=cKDTree(low[low[:,2]<14.,:2]).query(q[dual])[0]
    from civil import stand_edge
    selected=np.zeros(len(c),bool)
    for j,(zone,kind,num,pos,t,h,d,r,bank) in enumerate(c):
        if not clear[j]:continue
        if zone=='sky_start':
            s=main.near(pos)
            d=(pos-main(s))@main.N(s)
            if abs(d-stand_edge(s))<.30:continue
        if zone!='crew' and (road[j]<4.73 or wall[j]<1.31):continue
        if zone=='crew' and (road[j]<2.82 or wall[j]<.82):continue
        if selected[pts.query_ball_point(pos,.58 if kind=='stand' else .64)].any():continue
        selected[j]=True
    return selected


def terrain(work,p):
    from surfaces import base_z
    from ohashi import marshal_top
    q=np.array(p)
    g=ground(q,work)
    h=work.surface(g)
    u,v=inv(q).T
    below=(u>-94.)&(u<-46.)&(v>-16.)&(v<17.)
    if below.any():h[below]=base_z(q[below])
    onstop=(u>369.)&(u<388.)&(v>4.45)&(v<9.6)
    if onstop.any():h[onstop]=marshal_top(u[onstop])
    # The timekeepers stand on the raised walk under the pedestrian bridge.
    start_walk=(q[:,0]>-204.)&(q[:,0]<-195.)&(q[:,1]>-444.1)&(q[:,1]<-441.5)
    if start_walk.any():
        s=np.array([main.near(pt) for pt in q[start_walk]])
        h[start_walk]=main.z(s,main.edge(s,1)+.12)+.117
    if getattr(work,'bank',None) is not None:
        bank=work.bank(q)
        h=np.where(np.isfinite(bank),bank,h)
    return h

def model_set(ms,work):
    refs={}
    for kind,count in STYLES.items():
        for i in range(count):
            m=actor(i,kind)
            ms.append(m)
            refs[kind,i]='/'+ART+key(m.name)+'.dae'
    work.files[ART+'stands.color.dds']=texture()
    return refs

def batch_standing(props,changed):
    # Native spatial batches, with one shape per body style. The forest
    # renderer also supports static props. No wind, growth, or collision.
    # Keep individually tilted chairs, seated visitors and course officials
    # in the scene tree. Only the standing rows use uniform scaling.
    from site_data import z,b
    from collections import defaultdict
    path=b+'art/forest/managedItemData.json'
    types=json.loads(z.read(path));rows=defaultdict(list);keep=[]
    for o in props:
        if o['__parent']!=PUBLIC or '/rj25_fan_stand_' not in o['shapeName']:
            keep.append(o)
            continue
        n=Path(o['shapeName']).stem.replace('rj25_fan_stand_','rj25_gallery_')
        if n not in rows:
            assert n not in types
            types[n]=dict(name=n,internalName=n,shapeFile=o['shapeName'],persistentId=uid('type_'+n),
                          collidable=False,windScale=0,branchAmp=0,trunkBendScale=0,detailAmp=0,
                          radius=.25,**{'class':'TSForestItemData'})
        scale=o['scale']
        assert min(scale)==max(scale) and o['collisionType']=='None'
        rows[n].append(dict(ctxid=0,pos=o['position'],rotationMatrix=o['rotationMatrix'],scale=scale[0],type=n))
    changed[path]=json.dumps(types,indent=2).encode()
    for n,items in rows.items():
        changed[b+'forest/'+n+'.forest4.json']=(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in items)).encode()
    print('Grouped standing spectators',len(props)-len(keep),'styles',len(rows),flush=True)
    return keep

def make(ms,props,work):
    refs=model_set(ms,work)
    choices=candidates()
    use=space(choices,props,work)
    q=np.array([r[3] for r in choices])
    n=np.array([r[4] for r in choices]);t=left(n)
    # Height at the floor contact and the four support points of the chair.
    samples=np.stack([q,q+n*.222+t*.197,q+n*.222-t*.197,q-n*.222-t*.197,
        q-n*.222+t*.197,q+t*.134,q-t*.134,q+n*.438],axis=1)
    z=terrain(work,samples.reshape(-1,2)).reshape(samples.shape[:2])
    stable=np.ptp(z[:,1:5],axis=1)
    stand=np.ptp(z[:,5:7],axis=1)
    plan=[];counts=Counter();classes=Counter()
    for j in np.flatnonzero(use):
        section,kind,k,p,axis,stature,depth,idx,bank=choices[j]
        chair=kind in ('seat','empty')
        if chair:
            # The chair feet have a wide base. Leave gaps on broken or
            # steep ground rather than suspending seats above the grass.
            if section=='north_outer' and 53.7<p[0]<55.27:continue
            if stable[j]>.052 or abs(z[j,7]-z[j,0])>.076:continue
            h=float(np.median(z[j,:5]))
            lean=(z[j,1]+z[j,2]-z[j,3]-z[j,4])/.888
            tilt=(z[j,1]+z[j,4]-z[j,2]-z[j,3])/.788
            dx=unit(xyz(axis,lean))
            dz=unit(np.cross(dx,xyz(left(axis),tilt)))
            r=orient(dx,np.cross(dz,dx),dz)
        else:
            if stand[j]>.043 or abs(z[j,0]-np.mean(z[j,5:7]))>.04:continue
            h=float(np.mean(z[j,5:7]))
            dz=Z
            r=orient(axis)
        loc=xyz(p,h)
        suffix=section+'_'+str(j).zfill(5)
        if chair:
            props.append(shape('chair_'+suffix,asset('s_rally_fold_chair_01'),loc-.004*Z,r,[.92,.777,1.],group=PUBLIC))
            classes['chair']+=1
        if kind!='empty':
            sc=[stature,stature,stature] if not chair else [.996,stature,1.+.47*(stature-1.)]
            base=loc+dz*(.84*sc[2]-.011)
            props.append(shape('visitor_'+suffix,refs[kind,k],base,r,sc,group=PUBLIC))
            counts[section]+=1
        classes[kind]+=1
        plan.append([section,kind,k,*p.round(4),round(h,5),*axis.round(5),idx,str(j).zfill(5)])
    Path('public_layout.json').write_text(json.dumps(plan,separators=(',',':')))
    print('Spectator sections',dict(counts),'placements',dict(classes),flush=True)

