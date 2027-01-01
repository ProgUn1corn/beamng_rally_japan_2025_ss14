"""Toyota Stadium service lots. Footprints in the city's metre frame.
Use the 2025 exhibitor plan for the three compounds. Bay allocations and
equipment are illustrative, based on photographs from the event.
"""
from fabric import *
from furnish import place,cone
from wayfinding import board,overhead
from surfaces import smooth
G='ss14_service'
E=np.array([1.,0.,0.])
N=np.array([0.,1.,0.])
U=unit([.9397,-.342,0.])
V=np.cross(Z,U)
SO=np.array([292.,-139.,15.39])
# Factory service apron. The link at the bottom meets the two park aisles.
outline=np.array([[7.,621.81,635.27],[12.,622.5,638.8],[19.,625.,656.],[30.,628.,672.],
    [46.,629.,686.],[56.,630.,691.],[83.,631.,694.],[106.,629.,692.],
    [132.,622.,685.5],[161.,615.,676.5],[178.,614.,671.8],[185.,620.,667.],[191.,639.,659.]])
def eh(x,y):
    return 12.901+.0015*(x-649.)+1.47*smooth((107.-y)/88.)+.32*smooth((23.-y)/15.)
def east(x,y):
    x,y=np.broadcast_arrays(x,y)
    return np.stack([x,y,eh(x,y)],axis=-1)
def south(u,v):
    u,v=np.broadcast_arrays(u,v)
    return SO+u[...,None]*(U-.0043*Z)+v[...,None]*(V+.0071*Z)
def pave(ms,mapping):
    # One connected road surface per lot. No coplanar overlay mesh.
    for name in ['east','south']:
        deck=Mesh('parking_'+name,'Visible Mesh','ss14_surface')
        ms.append(deck)
        if name=='east':
            t=np.linspace(0.,1.,26)[:,None]
            y=np.unique(np.r_[outline[:,0],np.arange(8.,191.,2.5)])[None,:]
            x=(1.-t)*np.interp(y,*outline[:,[0,1]].T)+t*np.interp(y,*outline[:,[0,2]].T)
            p=east(x,y)
        else:
            t=np.linspace(0.,1.,34)[:,None]
            v=np.linspace(-47.,47.,39)[None,:]
            lo=np.interp(v,[-47.,-40.,39.,47.],[-40.,-46.,-46.,-41.])
            hi=np.interp(v,[-47.,-38.,30.,43.,47.],[29.,37.,55.,54.,48.])
            p=south(lo+t*(hi-lo),v)
        deck.grid('apron',p,mapping(p,4.2))
        from liaison import driveway
        cut=driveway(name,p[:,0] if name=='east' else p[-1,23:29])
        deck.grid('city',cut,mapping(cut))
        deck.service_cut=cut

def add_mesh(ms,name):
    m=Mesh('service_'+name,'None',G)
    ms.append(m)
    return m
class Stand:
    """A tent with a local longitudinal direction facing the access lane."""
    def __init__(self,m,o,f):
        self.m=m
        self.o=np.array(o)
        self.x=unit(f)
        self.y=np.cross(Z,self.x)
        if o[0]>500.:
            gradient=np.array([.0015,(eh(o[0],o[1]+1.)-eh(o[0],o[1]-1.))*.5,0.])
        else:gradient=-.0043*U+.0071*V
        self.a=self.x+Z*(gradient@self.x)
        self.b=self.y+Z*(gradient@self.y)
    def at(self,u,v,z=0.):
        p=self.o+np.asarray(u)[...,None]*self.a+np.asarray(v)[...,None]*self.b
        if self.o[0]>500.:p[...,2]=eh(p[...,0],p[...,1])
        return p+np.asarray(z)[...,None]*Z
    def box(self,mat,u,v,z,w,d,h,solid=False):
        args=mat,self.at(u,v,z),self.a*w,self.b*d,Z*h
        self.m.box(*args)
        if solid:self.m.col.box(*args)
    def shift(self,u,v,f=None):return Stand(self.m,self.at(u,v),self.x if f is None else f)
    def billboard(self,k,u,v,z,w,h):board(self.m,k,self.at(u,v,z),self.x,w,h,'iron')

