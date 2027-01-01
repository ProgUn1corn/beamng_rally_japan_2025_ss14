"""Tree groups, levee thickets and spectator fences. Reference installed assets only."""
from surfaces import *
from fabric import *
from ohashi import D,N,spacing
from site_data import z,b
from earthwork import sample,xmin,ymin
from furnish import place,ground,asset,CONTROL,FAN
from collections import defaultdict
PARK='ss14_landscape'
NAMES=['oak_large_a','oak_large_b','oak_large_c','beech_large_b','beech_large_c']
SMALL=['oak_sml_a','oak_sml_b','beech_small_c','aspen_small_c']
BUSH=['beech_bush_c','oak_bush_c','aspen_bush_b','oak_bush_b']
SCRUB=['oak_bush_a','beech_bush_a','lush_ferns_01_a','lush_ferns_01_b','lush_ferns_02_a']
def linked(n):
    path=next(k for k in z.namelist() if k.endswith('/'+n+'.dae.link'))
    return '/'+path[:-5]
class Garden:
    def __init__(self,work):
        self.work=work
        self.rng=np.random.default_rng(20251108)
        self.out=work.plantings=defaultdict(list)
        self.paths={s:next(k for k in z.namelist() if k.endswith('_'+s+'.forest4.json')) for s in NAMES+SMALL+BUSH+SCRUB}
    def add(self,names,p,scale=(.87,1.06),minedge=1.5):
        v=np.asarray(p).reshape(-1,2)
        i,j=np.rint(v).astype(int).T
        mask=self.work.d[j-ymin,i-xmin]>=minedge
        v=v[mask]
        if not len(v):return
        base=sample(self.work.h,*v.T)
        rng=self.rng
        for q,h in zip(v,base):
            kind=rng.choice(names)
            url=self.paths[kind];sid=url.split('/')[-1].split('.')[0]
            sc=rng.uniform(*scale)
            p=xyz(q,h-(.13 if kind in NAMES+SMALL else .052)*sc)
            a=rng.uniform(-pi,pi)
            self.out[url].append(dict(ctxid=0,pos=row(p),rotationMatrix=orient([cos(a),sin(a)]),scale=round(sc,5),type=sid))
    def border(self,l,a,b,dir,d0,d1,names,n,sc,edge):
        s=self.rng.uniform(a,b,n)
        d=l.edge(s,dir)+dir*self.rng.uniform(d0,d1,n)
        self.add(names,l(s,d),sc,edge)
    def cluster(self,x,y,dx,dy,n,names,sc,edge=1):
        p=self.rng.normal(size=(n,2))
        p=p/(1.+np.linalg.norm(p,axis=1,keepdims=True)*.53)
        self.add(names,[x,y]+p*[dx,dy],sc,edge)
