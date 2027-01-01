"""Reline the PLATEAU shells. No aerial RGB or screen-space shadows are
baked into roof or wall materials. The surveyed profiles stay in world metres.
"""
from site_data import *
from fabric import *
from lxml import etree as et
def orig(key0):
 f=next(o for o in fields if o['name']=='rj25_toyota_'+key0)
 mesh=et.fromstring(z.read(f['shapeName'].lstrip('/'))).find('.//{*}geometry/{*}mesh')
 tr=mesh.find('{*}triangles')
 pos=np.fromstring(mesh.find('{*}source/{*}float_array').text,sep=' ').reshape(-1,3)
 tris=np.fromstring(tr.findtext('{*}p'),sep=' ',dtype=int).reshape(int(tr.get("count")),3,-1)
 return pos[tris[:,:,0]],np.array(f['position'])

from math import pi
import annex
from surfaces import left
from paving import mapping
from collections import Counter

# For a radial sample return the furthest wall or the first inner stand.
# Solve for ray length in each triangle's own frame, including inclined rims.
class Envelope:
    def __init__(self,p,axis,off):
        self.off=off
        self.X=xyz(unit(axis),0.);self.Y=np.cross(Z,self.X)
        self.R=np.stack((self.X,self.Y,Z))
        self.p=p@self.R.T
        a,b0,c=self.p.transpose(1,0,2)
        self.a=a;self.u=b0-a;self.v=c-a
        self.n=unit(np.cross(self.u,self.v))
    def radius(self,theta,h,outer=True):
        v=np.asarray(theta)
        out=[]
        for t in np.array_split(v.reshape(-1),int(v.size/120)+1):
            e=np.c_[np.cos(t),np.sin(t)]
            f=np.c_[-np.sin(t),np.cos(t)]
            du=f@self.u[:,:2].T;dv=f@self.v[:,:2].T
            a=-f@self.a[:,:2].T
            b1=h-self.a[:,2]
            det=du*self.v[:,2]-dv*self.u[:,2]
            with np.errstate(divide='ignore',invalid='ignore'):
                s=(a*self.v[:,2]-dv*b1)/det
                k=(du*b1-a*self.u[:,2])/det
                r=(e@self.a[:,:2].T)+s*(e@self.u[:,:2].T)+k*(e@self.v[:,:2].T)
                valid=(s>=-1.e-5)&(k>=-1.e-5)&(s+k<1.00001)&(r>.01)
            z=np.where(valid,r,-1. if outer else 1.e4)
            out.append(z.max(axis=1) if outer else z.min(axis=1))
        return np.concatenate(out).reshape(v.shape)
    def local(self,u,v,h):
        return np.stack(np.broadcast_arrays(u,v,h),axis=-1)@self.R+self.off
    def point(self,t,h,push=0.,outer=True):
        s=self.radius(t,h,outer)+push
        return self.local(np.cos(t)*s,np.sin(t)*s,h)
def layout(kind):
    if kind=='annex':
        tri=annex.orient_faces(annex.read())[:,:,:3]
        base=.5*(tri.min(axis=(0,1))+tri.max(axis=(0,1)))
        base[2]=tri[:,:,2].min()
        return tri-base,base,unit([1.,-.107])
    tri,base=orig(kind)
    return tri,base,unit([1.,-.1153] if kind=='sky_hall' else [1.,.2578])
def report():
    for kind in ['stadium','sky_hall','annex']:
        p,o,x=layout(kind)
        e=Envelope(p,x,o)
        print(kind,'origin',o,'range',e.p.min(axis=(0,1)).round(2),e.p.max(axis=(0,1)).round(2))
        ts=np.radians(np.arange(0.,360.,20.))
        for h in ([11.,20.,28.,34.,40.,45.,52.,57.] if kind=='stadium' else [3.,6.,9.,11.,15.]):
            print(h,*e.radius(ts,h).round().astype(int))
        if kind=='stadium':
            for h in [14.,22.,31.,43.]:print('inner',h,*e.radius(ts,h,False).round().astype(int))
if __name__=='__main__':report()

