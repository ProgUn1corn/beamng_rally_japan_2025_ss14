"""Land beside the stadium access roads. Keep the fields in the aerial open.
The field colour and narrow banks use the terrain, with no raised mesh on
the public lanes. The small parking court shares the same height function.
"""
import numpy as np
from surfaces import smooth
from fabric import Mesh,unit,Z
from service_park import Stand,vehicle
from ohashi import spacing
from earthwork import sample
import shapely as sh

# A short parking area on the outside of the Route 301 bend.
U=unit([.954,-.298,0.])
V=np.cross(Z,U)
centre=np.array([451.7,-219.42,10.46])
pitch=.009*V-.005*U
def court_position(x,y):
    dx=x-centre[0];dy=y-centre[1]
    u=dx*U[0]+dy*U[1]
    v=dx*V[0]+dy*V[1]
    return u,v,np.maximum(abs(u)-16.23,abs(v)-9.2)

# Four banks in order and positions of the cross-levées. Rotation,
# lengths and offsets correspond to the metalled tracks between plots.
fields=[
 (((622.,-139.),(730.,-160.),(746.,-76.7),(665.,-59.4)),[0.,.258,.533,.679,.824,1.]),
 (((665.,-55.),(732.,-67.),(733.,-13.),(688.,-37.)),[0.,.27,.642,1.]),
 (((606.,-222.),(717.,-243.),(728.,-165.),(624.,-144.)),[0.,.253,.457,.743,1.]),
 (((774.,-76.),(931.,-105.7),(935.,-7.),(792.,19.)),[0.,.156,.372,.589,.725,.862,1.]),
 (((761.,-163.),(900.,-190.),(916.,-107.),(774.,-80.)),[0.,.206,.422,.659,.821,1.]),
 (((902.8,-190.),(976.,-204.),(989.,-122.),(920.,-107.7)),[0.,.425,.716,1.]),
 (((745.,-247.),(882.,-274.),(899.,-194.),(761.,-168.)),[0.,.166,.331,.52,.747,1.]),
 (((885.,-274.),(948.,-286.),(965.,-208.),(902.,-194.)),[0.,.531,1.]),
 (((746.,-329.),(867.,-352.),(881.,-278.),(744.,-252.)),[0.,.203,.386,.616,.824,1.]),
 (((794.,21.5),(916.,-1.),(921.,90.),(805.,25.)),[0.,.31,.498,.641,.778,.939,1.]),
 (((689.,255.),(872.,296.),(862.,394.),(667.,399.)),[0.,.177,.328,.548,.693,.855,1.])]
def colours(x,y,ground,layers,source,noise,d):
    from earthwork import xmin,ymin
    # Tie the narrow strip left by the former diagonal parking bays
    # into the south service perimeter, without painting the driveway.
    from service_park import SO,U as east,V as north
    pad=(x>286)&(x<391)&(y>-209)&(y<-107)&(d>1.5)
    xx=x[pad]-SO[0];yy=y[pad]-SO[1]
    u=xx*east[0]+yy*east[1]
    v=xx*north[0]+yy*north[1]
    edge=u-np.interp(v,[-47.,-38.,30.,43.,47.],[29.,37.,55.,54.,48.])
    pad[pad]=(v>-49.)&(v<46.)&(edge>.0)&(edge<14.)
    layers[pad]=9
    source[pad]=np.array([53.,95.,80.])+noise[pad,None]
    # Replace the ghost roads of the former pair of generated ramps.
    import kamo_road as k
    rect=(x>644)&(x<817)&(y>-173)&(y<308)&(d>1.48)
    rect[rect]=abs(x[rect]-k.cx(y[rect]))<15.15
    layers[rect]=9
    source[rect]=np.array([53.,94.,84.])+noise[rect,None]
    kerb=rect&(d<2.65)
    layers[kerb]=7
    source[kerb]=np.array([99.,108.,111.])+noise[kerb,None]
    y0=(x>355)&(x<485)&(y>-278)&(y<-181)&(d>3.12)
    u,v,r=court_position(x[y0],y[y0])
    weight=smooth((3.15-r)/2.46)
    h=ground[y0]
    grade=centre[2]-.005*u+.009*v
    ground[y0]=h+weight*(grade-h)
    court=y0.copy()
    court[y0]=(r<.306)|((u>-30.)&(u<-15.)&(abs(v)<3.6))
    layers[court]=5
    source[court]=np.array([84.,89.,93.])+noise[court,None]*.54
    # Adjacent aggregate apron, narrow inn yard and the line of sheds.
    service=y0.copy()
    service[y0]=((abs(u)<15.2)&(v<-11.4)&(v>-35.8)) | ((abs(x[y0]-387.-.449*(y[y0]+226.))<15.)&(y[y0]<-202.)&(y[y0]>-244.))
    layers[service]=6
    source[service]=np.array([127.,143.,155.])+noise[service,None]*.81
    # Use a plane fitted to the original surveyed ground inside each
    # paddy. Ease the outside edges into the lane over several metres.
    rng=np.random.default_rng(29613)
    swatches=np.array([[62.,90.,83.],[89.,126.,143.],[75.,109.,121.],
        [68.,91.,99.],[82.,112.,128.],[59.,89.,71.],[90.,124.,143.]])
    for plot,cuts in fields:
        a,b,c,e=np.asarray(plot)
        lo,hi=np.floor(np.min(plot,axis=0)).astype(int),np.ceil(np.max(plot,axis=0)).astype(int)
        ss=np.s_[lo[1]-ymin:hi[1]-ymin,lo[0]-xmin:hi[0]-xmin]
        p=np.stack([x[ss],y[ss]],axis=-1)
        inside=sh.contains_xy(sh.Polygon(plot),x[ss],y[ss])&(d[ss]>5.38)
        q=p[inside];z=ground[ss][inside];j=noise[ss][inside]
        if not len(z):continue
        for index,(u,v) in enumerate(zip(cuts,cuts[1:])):
            cell=np.array([a+u*(b-a),a+v*(b-a),e+v*(c-e),e+u*(c-e)])
            t=np.roll(cell,-1,axis=0)-cell
            norm=unit(np.column_stack([-t[:,1],t[:,0]]))
            clearance=((q[:,None]-cell)*norm).sum(axis=-1)
            near=clearance.min(axis=1)
            take=near>=0.
            if take.sum()<4:continue
            xy=q[take]-cell.mean(axis=0)
            ground0=z[take]
            edge=near[take]
            fit=np.column_stack((xy,np.ones(len(xy))))
            coeff=np.linalg.lstsq(fit,ground0,rcond=None)[0]
            apron=smooth((d[ss][inside][take]-5.38)/3.2)
            delta=(fit@coeff-ground0)*smooth(edge/5.)
            raised=.147*smooth((1.6-edge)/1.62)
            out=ground[ss][inside]
            out[take]=ground0+apron*(raised+np.clip(delta,-.54,.42))
            ground[ss][inside]=out
            bank=edge<.96
            pale=swatches[rng.integers(len(swatches))]
            strip=np.sin((xy@norm[1])*2.42)*3.71
            rgb=pale+(strip+j[take]*.816)[:,None]
            rgb[bank]=np.array([54.,91.,75.])+j[take][bank,None]*.74
            mask=inside.copy();mask[inside]=take
            source[ss][mask]=rgb
            layers[ss][mask]=np.where(bank,9,8 if pale[2]>85. else 1)

