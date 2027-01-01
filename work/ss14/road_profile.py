"""Longitudinal collision profiles from the in-game vertical rays.
Use a metre of each individual trace, then report the corresponding location
on the 3-D reference line. The metric includes intentional changes of grade.
"""
import json
import numpy as np
from pathlib import Path
from qa_summary import read,q

def exit_comparison():
    """Compare both BeamNG surfaces on the same centreline at 12.5 cm spacing.
    Heights come from vertical game probes, independent of the car or replay.
    """
    from surfaces import roundabout
    from elev import from_gsi
    from stations import clocks,places
    sources=[q/name for name in ('fixed_comparison.json','fixed_old.json','fixed_new.json')]
    if not all(p.exists() for p in sources):return None
    pts,old,new=(np.array(read(p)) for p in sources)
    assert len(pts)==len(old)==len(new)
    # The first span covers the exit. Three offsets were measured at each
    # station. Use the actual centre for the graph, and both sides for lean.
    s=np.arange(146.,172.01,.125)
    idx=3*np.rint((s-140.)/.125).astype(int)+1
    xy=pts[idx,:2]
    if not np.allclose(xy,roundabout(s),atol=.0001,rtol=0.):return None
    if np.max(abs(new[idx]-roundabout.z(s)))>.004:return None
    grid=np.linspace(-1.,1.,5)
    cells=xy[:,None,None,:]+np.stack(np.meshgrid(grid,grid),axis=-1)[None]
    terrain=np.nanmedian(from_gsi(cells),axis=(1,2))
    if not np.all(np.isfinite(terrain)):return None
    # Interpolate between the two bridge landmarks. The camera alignment is
    # for orientation, with no attempt to infer height from pitch or slip.
    t=clocks()
    a,b=[places[i][1] for i in (23,24)]
    cameras=t[23]+(s-a)[:,None]*(t[24]-t[23])/(b-a)
    def relative(z):return (z-z[0])*100.
    drop=new[idx]
    grade=np.gradient(drop,s)*100.
    cross=(new[idx+1]-new[idx-1])/1.64*100.
    rows=np.c_[s-s[0],s,relative(old[idx]),relative(drop),relative(terrain),grade,cross]
    return dict(points=rows.round(4).tolist(),cameras=cameras.round(4).tolist())

def data():
    if not (q/'road_test.json').is_file():return None
    pts=np.array(read(q/'test_points.json'))
    dz=np.array(read(q/'road_test.json'))
    tags=read('ray_labels.json')
    assert len(pts)==len(dz)==len(tags)
    off=np.array([v[1] for v in tags])
    strips=[]; all_values=[]
    centre=pts[off==0.]
    ds=np.linalg.norm(np.diff(centre,axis=0),axis=1)
    stations=np.r_[0.,np.cumsum(ds)]
    for lateral in (1.12,0.,-1.12):
        sel=off==lateral
        p=pts[sel].copy()
        p[:,2]+=dz[sel]
        assert len(p)==len(centre)
        keep=np.r_[True,np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)>1.e-3]
        p=p[keep]
        s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
        assert np.all(np.diff(s)>1.e-3) and np.diff(s).max()<.5
        z=p[:,2]
        v0,v1=np.interp(s-.5,s,z),np.interp(s+.5,s,z)
        good=(s>=.5)&(s+.5<=s[-1])
        value=(z-(v0+v1)/2)*1000
        all_values.extend(value[good].tolist())
        table=np.c_[stations[keep],z*1000,(v1-v0)*100,value]
        strips.append(table[good].round(4).tolist())
    errors=np.abs(all_values)
    from surfaces import main,north,river,roundabout
    rises=[]
    road_tags=[entry for entry in tags if not entry[1]]
    for line,a,b,caption,sec,landmark in [
        (main,982.2,989.2,'南场短起伏',36,9),
        (north,143.6,161.4,'北场直道起伏',92,25),
        (roundabout,146.,172.,'绕桶出口',86,24),
        (river,83.2,101.,'沿河窄路',72,19)]:
        sample=np.array([[v[2],s,point[2]+delta] for v,s,point,delta in zip(road_tags,stations,centre,dz[off==0.]) if v[0]==line.name])
        assert len(sample)>1 and np.all(np.diff(sample[:,0])>0)
        lo,hi=np.interp([a,b],sample[:,0],sample[:,1])
        z0,z1=np.interp([a,b],sample[:,0],sample[:,2])
        rises.append(dict(name=caption,clock=sec,landmark=landmark,start=round(float(lo),2),end=round(float(hi),2),rise=round(float(z1-z0),4)))
    return dict(rises=rises,strips=strips,n=len(errors),
                p99=round(float(np.percentile(errors,99)),3),maximum=round(float(errors.max()),3))
if __name__=='__main__':
    series=data()
    print({k:v for k,v in series.items() if k!='strips'})
    for strip in series['strips']:
        print('Spacing',np.percentile(np.diff(np.array(strip)[:,0]),[0,50,100]))
        print('Toe and crest',min(strip,key=lambda x:x[3]),max(strip,key=lambda x:x[3]))

