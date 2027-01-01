"""The eastern control, approach to the stadium terrace and connection to the next light."""
from surfaces import *
from fabric import *
from ohashi import D,N,spacing,slab,ellipse,on,h
from furnish import place,CONTROL,cone
from directions import disc,disk_plate,stroke
from paving import mapping
from marking import paint,dash,cross
from earthwork import sample
from landscape import linked
EAST='ss14_stadium'
def walkway(ms):
    m=Mesh('stadium_terrace','None',EAST)
    rail=Mesh('stadium_rail','None',EAST)
    ms.extend((m,rail))
    # 23 m wide plaza over the two traffic lanes. The plan follows the
    # orthophoto and the OSM walkway. The height is interpolated between banks.
    o=runout(116.3)
    t=xyz(runout.T(116.3),0)
    n=np.cross(Z,t)
    p=xyz(o,17.43)
    s=np.array([-26.,-16.3,-6.26,6.26,16.3,24.4])
    a=p+s[:,None]*n
    def layer(mat,x0,x1,z0,z1):
        axis=a.copy()
        # Fascia covers both ends of the structural deck.
        extra=.0 if mat=='concrete' else (.042 if z1==0. else .082)
        axis[0]-=extra*n
        axis[-1]+=extra*n
        m.sweep(mat,axis,-t,Z,slab(x0,x1,z0,z1),caps=True)
    layer('concrete',-11.9,11.9,-.683,-.101)
    layer('parapet',-11.94,11.94,-.11,.0)
    m.col.sweep('concrete',a,-t,Z,slab(-11.94,11.94,-.68,.0),caps=True)
    for side in [-1,1]:
        x=side*11.745
        layer('parapet',x-.18,x+.18,-.12,.185)
        axis=p+spacing(-24.,23.5,2.)[:,None]*n-t*x
        rail.beam('iron',axis+.18*Z,axis+1.37*Z,.068)
        for dz,w in [(1.36,.073),(.245,.08),(.72,.034)]:
            rail.sweep('iron',axis+dz*Z,-t,Z,ellipse(w*.51,w*.59,6),smooth=True)
        axis=p+spacing(-24.,23.5,.234)[:,None]*n-t*x
        rail.beam('alloy',axis+.243*Z,axis+1.355*Z,.023)
        m.col.sweep('iron',a,-t,Z,slab(x-.10,x+.10,0,1.4),caps=True)
    for u in [-8.75,-2.85,2.85,8.75]:
        a0=p+t*u
        m.beam('concrete_dim',a0-n*5.832-Z*.751,a0+n*5.832-Z*.751,.32,.15)
    # Recessed portals. The upper pedestrian crossing has separate collision.
    for i in (-1,1):
        o0=p+n*i*5.86
        m.box('concrete',o0-3.52*Z,24.2*t,.553*n,5.85*Z)
        m.col.box('concrete',o0-3.52*Z,24.2*t,.553*n,5.85*Z)
        m.box('parapet',o0-.839*Z,24.21*t,1.26*n,.398*Z)
        for j in [-1,1]:
            q=o0+t*j*11.68
            m.box('parapet',q-3.2*Z,1.02*t,.77*n,5.4*Z)
def shoulder(ms):
    m=Mesh('east_kerbs','None',EAST)
    ms.append(m)
    for side in [-1,1]:
        for line,s0,s1 in [(bridge,465.,bridge.L),(runout,0.,runout.L-1.)]:
            s=spacing(s0,s1,1.92)
            x=line.edge(s,side)
            p=line.P(s,x);n=xyz(line.N(s),0)
            # Short concrete edge and smooth kerb collision, recessed drainage channel.
            section=np.array([[0,-.21],[.81,-.21],[.81,.147],[.32,.147],[.262,.11],[.259,-.008],[0.,0.]])
            section[:,0]*=side
            if line is bridge:
                # The wide abutment already has its own full-height kerb.
                prev,oldn=p,n
                continue
            # Share the asphalt vertices, even on the changing-width exit.
            # The simplified collision continues to follow the smooth centreline.
            edge=line.points[:,0 if side<0 else -1]
            norm=xyz(line.N(line.stations),0)
            m.sweep('concrete',edge,norm,Z,section[::side])
            assert np.linalg.norm(prev[-1]-p[0])<1.e-4
            m.col.sweep('concrete',np.vstack([prev[:-1],p]),np.vstack([oldn[:-1],n]),Z,
                        slab(*sorted([.24*side,.81*side]),-.24,.14),caps=True)
            for start,end in [(24.,104.13),(128.48,176.)]:
                s=spacing(start,end,1.4)
                x=runout.edge(s,side)+side*1.51
                p=runout.P(s,x);n=xyz(runout.N(s),0)
                top=np.interp(s,[24.,62.,90.,104.13,128.48,141.,154.,176.],[.24,1.,3.84,5.63,5.56,2.8,.872,.11])
                high=(p+top[:,None]*Z)
                aa=slab(-.226,.226,-.756,.0)
                sec=np.broadcast_to(np.asarray(aa),(len(p),4,2)).copy()
                sec[:,2:,1]=top[:,None]
                m.sweep('concrete',p,n,Z,sec,caps=True)
                m.col.sweep('concrete',p,n,Z,sec,caps=True)
                cap=high.copy()
                cap[0]-=.052*unit(high[1]-high[0])
                cap[-1]+=.052*unit(high[-1]-high[-2])
                m.sweep('parapet',cap,n,Z,slab(-.28,.28,-.164,.019),caps=True)
                for i in range(0,len(s),3):
                    a=p[i]-.232*n[i]*side
                    m.beam('concrete_dim',a-.09*Z,a+Z*(top[i]-.155),.027,.032)
            # Fill the narrow shoulder to the retaining face below the walkway.
            s=spacing(24.,176.,1.8)
            p=runout.P(s,runout.edge(s,side))
            n=xyz(runout.N(s),0)
            a=p[:,None,:]+n[:,None,:]*np.array([.804,1.32])[None,:,None]*side+.146*Z
            m.grid('concrete',a,mapping(a),reverse=side<0)
    m=Mesh('stadium_markings','None','ss14_paint');ms.append(m)
    stop_bar=runout.L-6.77
    for side in [-1,1]:
        paint(m,'paint',runout,0.,stop_bar-.1925,lambda s:runout.edge(s,side)-side*.61,.123)
        paint(m,'paint',runout,0.,144.,.37*side,.106)
        paint(m,'yellow',runout,0.,144.,.202*side,.152)
    paint(m,'yellow',runout,144.,stop_bar-.1925,-.085,.146)
    paint(m,'paint',runout,158.,268.,lambda s:np.interp(s,[158,231,268],[.07,2.33,2.68]),.13)
    for s in np.arange(163.,242.,3.36):
        a=np.interp(s,[158,231,268],[.07,2.33,2.68])
        cross(m,'paint',runout,s,.095,a,.405,.01,.89)
    for q in np.arange(-5.22,5.66,.834):
        paint(m,'paint',runout,runout.L-4.83,runout.L-1.34,q,.36,.007)
    cross(m,'paint',runout,stop_bar,.02,4.85,.385)