def shell(p,off,x,kind,ms):
    """Keep the imported closed hull. Pair coplanar neighbors before
    converting to a shared midpoint quad cage to retain all roof breaks."""
    name={'annex':'sky_hall_east','sky_hall':'toyota_sky_hall_venue','stadium':'toyota_stadium_venue'}[kind]
    mesh=Mesh(name,'Visible Mesh','ss14_venues')
    ms.append(mesh)
    env=Envelope(p,x,off)
    blocks=defaultdict(list)
    for f in annex.merge(p):
        g=f[:,:3]
        vec=unit(np.cross(g[1]-g[0],g[2]-g[0]))
        c=g.mean(axis=0)
        uvw=c@env.R.T
        h=vec[2]
        if h<-.6:
            mat='concrete_dim'
        elif h>.32:
            if kind=='stadium':
                if abs(uvw[0])<45. and uvw[1]<-71 and uvw[2]<33.:
                    mat='seat_wine'
                elif uvw[2]<37.:mat='parapet'
                elif abs(uvw[0])<44. and uvw[1]>46.:mat='stadium_sliding'
                else:mat='stadium_membrane'
            elif kind=='annex':mat='stadium_sliding' if c[2]>14. else 'gym_wall'
            else:mat='hall_metal' if c[2]>12. else 'metal_roof'
        elif kind=='stadium':
            facing=c[:2]@vec[:2]
            if facing< -24. and uvw[2]<56.:mat='seat_wine'
            elif uvw[2]<8.:mat='concrete_dim'
            elif abs(uvw[1])>107. and uvw[1]>0.:mat='stadium_silver'
            else:mat='stadium_shadow'
        elif kind=='sky_hall':
            if c[2]>13.:mat='hall_metal'
            elif uvw[0]<-29. and uvw[1]<-38.:mat='atrium_glass'
            elif uvw[1]<-58. or uvw[1]>60.:mat='curtain_slate'
            else:mat='hall_cladding'
        elif c[2]>6.3:mat='gym_wall'
        else:mat='window_glass'
        # New UV frames use the surveyed long and short axes, independent
        # of the photography. Avoid a different texture scale on each face.
        v=(g+np.roll(g,-1,axis=0))*.5
        q=np.stack([g,v,np.broadcast_to(c,g.shape),np.roll(v,1,axis=0)],axis=1)
        uv=(q@env.R.T)[:,:,:2].copy()
        if abs(h)<.32:
            uv[:,:,0]=q@unit(np.cross(Z,vec))
            uv[:,:,1]=q[:,:,2]
        elif kind=='stadium' and mat=='stadium_membrane':uv=uv[:,:,::-1]
        uv/=np.array([5.8,5.8]) if kind=='sky_hall' else np.array([7.62,7.6])
        blocks[mat].append((q+off,uv))
    for mat,pieces in blocks.items():
        q=np.vstack([u for u,v in pieces]);uv=np.vstack([v for u,v in pieces])
        mesh.add(mat,q,np.arange(len(q)*4).reshape(-1,4),uv,smooth=False)
    return env

def trim_ring(m,env,base,lift,thick,depth,material,push=.12,num=360,inner=False):
    t=np.linspace(0,2*pi,num+1)
    p=env.point(t,base,-push if inner else push,not inner)
    p[:,2]+=lift
    keep=(np.linalg.norm(np.diff(p,axis=0),axis=1)<(16.0 if inner else 9.3))&(np.linalg.norm(p[1:,:2]-env.off[:2],axis=1)>7)&(np.linalg.norm(p[1:,:2]-env.off[:2],axis=1)<142.)
    m.beam(material,p[:-1][keep],p[1:][keep],depth,thick)

