"""Street furniture on the untimed liaison. All offsets in metres."""
import numpy as np
import liaison as l
import town_roads as town
from alignment import left,dist
from fabric import Mesh,shape,xyz,Z,unit,orient
from landscape import linked
from ohashi import slab,spacing
from surfaces import smooth
from contact import Surface
from service_park import east as apron
from skyhall import D,L,lot
from directions import disk_plate

group='ss14_streets'
def normal(p):
    return xyz(left(unit(np.gradient(p[:,:2],axis=0))),0.)
def streetlight(props,p,d,scale=.744):
    props.append(shape('link_lamp_'+str(len(props)),linked('pole_light_single'),p,
        orient(unit(d[:2])),[scale,scale,scale],group=group))
def rail(steel,stone,p,style='road'):
    # The hidden railing collision is a continuous face, so a wheel cannot
    # hook individual vertical posts. Leave the fillets and paths open.
    a,b=p[:-1],p[1:]
    if style=='road':
        steel.beam('porcelain',p,p+Z*1.106,.081,.076)
        for h in [.373,.686,1.015]:
            steel.beam('porcelain',a+h*Z,b+h*Z,.063,.062)
        stone.col.beam('concrete',a+.536*Z,b+.536*Z,.088,1.06)
        return
    n=normal(p)
    for item in (stone,stone.col):
        item.sweep('concrete',p,n,Z,slab(-.181,.181,-.739,.264),caps=True)
    steel.sweep('alloy',p,n,Z,slab(-.162,.162,-.75,-.61),caps=True)
    steel.beam('alloy',p+.24*Z,p+1.232*Z,.095,.097)
    for h in [.55,.883,1.201]:
        steel.beam('porcelain',a+h*Z,b+h*Z,.075,.061)
    stone.col.sweep('concrete',p,n,Z,slab(-.067,.067,.26,1.22),caps=True)

def crossing(ms,props):
    body=Mesh('link_river_girders','None','ss14_crossings')
    steel=Mesh('link_river_railings','None','ss14_crossings')
    ms.extend([body,steel])
    # Keep the underside clear of the SS. The west approach over the
    # channel retains its original walls, tunnel, acoustics and lighting.
    s=np.r_[np.linspace(-116.,-105.,8)[:-1],np.linspace(-105.,166.,113)]
    p=l.section(s)
    n=normal(p)
    for obj in (body,body.col):
        obj.sweep('concrete',p,n,Z,slab(-11.68,11.68,-1.016,-.191),caps=True)
    for off in (-10.84,-8.15,-5.04,-1.81,1.81,5.04,8.15,10.84):
        body.sweep('concrete_dim',p,n,Z,slab(off-.164,off+.164,-1.57,-.98),caps=True)
        body.sweep('alloy',p,n,Z,slab(off-.241,off+.241,-1.63,-1.54),caps=True)
    for x in (-112.85,-72.,-37.3,-2.58,32.06,66.77,101.46,136.1,164.55):
        q=l.section(x)
        t=xyz(unit([1.,l.ey(x,1)]),0.)
        v=np.cross(Z,t)
        for j in (-1.,1.):
            head=q+j*5.79*v
            for obj in (body,body.col):
                obj.box('concrete',head-1.95*Z,2.19*t,11.34*v,.78*Z)
                obj.box('concrete_dim',head-9.69*Z,t*1.899,v*6.65,14.95*Z)
            body.box('concrete',head-2.92*Z,t*1.96,v*8.53,1.186*Z)
        body.box('concrete_dim',q-1.272*Z,t*.28,v*21.95,.41*Z)
    # Close the sides of the elevated span from the curb to the slab,
    # then carry the footways right to the east levee crossing.
    for side in [-1.,1.]:
        p=l.section(s,side)
        n=normal(p)
        sea=p+side*n*2.374
        rail(steel,body,sea,'deck')
        for obj in (body,body.col):
            limits=sorted([2.42*side,-.097*side])
            obj.sweep('concrete',p,n,Z,slab(*limits,-.75,.145),caps=True)
        steel.sweep('concrete_dim',p+side*n*.183,n,Z,slab(-.015,.015,.141,.152),caps=True)
    # A short parapet over the smaller channel downstream of the junction.
    for side in (-1.,1.):
        p=l.section(spacing(329.75,358.95,2.24),side)
        rail(steel,body,p+normal(p)*2.03*side,'deck')
    for j,x in enumerate(np.arange(-100.,162.,31.6)):
        for side in (1.,-1.):
            p=l.section(x,side)
            u=xyz(unit([-l.ey(x,1),1.]),0.)
            streetlight(props,p+side*.62*u+.148*Z,-side*u,.817)
    # Supplement the existing approach lighting over the lower stage.
    for j,x in enumerate([-246.,-214.,-182.,-150.]):
        for side in (-1.,1.):
            xx,v=l.old.strip(side)
            p=v[:,0 if side<0 else -1]
            k=np.argmin(abs(xx-x))
            u=normal(p)[k]*side
            streetlight(props,p[k]+.67*u+.145*Z,-u,.763)

