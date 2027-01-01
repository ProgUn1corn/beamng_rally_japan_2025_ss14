"""Road paint and rubber deposits, with no collision layers."""
from surfaces import *
from fabric import *
from ohashi import spacing,slab
from paving import mapping
def paint(m,mat,l,a,b,d,w=.138,h=.007):
    if b-a<1e-5:return
    ss=l.stations if hasattr(l,'stations') else np.linspace(a,b,max(2,int((b-a)*2+2)))
    s=np.unique(np.r_[a,ss[(ss>a+1e-6)&(ss<b-1e-6)],b])
    off=np.asarray(d(s) if callable(d) else d)
    w=np.asarray(w(s) if callable(w) else w)
    t=off[...,None]+w[...,None]*np.array([-.5,.5])
    v=l.P(s[:,None],t)+h*Z
    m.grid(mat,v,mapping(v))
def dash(m,mat,l,a,b,d,period=10,bar=4,w=.137):
    for k in np.arange(a,b,period):
        paint(m,mat,l,k,min(k+bar,b),d,w)
def cross(m,mat,l,s0,lo,hi,w=.38,h=.009,slant=0.):
    st=np.linspace(lo,hi,max(2,int((hi-lo)*2+2)))[None,:]
    x=s0+slant*(st-(lo+hi)*.5)+np.array([[-.5],[.5]])*w
    y=np.broadcast_to(st,x.shape)
    p=l.P(x,y)+Z*h
    m.grid(mat,p,mapping(p))
def stroke(m,mat,l,points,width=.135,h=.01):
    p=np.array(points)
    t=unit(np.diff(p,axis=0))
    t=unit(np.vstack((t[0],t))+np.vstack((t,t[-1])))
    n=left(t)
    path=p[:,None,:]+n[:,None,:]*np.array([-.5,.5])[None,:,None]*width
    pts=l.P(path[...,0],path[...,1])+h*Z
    m.grid(mat,pts,mapping(pts,2.))
def diamond(m,l,s,d):
    poly=np.array([[2.39,0],[0, .747],[-2.39,0],[0,-.747],[2.39,0]])
    path=np.array([s,d])+poly[:,None,:]*np.array([1.,.78])[None,:,None]
    pts=l.P(path[...,0],path[...,1])+.009*Z
    m.grid('paint',pts,mapping(pts))
def glyph(m,mat,l,s,d,paths,w=.13,sx=1.,sy=2.1,face=1.):
    for j,p in enumerate(paths):
        n=np.asarray(p)
        stroke(m,mat,l,np.stack((s+face*sy*(n[:,1]-.5),d-face*sx*(n[:,0]-.5)),axis=1),w,.009+.00025*j)
stop=[
    [[(.50,1.),(.50,.04)],[(.50,.66),(.91,.66)],[(.19,.60),(.19,.04)],[(.01,.04),(.99,.04)]],
    [[(.08,.81),(.52,.81),(.88,.844)],[(.12,.589),(.85,.625)],[(.55,1),(.58,.207),(.54,.09),(.41,.047),(.191,.079),(.11,.17),(.165,.26),(.35,.30),(.56,.275),(.8,.167),(.93,.086)]],
    [[(.292,1),(.28,.52),(.29,.015)],[(.04,.712),(.34,.77),(.15,.48),(.025,.28)],[(.16,.456),(.564,.816),(.77,.85),(.821,.765),(.744,.284),(.75,.134),(.849,.115),(.975,.223)]]]
fifty=[[[.93,.98],[.068,.98],[.068,.56],[.75,.56],[.925,.48],[.925,.156],[.793,.04],[.19,.04],[.061,.155]]]
zero=[[[.066,.16],[.066,.88],[.22,.99],[.78,.99],[.93,.89],[.93,.15],[.775,.04],[.222,.04],[.066,.16]]]
arrow=[[(.5,.0),(.50,1.)],[(.11,.64),(.5,1),(.89,.64)]]
def tomare(m,l,s,d,face):
    for j,g in enumerate(stop):
        glyph(m,'paint',l,s-j*2.05*face,d,g,.131,1.025,1.47,face)