def stadium(env,ms):
    m=Mesh('stadium_structure','None','ss14_venues')
    fins=Mesh('stadium_louvres','None','ss14_venues')
    field=Mesh('stadium_infield','None','ss14_venues')
    ms.extend([m,fins,field])
    # Silver concrete buttresses, flared at the base. Recessive curtain
    # wall behind them, articulated at the concourse and upper galleries.
    t=np.arange(48)*2*pi/48
    x=env.X;y=env.Y
    r=env.radius(t,17.)
    h=np.full(len(t),18.65)
    for z0 in np.arange(20.,57.,.75):
        test=env.radius(t,z0)
        h=np.where(abs(test-r)<2.3,z0,h)
    out=np.cos(t)[:,None]*x+np.sin(t)[:,None]*y
    side=np.cross(Z,out)
    q=env.off+out*r[:,None]
    foot=q+out*2.62+Z*8.88
    top=q+out*.79+Z*(h-.85)[:,None]
    for f,g,n,v in zip(foot,top,out,side):
        sections=[]
        for a,b,w,d in [(0.,.035,1.06,2.73),(.145,.0,.98,2.41),(.78,.0,.68,1.35),(1.,.0,.79,1.62)]:
            o=f*(1.-a)+g*a+n*b
            sections.extend([o+n*d-v*w,o+n*d+v*w,o-n*d+v*w,o-n*d-v*w])
        faces=[]
        for j in range(3):
            for l in range(4):faces.append([4*j+l,4*j+(l+1)%4,4*j+(l+1)%4+4,4*j+l+4])
        faces.append([12,13,14,15])
        m.add('stadium_silver',sections,faces,smooth=False)
    # Secondary paired steel V braces, grouped by structural bay.
    for i in range(len(t)):
        j=(i+1)%len(t)
        if i%3==2 or abs(h[i]-h[j])>7.5 or abs(r[i]-r[j])>4.8:continue
        a=foot[i]+.8*out[i];b1=foot[j]+.8*out[j]
        c=top[i]+.61*out[i];d=top[j]+.61*out[j]
        for k in range(2):
            p0=a+(c-a)*(.26+.33*k);p1=b1+(d-b1)*(.26+.33*k)
            s=a+(c-a)*(.57+.33*k);e=b1+(d-b1)*(.57+.33*k)
            m.beam('aluminium',p0,e,.379,.38)
            m.beam('aluminium',p1,s,.399,.35)
    for height,thick,d,mat,push in [(11.59,1.06,2.38,'concrete',.68),(15.55,.48,.88,'stadium_silver',.28),
            (19.3,.97,1.67,'concrete',.53),(20.64,.26,1.14,'aluminium',.33),
            (24.84,.48,.85,'stadium_silver',.29),(29.41,.81,1.67,'stadium_silver',.41),
            (34.,.25,1.,'alloy',.18),(38.12,.79,1.73,'stadium_silver',.58),
            (41.36,.34,1.46,'aluminium',.43),(47.,.48,1.21,'stadium_silver',.42)]:
        trim_ring(m,env,height,0.,thick,d,mat,push,240)
    # Reveal mullions between adjacent concrete portal frames.
    t=np.linspace(0,2*pi,241)[:-1]
    for lo,hi in [(10.28,18.9),(19.47,28.84),(29.81,37.97),(38.57,44.)]:
        a=env.point(t,lo,.28);b1=env.point(t,hi,.29)
        keep=(np.linalg.norm((b1-a)[:,:2],axis=1)<1.9)&(np.linalg.norm(a[:,:2]-env.off[:2],axis=1)>65.)
        fins.beam('aluminium',a[keep],b1[keep],.125,.3)
    # Seating aisles and the darker horizontal walkways inside the bowl.
    for k,z0 in enumerate([14.6,18.23,21.68,25.16,28.8,32.31,36.,39.5,42.99,46.72,50.24,54.17]):
        trim_ring(fins,env,z0,0.,.21 if k%4 else .84,1.39 if k%4 else 2.03,'aluminium' if k%4==0 else 'seat_dark',.41,168,True)
    for sign in [-1.,1.]:
        vv=np.linspace(-70.,46.5,19)
        # Offset all inner ribs from the edge of the pressed-metal skin.
        q=env.local(sign*42.92,vv,11.2)
        high=env.local(sign*42.92,vv,56.-.0027*vv**2)
        fins.beam('alloy',q,high,.34,.61)
    # Preserve an open roof above a full turf field. No parking or players
    # are introduced inside the building.
    p=lambda x0,y0,h:env.local(x0,y0-11.,h)
    turf=12.36
    for i in range(16):
        a=-54.+i*6.75
        field.patch('pitch_a' if i%2 else 'pitch_b',p(-36.,a,turf),p(36.,a,turf),p(36.,a+6.75,turf),p(-36.,a+6.75,turf))
    for h in [-52.,0.,52.]:
        field.beam('paint',p(-34.,h,turf+.017),p(34.,h,turf+.017),.136,.017)
    for sign in [-1.,1.]:
        field.beam('paint',p(34.*sign,-52.,turf+.017),p(34.*sign,52.,turf+.017),.136,.017)
        for w,d in [(20.1,16.5),(9.16,5.46)]:
            c=p(np.array([-w,-w,w,w]),np.array([52.,52.-d,52.-d,52.])*sign,turf+.013)
            field.beam('paint',c[:-1],c[1:],.135,.021)
    theta=np.linspace(0.,2.*pi,49)
    c=p(9.15*np.cos(theta),9.15*np.sin(theta),turf+.019)
    field.beam('paint',c[:-1],c[1:],.114,.016)
    # Overhead ribs follow actual roof ordinates, without the photographed
    # cable shadows. Each continuous sheet is trimmed independently.
    roof_ribs(env,fins)


