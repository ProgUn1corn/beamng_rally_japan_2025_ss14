"""Small local survey in the road frame. All distances are metres.
Keep paint, start boards, tower, and finish as separate landmarks.
"""
import numpy as np
from site_data import geo
from surfaces import main,bridge,start,finish,walkway,finish_u,start_clock,start_beam,start_flags,start_cells

def plan(road,s,d):
    origin=road(s)
    t=road.T(s)
    n=road.N(s)
    def local(a):return np.round((np.asarray(a)-origin)@np.array([t,n]).T,4).tolist()
    def place(k,v):return local(road(k,v))
    def pole(k,v):return local(main(walkway)+k*main.T(walkway)+v*main.N(walkway))
    a=s+np.linspace(-28,45,109)
    frame=dict(origin=origin.round(7).tolist(),axis=t.round(9).tolist(),angle=round(float(np.degrees(np.arctan2(t[1],t[0]))),2),
        sides=[place(a,road.edge(a,i)) for i in [-1,1]],mid=place(a,0.),
        cursor=[[round(float(x),2),*geo(*road(s+x,d)),*local(road(s+x,d))] for x in np.linspace(-10.,10.,201)])
    if road is main:
        frame.update(light=place(*start_clock),posts=[pole(.19,y) for y in [6.58,-6.02]],
            tower=pole(.18,.28),boards=[place(s,y) for y in start_flags],
            sensors=[place(s+start_beam,y) for y in start_cells],tent=place(40.63,-5.779),
            mark=[place(s,y) for y in [-.23,main.edge(start,1)-.386-.123/2]])
        assert all(abs(p[0]-1.4)<.02 for p in frame['posts'])
    else:
        frame.update(posts=[place(96.+149.,y) for y in [-9.7,9.7]],
            boards=[place(96.+finish_u,y) for y in [4.01,.37]],
            fifty=place(96.+178.,2.),mark=[place(s,y) for y in [.37,4.01]])
        assert abs(frame['fifty'][0]-27.)<.0001
    return frame
def data():
    return [plan(main,start,0.),plan(bridge,finish,2.15)]
if __name__=='__main__':
    for a in data():
        print({k:v for k,v in a.items() if k not in ['sides','mid','cursor']})
        print('Centre point',a['cursor'][100])