def reserve(m,detail,lo,hi):
    # Narrow raised median. End the fence before each stop line for sight
    # distance. Centreline metalwork changes to a curb through the turn bays.
    x=spacing(lo,hi,2.7)
    q=l.section(x)
    n=normal(q)
    y=np.minimum(x-lo,hi-x)
    width=.172+.361*smooth(y/2.58)
    h=.079+.096*smooth(y/1.26)
    if hi==387.:
        h=.019+(h-.019)*smooth((hi-x)/3.6)
    sec=np.zeros((len(x),4,2))
    sec[:,:,0]=width[:,None]*[-1.,1.,1.,-1.]
    sec[:,:,1]=np.stack([-.165+0.*h,-.165+0.*h,h,h],axis=1)
    for obj in (m,m.col):obj.sweep('concrete',q,n,Z,sec,caps=True)
    t=q[(y>4.)]
    if len(t)>1:
        v=normal(t)
        detail.sweep('parapet',t,v,Z,slab(-.123,.123,.321,.65),caps=True)
        detail.beam('alloy',t+.163*Z,t+.744*Z,.093)
        m.col.sweep('concrete',t,v,Z,slab(-.122,.122,.143,.72),caps=True)
        for j in [0,-1]:
            b=t[j]
            detail.box('reflector',b+Z*.59,v[j]*.214,np.cross(Z,v[j])*.14,Z*.092)