def container(t,mat,door=1):
    # A 40-foot storage container, ribs and locking bars. Local X along the box.
    b=t.box
    b(mat,0.,0.,1.285,12.12,2.44,2.59,True)
    for s in [-1.,1.]:
        b(mat,np.arange(-5.8,5.93,.37),s*1.236,1.27,.142,.044,2.31)
        b('alloy',[-5.98,5.98],s*1.228,1.31,.108,.061,2.58)
        b(mat,0,s*1.235,[.087,2.506],12.07,.102,.143)
        b('seam',6.079*door,s*.576,1.304,.05,1.14,2.4)
        b(mat,6.118*door,s*.576,1.308,.039,1.095,2.325)
        b('alloy',6.172*door,s*np.array([.31,.89]),1.313,.054,.043,2.284)
        b('porcelain',6.18*door,s*.671,1.924,.018,.332,.163)
        b('yellow',6.18*door,s*.5,.215,.026,.3,.069)
    b('aluminium',6.18*door,[-.43,.44],.847,.073,.49,.038)

def cylinder(m,mat,c,axis,r,length,steps=12):
    # Closed wheel/hub with an inset centre. Caps use square-based quad fans.
    a=unit(axis)
    p=unit(np.cross(a,Z)) if abs(a[2])<.9 else E
    q=np.cross(a,p)
    theta=np.arange(steps+1)*2*pi/steps
    ring=p*np.cos(theta)[:,None]+q*np.sin(theta)[:,None]
    centres=c+np.array([-.5,.5])[:,None]*length*a
    m.grid(mat,centres[None,:,:]+ring[:,None,:]*r)
    for j in [0,1]:
        m.grid(mat,centres[j]+ring[:,None,:]*r*np.array([1.,.22])[None,:,None],reverse=j==0)
def tyres(t,u,v,n=3):
    for i in range(n):
        p=t.at(u,v,.113+.222*i)
        cylinder(t.m,'rubber',p,Z,.324,.211,8)
        if i==n-1:
            cylinder(t.m,'iron',p+.105*Z,Z,.188,.025,8)
            t.box('cable',u,v,.115+.222*i,.16,.16,.226)

def cart(t,u,v,mat):
    b=t.box
    b(mat,u,v,.545,.61,.928,.833)
    b('alloy',u,v,.99,.66,.96,.074)
    b('rubber',u-.11,np.array([-.315,.315])+v,.1,.18,.105,.204)
    b('aluminium',u+.315,v,np.arange(.285,.91,.148),.033,.79,.026)
    b('iron',u-.188,v+.419,1.11,.048,.086,.22)
    b('rubber',u-.22,v,1.217,.068,.952,.056)

def vehicle(t,col='porcelain',van=False):
    # Non-drivable service vehicles. Build the greenhouse from continuous
    # longitudinal rings so the corner pillars follow the windscreen rake.
    b=t.box;m=t.m
    l=4.84 if van else 4.21
    roof=1.98 if van else 1.446
    w=.917 if van else .922
    c=.5*l
    b('rubber',0,0,.352,l-.14,1.80,.305)
    b(col,0,0,.653,l,2*w,.59)
    m.col.box('iron',t.at(0,0,.5*roof),t.a*l,t.b*1.81,Z*(roof-.07))
    b('rubber',c+.012,0,.545,.04,1.15,.28)
    b('porcelain',c+.038,0,.51,.025,.401,.144)
    b('rubber',-c-.016,0,.42,.055,1.69,.15)
    for s in [-1,1]:
        b('lens',c+.016,s*.668,.799,.049,.418,.132)
        b('red_shell',-c-.019,s*.702,.784,.049,.30,.165)
        b(col,.831,s*.985,1.055,.18,.19,.126)
    profile=[(-c+.02,.906,w),(-c+(.18 if van else .55),roof-.06,w-.12),
             ((1.22 if van else .462),roof,w-.14),((1.971 if van else 1.14),.944,w-.03)]
    strip=np.array([[t.at(u,s*r,h) for s in [-1,1]] for u,h,r in profile])
    for i,mat in enumerate(['window_glass',col,'port_glass']):
        m.grid(mat,strip[i:i+2])
    for j,s in enumerate([-1.,1.]):
        a,d,e,f=strip[:,j]
        m.patch('port_glass',a,f,e,d,reverse=j==1)
        for start,end in [(a,d),(f,e),(.45*a+.55*f,.45*d+.55*e)]:
            m.beam(col,start,end,.077,.081)
        m.beam(col,d,e,.059)
        m.beam(col,a,f,.075)
        if van:
            m.patch(col,a+s*.018*t.y,(.47*a+.53*f)+s*.018*t.y,(.47*d+.53*e)+s*.018*t.y,d+s*.018*t.y,reverse=j==1)
        for x in (-.309*l,.309*l):
            p=t.at(x,s*(w+.004),.338)
            cylinder(m,'rubber',p-.068*s*t.y,t.y,.34,.25)
            cylinder(m,'alloy',p+.058*s*t.y,t.y,.219,.044)
            b('iron',x,s*(w+.087),.338,.109,.034,.11)