def street(ms,work=None):
    m=Mesh('shirahama_lanes','None','ss14_paint');ms.append(m)
    for sign in (1,-1):
        edge=lambda s:main.edge(s,sign)-sign*.386
        for a,b in ([(0,90.8),(99.75,232),(256.5,636.5),(639.,701.1),(713.35,790.21),(807.14,826.4)] if sign>0 else [(0.,231.67),(257.7,434.6),(468.,789.2),(806.36,826.4)]):
            paint(m,'paint',main,a,b,edge,.123)
    # Thin transverse control mark under the nose of the staged car.
    cross(m,'paint',main,start,-.23,main.edge(start,1)-.386-.123/2,.081)
    dash(m,'old_paint',main,4.7,88.8,0.,9.8,4.52,.125)
    paint(m,'paint',main,89.,152.,0.,.138)
    dash(m,'old_paint',main,152.,222.,0.,10.,4.5,.124)
    paint(m,'paint',main,222.,232.,0.,.131)
    dash(m,'paint',main,232.,247.,0.,2.65,1.32,.16)
    cross(m,'paint',main,247.,-3.34,.18,.368)
    paint(m,'yellow',main,253.45,702.56,0.,.154)
    paint(m,'yellow',main,706.62,788.9,0.,.154)
    # Painted taper at the crest where the lower road separates from the bank.
    k=lambda s:np.interp(s,[423.,429.,446.,454.,465.],[-1.92,-1.84,-1.89,-1.98,-2.84])
    paint(m,'paint',main,423.,466.9,k,.117)
    # The white triangular hatch extends past the left branch onto its
    # adjoining pavement. Project each sample to the precise fork triangle.
    def laid(st,off):
        p=main.P(st,off)
        if work is not None:p[...,2]=work.surface(p)
        p[...,2]+=.0081
        m.grid('paint',p,mapping(p))
    def span(s):return np.interp(s,[423.,432.,441.,451.,457.,466.],[.02,1.16,2.43,3.87,4.55,5.63])
    for s in np.r_[np.arange(424.,450.,2.13),np.arange(454.4,465.3,2.13)]:
        t=np.linspace(0.,1.,12)[None,:]
        slope=.86 if s<451 else -.83
        u=s+span(s)*slope*(1. if slope<0 else 1.13)*t+np.array([[-.274],[.274]])
        d=k(u)-span(u)*t
        laid(u,d)
    s=np.linspace(423.,466.,50)[:,None]
    d=k(s)-span(s)
    laid(s,d+np.array([-.063,.063])[None,:])
    glyph(m,'old_paint',main,451.1,1.615,arrow,.173,1.02,3.78,1.)
    glyph(m,'old_paint',main,470.4,1.616,arrow,.17,.95,3.71,1.)
    # The GSI strip resolves 12 marks, 2 m apart. The left side of
    # each arrow is noticeably more weathered in both roof recordings.
    for s0 in np.arange(513.,536.,2.):
        for side,material,frac in [(-1,'paint',.63),(1,'old_paint',.48)]:
            d=1.57+side*np.array([0,.204,.42,.591])*frac/.63
            s=s0+.14-np.abs(d-1.57)*.617
            xy=main.P(s[None,:]+np.array([[-.333],[.333]]),d[None,:])
            m.grid(material,xy+.007*Z,mapping(xy),reverse=side<0)
    for s,d in [(659.96,1.68),(674.55,1.68),(735.,-1.75),(754.5,-1.75)]:diamond(m,main,s,d)
    # Vermilion-backed crossing with a setback line. The opposite lane also
    # carries a pair of diamond crossing warnings.
    for s0 in [-2.57,-.85,.85,2.57]:
        paint(m,'vermilion',main,702.55,706.61,s0,1.72,.0059)
    for d in np.arange(-3.,3.1,.857):
        paint(m,'paint',main,702.67,706.48,d,.449,.012)
    cross(m,'old_paint',main,701.33,.12,3.35,.31)
    cross(m,'old_paint',main,708.42,-3.32,-.10,.31)
    # Crossing across the diagonal access road and the stop marking facing
    # oncoming public traffic. This is followed by the closed riverside gate.
    # This zebra lies on the diagonal mouth of the T, so parallel stripes
    # must be projected down instead of fanning out around the hairpin.
    along=unit([.59,-.81]);across=left(along)
    for d in np.linspace(-2.46,2.23,7):
        u=np.linspace(-1.442,1.442,9)[:,None,None]
        xy=np.array([-124.31,-3.22])+u*along+np.array([d-.193,d+.193])[None,:,None]*across
        zz=work.surface(xy,16.54) if work is not None else 16.54
        v=xyz(xy,zz+.010)
        m.grid('paint',v,mapping(v))
    cross(m,'paint',main,807.47,-2.86,2.94,.36)
    tomare(m,main,811.32,-1.25,-1)
    dash(m,'old_paint',main,819.,839.91,0.,4.72,2.35,.135)
    for side in (-1,1):paint(m,'old_paint',main,826.4,840.2,lambda s:main.edge(s,side)-side*.386,.105)
    # Weathered seam in the concrete access pavement, with a joint every
    # few metres along the slope. No physical corrugations.
    for s in np.arange(853.,938.,6.45):
        cross(m,'seam',main,s,main.edge(s,-1)+.01,main.edge(s,1)-.01,.019,.0048)
    for d in (-1,1):paint(m,'seam',main,854.54,933.42,lambda s:main.edge(s,d)*.858,.019,.006)
    m=Mesh('bank_lanes','None','ss14_paint');ms.append(m)
    for side in (-1,1):
        begin=bank_out
        paint(m,'paint',ramp,begin,201.25,lambda s:ramp.edge(s,side)-side*.337,.128)
    dash(m,'old_paint',ramp,123.,179.,0,10.,4.8,.139)
    paint(m,'paint',ramp,182.,202.,-.22,.144)
    import crest
    crest.paint(m,work)
    cross(m,'paint',ramp,201.39,-.21,3.426,.398)
    for d in np.linspace(-3.26,3.26,9):
        paint(m,'old_paint',ramp,203.41,206.45,d,.387,.009)
    glyph(m,'old_paint',ramp,196.,1.66,arrow,.154,1.07,3.77,1.)
    glyph(m,'old_paint',ramp,196.,-1.85,arrow,.144,.97,3.65,-1.)
    # Two joint strips, barely visible at the foot of the bank.
    for s in [29.51,29.68]:cross(m,'seam',ramp,s,-2.538,2.53,.023,.0055)
    m=Mesh('ohashi_lanes','None','ss14_paint');ms.append(m)
    for side in (-1,1):
        paint(m,'paint',bridge,0.,bridge.L,3.53*side,.149)
        paint(m,'paint',bridge,0.,bridge.L,.37*side,.123)
        paint(m,'yellow',bridge,0.,bridge.L,.202*side,.152)
        paint(m,'old_paint',bridge,0.,bridge.L,.049*side,.057)
    for u in [9.,149.,289.,367.5]:
        cross(m,'seam',bridge,u+96,-4.21,4.21,.17,.0055)
        for shift in [-.096,.096]:cross(m,'alloy',bridge,u+96+shift,-4.21,4.21,.024,.0062)
    for side,u in [(1,178.),(-1,142.3)]:
        glyph(m,'yellow',bridge,u+96,2.412*side,fifty,.165,.643,3.875,side)
        glyph(m,'yellow',bridge,u+96,1.585*side,zero,.165,.643,3.875,side)
    for side in [-1,1]:
        paint(m,'paint',ramp,218.,ramp.L,lambda s:ramp.shift(s)+3.53*side,.145)
        paint(m,'yellow',ramp,221.4,ramp.L,lambda s:ramp.shift(s)+.202*side,.152)


