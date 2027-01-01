"""Relative placement of the two balloon lights as seen from the grass.
Each image has its own viewing angles. Solve only for an approximate mast
position, not for the bridge height or the location of the timing course.
"""
import numpy as np
from scipy.optimize import least_squares
from field_views import points
from surfaces import br,bd,bn,base_z,inv
from ohashi import on
def xyz(u,v,z):
    p=br(u,v)
    return np.r_[p,base_z(p)+z]
def axes(a,b,r=0.):
    side=np.r_[bd,0.]*np.cos(a)-np.r_[bn,0.]*np.sin(a)
    look=np.r_[bd*np.sin(a)+bn*np.cos(a),0.]*np.cos(b)+np.array([0.,0.,np.sin(b)])
    up=np.cross(side,look)
    return side*np.cos(r)+up*np.sin(r),up*np.cos(r)-side*np.sin(r),look
def project(v,j,P):
    u,w,z,k=v[:4]
    right,up,look=axes(*v[8+3*j:11+3*j])
    d=np.array(P)-np.r_[br(u,w),z]
    return np.c_[425+k*(d@right)/(d@look),239-k*(d@up)/(d@look)]
# Barrel centre, span, barrier pitch, barrier y, left diffuser, right diffuser, floor y
marks=[
    (304,383,22,52,396,-102,312,613,322,389),
    (415,378,22,51,389,8,305,736,328,399),
    (495,369,21,50,384,105,301,833,314,389)]
post=points()[:3]
initial=np.array([-63.74,-35.4,13.83,695.,-88.,-7.7,-54.7,-6.25,
          -.04,.175,0.,-.165,.16,0.,-.28,.155,0.])
def residual(v,old=False,examine=False):
    u,w,z,k,lx,ly,rx,ry=v[:8]
    err=[(u+63.74)/3.,(w+35.4)/2.7,(z-13.84)/.215,(k-695)/96.,(lx+88)/5.,(ly+7.7)/3.6,(rx+54.7)/4.,(ry+6.25)/4.6]
    if old:err.extend([(lx+94.15)*35,(ly+7.76)*35,(rx+51.73)*35,(ry+7.12)*35])
    lamps=np.array([xyz(lx,ly,3.10),xyz(rx,ry,3.10),xyz(rx,ry,0.),xyz(lx,ly,0.)])
    for j,(px,py,span,pitch,top,ax,ay,bx,by,base) in enumerate(marks):
        cen=project(v,j,post)
        a,b,foot,left_foot=project(v,j,lamps)
        # Intersect the bearing to the drums with the front row.
        p=u+(-70.42-u)*(-14.49-w)/(2.16-w)
        t,s=project(v,j,[xyz(p-.7225,-14.49,.744),xyz(p+.7225,-14.49,.744)])
        err.extend([(cen[0,0]-px)/3.,(cen[0,1]-py)/3.,(cen[2,0]-cen[1,0]-span)/2.,
                     (s[0]-t[0]-pitch)/4.5,(.5*(t[1]+s[1])-top)/5.,v[10+3*j]/.028])
        err.extend(((b-[bx,by])/6.).tolist())
        if j:err.extend(((a-[ax,ay])/6.).tolist())
        err.extend([(foot[1]-base)/5.])
        if j==2:err.append((left_foot[1]-391)/5.)
        if examine:print('predicted centres',j,np.round(np.r_[cen[0],a,b,foot,left_foot,(s+t)*.5,s[0]-t[0]]).astype(int))
    return np.array(err)
def fit(old=False):
    r=least_squares(residual,initial,args=(old,),loss='soft_l1',bounds=([-77,-47,13.36,420,-97,-15,-59,-16]+[-1,-.1,-.11]*3,[-57,-26,14.55,1024,-82,1,-51,2]+[1,.41,.11]*3))
    return r.x
def report(v):
    print('camera UV, z and focal, diffusers UV, angles',v.round(3))
    residual(v,examine=True)
    print('camera',br(*v[:2]).round(3),'vfov',2*np.degrees(np.arctan(239/v[3])))
    import json
    pts=np.array([p[1:4] for p in json.load(open('block_layout.json')) if p[0].startswith('return_wall_')])
    for j in range(3):
        wall=project(v,j,pts)
        print('wall extents',j,np.round([wall[:,0].min(),wall[:,0].max(),wall[:,1].max()]))
    print('pier',project(v,0,[on(-50.36,-8.,-1.91),on(-50.36,8.,-1.91)]).round(1))
def views():
    v=fit()
    eye=np.r_[br(*v[:2]),v[2]]
    fov=round(2*np.degrees(np.arctan(239/v[3])),4)
    for j,tag in enumerate(('fit_pier','fit_lawn','fit_wide')):
        side,up,aim=axes(*v[8+3*j:11+3*j])
        yield [tag,*eye.round(5),*(eye+40.*aim).round(5),fov,2,.5]
if __name__=='__main__':
    report(fit(True))
    report(fit())

