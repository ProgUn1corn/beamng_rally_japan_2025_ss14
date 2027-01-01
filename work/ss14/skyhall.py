"""Sky Hall forecourt, regroup and tyre-warming area. Geometric layout
traced from GSI seamless photography. The temporary arrangement is approximate.
Positive X is east along the parking rows, positive Y points toward the hall.
"""
from surfaces import *
from fabric import *
from ohashi import spacing,slab,stepped_walk
O=np.array([-264.62,-408.5])
E=unit([1.,-.102]);N=left(E)
D=xyz(E,0);L=xyz(N,0)
EW=unit([1.,.164]);NW=left(EW)
def loc(x,y):return O+np.asarray(x)[...,None]*E+np.asarray(y)[...,None]*N
def local(p):return (np.array(p)[...,:2]-O)@np.stack([E,N]).T
def high(x,y):
    return 9.016+.00120*(x+45)+.0008*(y+26)+.326*smooth((x+35)/35)*smooth((y+48)/49)+.108*smooth((y-7)/42)
def lot(x,y):
    x,y=np.broadcast_arrays(x,y)
    return xyz(loc(x,y),high(x,y))
def entry(x,d):
    # X is local easting, d is measured perpendicular to the school street.
    x,d=np.broadcast_arrays(x,d)
    y=((main(0)-O)@NW + d - x*(E@NW))/(N@NW)
    z=9.040+.00092*(x+66.)-.0105*(np.hypot(d,.48)-.48)
    return xyz(loc(x,y),z)
def exit_y(x):
    return local(entry(x,3.7))[...,1]
def knots(a,l=5.):
    return np.unique(np.concatenate([spacing(x,y,l) for x,y in zip(a,a[1:])]))
def new_road(ms,n):
    m=Mesh('road_'+n,'Visible Mesh','ss14_surface')
    ms.append(m)
    return m
def island(m,mapping,frame):
    # A single road mesh carries the tyre from the asphalt across the
    # rounded concrete lip to the grass. Never put a wall below the lip.
    def rim(q):
        return np.concatenate((
            q[:-1,0],q[-1,:-1],q[:0:-1,-1],q[0,:0:-1],q[:1,0]))
    def strip(mat,rows):
        p=np.stack(rows,axis=1)
        # Counterclockwise around the island, then in towards the centre.
        m.grid(mat,p,mapping(p))
    # Use the perimeter of the grass grid for every ring. This keeps
    # material boundaries welded, including the closing seam.
    x=np.linspace(-1.,1.,len(frame))
    u=x[:,None]*np.sqrt(1-x[None,:]**2/2)
    v=x[None,:]*np.sqrt(1-x[:,None]**2/2)
    a,b=rim(u),rim(v)
    profile=[(0.,0.),(.055,.011),(.177,.079),(.242,.099),(.34,.099)]
    bands=[]
    for d,h in profile:
        bands.append(lot(10.57+(6.58-d)*a,36.34+(4.44-d)*b)+h*Z)
    strip('apron',[rim(frame),bands[0]])
    strip('concrete',bands)
    grass=lot(10.57+6.24*u,36.34+4.10*v)
    grass[...,2]+=.099+.311*(1.-u*u-v*v)
    assert np.allclose(rim(grass),bands[-1],rtol=0.,atol=1.e-10)
    m.grid('rivergrass',grass,mapping(grass))

