"""Geometry of the embankment fork, in metres. East is +X, north is +Y."""
from surfaces import (ramp, bank_in, bank_out, crest_plane, crest_height, np,
                      left, unit, smooth)
from fabric import xyz
from scipy.interpolate import PchipInterpolator

# Common end of the two rising verges and the start of the bridge-side rail.
# At the western end the pipe rail stops at the little grass island.
# Vehicles turn in the open asphalt to the north of these coordinates.
inner=np.array([-85.58,323.24])
outer=np.array([-92.05,327.13])
west_tip=np.array([-94.37,327.76])
closure=np.array([[-92.43,327.34],[-89.06,335.94],[-80.56,336.37],
                  [-80.14,334.89]])
chevron=np.array([-85.46,336.56])
arch=71.56
def branch(t,frac):
    """Northbound parameter t, bridge-bound lateral fraction in [-1,1]."""
    t,frac=np.broadcast_arrays(t,frac)
    south=ramp(bank_out,ramp.W(bank_out)*.5*frac)
    north=outer+(inner-outer)*(.5+.5*frac[...,None])
    p=south+(north-south)*t[...,None]
    # Continue the exact tangent at the bridge end. The rest is nearly
    # straight all the way to the nose of the painted splitter.
    u=ramp.T(bank_out)
    swing=u[0]/u[1]*(north[...,1]-south[...,1])-(north[...,0]-south[...,0])
    p[...,0]+=swing*t*(1.-t)**2
    return p

def verge(t,side,offset=0.):
    p=branch(t,side)
    n=left(unit(branch(np.asarray(t)-.0001,side)-branch(np.asarray(t)+.0001,side)))
    return p+n*(side*np.asarray(offset))[...,None],n

def rail(side,stop,pitch=2.03):
    # Each side follows its own asphalt edge, ending independently.
    # Shorten the inner end by a post setback to keep the opening clear.
    t0=1. if side<0 else .972
    a=branch(t0,side)
    nspan=int(np.ceil(np.linalg.norm(a-branch(0.,side))/pitch))
    t=np.linspace(t0,0.,nspan+1)[:-1]
    xy,n=verge(t,side,.31)
    posts=xyz(xy,crest_height(branch(t,side)))
    s=np.linspace(bank_out,stop,int(np.ceil((stop-bank_out)/pitch))+1)
    p=ramp.P(s,ramp.edge(s,side)+side*.31)
    return np.vstack((posts,p)),np.vstack((n,ramp.N(s)))

# MapNG cuts the west road beside the junction. Match the original
# approach below the new paved merge and end its decal at the tie-in.
_west=np.array([
    [249.35,-130.46,11.36],[262.45,-125.64,12.19],[301.20,-109.74,14.70],
    [312.28,-105.22,15.38],[315.97,-103.71,15.66],[322.,-100.93,16.305],
    [327.76,-98.11,16.808],[335.,-94.96,16.80],[344.,-90.88,16.75]])
_west_axis=PchipInterpolator(_west[:,0],_west[:,1])
_west_z=PchipInterpolator(_west[:,0],_west[:,2])
def west_grade(ground,layers,D,X,Y):
    m=(X>-114)&(X<-82)&(Y>313)&(Y<338)&(D>1.65)
    x=X[m];y=Y[m]
    offset=(x-_west_axis(y))/np.hypot(1.,_west_axis(y,1))
    w=smooth((6.5-abs(offset))/3.6)*smooth((D[m]-1.65)/1.55)*smooth((y-313.)/5.)*smooth((338.-y)/6.)
    ground[m]+=w*(_west_z(y)-.009*abs(offset)-ground[m])
    layers[m]=np.where((abs(offset)<2.72)&(D[m]>2.),5,layers[m])

def west_decal(o,points,erase):
    # Leave the original node spacing and tangents intact. End the asphalt
    # decal under the mesh, with the centre stripe meeting the cut line.
    name=o.get('name','')
    y=points[:,1]
    if name in ('dr_road_526172779_seg_0_2_s1_b','dr_road_526172779_seg_0_2_s1_cl'):
        erase[y<405.]=y[y<405.]<(387.6 if name.endswith('_b') else 389.44)
    if name in ('dr_road_526172779_seg_0_s1_b','dr_road_526172779_seg_0_s1_cl_2'):
        erase[y>305.]=y[y>305.]>(318. if name.endswith('_b') else 316.)
    return o,points,erase

