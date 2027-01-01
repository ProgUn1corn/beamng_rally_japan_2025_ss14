"""BeamNG navigation from either service park through regroup, SS14 and the STOP control.
Each pass gets independent ordered nodes even if two XY positions coincide.
Static road meshes and city road decals retain their own visual geometry.
"""
import numpy as np
from surfaces import start_ref,start_lane,stageparts,main,bridge,start,finish,ramp,summit,turn,ring,roundabout,smooth
from skyhall import pregrid
from fabric import uid,row

group='ToyotaStageNavigation'
def courses():
    from liaison import link,merge
    yield link.P(link.samples(.35,0.,merge)),1.58
    yield link.P(link.samples(.35,merge)),1.58
    s=pregrid.samples(.32,8.)
    q=pregrid.P(s)
    # The last section is already on the street outside Sky Hall.
    use=s>pregrid.L-33.
    ms=np.array([main.near(a[:2]) for a in q[use]])
    q[use,2]=q[use,2]+smooth(ms/9.)*(main.z(ms,1.5)-q[use,2])
    q[-1]=main.P(33.,start_lane)
    yield q,1.5
    for line,s in stageparts():
        r=2.12
        if line is main:
            s=np.unique(np.r_[main.samples(.32,33.,start),start_ref,s])
            d=start_lane*(1.-smooth((s-start)/30.))
            k=np.searchsorted(s,start_ref)
            yield main.P(s[:k+1],d[:k+1]),r
            yield main.P(s[k:],d[k:]),r
        elif line is bridge:
            yield line.P(s,2.15),r
        else:
            # Keep the two passages distinguishable even in the small HUD.
            if line is summit or line is roundabout:r=1.55
            elif line is ramp or line is turn or line is ring:r=1.91
            yield line.P(s),r
    yield bridge.P(bridge.samples(.48,finish,468.),2.15),r

def compress(p):
    # Chords must stay within 8 cm of the curve and 6 cm of its height.
    # Sampling by length as well avoids excessively long links over crests.
    q=p*np.array([1.,1.,1.3333])
    def fit(i,j):
        if j<=i+1:return [i]
        a=q[i];d=q[j]-a
        v=q[i+1:j]-a
        e=v-np.clip((v@d)/max(d@d,1.e-10),0.,1.)[:,None]*d
        err=np.sum(e*e,axis=-1)
        k=np.argmax(err)
        if err[k]>.08**2:k+=i+1
        elif d@d>20.**2:k=(i+j)//2
        else:return [i]
        return fit(i,k)+fit(k,j)
    return p[fit(0,len(p)-1)+[len(p)-1]]

def network():
    points=[]
    for data,radius in courses():
        if points:assert np.linalg.norm(points[-1][0]-data[0])<.26
        for v in compress(data):
            if points and np.linalg.norm(v-points[-1][0])<.18:continue
            points.append((v,radius))
    waypoints=[]
    for i,(p,r) in enumerate(points):
        name=f'rj_stage_{i:04d}'
        waypoints.append({'class':'BeamNGWaypoint','name':name,'__parent':group,
            'persistentId':uid(name),'position':row(p+[0.,0.,.035]),'scale':[r]*3})
    from liaison import customer,link,merge
    junction=next(o['name'] for o,(p,r) in zip(waypoints,points)
                  if np.linalg.norm(p-link.P(merge))<.001)
    trunk=[o['name'] for o in waypoints]
    spur=[]
    for i,p in enumerate(compress(customer.P(customer.samples(.25)))[:-1]):
        name=f'rj_south_{i:03d}'
        waypoints.append({'class':'BeamNGWaypoint','name':name,'__parent':group,
            'persistentId':uid(name),'position':row(p+[0.,0.,.035]),'scale':[1.51]*3})
        spur.append(name)
    route=dict(segments=[dict(nodes=path,oneWay=True,drivability=1,autoJunction=False,
                              hiddenInNavi=False) for path in (trunk,spur+[junction])])
    return waypoints,route

if __name__=='__main__':
    objs,r=network()
    q=np.array([o['position'] for o in objs])
    by_name={o['name']:o['position'] for o in objs}
    d=np.concatenate([np.linalg.norm(np.diff([by_name[k] for k in path['nodes']],axis=0),axis=1)
                      for path in r['segments']])
    print(len(q),'nodes, link lengths',np.round([d.min(),d.max(),d.sum()],2))
    print('start,regroup offsets',*[round(np.min(np.linalg.norm(q-x,axis=1)),3) for x in (main.P(start_ref,start_lane),pregrid.P(8.))])