def cutlot(ms,mapping):
    # Cut the central strip out of the main avenue at the two car-park mouths.
    # The pedestrian islands are separate from the driveable surface.
    m=new_road(ms,'sky_west')
    a=knots([-77.7,-60.6,-48.5,-39.3,-27.8,-9.5,-4.5,4.5,8.2,24.22],4.15)
    c=knots([-39.45,-34.,-6.3,4.3,14.95,22.29,24.,33.71,35.4,42.4,49.2],4.04)
    # Refine existing grid intervals around the warm-up island without
    # moving the driveway or the school street tie-in.
    def refine(axis,start,counts):
        extra=[np.linspace(axis[i],axis[i+1],count+1)[1:-1]
               for i,count in enumerate(counts,start)]
        return np.sort(np.concatenate([axis,*extra]))
    ix=np.searchsorted(a,1.5-1.e-6)
    iy=np.searchsorted(c,30.)
    a=refine(a,ix,[1,4,4,4,3])
    c=refine(c,iy,[4,2,5,5])
    x=(a[:-1]+a[1:])*.5
    y=(c[:-1]+c[1:])*.5
    X=x[:,None];Y=y[None,:]
    mask=((X<-9.5)&(Y<35.4))|((X>-48.5)&(X<-39.3))|(abs(X)<4.5)|((X<-4.5)&(Y>=42.4))|((X>=-9.5)&(X<-4.5)&(((Y>-6.3)&(Y<4.3))|((Y>14.95)&(Y<22.29))))|((X>4.5)&((Y>=24.)|((X<8.2)&(Y>=22.29))))
    # The outer service lane ends at the southern end of the trigger aisle.
    pts=lot(a[:,None],c[None,:])
    assert mask[ix:ix+16,iy:iy+16].all()
    mask[ix:ix+16,iy:iy+16]=False
    island(m,mapping,pts[ix:ix+17,iy:iy+17])
    ii,jj=np.where(mask)
    origin=ii*len(c)+jj
    f=origin[:,None]+np.array([0,len(c),len(c)+1,1])
    use,index=np.unique(f.ravel(),return_inverse=True)
    p=pts.reshape(-1,3)[use]
    m.add('apron',p,index.reshape(-1,4),mapping(p))
    x=a[(a>=-4.5)&(a<=4.5)]
    # The transverse edge of the public street is also the boundary of the
    # driveway. No meshes cover each other at the exit.
    sec=main.points[0]
    left0=sec[0];left1=sec[-1]
    mouth=np.linspace(-7.43,8.46,len(x))
    xx=knots([-66.50,-64.19,-39.,-24.,-11.,*mouth,12.,17.,21.5],5.4)
    assert np.allclose(xx[(xx>=mouth[0])&(xx<=mouth[-1])],mouth)
    dy=(sec[:,:2]-main(0))@main.N(0.)
    link=entry(xx[:,None],dy[None,:])
    link=np.concatenate((link,sec[None,:,:]))
    road=new_road(ms,'school_west')
    road.grid('city',link,mapping(link))
    base=entry(mouth,dy[-1])
    spur=lot(x,-39.45)
    side=base[:,None,:]+np.linspace(0.,1.,4)[None,:,None]*(spur-base)[:,None,:]
    m.grid('city',side,mapping(side))
    # South eastern car park and access with a single shared edge.
    r=next(m for m in ms if m.name=='road_side_sky_hall_access')
    apron=new_road(ms,'sky_east')
    q=r.edgepos[:,-1,:]
    breaks=np.r_[np.linspace(-244.99,q[0,0],19)[:-1],q[:,0]]
    u=(breaks+244.99)/(q[-1,0]+244.99)
    t=np.linspace(0.,1.,11)
    y0=np.full(breaks.shape,q[0,1])
    lower=xyz(np.stack((breaks,y0),axis=-1),9.385-.035*u-.089*smooth((u-.77)/.16))
    lower[-len(q):]=q
    upper=xyz(np.array([-240.98,-388.74])+u[:,None]*[89.7,-9.49],9.535-.065*u-.112*smooth((u-.77)/.16))
    mat=lower[:,None,:]+t[None,:,None]*(upper-lower)[:,None,:]
    apron.grid('apron',mat,mapping(mat))
    apron.corners=(lower,upper,breaks)
def make(ms,props,work):
    dressing(ms,props,work)
if __name__=='__main__':
    import paving
    from shapely.geometry import Polygon
    from shapely import polygons,STRtree
    areas=[];names=[]
    for m in paving.make():
        if m.group!='ss14_surface':continue
        for a,p,f,n,uv in m.parts:
            q=p[f];q=q[(q[:,:,0].min(axis=1)<-122.)&(q[:,:,1].min(axis=1)<-311.)]
            if not len(q):continue
            areas.extend(q);names.extend([m.name]*len(q))
    a=polygons(np.array(areas)[:,:,:2])
    t=STRtree(a)
    i,j=t.query(a)
    bad=[(k,l,round(a[k].intersection(a[l]).area,4)) for k,l in zip(i,j) if k<l and a[k].intersection(a[l]).area>.00001]
    print(len(a),'polygons',len(bad),'overlaps')
    for k,l,s in bad[:5]:print(names[k],names[l],s)
    print('exit_y',exit_y(np.array([-4.5,0,4.5])))
    print('west tie',entry(-66,0),entry(0.,0.))
