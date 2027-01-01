"""SS14 survey geometry. East, north in metres from the Toyota 4k origin.
The control points below are hand-traced from GSI orthophotos and the
organiser's traffic plan. Timing markers are estimates from the onboards.
No projected lengths are renormalised to hit the itinerary number.
"""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import cKDTree
from math import pi,sin,cos
from types import SimpleNamespace
def unit(x):
    x=np.asarray(x,dtype=float)
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
def left(v):
    return np.stack((-v[...,1],v[...,0]),axis=-1)
def dist(p):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
bd=unit([1.,-.07945]);bn=left(bd)
def br(u,v=0):
    return [0,207.94]+np.asarray(u)[...,None]*bd+np.asarray(v)[...,None]*bn
def inv(p):
    return (np.array(p)-[0,207.94])@np.array([bd,bn]).T
def court(u,v):
    return np.stack(np.broadcast_arrays(np.asarray(u)+np.asarray(v)*.054-55,np.asarray(v)+28),axis=-1)
def arc(x,y,r,start,stop,n=9):
    a=np.deg2rad(np.linspace(start,stop,n))
    return np.c_[x+r*np.cos(a),y+r*np.sin(a)].tolist()
class Line:
    def __init__(self,name,ctrl,first=None,last=None):
        self.name=name
        pts=self.ctrl=np.array(ctrl,dtype=float)
        t=dist(pts)
        ends=tuple((1,unit(k)) if k is not None else 'natural' for k in [first,last])
        f=CubicSpline(t,pts,bc_type=ends)
        a=np.unique(np.round(np.r_[np.linspace(0,t[-1],int(t[-1]*5)+1),t],8))
        p=f(a);s=dist(p)
        self.S=s[np.searchsorted(a,np.round(t,8))];self.L=s[-1]
        self.f=CubicSpline(s,p)
        self.tree=cKDTree(p);self.ss=s
    def near(self,x,y=None):
        return self.ss[self.tree.query([x,y] if y is not None else x)[1]]
    def __call__(self,s,d=0):
        return self.f(s)+np.asarray(d)[...,None]*self.N(s)
    def T(self,s):return unit(self.f(s,1))
    def N(self,s):return left(self.T(s))
    def bend(self,s):return np.sum(self.N(s)*self.f(s,2),axis=-1)
    def samples(self,step=1,s=0,e=None):
        if e is None:e=self.L
        return np.linspace(s,e,int(np.ceil(abs(e-s)/step))+1)
    def describe(self,step=18):
        from site_data import at
        s=self.samples(step)
        p=self(s);h=at(*p.T)
        print(self.name,round(self.L,2),'m')
        for t,q,g in zip(s,p,h):print('%5.1f  %6.1f %6.1f   %5.2f'%(t,*q,g))
