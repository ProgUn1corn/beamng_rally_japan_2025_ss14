"""Reconstruct two roof views from the same 200 Hz poses as the side shots.
The camera offset follows roof_run.rig. Neither the physical run nor the
available reference recordings are retimed to match another vehicle.
"""
from measured import q,read,ramp
from roof_run import rig
from pathlib import Path
import json,numpy as np,shutil,sys
folder='ss14_probe_cams'
frames=157
fps=60
def prepare(write):
    views=[]
    index=[]
    for label in ['r1','r2']:
        meta=json.loads(Path('sync_'+label+'_side.json').read_text())
        tag=meta['tag']
        info=read(tag)
        k=np.argmin(np.linalg.norm(info['f']-ramp.P(30.),axis=1))
        a,t,v=rig(tag,fps)
        toe=info['time'][k]
        j=np.argmin(abs(t-toe))
        low=j-61
        high=low+frames
        clip=toe-t[low]
        assert low>0 and high<len(a) and abs(clip-1.01667)<.009
        data=dict(file='ss14_'+label+'_roof.mp4',tag=tag,offset=len(views),
                  clip=round(float(clip),6),speed=round(float(info['speed'][k]),1),
                  car='Astral Rally'+label[-1])
        print(data,'Y limits',a[[low,high-1],1].round(4))
        index.append(data)
        views.extend(a[low:high].round(7).tolist())
    if write:
        cfg=dict(views=views,folder=folder,ss=4,interval=2,fov=57.,offset=0,
                 settle={str(frames+1):True})
        (q/'screenshots'/folder).mkdir(parents=True,exist_ok=True)
        (q/'roof.json').write_text(json.dumps(cfg,separators=(',',':')))
        Path('ramp_roofs.json').write_text(json.dumps(index,indent=2))
        shutil.copyfile('ss14replay.lua',q/'lua/ge/extensions/ss14qa.lua')
def films():
    from roof_movie import check,encode
    index=json.loads(Path('ramp_roofs.json').read_text())
    root=q/'screenshots'/folder
    assert not len(check(root,len(index)*frames))
    for r in index:encode(root,frames,fps,r['file'],r['offset'])
if __name__=='__main__':
    if '--encode' in sys.argv:films()
    else:prepare('--prepare' in sys.argv)

