"""West abutment. The road south of the barrier is part of the same
levee. Keep the intersection continuous even behind the event closure.
The covered lower road to the west stays on terrain.
"""
from ohashi import *
from scipy.interpolate import PchipInterpolator
def south_nodes():
    # Reuse the positions of the bottom edge of the ruled intersection.
    p=ramp.points[ramp.stations>=202.-1.e-5,0]
    corner=np.abs(inv(p[:,:2])[:,0]+113.95).argmin()
    u=np.linspace(-122.,-96.,len(p)-corner)
    ix=int(np.argmin(abs(u+110.)))
    return u[:ix+1]
def us(y):
    return np.interp(y,[5.24,9.,14.,24.,45.,65.,81.,96.,106.],[-116.,-115.94,-116.1,-116.86,-117.43,-117.32,-117.05,-116.46,-115.97])
def half(y):
    return np.interp(y,[5.24,6.,7.,8.,9.2,11.6,32.,40.,96.,106.],[6.,5.24,4.52,4.14,3.979,3.93,3.82,3.535,3.48,3.13])
def elevation(x,y):
    # Ground mesh Z is relative to the city origin. GSI gives the
    # independent rise and fall along the top of the levee.
    from civil import west_grade
    base=PchipInterpolator([5.24,10.,15.,20.,27.,36.,45.,54.,64.,83.,95.,106.],
        [17.693,17.697,17.632,17.575,17.377,17.043,16.77,16.664,16.688,16.747,16.761,16.735])(np.clip(y,5.24,106.))
    slope=west_grade(x)-17.693
    f=smooth((y-5.24)/10.)
    return base+(1.-f)*slope-.0102*f*abs(x-us(y))
def pos(y,k):
    x=us(y)+half(y)*np.asarray(k)
    return xyz(br(x,-np.asarray(y)),elevation(x,y))
def node_rows():
    return np.unique(np.r_[5.24,6.,7.,8.,9.2,10.38,11.6,13.,14.,15.,17.,18.,22.,26.,np.arange(28.,106.,2.),106.])
def sidewalk(a):
    edge=pos(a,1)
    n=np.cross(Z,xyz(unit(np.gradient(edge[:,:2],axis=0)),0.))
    outer=edge+1.47*n
    # A shared edge joins the curved kerb to the bridge walkway.
    from civil import west_grade
    idx=a<=10.38
    outer[idx]=xyz(br(-109.,-a[idx]),west_grade(-109.)-.011)
    return outer+Z*(.124*smooth((106.-a)/6.))[:,None]
def pavement(ms,mapping):
    a=south_nodes()
    t=(a-a[0])*2./(a[-1]-a[0])-1.
    y=node_rows()
    p=pos(y[:,None],t[None,:])
    from civil import west_grade
    p[0]=xyz(br(a,-5.24),west_grade(a))
    m=Mesh('road_levee_south','Visible Mesh','ss14_surface')
    m.grid('city',p,mapping(p));ms.append(m)
def make(ms,props,work):
    m=Mesh('abutment_crossing','None','ss14_crossings');ms.append(m)
    paint=Mesh('levee_stripes','None','ss14_paint');ms.append(paint)
    a=node_rows()
    # Vertical kerbs have full returns around both corners.
    for side in [-1,1]:
        edge=pos(a,side)
        v=xyz(unit(np.gradient(edge[:,:2],axis=0)),0.)
        n=np.cross(Z,v)
        slab_width=(1.47 if side==1 else .69)
        top=.124*smooth((106.-a)/6.)
        outer=edge+side*slab_width*n
        if side==1:outer=sidewalk(a)-Z*top[:,None]
        for target in (m,m.col):
            g=np.stack((edge,outer),axis=1)+Z*top[:,None,None]
            target.grid('concrete',g,reverse=side<0)
            target.grid('gutter',np.stack([edge-.19*Z,edge+np.maximum(.006,top)[:,None]*Z],axis=1),reverse=side<0)
            target.grid('concrete_dim',np.stack([outer-.548*Z,outer+np.maximum(.006,top)[:,None]*Z],axis=1),reverse=side>0)
        # Guard rail with horizontal members and a low plain collision strip.
        ok=(a>=14.)&(a<=96.)
        p=edge[ok]+side*.302*n[ok]+.115*Z
        for h in [.29,.58,.88]:
            m.sweep('porcelain',p,n[ok],Z,ellipse(.032,.032,6)+[0,h],smooth=True)
        m.beam('porcelain',p[::2],p[::2]+.93*Z,.111)
        m.col.sweep('concrete',p,n[ok],Z,slab(-.048,.048,-.12,.91),caps=True)
    # Match GSI paint without putting visual paint into collision.
    def stripe(y0,y1,u,w,mat='old_paint'):
        y=np.unique(np.r_[y0,a[(a>y0)&(a<y1)],y1])
        d=u(y) if callable(u) else np.full_like(y,u)
        g=pos(y[:,None],(d[:,None]+np.array([-.5,.5])[None,:]*w)/half(y[:,None]))
        g[:,:,2]=work.surface(g)+.009
        paint.grid(mat,g)
    for k in np.linspace(-3.125,3.125,9):
        stripe(8.69,11.74,k,.386)
    for d in [-1.,1.]:
        stripe(13.,102.,lambda y:(half(y)-.401)*d,.119)
    stripe(13.4,23.18,.0,.139)
    stripe(13.22,13.61,-1.712,3.31)
    for y in np.arange(26.,98.,9.):stripe(y,y+4.1,.0,.11)
    # Back of the inside flower bed and triangular infill below the footway.
    # The path edge at the bridge is independent of the lower railing.
    s=ramp.stations
    i=(s>=205.31)&(s<=218.+1.e-5)
    p=ramp.points[i,-1]
    end=inv(p[-1,:2])[0]
    uv=inv(p[:,:2])
    l=np.linspace(0,1,len(uv))
    endwall=np.stack([np.interp(l,[0,.5,1],[-106.56,-106.09,end]),np.interp(l,[0,.5,1],[12.04,10.93,10.40])],axis=1)
    outer=xyz(br(*endwall.T),p[:,2]+.11)
    q=np.stack([p+.1*Z,outer],axis=1)
    # At this corner the path curves around the front of the planter.
    m.grid('concrete',q)
    m.col.grid('concrete',q)
    for target in (m,m.col):
        target.grid('concrete_dim',np.stack([outer-2.16*Z,outer],axis=1),reverse=True)
        target.grid('concrete',np.stack([p-.26*Z,p+.1*Z],axis=1))
    m.patch('concrete_dim',p[0]+.1*Z,outer[0],outer[0]-2.16*Z,p[0]-2.06*Z)
    # Close exposed concrete under the end of the main footpath.
    c=outer[-1]
    low=c.copy();low[:2]=p[-1,:2]
    m.patch('concrete_dim',low-1.94*Z,low,c,c-1.94*Z)