# Sky Hall south gate, right curve, left hairpin, levee, R301 underpass,
# Shirahama line change, parking, then the east service strip.
main=Line('shirahama',[
 (-243,-454.0),(-224,-451.45),(-199.0,-447.42),(-166,-441.73),(-144,-438.11),(-133,-436.67),(-125,-436.97),(-118.4,-439.0),(-112.3,-443.0),(-107.7,-448.8),(-104.6,-456.45),(-97.3,-480.0),(-86.8,-513.0),(-81.6,-529.5),(-79.45,-535.0),(-76.0,-538.35),(-71.2,-539.95),(-66.3,-539.35),(-62.4,-536.65),(-60.55,-532.45),(-60.75,-527.5),(-65.2,-513.1),(-73.7,-485),(-82.4,-450),(-89.1,-422),(-95.2,-395),(-100.3,-363.5),(-106.35,-334.6),(-115.3,-297.0),(-125.7,-260.2),(-132.2,-235.9),(-137.0,-213.4),(-139.4,-193),(-139.98,-177.5),(-140.42,-153),(-141.32,-126),(-141.68,-94),(-141.07,-74),(-139.38,-54),(-136.85,-36.5),(-133.59,-16),(-132.7,-7),*arc(-128,-7,4.7,180,0,10)[1:],(-122.65,-21),(-121.0,-38),(-117.0,-48.7),(-111,-75.5),(-105.1,-102.25),(-100.2,-132),(-98.35,-140.6),(-95.6,-144),(-90.6,-145),(-66,-146.0),(-49,-146.5),(-44,-145.8),(-40.7,-142),(-39.1,-133.0),(-36.8,-116),(-32.7,-105.3),(-25.2,-97.7),(-12.2,-92.1),(-6.5,-87.7),(-3.7,-81.0),(-2.4,-69.0),(0.25,-38.0),court(59.0,-40),court(59,-32)
],last=[.054,1])
# Ring road around the old courts is travelled counter-clockwise.
ring=Line('oval',[court(x,y) for x,y in [ (30,-12),(30,11),(30,27),*arc(0,27,30,0,180,13)[1:],(-30,0),(-30,-27),*arc(0,-27,30,180,360,13)[1:],(30,-12)]],first=[.054,1],last=[.054,1])
river=Line('riverside',[court(59,32),court(59,39),(7.35,79),(9.0,88.5),(13,100),(15.5,114),(20.2,147),(25.5,176),br(27,-17)],first=[.054,1],last=bn)
north=Line('north_park',[br(38,18),(43,245),(49.2,273.4),(56,305),(65.6,339),(78.9,389),(84.75,412.6),(85.4,423.2),(84.0,437),(84.5,454.5),(83.3,472),(80.7,480.6),(75,488.4),(66.0,493.4),(37,505.8),(21.0,512.35),(16.3,513.2),(12.6,511.3),(9.6,506.6),(-6,475),(-21,439.0),(-35.6,397.6),(-48.2,356.7),(-51.1,345.6),(-54.25,340.1),(-60.6,337.3),(-63.2,332.6),(-65.4,309),(-66.7,288.0),(-65.4,269.6),br(-67.5,36)],first=bn,last=-bn)
# Station datum used for the existing approach, bridge and street furniture.
# Stations 74..120 are replaced in their entirety by the surveyed fork below.
# Keep the legs on their original stations so that no bridge anchors move.
ramp=Line('bank',[br(-84.5,36),(-80.05,260),(-77.64,270.5),(-77.31,275.5),(-78.6,280.6),(-80.7,287.6),(-82.2,294.2),(-82.1,309.5),(-82.2,320),(-82.85,327.6),(-83.65,332.5),(-85.65,335.9),(-89.2,337.3),(-92.4,335.65),(-93.25,332.2),(-92,328.9),(-89.35,322),(-90.4,316),(-92.8,307.5),(-97.1,289),(-103.6,266.8),(-109.0,242.4),(-111.45,229.7),(-111.2,224.7),(-108.1,221),(-103,219.25),br(-96,2.15)],first=bn,last=bd)
bridge=Line('toyota_ohashi',[br(-96),br(10),br(150),br(290),br(367.5),br(397)],first=bd,last=bd)
# Link to the next signal downstream of STOP, below the stadium footbridge.
runout=Line('stadium_exit',[br(397),[407.65,176.34],[424.10,177.40],[461.6,180.8],[498.3,185.2],[530.1,190.5],[604.4,207.7],[674.6,224.81]],first=bd)
# Vehicle nose at the school-side timing control. The clock and floodlight
# stand farther downstream. See solve_start.py for the photographic estimate.
walkway=main.near(-199.,-447.42)
start=walkway+.19-1.40
# All start control fixtures use the same transverse datum. The flag
# placement is approximate. WRC Sporting Regulations 2025, 48.2.2.
start_lane=1.49
start_beam=.50
start_flags=(3.27,-3.28)
start_cells=(3.11,-3.22)
# Quick Race offsets its initial reference node 1.50 m from the slot.
start_slot_offset=.03
start_ref=start-start_slot_offset-1.50
start_clock=(52.64,-3.041)
area_end=80.89
first_aid=90.16
# Red flags precede the eastbound 50 by about 27 m. The aerial marking is
# centred on u=178. See solve_finish.py and the original onboard recordings.
finish_u=151.0
finish=bridge.near(br(finish_u))
# bridge undercroft pad axes are parallel to the deck
hub=(-20.,0.)
roundabout=Line('donut',[br(x,y) for x,y in [(27,-17),(27,-10),(25.6,-3),(21.8,1.1),(15,3.4),(8,3.7),(-8,4.15),(-16,4.48),(-20,4.47),*arc(*hub,4.47,90,630,31)[1:],(-14,-4.44),(4,-3.8),(15,-3.7),(25,-3.4),(31.2,-1.4),(35.5,2.3),(37.7,8.5),(38,18)]],first=bn,last=bn)
# A 79 mm spectator view and a 205 mm-equivalent close-up give the
# same bearing from the paired barrels to the overhead height frame.
# This position is a fit to those bearings, not a surveyed control.
return_hub=(-70.42,2.16)
# The west lawn and the parking stripes bound a shared concrete throat.
# Retain the survey stations on the hillside and along the northern lane.
# The two lines are directions of travel on one apron, with no divider.
def join_lot(line,start_s,end_s,points,first,last):
    p=np.array([line(start_s) if start_s>0 else br(*points[0]),
                *[br(*uv) for uv in points[1:-1]],
                line(end_s) if end_s<line.L else br(*points[-1])])
    d=dist(p)
    arc=CubicSpline(start_s+(end_s-start_s)*d/d[-1],p,bc_type=((1,first),(1,last)))
    s=line.ss
    k=(s>=start_s)&(s<=end_s)
    q=line.f(s)
    q[k]=arc(s[k])
    line.f=CubicSpline(s,q)
    line.tree=cKDTree(q)