def greenery(props,work):
    g=Garden(work)
    # School, Sky Hall carpark entrance, and the edge of the canal.
    g.add(NAMES,main([6.,22.,30.,61.,78.,85.],[9.5,10.,10.2,9.1,9.7,10.24]),(.68,.81),3.7)
    g.add(SMALL,main([13.,41.,69.,104.,110.],[8.85,11.,9.3,9.,9.5]),(.78,1.06),3.7)
    for a,b0 in [(0,33.),(54.,86.),(101.,109.)]:
        g.border(main,a,b0,1,4.72,6.54,BUSH,round((b0-a)*1.4),(.32,.61),3.2)
        g.border(main,a,b0,1,4.09,5.37,SCRUB,round((b0-a)*1.3),(.48,.87),3.2)
    # Narrow regularly maintained hedge on the school side.
    ref=linked('cypress_hedge_3m')
    for a,b0 in [(1,12.),(18.,27.),(60.3,63.6),(74.,100.)]:
        s=spacing(a,b0,2.26)
        for i in (s[:-1]+s[1:])*.5:
            q=main(i,main.edge(i,-1)-3.41)
            p=ground(q,work);p[2]=main.z(i,main.edge(i,-1))+.072
            props.append(shape('school_hedge_'+str(len(props)),ref,p,orient(main.T(i)),[(s[1]-s[0])/2.24,.845,.645],group=PARK))
    for xy in [(-112,-423),(-117,-401),(-98,-508),(-111,-469),(-125,-482),(-119,-500),(-113,-527),(-128,-518),(-101,-534)]:
        g.cluster(*xy,4,5,3,SMALL,(.63,.89),3.3)
    g.border(main,148.,217.,-1,5.,9.5,BUSH,37,(.39,.78),3.)
    g.border(main,154.,218.,-1,.94,3.12,SCRUB,95,(.37,.89),1.0)
    g.border(main,269.,389.,-1,5.5,12.,BUSH,25,(.46,.85),3.0)
    # Trees beside the lower street and areas left as grass below the levee.
    g.add(NAMES,[(-153,-62),(-154,-42),(-157,-25),(-152,-18),(-151,-1),(-166,18),(-165,38),(-152,-107)],(.74,.93),3.2)
    g.border(main,652.,694.,1,3.12,6.,BUSH,39,(.35,.61),2.75)
    g.border(main,719.,781.,1,3.75,7.52,BUSH,46,(.49,.68),3.05)
    g.border(main,714.,779.,1,1.35,4.71,SCRUB,97,(.41,.89),1.)
    # Groups visible on the orthophoto, with large individual deciduous crowns.
    for (x,y) in [(-84.,-21.),(-69.,-43.),(-63.,-66.),(-69.,-89.),(-60.,98.),(12.,-2.),(21.,89.),(38.,117.),(9.,139.),(44.,145.),(43.,19.),(53.,71.)]:
        g.add(NAMES,[[x,y]],(1.01,1.28),3.24)
        g.cluster(x,y,4.,3.,4,BUSH,(.32,.59),1.7)
    g.add(SMALL,[[14,52],[16,73],[13,16],[13,-19],[24,102],[14,112],[23,147],[28,165]],(.84,1.23),3.05)
    # Dense southern curve under the wider road bridge. Keep the field side open.
    for x,y in [(-23,-138),(-15,-123),(-9,-147),(1,-113),(6,-139),(-12,-108),(-25,-109)]:
        g.cluster(x,y,8.1,9.,3,NAMES,(.62,.93),5.4)
        g.cluster(x,y,8.1,9.,9,BUSH,(.78,1.32),1.33)
    g.border(main,991.,1098.,-1,1.55,6.25,BUSH,117,(.66,1.25),1.43)
    g.border(main,1003.,1098.,-1,.76,3.3,SCRUB,162,(.48,1.04),.79)
    g.border(main,1012.,1048.,1,.81,1.69,SCRUB,61,(.56,1.16),.81)
    g.border(main,1076.,1127.,-1,2.43,6.38,BUSH,25,(.38,.98),1.83)
    g.border(main,1076.,1148.,-1,1.26,3.81,SCRUB,63,(.46,.83),1.14)
    g.border(river,4.,125.,-1,3.4,10.4,BUSH,40,(.41,.99),2.42)
    g.border(river,4.,124.,-1,1.04,4.64,SCRUB,69,(.34,.76),1.02)
    # Floodplain woodland forms a continuous screen north of the stadium.
    for x,y,n in [(57,247,3),(73,277,2),(94,336,3),(103,376,8),(99,409,12),(105,439,10),(104,473,9),(93,498,6),(89,521,7)]:
        g.cluster(x,y,10.8,19.4,n,NAMES,(.63,1.26),4.2)
        g.cluster(x,y,12.2,21.3,n+2,SMALL,(.67,1.34),3.2)
    for a,b0,d,n in [(20.,147.,3.2,54),(151.,177.,3.5,35),(178.,243.,1.95,156),(242.,287.,2.65,61)]:
        g.border(north,a,b0,-1,d,d+6.,BUSH,n,(.67,1.33),1.8)
        g.border(north,a,b0,-1,.93,3.6,SCRUB,n+29,(.39,.98),1.03)
    g.border(north,153.,264.,-1,4.11,8.34,SMALL,32,(.68,1.14),3.45)
    g.border(north,275.,309.,-1,5.14,7.1,BUSH,13,(.63,1.),2.6)
    g.add(SMALL,[(-87,476),(-96,416),(-103,364),(-111,347),(-112,308),(-119,275),(-126,246)],(.68,1.2),3.5)
    g.border(ramp,126.,182.,-1,7.,11.,BUSH,25,(.62,1.07),3.6)
    # Gallery woodland follows the edge of the channel in the GSI photo.
    # Keep trees back from the open west-bank path and the bridge sight lines.
    from yahagi import banks, margins
    rng=g.rng
    for side,ya,yb,n,kind,scale,inset in [
            (1,-548,-312,18,SMALL,(.72,1.14),8.5),
            (1,-154,153,54,NAMES,(.65,1.14),9.1),
            (1,224,493,44,NAMES,(.60,1.09),9.2),
            (-1,-154,-117,7,NAMES,(.55,.92),13.9),
            (-1,338,545,18,SMALL,(.59,.91),7.6)]:
        y=rng.uniform(ya,yb,n)
        x=banks(y)[:,int(side>0)]+side*(inset+rng.uniform(-2.2,5.,n))
        g.add(kind,np.c_[x,y],scale,4.4)
    for side in (1,-1):
        for ya,yb,count in [(-550.,-210.,74),(-154.,177.,88),(218.,550.,86)]:
            y=rng.uniform(ya,yb,count)
            x=banks(y)[:,int(side>0)]+side*rng.uniform(3.7,7.6,count)
            g.add(BUSH,np.c_[x,y],(.55,1.23),2.8)
    # Sky Hall esplanade, rows of pollarded trees around the parking aisles.
    from skyhall import loc
    g.add(SMALL,loc(np.array([-72.,-61.,-51.,-35.,-20.,-8.,3.,12.]),np.array([55.,54.,55.,54.,53.8,54.,55.,55.])),(.62,.88),2.95)
    g.add(SMALL,loc(np.array([-72.,-60.,-53.,-34.,-21.,-13.]),38.77),(.55,.77),2.65)
    g.add(SMALL,loc(np.array([-71.,-59.,-39.,-24.,-16.]),np.array([-45.63,-45.4,-44.,-44.,-43.])),(.45,.91),2.58)
    g.add(NAMES,loc(-81.15,np.linspace(-37.,32.,7)),(.46,.84),2.45)
    g.add(SMALL,loc(-6.96,np.array([-31.,-20.,-9.,9.57,27.32,34.])),(.36,.62),2.13)
    g.add(NAMES,loc(np.array([11.91,12.45,14.12,10.,17.,10.,11.57]),np.array([-28.,-18.,-7.,3.5,1.6,14.,19.])),(.48,.75),2.89)
    g.add(BUSH,loc(rng.uniform(6.5,17.,89),rng.uniform(-30,18.,89)),(.29,.75),1.97)
    g.add(BUSH,loc(rng.uniform(-75.,-15.,53),rng.uniform(37.,40.6,53)),(.34,.71),1.52)
    g.add(BUSH,loc(rng.uniform(-77.,-20.,81),rng.uniform(-47.,-42.3,81)),(.37,.54),2.3)
    g.add(BUSH,loc(-81+rng.uniform(-.5,.6,93),rng.uniform(-38.8,32.,93)),(.33,.77),1.83)
    g.add(BUSH,loc(rng.uniform(-74.,17.,35),rng.uniform(52.4,55.,35)),(.33,.69),2.39)
    # Ginkgo shade visible on both sides of the starting lights. At the
    # eastern end the trees stand closer to the apron than the forest mask.
    g.add(NAMES,main([57.93,66.1,74.15,83.19],[9.15,8.19,8.64,7.23]),(.68,.87),0.)
    g.add(SMALL,main([62.09,69.27,80.18,86.65],[6.86,9.22,7.55,7.28]),(.82,1.17),0.)
    g.add(SMALL,main([77.,84.5,92.1,99.5],[-8.38,-8.31,-8.49,-8.37]),(.837,1.08),.2)
    g.add(NAMES,main([28.13,38.22,54.61],[8.64,8.95,11.8]),(.74,.896),0.)
    for items in g.out.values():
        items[:]=[o for o in items if margins(*o['pos'][:2])<-1.68]
    # The existing western approach uses a terrain decal, outside the
    # mesh clearance mask. Keep the levee shrubs off this road as well.
    from bank_corner import _west_axis
    for group in g.out.values():
        group[:]=[v for v in group if not (247.<v['pos'][1]<328. and
                  abs(v['pos'][0]-_west_axis(v['pos'][1]))<4.85)]
    print('riverside planting',sum(map(len,g.out.values())),'items',flush=True)