def roof_ribs(env,m,kind='stadium'):
    # Intersect the actual curved roof triangles with each standing seam.
    # They terminate at the opening and parapet instead of spanning empty air.
    x=env.p
    info={'stadium':(1,38.,-108.,113.,7.68),'sky_hall':(0,11.9,-42.,45.,4.65),
          'annex':(1,18.7,-31.,32.,5.43)}[kind]
    dim,base,lo,hi,step=info
    rows=[]
    for h in np.arange(lo+.313,hi,step):
        hit=(x[:,:,dim].min(1)<h)&(x[:,:,dim].max(1)>h)&(env.n[:,2]>.51)&(x[:,:,2].mean(1)>base)
        p=x[hit]
        if len(p)==0:continue
        q=np.roll(p,-1,axis=1)
        side=(p[:,:,dim]<h)!=(q[:,:,dim]<h)
        a=p[side];b=q[side]
        v=a+(b-a)*((h-a[:,dim])/(b[:,dim]-a[:,dim]))[:,None]
        segments=v.reshape(-1,2,3)
        rows.extend(segments[np.linalg.norm(np.diff(segments,axis=1)[:,0],axis=1)>.14])
    if rows:
        v=np.stack(rows)@env.R+env.off+.055*Z
        m.beam('aluminium' if kind!='sky_hall' else 'hall_trim',v[:,0],v[:,1],.19 if kind=='stadium' else .089,.124 if kind=='stadium' else .077)

def storefront(m,center,t,normal,width,base,high,bays,style='atrium_glass',doors=False):
    # The centre lies on the source wall. Each bay is a recessed panel and
    # the metal extrusions project past it under oblique lighting.
    t=unit(t);n=unit(normal)
    assert np.dot(np.cross(t,Z),n)>.998
    x=np.linspace(-width*.5,width*.5,bays+1)
    spacing=width/bays
    post=center+.179*n+t*x[:,None]
    m.beam('aluminium',post+base*Z,post+high*Z,.104,.169)
    for h in np.linspace(base,high,max(3,round((high-base)/2.38)+1)):
        m.beam('hall_trim',post[0]+h*Z,post[-1]+h*Z,.192,.121)
    mid=(post[:-1]+post[1:])*.5
    for i,o in enumerate(mid):
        mat='curtain_sky' if i%8==1 else style
        m.box(mat,o-.071*n+Z*(base+high)*.5,t*(spacing-.056),-.072*n,Z*(high-base-.045))
        if doors and i%4 in (1,2):
            c=o+.205*n
            m.box('window_border',c+(base+1.339)*Z,t*(spacing-.075),-n*.084,Z*2.645)
            for side in [1.,-1.]:
                a=c+t*side*(spacing-.075)*.25+.059*n
                m.box('atrium_glass',a+(base+1.34)*Z,t*(spacing*.5-.132),-n*.075,Z*2.39)
                b=a-side*t*(spacing*.25-.204)+n*.065
                m.beam('porcelain',b+(base+.784)*Z,b+(base+1.38)*Z,.035)
            m.beam('porcelain',c+(base+1.037)*Z-t*(spacing*.5-.09)+.11*n,
                   c+(base+1.037)*Z+t*(spacing*.5-.09)+.11*n,.05,.081)
    m.box('hall_trim',center+n*.205+Z*(high+.081),t*(width+.382),-n*.535,Z*.22)

