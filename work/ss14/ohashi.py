"""Toyota Ohashi / Yahagi River. Dimensions in m.
The Miyaji general arrangement supplies the span axes and the arch rise.
Deck sections, openings and street furniture are a simplified reconstruction.
"""
from surfaces import *
from fabric import *
D=xyz(bd,0);N=xyz(bn,0)
def h(u):return bridge.Z(np.asarray(u)+96)
def on(u,v=0,w=0):
    u,v,w=np.broadcast_arrays(u,v,w)
    return xyz(br(u,v),h(u)+w)
def slab(x0,x1,y0,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def ellipse(r1,r2,sides=10):
    a=np.arange(sides)*np.pi*2/sides
    return np.stack([r1*np.cos(a),r2*np.sin(a)],axis=-1)
def bands(m,mat,u,l,r,b,t,collide=False):
    m.sweep(mat,on(u),N,Z,slab(l,r,b,t),caps=True)
    if collide:m.col.sweep(mat,on(u),N,Z,slab(l,r,b,t),caps=True)
def spacing(a,b,d):
    return np.linspace(a,b,int(np.ceil(abs((b-a)/d)))+1)
def stepped_walk(m,p,lateral,side,width,bottom,top,rim,kerb_top=.148):
    # A single stepped outline: tile and kerb meet on a shared edge.
    # No second slab behind the vertical face seen from the road.
    n=np.broadcast_to(lateral,p.shape)
    w=np.broadcast_to(width,(len(p),))
    assert np.all(w>rim) and top<kerb_top and side in (-1,1)
    x=np.stack([np.zeros_like(w),np.full_like(w,rim),w],axis=1)*side
    def band(steps,material):
        q=np.stack([np.stack((x[:,i],np.full_like(w,h)),axis=1) for i,h in steps],axis=1)
        m.sweep(material,p,n,Z,q[:,::side],closed=False)
    band([(0,bottom),(1,bottom),(2,bottom),(2,top),(1,top)],'concrete')
    band([(1,top),(1,kerb_top),(0,kerb_top),(0,top),(0,bottom)],'parapet')
    for k,reverse in [(0,side>0),(-1,side<0)]:
        a,b,c=p[k]+x[k,:,None]*n[k]
        for mat,l,r,z0,z1 in [('concrete',a,b,bottom,top),('concrete',b,c,bottom,top),
                              ('parapet',a,b,top,kerb_top)]:
            m.patch(mat,l+z0*Z,r+z0*Z,r+z1*Z,l+z1*Z,reverse=reverse)

def marshal_top(u):
    # One level table platform between the sloping bridge and the stadium.
    edge=bridge.z(np.array([465.,484.]),4.25)+.137
    table=h(375.05)+.085
    return np.interp(u,[369.,372.,378.,388.],[edge[0],table,table,edge[1]])

def deck(make,lo,hi,tag):
    m=Mesh('ohashi_span_'+tag,'None','ss14_ohashi')
    detail=Mesh('ohashi_detail_'+tag,'None','ss14_ohashi')
    make.extend([m,detail])
    u=np.unique(np.r_[bridge.stations-96,lo,hi])
    u=u[(u>=lo)&(u<=hi)]
    # The track above is the only contact surface exposed to the tyres.
    # Concrete apron, dark lower fascia and two hollow girders below it.
    bands(m,'concrete',u,-10.38,10.38,-.54,-.095)
    bands(m,'underside',u,-10.30,10.30,-.61,-.54)
    m.col.sweep('concrete',on(u),N,Z,slab(-10.38,10.38,-.61,-.125),caps=True)
    sx=spacing(lo+1.1,hi-1.1,5.6)
    detail.box('underside',on(sx,0,-.912),.16*D,18.73*N,.61*Z)
    detail.box('alloy',on(sx,0,-1.22),.25*D,18.8*N,.055*Z)
    for side in [-1,1]:
        y=side*4.34
        rib=np.array([[-1.85,-.55],[-1.30,-1.72],[-1.12,-1.89],[1.12,-1.89],[1.30,-1.72],[1.85,-.55]])
        m.sweep('underside',on(u,y),N,Z,rib)
        bands(m,'alloy',u,y-1.33,y+1.33,-1.92,-1.87)
        m.col.sweep('underside',on(u,y),N,Z,slab(-1.31,1.31,-1.91,-.6),caps=True)
        bands(detail,'porcelain',u,side*8.65-.12,side*8.65+.12,-1.13,-.58)
        bands(detail,'iron',u,side*8.65-.17,side*8.65+.17,-1.17,-1.11)
        bands(detail,'alloy',u,side*.85-.08,side*.85+.08,-1.27,-.53)
        detail.sweep('porcelain',on(u,side*1.96,-.83),N,Z,ellipse(.073,.073,8),smooth=True)
        # Footpaths on both sides of the 8.5 m carriageway.
        # Terminate the walkway on the back of the barrier. The two
        # surfaces form one folded strip, with a separate collision slab.
        back=4.88-(.105+.14)*.02/.85
        walk=np.array([[4.88,-.14],[10.18,-.14],[10.18,.105],[back,.105]])
        walk[:,0]*=side
        m.sweep('concrete',on(u),N,Z,walk[::side],closed=False)
        for at,reverse in ((-96.,True),(369.,False)):
            if at==lo or at==hi:
                end=walk[::side]
                m.patch('concrete',*on(at,end[:,0],end[:,1]),reverse=reverse)
        m.col.sweep('concrete',on(u),N,Z,slab(*sorted([side*4.25,side*10.40]),-.139,.105),caps=True)
        bands(detail,'parapet',u,*sorted([side*10.18,side*10.47]),-.285,.275)
        bands(detail,'alloy',u,*sorted([side*10.39,side*10.49]),-.43,-.29)
        bands(detail,'porcelain',u,*sorted([side*10.38,side*10.52]),-.47,-.41)
        # Softly bevelled inner face, recessed rail foot and raised reflectors.
        kerb=np.array([[back,.105],[4.86,.71],[4.80,.80],[4.46,.80],[4.39,.735],
                       [4.36,.29],[4.25,.10],[4.25,-.14],[4.88,-.14]])
        kerb[:,0]*=side
        m.sweep('parapet',on(u),N,Z,kerb[::side],closed=False)
        m.col.sweep('concrete',on(u),N,Z,slab(*sorted([side*4.27,side*4.86]),-.14,.80),caps=True)
        bands(detail,'alloy',u,*sorted([side*4.435,side*4.80]),.792,.83)
        bands(detail,'porcelain',u,*sorted([side*4.44,side*4.78]),.829,.851)
        bands(detail,'concrete_dim',u,*sorted([side*4.23,side*4.31]),-.082,.085)
        r=spacing(lo+.78,hi-.78,2.5)
        detail.box('porcelain',on(r,side*4.366,.605),.31*D,.075*N,.115*Z)
        detail.box('lens',on(r-.13,side*4.322,.608),.10*D,.028*N,.078*Z)
        r=spacing(lo+.15,hi-.15,2.4)
        detail.box('porcelain',on(r,side*10.285,.763),.113*D,.109*N,1.09*Z)
        for z,d in [(1.295,.092),(.85,.05),(.50,.043)]:
            detail.sweep('porcelain',on(u,side*10.255,z),N,Z,ellipse(d,d*.76,6),smooth=True)
        m.col.sweep('alloy',on(u,side*10.26),N,Z,slab(-.07,.07,.09,1.29),caps=True)
        # Pavement joints and railing anchors stop the very long paths
        # reading as perfectly smooth extrusions.
        joints=spacing(lo,hi,4.25)[1:-1]
        detail.box('concrete_dim',on(joints,side*7.53,.107),D*.026,N*5.18,Z*.003)
    # Seal exposed ends at the bridge joints, below the tread of the next piece.
    for u0 in [lo+.16,hi-.16]:
        detail.box('underside',on(u0,0,-1.),.21*D,16.5*N,.82*Z)
        detail.box('alloy',on(u0,0,-1.425),.27*D,16.63*N,.057*Z)

def arch_frame(s):
    # Smooth crown, splitting into two legs with a rounded throat.
    s=np.asarray(s)
    a=(s-70.)/68.755
    rise=34.15*(1.-a*a)
    slope=-2.*34.15*a/68.755
    return rise,slope

def pierce(m,fn,a,b,inner,outer,windows,wall0=True,wall1=True,nx=8,ny=4):
    """Paired quad skins with through-bores in a parametric strip.
    Rectangular loops outside each window flow to an ellipse and an inner wall.
    fn(s,d,z) maps strip coordinates to the arch frame.
    """
    def xyzat(s,t,k):
        s,t=np.broadcast_arrays(s,t);d=inner(s)*(1-t)+outer(s)*t
        return fn(s,d,k)
    def side(p,q,reverse=False):
        m.grid('arch',np.stack([p,q],axis=1),reverse=reverse)
    stations=[a]+[v for center,rx,ry,fy in windows for v in [center-rx,center+rx]]+[b]
    for j,(x0,x1) in enumerate(zip(stations,stations[1:])):
        if x1-x0<1e-6:continue
        is_cut=j%2==1
        s=np.linspace(x0,x1,nx+1) if is_cut else spacing(x0,x1,2.2)
        t=np.linspace(0,1,ny+1)
        q=[xyzat(s[:,None],t[None,:],k) for k in (-1,1)]
        if wall0:side(q[0][:,0],q[1][:,0])
        if wall1:side(q[0][:,-1],q[1][:,-1],True)
        if not is_cut:
            for k in range(2):m.grid('arch',q[k],reverse=(k==0))
            continue
        center,half,rz,fy=windows[j//2]
        # counterclockwise as seen from above, starting at lower left
        iseq=np.r_[np.arange(nx),np.full(ny,nx),np.arange(nx,0,-1),np.zeros(ny,int)]
        it=np.r_[np.zeros(nx,int),np.arange(ny),np.full(nx,ny),np.arange(ny,0,-1)]
        i=np.r_[iseq,0];l=np.r_[it,0]
        phi=np.arctan2(2*t[l]-1,(s[i]-center)/half)
        ph=np.unwrap(phi)
        # Equal angular spacing within each quadrant, including the corners.
        corners=[0,nx,nx+ny,2*nx+ny,2*(nx+ny)]
        ph=np.interp(np.arange(len(ph)),corners,ph[corners])
        rr=center+rz*np.cos(ph)
        tt=.5+fy*np.sin(ph)
        inside=[]
        for k in (0,1):
            edge=q[k][i,l]
            hole=xyzat(rr,tt,2*k-1)
            side(edge,hole,k==0)
            inside.append(hole)
        side(inside[0],inside[1],True)

def big_arch(make,start,tag):
    m=Mesh('ohashi_rib_'+tag,'None','ss14_ohashi')
    make.append(m)
    # End width follows the diverging edge ribs in plan. Slender splice
    # near midspan. Distances and window sizes read from the drawings.
    outer=PchipInterpolator([0,8,24,39,47,54,70,86,93,101,116,132,140],[14.75,14.27,9.6,5.88,4.52,3.82,3.29,3.82,4.52,5.88,9.6,14.27,14.75])
    def gap(s):
        d=np.minimum(s,140-s)
        return np.sqrt(np.maximum(0,(46.5-d)))*np.interp(d,[0,14,32,46.5],[1.385,1.39,.96,.845])
    def fn(s,d,k):
        z,g=arch_frame(s)
        depth=1.03+.21*np.abs(s-70.)/70.
        up=(Z-g[...,None]*D)/np.sqrt(1+g*g)[...,None]
        return on(start+s,d,z)+up*(k*depth[...,None])
    for a,b in [(1.245,46.5),(93.5,138.755)]:
        wins=[(9,5.15,3.6,.312),(19.5,4.52,2.84,.265)]
        if a>70:wins=[(140-x,v,w,y) for x,v,w,y in wins[::-1]]
        for sign in (1,-1):
            f,g=(gap,outer) if sign==1 else (lambda s:-outer(s),lambda s:-gap(s))
            pierce(m,fn,a,b,f,g,wins,nx=8,ny=4)
    pierce(m,fn,46.5,93.5,lambda s:-outer(s),outer,
        [(51,3.8,2.61,.305),(58,2.91,2.0,.29),(82,2.91,2.,.29),(89,3.8,2.61,.305)],nx=6,ny=8)
    # The first and last cross girders support the springings, each with a
    # short tapered steel wing above the footpath.
    for sign in (-1,1):
        for root,dir0 in ((start,1),(start+140,-1)):
            s=spacing(0,29,1.7)
            z=.28+8.65*np.sin(np.pi*s/29)**.9
            v=sign*(13.5-6.8*s/29)
            center=on(root+dir0*s,v,z)
            normal=unit(np.cross(Z,np.gradient(center,axis=0)))
            up=unit(np.cross(np.gradient(center,axis=0),normal))
            section=np.array([[-1.08,-.66],[.91,-.67],[1.16,-.45],[1.15,.48],[.87,.71],[-1.04,.68],[-1.17,.45],[-1.16,-.45]])
            m.sweep('arch',center,normal,up,section)
            m.box('porcelain',on(root+dir0*1.95,12.1*sign,.205),3.78*D,5.8*N,1.05*Z)
            m.box('porcelain',on(root+dir0*28.7,6.81*sign,.367),1.71*D,2.26*N,.65*Z)
        s=np.linspace(15.4,124.6,29)
        t=70+(s-70)*.79
        v0=np.maximum(5.28,5.3+(np.abs(s-70)/55)**2*1.75)
        v1=np.maximum(gap(t)+.52,outer(t)-.95)
        p=on(start+s,sign*v0,.28);q=fn(t,sign*v1,-.94)
        m.tube('cable',p,q,.053,7)
        unitCable=unit(q-p)
        m.tube('porcelain',p,p+unitCable*1.12,.109,8)
        m.tube('alloy',q,q-unitCable*.47,.118,8)
        m.box('arch',p,.58*D,.57*N,.42*Z)
        # Wide, locally flared walking deck below the arch springings.
        s=spacing(0,140,2.5)
        w=np.maximum(10.67,10.68+4.3*(np.exp(-(s/15)**2)+np.exp(-((s-140)/15)**2)))
        inner=np.full_like(s,10.4);lo=inner if sign>0 else -w;hi=w if sign>0 else -inner
        section=np.stack([np.stack((lo,lo*0-.52),axis=-1),np.stack((hi,hi*0-.52),axis=-1),np.stack((hi,hi*0+.099),axis=-1),np.stack((lo,lo*0+.099),axis=-1)],axis=1)
        m.sweep('parapet',on(start+s),N,Z,section,caps=True)
        m.sweep('porcelain',on(start+s,sign*(w-.05),.248),N,Z,slab(-.114,.114,-.2,.1),caps=True)


def piers(make):
    m=Mesh('ohashi_piers','None','ss14_ohashi')
    detail=Mesh('ohashi_access','None','ss14_ohashi')
    make.extend([m,detail])
    for u in (-101.3,-49.,9.,149.,289.,364.6):
        # The left-bank portal has a separate shaft outside each traffic
        # lane. Both approaches to the barrels must pass between them.
        full=u in (-101.3,-49.,364.6)
        for sign in ((0,) if full else (-1,1)):
            center=sign*9.70
            floor={-101.3:10.,-49.:10.,9.:10.,149.:1.5,289.:10.,364.6:9.}[u]
            low=xyz(br(u,center),floor);high=on(u,center,-1.93)
            length=9.72 if full else 2.38
            width=1.36 if full else 1.78
            if full and u!=-49:width=2.
            # Rounded ends, full web. The foundation is a simplified collision slab.
            section=[]
            for i in (1,-1):
                a=np.linspace(0,np.pi,11)+(i<0)*np.pi
                section.extend(np.c_[width*np.cos(a),i*(length-width)+width*np.sin(a)])
            m.sweep('concrete',[low,high],D,N,section,smooth=True)
            m.col.box('concrete',(low+high)*.5,2*width*D,2*length*N,high-low)
            m.box('parapet',high-.085*Z,D*(width*2+.3),N*(2*length+.48),.44*Z)
            m.box('concrete_dim',high-.42*Z,D*(width*2+.12),N*(2*length+.30),.3*Z)
            for v in ([-7.,-4.3,0.,4.3,7.] if full else [center-1.1,center+1.1]):
                m.box('iron',on(u,v,-1.79),D*1.6,N*1.65,.34*Z)
                m.box('concrete_dim',on(u,v,-1.40),D*1.26,N*1.4,.60*Z)
            if u in (9.,289.,149.):
                m.box('concrete',on(u,sign*10.23,-1.185),4.25*D,8.9*N,1.21*Z)
                m.col.box('concrete',on(u,sign*10.23,-1.18),4.25*D,8.9*N,1.24*Z)
                for corner in [-1,1]:
                    p=on(u+corner*1.84,sign*9.55,-2.06)
                    m.tube('porcelain',p,p+1.46*Z,.086,9)
                    m.box('iron',p+.13*Z,.16*D,.72*N,.28*Z)
            else:
                m.box('concrete',on(u,0,-1.19),D*2.55,N*18.8,Z*1.16)
                m.col.box('concrete',on(u,0,-1.18),D*2.55,N*18.78,Z*1.16)
    # Paired sculpted stairways extending from the west river pier.
    for side in [-1.,1.]:
        q=on(8.95,side*11.78,.105);foot=br(4.4,side*25.4)
        b=xyz(foot,base_z(foot)-.03)
        vec=q-b;run=np.linalg.norm(vec[:2])
        f=unit(vec* [1,1,0]);l=np.cross(Z,f)
        steps=40
        s=(np.arange(steps)+.5)/steps
        center=b+s[:,None]*vec
        detail.box('concrete',center-.064*Z,f*(run/steps),l*3.012,Z*.30)
        detail.beam('concrete',b-.26*Z,q-.26*Z,3.41,.50)
        detail.col.beam('concrete',b-.12*Z,q-.12*Z,3.46,.38)
        for edge in [-1,1]:
            a0=b+l*edge*1.66
            a1=q+l*edge*1.66
            ss=np.linspace(0,1,17)
            curve=a0+ss[:,None]*vec+Z*(.12*np.sin(np.pi*ss))[:,None]
            section=np.array([[-.155,-.73],[.155,-.73],[.155,.89],[-.155,.89]])
            detail.sweep('arch',curve,l,Z,section,caps=True)
            detail.col.beam('concrete',a0+.14*Z,a1+.14*Z,.315,1.59)
            detail.sweep('alloy',curve+Z*1.02,l,Z,ellipse(.047,.047,8),smooth=True)
            detail.beam('porcelain',curve[::2],curve[::2]+1.025*Z,.048)
            for t in [.37,.67]:
                # Dark inset maintenance windows and light rounded rims.
                p=a0+t*vec+Z*.26+edge*.157*l
                a=np.linspace(0,2*np.pi,17)
                u=unit(vec)
                surf=p+np.cos(a)[:,None]*f*.61+np.sin(a)[:,None]*Z*.29
                detail.tube('porcelain',surf[:-1],surf[1:],.039,6)
                for j in range(8):
                    sa=np.linspace(-.49*np.pi,.49*np.pi,9)[j:j+2]
                    mid=p+.614*np.sin(sa)[:,None]*f
                    off=.29*np.cos(sa)[:,None]*Z
                    detail.grid('port_glass',np.stack([mid-off,mid+off],axis=1),reverse=edge>0)
        detail.box('concrete',q+.82*f-.16*Z,f*2.46,l*3.65,Z*.31)
        detail.col.box('concrete',q+.82*f-.16*Z,f*2.46,l*3.65,Z*.31)
    # Terrace steps between the turnaround and the levee.
    z=12.40
    for i in range(15):
        p=xyz(br(-96.24-.43*i,13.3),z+.173*i)
        m.box('concrete',p-.13*Z,D*.435,N*40.4,Z*.32)
        detail.box('parapet',p+.187*D+.032*Z,D*.069,N*40.4,Z*.012)
    m.col.beam('concrete',xyz(br(-96,13.3),12.26),xyz(br(-102.7,13.3),14.94),40.4,.32)
    for v in [-6.9,33.45]:
        a=xyz(br(-96.1,v),12.37);b=xyz(br(-102.9,v),15.13)
        detail.beam('parapet',a,b,.28,.7)
        detail.tube('alloy',a+Z,b+Z,.052,8)
        p=a+(b-a)*np.linspace(0,1,6)[:,None]
        detail.tube('alloy',p,p+Z,.042,7)

def lamps(make):
    m=Mesh('ohashi_swan_necks','None','ss14_ohashi');make.append(m)
    # Curved standards on the approaches. Leave the cable fans unobstructed.
    # The paired lights end with the concrete parapets. At the STOP tent
    # the roof cameras show one standard on the right, then one on the left.
    for u in [-79.8,-50.8,-22.25,4.15,143.3,155.2,295.7,315.9,337.6,361.6,374.7,394.4]:
        for side in {374.7:(-1,),394.4:(1,)}.get(u,(-1,1)):
            a=np.linspace(-.06,1.24,13)
            v=side*(6.23-4.18*(1-np.cos(a)))
            z=.32+7.42*(np.sin(a)+.062)
            c=on(u,v,z)
            n=unit(np.cross(np.gradient(c,axis=0),D))
            m.sweep('porcelain',c,D,n,ellipse(.109,.109,8),smooth=True)
            level=.1 if u<369. else bridge.z(u+96.,side*4.25)+.131-h(u)
            base=on(u,side*6.22,level)
            m.tube('alloy',base,base+1.26*Z,.161,10)
            m.box('iron',base+.094*Z,.48*D,.48*N,Z*.18)
            p=c[-1]-N*side*.24
            m.box('porcelain',p,.695*D,.55*N,.194*Z)
            m.box('swan_lens',p-.116*Z,.55*D,.43*N,.049*Z)
def smooth_connections(mesh,limit=38.):
    """Continue normals across aligned strip ends, without welding UVs or
    changing the collision topology. A crease at a window rim stays sharp.
    """
    from collections import defaultdict
    parts=defaultdict(list)
    for part in mesh.parts:
        mat,p,f,n,uv=part
        if mat not in ('arch','concrete','parapet','underside','alloy','porcelain','concrete_dim'):continue
        parts[mat].append(part)
    changes=0
    for group in parts.values():
        p=np.vstack([t[1] for t in group])
        normals=np.vstack([t[3] for t in group])
        # Only duplicated positions have a boundary. Existing smooth fans
        # inside a grid are already represented by a single vertex.
        _,idx,count=np.unique(np.round(p,5),axis=0,return_inverse=True,return_counts=True)
        idx=idx.ravel()
        ids=np.argsort(idx);starts=np.cumsum(count)-count
        lo=np.cos(np.deg2rad(limit))
        for k in np.flatnonzero(count>1):
            i=ids[starts[k]:starts[k]+count[k]]
            ns=normals[i]
            dot=ns@ns.T
            accept=dot>lo
            if not np.any(accept & (dot<.999999999)):continue
            # Avoid joining the two sides of an actual folded profile via
            # one intermediate face. Pair only compatible smoothing islands.
            for j in range(len(i)):
                selected=np.flatnonzero(accept[j])
                if len(selected)<2 or not np.all(accept[np.ix_(selected,selected)]):continue
                normals[i[j]]=unit(ns[selected].sum(axis=0))
                changes+=1
        assert np.allclose(np.linalg.norm(normals,axis=1),1.,atol=1.e-6)
        offset=0
        for _,p,f,n,uv in group:
            n[:]=normals[offset:offset+len(p)]
            offset+=len(p)
    return changes

def make(meshes,props,work):
    start=len(meshes)
    for lo,hi,tag in [(-96.,9.,'west'),(9.,149.,'river'),(149.,289.,'east'),(289.,369.,'stadium')]:
        deck(meshes,lo,hi,tag)
    big_arch(meshes,9,'west')
    big_arch(meshes,149,'east')
    piers(meshes)
    lamps(meshes)
    for mesh in meshes[start:]:
        smooth_connections(mesh)
if __name__=='__main__':
    import paving
    paving.make();m=[];make(m,[],None)
    for o in m:
        p,n,uv,fs=o.collect()
        print(o.name,len(o),len(p),len(o._collision) if o._collision else '-',p.min(axis=0).round(1),p.max(axis=0).round(1))

