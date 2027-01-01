"""Local image-motion cues near the signs. Values are image pixels in
a 960 px image. No conversion to g, elevation or physical suspension travel.
"""
from frames import *
from scipy.ndimage import gaussian_filter1d
from hud_compare import at_mark
from recording_offsets import offsets
t0={1:118.41,3:120.86,5:115.57,6:120.15}
def sequence(i,t,lo=-.65,hi=1.6,source=None):
    v=cv.VideoCapture(source or vids[i],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,4])
    fps=v.get(5)
    if not v.isOpened() or abs(fps-60)>.001:raise ValueError('60 fps source required')
    first=int((t+lo)*fps);last=int((t+hi)*fps)
    v.set(1,first)
    for j in range(first,last):
        ok,img=v.read()
        if not ok:break
        g=cv.resize(cv.cvtColor(img,cv.COLOR_BGR2GRAY),(960,540),interpolation=cv.INTER_AREA)
        yield j/fps,g
    v.release()
def track(i,source=None,origin=None):
    y0,y1=(50,224) if i==3 else (80,333)
    mask=np.zeros((540,960),np.uint8)
    mask[y0:y1,315:940]=255
    lut=np.uint8(np.sqrt(np.arange(256)/255.)*255)
    prev=None;data=[]
    for t,img in sequence(i,t0[i] if origin is None else origin,source=source):
        g=cv.LUT(img,lut)
        if prev is not None:
            pts=cv.goodFeaturesToTrack(prev,240,.005,7,mask=mask,blockSize=5)
            if pts is None:prev=g;continue
            arg=dict(maxLevel=3,winSize=(27,27),criteria=(3,23,.025))
            v,a,e=cv.calcOpticalFlowPyrLK(prev,g,pts,None,**arg)
            back,b,c=cv.calcOpticalFlowPyrLK(g,prev,v,None,**arg)
            valid=(np.linalg.norm((back-pts)[:,0,:],axis=1)<2.1)&(a.ravel()!=0)&(b.ravel()!=0)&(e.ravel()<34.)
            p=pts[valid,0,:];q=v[valid,0,:];d=q-p
            vals=[]
            for x1,x2 in [(315,700),(700,940)]:
                k=(p[:,0]>x1)&(p[:,0]<x2)
                if not k.any():vals.extend([0,0,0]);continue
                vals.extend([np.median(d[k,0]),np.median(d[k,1]),int(k.sum())])
            data.append([t,*vals])
        prev=g
    return np.array(data)
def cue(a,origin):
    t=a[:,0];r=t-origin
    # Frame-to-frame displacement of image features in both regions.
    # Positive is downward in the image. Keep times in native video frames.
    # Give the two medians weight in proportion to tracked features. When
    # a dark region contains no reliable features, it contributes no motion.
    w=a[:,[3,6]]
    n=w.sum(axis=1)
    v=np.sum(a[:,[2,5]]*w,axis=1)/np.maximum(n,1)
    y=gaussian_filter1d(np.interp(t,t[n>0],v[n>0]),1.33)
    window=(r>0)&(r<.545)
    ix=np.argmax(y*window)
    k=np.where((r>r[ix])&(r<r[ix]+.397))[0]
    j=k[np.argmin(y[k])]
    assert y[ix]>0>y[j]
    return ix,j,y

def measure(i,verbose=False):
    a=track(i);t=a[:,0];r=t-t0[i]
    ix,j,y=cue(a,t0[i])
    print(i,'sign',t0[i],'rise',round(t[ix],3),'fall',round(t[j],3),'gap',round(t[j]-t[ix],3),'delta sign',round(r[ix],3),'speed',at_mark(i,t[[ix,j]])[:,1].round(1),'px',np.round(y[[ix,j]],2))
    if verbose:
        for k in range(max(0,ix-10),min(len(t),j+18),2):
            print('%5.3f %5.1f %4.1f %4.1f %2d %2d'%(t[k],y[k],a[k,2],a[k,5],a[k,3],a[k,6]))
    return a
if __name__=='__main__':
    for i in t0:measure(i,'--detail' in sys.argv)
