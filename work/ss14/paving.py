import numpy as np
from surfaces import *
from fabric import *
from scipy.optimize import brentq
FRACTION=np.array([-1,-.57,-.17,0,.17,.57,1])
RIVER_FRACTION=np.sort(np.r_[FRACTION,-.785,-.37,.37,.785])
# Extra longitudinal resolution follows actual changes of gradient and curvature.
def layout(l,anchors):
    s=np.linspace(0,l.L,int(l.L*5+1))
    grade=l.z(s);slope=np.gradient(grade,s)
    k=abs(l.bend(s))
    dk=abs(np.gradient(slope,s))
    if l in (main,river,north):
        # The survey contains crossfall transitions which barely change
        # centre height. Also resolve the paths of both outer tyre tracks.
        for sign in (-1,1):
            z=l.z(s,.91*l.edge(s,sign))
            dk=np.maximum(dk,abs(np.gradient(np.gradient(z,s),s)))
    step=np.minimum.reduce([np.full_like(s,5.5),np.sqrt(.065/np.maximum(k,.00001)),np.sqrt(.007/np.maximum(dk,.000001)),.089/np.maximum(k,.0001)])
    step=np.clip(step,.22,5.5)
    if l in (main,north,river):
        step=np.minimum(step,np.where(s>=(912. if l is main else 0.),2.3,5.5))
    if l is ramp:step[(s>28.8)&(s<32.6)]=.155
    if l is bridge:step=np.minimum(step,5.5)
    a=np.r_[0,np.cumsum(2*np.diff(s)/(step[1:]+step[:-1]))]
    b=np.unique(np.r_[0,anchors,l.L]);assert b[0]==0 and abs(b[-1]-l.L)<1e-6
    t=np.interp(b,s,a)
    return np.r_[np.concatenate([np.interp(np.linspace(x,y,max(1,int(np.ceil(y-x)))+1)[:-1],a,s) for x,y in zip(t,t[1:])]),l.L]
def samples(l,s):
    # Both sides of the river port cross the eastern grade transition.
    frac=RIVER_FRACTION if l is river else FRACTION
    d=l.shift(s)[...,None]+frac*l.W(s)[...,None]*.5
    g=l.P(s[:,None],d)
    return g,d
def mapping(p,scale=4.25):
    # continuous world-space UVs for the mesh road, the parking courts and the two plazas
    return (p[...,:2]@np.array([[.857167,.515038],[-.515038,.857167]]))/scale
def pavement(name):
    return Mesh('road_'+name,'Visible Mesh','ss14_surface')
def banks(name):
    return Mesh('edge_'+name,'Visible Mesh','ss14_edge')
