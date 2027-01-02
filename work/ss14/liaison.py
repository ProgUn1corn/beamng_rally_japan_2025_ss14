"""Untimed, left-hand traffic connection from the east paddock to Sky Hall.
The street axes follow the local orthophoto and MapNG survey. The choice of
liaison and the temporary signs are a Free Roam arrangement.
"""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator as Pchip
from alignment import Line, dist, left
from fabric import Mesh,xyz,unit,Z
from surfaces import smooth
from ohashi import spacing
import skyhall as hall
import town_roads as town
import route301 as old

# On Route 301 a station is an easting, and positive offsets are north.
# Allow oblique cross-sections at the side streets, so a single row of
# vertices also belongs to the mouth of the joining street.
west=-330.08
east=315.56
levee=174.24
deck_start=-116.
deck_end=166.
corner=9.45
def profile(data,method=Pchip):
    return method(*np.array(data).T)
wy=profile([(-400.,-185.12),(-376.,-185.19),(-350.,-184.61),(west,-183.85),
            (-309.,-181.54),(-285.,-178.92),(-268.,-177.53),(-262.,old.cx(-262.)),(-254.,old.cx(-254.))],CubicSpline)
wz=profile([(-400.,9.534),(-375.,9.44),(-357.,9.414),(west,9.584),(-314.,9.822),
            (-292.,10.05),(-270.,10.244),(-262.,10.32),(-257.,10.46)])
ey=profile([(-130.,-177.92),(-116.,-177.79),(-81.,-179.73),(-31.,-182.51),
            (12.,-184.86),(80.,-188.8),(134.,-192.18),(166.,-194.53),
            (levee,-195.31),(191.,-197.05),(212.,-199.93),(234.,-204.89),
            (251.,-209.96),(284.,-221.16),(east,-232.55),(331.,-239.4),
            (351.,-249.51),(382.,-264.96),(400.,-274.69)],CubicSpline)
ez=profile([(-116.,18.187),(-108.,18.232),(-27.,18.583),(34.,18.67),(111.,18.52),
            (152.,18.326),(166.,18.233),(174.,18.105),(180.,17.92),(203.,16.831),
            (227.,15.847),(252.,15.338),(274.,15.157),(290.,14.781),
            (306.,14.003),(east,13.677),(329.,13.321),(348.,12.985),(368.,12.675),
            (388.,12.442),(403.,12.293)])
def section(x,d=0.):
    x,d=np.broadcast_arrays(np.asarray(x,dtype=float),np.asarray(d,dtype=float))
    k=x<-262.+1.e-7
    y=np.where(k,wy(x),ey(x))
    h=np.where(k,wz(x),ez(x))
    slope=np.where(k,wy(x,1),ey(x,1))
    skew=np.interp(x,[-396.,-350.,-339.,-320.,-291.,-262.,-116.,-94.,102.,153.,
        166.,185.,207.,260.,284.,304.,328.,361.,401.],
        [.0,.055,.111,.111,.076,0.,.0,.061,.062,.13,.242,.242,.191,.295,.38,.657,.657,.407,.42])
    w=np.interp(x,[-400.,-360.,-345.,-302.,-262.,-116.,-96.,134.,158.,188.,215.,
                   268.,290.,332.,374.,404.],
                   [8.288,8.7,9.44,9.57,9.57,9.62,9.68,9.68,9.65,9.65,9.55,
                    9.55,9.91,9.91,9.43,9.11])
    t=np.where(k,np.hypot(1.,slope*smooth((-262.-x)/12.)),np.hypot(1.,slope))*w*d
    # In the approaches the carriageways drain away from the centre. The
    # flat end sections share the first and last edges of the west viaduct.
    cross=smooth((abs(x+262.))/15.)*smooth(np.where(k,1.,(x+116.)/16.))
    crown=.075*np.abs(d)*cross
    q=xyz(np.stack([x+t*skew,y+t*(1.+skew*slope)],axis=-1),h-crown)
    # Exact seam, including the slightly offset carriageways of the
    # existing western overpass. Keep the grade of the lower raceway.
    blend=np.where(k,0.,1.-smooth((x+116.)/16.))
    if np.any(blend>0.):
        mid=.525/9.62
        knots=np.array([-1.,-mid,mid,1.])
        edge=np.array(old.anchors[1]+old.anchors[0])
        baseline=np.stack([d*0.-116.,ey(-116.)+9.62*d*np.hypot(1.,ey(-116.,1)),d*0.+ez(-116.)],axis=-1)
        target=np.stack([np.interp(d,knots,col) for col in edge.T],axis=-1)
        q=q+(target-baseline)*blend[...,None]
    return q

