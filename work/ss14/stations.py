"""Onboard time marks paired with positions in the course model.
Seconds are local to the recordings, not FIA splits. West to east on Ohashi.
The camera is an estimate to compare navigation cues in day and night.
"""
from views import *
from recording_offsets import offsets
# road, station, lateral position, look-ahead, turn angle in degrees, title
places=[
(main,start,1.43,22.,0.,'天桥下起步'),
(main,124.6,.76,11.,-6.,'学校尽头右弯'),
(main,235.,-.1,11.,-9.,'第一次左掉头'),
(main,425.,.43,38.,0.,'堤上靠左分岔'),
(main,615.,1.18,32.,0.,'下穿久澄桥'),
(main,697.,1.30,22.,0.,'白浜公园人行横道'),
(main,791.,.48,9.,-4.,'公园入口右掉头'),
(main,850.,0.,16.,0.,'右侧挡墙下堤'),
(main,938.5,.0,12.,-1.,'挡墙尽头左转'),
(main,989.,1.,11.,0.,'第二个左弯'),
(main,1062.,.11,11.,0.,'树丛旁右弯'),
(main,main.L-4.1,-.35,15.,1.,'椭圆场前的左箭头'),
(entry,24.7,.21,10.,1.,'右转进入椭圆场'),
(ring,17.,.75,13.,3.,'椭圆场东侧'),
(ring,92.,1.,14.,4.,'北弧线'),
(ring,180.,.90,19.,.0,'椭圆场西侧'),
(ring,255.,1.13,18.,1.,'南弧线'),
(exit,20.,.19,12.,8.,'一圈后出场'),
(exit,43.1,.35,10.,-6.,'回到沿河小路'),
(river,river.L-3.,-.16,3.,0.,'丰田大桥东侧楼梯'),
(roundabout,28.9,.0,16.,8.,'穿过第一对桥墩'),
(roundabout,62.5,-.40,2.,43.,'13 号桶第一圈'),
(roundabout,82.7,-.25,2.,41.,'13 号标志与最后半圈'),
(roundabout,126.6,.0,17.,0.,'向东出桥底'),
(roundabout,159.21,.0,10.,1.,'左转去北场'),
(north,197.,.18,21.,0.,'北场树丛与路桩'),
(north,251.,0.,23.,0.,'沿棒球场左转'),
(north,326.,.16,12.,1.,'北端急左'),
(north,393.,.0,24.,0.,'向南回程'),
(north,521.,0.,12.,2.,'回程减速弯'),
(turn,21.,.0,23.,.0,'桥下停车区'),
(turn,43.,.0,4.,-38.,'第二次桥下右掉头'),
(ramp,23.7,0.,15.,0.,'上堤坡脚'),
(ramp,69.5,.0,12.,0.,'坡顶靠左'),
(summit,10.,0.,6.,3.,'左掉头上堤'),
(ramp,190.4,1.41,18.,0.,'上桥前停车线'),
(ramp,206.,.43,9.,1.,'左转上丰田大桥'),
(bridge,21.,2.15,41.,0.,'上桥后保持左侧'),
(bridge,139.,2.15,56.,0.,'黄色终点预告牌'),
(bridge,240.8,2.15,53.,0.,'飞行终点'),
(bridge,355.,2.18,30.,0.,'东拱后减速'),
(bridge,463.8,2.15,22.,8.,'STOP 控制点')]
# i20 N roof, Puma front, GR Yaris Rally1 roof, GR Yaris Rally2 roof
anchors=[
 [0.,0.,0.,0.],[4.28,4.31,3.62,3.36],[8.93,8.73,8.43,7.81],
 [16.33,16.20,15.47,15.55],[20.56,20.93,19.70,20.01],[22.21,22.62,21.43,21.67],
 [25.95,26.42,24.85,25.48],[29.29,29.95,28.04,28.84],[33.25,34.13,32.01,33.01],
 [35.93,36.56,34.46,35.8],[39.87,40.54,38.32,39.82],[45.46,46.27,44.09,45.57],
 [47.54,48.34,46.09,47.59],[51.23,52.01,49.68,51.58],[54.93,55.84,53.38,55.25],
 [59.30,60.46,57.76,59.51],[62.61,63.91,60.98,62.89],[65.78,67.21,64.09,65.98],
 [68.10,69.81,66.46,68.37],[73.94,75.23,72.08,74.37],[75.54,76.91,73.42,76.0],
 [77.66,79.15,75.84,78.17],[80.38,81.91,78.37,81.21],[83.59,85.23,81.65,84.18],
 [85.73,87.49,83.96,86.43],[93.53,95.72,91.62,94.53],[95.86,98.01,93.97,96.92],
 [99.50,101.74,97.49,100.55],[102.28,104.59,100.02,103.44],[107.48,109.95,105.58,108.67],
 [111.82,114.28,109.58,113.1],[114.09,116.6,111.89,115.84],[118.41,120.86,115.57,120.15],
 [120.37,123.08,117.59,122.04],[121.29,123.98,118.48,122.94],[126.20,129.10,123.32,128.34],
 [127.58,130.59,124.92,129.91],[129.1,132.33,126.6,131.75],[133.74,137.03,130.83,136.42],
 [136.17,139.59,133.12,138.87],[139.12,142.39,136.11,141.82],[146.83,149.08,143.03,148.61]]
def clocks():
    times=np.asarray(anchors)
    front=(1,3,5,6)
    assert len(times)==len(places) and np.all(np.diff(times,axis=0)>0)
    t=np.array([times[:,i//2]+offsets[front[i//2]]-offsets[i] for i in range(8)]).T
    t[0]=0.
    return np.maximum(0.,t).round(3)
def camera(index,ss=1):
    l,s,d,f,angle,title=places[index]
    p=l.P(s,d)
    b=(s+f)%l.L if l is ring else min(l.L,s+f)
    q=l.P(b,d)
    t=q[:2]-p[:2];a=np.deg2rad(angle)
    q[:2]=p[:2]+np.cos(a)*t+np.sin(a)*left(t)
    p[2]+=1.58
    q[2]+=1.58-.071*np.linalg.norm(t)
    return ['rd_'+str(index).zfill(2),*p.round(5),*q.round(5),54,ss]
def measure():
    p,s,lab=stages3()
    # Right beyond the timing line, keep the same 2.15 m lane offset.
    b=bridge.samples(.27,finish,372.11+96.)
    a=bridge.P(b[1:],2.15)
    q=np.vstack((p,a))
    dist0=dist(q)
    near=[]
    lo=0
    for i,item in enumerate(places):
        l,t=item[:2]
        v=l.P(t,2.15 if l is bridge else 0.)
        d=np.linalg.norm(q[lo:,:]-v,axis=1)
        n=np.flatnonzero(d<1.)[0]
        idx=lo+np.argmin(d[n:n+9])+n
        near.append(float(dist0[idx]))
        lo=idx+6
    return q,dist0,near,s[-1]
if __name__=='__main__':
    write('compare_views',[camera(i) for i in range(len(places))])
    pts,s,loc,ff=measure()
    print(len(pts),ff,loc)
    print('sectional mean speeds',np.round(3.6*np.diff(loc)/np.diff(clocks()[:,1])).astype(int))