def people(t,props,front,width,rows,seed,kind='stand',interval=.659):
    rng=np.random.default_rng(seed)
    for j in range(rows):
        for i,y in enumerate(np.arange(-width*.5+.31,width*.5,interval)):
            if rng.random()<(.08 if j else .044):continue
            k=int(rng.integers(40 if kind=='stand' else 6))
            ref='/'+ART+key('fan_'+kind+'_'+str(k).zfill(2))+'.dae'
            p=t.at(front+j*.702+rng.uniform(-.08,.08),y+rng.uniform(-.061,.061)+.237*(j%2))
            s=rng.uniform(.911,1.06)
            look=-t.x+rng.uniform(-.36,.36)*t.y
            props.append(shape('visitor_service_'+str(len(props)),ref,p+(.84*s-.009)*Z,orient(look),[s]*3,group='ss14_public'))

def rail(t,props,x,length,band=None):
    """Ground the feet of each stock 2.54 m steel panel on the apron."""
    count=max(1,round(length/2.54))
    edges=np.linspace(-length*.5,length*.5,count+1)
    for j,(lo,hi) in enumerate(zip(edges,edges[1:])):
        p,q=t.at(x,lo),t.at(x,hi)
        along=unit(q-p)
        normal=unit(np.cross(along,Z))
        props.append(shape('service_rail_'+str(len(props)),'/art/shapes/objects/s_metal_fence.dae',
            (p+q)*.5-.007*Z,orient(normal,along),[1.,np.linalg.norm(q-p)/2.54,.955],
            'Collision Mesh',G))
        if band and j%4 in (0,1):
            t.box(band,x-.043,(lo+hi)*.5,.62,.034,hi-lo-.035,.553)

def visitors(t,props,x,positions,seed):
    # Groups of two or three, with walking space between them.
    for i,(v,n) in enumerate(positions):
        people(t.shift(0,v),props,x,.71*n,1,seed+19*i,interval=.73)

def pitched(t,shade,x0,x1,w,h,rise):
    # Cloth and a separate shaded lining. All purlins follow the ridge.
    m=t.m
    xmid=.5*(x1+x0)
    roof=np.array([[t.at(u,y,z) for y in [-w*.5,w*.5]] for u,z in
        [(x0,h),(xmid,h+rise),(x1,h)]])
    m.grid(shade,roof)
    m.grid('service_lining',roof-.081*Z,reverse=True)
    for i in [0,1,2]:
        m.beam('alloy',roof[i,0]-.062*Z,roof[i,1]-.062*Z,.106,.139)
    return roof

