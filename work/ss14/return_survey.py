"""SS14 return. Daylight and portrait photographs from the south lawn.
Fit the known drum width, barrier pitch, lamp diffusers and crest portal
independently of either side of the chute. The ends are estimates in metres.
"""
import numpy as np
from scipy.optimize import least_squares
from lawn_view import xyz,axes,points
from surfaces import br,inv,base_z
from pathlib import Path

def img(v,size,P):
    u,w,z,k,a,b,r=v
    right,up,look=axes(a,b,r)
    d=np.array(P)-np.r_[br(u,w),z]
    return np.array(size)*.5+np.c_[k*(d@right)/(d@look),-k*(d@up)/(d@look)]
def front(v):
    u,w,z,k,a,b,r=v
    p=u+(-70.42-u)*(-14.49-w)/(2.16-w)
    return [xyz(p-.7225,-14.49,.744),xyz(p+.7225,-14.49,.744),xyz(p,-14.49,0)]
wide=(1892,1373)
zoom=(1044,1402)
def camera(size):
    tele=size==zoom
    if tele:
        target=[[463,741],[396,741],[530,741],[499,531],[644,535],[494,383],[649,384],[242,456]]
        std=[4.,6.,6.,5.,5.,6.,6.,22.]
        pitch,top,bottom=300.,815.,977.
        init=[-64.,-35.,13.8,4250.,-.16,-.02,0.]
    else:
        target=[[863,638],[845,638],[881,638],[859,586],[902,586],[859,545],[902,545],[794,566]]
        std=[4.,5.,5.,9.,9.,9.,9.,16.]
        pitch,top,bottom=79.,655.,697.
        init=[-64.,-35.,13.85,1200.,-.12,-.05,0.]
    def residual(v):
        p=img(v,size,points())
        e=((p-target)/np.array(std)[:,None]).ravel()
        a,b,c=img(v,size,front(v))
        e=np.r_[e,(b[0]-a[0]-pitch)/(.041*pitch),(.5*(a[1]+b[1])-top)/((.018 if tele else .055)*pitch),(c[1]-bottom)/((.031 if tele else .075)*pitch)]
        if not tele:
            q=img(v,size,[xyz(x,y,z) for x,y in ((-83.76,-11.57),(-55.27,-2.4)) for z in (3.10,0.)])
            e=np.r_[e,((q-[[136,531],[140,693],[1408,534],[1410,651]])/[48.,18.]).ravel()]
        return np.r_[e,(v-init)/[2.6,2.4,.28,init[3]*.09,.12,.09,.03]]
    return least_squares(residual,init,loss='linear' if tele else 'soft_l1').x
def sight(v,size,x,y,guess):
    def err(pt):
        top,bot=img(v,size,[xyz(*pt,.744),xyz(*pt,0.)])
        return [top[0]-x,bot[1]-y]
    return least_squares(err,guess,bounds=([-97.,11.],[-48.,108.])).x
def view(size):
    from math import atan,degrees
    v=camera(size)
    eye=np.r_[br(*v[:2]),v[2]]
    look=axes(*v[-3:])[2]
    # Match the visible sightline over the near seats. The phone may be
    # lifted above eye height. Preserve the measured bearing to the drums.
    aim=eye+np.linalg.norm(points()[0]-eye)*look
    eye[2]+=.256 if size==wide else .191
    look=(aim-eye)/np.linalg.norm(aim-eye)
    fov=2*degrees(atan(size[1]/(2*v[3])))
    return ['venue_long' if size==zoom else 'venue_day',*eye.round(5),*(eye+50.*look).round(5),round(fov,4),4,.055]
if __name__=='__main__':
    for size in (zoom,wide):
        v=camera(size)
        print(size,v.round(3))
        print('refs',img(v,size,points()).round().astype(int).ravel(),'front',img(v,size,front(v)).round().astype(int).ravel())
        for u0,x,y in ((-88,387,720),(-64,819,750)) if size==zoom else ((-88,837,636),(-64,958,640)):
            print('tip from centre of end cap',x,y,[sight(v,size,x,y+i,[u0,48.]).round(2).tolist() for i in (-4,0,4)])
        for u0,x in ((-88,387),(-64,819)) if size==zoom else ((-88,837),(-64,958)):
            print('tip locus v u y(top) y(base) apparent ht')
            for w in (25,36,45,55,65,75):
                u=least_squares(lambda u:img(v,size,[xyz(u[0],w,0.)])[0,0]-x,[u0]).x[0]
                a,b=img(v,size,[xyz(u,w,.744),xyz(u,w,0.)])
                print(w,round(u,1),*np.rint([a[1],b[1],b[1]-a[1]]).astype(int))

