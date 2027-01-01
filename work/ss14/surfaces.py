"""Survey profiles and road cross sections in metres. No raw DEM displacement."""
import numpy as np
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
from alignment import *

def profile(rows):
    x,y=np.array([r[:2] for r in rows]).T
    t=PchipInterpolator(x,y)(x,1)
    for i,r in enumerate(rows):
        if len(r)>2:t[i]=r[2]
    return CubicHermiteSpline(x,y,t)
def smooth(t):
    a=np.clip(t,0.,1.);return a*a*(3-2*a)
def oval_z(p):
    return 10.515-.0048*p[...,0]+.0022*(p[...,1]-28)+.34*smooth((-p[...,0]-15)/60)
# Cross-sections through the covered parking courts, in bridge coordinates.
# Use broad controls from the 1 m GSI medians. In particular the east edge
# loses height before it reaches the narrower park road. Do not import the
# 10 cm quantisation, side slopes of the old field, or pier/deck returns.
_court_centre=profile([
    (-112.,12.516,-.00675),(-96.,12.408,-.00675),(-86.,12.34,-.0055),
    (-76.,12.291,-.004),(-68.,12.263,-.0028),(-58.,12.23,-.0048),
    (-48.,12.164,-.007),(-31.,12.092,-.005),(-21.,12.018,-.0076),
    (-11.,11.958,-.0075),(-3.,11.89,-.005),(4.,11.846,-.008),
    (12.,11.768,-.007),(20.,11.695,-.009),(24.,11.657,-.012),
    (26.5,11.611,-.028),(30.1,11.47,-.044),(33.7,11.365,-.011),
    (37.6,11.339,-.005),(42.6,11.319,-.002),(47.,11.313,0.),(60.,11.313,0.)])
def base_z(p):
    u,v=np.moveaxis(inv(p),-1,0)
    low=11.76-.00675*u+.0018*v
    centre=_court_centre(np.clip(u,-112.,60.))
    # The floor sheds water in both directions. The north side reaches the
    # channel earlier. The chequered barrels are on the high centre strip.
    west=1.-smooth((u+50.)/24.)
    east=smooth((u-17.)/15.)
    north_edge=smooth((v-3.)/12.)
    south_edge=smooth((-v-3.)/13.)
    drop=(.117-.016*east+.006*west)*north_edge+(.108+.012*east)*south_edge
    # Keep the return lane outside the raised abutment in the source DEM.
    recover=smooth((v-14.)/21.)*west*(.028+.097*smooth((-u-70.)/14.))
    # Narrow north lane falls away toward the river. Continue the cross
    # section to the road's matched end row; soften the old grass bank.
    drain=.036*np.tanh((u-38.)/2.75)*east*north_edge
    height=centre-drop+recover-drain
    return low+smooth((u+96.)/15.)*(height-low)
def plane_blend(F,s,p,h,a,b):
    w=smooth((s-a)/(b-a));return (1-w)*h+w*F(p)
# sample options use road station, NOT distance along the itinerary
def road(l,heights,widths,camber,planes=(),shift=None,landing=None,fall=None):
    l.Z=profile(heights)
    l.W=PchipInterpolator(*np.array(widths).T)
    l.camber=PchipInterpolator(*np.array(camber).T)
    l.shift=PchipInterpolator(*np.array(shift).T) if shift is not None else lambda s:np.zeros_like(s,dtype=float)
    crossfall=PchipInterpolator(*np.array(fall).T) if fall is not None else None
    def elev(s,d=0):
        s,d=np.broadcast_arrays(s,d)
        half=l.W(s)/2
        # Symmetric crown. Right and left verges continue the outward slope.
        x=d-l.shift(s)
        h=l.Z(s)-l.camber(s)*(np.hypot(x,.48)-.48)
        if crossfall is not None:
            # Signed slope along the left normal. Use the same elevation on
            # the wheel paths, road stripes, verges and side connections.
            h+=x*crossfall(s)
        if planes:
            p=l(s,d)
            for f,a,b in planes:h=plane_blend(f,s,p,h,a,b)
        if landing is not None:
            a,b,c,e=landing
            # Common shallow crossfall on the sealed junction. Both the
            # public approach and the racing line share the same surface.
            q=l(s,d)
            w=smooth((s-a)/(b-a))*smooth((e-s)/(e-c))
            h+=w*(crest_plane(q)-h)
        return h
    l.z=elev
    l.edge=lambda s,sign: l.shift(s)+sign*l.W(s)*.5
    l.P=lambda s,d=0:np.concatenate((l(s,d),elev(s,d)[...,None]),axis=-1)
    return l