# Regroup exit and tyre warming, upstream of the clock. The in and out
# lanes are separated so the same approach can be driven in free roam.
def arrival():
    xy=[(-43.91,29.),(-43.91,12.),(-43.91,-5.),(-43.91,-18.),(-43.8,-25.),
        (-42.75,-29.2),(-39.81,-31.62),(-35.,-32.14),(-28.,-32.14),
        (-24.28,-31.79),(-21.9,-30.08),(-20.51,-27.),(-20.33,-21.9),
        (-20.33,-9.8),(-20.25,-5.84),(-19.41,-3.),(-16.67,-1.28),(-12.56,-.99),
        (-8.,-.99),(-4.88,-.29),(-2.92,1.45),(-1.77,4.2),(-1.69,10.25),(-1.72,23.46),
        (-1.44,33.05),(-.29,39.12),(2.01,42.93),(6.13,45.24),(11.02,45.92),
        (15.29,45.29),(19.33,43.07),(21.1,39.55),(21.2,35.46),
        (19.62,31.27),(16.25,28.92),(12.2,27.77),(8.24,27.14),
        (4.88,25.68),(2.51,22.83),(1.84,18.22),(1.85,12.),(1.86,-6.),(1.83,-24.),
        (1.86,-35.),(2.06,-40.66),(3.26,-44.36),(6.16,-46.15),
        (9.5,local(entry(9.5,1.55))[1]),(16.,local(entry(16.,1.55))[1])]
    p=Line('regroup',[*loc(*np.array(xy).T),main(0,1.55),main(12.,1.55),main(33.,1.49)],first=-N,last=main.T(33.))
    def position(s,d=0):
        q=p(s,d)
        x,y=local(q).T
        return xyz(q,high(x,y))
    p.P=position
    return p
pregrid=arrival()

