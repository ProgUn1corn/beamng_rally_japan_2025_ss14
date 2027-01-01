"""Compare the eight private recordings. Learn speed labels from the overlay itself."""
from pathlib import Path
import numpy as np,cv2 as cv
def hud(i):
    m=np.load(f'hud_roof{i}.npz')
    img=m['data']; t=m['times']
    row=img[:,:,9:12].mean(axis=2)-img[:,:,4:7].mean(axis=2)
    def contrast(v):
        # Vertical strokes of the same 3-letter units label follow the numbers
        return np.abs(np.diff(v[:,:,103:118].astype('float32'),axis=2)).mean(axis=(1,2))
    h=np.array([img[:,16:24],img[:,48:56]])
    r=np.stack([contrast(v) for v in h])
    y=r.argmax(axis=0)
    return t,h[y,np.arange(len(t))],y,r.max(axis=0)
def normalize(k):
    x=k.reshape(len(k),-1).astype('float32')
    x-=np.mean(x,axis=1,keepdims=True)
    return x/np.linalg.norm(x,axis=1,keepdims=True).clip(1)
def groups():
    rows=[]; samples=[]
    for i in [1,3,5,6,0,2,4,7]:
        t,h,k,r=hud(i); samples.append(h)
        # 32 pixels separate the two states of the video controls
        rows.extend(zip(np.repeat(i,len(t)),t,k,r))
    return np.array(rows),np.vstack(samples)
def sheet(data,name,n=14,sz=4,labels=None):
    a=[]
    for j,h in enumerate(data):
        b=np.zeros((h.shape[0]*sz+21,h.shape[1]*sz+6),'uint8')
        b[20:20+h.shape[0]*sz,3:3+h.shape[1]*sz]=cv.resize(np.uint8(np.clip(h,0,255)),None,fx=sz,fy=sz,interpolation=0)
        cv.putText(b,str(j if labels is None else labels[j]),(4,15),0,.44,223,1,cv.LINE_AA)
        a.append(b)
    while len(a)%n:a.append(np.zeros_like(a[0]))
    cv.imwrite(name+'.png',np.vstack([np.hstack(a[i:i+n]) for i in range(0,len(a),n)]))
def cluster(first=False):
    from scipy.cluster.vq import kmeans2
    rows,imgs=groups(); sel=(rows[:,2]==(0 if first else 1))&(rows[:,3]>30)
    ims=imgs[sel,:,86:103].astype('float32'); dat=normalize(ims)
    # most frequent complete speed first, repeat for remaining unseen renderings
    live=np.arange(len(ims)); temps=[]; counts=[]
    while len(live) and len(temps)<360:
        q=dat[live];scores=q@q[np.linspace(0,len(live)-1,min(len(live),132),dtype=int)].T
        j=(scores>.983).sum(axis=0).argmax()
        v=scores[:,j]>.983
        mu=q[v].mean(axis=0);mu/=np.linalg.norm(mu)
        v=(q@mu)>.985
        temps.append(ims[live[v]].mean(axis=0)); counts.append(v.sum())
        live=live[~v]
    order=np.argsort(-np.array(counts),kind='stable')
    out=np.array(temps)[order];tag='speed_a' if first else 'speed_b'
    np.save(tag+'.npy',out)
    print('clusters',len(counts),'uncovered',len(live),'counts',np.array(counts)[order][::20])
    sheet(out[:210],tag,14,5)
if __name__=='__main__':cluster(False);cluster(True)