join_lot(north,558.,north.L,[None,(-73.47,89.),(-74.51,73.),(-74.94,63.),
        (-75.15,50.),(-75.15,36.)],north.T(558.),-bn)
join_lot(ramp,0.,29.1,[(-80.05,36.),(-80.10,44.),(-80.35,51.),
        (-80.98,56.6),(-82.04,60.85),None],bn,ramp.T(29.1))
turn=Line('pier_turn',[br(x,y) for x,y in [(-75.15,36),(-74.83,31),(-72.85,25.4),
    (-68.86,19.),(-64.37,12.2),(-62.35,7.15),(-61.92,2.16),
    *arc(*return_hub,8.5,0,-180,11)[1:],(-79.64,7.61),(-80.59,15.33),
    (-80.73,23.),(-80.15,31.),(-80.05,36.)]],first=-bn,last=bn)
# In the roof views, the car passes the back of the right-turn board before
# the oval exit. Two rows of the old 20.5 m courts separate the mouths.
entry=Line('oval_in',[court(x,y) for x,y in [(59,-32),(58.76,-27.42),(56.55,-23.46),(52,-21.24),(45,-21.0),(38.66,-20.87),(34.4,-19.74),(31.36,-16.9),(30.11,-12.46),(30,-6),(30,0)]],first=[.054,1],last=[.054,1])
exit=Line('oval_out',[court(x,y) for x,y in [(30,0),(30.06,8.97),(30.98,14.58),(33.81,18.53),(38.22,20.51),(45,20.84),(51.5,21.15),(55.9,23.03),(58.49,26.52),(59,32)]],first=[.054,1],last=[.054,1])
# Station limits of the sealed junction, at the rise and on the southbound
# road. The shown line is the handbrake reference, not a swept road profile.
bank_in,bank_out=74.,120.
def crest_line():
    # Confirmed plan: rise on the east, turn once, then follow the upper road
    # southwest. The two shorter spans at the crown retain the tight radius.
    def span(a,b,c,d,n):
        t=np.linspace(0.,1.,n+1)[:,None]
        return (1.-t)**3*a+3.*t*(1.-t)**2*b+3.*t**2*(1.-t)*c+t**3*d
    a=ramp(bank_in)
    b=ramp(bank_out)
    top=[-84.88,332.95]
    exit0=[-87.62,326.89]
    q=span(a,a+ramp.T(bank_in)*3.6,[-82.77,332.95],top,19)
    r=span(top,[-86.28,332.95],[-86.75,329.76],exit0,14)
    v=span(exit0,[-89.12,321.94],b-ramp.T(bank_out)*5.3,b,10)
    return Line('crest_turn',np.vstack([q,r[1:],v[1:]]),first=ramp.T(bank_in),last=ramp.T(bank_out))
summit=crest_line()
def stageparts():
    for line in [main,entry,ring,exit,river,roundabout,north,turn,ramp,bridge]:
        if line is ring:
            o=line.near(court(30,0))
            yield line,np.r_[line.samples(.35,o)[:-1],line.samples(.35,0,o)]
        elif line is ramp:
            yield ramp,ramp.samples(.35,0.,bank_in)
            yield summit,summit.samples(.14)
            yield ramp,ramp.samples(.35,bank_out)
        else:yield line,line.samples(.35,start if line is main else 0,finish if line is bridge else line.L)
def itinerary():
    p=[];labels=[]
    for line,s in stageparts():
        c=line(s,2.15 if line is bridge else 0)
        if p:assert np.linalg.norm(p[-1][-1]-c[0])<.25
        p.append(c);labels.extend([line.name]*len(c))
    p=np.vstack(p);return p,dist(p),np.array(labels)
if __name__=='__main__':
    p,s,lab=itinerary()
    for l,t in stageparts():
        k=abs(l.bend(t))
        print(l.name,round(s[lab==l.name][0],1),round(s[lab==l.name][-1],1),'min R',round(1/max(k),1),'at',np.round(l(t[k.argmax()]),1))