def road_lines(top,m,stone,steel,props):
    def stripe(p,width=.124,mat='paint'):
        town.paint(m,top,p,width,mat)
    def dashes(p,interval=8.,w=.125,mat='paint',fraction=.49):
        length=dist(p)[-1]
        for x in np.arange(.16,length-.8,interval):
            piece=town.path_only(p,x,min(x+fraction*interval,length-.1))
            if len(piece)>1:stripe(piece,w,mat)
    # Dash cadence continues across the river. Turn lanes and zebra markings
    # replace the lane stripes in the intersection boxes.
    for a,b in [(-389.,-345.47),(-314.68,-262.19),(-115.75,162.92),(185.72,299.4),(331.76,387.)]:
        x=spacing(a,b,2.1)
        for sign in (-1.,1.):
            stripe(l.section(x,sign*.942),.146)
            stripe(l.section(x,sign*.117),.129)
            dashes(l.section(x,sign*.523),9.86,.146)
        reserve(stone,steel,a,b)
    for a,b in [(-390.,l.west-l.corner),(l.west+l.corner,-262.),(166.,l.levee-6.27),
                (l.levee+6.27,l.east-l.corner),(l.east+l.corner,388.)]:
        for sign in (-1.,1.):
            x=spacing(a,b,1.62)
            p=l.section(x,sign)
            n=normal(p)
            w=np.full(len(x),2.29)
            h=np.full(len(x),.144)
            if b==388.:
                # Drop both kerbs to the shoulder after the last lamp.
                ramp=smooth((b-x)/6.8)
                w*=.52+.48*ramp
                h=.012+.132*ramp
            for ix,road in l.stops:
                delta=np.minimum(abs(x-ix+road+3.31),abs(x-ix-road-3.31))
                h=np.minimum(h,.014+.13*smooth((delta-1.7)/1.01))
            town.walk(stone,p,sign*n,w,h,sign)
    # Small continuous expansion joints at the deck seams.
    for x in [-115.79,-72.,-2.58,66.77,136.1,165.59]:
        for sign in (-1.,1.):
            p=l.section(x,np.linspace(.064,.997,10)*sign)
            town.paint(m,top,p,.053,'iron',.005)
    for ix,rad in l.stops:
        span=ix!=l.levee
        for sign in (-1.,1.):
            x=ix-sign*(rad+3.34)
            q=l.section(x,np.linspace(-1.,1.,2))
            across=unit(q[1]-q[0])
            t=unit(l.section(x+.05)-l.section(x-.05))
            for d in np.linspace(-.897,.897,20 if span else 19):
                v=l.section(x,d)
                stripe([v-t*1.578,v+t*1.578],.487)
            pos=x-sign*3.05
            if span or sign==1.:
                stripe(l.section(pos,sign*np.linspace(.117,.945,8)),.315)
            for d in [.325,.738]:
                p=l.section(x-sign*13.4,sign*d)
                arrow(m,top,p,t*sign,1.0)
    for x in [-371.,-292.,198.,238.,278.,349.,379.]:
        for side in [-1,1]:
            p=l.section(x,side)
            n=unit(xyz(left((l.section(x+.5,side)-l.section(x-.5,side))[:2]),0.))*side
            streetlight(props,p+n*.61+.143*Z,-n,.815)
    # Narrower two-way feeder roads. Leave breaks for each parking ramp.
    for arm in l.arms:
        end=arm.L if arm in (l.avenue,l.park) else arm.L-1.94
        for sign in [-1.,1.]:
            holes=[]
            if sign>0 and arm is l.park:holes=[(s-w,s+w) for s,w,k in l.bays.values()]
            if sign<0 and arm is l.avenue:holes=[(55.,64.)]
            breaks=sorted([0.,end,*[i for pair in holes for i in pair]])
            for a,b in zip(breaks[::2],breaks[1::2]):
                s=l.axis_sections(arm)
                s=s[(s>=a-.0001)&(s<=b+.0001)]
                if len(s)<2:continue
                p=arm(s,sign)
                outward=sign*normal(p)
                w=(2.35 if arm is l.avenue else 2.01 if arm is l.park and sign>0. else 1.63)
                width=(.678+(w-.678)*smooth(s/6.12))
                h=.129-.112*(1.-smooth((abs(s-7.96)-1.61)/1.25))
                if a>0.:
                    h*=.12+.88*smooth((s-a)/1.98)
                    width*=.61+.39*smooth((s-a)/2.78)
                if b<end:
                    h*=.12+.88*smooth((b-s)/1.98)
                    width*=.61+.39*smooth((b-s)/2.78)
                if arm not in (l.avenue,l.park):
                    h*=np.clip((arm.L-s-4.)/12.,.09,1.)
                    width*=np.clip((arm.L-s-3.)/12.,.19,1.)
                town.walk(stone,p,outward,width,h,sign)
                edge=p-outward*.34
                stripe(edge[s>10.6],.131)
                # The short metal strips at the curb are storm drains.
                use=(s>15.)&(s<arm.L-9.)&(s>a+2.)&(s<b-2.7)
                if np.any(use):
                    k=np.flatnonzero(use)[::8]
                    c=p[k]-outward[k]*.141+Z*.009
                    nr=outward[k];along=np.cross(nr,Z)
                    steel.box('iron',c,nr*.205,-along*.599,Z*.022)
                    for t in np.arange(-.22,.229,.088):
                        steel.box('alloy',c+t*along+.013*Z,nr*.188,-along*.025,Z*.011)
        s=spacing(12.3,end,1.94)
        # The passing restriction on the last part of the stadium road.
        if arm is l.park:
            stripe(arm(spacing(12.3,59.06,2.)),.144,'yellow')
            s=s[s>=59.6]
        dashes(arm(s),7.71,.137,'old_paint')
        town.zebra(m,top,arm(7.96),arm.path.T(7.96),np.linalg.norm(arm(7.96,1)-arm(7.96,-1))-.57,3.1)
        stripe(arm(11.18,np.linspace(-.89,-.023,6)),.317)
    for arm,xs in [(l.park,np.arange(21.,444.,32.2)),(l.avenue,[13.9,44.,75.6]),(l.back,[17.8]),(l.village,[25.6,55.5])]:
        for j,x in enumerate(xs):
            sign=(-1.)**(j+1)
            if arm is l.park and (abs(x-l.bays['south'][0])<12. or abs(x-l.bays['east'][0])<12.):sign=-1.
            n=xyz(arm.path.N(x)*sign,0.)
            streetlight(props,arm(x,sign)+.721*n+Z*.127,-n)
    for a,b in [(17.,78.),(91.,182.),(188.,259.),(265.,358.),(376.,419.)]:
        s=spacing(a,b,2.83);p=l.park(s,-1.)-xyz(l.park.path.N(s),0.)*.546
        rail(steel,stone,p+.131*Z)
    for a,b in [(25.,47.),(68.,93.)]:
        s=spacing(a,b,2.68);p=l.avenue(s,1.)+xyz(l.avenue.path.N(s),0.)*.441
        rail(steel,stone,p+.127*Z)