def dressing(ms,props,work):
    from furnish import place,marker,cone,course_cone,CONTROL,ground
    from landscape import linked
    from paving import mapping
    top=work.surface
    m=Mesh('sky_car_parks','None','ss14_paddock')
    kerb=Mesh('sky_crossing','None','ss14_paddock')
    ms.extend([m,kerb])
    def lines(paths,width=.104,mat='old_paint',lift=.008,step=2.8):
        chunks=defaultdict(list)
        for a,b in paths:
            a=np.asarray(a)[:2];b=np.asarray(b)[:2]
            v=b-a;k=int(np.ceil(np.linalg.norm(v)/step))+1
            path=a+np.linspace(0.,1.,k)[:,None]*v
            n=left(unit(v))*width*.5
            chunks[k].append(path[:,None]+np.array([-n,n]))
        for n,ps in chunks.items():
            verts=np.array(ps)
            grid=xyz(verts,top(verts)+lift)
            f=np.arange(0,2*n-2,2)[:,None]+[0,2,3,1]
            faces=f[None,:,:]+2*n*np.arange(len(ps))[:,None,None]
            m.add(mat,grid,faces,mapping(grid))
    paths=[]
    def line(x,y,u,v):paths.append((loc(x,y),loc(u,v)))
    # Regroup area. Keep the two drive-through aisles open.
    for x,y0,y1 in [(-76.,-37.6,31.),(-64.4,-36.,31.),(-58.75,-36.,31.),(-53.,-36.,31.),(-39.,-26.5,31.),(-33.5,-26.5,31.),(-27.7,-26.5,31.),(-16.15,-36.3,-6.7),(-16.15,4.85,13.)]:
        line(x,y0,x,y1)
        for y in np.arange(y0,y1+.01,2.54):
            line(x,y,x+5.2,y)
    for x in [-76.4,-58.8,-32.94,-15.87]:
        for y in [23.6,-21.,-5.6]:
            if x<-17 or y<-10:line(x,y,x-.62,y+.42)
    # Rows on the east side, aligned with the secondary gym.
    for x in [-231.8,-216.1,-200.4,-184.7,-169.]:
        for dx in [-1,1]:
            a=x-1.11+dx*.41
            f=E*5.17*dx
            q=np.array([a,-426.78])
            for j in range(9):
                p=q+N*j*2.48
                paths.append((p,p+f))
            paths.append((q,q+N*2.48*8))
    for j in range(32):
        p=np.array([-234.21,-392.37])+E*j*2.54
        paths.append((p,p-N*4.94))
    # Verge and hatched refuge in front of the school.
    lines(paths,mat='old_paint')
    paths=[]
    for d in (-3.4,3.4):
        for a,b in ([(-65.1,-7.78),(8.73,22.7)] if d>0 else [(-65.1,22.68)]):
            paths.append((entry(a,d),entry(b,d)))
    for x in np.arange(-62.6,21.,8.):paths.append((entry(x,0.),entry(x+3.78,0.)))
    for x in np.arange(-3.46,4.2,1.13):
        paths.append((entry(x,4.53),entry(x,7.44)))
    lines(paths,.131,'paint')
    paths=[]
    for i in range(7):
        paths.append((entry(7.4+1.32*i,1.61),entry(8.33+1.32*i,3.33)))
    lines(paths,.29,'paint')
    for s in (-3.78,3.76):
        spans=[(-64.67,-7.48),(8.58,21.4)] if s>0 else [(-64.67,21.4)]
        for a,b in spans:
            p=entry(spacing(a,b,3.27),s)
            end=main.P(0.,s)
            if b==21.4:p=np.vstack((p,end))
            w=3.2 if s<0 else 2.84
            limits=sorted([0.,np.sign(s)*w])
            stepped_walk(kerb,p,xyz(NW,0),int(np.sign(s)),w,-.19,.118,.18)
            kerb.col.sweep('concrete',p,xyz(NW,0),Z,slab(*limits,-.19,.135),caps=True)
    shrub=linked('cypress_hedge_3m')
    for i in [-1.,1.]:
        for j in [-1.,1.]:
            p=lot(10.57+1.27*i,36.34+.7*j)
            props.append(shape('sky_shrub_'+str(len(props)),shrub,p+Z*.23,orient(E),[.95,1.15,.92],group='ss14_paddock'))
    for x in [-76.,-57.,-37.,-12.17]:
        for y in [-37.75,33.84]:
            p=lot(x,y)
            props.append(shape('sky_lamp_'+str(len(props)),linked('pole_light_single'),p,orient(N*np.sign(y)),[.653,.653,.64],group='ss14_paddock'))
    # Regroup OUT (TC14) before the right-hand warm-up loop.
    for y in [-4.42,2.62]:
        place(props,'s_rally_signboard_time_control',lot(-11.65,y)+.217*Z,-N,group=CONTROL)
    base=lot(-13.37,4.09)
    for kind in ['frame','cover_dkblue']:place(props,'s_rally_gazebo_mod_'+kind+'_3x3',base,E,group=CONTROL)
    place(props,'s_rally_fold_table_01',base-L*.953,E,group=CONTROL)
    for x in [-.6,.55]:place(props,'s_rally_fold_chair_01',base+D*x,N,group=CONTROL)
    for x,y in [(x,y) for x in (-47.65,-40.17) for y in np.arange(-24,32.,7.2)]+[(x,-35.35) for x in (-41.,-35.,-29.,-23.)]+[(-17.14,y) for y in (-25.,-19.,-13.,-7.)]+[(-23.91,y) for y in (-24.,-18.,-12.,-6.,.0)]+[(-22.,2.27),(-16.8,2.62),(-7.5,-4.23),(-5.,-4.18)]+[(0.,y) for y in np.arange(5.,23.,4.15)]:
        p=lot(x,y)
        p[2]=top(p)
        course_cone(props,p,E)
    for x in [-10.37,-11.4]:
        for d in np.linspace(-3.,3.,5):cone(props,entry(x,d),EW)
    # Close the parking aisle ahead of the clock. Keep its paving continuous.
    for x in [-155.48,-153.21,-150.7]:
        p=np.array([x,-431.94,9.3]);p[2]=top(p)
        cone(props,p,E,sc=1.08)

