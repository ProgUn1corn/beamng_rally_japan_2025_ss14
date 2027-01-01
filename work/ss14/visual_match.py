"""Compare sight lines in local recordings, game stills and the measured replay."""
from frames import *
from stations import places,anchors
from shots import q
import json
def tile(im,i,t=-1,w=216):
    h,b=im.shape[:2]
    x=cv.resize(im[int(h*.255):int(h*.789),:,:],(w,int(w*.302)),interpolation=cv.INTER_AREA)
    if t!=-1:
        x=cv.LUT(x,np.uint8(255*(np.arange(256)/255)**.73))
    label=('%02d'%i)+('  %.2f'%t if t!=-1 else '')
    cv.putText(x,label,(3,13),0,.35,(0,0,0),2,cv.LINE_AA)
    cv.putText(x,label,(3,13),0,.35,(118,237,255),1,cv.LINE_AA)
    return x
def refs():
    for j,i in enumerate([1,3,5,6]):
        video=cv.VideoCapture(vids[i],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,4])
        frames=[]
        for k,v in enumerate(anchors):
            s=round(v[j]*video.get(cv.CAP_PROP_FPS))
            if s>video.get(1)+135:video.set(1,s)
            while video.get(1)<s and video.grab():pass
            ok,f=video.read()
            if not ok:raise RuntimeError((i,k,s))
            frames.append(tile(f,k,v[j]))
        video.release()
        cv.imwrite('reference_tile_%d.png'%i,np.vstack(frames))
        print('read',i,flush=True)
def combine():
    arr=[cv.imread('reference_tile_%d.png'%i) for i in [1,3,5,6]]
    meta=json.loads(Path('roof_markers.json').read_text())
    f=[tile(cv.imread(str(q/('rd_%02d.jpg'%i))),i) for i in range(len(places))]
    m=[tile(cv.imread(str(p)),i) if p.is_file() else np.zeros_like(f[0]) for i,j in enumerate(meta['keys']) for p in [q/'ss14_motion'/('%05d.jpg'%j)]]
    a=np.column_stack([np.vstack(f),*arr,np.vstack(m)])
    for i in range(0,len(places),7):
        cv.imwrite('ref_audit_%02d.jpg'%i,a[i*65:(i+7)*65],[cv.IMWRITE_JPEG_QUALITY,92])
if __name__=='__main__':
    if '--read' in sys.argv:refs()
    combine()
