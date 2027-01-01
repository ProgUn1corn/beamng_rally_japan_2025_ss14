"""Kuzumi bridge underpass, western bridgehead, school crossing and bank walls."""
from ohashi import *
from paving import mapping
def stand_edge(s):
    # Rear lip of the grass bank above the starting straight.
    return np.interp(s,[54.,63.,75.,89.61],[12.38,12.17,10.1,7.85])
def align_deck(x):
    return np.interp(x,[-195.,-181.,-159.,-140.,-126.,-115.],[14.41,15.14,16.28,17.24,17.89,18.21])
def west_grade(u):
    return np.interp(u,[-224.,-215.,-199.,-182.,-151.,-131.,-122.,-116.,-96.],[12.0,12.55,13.05,13.95,15.72,16.96,17.48,17.693,17.815])
def prepare(ground,layers,D0,X,Y,U,V):
    # Cut only the non-stage shoulders that otherwise poke through the abutments.
    ry=Y+177.7+.048*(X+140)
    import route301
    route301.prepare(ground,layers,X,Y)
    # The levee crest leads up to the through road. Expose the bridge
    # foundations to the east, while preserving the river-level parking.
    w=smooth((U+226)/4)*smooth((-94-U)/2)*smooth((11.-np.abs(V))/2)
    ground[:]=np.minimum(ground,ground+(west_grade(U)-.153-ground)*w)
    w=smooth((U+220)/4)*smooth((-118-U)/2)*smooth((8.75-np.abs(V))/2)
    ground[:]+=np.maximum(0.,west_grade(U)-.312-ground)*w
    w=smooth((U+105)/6)*smooth((-89-U)/4)*smooth((18-np.abs(V))/5)
    ground[:]=np.minimum(ground,ground+(17.55-ground)*w)
    layers[((np.abs(ry)<10)&(X>-194)&(X<-116))|((np.abs(V)<8.9)&(U>-223)&(U<-100))]=5
    # Eliminate grass, old raised ramps and roadside paint at the stage stop.
    w=smooth((U-356)/7)*smooth((399-U)/4)*smooth((14.-np.abs(V))/3)
    ground[:]=np.minimum(ground,ground+(bridge.Z(U+96)-.16-ground)*w)
    layers[(U>367)&(U<398)&(np.abs(V)<9.)]=5
    # Terrace base behind the west return stairs. Keep terrain out of
    # the gap between the two concrete walls.
    footing=(U>-102.8)&(U<-95.)&(V>-17.6)&(V<-5.8)
    ground[footing]=np.minimum(ground[footing],12.165)
    layers[footing]=5
    from west_tunnel import open_portals
    open_portals(ground,layers,U,V)
def strip_side(m,mat,pts,bar,section,cap=True):
    m.sweep(mat,pts,bar,Z,section,caps=cap)
