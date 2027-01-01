"""Read the old replay's real hub XYs over the installed QA candidate.
Playback pins the chassis to the old drive. Only the ray hits are from the new map.
"""
from driver_reference import telemetry,laps,driver_vids,cv
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import interp1d
from stations import places
from surfaces import inv
import json

q=Path('../../../../../../temp/ss14_qa/current')
def recorded():
    return telemetry(next(f for f in laps() if '175707' in f.name))

# Local seconds in the two recordings, registered using rotation in the image.
offsets=(8.88,6.95)
def positions():
    h=recorded()
    p=np.stack([h.cg_x_m,h.cg_y_m,h.cg_z_m-.47],-1)
    f=np.stack([h.forward_x,h.forward_y],-1)
    result=[]
    for i,(l,s,d,_,_,_) in enumerate(places):
        target=l.P(s,d)
        ds=np.linalg.norm(target-p,axis=1)
        rot=l.T(s)
        # Select one visit, to avoid confusing entry and exit on a lap,
        # the two passes at the drum, and the bridge above the yard.
        t=h.time_s-offsets[0]
        lo,hi={13:(52,57),20:(76,78.45),21:(78,80.6),22:(80.8,83.5),
               23:(84,87),24:(87,89.8),31:(113,117),34:(121.4,123.4)}.get(i,(3.4,156.))
        ix=np.flatnonzero((t>=lo)&(t<=hi))
        k=ix[np.argmin((ds+3.25*(1.-f@rot))[ix])]
        result.append(np.round(h.time_s[k]-np.array(offsets),3))
    stamps=np.array(result)
    assert np.all(np.diff(stamps,axis=0)>.05),stamps
    for j,p in enumerate(driver_vids):
        v=cv.VideoCapture(p)
        assert v.isOpened() and stamps[-1,j]+.3<v.get(7)/v.get(5),p
        v.release()
    return stamps

def read():
    a=np.array(json.loads((q/'ss14_trace.json').read_text()))
    # First frames can still be the freeroam spawn. Check both axle lengths.
    b=a[:,8:].reshape(-1,4,4)
    f=a[:,5:7].copy()
    f/=np.linalg.norm(f,axis=1)[:,None]
    r=np.stack((f[:,1],-f[:,0]),-1)
    xy=b[:,:,:2]
    wheelbase=np.sum((xy[:,0]+xy[:,1]-xy[:,2]-xy[:,3])*.5*f,axis=1)
    keep=(a[:,0]>.2)&(wheelbase>2.44)&(wheelbase<2.62)
    assert np.all(keep[a[:,0]>4])
    a,b,f,r,xy=[z[keep] for z in (a,b,f,r,xy)]
    rel=xy-np.mean(xy,axis=1,keepdims=True)
    assert np.all(np.sign((rel*r[:,None,:]).sum(2))==[1,-1,1,-1])
    h=recorded()
    path=np.stack((h.cg_x_m,h.cg_y_m),axis=1)
    sample=interp1d(h.time_s,path,axis=0,fill_value='extrapolate')
    centre=xy.mean(1)
    # Fit CG offset from the four-wheel centre and clock together.
    t=a[:,0]
    def err(x):
        lag,k,d=x
        return (sample(t+lag)-(centre+f*k+r*d)).ravel()
    fit=least_squares(err,[3.65,.17,0.],loss='soft_l1',f_scale=.055)
    delta=fit.x[0]
    time=t+delta
    # Same four-hub construction as the stage CSV, in FR FL RR RL order.
    z=b[:,:,3]
    hits=np.dstack((xy,z))
    along=hits[:,0]+hits[:,1]-hits[:,2]-hits[:,3]
    across=hits[:,0]+hits[:,2]-hits[:,1]-hits[:,3]
    normal=np.cross(across,along)
    def slope(ax):
        return np.rad2deg(np.arctan(-(normal[:,:2]*ax).sum(1)/normal[:,2]))
    grade=slope(f)
    bank=slope(r)
    return dict(t=time,lag=delta,fit=fit,xy=xy,centre=centre,v=h,
                grade=grade,bank=bank,hits=hits,new_z=z.mean(1))