def gazebo(props,work,c,t,name,scale=(.544,.544,1.294)):
    path='gazebo_white.dae'
    src='/levels/hirochi_raceway/art/shapes/objects/'+path
    work.files[ART+'hr/'+path+'.link']=(json.dumps(dict(path=src,type='normal'))+'\n').encode()
    place(props,'s_rally_gazebo_mod_frame_3x3',c,t,[1.056,1.016,1.],group=CONTROL)
    props.append(shape(name,'/'+ART+'hr/'+path,c+2.605*Z,orient(t),scale,group=CONTROL))
def control(ms,props,work):
    m=Mesh('stadium_control','None',CONTROL)
    ms.append(m)
    # The late frames show a white canopy just beyond the end of the
    # concrete parapet, a table, a red STOP, and a blue radio sign under it.
    c=on(375.05,6.56,.083)
    gazebo(props,work,c,bd,'finish_canopy',(.564,.553,.627))
    place(props,'s_rally_fold_table_01',c-1.06*N,N,group=CONTROL)
    for i in [-1,1]:
        place(props,'s_rally_fold_chair_01',c+.49*D*i-.637*N,-D,group=CONTROL)
    # The abutment itself contains the flat pad; add only the edge strips.
    from ohashi import marshal_top
    a=np.unique(np.r_[spacing(369.,388.,1.28),372.,378.])
    for i in [-1,1]:
        row=on(a,5.02 if i<0 else 10.1)
        row[:,2]=marshal_top(a)
        m.sweep('concrete',row,N,Z,slab(-.065,.065,-.95,.042),caps=True)
    for sign in [-1,1]:
        base=on(372.11,4.735*sign,.074)
        m.tube('alloy',base-.195*Z,base+2.11*Z,.033)
        if sign<0:
            disc(m,'blue_sign',base+2.051*Z-.09*D,-N,Z,.313)
            disc(m,'alloy',base+2.051*Z-.072*D,N,Z,.316)
            continue
        p=base+1.385*Z-D*.063
        disc(m,'white_sign',p,-N,Z,.318)
        disc(m,'blue_sign',p-.004*D,-N,Z,.294)
        stroke(m,'white_sign',p-.007*D,-N,Z,[(.104,.16),(-.118,-.021),(.105,.012),(-.079,-.16)],.039)
        m.box('white_sign',base+1.738*Z,.04*D,.701*N,1.336*Z)
        place(props,'s_rally_signboard_stop',base-.105*D+1.575*Z,-N,.96,group=CONTROL)
    for u in [371.7,373.26,377.32]:
        cone(props,on(u,4.56,.078),bd,sc=.88)
    for i in [-1,1]:
        a=on(373.7,4.471*i,-.017)
        m.box('parapet',a+.17*Z,5.21*D,.45*N,.38*Z)
    # Follow the bank rather than the old automatic streetlights.
    lamp=linked('pole_light_single')
    for k in [18.,56.,94.,149.,194.,240.,275.]:
        p=runout.P(k,runout.edge(k,1)+.956)
        p[2]=max(p[2],min(p[2]+.171,work.surface(p)))
        props.append(shape('runout_lamp_'+str(int(k)),lamp,p,orient(-runout.N(k)),[.79,.762,.835],group=EAST))
    disk_plate(m,bridge.P(483.,4.863),bd,'no_parking',2.521)
def make(ms,props,work):
    shoulder(ms)
    walkway(ms)
    control(ms,props,work)