class Arm:
    """A flared side road with its first row on the Route 301 boundary."""
    def __init__(self,title,junction,sign,points,half=3.75,opening=corner,finish=None):
        self.title=title
        self.junction=junction
        self.sign=sign
        self.width=half
        self.opening=opening
        self.end=finish
        origin=section(junction,sign)
        points=np.vstack([origin,points])
        self.path=Line(title,points[:,:2])
        self.z=Pchip(self.path.S,points[:,2])
        self.L=self.path.L
        self.start=origin
    def mouth(self,q):
        return section(self.junction-self.sign*self.opening*np.asarray(q),self.sign)
    def __call__(self,s,q=0.):
        s,q=np.broadcast_arrays(np.asarray(s,dtype=float),np.asarray(q,dtype=float))
        w=np.interp(s,*np.array(self.width).T) if isinstance(self.width,list) else self.width
        n=self.path.N(s)
        p=xyz(self.path(s)+n*(q*w)[...,None],self.z(s)-.039*abs(q))
        # Rounded returns grow almost horizontally from the parent kerb.
        a=s/6.34
        curve=1.-np.sqrt(np.clip(a*(2.-a),0.,1.))
        shape=curve*(a<1.)
        # Follow the tangent of the parent street around the corners.
        # A linear pull towards the side-road normal can fold short quads
        # back across a skewed junction.
        width0=np.linalg.norm((self.mouth(1.)-self.mouth(-1.))[:2])*.5
        uq=q*(shape+(1.-shape)*w/width0)
        delta=self.mouth(uq)[...,:2]-self.start[:2]-n*(q*w)[...,None]
        p[...,:2]+=delta*(1.-smooth(s/9.))[...,None]
        # Carry the same transverse gradient through the flared part.
        # The edge station shifts by up to a metre in the first 12 cm.
        # Holding its original height there would leave a sharp ridge.
        blend=smooth(s/13.6)
        p[...,2]=self.z(s)+(self.mouth(uq)[...,2]-self.start[2])*(1.-blend)-.039*abs(q)*blend
        if self.end is not None:
            v=self.end
            e=np.stack([np.interp(q,np.linspace(-1.,1.,len(v)),c) for c in v.T],axis=-1)
            f=xyz(self.path(self.L)+self.path.N(self.L)*(q*3.74)[...,None],self.z(self.L)-.039*abs(q))
            p+=(e-f)*smooth((s-self.L+13.)/13.)[...,None]
        return p

avenue=Arm('hall',west,-1,[(-332.19,-202.22,9.31),(-333.31,-214.,9.135),
            (-335.28,-232.4,8.97),(-337.54,-252.68,8.848),(-339.84,-274.,8.796),
            town.axis(108.)],[(0.,4.72),(21.,4.41),(43.,3.92),(79.,3.74)],finish=town.axis(108.,np.linspace(-3.74,3.74,7)))
back=Arm('north',west,1,[(-327.92,-165.15,9.517),(-327.4,-160.2,9.401),(-325.8,-144.98,9.306),(-324.3,-129.09,9.201)],
         [(0.,3.93),(12.,3.76),(26.,3.24),(40.,2.75)])
bank_n=Arm('park_bank',levee,1,[(179.6,-175.55,17.894),(183.43,-162.,17.568),(187.91,-146.,17.11),(191.78,-132.65,16.87)],
           [(0.,2.89),(13.,2.76),(47.,2.23)],opening=6.27)
bank_s=Arm('river_bank',levee,-1,[(168.4,-215.04,17.867),(164.02,-227.87,17.641),(159.54,-242.4,17.34),(154.83,-257.12,17.04)],
           [(0.,3.04),(11.,2.96),(52.,2.75)],opening=6.27)
park=Arm('stadium',east,1,[(329.34,-216.66,13.59),(341.88,-201.3,13.49),
           (363.85,-175.54,13.47),(376.94,-160.18,13.51),(385.37,-152.06,13.54),
           (395.63,-144.25,13.497),(418.,-131.55,13.435),(448.,-115.23,13.12),
           (493.,-90.81,12.73),(523.,-74.49,12.766),(562.,-53.31,13.183),
           (594.,-35.91,13.607),(625.,-19.04,13.773),(644.,-8.76,13.681),
           (668.,3.77,13.57),(703.,22.26,13.689)],
           [(0.,3.96),(5.,3.96),(40.,3.79),(357.,3.79),(402.,3.67),(435.,2.75)])