def make():
    meshes=[]
    R1=brentq(lambda s:ring(s,-4.8)[1]-main(main.L,-4.5)[1],ring.L-32,ring.L-8)
    R2=brentq(lambda s:ring(s,-4.8)[1]-river(0,-4.5)[1],37,51)
    anchors={main:[44.494,133,231,261,459,610,627,743,791,806,842,911,935,940,946,950,964,976,980,982.2,985.6,989.2,994,1000,1005,1011,1012,1074,1112],ring:[R1,R2],river:[40,115],north:[25,123,136,143.6,152.3,161.4,175,182,275,303.,338.,349,528,570],ramp:[25,29.1,29.75,32.35,bank_in,bank_out,202,218],bridge:[106,246,386,463.5],runout:[31.,98.,104.,116.3,128.,139.,160.,215.,260.,280.]}
    sections={main:[(0,231,'city'),(231,459,'city'),(459,743,'city'),(743,911,'city'),(911,1011,'event'),(1011,1074,'path'),(1074,main.L,'event')],ring:[(0,ring.L,'event')],river:[(0,40,'event'),(40,115,'path'),(115,river.L,'event')],north:[(0,25,'event'),(25,182,'path'),(182,349,'path'),(349,528,'path'),(528,591.04,'path'),(591.04,north.L,'apron')],ramp:[(0,29.75,'apron'),(29.75,bank_in,'path'),(bank_out,ramp.L,'city')],bridge:[(0,106,'deck'),(106,246,'deck'),(246,386,'deck'),(386,bridge.L,'deck')],runout:[(0.,104.,'deck'),(104.,215.,'city'),(215.,runout.L,'city')]}
    import junctions
    junctions.addstations(anchors)
    for l,first in [(main,912.),(river,0.),(north,0.)]:
        anchors[l].extend(float(t) for t in l.Z.x if t>=first and np.min(np.abs(np.asarray(anchors[l])-t))>.14)
    # The westmost parking lane flows into the access slope. The two
    # edges of the flat apron use the same rows as the two roads.
    toe=29.1
    at_foot=591.04
    anchors[north].extend([at_foot])
    rows={l:layout(l,anchors[l]) for l in roads}
    import crest
    # The junction has a shared quad surface, not two overlapping sweeps.
    # Retain the same station numbers on both roads outside the cut.
    rows[ramp]=crest.stations(rows[ramp])
    a=rows[ramp];b=rows[north]
    t=a[a<=toe+1.e-7]/toe
    for v in (north.L-b[b>=at_foot-1.e-7])/(north.L-at_foot):
        if np.abs(t-v).min()>.005:t=np.r_[t,v]
    t.sort()
    rows[ramp]=np.r_[toe*t,a[a>toe+1.e-7]]
    rows[north]=np.r_[b[b<at_foot-1.e-7],north.L-t[::-1]*(north.L-at_foot)]
    apron_ends={}
    for l in roads:
        s=l.stations=rows[l];g,d=samples(l,s)
        # Snap the actual port rows, including the deck, before splitting
        # the road into independent scene objects. A fitted tangent is close
        # to the intended axis but not bit-identical across spline ends.
        if l is ramp:g[-1]=samples(bridge,np.array([0.]))[0][0]
        if l is runout:g[0]=bridge.points[-1]
        port={river:[(-1,-17)],north:[(0,18),(-1,36)],ramp:[(0,36)]}
        for index,v in port.get(l,[]):
            xy=br(inv(g[index,:,:2])[:,0].round(7),v)
            g[index]=xyz(xy,base_z(xy))
        l.points=g
        for n,(lo,hi,m) in enumerate(sections[l]):
            ix=np.where((s>=lo-1e-6)&(s<=hi+1e-6))[0]
            assert abs(s[ix[0]]-lo)<1.e-5 and abs(s[ix[-1]]-hi)<1.e-5
            p=g[ix]
            surf=pavement(l.name+'_'+str(n))
            if l is ring:
                # A narrow, darker inlay on the outside of both constant-radius
                # bends. Only material assignments change. Vertices stay shared.
                surf.grid('asphalt_edge',p[:,:2],mapping(p[:,:2]))
                surf.grid(m,p[:,1:3],mapping(p[:,1:3]))
                surf.grid('asphalt_centre',p[:,2:5],mapping(p[:,2:5]))
                surf.grid(m,p[:,4:],mapping(p[:,4:]))
            else:
                surf.grid(m,p,mapping(p))
            meshes.append(surf)
        if l in (bridge,runout):continue
        edge=banks(l.name)
        for i in (-1,1):
            d0=l.edge(s,i)
            width=np.minimum(.62,np.maximum(.22,.95+(.2-i*l.bend(s))*2))
            if l is ramp:width*=smooth((l.L-s-4)/8)*.92+.08
            if l is main:width[:]=np.minimum(width,np.interp(s,[0,120,135,700,775,803,815,990,1020,l.L],[.38,.38,.6,.6,.38,.33,.5,.55,.4,.32]))
            # Keep a flush transition at the tread, with a narrow, recessed runout.
            edge0=g[:,0 if i<0 else -1]
            dirs=np.stack([d0,d0+i*width*.38,d0+i*width],axis=1)
            v=l.P(s[:,None],dirs)
            v[:,:,2]-=np.array([0,.008,.065])[None,:]
            v[:,0]=edge0
            if l is ramp:crest.trim_ends(s,i,v)
            if i<0 and l in (ramp,north):
                # Turn the gravel shoulders together at the open end of the
                # parking apron. The actual asphalt vertices stay put.
                station=toe if l is ramp else at_foot
                idx=np.argmin(np.abs(s-station))
                blend=1.-smooth(abs(s-station)/2.8)
                v[:,1:,1]+=blend[:,None]*np.array([.25,.65])
                v[:,2,2]-=.020*blend
                apron_ends[l]=v[idx].copy()
            keep=np.ones(len(s)-1,bool)
            if l is ring and i==-1:keep=(s[:-1]>R2-1e-7)&(s[1:]<R1+1.e-7)
            if l is ramp:keep=s[1:]<=(202 if i<0 else 218)+1e-6
            if l is ramp:keep &= (s[1:]<=bank_in+1.e-6)|(s[:-1]>=bank_out-1.e-6)
            junctions.trim(keep,l,s,i)
            if i<0 and l is north:keep&=(s[:-1]<303.-1.e-7)|(s[1:]>338.+1.e-7)
            if i<0 and l is ramp:keep&=s[1:]>toe+1.e-7
            if i<0 and l is north:keep&=s[:-1]<at_foot-1.e-7
            for k,m in [(0,'gutter' if l is main else 'grit'),(1,'grit')]:
                v0=v[:,k:k+2];start=None
                for j,on in enumerate(np.r_[keep,False]):
                    if on and start is None:start=j
                    if not on and start is not None:
                        cuts=[start,j]
                        if l is ramp:cuts[1:1]=[x for x in (np.abs(s-toe).argmin(),np.abs(s-74.).argmin()) if start<x<j]
                        for x,y in zip(cuts,cuts[1:]):
                            piece=v0[x:y+1]
                            mat=m
                            if l is ramp and toe-.01<s[x]<73.99:
                                if k==0:mat='concrete_dim'
                                elif i<0:mat='grit'
                            edge.grid(mat,piece,mapping(piece,2.8),reverse=i<0)
                        start=None
        meshes.append(edge)
    crest.pave(meshes,pavement,mapping)
    parking=pavement('bank_apron')
    a=ramp.points[:len(t),0]
    b=north.points[-len(t):,0][::-1]
    v=np.stack([a,b],axis=1)
    parking.grid('apron',v,mapping(v),reverse=True)
    meshes.append(parking)
    # Two shared quad rows close the 6-7 cm difference to the local terrain.
    seal=np.stack([apron_ends[ramp],apron_ends[north]])
    assert np.array_equal(seal[:,0],v[-1])
    edge_bank=next(o for o in meshes if o.name=='edge_bank')
    edge_bank.grid('grit',seal,mapping(seal,2.8))
    # A single asphalt shoulder outside the east straight. Every boundary vertex
    # is taken directly from its adjoining strip, so there is no stacked road.
    patch=pavement('east_apron')
    sl=ring.stations
    west=np.vstack((ring.points[sl>=R1-1e-7,0],ring.points[(sl>0)&(sl<=R2+1e-7),0]))
    ys=west[:,1]
    t=(ys-ys[0])/(ys[-1]-ys[0])
    x0=main.points[-1,0];x1=river.points[0,0]
    sections=[]
    # The last section of the main road is linear across the width here.
    # Match the extra river columns from the very first shared row.
    for f,q in zip(RIVER_FRACTION,river.points[0]):
        start=np.array([np.interp(f,FRACTION,a) for a in main.points[-1].T])
        sections.append((1-t[:,None])*start+t[:,None]*q)
    throat=np.stack(sections,axis=1)
    assert np.linalg.norm(west[0]-throat[0,-1])>8
    def ease(a,b,s):
        return a[:,None,:]+(b-a)[:,None,:]*np.array(s)[None,:,None]
    strip=ease(throat[:,-1],west,[0,.23,.5,.76,1])
    patch.grid('event',throat,mapping(throat))
    strip[:,:,2]=oval_z(strip[:,:,:2])
    patch.grid('event',strip,mapping(strip))
    meshes.append(patch)
    # Join the port cross-sections verbatim. Add rows between them where
    # the parking pad changes fall, never in the middle of a port edge.
    pad=pavement('ohashi_plaza')
    ports=[river.points[-1],north.points[0],north.points[-1],ramp.points[0]]
    edges=[np.round(inv(p[:,:2])[:,0],7) for p in ports]
    endpts=np.unique(np.r_[-96.,-62.,0.,46.,np.concatenate(edges)])
    us=[]
    for a,b in zip(endpts[:-1],endpts[1:]):
        limit=1.12 if a>21 or a<-79 else (2.5 if a<-28 else 2.15)
        mid=.5*(a+b)
        n=1 if any(min(e)<mid<max(e) for e in edges) else int(np.ceil((b-a)/limit))
        us.extend(np.linspace(a,b,n+1)[:-1])
    us=np.r_[us,endpts[-1]]
    def slab(u,v,bays=False):
        p=br(np.array(u)[:,None],np.array(v)[None,:]);v=xyz(p,base_z(p))
        if bays:
            # Parking bays end at the lip of the light access strip.
            # Give the bays their own faces instead of a coplanar overlay.
            k=np.argmin(abs(u+72.875))
            pad.grid('apron',v[:k+1],mapping(v[:k+1]))
            pad.grid('event',v[k:],mapping(v[k:]))
        else:
            pad.grid('apron',v,mapping(v))
    slab(us,[-17,-15.6,-14,-12.5,-11,-9,-7.5,-6,-4.5,-3.,0.,3.,4.2,5.4,6.6,7.8,9.,10.2,11.4,12.6,13.8,15.,16.5,18.])
    slab(us[us<=0],np.linspace(18.,36.,9),bays=True)
    # The near turf in the south-lawn picture has a rounded corner at the
    # west path, then gradually comes forward further east. Share the path's
    # vertices and the full edge of the apron under the bridge.
    import promenade
    u=us[(us>=-62.)&(us<=0.)]
    x=u[:,None]+(1.-smooth((u+62.)/6.))[:,None]*(promenade.plaza_edge[:5][::-1]+62.)
    depth=4.+4.*(1.-smooth((u+61.)/24.))
    p=br(x,-17.-depth[:,None]*np.linspace(1.,0.,5))
    g=xyz(p,base_z(p))
    pad.grid('apron',g,mapping(g))
    meshes.append(pad)
    junctions.make(meshes,mapping)
    import skyhall
    skyhall.cutlot(meshes,mapping)
    import northlot
    northlot.pavement(meshes,mapping)
    import crossroads
    crossroads.pavement(meshes,mapping)
    promenade.pavement(meshes,mapping)
    import embankment
    embankment.pave(meshes,mapping)
    import town_roads
    town_roads.build(meshes)
    import service_park
    service_park.pave(meshes,mapping)
    import liaison
    liaison.pave(meshes,mapping)
    import kamo_road
    kamo_road.pave(meshes,mapping)
    return meshes
if __name__=='__main__':
    a=make()
    for m in a:
        p,n,u,f=m.collect()
        fs=np.vstack(list(f.values()))
        q=p[fs]
        a,b,c,d=q.transpose(1,0,2)
        signed=np.minimum(np.cross(b-a,c-a)[:,2],np.cross(c-a,d-a)[:,2])
        print(m.name,len(p),len(fs),'min area',round(signed.min(),6))
        if signed.min()<=0:print('bad',q[signed.argmin()])

