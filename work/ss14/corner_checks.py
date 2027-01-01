"""Probe the rail shells, the two splitter edges and the entire paved fork."""
from surfaces import np,unit
import bank_corner as fork
from pathlib import Path
import json
q=Path('../../../../../../temp/ss14_qa/current')
def views():
    a=[
        ['fork_top',-88.55,326.9,54.,-88.55,326.96,16.78,45.,3],
        ['fork_aerial',-81.,313.,52.,-88.2,331.,16.74,44.,3],
        ['fork_wide',-87.4,317.4,87.,-87.4,317.46,16.78,49.,3],
        ['fork_exit',-88.,332.1,19.3,-91.,315.,16.74,58.,2],
        ['fork_entry',-81.5,315.1,19.,-85.,333.,16.75,56.,2],
        ['fork_turn',-82.4,329.8,20.6,-89.9,328.,16.75,62.,2],
        ['fork_side',-101.,318.2,22.,-89.,326.6,16.77,48.,2],
    ]
    from surfaces import main,start
    from stations import camera
    for side,key in [(1,'left'),(-1,'right')]:
        for j,d in enumerate([-.94,.38]):
            s=start+d
            origin=main.P(s,main.edge(s,side)-side*.96)+[0.,0.,.615]
            look=main.P(s+2.45,main.edge(s+2.45,side)+side*.12)+[0.,0.,.079]
            a.append(['kerb_'+key+str(j),*origin,*look,51.,2])
    # Use the comparison page's fixed reference angles for the affected sites.
    v=camera(0,3);v[0]='kerb_start'
    a.append(v)
    a.extend([['deck_edge',25.,209.39,19.14,34.72,209.61,18.23,55.,2],
              ['fork_link',-74.1,389.5,44.,-74.1,389.56,16.8,46.,2],
              ['control_pad',369.,178.,20.7,375.45,185.,18.72,64.,2],
              ['crossing_end',668.,223.,22.5,668.,223.06,10.8,63.,2]])
    Path('corner_views.json').write_text(json.dumps(a))
def probes():
    v=json.loads((q/'clearance.json').read_text())
    t=json.loads(Path('clearance_tags.json').read_text())
    assert len(t)==len(v) and not any(a[2] in ('pipe','verge') for a in t)
    start=len(t)
    for side,stop in [(-1,198.),(1,193.6)]:
        p,n=fork.rail(side,stop)
        p[:,2]-=.046
        for i,(a,b) in enumerate(zip(p,p[1:])):
            if a[1]<304.:break
            inside=np.r_[-side*unit(n[i]+n[i+1]),0.]
            for f in np.linspace(.012,.988,23):
                x=a*(1.-f)+b*f
                v.append([*(x+inside+[0.,0.,.49]),*(-inside),1.5])
                t.append([int(side*(i+1)),round(f,4),'pipe'])
    print('pipe samples',len(t)-start)
    start=len(t)
    from props_audit import load
    ms,w=load()
    samples=[]
    for side in [-1,1]:
        for offset in (.035,.165,.35,.7,1.24):
            pts,n=fork.verge(np.linspace(0.,1.,117)[1:-1],side,-offset)
            samples.append(pts)
    mesh=next(m for m in ms if m.name=='road_crest')
    for mat,p,f,n,uv in mesh.parts:
        a,b,c,d=p[f][:,:,:2].transpose(1,0,2)
        for u in (.05,.35,.65,.95):
            for r in (.05,.35,.65,.95):
                samples.append(((1-u)*a+u*b)*(1-r)+((1-u)*d+u*c)*r)
    xy=np.vstack(samples)
    z=w.surface(xy,16.78)
    for (x,y),e in zip(xy,z):
        v.append([x,y,e+1.65,0.,0.,-1.,3.7])
        t.append([round(x,3),round(y,3),'verge'])
    print('pavement samples',len(t)-start)
    # The contact surface remains the original sidewalk slab. The raised
    # white kerb trim is part of the visual profile only.
    from surfaces import main,start,br
    from ohashi import marshal_top
    for side in (-1,1):
        for s in np.linspace(start-17.,start+17.,137):
            d=main.edge(s,side)+side*.12
            x,y=main(s,d+side*.132)
            h=main.z(s,d)+.117
            v.append([x,y,h+.32,0.,0.,-1.,.65])
            t.append([round(float(s),3),side,'kerb'])
    for u in np.linspace(369.03,387.97,97):
        for offset in [5.35,8.44,9.73]:
            x,y=br(u,offset)
            v.append([x,y,marshal_top(u)+.32,0.,0.,-1.,.65])
            t.append([round(float(u),3),offset,'pad'])
    Path('clearance_tags.json').write_text(json.dumps(t))
    (q/'clearance.json').write_text(json.dumps(v))
if __name__=='__main__':
    import sys
    if 'probes' in sys.argv:probes()
    else:views()