def painted_pads(ms,road_meshes,work=None):
    obj=Mesh('ohashi_parking','None','ss14_paint')
    ms.append(obj)
    def xy(pt):
        p=br(pt[...,0],pt[...,1])
        z=base_z(p)
        if work is not None:z=work.surface(xyz(p,z))
        return xyz(p,z+.0064)
    def segment(a,b,w=.093,mat='old_paint'):
        n=left(unit(np.array(b)-a))*w*.5
        along=np.linspace(a,b,1+int(np.ceil(np.linalg.norm(np.subtract(a,b))/.68)))
        p=xy(along[:,None,:]+np.stack([-n,n])[None,:,:])
        obj.grid(mat,p,mapping(p))
    # Two short banks on the dark parking strip. The common passage to
    # the ramp is bare concrete in the lawn photographs and the roof views.
    for v0,v1 in [(21.35,26.32),(30.6,35.65)]:
        segment([-72.39,v0],[-48.,v0],.11)
        for u in np.arange(-72.39,-47.9,2.625):
            segment([u,v0+.055],[u,v1])
    for u in np.arange(-48,1,2.64):
        segment([u,30.417],[u,35.53],.094)
        segment([u,18.827],[u,23.95],.094)
    for y0 in [18.78,30.37]:segment([-48.,y0],[-1.,y0])
    for k in range(6):
        v=24.8+k*.85;segment([-8,v],[-4.5,v],.37)
    # Discrete parking slab joints away from the timed line.
    for u in [-93.3,-79.88,-60.48,-52.5]:segment([u,-16.96],[u,35.92],.022,'seam')
    # Keep the road markings continuous into closed side streets.
    m=Mesh('side_road_paint','None','ss14_paint')
    ms.append(m)
    for obj in road_meshes:
        if not hasattr(obj,'edgepos'):continue
        v=obj.edgepos
        south=obj.name.endswith('south_levee')
        # The centre and edges of the fan are at different elevations.
        # Follow the width of successive sections, then project to the
        # exact paving triangles. Both hairpin arms share the same paint.
        def road_line(mat,centre,width,begin=0):
            row=[]
            for section in v.transpose(1,0,2)[begin:]:
                s=dist(section)
                d=centre(s[-1])+np.array([-.5,.5])*width
                row.append(np.stack([np.interp(d,s,c) for c in section.T],axis=-1))
            if len(row)<2:return
            parts=[row[0]]
            for a,b in zip(row,row[1:]):
                count=max(1,int(np.ceil(np.linalg.norm(b-a,axis=1).max()/1.35)))
                parts.extend(a+(b-a)*u for u in np.linspace(0.,1.,count+1)[1:])
            p=np.array(parts)
            if work is not None:p[:,:,2]=work.surface(p)
            p[:,:,2]+=.0069
            m.grid(mat,p,mapping(p),reverse=np.cross(p[1,0]-p[0,0],p[0,1]-p[0,0])[2]<0)
        inset=.497 if south else .2575
        for k in (0,1):
            road_line('paint' if south else 'old_paint',lambda w:inset if k==0 else w-inset,.136)
        if obj.name.endswith(('access','split')):continue
        yellow=south or obj.name.endswith('shirahama_jct')
        road_line('yellow' if yellow else 'old_paint',lambda w:w*.5,.154 if yellow else .146,1 if south else 2)

