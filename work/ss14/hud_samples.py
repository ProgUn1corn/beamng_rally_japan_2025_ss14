"""Extract compact luminance samples of the user-provided speed overlay locally."""
from frames import *
from concurrent.futures import ThreadPoolExecutor
def decode(i):
    v=cv.VideoCapture(vids[i],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
    fps=v.get(cv.CAP_PROP_FPS)
    n=0; data=[];times=[]
    while v.grab():
        if n%6==0:
            ok,im=v.retrieve()
            if not ok:break
            data.append(cv.cvtColor(im[1012:1080,1576:1705],cv.COLOR_BGR2GRAY));times.append(n/fps)
        n+=1
    v.release()
    np.savez(f'hud_roof{i}.npz',data=np.array(data),times=np.array(times))
    print(i,len(data),fps,flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(decode,[1,3,5,6,0,2,4,7]))