road(main,[
 (0,9.13,.008),(21,9.272,.006),(44,9.361,.001),(72,9.312,-.004),(85,9.252,0),(100,9.409,.021),(118,10.122,.046),(149,11.368,.041),(176,12.527,.046),(210,14.116,.049),(230,15.226,.055),(242,15.82,.034),(257,16.15,.004),(282,16.17,0),(348,16.13,0),(395,16.18,.001),(457,16.32,.001),(475,16.32,0),(496,16.01,-.039),(525,14.70,-.054),(564,12.566,-.053),(583,11.721,-.025),(601,11.452,-.004),(620,11.402,0),(643,11.589,.014),(662,11.859,.006),(695,11.924,.002),(710,12.096,.037),(739,13.761,.061),(762,15.139,.059),(778,16.019,.045),(790,16.45,.015),(799,16.53,.004),(810,16.575,0),(829,16.575,0),(840,16.55,-.006),(847,16.43,-.042),(876,14.826,-.056),(905,13.193,-.056),(933,11.677,-.047),(947,11.206,-.008),(954,11.148,-.012),
 # Smooth measured low point, then the short rise at the end of the
 # south straight. The roof motion changes sign before the second left.
 (964,10.971,0),(976,11.038,.002),(980,11.042,0),(982.2,11.021,0),
 (985.6,11.078,.025),(989.2,11.132,0),(994,11.107,-.002),(1000,11.099,-.003),
 (1005,11.05,-.022),(1012,10.816,-.028),(1019.,10.587,-.023),
 (1025.,10.498,0.),(1031.4,10.523,0.),(1038.,10.43,-.018),(1045.2,10.334,0.),
 (1055.,10.364,.003),(1067.4,10.414,0.),(1080.,10.37,-.003),(1088.,10.354,0.),
 (1103.,10.417,.003),(1114.,10.442,0.),(1135.,10.419,.001),(main.L,10.454,.002)
],[(0,7.4),(70,7.1),(113,6.7),(148,6.9),(217,7.1),(241,8.2),(258,7.4),(288,6.95),(455,7.5),(490,7.3),(587,7.15),(642,7.25),(745,7.35),(777,7.7),(790,6.55),(796,5.95),(805,6.1),(815,7.1),(833,7.0),(843,6.3),(852,5.55),(893,5.58),(929,5.59),(943,5.82),(950,5.91),(978,5.89),(1000,5.90),(1013,5.55),(1031,5.54),(1065,5.85),(1094,6.58),(1139,7.4),(main.L,9.0)],
 [(0,.011),(123,.011),(198,.013),(229,.007),(248,.003),(274,.012),(569,.014),(685,.011),(766,.012),(789,.002),(813,.004),(836,.011),(855,.007),(928,.005),(966,.003),(1002,.003),(1050,.007),(1090,.004),(main.L,0)],[(oval_z,1116,1150)],
 fall=[(0.,0.),(912.,0.),(934.,-.009),(948.,-.013),(963.,-.009),(980.,-.006),
       (993.,-.016),(1007.,-.013),(1018.,0.),(1037.,.014),(1054.,.012),
       (1074.,.004),(1089.,-.007),(1108.,.001),(1120.,0.),(main.L,0.)])
road(ring,[(0,10.65),(ring.L,10.65)],[(0,9.6),(ring.L,9.6)],[(0,0),(ring.L,0)],[(oval_z,-2,-1)])
road(river,[(0,10.57),(13,10.633,.003),(23,10.652,.003),(33,10.753,.012),
 (41,10.82,.012),(51.8,11.019,.018),(61,11.141,.009),(73.6,11.236,.0075),
 (83.2,11.303,0.),(92.,11.268,-.008),(101.,11.215,0.),(110.,11.268,.01),
 (123.,11.405,.01),(river.L,11.491,.01)],
 [(0,9),(24,8.4),(41,6.2),(63,5.95),(102,5.95),(119,7.2),(river.L,9.4)],
 [(0,0),(41,.006),(89,.006),(river.L,0)],[(oval_z,23.,4.),(base_z,113.,129.)],
 fall=[(0,0),(19,.003),(36,.016),(51,.025),(69,.019),(86,.0175),(101,.020),(116,.014),(river.L,0.)])
