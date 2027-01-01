"""Quad pavement at the three-way junction north of Toyota Ohashi."""
from surfaces import *
from fabric import *
import bank_corner as fork

def stations(s):
    # No normal extrusion through the handbrake turn. Both cut rows are
    # shared with the cap and retain their exact position in the map.
    return np.r_[s[s<68.-1.e-6],np.linspace(68.,bank_in,13),s[s>=bank_out-1.e-6]]

def trim_ends(s,side,v):
    if side!=1:return
    # Both gravel edges continue onto the low face of the grassy wedge.
    k=(s>=bank_in-3.5)&(s<=bank_in+1.e-6)
    w=smooth((s[k]-bank_in+3.5)/3.5)[:,None,None]
    edge=v[k,:1]+np.array([[-.082,-.214,-.008],[-.198,-.534,-.065]])
    v[k,1:]+=w*(edge-v[k,1:])

def pave(meshes,pavement,mapping):
    from paving import FRACTION
    s=ramp.stations
    incoming=ramp.points[np.argmin(abs(s-bank_in))]
    outgoing=ramp.points[np.argmin(abs(s-bank_out))][::-1]
    m=pavement('crest')
    meshes.append(m)
    # Six columns continue from the upper straight to the tip of the island.
    t=np.linspace(0.,1.,11)
    xy=fork.branch(t[:,None],FRACTION[::-1][None,:])
    strip=xyz(xy,crest_height(xy))
    strip[0]=outgoing
    m.grid('city',strip,mapping(strip))

    # Public west arm, separated from the exit by the hatched island.
    # Rotate the first row onto the 5.50 m MapNG street. Widen only
    # toward the public traffic island, clear of the two racing arms.
    u=np.linspace(0.,1.,9)[:,None]
    cy=315.97+(fork.west_tip[1]-315.97)*u
    blend=smooth(u)
    x=fork._west_axis(cy)-(2.546+1.194*blend)*FRACTION[None,:]
    y=cy+1.039*(1.-blend)*FRACTION[None,:]
    w=xyz(np.stack((x,y),axis=-1),fork._west_z(y)-.031*abs(FRACTION))
    w[-1,:,2]=crest_plane(w[-1,:,:2])
    w[-2,:,2]=w[-1,:,2]-.047
    m.grid('city',w,mapping(w))

    # One common sealed top. Three mouths and the two narrow island ends
    # share the southern row. There is no inner loop or overlapping patch.
    base=np.vstack((incoming,strip[-1],(strip[-1,-1]+w[-1,0])*.5,w[-1]))
    u=dist(base[:,:2]);u=u/u[-1]
    x=-80.61-15.54*u
    cap=base[None,:,:2]+np.linspace(0.,1.,12)[:,None,None]*(np.stack((x,np.full_like(x,338.94)),axis=1)-base[:,:2])
    # The east edge is almost straight until the end of the white tubes.
    cap[:,0,0]=np.interp(cap[:,0,1],[incoming[0,1],329.1,335.,338.94],[incoming[0,0],-79.78,-79.82,-80.61])
    cap=xyz(cap,crest_plane(cap))
    cap[0]=base
    m.grid('city',cap,mapping(cap))

    # Reconnect the through road north of the event closure to the standard
    # embankment street. Keep its top edges shared with the main surface.
    p=[cap[-1]]
    for cx,cy,z,dx,dy in [(-87.46,343.45,16.793,-10.91,1.53),
                          (-85.91,349.64,16.79,-7.42,2.16),
                          (-81.87,367.46,16.82,-6.43,1.98),
                          (-77.09,382.25,16.91,-5.63,2.31),
                          (-73.95,389.59,16.93,-5.062,2.147)]:
        target=np.array([cx,cy,z])+(u[:,None]-.5)*[dx,dy,0.]
        target[:,2]-=np.abs(u-.5)*.056
        src=p[-1]
        rows=int(np.ceil(np.linalg.norm(src-target,axis=1).max()/2.9))
        p.extend(src+v*(target-src) for v in np.linspace(0.,1.,rows+1)[1:])
    lane=pavement('side_upper_levee')
    p=np.stack(p)
    lane.grid('city',p,mapping(p))
    lane.edgepos=p.transpose(1,0,2)
    meshes.append(lane)

    # Carry the existing two gravel bands up to the shared cross section.
    edge=Mesh('crest_verges','Visible Mesh','ss14_edge')
    meshes.append(edge)
    def skirt(a,q,sign,seam=None):
        v=xyz(q,a[:,None,2]-[0.,.008,.065])
        v[:,0]=a
        if seam is not None:v[0]=seam
        edge.grid('grit',v,mapping(v,2.8),reverse=sign>0)
        return v
    nose=None
    for side,index in [(1,0),(-1,-1)]:
        c=strip[:,index]
        q,n=fork.verge(t,side)
        xy=q[:,None,:]+side*n[:,None,:]*np.array([0.,.62*.38,.62])[None,:,None]
        if side==1:
            tip=xy[:,:1]+[[.082,-.214],[.198,-.534]]
            xy[:,1:]+=smooth((t-.66)/.34)[:,None,None]*(tip-xy[:,1:])
        # At t=0 these three points must be identical to the ramp gravel.
        d=ramp.edge(bank_out,side)+side*np.array([0.,.62*.38,.62])
        seam=ramp.P(bank_out,d)
        seam[:,2]-=[0.,.008,.065]
        v=skirt(c,xy,side,seam)
        if side==1:nose=v[-1].copy()
    end=incoming[-1]+[[0.,0.,0.],[-.082,-.214,-.008],[-.198,-.534,-.065]]
    v=np.stack((nose,end),axis=1)
    edge.grid('grit',v,mapping(v,2.8))
    # Close the two exposed outer boundaries of the open junction.
    for index,side in ((0,1),(-1,-1)):
        a=cap[:,index]
        v=np.gradient(a[:,:2],axis=0)
        n=unit(-left(v))*side
        q=a[:,None,:2]+n[:,None,:]*np.array([0.,.62*.38,.62])[None,:,None]
        seam=None
        if side==1:
            seam=ramp.P(bank_in,ramp.edge(bank_in,-1)-np.array([0.,.62*.38,.62]))
            seam[:,2]-=[0.,.008,.065]
        skirt(a,q,side,seam)

