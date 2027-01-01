"""Register the two privately recorded replay views to the user's stage telemetry.
All work stays in the local project. Frame flow is a timing cue only.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
import cv2 as cv
import csv
from frames import driver_vids,vids
from surfaces import *
cv.setNumThreads(2)
out=Path('tmp/night_pass')
root=Path('../../../../..')
def laps():
    return sorted(p for p in root.glob('stage_corner_rally2_tarmac_balanced_20270101_*_58435.csv') if p.stat().st_size>8e6)
def telemetry(f):
    keys='time_s distance_m cg_x_m cg_y_m cg_z_m vx_mps vy_mps vz_mps speed_kmh forward_x forward_y forward_z up_x up_y up_z yaw_rate_rads pitch_rate_rads roll_rate_rads imu_z_noninertial_g road_grade_deg road_bank_right_up_deg FL_load_n FR_load_n RL_load_n RR_load_n RL_sideslip_mps RR_sideslip_mps throttle brake steering handbrake'.split()
    with f.open() as st:
        r=csv.reader(st);h=next(r);cols=[h.index(k) for k in keys]
        arr=np.array([[float(a[j] or 'nan') for j in cols] for a in r])
    return SimpleNamespace(**dict(zip(keys,arr.T)))
def flow(src,which,dt=3,target=None,mask_roi=None,width=672):
    v=cv.VideoCapture(str(src),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
    assert v.isOpened()
    mask=np.zeros((width*9//16,width),np.uint8)
    if mask_roi is None:mask_roi=(.14,.26,.86,.675) if which==0 else (.215,.198,.78,.369)
    x,y,r,b=mask_roi;mask[round(y*mask.shape[0]):round(b*mask.shape[0]),round(x*width):round(r*width)]=255
    previous=None
    gamma=np.uint8(np.sqrt(np.arange(256)/255.)*255)
    params=dict(maxLevel=3,winSize=(23,23),criteria=(3,18,.02))
    count=int(v.get(7));a=[]
    for j in range(count):
        if j%dt: v.grab();continue
        ok,f=v.read()
        if not ok:break
        curr=cv.LUT(cv.resize(cv.cvtColor(f,cv.COLOR_BGR2GRAY),(width,width*9//16),interpolation=cv.INTER_AREA),gamma)
        if previous is not None:
            p=cv.goodFeaturesToTrack(previous,180,.003,7,mask=mask,blockSize=4)
            if p is not None and len(p)>5:
                q,m,e=cv.calcOpticalFlowPyrLK(previous,curr,p,None,**params)
                good=(m.ravel()==1)&(e.ravel()<32.)
                if good.sum()>4:
                    z=q[good,0,:]-p[good,0,:]
                    a.append([(j-dt*.5)/60.,*np.median(z,axis=0),good.sum(),*np.percentile(z[:,0],[25,75])])
        previous=curr
    v.release()
    np.save(target or out/('owner_flow_%d.npy'%which),np.array(a))
def fit(which):
    a=np.load(out/('owner_flow_%d.npy'%which))
    for f in laps():
        h=telemetry(f)
        t=h.time_s
        x=a[:,0];y=a[:,1]
        k=(x>3)&(x<142)
        v=gaussian_filter1d(np.clip(y,-19,19),1.6)
        def val(d,a=1.,k=k):
            b=np.interp(t,a*x+d,v)
            q=(t>a*x[k][0]+d)&(t<a*x[k][-1]+d)
            return np.corrcoef(b[q],h.yaw_rate_rads[q])[0,1]
        scores=[(abs(val(d)),d) for d in np.arange(-7.,23.,.12)]
        peak,d=max(scores)
        res=minimize(lambda z:-abs(val(*z)),[d,1.],method='Nelder-Mead',options={'xatol':.00001})
        print(which,f.stem.split('_')[-2],'correlation %.3f'%(-res.fun),res.x.round(5))
        if '175707' in f.name:
            for start in (1,35,70,100,120):
                local=(x>=start)&(x<=min(144,start+28))
                for s in [1.]:
                    quality,lag=max((abs(val(u,s,local)),u) for u in np.arange(res.x[0]-1.8,res.x[0]+1.8,.02))
                    print('  ',start,round(lag,3),round(quality,3))
if __name__=='__main__':
    for i,p in enumerate(driver_vids):
        dst=out/('owner_flow_%d.npy'%i)
        if not dst.exists():flow(p,i)
        fit(i)