def dress_hall(e,ms):
    from wayfinding import board
    m=Mesh('sky_hall_entry','None','ss14_venues')
    frame=Mesh('sky_hall_bays','None','ss14_venues')
    ms.extend([m,frame])
    U,V=e.X,e.Y
    # Full-height entrance mullions between the two rounded ends. Use the
    # GML eaves as datums, rather than projecting the roof photograph down.
    storefront(m,e.local(-.76,-65.19,0.),U,-V,55.55,.15,11.873,24,doors=True)
    for h,w in [(3.42,.45),(4.83,.22),(10.83,.163),(12.35,.51)]:
        m.box('aluminium',e.local(-.72,-65.584,h),56.79*U,.43*V,w*Z)
    for h in [4.45,5.07]:
        m.box('gym_wall',e.local(-1.24,-67.02,h),40.23*U,3.83*V,Z*.19)
    m.box('hall_trim',e.local(-1.24,-68.86,4.75),40.55*U,.28*V,Z*.68)
    for x in [-20.35,-13.98,-7.61,5.13,11.5,17.87]:
        a=e.local(x,-68.32,-.57)
        m.tube('aluminium',a,a+5.11*Z,.146,10)
        m.box('concrete_dim',a+.64*Z,.63*U,.61*V,.66*Z)
        m.col.box('concrete',a+2.51*Z,.288*U,.29*V,5.04*Z)
        m.beam('aluminium',a+4.04*Z,a+V*1.54+5.19*Z,.105,.135)
    board(m,'hall',e.local(-1.28,-69.17,5.26),-V,10.29,2.35)
    for x in [-24.85,23.39]:
        board(m,'hall',e.local(x,-65.79,8.54),-V,5.74,1.343)
    # Curved west corner glazing, trimmed to the footprint at each level.
    for h in [1.3,3.51,5.92,8.48,10.61]:
        trim_ring(frame,e,h,0.,.154,.27,'hall_trim',.082,216)
    # Aluminium blades and a perforated lower gallery on the long elevations.
    for sign,a,b1,cx in [(-1.,-24.87,35.64,-43.16),(1.,-19.79,41.48,50.55)]:
        t=sign*V;n=sign*U
        c=e.local(cx,.5*(a+b1),0.)
        high=9.934 if sign<0 else 4.41
        storefront(frame,c+n*.26,t,n,b1-a,.62,high,26,style='curtain_slate',doors=False)
        for x in np.linspace(a,b1,12):
            q=e.local(cx+.21*sign,x,.03)
            frame.box('gym_wall',q+.43*n+high*.5*Z,U*1.006,V*.43,Z*(high+.45))
    # Horizontal fixed louvers on the north and the exterior return stair.
    storefront(frame,e.local(0.,65.32,0.),-U,V,43.66,.29,10.69,22,doors=True)
    for h in np.arange(11.44,15.99,.435):
        frame.box('aluminium',e.local(.0,65.41,h),45.4*U,.428*V,.109*Z)
    t=np.linspace(0.,2*pi,181)[:-1]
    low=e.point(t,.36,.202);top=e.point(t,10.71,.211)
    mask=(np.linalg.norm((top-low)[:,:2],axis=1)<.9)&(np.abs(e.radius(t,.36)-e.radius(t,3.2))<1.1)
    frame.beam('hall_trim',low[mask],top[mask],.131,.174)
    roof_ribs(e,frame,'sky_hall')

def dress_annex(e,ms):
    from wayfinding import board
    m=Mesh('annex_bays','None','ss14_venues')
    ms.append(m)
    X,Y=e.X,e.Y
    # Daylighting strip below the sawtooth roof and actual lower door bays.
    storefront(m,e.local(5.1,-33.44,0.),X,-Y,48.22,.24,4.956,20,doors=True)
    storefront(m,e.local(5.02,-33.54,0.),X,-Y,47.,13.16,18.23,22,style='curtain_sky')
    for x in np.linspace(-18.42,29.,7):
        c=e.local(x,-33.61,11.45)
        m.box('concrete',c,X*.423,Y*.731,Z*20.6)
    m.box('hall_trim',e.local(4.23,-34.11,4.325),49.12*X,2.08*Y,.32*Z)
    board(m,'sub',e.local(3.6,-35.21,4.47),-Y,7.8,1.89)
    for sign,x0 in [(1.,29.72),(-1.,-19.68)]:
        n=sign*X
        for z1,z2 in [(6.2,8.9),(13.66,15.58)]:
            storefront(m,e.local(x0,0.,0.),sign*Y,n,57.6,z1,z2,26,style='curtain_slate')
        for v in np.arange(-29.,31.,8.4):
            m.box('concrete',e.local(x0,v,10.49),.62*X,.454*Y,20.97*Z)
    roof_ribs(e,m,'annex')

def make(ms,props,work):
    from wayfinding import overhead,board
    from skyhall import lot,D,L
    for name,method in [('sky_hall',dress_hall),('stadium',stadium),('annex',dress_annex)]:
        p,off,axis=layout(name)
        e=shell(p,off,axis,name,ms)
        method(e,ms)
    stage=Mesh('sky_regroup_signs','None','ss14_paddock')
    ms.append(stage)
    overhead(stage,'regroup',lot(-11.2,-.94),-D,7.12,1.31,3.63)
    overhead(stage,'checkin',lot(-43.91,15.9),L,7.42,1.53,3.69)
    board(stage,'japan',lot(-43.91,15.9)-L*.089+Z*4.455,-L,7.42,1.53)
    board(stage,'japan',lot(-11.2,-.94)+D*.089+Z*4.285,D,7.12,1.31)
    work.files[ART+'wayfinding.color.dds']=Path('wayfinding.dds').read_bytes()

