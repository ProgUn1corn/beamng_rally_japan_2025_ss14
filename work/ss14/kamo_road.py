"""Kamo River bridge, the streets around the east lots and their two junctions.
The through road uses northing as its station. Both edges of the old paired
MapNG ramps are replaced by a single deck. Dimensions are in world metres.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator as Pchip, CubicSpline
from fabric import Mesh, xyz, unit, Z
from surfaces import smooth,runout
from alignment import left,dist
import liaison as l

def profile(points):
    return Pchip(*np.asarray(points).T)

# Centre and edge of pavement from the GSI orthophoto. Keep gradual
# transitions in the median and match the crown at each junction.
northing=46.7
finish_arm=228.12
cx=CubicSpline(*np.array([(-210,731.3),(-145,742.4),(-94,751.2),(-77,754.1),(-63,756.65),
    (-44,757.46),(-29,757.49),(-12,757.),(3,755.77),(17,753.72),(31,750.38),
    (northing,745.62),(71,737.89),(100,728.28),(148,711.92),(195,696.51),
    (216,690.66),(finish_arm,687.88),(244,684.49),(287,674.3),(332,665.7)]).T)
slope=profile([(-90,.016),(-39,.014),(-10,.078),(15,.226),(33,.529),
    (61,.529),(102,.342),(166,.315),(213,.246),(247,.246),(302,.18)])
width=profile([(-194.,4.96),(-118.,5.11),(-74,5.41),(-35,5.56),(-18,5.61),
    (0.,5.52),(17,5.67),(30,6.11),(northing,6.63),(64,6.65),(131,5.43),
    (172,5.16),(210,6.64),(finish_arm,6.78),(249,6.57),(304,5.13)])
height=profile([(-190,11.23),(-172,10.94),(-135,10.594),(-94,11.614),(-69,12.43),(-41,13.365),
   (-15,13.953),(5,14.09),(19,14.104),(35,13.978),(northing,13.84),
   (70,13.462),(134,12.51),(188,11.628),(214,10.96),(finish_arm,10.85),
   (244,10.91),(280,10.356),(307,10.30),(321,10.31)])
def spine(y,q=0.):
    y,q=np.broadcast_arrays(np.asarray(y,float),np.asarray(q,float))
    dx=-q*width(y)/np.hypot(1.,slope(y))
    return np.stack([cx(y)+dx,y+slope(y)*dx,height(y)-.034*np.abs(q)],axis=-1)

# Positive q points to the left of the direction away from the centre.
class Turn:
    def __init__(self,name,y,sign,opening,endpoint,half=None,stations=None):
        self.name,self.y,self.sign,self.opening=name,y,sign,opening
        self.origin=spine(y,-sign)
        self.half=half
        self.end=endpoint
        if stations:
            self.path=l.Line(name,np.vstack([self.origin[:2],np.array(stations)[:,:2]]))
            self.z=Pchip(self.path.S,[self.origin[2]]+[row[2] for row in stations])
            self.L=self.path.L
        else:
            self.L=np.linalg.norm(self.origin[:2]-endpoint[3,:2])
        self.radius=min(self.L*.86,5.14)
    def mouth(self,q):
        return spine(self.y+self.sign*self.opening*np.asarray(q),-self.sign)
    def __call__(self,s,q=0.):
        s,q=np.broadcast_arrays(np.asarray(s,float),np.asarray(q,float))
        a=s/self.L
        if self.end is not None:
            end=np.stack([np.interp(q,frac,v) for v in self.end.T],axis=-1)
            r=unit(self.end[-1]-self.end[0])
            p=self.origin+(self.end[3]-self.origin)*a[...,None]
            # Round off the two kerb returns without pulling the road
            # centre sideways, even on the short link to the STOP straight.
            normal=end-self.end[3]
            p=p+normal
            h=p[...,2]
            k=self.L
        else:
            r=xyz(self.path.N(s),0.)
            normal=r*(self.half*q)[...,None]
            h=self.z(s)-.034*abs(q)
            p=xyz(self.path(s),h)+normal
            k=11.
        b=np.clip(s/self.radius,0.,1.)
        f=1.-np.sqrt(b*(2.-b))
        w=np.linalg.norm((self.mouth(1.)-self.mouth(-1.))[:2])*.5
        relative=q*(f+(1.-f)*np.linalg.norm(normal,axis=-1)/np.maximum(1.e-7,abs(q)*w))
        m=self.mouth(relative)
        t=smooth(s/k)
        p=p+(m-self.origin-normal)*(1.-t[...,None])
        p[...,2]=m[...,2]*(1.-t)+h*t
        return p
    def rows(self):
        return np.unique(np.r_[0.,.056,.19,.44,.81,1.26,1.86,2.54,3.26,3.66,4.06,
             np.linspace(self.radius,self.L,int(np.ceil((self.L-self.radius)/1.44))+1)])

frac=np.array([-1.,-.57,-.17,0.,.17,.57,1.])
def branches():
    return (
        Turn('park',northing,-1,8.46,l.park(l.park.L,np.linspace(1.,-1.,7))),
        Turn('canal',northing,1,7.96,None,3.86,[(770.,59.98,13.78),(791.,70.6,13.47),
          (823.,87.37,13.13),(851.,104.54,12.95),(885.,126.47,12.11),(918.,147.58,11.78)]),
        Turn('stop',finish_arm,-1,10.13,runout.P(runout.L,frac[::-1]*6.20)),
        Turn('school',finish_arm,1,10.28,None,6.43,[(721.,236.,10.935),
           (756.,244.95,10.86),(789.,253.02,10.631),(831.,263.79,10.41),(866.,273.13,10.475)]),
        Turn('west_lane',-74.2,-1,4.38,None,2.63,[(739.,-71.5,11.636),(720.,-67.4,10.493),(703.,-64.02,9.992),(694.,-62.1,10.015)]),
        Turn('east_lane',-74.44,1,4.48,None,2.62,[(779.,-77.1,11.811),(804.,-82.47,11.085),(836.,-88.72,10.816)]))
first=-172.
last=307.
def rows():
    fixed=np.concatenate([t.y+t.sign*t.opening*frac for t in branches()])
    y=np.unique(np.round(np.r_[fixed,first,-109.,-50.,-14.,26.,last],7))
    return np.r_[np.concatenate([np.linspace(a,b,int(np.ceil((b-a)/1.79)) if b-a>2.9 else 1,endpoint=False)
                                   for a,b in zip(y,y[1:])]),last]
def pave(ms,mapping):
    def panel(name,p,edge=0,mat='city'):
        a,b,c,d=p[:-1,:-1],p[1:,:-1],p[1:,1:],p[:-1,1:]
        det=np.minimum(np.cross(b-a,c-a)[...,2],np.cross(c-a,d-a)[...,2])
        if det.min()<1.e-7:raise ValueError((name,det.min(),np.unravel_index(det.argmin(),det.shape)))
        part=Mesh('kamo_'+name,'Visible Mesh','ss14_surface')
        part.grid(mat,p,mapping(p))
        if edge:part.fade_out=p if edge>0 else p[::-1,::-1]
        ms.append(part)
    y=rows()
    p=spine(y[:,None],np.linspace(-1.,1.,9))
    panel('south_join',p[:8],-1,'public_worn')
    panel('bridge',p[7:-7])
    panel('north_join',p[-8:],1,'public_worn')
    for t in branches():
        p=t(t.rows()[:,None],frac)
        if t.end is None:
            panel(t.name,p[:-5])
            panel(t.name+'_join',p[-6:],1,'public_worn')
        else:panel(t.name,p)

def overlay(o,points,erase):
    name=o.get('name','')
    x,y=points[:,:2].T
    # The old parking stripes and crossing are on the grass beyond the
    # customer service apron, including the split-off six spaces to the east.
    if name.startswith('parking_line_') and 295.<x.mean()<397. and -204.<y.mean()<-122.:
        return np.ones(len(x),bool)
    if name=='jm_zebra_1' and 274.<x.mean()<281. and -194.<y.mean()<-183.:
        return np.ones(len(x),bool)
    if x.max()<596. or y.max()<-197. or y.min()>355.:return erase
    if '980806843' in name:return np.zeros(len(x),bool)
    # The broad texture roads project onto bare terrain. End them a
    # little under each asphalt seam, retaining the rest of that road.
    pad=2.46 if o.get('material')=='road_asphalt_2lane' else -.35
    if any(k in name for k in ('1394571742','1394571743','963551393','963551394',
         '963551398','963551399','608923556','608923557','146765867')):
        return np.ones(len(x),bool)
    if '963551397' in name:return np.ones(len(x),bool)
    for k,side in [('963551391',x-866.),('146766208',x-918.),('146752658',y-last),
             ('608923564',first-y),('608923558',first-y),('146750388',694.-x),('608923559',x-836.)]:
        if k in name:return side < -pad
    if name.startswith(('jm_','junction_')):
        if any(((x-a)**2+(y-b)**2<28**2).any() for a,b in [(746.,47.),(688.,228.),(754.,-74.)]):
            return np.ones(len(x),bool)
    return erase
def retire(name,xy):
    if not name.startswith(('signal_pole_','signal_head_','sign_','utility_pole_',
          'street_lamp_gen_','lamp_glow_street_lamp_gen_','bridge_lamp_')):return False
    x,y=xy
    if 649.<x<795. and first-4.<y<last+4. and abs(x-cx(y))<23.:return True
    if 687.<x<932. and abs(y-.547*x+358.)<26.:return True
    if 596.<x<878. and abs(y-.246*x-59.)<22.:return True
    if 690.<x<848. and abs(y+74.+(x-754.)*.192)<12.:return True
    return False