def rubber(ms,work):
    # Tyre deposits are graphics only. Vary their arc length and feather the
    # ends. The mesh stays smooth under them even through the barrel turn.
    rng=np.random.default_rng(1405)
    def laid(m,centers,normal,w,h,zfun,mat='track_rubber'):
        n=len(centers)
        k=np.linspace(0,1,n)
        fade=.06+.94*smooth(k/.14)*smooth((1-k)/.18)
        p=centers[:,None,:]+normal[:,None,:]*np.array([-.5,.5])[None,:,None]*(w*fade[:,None,None])
        z=zfun(p)
        if work is not None:z=work.surface(xyz(p,z))
        pts=xyz(p,z+h)
        uv=np.stack([np.broadcast_to(np.array([0.,1.]),(n,2)),np.broadcast_to(dist(centers)[:,None]/4,(n,2))],axis=-1)
        m.grid(mat,pts,uv)
    m=Mesh('rubber_quay','None','ss14_paint');ms.append(m)
    for i in range(8):
        theta=rng.uniform(.38,5.1)
        a=np.linspace(theta,theta+rng.uniform(2.39,6.91),64)
        n=unit(np.cos(a)[:,None]*bd+np.sin(a)[:,None]*bn)
        d=rng.uniform(3.73,5.85)
        for j in [-.76,.76]:
            r=d+j+np.sin(a*2+i*.7)*.39+.09*np.sin(a+i*2.33)
            p=br(*hub)+r[:,None]*n
            laid(m,p,-n,.21 if i>1 else .305,.0045+.00021*i,base_z)
    for l,s,e in [(turn,18.,68.),(entry,4.,entry.L),(exit,0.,42.)]:
        for i in range(3 if l is turn else 2):
            f=base_z if l is turn else oval_z
            k=spacing(s+rng.uniform(0,3),e-rng.uniform(0,2.),.8)
            y=rng.uniform(-.73,.61)*np.sin(np.linspace(0,np.pi,len(k)))+np.sin(.17*k)*.45
            for d in [-.79,.79]:laid(m,l(k,y+d),l.N(k),.214,.005+.00022*i,f)
    # Shorter marks along the braked approaches. Keep clear of the shoulders.
    m=Mesh('rubber_hairpins','None','ss14_paint');ms.append(m)
    for l,s,e,d0,d1 in [(main,224.,254.,-.63,.81),(main,768.,809.,1.42,-.62),(main,929.,953.,-.73,.62),(main,985.,1009.,-.8,.61),(summit,1.,summit.L-1.,-.41,.39),(ramp,195.,218.,-.89,.47)]:
        for i in range(3):
            k=spacing(s+rng.uniform(0,3),e-rng.uniform(0,3.5),.22 if l is summit else .63)
            base=d0+(d1-d0)*np.sin(np.linspace(.18,2.63,len(k)))**2+rng.uniform(-.4,.36)
            if l is summit:
                # Push the slipping rear tyres outward at the pivot. Keep the
                # inside band clear of the centre of rotation.
                base-=(base+.52+.16*i)*np.exp(-((k-10.34)/2.48)**2)
            for v in (-.77,.77):
                q=(base+v)[:,None]+np.array([-.102,.102])[None,:]
                g=l.P(k[:,None],q)
                if l is summit:g[:,:,2]=work.surface(g)
                g+=Z*(.0064+.00067*i)
                u=np.broadcast_to(np.array([0.,1.]),(len(k),2))
                uv=np.stack([u,np.broadcast_to((k*.23)[:,None],u.shape)],axis=-1)
                m.grid('track_rubber',g,uv)
def make(ms,props,work):
    roads=ms[:]
    street(ms,work)
    painted_pads(ms,roads,work)
    rubber(ms,work)
if __name__=='__main__':
    import paving
    ms=paving.make()
    make(ms,[],None)
    for m in ms:
        if m.group!='ss14_paint':continue
        p,n,uv,f=m.collect()
        faces=np.vstack(list(f.values()))
        q=p[faces]
        bad=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2]<0
        print(m.name,len(m),sum(bad))
        if bad.any():print(q[bad][0].round(2))