def team(t,props,work,k,count,base,trim,seed):
    b=t.box;m=t.m
    span=5.86;w=span*count
    b(base,-5.852,0,1.578,.183,w,3.29,True)
    roof=pitched(t,'service_cloth',-6.,6.,w+.29,3.52,1.24)
    b(base,5.97,0,3.911,.24,w+.32,1.55)
    b(trim,6.11,0,3.202,.063,w+.38,.123)
    b('service_ink',-5.727,0,.51,.081,w,.89)
    t.billboard(k,6.143,-w*.233,3.948,5.84,1.206)
    t.billboard(k,6.143,w*.252,3.948,5.46,1.206)
    for s in [-1.,1.]:
        b('service_cloth',-.166,w*.5*s,1.696,11.45,.095,3.46,True)
        b(base,4.804,w*.5*s,2.041,2.207,.171,4.072)
        b(trim,5.853,w*.5*s,2.154,.319,.217,4.27)
        for j in range(2):m.beam('aluminium',roof[j,int(s>0)],roof[j+1,int(s>0)],.168,.18)
    for i,y in enumerate(np.linspace(-.5*w,.5*w,count+1)):
        b(base,5.827,y,1.61,.323,.24,3.32,True)
        b(trim,6.004,y,1.56,.035,.14,2.96)
        b('alloy',-.01,y,3.358,11.93,.117,.163)
        b('iron',-.033,y,3.058,11.94,.083,.075)
        for u in np.arange(-5.8,5.71,1.5):
            m.beam('iron',t.at(u,y,3.34),t.at(u+.74,y,3.061),.041)
            m.beam('iron',t.at(u+.74,y,3.061),t.at(u+1.48,y,3.34),.041)
        if i==count:continue
        v=y+span*.5
        b('service_mat',-.05,v,.017,11.35,span-.109,.027)
        b(trim,5.649,v,.034,.081,span-.24,.018)
        b('aluminium',-4.69,v,.407,1.04,4.79,.846)
        b('rubber',-4.696,v,.87,1.156,4.91,.136)
        t.billboard(k,-5.67,v,2.03,3.91,.893)
        b('service_ink',4.625,v+2.51,2.761,.182,.735,.454)
        b('window_glass',4.732,v+2.51,2.75,.041,.691,.377)
        b('alloy',4.623,v+2.51,2.994,.084,.043,.33)
        for u in [-2.68,.871,4.733]:
            b('iron',u,v,3.159,.442,2.24,.085)
            b('workstrip',u,v,3.101,.341,2.145,.051)
        tyres(t,2.001,v-2.307,3+i%2)
        cart(t,3.72,v+2.04,base)
        cart(t,-2.97,v-1.698,trim)
        # Between services leave the centre of the mat free for the car.
        if i%2==0:
            place(props,'s_rally_fold_table_01',t.at(-2.76,v+.65,.034),t.y,group=G)
            place(props,'s_rally_fold_chair_01',t.at(-1.863,v+.58,.034),-t.x,group=G)
            tyres(t,-.312,v+1.93,4)
            people(t.shift(1.92,v-1.44,t.y),props,0,1.49,1,seed+i+17,interval=.891)
        elif i==1:
            people(t.shift(-3.084,v+1.013,t.x),props,0,.814,1,seed+i+19)
    # Visitors stand in a short strip between the pit rail and the street.
    # Leave the gaps between the marques open for access.
    rail(t,props,8.04,w-.082,'service_navy')
    rail(t,props,10.43,w-.082)
    fans=[(-.382*w,3),(-.18*w,2),(.084*w,3),(.375*w,2)]
    if count==4:fans+=[(.233*w,2)]
    visitors(t,props,8.767,fans,seed)
    visitors(t,props,9.596,[(-.271*w,2),(.094*w,2)],seed+1)
    for s in [-1.,1.]:
        cone(props,t.at(8.14,s*(w*.5+.49)),t.x,G,.81)
        pt=t.at(4.73,s*(w*.5+.525))
        m.beam('alloy',pt,pt+6.4*Z,.048)
        m.box(trim,pt+5.79*Z-.66*t.x,1.313*t.x,.035*t.y,1.011*Z)
    if k=='hyundai':
        # Catwalk on top of the blue container behind the paddock.
        c=t.shift(-7.612,-5.847,t.y)
        container(c,'service_blue',-1)
        container(t.shift(-7.612,6.52,t.y),'service_blue')
        c.box('alloy',0,0,2.649,12.2,2.52,.104)
        for side in [-1.,1.]:
            c.box('iron',np.linspace(-5.99,5.99,9),side*1.181,3.21,.06,.06,1.13)
            c.box('aluminium',0,side*1.184,[3.234,3.764],12.03,.052,.055)
        board(m,'hyundai',c.at(0,1.25,3.217),c.y,4.21,.969)
    else:
        container(t.shift(-7.812,.42,t.y),base)