def arrow(m,top,p,t,scale=1.):
    # Quads form the two diagonal wings of the directional arrow.
    t=xyz(unit(t[:2]),0.)*scale
    n=np.cross(Z,t)
    town.paint(m,top,[p-t*1.89,p+t*.98],.185*scale)
    for sign in (1.,-1.):
        u=sign*n
        a=np.array([[p+.432*t+u*.91,p+.316*t+u*.673],[p+1.725*t,p+.91*t]])
        a[...,2]=top(a)+.011
        m.grid('paint',a,reverse=sign>0)
def yard(top,m,stone,steel,props,ms):
    from furnish import cone
    # Follow the service lane around the short-stay bays, through the south
    # exit gantry and onto the asphalt ramp. Use flat, non-colliding paint.
    centre=l.Line('service_centre',[(655.,54.),(654.46,50.59),(652.25,46.48),
        (648.4,41.96),(644.61,36.84),(642.,31.),(638.69,26.23),
        (634.46,21.05),(630.65,16.21),(628.76,11.92),(628.54,7.)],first=[0.,-1.],last=[0.,-1.])
    s=centre.samples(.99)
    for d in [-4.08,4.08]:
        p=centre(s,d)
        town.paint(m,top,xyz(p,top(p)),.122,'old_paint')
    for x in np.arange(.98,centre.L-1.,5.19):
        p=centre(centre.samples(.63,x,min(centre.L,x+2.66)))
        town.paint(m,top,xyz(p,top(p)),.109,'old_paint')
    for t in [9.7,22.,33.,43.]:
        v=centre(t,-4.58)
        if 25.8<v[1]<35.3:continue
        p=xyz(v,top(v))
        cone(props,p,centre.T(t),group,.947)
    for d in [23.,54.,93.,115.,135.]:
        arrow(m,top,l.link.P(d),l.link.T(d),.876)
    for d in [13.,40.,56.,88.]:
        arrow(m,top,l.customer.P(d),l.customer.T(d),.735)
    for deck in ms:
        if not hasattr(deck,'service_cut'):continue
        p=deck.service_cut
        for j,v in enumerate([p[:,0],p[:,-1]]):
            side=-1 if j==0 else 1
            n=normal(v)*side
            w=1.21-.745*smooth(np.linspace(-3.,1.,len(v)))
            h=.128-.112*smooth(np.linspace(-3.,1.,len(v)))
            h[:5]*=np.linspace(.12,1.,5)
            town.walk(stone,v,n,w,h,side)
            town.paint(m,top,v-n*.31,.131)
        c=(p[:,0]+p[:,-1])*.5
        town.paint(m,top,c[:-2],.127,'old_paint')
        town.paint(m,top,np.linspace(c[-4],p[-4,-1]*.928+.072*c[-4],7),.326)
    # A clear, signed left turn off the public street, then one right
    # into the existing stamped concrete holding area.
    p=l.roadwork(ms)['regroup_entry']
    for j,sign in [(0,-1.),(-1,1.)]:
        path=p[:,j]
        n=sign*normal(path)
        town.paint(m,top,path-.284*n,.136)
        town.walk(stone,path,n,np.linspace(.284,1.39,len(path)),np.linspace(.041,.112,len(path)),sign,False)
        town.paint(m,top,[lot(-77.63,45.8+3.13*sign),lot(-52.1,45.8+3.13*sign)],.132)
    for x in [-74.,-56.8]:
        arrow(m,top,lot(x,45.76),D,.819)
    arrow(m,top,lot(-43.91,32.51),-L,.843)
    for x,y in [(-76.4,42.79),(-71.45,42.79),(-62.7,42.79),(-54.,42.79),
                (-49.48,41.98),(-47.73,39.),(-47.66,35.5),(-40.23,36.2),
                (-40.07,41.35),(-40.3,45.41),(-43.13,48.37),(-47.18,48.68)]:
        cone(props,lot(x,y),D,group,.968)