village=Arm('rural',east,-1,[(302.88,-250.42,13.714),(293.,-267.38,13.821),
         (280.8,-290.,14.21),(272.26,-305.7,14.784)],[(0.,3.79),(16.,3.68),(45.,3.11),(77.,2.75)])
arms=(avenue,back,park,village,bank_n,bank_s)
# The ramp and side street share all the boundary positions, not just
# the two end corners. Keep an open hard shoulder beyond each protection cone.
bays={'east':(park.path.near([635.33,-13.34]),8.17,26),
      'south':(park.path.near([384.76,-152.49]),8.83,6)}
def driveway(name,start):
    mid,w,n=bays[name]
    assert n==len(start)
    end=park(np.linspace(mid-w,mid+w,n),1.)
    t=np.linspace(0.,1.,21 if name=='east' else 26)[:,None,None]
    p=start+t*(end-start)
    if name=='east':
        p[...,0]-=1.38*np.sin(t[...,0]*np.pi)
    # Blend the apron slope into the ramp, reducing the grade on the last
    # section. The first and last rows are identical to the adjoining road.
    a=t[...,0]
    p[...,2]=start[:,2]+smooth(a)*(end[:,2]-start[:,2])
    return p


def samples(a,b,ds=2.3,fixed=(),skip=()):
    keys=sorted(set([a,b,*[x for x in fixed if a<x<b]]))
    values=[]
    for l,r in zip(keys,keys[1:]):
        if any(lo<=(l+r)*.5<=hi for lo,hi in skip):
            values.append(l)
        else:
            values.extend(spacing(l,r,ds)[:-1])
    return np.array([*values,b])
def axis_sections(arm):
    pinned=[.12,.36,.77,1.31,1.98,2.77,3.76,4.83,5.7,6.34,8.6,11.8,*arm.path.S]
    omit=[]
    if arm is park:
        for k,(s,d,n) in bays.items():
            pinned=[x for x in pinned if not s-d<x<s+d]
            pinned.extend(np.linspace(s-d,s+d,n))
            omit.append((s-d,s+d))
    if arm is avenue:
        pinned=[x for x in pinned if not 55.<x<64.]
        pinned.extend(np.linspace(55.,64.,7))
    return samples(0.,arm.L,2.29,pinned,omit)

# One paved section covers each crossroads. Curbs, traffic islands, paint
# and parapets are separate. No surface on the lower level of the river.
stops=[(west,corner),(levee,6.27),(east,corner)]
span_ranges=[(-390.,-262.,'hall_approach'),(deck_start,deck_end,'river_deck'),
             (deck_end,388.,'stadium_approach')]
def highway(a,b):
    marks=[x for c,w in stops for x in np.linspace(c-w,c+w,7)]
    s=samples(a,b,2.78,[*marks,330.,360.,373.,-376.,-369.],[(c-w,c+w) for c,w in stops])
    half=np.where(s<=-262.,.525/9.57,.525/9.62)
    d=half[:,None]+(1.-half[:,None])*np.linspace(0.,1.,5)
    return s,section(s[:,None],np.concatenate([-d[:,::-1],d],axis=1))

def pelican(arm,s,side,columns=7):
    return arm(np.linspace(s[0],s[1],columns),side)

def pave(ms,mapping):
    def strip(name,p,mat='city',bridge=False):
        m=Mesh('link_'+name,'Visible Mesh','ss14_crossings' if bridge else 'ss14_surface')
        a,b,c,d=p[:-1,:-1],p[1:,:-1],p[1:,1:],p[:-1,1:]
        det=np.minimum(np.cross(b-a,c-a)[...,2],np.cross(c-a,d-a)[...,2])
        if det.min()<=1.e-7:
            i,j=np.unravel_index(np.argmin(det),det.shape)
            raise ValueError((name,i,j,det.min(),p[i:i+2,[0,-1]].round(3)))
        m.grid(mat,p,mapping(p))
        m.link=p
        ms.append(m)
        return m
    for start,stop,n in span_ranges:
        x,p=highway(start,stop)
        if n=='river_deck':
            strip(n,p,'deck',True)
        else:
            k=np.where(x==(-376. if start<0 else 373.))[0][0]
            rev=start<0
            strip(n,p[k:] if rev else p[:k+1])
            end=strip(n+'_edge',p[:k+1] if rev else p[k:],'public_worn')
            end.fade_out=end.link[::-1,::-1] if rev else end.link
    for arm in arms:
        s=axis_sections(arm)
        p=arm(s[:,None],np.linspace(-1.,1.,7))
        if arm is not avenue:
            strip(arm.title,p[:-5])
            end=strip(arm.title+'_edge',p[-6:],'public_worn')
            if arm is not park:end.fade_out=end.link
        else:
            strip(arm.title,p)
    # West side street opposite the main entrance to the arena.
    src=pelican(avenue,[55.,64.],-1.)
    town.panel(ms,'hall_cross',[src,(-353.,-251.,8.874,-.71,-6.0),
           (-370.28,-249.1,9.105,-.608,-5.46)],style='side')
    # The west entrance flares from the 6.8 m forecourt lane. It shares
    # the street's nine edge points and the exact longitudinal apron slope.
    a=town.axis(np.linspace(39.27,52.33,9),3.74)
    b=hall.lot(-77.7,np.linspace(42.4,49.2,9))
    f=np.array([0.,.026,.097,.19,.325,.48,.66,.835,1.])[:,None,None]
    p=(1.-f)*a+f*b
    p+=np.sqrt(f)*(1.-f)*.89*np.array([1.,1.,0.])*(b-a-((b-a).mean(axis=0)))
    p[...,2]=a[:,2]+smooth(f[...,0])*(b[:,2]-a[:,2])
    strip('regroup_entry',p,'city')