def court(ms,work):
    m=Mesh('kamo_parking','None','ss14_neighborhood')
    ms.append(m)
    def base(x,t):
        a=Stand(m,x,t)
        a.a=a.x+Z*(a.x@pitch)
        a.b=a.y+Z*(a.y@pitch)
        return a
    a=base(centre,U)
    for side in [-1.,1.]:
        x=np.linspace(-14.76,14.76,13)
        a.box('old_paint',x,5.768*side,.012,.107,4.78,.006)
        a.box('old_paint',0.,8.16*side,.012,29.63,.146,.006)
        a.box('concrete',x[1:]-1.23,7.341*side,.071,1.32,.166,.142)
        a.box('concrete',0.,8.798*side,.065,31.33,.174,.17,True)
        for j in ([0,4,5,9] if side>0 else [2,6,7]):
            o=a.at(x[j]+1.23,side*5.78)
            heading=V*side*(1. if j==9 else -1.)
            vehicle(base(o,heading),['porcelain','service_navy','alloy','service_ink'][j%4],van=j in (5,7))
    a.box('concrete',15.77,0.,.064,.192,17.52,.166,True)
    poly=sh.Polygon([a.at(u,v)[:2] for u,v in [(-16.,-9.),(16.,-9.),(16.,9.),(-16.,9.)]])
    work.properties=sh.STRtree([*work.properties.geometries,poly])


# The eastern field track descends the south bank, then rejoins the
# minor east-west lane. Its old decal ended at the foot of the embankment.
from scipy.interpolate import PchipInterpolator as Pchip
track_x=Pchip([-77.,-68.,-55.,-36.,-20.,-13.,-10.307,-8.],[775.8,777.,778.,778.6,779.05,779.53,780.015,780.53])
track_z=Pchip([-77.,-73.,-64.,-49.,-35.,-21.,-10.307,-5.],[11.85,11.8,11.386,11.102,10.92,10.971,11.118,11.50])
def farm_lane(x,y,ground,layers,source,noise,d):
    a=(x>767)&(x<790)&(y>-75)&(y<-6)
    xx,yy=x[a],y[a]
    r=np.abs(xx-track_x(yy))
    cf=smooth((6.6-r)/3.25)*smooth((-yy-6.)/5.2)*smooth((d[a]-.39)/2.74)
    h=track_z(yy)-.01*r
    ground[a]+=cf*(h-ground[a])
    p=a.copy();p[a]=(r<2.76)&(d[a]>.48)
    layers[p]=5
    source[p]=np.array([75.,79.,85.])+noise[p,None]*.47

def extend(o,work):
    if o.get('name')!='dr_road_980806843_seg_0_s1_b':return
    y=np.linspace(-12.06,-75.724,34)
    x=track_x(y)
    z=sample(work.h,x,y)
    o['nodes'].extend(np.c_[x,y,z,np.full(len(y),5.5)].round(5).tolist())

