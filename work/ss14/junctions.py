"""Closed side streets which remain visible from the stage.
Each mouth is a swept quad patch that shares the carriageway boundary.
"""
from surfaces import *
from fabric import *
# start, end, side, branch sections (center x,y, height, full x,y width).
# Each width vector points from the start to the end side of the turn.
branches={
    'kuzumi_crest':(main,826.,840.,-1,[(-125.93,-48.,16.552,6.28,.23),
        (-124.78,-61.,16.59,6.21,.31),(-122.85,-86.,16.77,6.26,.45),
        (-121.19,-109.,16.93,6.38,.46),(-120.09,-134.,17.225,6.54,.22),
        (-119.99,-149.,17.56,6.79,.1),(-120.06,-158.,17.802,6.95,0.)]),
    'south_levee': (main,239,254,-1,[(-56.12,-552.45,16.05,7.72,2.42),(-51.98,-562.65,16.06,7.13,2.19),(-46.25,-578.,16.08,7.05,2.18)]),
    'split': (main,430.,466.,-1,[(-100.1,-316.6,16.30,-6.85,-.96),(-103.55,-295.,16.29,-6.74,-1.08),(-106.35,-273.,16.46,-6.55,-1.07)]),
    'shirahama_jct':(main,792.5,803.25,1,[(-129.6,8.41,16.54,8.04,-.46),(-129.2,21.1,16.57,7.08,-.41),(-128.25,48.66,16.58,7.06,-.33)]),
    'sky_hall_access':(main,91.,99.3,1,[(-152.93,-431.75,9.271,7.58,0.)]),
    'park_access': (main,706.,713.,1,[(-149.53,-88.33,11.93,.42,5.42),(-162.4,-87.1,11.79,.51,5.67)]),
}
def addstations(anchors):
    for l,a,b,_,_ in branches.values():
        anchors[l].extend([a,b])
def trim(keep,l,s,d):
    for obj,a,b,side,_ in branches.values():
        if l is obj and side==d:keep&=(s[:-1]>=b-1e-6)|(s[1:]<=a+1e-6)
def make(meshes,mapping):
    for n,(l,a,b,side,refs) in branches.items():
        edge=l.points[(l.stations>=a-1.e-6)&(l.stations<=b+1.e-6),0 if side<0 else -1]
        k=dist(edge);t=k/k[-1]-.5
        pos=[edge]
        for x,y,z,dx,dy in refs:
            p=np.array([x,y,z])+t[:,None]*[dx,dy,0]
            p[:,2]-=np.abs(t)*.056
            # Split any long run while preserving plan and crown.
            prev=pos[-1]
            steps=max(2,int(np.max(np.linalg.norm(p-prev,axis=-1))//4.5))
            for step in np.linspace(0.,1.,steps+1)[1:]:pos.append(prev*(1-step)+p*step)
        if n=='kuzumi_crest':
            # Continue to the exact kerb return of the upper carriageway.
            from route301 import strip
            outer=strip(1)[1][-5:,1]
            pos.extend([pos[-1]+a*(np.stack([np.interp(t+.5,np.linspace(0.,1.,5),c) for c in outer.T],axis=1)-pos[-1]) for a in (.24,.51,.79,1.)])
        m=Mesh('road_side_'+n,'Visible Mesh','ss14_surface')
        pos=np.stack(pos,axis=1)
        m.grid('city',pos,mapping(pos),reverse=side<0)
        m.edgepos=pos
        meshes.append(m)
if __name__=='__main__':
    import paving
    from site_data import at
    for m in paving.make():
        if 'road_side' not in m.name:continue
        for mat,p,f,ns,uv in m.parts:
            a,b,c,d=p[f].transpose(1,0,2)
            signed=np.minimum(np.cross(b-a,c-a)[:,2],np.cross(c-a,d-a)[:,2])
            print(m.name,'min',round(signed.min(),3),'bad',sum(signed<=0),'join',np.round(at(*m.edgepos[:,-1,:2].T)-m.edgepos[:,-1,2],1))
            if signed.min()<=0:print(p[f[signed.argmin()]].round(1))

