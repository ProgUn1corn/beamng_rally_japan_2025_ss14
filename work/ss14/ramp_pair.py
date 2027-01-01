"""Compare matched camera cues without inferring real wheel loads or accelerations."""
import json
from pathlib import Path
import numpy as np
from pitch_cues import track,t0,cue

def pair(i,base,video=None):
    a=track(i,source=video,origin=base)
    k,j,y=cue(a,base)
    f=np.rint(a[:,0]*60.).astype(int)
    delta=f-f[k]
    assert 1<=f[j]-f[k]<24
    assert (np.abs(a[:,0]*60.-f)<.001).all()
    assert np.all(np.sum(a[[k,j],:][:,[3,6]],axis=1)>=16)
    valid=(delta>=-28)&(delta<=44)
    assert valid.sum()==73 and np.all(np.diff(delta[valid])==1)
    assert np.all(np.sum(a[valid][:,[3,6]],axis=1)>=4)
    # Each video has a different camera calibration. Only timing is compared.
    return dict(camera=i,start=int(f[k]),gap=int(f[j]-f[k]),
                motion=np.column_stack((delta[valid],np.round(y[valid],3))).tolist())

def pairs():
    meta=json.loads(Path('roof_markers.json').read_text())
    source='ss14_day_run.mp4'
    from ramp_data import series
    primary=series(meta['tag'],meta)
    first=dict(pair(-1,meta['marks'][32],source),file=source,
               tag=meta['tag'],speed=primary['speed'],car=primary['car'],clip=primary['clip'])
    others=[]
    data=Path('ramp_roofs.json')
    if data.is_file():
        for k,item in enumerate(json.loads(data.read_text())):
            if not Path(item['file']).is_file():continue
            frame=pair(-2-k,item['clip']-.20,item['file'])
            others.append(dict(item,**frame))
    return dict(fps=meta['fps'],game=first,others=others,
                onboard=[pair(i,ref) for i,ref in t0.items()])

if __name__=='__main__':
    result=pairs()
    for item in [*result['onboard'],result['game'],*result['others']]:
        print(item['camera'], item['start'],item['gap'],'frames')
    Path('ramp_cues.json').write_text(json.dumps(result,separators=(',',':')))

