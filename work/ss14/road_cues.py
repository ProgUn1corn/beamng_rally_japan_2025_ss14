"""Cross-check repeatable camera cues in roof footage. Pixel motion is NOT a height survey."""
from driver_reference import cv, out, vids
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
from stations import anchors,places,measure
from scipy.interpolate import PchipInterpolator
views=[1,3,5,6]
def capture(idx):
    cap=cv.VideoCapture(vids[idx],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
    fps=cap.get(5)
    w=864;h=486
    # Far reference and barrier lines above the bonnet. Do not track overlays or wipers.
    y0,y1,cx,cy={1:(83,292,.585,.469),3:(58,249,.50,.36),5:(58,242,.479,.401),6:(66,263,.566,.421)}[idx]
    mask=np.zeros((h,w),np.uint8);mask[y0:y1,98:828]=255
    mask[:145,:259]=0
    lut=np.uint8(np.sqrt(np.arange(256)/255.)*255)
    a=[];prev=None
    step=2
    params=dict(maxLevel=3,winSize=(23,23),criteria=(3,21,.023))
    cap.set(1,round(14*fps))
    for it in range(round(fps*14),round(fps*123)):
        if it%step:cap.grab();continue
        ok,fr=cap.read()
        if not ok:break
        f=cv.LUT(cv.resize(cv.cvtColor(fr,cv.COLOR_BGR2GRAY),(w,h),interpolation=cv.INTER_AREA),lut)
        if prev is not None:
            pts=cv.goodFeaturesToTrack(prev,240,.002,8,mask=mask,blockSize=4)
            if pts is not None and len(pts)>5:
                q,m,e=cv.calcOpticalFlowPyrLK(prev,f,pts,None,**params)
                good=(m.ravel()==1)&(e.ravel()<29)
                if good.sum()>6:
                    p=pts[good,0,:];u=q[good,0,:]-p
                    x=(p[:,0]-cx*w)/w;y=(p[:,1]-cy*h)/h
                    # Differences across the width account for some roll.
                    X=np.c_[np.ones(len(p)),x,y]
                    weights=1./(1.+(y/.151)**2+.6*(x/.31)**2)
                    beta=np.zeros((3,2))
                    for k in range(4):
                        wt=weights if not k else weights/np.sqrt(1.+np.sum(((u-X@beta)/[3.4,1.2])**2,axis=1))
                        beta=np.linalg.solve((X.T*wt)@X+np.diag([1e-7,.002,.045]),(X.T*wt)@u)
                    resid=u-X@beta
                    a.append([(it-step*.5)/fps,*beta[0,:],beta[1,1],beta[2,1],np.median(abs(resid[:,1])),len(p),np.sum(wt)])
        prev=f
    cap.release()
    np.save(out/f'onboard_motion_{idx}.npy',np.asarray(a))
    print('motion',idx,len(a),flush=True)
def curve(idx):
    a=np.load(out/f'onboard_motion_{idx}.npy')
    t=np.arange(14.,123.,1./60)
    v=(a[:,-1]>3.)&(a[:,5]<10)&(np.abs(a[:,2])<19.)
    x,y,roll,count=[np.interp(t,a[v,0],a[v,k]) for k in [1,2,3,-1]]
    # Remove the long component due to steering. A cue needs neighbours in
    # more than one car to be useful; braking and kerb strikes can imitate it.
    high=lambda z:gaussian_filter1d(z,2.5)-gaussian_filter1d(z,10.)
    raw=high(y)
    return t,raw,gaussian_filter1d(x,3),high(roll),count
def signals():
    q,d,near,ff=measure()
    labels=np.array(anchors)
    marks=[]
    coords=np.arange(17.,120.,.025)
    for col,idx in enumerate(views):
        t,y,x,roll,k=curve(idx)
        u=np.interp(coords,labels[:,0],labels[:,col])
        v=np.interp(u,t,gaussian_filter1d(abs(y),4.))
        marks.append(v)
    j=np.array(marks).T;med=np.median(j,axis=1)
    for a,b in [(18.,34.),(34.,45.),(45.,70.),(70.,76.),(82.,91.),(91.,108.),(108.,120.)]:
        z=np.flatnonzero((coords>=a)&(coords<b));m=z[find_peaks(med[z],distance=24,prominence=.08)[0]]
        best=np.sort(m[np.argsort(-med[m])[:7]])
        print('region',a,b,'common',[(round(float(coords[i]),2),round(float(med[i]),2)) for i in best])
if __name__=='__main__':
    for k in views:
        if not (out/f'onboard_motion_{k}.npy').exists():capture(k)
    signals()