road(north,[(0,11.239,.001),(4.6,11.244,0.),(12.4,11.214,0.),
 (21.6,11.254,.004),(31.,11.272,0.),(45.,11.256,.0),(61.,11.266,.001),
 (74.,11.311,.0045),(87.5,11.351,.0015),(98.,11.347,0.),(109.,11.403,.006),(123.,11.462,.003),
 # Broad compression in the run to the ball field. Banked earth flattens
 # again before the final white post. No per-pixel surface displacement.
 (136,11.497,-.0035),(143.6,11.471,0),(152.3,11.573,.019),
 (161.4,11.682,0),(175,11.658,0),(188,11.719,.009),(205,11.954,.011),
 (216,12.029,0.),(228.,12.008,-.004),(237.2,11.958,-.007),
 (248.2,11.82,-.008),(254.,11.801,0.),(261.,11.843,.011),
 (269.,11.951,.012),(288,12.178,.010),(303.,12.322,.009),
 (319.,12.473,.007),(330.,12.541,.004),(341.,12.62,.007),(351.,12.656,.001),
 (360.,12.674,.003),(379.,12.753,.001),(392.,12.747,-.001),
 (402.,12.712,0.),(414.,12.759,.002),(445.,12.775,.001),
 (463.,12.806,0.),(485.,12.774,0.),(505.,12.795,.001),(519.,12.772,-.002),
 (531.,12.781,0.),(542.,12.72,-.01),(559.,12.558,-.006),
 (570.,12.482,-.0095),(581.,12.401,0.),(590.,12.419,.001),(603.,12.358,-.007),
 (613.,12.262,-.007),(north.L,12.17,-.005)],
 [(0,9.2),(20,6.2),(55,5.45),(169,5.4),(214,5.1),(239,5.4),(266,5.65),(286,5.7),(319,6.3),(339,6.75),(359,5.8),(401,5.5),(491,5.6),(522,6.6),(536,6.94),(559,6.8),(576,6.45),(591.04,5.39),(603,4.85),(north.L,4.55)],
 [(0,0),(40,.006),(260,.007),(325,.005),(387,.006),(525,.006),(580,.004),(north.L,0)],[(base_z,12.,2.),(base_z,north.L-19.,north.L-4.)],
 fall=[(0,.016),(9,.014),(19,.015),(35,.011),(55,.007),(71,.010),
       (84,.004),(104,-.001),(119,.004),(161,.004),(177,.011),(198,.019),
       (209.,.014),(219.,.003),(233.,.012),(244.,.016),(257.,.008),(276.,.006),
       (304.,.002),(327.,.003),(345.,-.009),(361.,-.002),(378.,-.005),(402.,-.014),
       (414.,-.002),(439.,.002),(466.,.006),(485.,-.004),(504.,-.002),(518.,-.009),
       (535.,-.004),(550.,.001),(575.,-.015),(582.,-.012),(597.,.005),(north.L,.002)])
# 1 m DEM1A and the 4k ground agree on the abrupt toe at y=281.
# The toe is a short vertical curve, followed by a sustained bank climb.
road(ramp,[(0,12.337,.001),(15.5,12.351,.004),(24,12.409,.005),(29.1,12.436,.003),(32.35,12.642,.124),(37,13.189,.106),(46,14.148,.108),(56,15.205,.102),(63,15.898,.094),(69.5,16.515,.093),(74,16.775,0.),(77,16.775,.0),(90,16.795,0),(104,16.799,.002),(121,16.846,.001),(147,16.873,.002),(163,17.008,.018),(188,17.612,.023),(202,17.80,.004),(207,17.837,.005),(218,17.856,.001),(ramp.L,17.86,0)],
 [(0,4.53),(12,4.59),(19,4.77),(24,5.14),(29.1,5.68),(32.5,5.25),(49,4.75),(70,4.6),(80,4.95),(88,5.95),(95,6.0),(104,6.65),(122,6.9),(173,7.15),(192,7.27),(206,7.7),(215,8.3),(222,8.5),(ramp.L,8.5)],
 [(0,0),(18,.003),(38,.008),(69,.007),(85,.002),(101,.004),(124,.012),(187,.012),(210,.004),(224,.012),(ramp.L,.012)],[(base_z,17,4)],[(0,0),(203,0),(211,-.54),(220,-2.07),(224,-2.15),(ramp.L,-2.15)],landing=(72.75,bank_in,105.,110.))