def stairs(m,base,top,width,n):
    v=top-base;T=unit(v*[1,1,0]);L=np.cross(Z,T)
    h=np.linalg.norm(v[:2]);stations=(np.arange(n)+.5)/n
    m.box('concrete',base+stations[:,None]*v,T*(h/n),L*width,Z*(v[2]/n+.04))
    m.beam('porcelain',base-Z*.21,top-Z*.21,width-.052,.29)
    m.col.beam('concrete',base-.16*Z,top-.16*Z,width,.32)
    for d in [-1,1]:
        a=base+L*(width/2)*d;b=top+L*(width/2)*d
        m.beam('porcelain',a-.135*Z,b-.135*Z,.14,.454)
        m.beam('porcelain',a+Z*1.14,b+Z*1.14,.081,.091)
        m.beam('porcelain',a+Z*.26,b+Z*.26,.058,.063)
        t=np.linspace(0,1,2*n+1)[:,None]
        m.beam('alloy',a+t*v,a+t*v+Z*1.132,.028)
        p=a+np.linspace(0,1,n//6+1)[:,None]*v
        m.beam('porcelain',p-Z*.22,p+Z*1.15,.098)
        m.col.beam('alloy',a+Z*.45,b+Z*.45,.122,1.22)
def footbridge(ms):
    m=Mesh('sky_hall_walkway','None','ss14_crossings')
    ms.append(m)
    p=main.P(walkway);T=xyz(main.T(walkway),0);L=np.cross(Z,T)
    def pt(x,y,z):return p+x*T+y*L+z*Z
    def rail(a,b,n,skip_start=False):
        # End the horizontals at the shared post on each landing.
        inset=.0465*unit(b-a)
        m.beam('porcelain',a+inset+1.12*Z,b-inset+1.12*Z,.083,.083)
        m.beam('porcelain',a+inset+.19*Z,b-inset+.19*Z,.075,.066)
        k=np.linspace(0,1,8*n+1)
        v=a+(b-a)*k[:,None]
        ribs=v[np.arange(len(v))%8!=0]
        m.beam('alloy',ribs+.18*Z,ribs+1.12*Z,.037)
        v=v[(8 if skip_start else 0)::8]
        m.box('porcelain',v+.51*Z,T*.093,L*.093,1.32*Z)
        m.col.beam('alloy',a+.57*Z,b+.57*Z,.1,1.14)
    # White steel school footbridge. The top is partly above the camera's
    # first frame. North stair returns to the car park, south to the school.
    m.box('porcelain',pt(.18,.28,5.56),T*2.48,L*14.95,Z*.54)
    m.col.box('concrete',pt(.18,.28,5.56),T*2.48,L*14.95,Z*.54)
    m.box('concrete',pt(.18,.28,5.842),T*2.17,L*14.88,Z*.03)
    for side in [-1,1]:
        x=.18+1.19*side
        m.box('porcelain',pt(x,.28,5.54),.123*T,L*15.03,Z*.71)
        m.box('alloy',pt(x,.28,5.206),.196*T,L*15.07,Z*.085)
        v0,v1=((-4.88,7.685) if side==-1 else (-4.88,5.56))
        rail(pt(x,v0,5.83),pt(x,v1,5.83),9)
        y=6.58 if side==1 else -6.02
        a=pt(.19,y,-.47)
        m.tube('porcelain',a,a+5.93*Z,.288,12)
        m.col.box('concrete',a+2.94*Z,.579*T,.575*L,5.86*Z)
        m.box('concrete',pt(.19,y,.163),T*.98,L*.92,Z*.87)
        m.box('porcelain',pt(.19,y,5.008),T*2.26,L*.534,Z*.516)
        m.box('alloy',pt(.19,y,4.698),T*.887,L*.78,Z*.18)
        rail(pt(-1.01,y+side*1.105,5.83),pt(1.37,y+side*1.105,5.83),2,side==1)
        if side==-1:
            # Both flights are visible in the spectator photograph. The timing
            # tent fits on the footpath below the top of the western flight.
            for direction in (1.,-1.):
                stairs(m,pt(.18+direction*11.63,y,.145),pt(.18+direction*1.18,y,5.84),2.11,36)
                for s,h in [(6.84,2.63),(9.73,1.08)]:
                    m.tube('porcelain',pt(.18+direction*s,y,-.25),pt(.18+direction*s,y,h),.156,9)
        else:
            stairs(m,pt(7.53,y,3.17),pt(1.36,y,5.84),1.96,17)
            m.box('porcelain',pt(8.53,y+1.05,2.98),T*2.2,L*4.29,Z*.381)
            m.col.box('concrete',pt(8.53,y+1.05,2.98),T*2.2,L*4.29,Z*.381)
            stairs(m,pt(.64,y+2.16,.1),pt(7.55,y+2.16,3.17),1.96,19)
            rail(pt(7.49,y-1.04,3.17),pt(9.58,y-1.04,3.17),2)
            rail(pt(9.58,y-1.04,3.17),pt(9.58,y+3.13,3.17),3,True)
            rail(pt(9.58,y+3.13,3.17),pt(7.49,y+3.13,3.17),2,True)
            for v in [y,y+2.16]:
                m.tube('porcelain',pt(8.52,v,-.44),pt(8.52,v,2.9),.18,9)
    for j in np.arange(-5.8,6.53,1.14):
        m.box('underside',pt(.18,j,5.282),T*2.32,L*.084,Z*.145)
    # Sidewalk and kerb below the bridge continue into the first curve.
    for sign,end in [(-1,113.45),(1,89.8)]:
        edge=lambda s:main.edge(s,sign)+sign*.12
        def width(s):
            return 4.67+0*s if sign<0 else 3.8-1.86*smooth((s-53.91)/4.8)
        def section(s):
            x=sign*width(s);zero=np.zeros_like(s)
            return np.stack([np.stack((a,zero+h),axis=-1) for a,h in
                 [(np.minimum(x,0),-.23),(np.maximum(x,0),-.23),
                  (np.maximum(x,0),.117),(np.minimum(x,0),.117)]],axis=1)
        s=spacing(0,end,1.45)
        p=main.P(s,edge(s));n=xyz(main.N(s),0.)
        stepped_walk(m,p,n,sign,width(s),-.23,.117,.20)
        m.col.sweep('concrete',p,n,Z,section(s),caps=True)
        s=spacing(0,end,2.07)
        a=main.P(s,edge(s)+sign*.25)+.119*Z;b=main.P(s,edge(s)+sign*(width(s)-.02))+.119*Z
        b[:,2]=a[:,2]=main.z(s,edge(s))+.116
        m.beam('concrete_dim',a,b,.023,.01)
    # Short grassy stand for the crowd between the steps and the car park.
    s=spacing(54.,89.61,1.13)[:,None]
    inner=main.edge(s,1)+.12+width(s)
    outer=stand_edge(s)
    v=np.array([0.,.063,.221,.44,.69,.81,.985,1.])[None,:]
    d=inner+(outer-inner)*v
    shape=smooth((s-54.)/4.9)*smooth((89.61-s)/5.43)
    h=main.z(s,main.edge(s,1)+.12)+.113
    z=h*(1-v)+9.16*v+np.interp(v,[0,.063,.221,.44,.69,.81,.985,1],[0,.08,.42,.86,.92,.78,.04,-.17])*shape
    z=z-.36*(1-shape)**2*v
    bank=xyz(main(s,d),z)
    from scipy.interpolate import LinearNDInterpolator
    m.park_bank=LinearNDInterpolator(bank[:,:,:2].reshape(-1,2),bank[:,:,2].ravel())
    m.grid('verge_turf',bank,mapping(bank))
    m.col.grid('verge_turf',bank,mapping(bank))
    # Short green-railed canal span before the approach to the bank road.
    for side in (-1,1):
        a,b=(110.,130.) if side<0 else (111.,122.)
        s=spacing(a,b,.99);d=main.edge(s,side)+side*.28
        p=main.P(s,d);L=xyz(main.N(s),0)
        m.sweep('concrete',p,L,Z,slab(-.24,.24,-1.43,.18),caps=True)
        m.sweep('green_rail',p,L,Z,slab(-.124,.124,.18,.265),caps=True)
        m.sweep('green_rail',p,L,Z,slab(-.085,.085,1.026,1.136),caps=True)
        m.sweep('green_rail',p,L,Z,slab(-.055,.055,.66,.734),caps=True)
        m.beam('green_rail',p,p+1.1*Z,.097)
        m.col.sweep('concrete',p,L,Z,slab(-.193,.193,-.21,1.12),caps=True)


def kuzumi(ms):
    m=Mesh('kuzumi_overpass','None','ss14_crossings')
    detail=Mesh('kuzumi_headwalls','None','ss14_crossings')
    ms.extend([m,detail])
    # Live road above the removed auto tunnel and the two skewed carriageways.
    t=unit([1.,-.048,0]);l=np.cross(Z,t)
    def vp(x,y,z):
        x,y,z=np.broadcast_arrays(x,y,z)
        return np.stack([x,-177.7-.048*(x+140)+y,align_deck(x)+z],axis=-1)
    import route301
    route301.build(ms,m,detail)
    # Portal at road station 621, flared wing walls along the bank.
    for sign in [-1,1]:
        ss=np.array([581.,586.,590.,597.,603.,608.,633.,636.,641.,647.,653.,659.])
        offset=np.array([5.11,5.06,4.92,4.68,4.44,4.28,4.28,4.35,4.66,4.81,5.01,5.33])*sign
        base=main.P(ss,offset);lat=xyz(main.N(ss),0)
        upper=np.array([.10,.56,1.11,2.35,3.38,4.61,4.61,4.28,3.19,2.18,1.31,.11]) if sign>0 else np.array([.17,.9,1.71,2.85,3.95,5.18,5.18,4.64,3.81,2.79,1.62,.22])
        q=np.array([slab(*sorted([-.04*sign,.84*sign]),-.53,h) for h in upper])
        m.sweep('concrete',base,lat,Z,q,caps=True)
        m.col.sweep('concrete',base,lat,Z,q,caps=True)
        detail.sweep('concrete_dim',route301.end_return(base+Z*upper[:,None],.068),lat,Z,slab(*sorted([-.093*sign,.91*sign]),-.115,.092),caps=True)
        detail.sweep('concrete_dim',route301.end_return(base,.034),lat,Z,slab(*sorted([-.108*sign,.375*sign]),-.09,.12),caps=True)
        for lo,hi in [(609,614.5),(616,625),(626.5,632)]:
            t0=main.P(lo,4.205*sign)+3.62*Z
            t1=main.P(hi,4.205*sign)+3.62*Z
            detail.beam('iron',t0,t1,.15,.13)
            detail.beam('strip_cover',t0-Z*.09,t1-Z*.09,.14,.083)
    # The underbridge roof rests on the vertical walls and continues through
    # to the edge of each sidewalk. No colliding skin over the track itself.
    p=vp(np.array([-145.25,-134.7]),0,-1.035)
    for d in [-11.35,-7.6,-4.2,-1.,3.,6.8,10.8]:
        m.beam('concrete_dim',p[0]+d*l,p[1]+d*l,.46,.318)
    m.sweep('concrete',p,l,Z,slab(-12.04,12.04,-.103,.32),caps=True)
    m.col.sweep('concrete',p,l,Z,slab(-12.04,12.04,-.11,.29),caps=True)
    for s in [608.,633.]:
        p=main.P(s,0)
        a=main.P(s,-4.98);b=main.P(s,4.98)
        a[2]=align_deck(a[0])-1.092;b[2]=align_deck(b[0])-1.092
        detail.beam('concrete',a,b,.64,.685)
        detail.beam('concrete_dim',a-.33*Z,b-.33*Z,.79,.069)
    # The sloping concrete facing and its upper road share the same crest.
    # See embankment.pave. The southern end continues to the Route 301 deck.

def west_end(ms):
    deck=Mesh('ohashi_junction','Visible Mesh','ss14_crossings')
    mb=Mesh('ohashi_abutment','None','ss14_crossings')
    ms.extend([deck,mb])
    # Join the outside of the left turn with a trimmed paved T-junction.
    # Boundary samples are shared with the road rather than covered by it.
    sta=ramp.stations
    p=ramp.points[sta>=202.-1e-5,0]
    uv=inv(p[:,:2])
    s=dist(uv)
    vEnd=uv[0,1]
    # L-shaped external boundary. Upper end follows the crest road, lower
    # end turns back to the deck below the carriageway's southern kerb.
    corner=np.abs(uv[:,0]+113.95).argmin()
    assert corner>=8
    returns=np.array([[-118.37,vEnd],[-118.56,13.69],[-119.61,11.62],[-121.03,9.773]])
    x=returns[:,0]
    a=np.vstack([xyz(br(x,returns[:,1]),west_grade(x)),xyz(br(-122.,np.linspace(5.24,-5.24,corner-3)),17.48)])
    u=np.linspace(-122.,-96.,len(uv)-corner)
    b=xyz(br(u,-5.24),west_grade(u))
    e=np.vstack((a,b[1:]))
    # Coons strip from west/south to the curved right edge.
    t=np.array([0.,.28,.56,.8,1.])
    h=(1.-t[None,:,None])*e[:,None]+t[None,:,None]*p[:,None]
    deck.grid('city',h,mapping(h))
    # Add the western approach. Step retaining walls will cover only the
    # exposed soil, distant street grade blends to the existing junction.
    u=spacing(-222.,-122.,3.)
    widths=np.linspace(0,1,len(a)-4)
    v=-5.24+widths[None,:]*10.48
    p=xyz(br(u[:,None],v),west_grade(u)[:,None])
    p[-1]=a[4:][::-1]
    deck.grid('city',p,mapping(p))
    # Continue the cantilevered sidewalks over the lower street.
    # The lower street and both paths keep independent collision.
    for side in (-1,1):
        shift=side*np.array([5.24,9.97])
        walk=xyz(br(u[:,None],shift[None,:]),west_grade(u)[:,None])
        for target in (mb,mb.col):
            target.grid('concrete',walk+.116*Z,reverse=side<0)
            target.grid('concrete',np.stack([walk[:,0]-.22*Z,walk[:,0]+.116*Z],axis=1),reverse=side<0)
            target.grid('concrete_dim',np.stack([walk[:,1]-1.041*Z,walk[:,1]+.116*Z],axis=1),reverse=side>0)
            target.patch('concrete_dim',walk[-1,0]+.116*Z,walk[-1,0]-1.041*Z,walk[-1,1]-1.041*Z,walk[-1,1]+.116*Z,reverse=side<0)
        r=walk[:,1]
        mb.sweep('concrete',r,N,Z,slab(-.14,.14,-.28,.24),caps=True)
        for h in [.4,.786,1.135]:mb.sweep('alloy',r+h*Z,N,Z,ellipse(.041,.041,7),smooth=True)
        mb.beam('porcelain',r,r+1.16*Z,.086)
        mb.col.sweep('concrete',r,N,Z,slab(-.069,.069,.1,1.145),caps=True)
    u_=spacing(-203.,-122.,2.77)
    # The footpath returns close both outer portions of the end wall.
    # The fascia below the carriageway ends just behind those returns.
    u_[-1]=u[-1]-.037
    mb.sweep('concrete_dim',xyz(br(u_,0.),west_grade(u_)),N,Z,slab(-9.953,9.953,-1.03,-.02),caps=True)
    # Close the curved border behind the west barricades.
    p0=a[:5]
    norm=xyz(left(unit(np.gradient(p0[:,:2],axis=0))),0)
    for target in (mb,mb.col):
        target.sweep('concrete',p0,norm,Z,slab(-1.526,.0,-.41,.118),caps=True)
    # The sidewalk fills the gap between the riverside wing walls and the
    # start of the new footpaths, without covering the left-turn driving line.
    c=ramp.points[sta>=218.-1e-6,-1]
    k=inv(c[:,:2]);d=xyz(br(k[:,0],10.4),c[:,2]+.11)
    cp=np.stack([c+.10*Z,d],axis=1)
    mb.grid('concrete',cp,mapping(cp))
    mb.col.grid('concrete',cp)
    mb.grid('concrete',np.stack([c-.08*Z,c+.10*Z],axis=1))
    mb.grid('concrete',np.stack([d-1.94*Z,d],axis=1),reverse=True)
    mb.col.grid('concrete',np.stack([d-1.94*Z,d],axis=1),reverse=True)
    mb.sweep('parapet',d,N,Z,slab(-.25,.01,-.45,.165),caps=True)
    for z1 in [.39,.756,1.16]:mb.sweep('alloy',d+z1*Z,N,Z,ellipse(.055,.055,7),smooth=True)
    mb.beam('porcelain',d,d+Z*1.176,.096)
    # Reinforced end beam from the western entrance wall to span 1.
    u=spacing(-109,-96,2.0)
    # The end beam runs below the sidewalk and sits inside its fascia.
    beam_u=u.copy()
    beam_u[0]-=.043
    beam_u[-1]+=.027
    mb.sweep('concrete',on(beam_u),N,Z,slab(-10.335,10.38,-1.94,-.417),caps=True)
    mb.col.sweep('concrete',on(u),N,Z,slab(-10.38,10.38,-1.94,-.427),caps=True)
    r=xyz(br(u,-7.79),west_grade(u))
    mb.sweep('concrete',r,N,Z,slab(-2.59,2.56,-.51,.113),caps=True)
    mb.col.sweep('concrete',r,N,Z,slab(-2.59,2.56,-.51,.113),caps=True)
    w=xyz(br(u,-5.11),west_grade(u))
    mb.sweep('parapet',w,N,Z,slab(-.29,.09,-.33,.77),caps=True)
    mb.col.sweep('concrete',w,N,Z,slab(-.29,.09,-.33,.77),caps=True)
    # Dressed retaining wall faces behind the second turnaround.
    a=xyz(br(-102.82,np.array([-17.25,-10.6,10.6,33.6])),np.array([15.21,15.87,15.87,15.4]))
    for target in (mb,mb.col):
        target.sweep('concrete',a,-D,Z,slab(-.04,.44,-4.92,.25),caps=True)
        target.box('concrete',xyz(br(-102.60,13.3),14.72),D*.385,N*40.4,Z*.304)
        for v0,v1 in [(-17.25,-7.0),(33.6,36.2)]:
            q=xyz(br(-101.47,np.array([v0,v1])),np.array([15.33,15.68]))
            if target is mb and v0<0:q[0]-=.052*N
            target.sweep('concrete',q,-D,Z,slab(-1.58,1.57,-4.21,.26),caps=True)
    for sgn in [-1,1]:
        u=spacing(-198.,-123.,2.5)
        q=xyz(br(u,sgn*5.12),west_grade(u))
        mb.sweep('paint',q+.014*Z,N,Z,slab(-.063,.063,-.004,.004))
        mb.sweep('concrete',q+sgn*.32*N,N,Z,slab(-.19,.19,-.95,.16),caps=True)
        mb.sweep('porcelain',q+sgn*.32*N,N,Z,slab(-.10,.10,.46,.77),caps=True)
        mb.col.sweep('concrete',q+sgn*.32*N,N,Z,slab(-.105,.105,-.01,.77),caps=True)
        mb.beam('porcelain',q+sgn*.32*N,q+sgn*.32*N+Z*.79,.131)
    # East bank, the road where the stop control stands.
    for sign in [-1,1]:
        s=bridge.stations[bridge.stations>=465.-1e-5]
        s=np.r_[465.,s[s>465.]]
        if sign<0:
            d=bridge.P(s,-4.25)
            q=slab(-5.87,0.,-1.62,.137)
            for target in (mb,mb.col):target.sweep('concrete',d,N,Z,q,caps=True)
            continue
        # Replace the intersecting STOP platform and walkway with one
        # profile. Preserve the same kerb face beside the timed lane.
        s=np.unique(np.r_[s,468.,474.,484.])
        d=bridge.P(s,4.25)
        top=np.where(s<=484.,marshal_top(s-96.)-d[:,2],.137)
        q=np.array([[[0.,-1.62],[5.87,-1.62],[5.87,z],[.77,z],[0.,.137]] for z in top])
        for target in (mb,mb.col):
            target.sweep('concrete',d,N,Z,q)
            for k in [0,-1]:
                target.patch('concrete',d[k]-1.62*Z,d[k]+5.87*N-1.62*Z,
                             d[k]+5.87*N+.137*Z,d[k]+.137*Z,reverse=k==0)
def make(m,props,work):
    footbridge(m)
    kuzumi(m)
    west_end(m)
if __name__=='__main__':
    import paving
    paving.make()
    meshes=[];make(meshes,[],None)
    for obj in meshes:
        p,n,uv,f=obj.collect()
        print(obj.name,len(obj),len(p),len(obj._collision) if obj._collision else '-')
        if obj.mode=='Visible Mesh':
            for mat,faces in f.items():
                a,b,c,d=p[faces].transpose(1,0,2)
                signed=np.minimum(np.cross(b-a,c-a)[:,2],np.cross(c-a,d-a)[:,2])
                if signed.min()<=0:print('bad',sum(signed<=0),np.round(p[faces[signed.argmin()]],2))