def paint(m,work):
    from paving import mapping
    from marking import stop
    def line(points,w=.128,tag='old_paint',h=.0067):
        # Offset one continuous pair of strip edges, including on bends.
        points=np.asarray(points,dtype=float)
        sections=[points[0]]
        for a,b in zip(points[:-1],points[1:]):
            count=max(1,int(np.ceil(np.linalg.norm(b-a)/.43)))
            sections.extend(a+(b-a)*t for t in np.linspace(0.,1.,count+1)[1:])
        p=np.array(sections)
        n=left(unit(np.diff(p,axis=0)))
        miter=(n[:-1]+n[1:])/(1.+np.sum(n[:-1]*n[1:],axis=1))[:,None]
        n=np.vstack((n[0],miter,n[-1]))
        q=p[:,None,:]+n[:,None,:]*np.array([-.5,.5])[None,:,None]*w
        v=xyz(q,work.surface(q,16.78)+h)
        m.grid(tag,v,mapping(v))
    # Paint follows the same verges as the white three-pipe fence.
    for side in [-1,1]:
        p,_=fork.verge(np.linspace(0.,1.,19),side,-.337)
        line(p,tag='paint')
    # Through-lane centre dashes. The solid white stub curls only on
    # the public road beyond the turn, where the ramp joins it.
    line(fork.branch(np.linspace(.16,.51,8),0.),.139)
    line([[-88.74,324.47],[-87.03,329.45],[-86.35,331.61],
          [-86.12,332.94],[-86.28,334.21],[-86.90,335.55],
          [-87.87,336.93],[-89.43,338.24]])
    # Tapered broken line between the slope and the bridge carriageway.
    a=np.array([-85.34,323.58])
    t=unit(np.array([.518,1.]))
    for j in range(6):
        p=a+t*j*1.61
        line([p,p+.946*t],.246)
    # Western traffic island. The hatched apron is on the city side of
    # the junction, behind the temporary wall and the end of the rail.
    b=fork.verge(1.,-1,-.337)[0]
    c=fork.west_tip-[.31,0.]
    near=np.array([c,b])
    far=np.array([[-91.45,334.87],[-88.43,334.13]])
    line([c,far[0],[-91.07,335.36],[-90.39,335.62],[-89.46,335.53],
          [-88.81,335.09],far[1],b])
    line([c+[-.83,-1.92],c])
    for y0 in (317.35,324.42):
        y=np.linspace(y0,y0+3.26,15)
        line(np.c_[fork._west_axis(y),y],.144)
    for t0 in [.04,.23,.42,.61,.80]:
        l=near[0]+(far[0]-near[0])*t0
        r=near[1]+(far[1]-near[1])*(t0+.184)
        v=unit(r-l)
        line([l+.162*v,r-.167*v],.286)
    # The east verge curls toward the north side road. Leave the actual
    # access opening unpainted, as on the street photograph.
    line([[-80.27,333.56],[-80.36,335.29],[-80.86,338.94]])
    # Oncoming STOP lettering, read from the bridge towards the north.
    # Project individual strokes onto the flat asphalt, with no contact mesh.
    f=unit(np.array([.336,1.]))
    right=-left(f)
    for i,glyph in enumerate(stop):
        center=np.array([-87.65,331.74])-f*(1.86*i)
        for j,path in enumerate(glyph):
            path=np.array(path)
            xy=center+(path[:,0:1]-.5)*right*.925+(path[:,1:2]-.5)*f*1.378
            line(xy,.118,'old_paint',.0076+.00014*j)