road(bridge,[(0,17.86,0),(55,17.973,.003),(106,18.135,.003),(246,18.425,.001),(386,18.577,.002),(448,18.823,.004),(461,18.853,-.003),(470,18.652,-.042),(478,18.248,-.054),(493,17.505,-.05)],
 [(0,8.5),(bridge.L,8.5)],[(0,.012),(bridge.L,.012)])
road(runout,[(0,17.505,-.05),(15.,16.732,-.054),(68.,13.81,-.054),(90.,12.624,-.051),(106.,11.897,-.028),(116.3,11.737,-.003),(125.,11.791,.019),(146.,12.331,.015),(158.,12.406,0.),(178.,12.266,-.014),(207.,11.617,-.018),(224.,11.345,-.013),(261.,10.978,-.01),(runout.L,10.845,0.)],
 [(0,8.5),(55.,8.38),(154.,8.25),(175.,8.42),(206.,9.94),(247.,10.51),(265.,11.33),(runout.L,12.4)],
 [(0,.012),(75.,.013),(154.,.013),(210.,.009),(250.,.01),(runout.L,.003)])
for obj in (entry,exit,roundabout,turn):
    road(obj,[(0,0),(obj.L,0)],[(0,9),(obj.L,9)],[(0,0),(obj.L,0)],[(oval_z if obj in (entry,exit) else base_z,-2,-1)])
# Use the same grade for the cap, the tyre traces and the reference path.
# Measure back from the bridge-side seam, carrying its tangent and crown
# into the first rows of the patch, then blend to the drained flat top.
def crest_plane(xy):
    return 16.77-.0027*(xy[...,0]+82.5)-.00085*(xy[...,1]-330.)
def crest_height(xy):
    delta=xy-ramp(bank_out)
    d=delta@ramp.N(bank_out)
    along=delta@(-ramp.T(bank_out))
    z=ramp.z(bank_out,d)
    slope=(ramp.z(bank_out+.01,d)-z)*100.
    line=z-along*slope
    return line+smooth(along/9.9)*(crest_plane(xy)-line)
road(summit,[(0.,16.775,0.),(summit.L,ramp.z(bank_out),.0015)],
     [(0.,4.67),(10.,5.2),(18.,6.6),(summit.L,ramp.W(bank_out))],
     [(0.,0.),(summit.L,ramp.camber(bank_out))],[(crest_height,-2,-1)])
roads=[main,ring,river,north,ramp,bridge,runout]
def stages3():
    p=[];labels=[]
    for line,s in stageparts():
        c=line.P(s,2.15 if line is bridge else 0)
        if p:assert np.linalg.norm(p[-1][-1]-c[0])<.25
        p.append(c);labels.extend([line.name]*len(c))
    p=np.vstack(p);return p,dist(p),np.array(labels)
if __name__=='__main__':
    from shapely.geometry import Polygon,LineString
    from shapely.validation import explain_validity
    for r in roads:
        s=r.samples(.15);p=r.P(s)
        k=r.bend(s)
        bad=1-k*(r.shift(s)+np.sign(k)*r.W(s)/2)
        i=bad.argmin()
        print(r.name,'tightest',round(bad[i],3),'at',round(s[i],1),'grades',np.round(np.percentile(np.gradient(p[:,2],s),[0,100])*100,2))
        for d in [1,-1]:
            l=LineString(r(s,r.edge(s,d)));print('edge intersects itself' if not l.is_simple else 'ok',end=' ')
        print()
    p,s,la=stages3();print('survey',s[-1],p[0],p[-1],p[:,2].min(),p[:,2].max())

