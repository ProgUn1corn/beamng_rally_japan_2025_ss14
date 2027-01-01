"""Render one recorded verification drive in the isolated profile.
Recordings, vehicle physics and level files are untouched by this step.
"""
from measured import *
import argparse,shutil
from stations import places
from scipy.interpolate import CubicSpline

def rig(tag,fps):
    h=read(tag)
    times=h['time']
    # Wait for initial settling. Keep the original speed, pitch and roll.
    t0=max(times[0],min(.65,times[np.argmax(h['speed']>3.)]-.35))
    t=t0+np.arange(int((times[-1]-t0)*fps))/fps
    def lerp(x):
        return CubicSpline(times,x,axis=0)(t)
    def vec(k):
        return np.stack([h[k+i] for i in 'XYZ'],axis=-1)
    d=unit(lerp(vec('dir')))
    up=lerp(vec('up'))
    up=unit(up-(d*up).sum(-1)[:,None]*d)
    p=lerp(h['p'])+.59*d+1.33*up
    pitch=np.deg2rad(5.35)
    arr=np.c_[p,np.cos(pitch)*d-np.sin(pitch)*up,np.sin(pitch)*d+np.cos(pitch)*up]
    assert np.all(np.isfinite(arr)) and np.max(np.linalg.norm(np.diff(p,axis=0),axis=1))<57./fps
    return arr,t,lerp(h['speed'])

def markers(p,fps):
    # Use the first pass through a neighbourhood. This preserves the return
    # lap on the oval and on the drum even when the exact lines differ.
    markers=[0]
    for i,(l,s,d,*_) in enumerate(places[1:],1):
        v=l.P(s,d)+np.array([0.,0.,1.55])
        a=np.linalg.norm(p-v,axis=1)
        k=markers[-1]+int(.38*fps)
        ix=np.flatnonzero(a[k:]<5.)
        j=k+int(ix[0] if len(ix) else a[k:].argmin())
        idx=j+np.argmin(a[j:j+int(fps*2.22)])
        assert a[idx]<6.,(i,idx/fps,a[idx])
        markers.append(int(idx))
    return markers

def setup(opt):
    fps=opt.fps
    a,t,v=rig(opt.tag,fps)
    keys=markers(a[:,:3],fps)
    leaf='ss14_motion'
    settle={}
    if opt.trial:
        leaf='motion_test'
        indices=[]
        for i,offset,length in [(0,0,10),(3,-6,36),(21,14,36),(32,0,35),(39,0,24),(41,-12,12)]:
            settle[str(len(indices)+1)]=True
            indices.extend(range(min(keys[i]+offset,len(t)-length),min(keys[i]+offset,len(t)-length)+length))
        a=a[indices]
    if opt.sample:
        leaf='test_roof_points'
        a=a[keys]
        settle={str(i+1):True for i in range(len(keys))}
    if opt.part:
        leaf='test_fill'
        ids=[int(i) for i in opt.part.split(',')]
        a=a[ids]
        settle={str(i+1):True for i in range(len(ids))}
    full=leaf=='ss14_motion'
    print('Frames',len(a),'FPS',fps,'duration',round(len(a)/fps,2),'time offset',round(t[0],2),'Vmax',round(v.max(),1))
    print('Markers',np.around(np.array(keys)/fps,2).tolist())
    cfg=dict(folder=leaf,ss=opt.ss,interval=opt.interval,fov=opt.fov,views=a.round(7).tolist(),settle=settle)
    cfg['offset']=opt.first
    if opt.first or opt.end:
        assert full and 0<=opt.first<(opt.end or len(a))<=len(a)
        cfg['views']=cfg['views'][opt.first:opt.end or None]
        print('Segment',opt.first,len(cfg['views']),flush=True)
    if full:
        info=dict(tag=opt.tag,fps=fps,frames=len(a),start=float(t[0]),length=round(len(a)/fps,5),
                  marks=np.around(np.array(keys)/fps,5).tolist(),keys=keys)
        Path('roof_markers.json').write_text(json.dumps(info,indent=1))
    (q/'screenshots'/leaf).mkdir(parents=True,exist_ok=True)
    (q/'roof.json').write_text(json.dumps(cfg,separators=(',',':')))
    shutil.copyfile('ss14replay.lua',q/'lua/ge/extensions/ss14qa.lua')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('tag',default='event_run',nargs='?')
    parser.add_argument('--trial',action='store_true')
    parser.add_argument('--sample',action='store_true')
    parser.add_argument('--part',default='')
    parser.add_argument('--first',type=int,default=0)
    parser.add_argument('--end',type=int,default=0)
    parser.add_argument('--fps',type=int,default=30)
    parser.add_argument('--ss',type=int,default=2)
    parser.add_argument('--interval',type=int,default=2)
    parser.add_argument('--fov',type=float,default=57.)
    setup(parser.parse_args())