def report():
    result=read()
    fit=result['fit']
    err=np.linalg.norm(fit.fun.reshape(-1,2),axis=1)
    print('Clock s, CG longitudinal and right offsets m',fit.x.round(6),'XY residual m median,p95,max',np.percentile(err,[50,95,100]).round(4))
    h=result['v'];t=result['t'];u=t-offsets[0]
    cg=result['centre']
    print('samples',len(t),'s',t[0],t[-1])
    for a,b in [(6.,35.),(38.,50.),(70.,76.),(76.,85.4),(85.5,89.5),(89.5,112.),(112.,118.),(128.6,137.)]:
        ix=np.flatnonzero((u>=a)&(u<b))
        z=result['new_z'][ix]
        k0=ix[0];k1=ix[-1]
        print(a,b,'Z drop',round(float(z[0]-z[-1]),3),'grades, bank (deg)',np.round(np.percentile(result['grade'][ix],[0,100]),2),np.round(np.percentile(result['bank'][ix],[0,100]),2))
    oldpad=lambda p:11.76-.00675*p[...,0]+.0018*p[...,1]
    uv=inv(cg)
    old=oldpad(uv)
    print('Video 1, bridge UV, new, old plane, grade and bank deg')
    for sec in [85.5,86,87,87.25,87.5,87.75,88.,88.25,88.5,88.75,89.]:
        k=np.argmin(abs(u-sec))
        print(sec,uv[k].round(2),np.round([result['new_z'][k],old[k],result['grade'][k],result['bank'][k]],3))
    for arg in [(87.25,88.38),(87.25,88.50),(87.5,88.5),(87.,88.5)]:
        i,j=[np.argmin(abs(u-sec)) for sec in arg]
        s=np.linalg.norm(np.diff(cg[i:j+1],axis=0),axis=1).sum()
        print('drop',arg,'path',round(float(s),3),'old',round(old[i]-old[j],3),'new',round(result['new_z'][i]-result['new_z'][j],3))
    print('Camera 1',positions()[:,0])
def exit_profile():
    """Compare the old plane and the new ray samples at the same hub XY.
    The last rear/front samples stop before the old lane blend starts.
    """
    from elev import from_gsi
    result=read()
    h=result['v']
    tc=result['t']-offsets[0]
    a,b=(int(np.argmin(abs(tc-t))) for t in [87.25,88.50])
    sl=slice(a,b+1)
    p=result['centre'][sl]
    assert np.max(inv(result['xy'][sl])[...,1])<26.
    distance=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    f=np.gradient(p,axis=0)
    f/=np.linalg.norm(f,axis=1)[:,None]
    lat=np.stack((f[:,1],-f[:,0]),axis=1)
    grid=np.linspace(-1.,1.,5)
    cells=p[:,None,None]+f[:,None,None]*grid[None,:,None,None]+lat[:,None,None]*grid[None,None,:,None]
    dem=np.nanmedian(from_gsi(cells),axis=(1,2))
    if not np.all(np.isfinite(dem)):return None
    u,v=inv(p).T
    old=11.76-.00675*u+.0018*v
    new=result['new_z'][sl]
    def cm(curve):return (curve-curve[0])*100.
    rows=np.c_[distance,tc[sl],cm(old),cm(new),cm(dem),result['grade'][sl],result['bank'][sl],
               np.interp(result['t'][sl],h.time_s,h.speed_kmh)]
    return dict(points=rows.round(4).tolist(),offset=round(offsets[0]-offsets[1],4))

def ambience_passes():
    records=json.loads((q/'ss14_audio_marks.json').read_text())
    zones=json.loads((q/'night_dark.json').read_text())['zones']
    times=np.array([o['t'] for o in records])
    camera=np.array([o['pos'] for o in records])
    for name,zone in zones.items():
        x=np.array(zone['axis'])
        frame=np.array([x,[-x[1],x[0],0.],[0.,0.,1.]])
        local=(camera-zone['position'])@frame.T
        margins=np.array(zone['scale'])*.5-np.abs(local)
        in_box=np.all(margins>=0.,axis=1)
        crossings=np.flatnonzero(in_box[1:]!=in_box[:-1])+1
        groups=np.split(np.arange(len(times)),crossings)
        print(name,zone['track'],'replay time s, listener z m, min z clearance m')
        for ix in groups:
            if not in_box[ix[0]]:continue
            print(np.round(times[ix[[0,-1]]],2),[round(v,2) for v in (camera[ix,2].min(),camera[ix,2].max(),margins[ix,2].min())])
        above=(margins[:,:2]>=0.).all(1)&(local[:,2]>zone['scale'][2]*.5)
        if above.any():print('above road outside box',np.round([times[above].min(),times[above].max(),-margins[above,2].max()],2))

if __name__=='__main__':
    report()
    if (q/'ss14_audio_marks.json').exists():ambience_passes()