def roadwork(ms):
    return {m.name[5:]:m.link for m in ms if hasattr(m,'link')}


def itinerary():
    """The displayed line uses the left lane. Move to the right side of
    the stadium road to turn right, and keep both turns inside the gates."""
    from service_park import east as apron
    q=[]
    def add(p):q.extend(np.atleast_2d(p))
    def lot(points):add(hall.lot(*np.array(points).T))
    add(apron(*np.array([(656.94,164.),(656.94,148.),(656.94,131.),(656.94,113.),
        (656.94,98.),(656.94,85.),(656.95,71.),(657.,59.),(656.75,53.),(655.43,48.13),
        (652.49,43.63),(648.73,39.57),(645.21,35.47),(642.7,31.04),(639.22,26.02),
        (634.33,20.),(630.89,15.11),(629.6,11.46),(629.35,7.)]).T))
    add([(629.69,2.3,14.493),(630.7,-4.2,13.989),(631.58,-9.56,13.7),
         (631.57,-13.54,13.724),(629.82,-17.31,13.753)])
    ss=np.r_[spacing(10.,371.5,9.)[::-1]]
    # Only one lane in each direction on the park road.
    add(park(ss,-.485))
    add([(326.93,-222.95,13.54),(323.28,-227.44,13.49),(319.78,-231.48,13.55),
         (316.51,-234.58,13.58),(313.12,-236.06,13.62),(309.18,-236.37,13.684)])
    add(section(spacing(284.,307.,5.1)[::-1],-.753))
    add(section(spacing(166.,275.,9.)[::-1],-.753))
    add(section(spacing(-116.,157.,13.)[::-1],-.753))
    a,b=old.strip(-1)
    add((.742*b[:,0]+.258*b[:,1])[-7::-6])
    add(section(spacing(-314.,-267.,9.)[::-1],-.753))
    add([(-319.16,-189.95,9.702),(-322.82,-190.62,9.642),(-325.82,-192.0,9.56),
          (-328.27,-194.39,9.512),(-329.57,-197.64,9.403)])
    add(avenue(spacing(9.,avenue.L,8.8),.485))
    add(town.axis(np.array([100.,90.,79.,68.,60.,54.6]),1.81))
    lot([(-86.39,50.71),(-83.87,47.68),(-80.25,46.07),(-76.35,45.74),
         (-68.,45.65),(-59.,45.64),(-53.,45.61),(-49.1,44.85),(-46.11,42.79),
         (-44.34,39.33),(-43.91,35.4),(-43.91,29.)])
    add(hall.pregrid.P(8.))
    p=np.array(q)
    # The street and forecourt sit on different grades.
    p[-13:-10,2]=[8.836,8.871,9.062]
    path=Line('service_to_regroup',p[:,:2],first=[0.,-1.],last=-hall.N)
    z=Pchip(path.S,p[:,2])
    path.P=lambda s,d=0.:xyz(path(s,d),z(s))
    return path

link=itinerary()

