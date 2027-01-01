from hud_labels import *
from scipy.integrate import cumulative_trapezoid as integrate
from scipy.optimize import minimize_scalar
from recording_offsets import offsets
finish=[136.8,136.8,140.4,140.4,134.6,134.6,140.8,140.8]
# times in recording, excluding the first menus and before the clock stops
def profile(i):
    x,v,*_=classify(i);ok=v>0
    return x,np.interp(x,x[ok],v[ok])
def along(i):
    t,v=profile(i); st=t+offsets[i]
    return st,v,integrate(v/3.6,st,initial=0)+offsets[i]*v[0]/7.2
def at_mark(i,secs,delay=0.):
    ts,v,s=along(i)
    return np.vstack([np.interp(secs+offsets[i]+delay,ts,z) for z in (s,v)]).T
def compare():
    for i in [1,3,5,6]:
        k=i-1 if i!=6 else 7
        t,v,d=along(i);ts,w,e=along(k)
        def err(q):return np.mean(np.square(w-np.interp(ts+q,t,v)))
        f=minimize_scalar(err,bounds=[-1.,1.],method='bounded')
        print(i,'adjust',k,round(f.x,3),'rmse speed',round(f.fun**.5,3),'p95',round(np.percentile(np.abs(w-np.interp(ts+f.x,t,v)),95),2),'finish',round(np.interp(finish[i],t,d),1), round(np.interp(finish[k],ts,e),1))
    for i,times in [[1,[0,2.04,2.27,3.,8.,19,25.5,29,33,36,40,46,48,64.6,74.5,77.45,81.2,85.,98.,107.,112.,118.45,120.8,127,136.2,146.]]]:
        print(i,np.c_[times,at_mark(i,np.array(times))].round(2))
if __name__=='__main__': compare()