def fence(props,work,chain,kind='grid',on_bank=False,height=1.):
    xy=np.array(chain)
    size=2. if kind=='grid' else 5. if kind=='tape' else 4.
    links={'grid':'s_spectator_grid_a_2m','tape':'s_spectator_tape_5m','tarp':'s_spectator_tarp_4m'}
    for start,end in zip(xy[:-1],xy[1:]):
        count=max(1,int(np.round(np.linalg.norm(end-start)/size)))
        p=np.linspace(start,end,count+1)
        a=ground(p,work)
        a[:,2]=work.surface(a)
        if on_bank and getattr(work,'bank',None) is not None:
            h=work.bank(p);a[:,2]=np.where(np.isfinite(h),h-.024,a[:,2])
        for i,(x,y) in enumerate(zip(a,a[1:])):
            d=unit(y-x)
            n=unit(np.cross(Z,d))
            scale=np.linalg.norm(y-x)/size
            assert .54<scale<1.53,(start,end,kind,scale)
            # Local -Y joins the adjacent panel. Local +X faces inwards.
            ref=links[kind]
            if kind=='grid' and i%7==2:ref='s_spectator_grid_b_2m'
            props.append(shape('spectator_'+str(len(props)),asset(ref),x,orient(n,-d),[1.,scale,height],group=FAN))