def make(ms,props,work):
    top=Surface(ms,work,extra=['link_river_deck','kuzumi_carriageways'])
    m=Mesh('link_markings','None',group)
    stone=Mesh('link_walks','None',group)
    steel=Mesh('link_railings','None',group)
    ms.extend([m,stone,steel])
    crossing(ms,props)
    road_lines(top,m,stone,steel,props)
    yard(top,m,stone,steel,props,ms)
    guidance(ms,work)
    junctions(ms,work,props)
    import street_scene
    street_scene.make(ms,work)


def guidance(ms,work):
    from link_signs import panel
    from fabric import ART,Path
    from service_park import N,E
    m=Mesh('liaison_directions','None',group)
    ms.append(m)
    work.files[ART+'link_signs.color.dds']=Path('link_signs.dds').read_bytes()
    # The second service lot joins at a separate right turn farther west.
    park_normal=unit(np.r_[l.customer.T(101.),0.])
    panel(m,'ahead',apron(660.62,113.34),N,2.46,1.07)
    panel(m,'right',apron(659.98,56.71),unit(N-.328*E),2.61,1.195)
    def park_board(name,s,offset,n,w=3.17):
        v=l.park(s,-1.)
        u=xyz(l.park.path.N(s),0.)
        panel(m,name,v-offset*u+.134*Z,n,w,1.542)
    park_board('right',l.bays['east'][0],.956,N,3.64)
    park_board('right',l.bays['south'][0],1.22,-park_normal,3.59)
    park_board('ahead',138.73,1.07,l.park.path.T(138.73),2.59)
    park_board('right',35.97,1.12,l.park.path.T(35.97),3.56)
    def byway(name,x,w):
        p=l.section(x,-1.)
        u=unit(l.section(x+.6,-1.)-p)
        panel(m,name,p-1.23*np.cross(Z,u)+Z*.145,u,w,1.63)
    byway('ahead',243.6,2.88)
    byway('road',140.33,3.64)
    byway('left',-291.13,3.62)
    panel(m,'left',town.axis(74.14,3.74)+1.27*D+.13*Z,L,3.11,1.43)
    panel(m,'right',lot(-38.71,45.62),-D,2.587,1.083)


def signal(m,p,direction,arm,green):
    # Horizontal heads over the far stop line. The central signal is amber.
    # Traffic is disabled. Give the marked approach a fixed clear indication.
    n=-xyz(unit(direction[:2]),0.)
    right=np.cross(Z,n)
    u=unit(arm)
    foot=p-.094*Z
    m.tube('iron',foot,foot+6.199*Z,.094,9)
    m.tube('alloy',foot,foot+.588*Z,.128,8)
    c=p+Z*5.21+arm
    m.beam('iron',p+5.67*Z,c+.46*Z,.091)
    m.beam('iron',p+5.98*Z,p+arm*.695+5.658*Z,.043)
    for s in [-1.,1.]:
        a=c+s*right*.423
        m.beam('alloy',a+.249*Z,a+.51*Z,.055)
    m.box('iron',c,right*1.46,-n*.185,Z*.535)
    m.box('rubber',c+n*.092,right*1.415,-n*.052,Z*.477)
    # Concentric rings and a single all-quad lens. A short hood shades the
    # inactive lenses and keeps the three colours distinct in full sun.
    for j in [-1,0,1]:
        lamp=c+.449*j*right+.123*n
        mat='link_go' if green and j==-1 else 'link_stop' if not green and j==1 else 'port_glass'
        m.tube('iron',lamp,lamp+n*.042,.182,12)
        v=np.linspace(-1.,1.,5)
        a=v[:,None]*np.sqrt(1.-v[None,:]**2*.5)
        q=lamp+.151*right*a[...,None]+.151*Z*a.T[...,None]+n*(.064-.016*(a*a+a.T*a.T))[...,None]
        m.grid(mat,q)
        angle=np.linspace(.06,np.pi-.06,8)
        edge=lamp+.189*(np.cos(angle)[:,None]*right+np.sin(angle)[:,None]*Z)
        m.grid('iron',np.stack([edge,edge+.198*n],axis=1))
    m.box('alloy',p+.807*Z,.171*right,-.18*n,.149*Z)

