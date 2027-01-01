"""Relative depth of the double drum and front barrier rail.
Pixel pick points on local previews of 7R_08080, 8083, 8170, 8296. Centre and
span of the lids, position and height of the upstream portal, mean barrier
pitch and the occluding front edge are independent constraints. Use mounted
camera priors and treat the fitted separation as an estimate only.
"""
import numpy as np
from scipy.optimize import least_squares
from field_views import points
from surfaces import br,bd,bn,inv,base_z
from pathlib import Path
# f_eq, lid xy, width, archLxy, archRxy, lintelY, pitch, top, bottom or zero, yaw
screens=np.array([
[79,371,421,78,403,310,488,310,223,172,455,545,-.055],
[225,444,493,216,479,182,715,184,0,490,593,0,-.128],
[150,799,489,149,818,256,980,256,0,328,582,751,-.172],
[205,546,624,206,634,315,855,315,94,449,751,0,-.137]])
G=points()[3:7]
def residual(free,W,B,locked=False,detail=False):
    u,v,wall=free[:3]
    q=br(u,v)
    D=np.r_[q,base_z(q)+.823]
    P=np.r_[D[None,:]-np.r_[bd*B,0.],D[None,:],D[None,:]+np.r_[bd*B,0.],G]
    args=free[3:].reshape(-1,6);err=[]
    for ii,(shot,(x,y,z,a,b,k)) in enumerate(zip(screens,args)):
        f,px,py,span,lx,ly,rx,ry,top,pitch,y0,y1,ang=shot
        f*=1250/36*k
        origin=np.array([x,y,z])
        look=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)])
        side=np.array([np.cos(a),-np.sin(a),0.])
        up=np.cross(side,look)
        def project(pts):
            d=pts-origin
            return np.stack([625+f*(d@side)/(d@look),416.5-f*(d@up)/(d@look)],-1)
        p=project(P)
        # Evaluate pitch at the barrier directly in front of the camera.
        r=inv(origin[:2]);cw=br(r[0]+(wall-r[1])*(look[:2]@bd)/(look[:2]@bn),wall)
        wt=np.r_[cw,base_z(cw)+.744]
        a1,a2,foot=project(np.array([wt-np.r_[bd*.5*W,0.],wt+np.r_[bd*.5*W,0.],wt-[0.,0.,.744]]))
        bar=a2[0]-a1[0];p1=(a1[1]+a2[1])*.5
        if detail:print(int(shot[0]),'cam',np.round(origin,2),'scale',round(k,3),'barrels',np.round(p[1],1),'width %.2f vs %d'%(p[2,0]-p[0,0],span),'block pitch %.1f vs %d'%(bar,pitch),'top y %.1f vs %d'%(p1,y0))
        err.extend([(x+64.25)/1.7,(y-176.8)/2.3,(z-14.0)/.32,(a-ang)/.11,b/.06,(k-1.)/.041])
        err.extend([(p[1,0]-px)/4.,(p[1,1]-py)/(py*.0+max(6,span*.085)),(p[2,0]-p[0,0]-span)/(span*.028)])
        err.extend(((p[3:5]-[[lx,ly],[rx,ry]])/max(6.,span*.061)).ravel())
        if top:err.append((np.mean(p[5:7,1])-top)/max(7.,span*.07))
        err.extend([(bar-pitch)/(pitch*.035),(p1-y0)/(pitch*.068)])
        if y1:err.append((foot[1]-y1)/(pitch*.058))
    if locked:err.extend([(u+70.42)/.008,(v-2.16)/.008,(wall+10.68)/.008])
    return np.array(err)
def fit(W,B,locked=False,verbose=False):
    x0=np.r_[-70.42,2.16,-10.68,np.array([[-64.25,176.8,14.,s[-1],-.014,1.] for s in screens]).ravel()]
    fit=least_squares(residual,x0,args=(W,B,locked),loss='soft_l1',max_nfev=110)
    print('width',W,'barrel dia',B,'locked' if locked else 'fit',np.round(fit.x[:3],2),'gap',round(fit.x[1]-fit.x[2],2),'error',round(np.sqrt(np.mean(fit.fun**2)),3))
    if verbose:residual(fit.x,W,B,detail=True)
if __name__=='__main__':
    fit(1.35,.594,True,True)
    fit(1.445,.594,False,True)
    for size in [(1.35,.55),(1.40,.58),(1.48,.58),(1.50,.59),(1.48,.565),(1.55,.56)]:
        fit(*size)