def peaked(t,shade,w=5.8):
    # Small collapsible bay with a curved pagoda roof, valance, scissor
    # frame, high-visibility tie-downs and a contrasting back curtain.
    b=t.box;m=t.m
    r=w*.5
    opt=np.array([[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]])
    q=np.array([[t.at(u*r*f,v*r*f,z) for u,v in opt] for f,z in
           [(1.,2.602),(.681,2.856),(.341,3.263),(.098,3.76),(.021,3.98)]])
    m.grid(shade,q,reverse=True)
    m.grid('service_lining',q-.033*Z)
    m.patch(shade,*q[-1,:4])
    for j in (0,1,2,3):
        p=q[0,j];d=q[0,j+1]
        m.beam(shade,p-.178*Z,d-.178*Z,.063,.369)
        m.beam('aluminium',p-.326*Z,.5*(d+p)-.014*Z,.036)
        m.beam('aluminium',p-.014*Z,.5*(d+p)-.326*Z,.036)
        m.beam('aluminium',d-.332*Z,.5*(d+p)-.011*Z,.032)
        m.beam('aluminium',d-.011*Z,.5*(d+p)-.332*Z,.032)
    for side in [-1.,1.]:
        b('aluminium',[-r+.074,r-.074],side*(r-.073),1.267,.078,.078,2.613,True)
        b('rubber',[-r+.074,r-.074],side*(r-.073),.081,.296,.324,.174)
        m.beam('stake',t.at(r,side*(r-.08),2.298),t.at(r+.623,side*(r-.048)),.039,.047)
        b('workstrip',r-.199,side*(r-.437),2.215,.18,.36,.128)
    b('service_teal',-r+.048,0.,1.137,.094,w-.22,2.323,True)
    b('service_mat',0.,0.,.019,w-.16,w-.18,.036)

def small(t,props,i):
    shade=['service_ink','service_cloth','service_navy','service_cloth','service_teal','red_shell'][i%6]
    trim=['service_teal','red_shell','service_blue','flag_yellow'][i%4]
    peaked(t,shade)
    t.box('service_teal',0.,2.827,1.127,5.61,.068,2.272)
    if i%3!=1:t.billboard('assist',2.947,0.,2.515,2.02,.473)
    if i%4!=1:
        place(props,'s_rally_fold_table_01',t.at(-1.46,-.048,.037),t.y,group=G)
        place(props,'s_rally_fold_chair_01',t.at(-.564,.168,.037),-t.x,group=G)
    cart(t,-1.644,-1.77,trim)
    tyres(t,1.94,1.905,2+i%3)
    if i%3==0:people(t.shift(1.59,-.844,-t.x),props,0,.947,1,20152+i)
    if i%5==1:people(t.shift(-1.765,1.522,-t.x),props,0,.813,1,75476+i)