def junctions(ms,work,props):
    from landscape import Garden,SMALL,BUSH,SCRUB,NAMES
    from earthwork import sample
    m=Mesh('link_traffic_controls','None',group)
    ms.append(m)
    for base in [l.east,l.west]:
        for side in [-1.,1.]:
            # The post is beyond both the turn radius and the crossing.
            x=base+side*15.62
            p=l.section(x,side)
            heading=unit(l.section(x+.37,side)-p)
            t=xyz(unit(heading[:2]),0.)
            n=np.cross(Z,t)*side
            signal(m,p+n*.788+.135*Z,side*t,-n*5.51,base==l.west)
            streetlight(props,p+side*t*1.87+1.247*n+.143*Z,-n,.778)
    for arm in (l.avenue,l.back,l.park,l.village):
        p=arm(13.1,-1.)
        t=xyz(arm.path.T(13.1),0.)
        n=np.cross(Z,t)
        signal(m,p-.736*n+.133*Z,t,n*3.86,arm in (l.park,l.village))
        disk_plate(m,arm(22.8,1.)+.703*n+.129*Z,t[:2],'no_parking',2.69)
    # Retain the mow strip along the stadium, with rhythmically spaced
    # deciduous trees and informal plantings in the drainage corridor.
    saved=work.plantings
    g=Garden(work)
    g.out=work.plantings=saved
    rng=g.rng=np.random.default_rng(202511084)
    def row(a,b,s,d,step=10.12,scale=(.51,.75),plants=SMALL):
        x=spacing(a,b,step)
        pt=l.park.path(x,d+rng.uniform(-.42,.42,len(x)))
        g.add(plants,pt,scale,3.14)
        v=spacing(a,b,1.41)
        g.add(BUSH,l.park.path(v,d+rng.uniform(-.55,.53,len(v))),(.34,.53),2.65)
    row(20.,68.,1.,7.89,10.71)
    row(113.,189.,1.,8.38,13.98)
    row(204.,278.,1.,7.84,12.54)
    row(293.,363.,1.,7.74,13.70)
    row(401.,444.,1.,8.3,12.42)
    for a,b in [(31.,89.),(96.,153.),(162.,275.),(290.,349.),(366.,424.)]:
        v=spacing(a,b,1.04)
        g.add(BUSH,l.park.path(v,-7.62+rng.uniform(-.73,.6,len(v))),(.29,.58),2.61)
        v=rng.uniform(a,b,int((b-a)*.6))
        g.add(SCRUB,l.park.path(v,-10.+rng.uniform(-1.7,1.6,len(v))),(.38,.82),3.4)
    # Street trees bracket the Sky Hall facade without hiding the signal or
    # the left-turn board. Keep the pedestrian spine along the plaza free.
    for side,aa in [(-1.,[21.,33.,46.,72.,84.,96.]),(1.,[21.,34.,47.,59.,77.,92.])]:
        p=l.avenue.path(np.asarray(aa),side*7.62)
        g.add(SMALL,p,(.53,.707),3.05)
        for x in aa:
            v=np.array([x-2.46,x-1.24,x+1.31,x+2.59])
            g.add(BUSH,l.avenue.path(v,side*7.58),(.387,.488),2.93)
    for sign,xs in [(-1.,[-379.,-363.,-304.,-292.,-279.,-268.]),
                     (1.,[-379.,-365.,-353.,-302.,-288.,-275.,-264.])]:
        s=np.asarray(xs)
        p=l.section(s,sign)[:,:2]+[0.,sign*4.76]
        g.add(SMALL,p,(.661,.833),3.29)
        p=np.vstack([p+[v,0.] for v in (-3.7,-2.29,-1.38,1.49,2.35,3.6)])
        g.add(BUSH,p,(.36,.64),2.88)
    for x,sign in [(195.,1.),(212.,1.),(239.,1.),(253.,1.),(265.,1.),(282.,1.),(345.,1.),(370.,1.),
                   (222.,-1.),(241.,-1.),(262.,-1.),(277.,-1.),(286.,-1.)]:
        a=l.section(x,sign)
        n=unit(left((l.section(x+.4,sign)-a)[:2]))
        p=a[:2]+n*sign*5.8
        g.add(SMALL,p,(.59,.84),2.98)
        g.cluster(*p,6.33,3.1,9,BUSH,(.39,.609),2.71)

