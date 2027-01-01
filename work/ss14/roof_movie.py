"""Inspect the isolated screenshots and write a silent, real-time review movie."""
import json,sys,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import imageio_ffmpeg
import cv2,numpy as np
q=Path('../../../../../../temp/ss14_qa/current/screenshots')
def frame(f):
    b=np.fromfile(f,np.uint8)
    if b.size<9500 or b[-2:].tobytes()!=b'\xff\xd9':
        raise ValueError(f)
    g=cv2.imdecode(b,cv2.IMREAD_REDUCED_GRAYSCALE_8)
    if g is None or g.max()<40:raise ValueError(f)
    return g
def check(root,n):
    files=[root/('%05d.jpg'%i) for i in range(n)]
    missing=[i for i,f in enumerate(files) if not f.exists()]
    if missing:raise ValueError(('Missing',len(missing),missing[:24]))
    with Image.open(files[0]) as pic:print('Frames',len(files),pic.size,flush=True)
    # Bound memory across a long sequence. The only cross-batch state is
    # the preceding decoded frame, at one eighth of the output resolution.
    prev=None
    diffs=[]
    with ThreadPoolExecutor(5) as ex:
        for lo in range(0,n,120):
            for im in ex.map(frame,files[lo:lo+120]):
                if prev is not None:
                    assert prev.shape==im.shape
                    diffs.append(float(cv2.absdiff(im,prev).mean()))
                prev=im
    d=np.array(diffs)
    print('Differences',np.round(np.percentile(d,[0,1,10,50,95,98,99,100]),2))
    dupe=np.flatnonzero(d<.03)+1
    print('Still frames',len(dupe),dupe[:35])
    print('Largest',[(int(i+1),round(float(d[i]),2)) for i in np.argsort(d)[-10:]])
    return dupe
def encode(root,n,fps,filename='ss14_day_run.mp4',offset=0):
    target=Path(filename).resolve()
    path=target.with_name(target.stem+'_incoming.mp4')
    if path.exists():raise FileExistsError(path)
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff,'-nostdin','-loglevel','error','-framerate',str(fps),
        '-start_number',str(offset),'-i',str(root/'%05d.jpg'),'-frames:v',str(n),'-an',
        '-threads','7','-c:v','libx264','-crf','17','-preset','medium','-g',str(fps),
        '-vf','scale=min(1920\\,trunc(iw/2)*2):-2:flags=lanczos,setsar=1,format=yuv420p',
        '-movflags','+faststart','-metadata','title=Toyota City SS14 | Daytime road check',
        '-n',str(path)],check=True)
    v=cv2.VideoCapture(str(path))
    assert int(v.get(cv2.CAP_PROP_FRAME_COUNT))==n, v.get(cv2.CAP_PROP_FRAME_COUNT)
    assert abs(v.get(cv2.CAP_PROP_FPS)-fps)<.001
    print('Movie',round(path.stat().st_size/1.e6,2),'MB',n,'frames',n/fps,'s',v.get(3),v.get(4))
    for i in [0,n//5,n//2,n-2]:
        v.set(cv2.CAP_PROP_POS_FRAMES,i)
        ok,b=v.read();assert ok
        assert abs(b.mean()-frame(root/('%05d.jpg'%(i+offset))).mean())<15.
    v.release()
    path.replace(target)
if __name__=='__main__':
    if '--trial' in sys.argv:
        check(q/'motion_test',153)
    else:
        m=json.loads(Path('roof_markers.json').read_text())
        p=q/'ss14_motion'
        if '--encode-only' not in sys.argv:
            d=check(p,m['frames'])
            assert not np.any((d>45)&(d<m['frames']-10)), 'inspect repeated images before encoding'
        if '--check' not in sys.argv:encode(p,m['frames'],m['fps'])
