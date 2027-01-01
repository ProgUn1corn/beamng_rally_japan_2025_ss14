"""Ballpark parking apron on the outside of the northern hairpin.
The two banks of marked spaces end at different rows in the GSI image.
"""
from fabric import *
from surfaces import *
from furnish import CONTROL,marker
from ohashi import slab,spacing
origin=np.array([15.4,517.4])
east=unit([1.,-.451])
out=left(east)
def lot(x,y):
    x,y=np.broadcast_arrays(x,y)
    return xyz(origin+east*x[...,None]+out*y[...,None],12.70-.0078*x+.0009*y)
def mouth():
    s=north.stations
    i=(s>=303.-1.e-6)&(s<=338.+1.e-6)
    return s[i],north.points[i,0]
def pavement(meshes,mapping):
    s,p=mouth()
    edge=p[::-1]-.228*xyz(north.N(s[::-1]),0)+.119*Z
    x=(edge[:,:2]-origin)@east
    assert np.all(np.diff(x)>0.)
    t=(x-x[0])/(x[-1]-x[0])
    y=np.unique(np.r_[4.,np.arange(10.,140.,7.5),91.,96.,102.,125.,140.])
    r=np.interp(y,[4.,91.,96.,102.,115.,125.,140.],[37.1,37.8,36.9,30.8,22.5,19.1,17.7])
    # Plot south boundary is the actual curb. Other edges follow the tree line.
    a=lot(.87+t[:,None]*(r[None,:]-.87),y[None,:])
    g=np.concatenate([edge[:,None,:],a],axis=1)
    m=Mesh('road_ballpark','Visible Mesh','ss14_surface')
    m.grid('city',g,mapping(g))
    meshes.append(m)
def make(ms,props,work):
    m=Mesh('north_lot','None','ss14_landscape');ms.append(m)
    s,p=mouth()
    for target in (m,m.col):
        target.sweep('concrete',p,xyz(north.N(s),0),Z,slab(-.244,0.,-.172,.126),caps=True)
    def white(x1,x2,y1,y2):
        m.patch('old_paint',*[lot(x,y)+.007*Z for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]])
    for x,y0,n in [(6.44,4.91,52),(23.19,5.76,36)]:
        for i in range(n+1):
            y=y0+i*2.5
            white(x,x+10.,y,y+.104)
        for v in [x,x+4.95,x+9.9]:
            white(v,v+.1,y0+.104,y0+n*2.5)
    ref='bollard_hoop_grey.dae'
    work.files[ART+'wca/'+ref+'.link']=(json.dumps(dict(path='/levels/west_coast_usa/art/shapes/objects/'+ref,type='normal'))+'\n').encode()
    for i,t in enumerate(np.linspace(310.6,320.84,6)):
        a=north.P(t,north.edge(t,-1)-.693);a[2]=work.surface(a+.117*Z)
        props.append(shape('parking_arch_'+str(i),'/' +ART+'wca/'+ref,a,orient(north.T(t)),[1.,.78,.774],group=CONTROL))
    from landscape import linked
    props.append(shape('lot_light',linked('pole_light_single'),lot(4.15,4.31),orient(-out),[.726,.726,.741],group='ss14_landscape'))
    # Reuse the installed rally marker with narrow white reflective rings.
    for i,t in enumerate((243.25,251.93,261.35,270.7)):
        d=north.edge(t,1)-.27;scale=.95
        marker(props,north,t,d,scale=scale)
        p=north.P(t,d)
        for h in [.483,.766,1.049,1.332]:
            center=p+.020*scale*xyz(north.T(t),0)
            m.tube('white_sign',center+h*scale*Z,center+(h+.133)*scale*Z,.046,8)