def stations(ms,props,work):
    from audience import barriers
    barriers(ms,props,work)
    # Marshal stations. Stock modular canopies remain paired with their frames.
    for i,(x,y,u) in enumerate([(-60.1,-107.5,1.27),(-57.9,-76.4,.021),(-44.,105.,.04),(-65.,167.,.02),(-9.,164.,1.48),(-35.,280.,-.11),(24.,278.,.12),(51.,459.,-.4),(27.,470.,-.37),(-64.,368.,1.19)]):
        axis=np.array([cos(u),sin(u)])
        p=ground([x,y],work)
        for part in ['frame','cover_dkblue']:place(props,'s_rally_gazebo_mod_'+part+'_3x3',p,axis,group=FAN)
        place(props,'s_rally_fold_table_01',p+xyz(left(axis),0)*.62,axis,group=FAN)
        for j in [-1.,1.]:
            place(props,'s_rally_fold_chair_01',p+xyz(axis,0)*.47*j,axis,group=FAN)
    # The service row behind the southern chairs, visible from Kuzumi.
    toilet=linked('toilet')
    for k in range(5):
        p=ground([-60.73-.13*k,-83.68-1.29*k],work)
        p[2]=work.surface(p)
        props.append(shape('portable_wc_'+str(k),toilet,p,orient([.995,-.1]),group=FAN))
    lamp=linked('pole_light_single')
    for l,rows in [(main,[(29.,1),(68.,1),(109.,1),(215.,-1),(514.8,1),(581.,1),(654.,1),(699.,1),(785.,-1)]),
                   (ramp,[(174.2,1),(198.4,-1)])]:
        for s,d in rows:
            side=l.N(s)*d
            p=l.P(s,l.edge(s,d)+d*.94)
            p[2]=min(p[2],work.surface(p))
            props.append(shape('light_mast_'+str(len(props)),lamp,p,orient(-side),[.764,.764,.789],group=PARK))
    for x,y in [(-73.,91.5),(-95.,-23.5),(23.,123.),(89.,459.),(5.,511.)]:
        p=ground([x,y],work)
        props.append(shape('park_mast_'+str(len(props)),lamp,p,orient([-1.,0.]),[.597,.6,.68],group=PARK))
def make(ms,props,work):
    work.bank=next((m.park_bank for m in ms if hasattr(m,'park_bank')),None)
    greenery(props,work)
    if work.bank is not None:
        for items in work.plantings.values():
            if not items:continue
            xy=np.array([o['pos'][:2] for o in items])
            h=work.bank(xy)
            for i in np.flatnonzero(np.isfinite(h)):
                items[i]['pos'][2]=round(h[i]-.077,5)
    stations(ms,props,work)