def south_exit():
    """Outbound lane of Park 2 and its right turn onto the shared road."""
    from service_park import south,U
    # Match the main line on the exit of the right-hander. Use its exact
    # point and tangent so navigation does not infer a second intersection.
    mid=bays['south'][0]
    join=link.near(park(mid-14.,-.485)[:2])
    # The single aisle fans into the left lane at the zebra crossing.
    u=np.array([-29.,-15.,-2.,10.,19.,23.,27.,31.,37.,43.,49.])
    v=16.+1.36*smooth((u-21.)/16.)
    p=np.vstack([south(u,v),
        [[346.45,-140.39,15.291],[353.52,-142.08,15.116],
         [361.24,-143.85,14.655],[368.93,-145.6,14.104],
         [376.34,-147.32,13.667],[379.97,-148.49,13.533],
         [382.19,-150.19,13.502],[383.24,-152.44,13.526],
         [383.18,-154.83,13.529],[381.94,-157.37,13.511]],
        link.P(join-6.),link.P(join)])
    route=Line('service_2_exit',p[:,:2],first=U[:2],last=link.T(join))
    z=Pchip(route.S,p[:,2])
    route.P=lambda s,d=0.:xyz(route(s,d),z(s))
    return route,join

customer,merge=south_exit()


def stadium_exit(ground,x,y,layers,source,noise):
    # Extend the last oblique cross-section of Route 301 into the two
    # terrain roads. The original 1 m terrain rises 3 m at this join.
    box=(x>361)&(x<464)&(y>-337)&(y<-217)
    origin=section(388.)
    n=unit((section(388.,1.)-origin)[:2])
    dx=x[box]-origin[0];dy=y[box]-origin[1]
    s=dx*n[1]-dy*n[0]
    u=dx*n[0]+dy*n[1]
    # Midway between MapNG's two carriageways. The bend starts at the
    # side street. Preserve the crossfall through the first road joint.
    center=profile([(0.,0.),(9.,.14),(15.,-.2),(30.,-2.34),(45.,-5.22),
                    (60.,-8.52),(80.,-13.48)])(np.clip(s,0.,80.))
    v=abs(u-center)
    h=profile([(-5.,section(383.6)[2]),(0.,origin[2]),(12.,12.32),
               (33.,12.205),(51.,12.086),(69.,11.99)])(s)
    crown=.075*np.minimum(1.,v/np.linalg.norm(section(388.,1.)[:2]-origin[:2]))
    target=h-crown-.011
    k=smooth((s+1.4)/2.1)*smooth((69.-s)/26.)*smooth((21.-v)/9.5)
    # The branch to the car park joins the northern lanes at s=11.3.
    # Give the junction a shared surface before the access road descends.
    width=smooth((10.-abs(s-11.22+.025*(u-10.)))/6.)
    branch=width*smooth((48.-u)/12.)*smooth((u-7.)/3.)
    access=profile([(9.,12.234),(13.,12.2),(26.,11.55),(36.,10.95),(46.,10.56),(50.,10.48)])(np.clip(u,9.,50.))
    blend=smooth((u-10.)/6.)
    target+=width*blend*(access-target)
    ground[box]+=(target-ground[box])*np.maximum(k,branch)
    # Continue the grass strip between the two separate asphalt decals.
    median=box.copy()
    median[box]=(s>1.)&(s<36.)&(v<1.56)
    layers[median]=9
    source[median]=np.array([56.,94.,79.])+noise[median,None]*.62

def verges(ground,x,y,d,layers,source,noise):
    from street_scene import courts
    courts(ground,x,y,d,layers,source,noise)
    stadium_exit(ground,x,y,layers,source,noise)
    # Ease the river bank into the bridge, underneath a suspended deck.
    # Retain the lower raceway, water, and the towpath under the span.
    a=(x>146.)&(x<173.)&(abs(y+194.)<20.)
    X=x[a];Y=y[a];k=X-.242*(Y+194.53)
    alpha=smooth((k-159.)/6.4)*smooth((170.-k)/3.)*smooth((15.-abs(Y-ey(X)))/3.)
    ground[a]+=np.minimum(0.,ez(X)-.237-ground[a])*alpha
    # Colour only the parts that have been regraded. No noise in the height.
    verge=((x<-266.)&(x>-389.)&(y<-151.)&(y>-292.))|((x>147.)&(y<31.)&(y>-306.))
    k=verge&(d>1.5)&(d<6.3)
    layers[k]=9
    source[k]=np.array([58.,94.,79.])+noise[k,None]*.74
    k=verge&(d>1.5)&(d<3.6)
    layers[k]=7
    source[k]=np.array([107.,116.,120.])+noise[k,None]*.53
    # Protect the raised east abutment from the original automatic ridge.
    a=(x>146.)&(x<177.)&(abs(y+194.)<17.)&(d>1.48)
    layers[a]=9

