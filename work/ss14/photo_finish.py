"""Fit time of passage independently of field of view or a vehicle speed HUD.
Images stay local. For straight motion the spacing of paired landmarks in
pixels is inversely proportional to distance from the camera.
"""
from frames import *
from scipy.stats import theilslopes
# Location of optical vanishing point, approximate presentation times
# in the four individual external recordings.
lens={1:(1136,497,133.97,136.37,137.01),
      3:(968,362,137.18,139.51,140.1),
      5:(910,404,130.89,133.30,134.02),
      6:(1102,451,136.46,138.95,139.66)}
def sample(k,l,n=7):
    x,y,*ts=lens[k]
    t0=ts[l]
    tlist=t0-np.arange(.60,.059,-.02)
    v=cv.VideoCapture(vids[k],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
    v.set(1,round(tlist[0]*60))
    for t in tlist:
        while v.get(1)<round(t*60):v.grab()
        ret,f=v.read()
        if not ret:break
        y0,y1=(y-167,y+10) if l<2 else (y+19,min(868,y+371))
        x0,x1=(x-826,min(1920,x+781)) if l<2 else (x-251,x+218)
        a=f[y0:y1,x0:x1].astype(np.int16)
        b,g,r=a.transpose(2,0,1)
        if l==0:mask=(g>47)&(g>b*1.18)&(r>b*1.25)&(r>=g-10)
        if l==1:mask=(r>70)&(r>b*1.38)&(r>g*1.38)&(r>g+25)
        if l==2:mask=(g>49)&(g>b+17)&(r>b+18)&(r>g-6)&(r<g*1.35+6)
        cs=[]
        if l<2:
            # Estimate the centres of the two sign faces for each frame.
            m=cv.morphologyEx(np.uint8(mask),cv.MORPH_CLOSE,np.ones((5,5),np.uint8))
            for ix,iy,w,h,s in cv.connectedComponentsWithStats(m)[2][1:]:
                cx,cy=ix+x0+w*.5,iy+y0+h*.5
                if s>89 and min(w,h)>7 and .52<w/h<2.15 and (cx<x-40 or cx>x+54):
                    cs.append([int(cx),int(cy),int(w),int(h),int(s)])
        else:
            m=cv.morphologyEx(np.uint8(mask),cv.MORPH_CLOSE,np.ones((5,5),np.uint8))
            for ix,iy,w,h,s in cv.connectedComponentsWithStats(m)[2][1:]:
                cx,cy=ix+x0+w*.5,iy+y0+h*.5
                if s>65 and min(w,h)>5 and cx<x+150:
                    cs.append([int(cx),int(cy),int(w),int(h),int(s)])
        yield round(round(t*60)/60,4),cs
    v.release()
def save():
    import json
    data={str(k):[list(sample(k,l)) for l in range(3)] for k in lens}
    Path('timing_objects.json').write_text(json.dumps(data,default=int))
if __name__=='__main__':
    for k in [int(x) for x in sys.argv[1:] or ['1']]:
        for l in (0,1,2):
            for i,(t,c) in enumerate(sample(k,l)):
                if i%3==0:print(k,l,t,c[:4])

