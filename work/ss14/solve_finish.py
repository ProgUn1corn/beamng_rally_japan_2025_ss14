"""Video estimate of red board chainage relative to the painted 50.
Estimate passage instants from sign spans and from the vertical footprint
of the digits. Extrapolation is approximate. Road paint, capture cadence,
lens distortion and acceleration all contribute to the uncertainty.
"""
from photo_finish import *
import json
def fit(x,y):
    a,b=theilslopes(np.array(y),np.array(x))[:2]
    return -b/a
def sign_passing(observations,k,l):
    cx,cy,*ts=lens[k]
    tt=[];ss=[]
    for t,c in observations:
        ranked=[]
        for x,y,w,h,s in c:
            if x>=cx or y<cy-134: continue
            for x1,y1,w1,h1,s1 in c:
                dx=x1-x
                if x1<cx or y1<cy-134 or dx<214 or dx>1270:continue
                if abs(y1-y)>.114*dx or abs((x1+x)/2-cx)>dx*.356:continue
                if max(h,h1)>dx*.287 or min(w,w1)<dx*.044:continue
                err=abs(np.log(h/h1))+.56*abs(np.log(w/w1))+.65*abs((x+x1-2*cx)/dx)+abs(np.log(dx/(w+w1)*.25))
                ranked.append((err,dx))
        if not ranked:continue
        # The yellow boards are larger than their bright reflections on
        # the parapet. Use the outer pair in that case.
        dx=max(q[1] for q in ranked) if l==0 else min(ranked)[1]
        if dx>(299 if l==0 else 245):
            tt.append(t);ss.append(1./dx)
    if len(tt)<4:return np.nan,0
    return fit(tt,ss),len(tt)
def paint_passing(observations,k):
    cx,cy,*ts=lens[k]
    tt=[];hh=[]
    for t,c in observations:
        use=[(h,s) for x,y,w,h,s in c if cx-27<x<cx+110 and cy+28<y<cy+236 and w>14 and h>16 and h<184 and s>250 and w/h<2.1]
        if not use:continue
        # Apparent length of a marking on a flat road is proportional to
        # inverse distance squared, away from the camera near plane.
        tt.append(t);hh.append(1./np.sqrt(max(use)[0]))
    if len(tt)<5:return np.nan,0
    return fit(tt,hh),len(tt)
def solve():
    a=json.loads(Path('timing_objects.json').read_text())
    for k0,objs in a.items():
        k=int(k0)
        (y,ny),(r,nr)=tuple(sign_passing(obj,k,l) for l,obj in enumerate(objs[:2]))
        t,nt=paint_passing(objs[-1],k)
        speed=100./(r-y)
        print(k,'frames',ny,nr,nt,'time',np.round([y,r,t],3),'avg km/h',round(speed*3.6,2),'est 50 ahead',round(speed*(t-r),2),'est FF station',round(178.-speed*(t-r),2))
if __name__=='__main__':solve()