factory=[('ford',111.8,3,'service_blue','service_pale'),('hyundai',136.8,4,'service_navy','stake'),('gr',163.7,4,'service_ink','red_shell')]
def make(ms,props,work):
    from town_roads import paint
    def lane(m,p,w=.098,mat='old_paint'):paint(m,work.surface,p,w,mat)
    def gate(m,k,at,n):
        overhead(m,k,at,n,7.735,1.68,3.67)
        board(m,'exit',at-n*.093+4.51*Z,-n,7.731,1.68)
        for sign in [-1,1]:
            for a in [1.23,2.8,4.55]:
                p=at+a*n+sign*(3.693+.114*a)*np.cross(Z,n)
                p[2]=work.surface(p)
                cone(props,p,n,G,.82)
    for j,(k,y,count,mat,trim) in enumerate(factory):
        m=add_mesh(ms,k)
        t=Stand(m,east(639.3,y),E)
        team(t,props,work,k,count,mat,trim,72246+j*70)
    east_m=add_mesh(ms,'east_paddock')
    gate(east_m,'one',east(655.08,98.),-N)
    gate(east_m,'three',east(642.,31.),unit(-.668*E-N))
    for y in np.arange(56.3,177.,5.1):
        lane(east_m,[east(655.,y),east(655.,y+2.72)])
    for x in [650.92,659.08]:
        lane(east_m,[east(x,54.),east(x,173.)],.122,'old_paint')
    for i in range(9):
        x=650.84+.99*i
        lane(east_m,[east(x,91.4),east(x,94.32)],.498,'paint')
    # Freight side of the factory road. Break the public rail at the
    # crossings, the direction signs and the loading entrances.
    for a,b in [(60.,74.),(77.,89.),(101.,110.),(116.5,130.),(134.,152.),(156.,175.)]:
        rail(Stand(east_m,east(660.48,(a+b)*.5),-E),props,0.,b-a)
    for a,b in [(54.4,66.),(71.,88.7)]:
        rail(Stand(east_m,east(649.73,(a+b)*.5),E),props,0.,b-a)
    shades=['service_blue','porcelain','service_ink','service_navy','service_blue']
    # Long container sides run parallel to the drive. Shorter loading
    # pockets group the unmarked staff vans away from the travel lane.
    for i,(x,y) in enumerate([(670.1,106.7),(673.04,106.72),(677.83,106.59),
            (671.23,120.52),(674.22,120.49),(666.2,135.62),(669.19,135.59),
            (673.45,135.61),(670.63,150.36),(666.52,165.66),(669.61,165.67),
            (635.1,61.91),(638.23,61.88),(644.56,63.47),(635.04,78.44),
            (638.07,78.44),(668.8,60.15),(672.,60.15),(682.74,60.15),
            (669.18,74.74),(672.35,74.74),(675.47,74.74),(683.91,78.35)]):
        container(Stand(east_m,east(x,y),N),shades[i%len(shades)],1 if i%3 else -1)
    for i,(x,y) in enumerate([(665.51,103.16),(665.51,106.45),(666.1,120.07),
                               (665.95,149.78),(665.92,153.07),(681.15,91.82)]):
        vehicle(Stand(east_m,east(x,y),-E),['porcelain','iron','service_navy'][i%3],van=True)
    for i in range(4):
        vehicle(Stand(east_m,east(638.+3.24*i,48.),N),['porcelain','service_ink','iron','service_navy'][i],van=i!=2)
    for x in np.arange(636.36,649.73,3.24):
        lane(east_m,[east(x,44.71),east(x,51.41)])
    for i,(x,y,side) in enumerate([(644.83,80.04,1.),(666.8,85.17,-1.)]):
        t=Stand(east_m,east(x,y),side*E)
        peaked(t,['service_cloth','service_navy'][i],4.56)
        place(props,'s_rally_fold_table_01',t.at(-.35,.1,.039),t.x,group=G)
        cart(t,-1.44,-1.21,'service_blue')
        people(t.shift(.936,-.247,-t.x),props,0,.86,1,7092+i)
    for y in [48.97,52.18,55.39,87.16,90.25,93.35]:
        lane(east_m,[east(677.,y),east(683.72,y)])
    for u in [632.6,641.,649.4]:
        for k in ('frame','cover_dkblue'):
            place(props,'s_rally_gazebo_mod_'+k+'_3x3',east(u,183.),E,group=G)
        place(props,'s_rally_fold_table_01',east(u,182.6),E,group=G)
    # South car park. Keep the east-west lane, the pedestrian breaks
    # between the tents and the link to the stadium ring road open.
    m=add_mesh(ms,'south_paddock')
    gate(m,'two',south(43.,16.),U)
    # Four paired blocks around two narrow service lanes. The transverse
    # passage at u=-9.5 connects the two lanes without cutting through bays.
    centres=[-36.4,-29.4,-22.4,-15.4,-3.6,3.4,10.4,17.4,24.4]
    for i,(aisle,side) in enumerate([(-16.,1.),(-16.,-1.),(16.,1.),(16.,-1.)]):
        rowmesh=add_mesh(ms,'customer_'+str(i))
        # Two steel feet project about 0.30 m each into a 5.12 m strip.
        v=aisle-7.08*side
        for j,u in enumerate(centres):
            t=Stand(rowmesh,south(u,v),V*side)
            small(t,props,i*13+j)
            if i in (0,3) and j in (0,2,4,5,8):
                vehicle(t.shift(-6.21,0.,U),['porcelain','alloy','service_blue'][j%3],van=True)
            lane(m,[south(u-3.38,v-side*3.38),south(u-3.38,v+side*4.21)],.076)
        for k,bays in enumerate((centres[:4],centres[4:])):
            middle=.5*(bays[0]+bays[-1])
            here=Stand(rowmesh,south(middle,v),V*side)
            rail(here,props,4.52,len(bays)*7.-.86,'service_teal')
            pairs=[(-9.4,2),(.23,2),(8.35,1)] if (i+k)%2 else [(-6.21,2),(5.02,1)]
            visitors(here,props,3.836,pairs,5221+i*37+k)
    for j,v in enumerate([-41.88,-37.91,-1.92,1.92,38.83,42.68]):
        for i,u in enumerate([-33.2,-19.5,-.53,13.34,27.11]):
            if (v<0. and i==4) or (j+i)%4==1:continue
            container(Stand(m,south(u,v),U),shades[(i+j)%len(shades)],1 if i%2 else -1)
    for y in [-16.,16.]:
        for sign in [-1.,1.]:
            for a,b in [(-39.8,-11.9),(-7.07,27.85)]:
                lane(m,[south(a,y+sign*2.08),south(b,y+sign*2.08)],.089)
    for x in [33.4,34.43,35.46,36.49,37.52]:
        lane(m,[south(x,10.3),south(x,21.1)],.549,'paint')
    for k in ('frame','cover_dkblue'):
        place(props,'s_rally_gazebo_mod_'+k+'_3x3',south(42.1,7.31),U,group=G)
    place(props,'s_rally_fold_table_01',south(42.14,8.2),U,group=G)
    # Low hedges along the service fence, with gaps at the access lanes.
    from landscape import linked,Garden,SMALL
    from furnish import ground
    hedgeref=linked('cypress_hedge_3m')
    keep=work.plantings
    garden=Garden(work)
    garden.out=work.plantings=keep
    for left,right in [(east(627.,64.),east(627.,102.)),
                         (east(625.,115.),east(614.,155.)),
                         (east(685.,39.),east(697.,68.)),
                         (east(697.,75.),east(697.,106.)),
                         (south(-47.4,-39.),south(-47.4,38.)),
                         (south(-36.,-48.83),south(24.,-48.83))]:
        u=unit((right-left)[:2])
        step=np.linalg.norm((right-left)[:2])
        for s in np.arange(1.5,step-1.,2.315):
            p=ground(left[:2]+u*s,work)
            props.append(shape('service_hedge_'+str(len(props)),hedgeref,p-.094*Z,orient(u),[1.065,.86,.74],group=G))
        trees=np.arange(3.15,step,9.36)[:,None]*u+left[:2]
        garden.add(SMALL,trees,(.711,.962),1.85)
    # Officials at the public entrance east of the customer tents.
    t=Stand(m,south(37.5,-.516),U)
    people(t,props,0,3.34,1,292,'staff')
    print('Service areas 1 / 2 / 3, guests and staff',sum(o['name'].startswith('rj25_visitor_service_') for o in props),flush=True)
def lights(add):
    for k,y,count,mat,trim in factory:
        for i in [-1,1]:
            add('factory_'+k+str(i),east(641.,y+5.37*i)+2.83*Z,[.936,.975,1.],3870,11.4,-Z+.3*E,67.,153.)
    for j,at in enumerate([east(654.1,60.),east(652.,94.),east(655.,131.),east(651.,165.),
                        south(-19.,-17.),south(14.,-17.),south(-19.,16.),south(17.,16.)]):
        add('service_apron_'+str(j),at+12.1*Z,[1.,.838,.653],34400.,42.,-Z,74,147)

