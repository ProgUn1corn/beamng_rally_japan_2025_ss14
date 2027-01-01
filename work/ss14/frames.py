import cv2 as cv, numpy as np, os,glob,sys
from pathlib import Path
cv.setNumThreads(2)
# Offsets and roof-camera calibration are keyed to these eight race files.
vids=[f'../../ref/{car}_{lens}.mp4' for car in
      ('i20n_rally1','puma_rally1','yaris_rally1','yaris_rally2') for lens in (1,2)]
driver_vids=sorted(glob.glob('../../ref/astral_rally2_*.mp4'))
def view(i,times,w,n,tag=None,gamma=1,roi=None):
    v=cv.VideoCapture(vids[i],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,4])
    a=[]
    lut=np.uint8(((np.arange(256)/255)**(1/gamma))*255)
    for t in times:
        frame=round(t*60)
        if frame < v.get(1) or frame>v.get(1)+150:v.set(1,frame)
        while v.get(1)<frame and v.grab():pass
        ok,im=v.read()
        if not ok:break
        if roi:
            x,y,dx,dy=roi;im=im[y:y+dy,x:x+dx]
        h=round(im.shape[0]*w/im.shape[1])
        im=cv.resize(im,(w,h),interpolation=cv.INTER_AREA)
        if gamma!=1: im=cv.LUT(im,lut)
        cv.putText(im,f'{i} {t:.2f}',(5,19),0,0.48,(0,0,0),3,cv.LINE_AA)
        cv.putText(im,f'{i} {t:.2f}',(5,19),0,0.48,(50,240,255),1,cv.LINE_AA)
        a.append(im)
    v.release()
    if not a:return
    while len(a)%n:a.append(np.zeros_like(a[0]))
    sheet=np.vstack([np.hstack(a[i:i+n]) for i in range(0,len(a),n)])
    cv.imwrite((tag or 'fr'+str(i))+'.jpg',sheet,[cv.IMWRITE_JPEG_QUALITY,93])
if __name__=='__main__':
    if len(sys.argv)==1:
        for i in range(8):
            view(i,[3,22,44,60,83,107,122,140],368,4,'overview'+str(i),1.2)
            print(i,vids[i],flush=True)
    else: view(int(sys.argv[1]),[float(t) for t in sys.argv[2:]],720,2,'sample')
