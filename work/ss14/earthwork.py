"""Fit the 1 m background terrain to the engineered pavement only inside the work zone."""
from site_data import *
from surfaces import *
from scipy.ndimage import distance_transform_edt, gaussian_filter, minimum_filter
import cv2 as cv
import re
cv.setNumThreads(3)
xmin,xmax,ymin,ymax=-466,1280,-904,836
sy,sx=slice(2048+ymin,2048+ymax),slice(2048+xmin,2048+xmax)
Y,X=np.mgrid[ymin:ymax,xmin:xmax]
xygrid=np.stack((X,Y),axis=-1)
U,V=np.moveaxis(inv(xygrid),-1,0)
def tris(mesh):
    for m,p,f,n,u in mesh.parts:
        yield p[f[:,[0,1,2,0,2,3]]].reshape(-1,3,3)
def rasterize(buf,triangles):
    # Vectorised in blocks, spans include edges. Overpasses retain both levels.
    for k in range(0,len(triangles),384):
        t=triangles[k:k+384]
        mn=np.ceil(t[:,:,:2].min(axis=1)-.00001).astype(int);mx=np.floor(t[:,:,:2].max(axis=1)+.00001).astype(int)
        sz=(mx-mn+1).clip(0);nn=sz[:,0]*sz[:,1]
        if nn.sum()==0:continue
        i=np.repeat(np.arange(len(nn)),nn)
        ids=np.arange(len(i))-np.repeat(np.cumsum(nn)-nn,nn)
        a,b1,c=t[i].transpose(1,0,2)
        x=mn[i,0]+ids%sz[i,0];y=mn[i,1]+ids//sz[i,0]
        dx,dy=x-a[:,0],y-a[:,1]
        u=b1-a;v=c-a
        det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
        assert det.min()>0
        f=(v[:,1]*dx-v[:,0]*dy)/det;g=(-u[:,1]*dx+u[:,0]*dy)/det
        h=a[:,2]+u[:,2]*f+v[:,2]*g
        w=(f>=-1.e-6)&(g>=-1.e-6)&(f+g<=1.000001)
        np.minimum.at(buf,(y[w]-ymin,x[w]-xmin),h[w])
def sample(ground,x,y):
    i=np.int32(np.floor(x));j=np.int32(np.floor(y));dx=x-i;dy=y-j
    i=i-xmin;j=j-ymin
    a,b0,c,d=ground[j,i],ground[j,i+1],ground[j+1,i+1],ground[j+1,i]
    return np.maximum(a*(1-dx)*(1-dy)+b0*dx*(1-dy)+c*dx*dy+d*(1-dx)*dy,
      np.maximum(np.where(dy<dx,a*(1-dx)+b0*(dx-dy)+c*dy,a*(1-dy)+c*dx+d*(dy-dx)),
      np.where(dx+dy<1,a*(1-dx-dy)+b0*dx+d*dy,c*(dx+dy-1)+b0*(1-dy)+d*(1-dx))))
def grid_crossings(meshes,grade,deck):
    # On the two triangulated surfaces the clearance is affine inside
    # every intersection. Test vertices of those intersections: each
    # road corner, every covered terrain vertex and every road edge
    # crossing x, y, x+y or x-y = integer (either terrain diagonal).
    triangles=np.vstack([tri for mesh in meshes if mesh.group=='ss14_surface' for tri in tris(mesh)])
    vertices=triangles.reshape(-1,3)
    a=vertices;b=np.roll(triangles,-1,axis=1).reshape(-1,3)
    nodes=np.minimum(grade,deck)
    active=np.isfinite(nodes)
    out=[a,np.column_stack([X[active],Y[active],nodes[active]])]
    for x,y in ((1,0),(0,1),(1,1),(1,-1)):
        u=a[:,0]*x+a[:,1]*y
        v=b[:,0]*x+b[:,1]*y
        lo=np.floor(np.minimum(u,v)).astype(int)+1
        n=np.maximum(0,np.ceil(np.maximum(u,v)).astype(int)-lo)
        idx=np.repeat(np.arange(len(n)),n)
        cuts=lo[idx]+np.arange(len(idx))-np.repeat(np.cumsum(n)-n,n)
        t=(cuts-u[idx])/(v[idx]-u[idx])
        out.append(a[idx]+t[:,None]*(b[idx]-a[idx]))
    return np.vstack(out)
def groundworks(meshes):
    ground=grid[sy,sx].copy()
    raw=np.frombuffer(ter,dtype=np.uint8,offset=5+2*4096**2,count=4096**2).reshape(4096,4096)
    old=raw[sy,sx];layers=old.copy()
    grade=np.full(ground.shape,np.inf)
    deck=grade.copy()
    for mesh in meshes:
        if mesh.group!='ss14_surface':continue
        for tri in tris(mesh):
            if mesh.name.startswith('road_toyota_ohashi'):rasterize(deck,tri)
            else:rasterize(grade,tri)
    # Keep the lower quay intact under the west edge of the bridge.
    grade[(U>-96.5)&(U<369)&(abs(V)<10)&(grade>16)]=np.inf
    grade[U>=369]=np.minimum(grade,deck)[U>=369]
    if not np.isfinite(grade).any():raise ValueError('empty')
    D,ix=distance_transform_edt(~np.isfinite(grade),return_indices=True)
    close=grade[tuple(ix)]
    # Extend a tangent plane at the edge. Do not extend the slope of a nearby bank over a lower road.
    ref=np.where(D<=2,close,ground)
    y,x=np.gradient(gaussian_filter(ref,.67));px=ix[1];py=ix[0]
    close=close+np.clip((X-xmin-px)*np.clip(x[py,px],-.105,.105)+(Y-ymin-py)*np.clip(y[py,px],-.105,.105),-.32,.32)
    # Kyujo bridge carried the 301 over an automatic cut-and-cover tunnel.
    # Close the terrain holes and grade the approaches before placing the new roof.
    oldholes=(abs(X+140)<11)&(abs(Y+178)<24)&(old==255)
    layers[oldholes]=7
    # A wall behind the asphalt prevents the high shoulder at the old ramp from
    # folding over the open edge of the turn-around.
    mask=(U>-96.5)&(U<46)&(V>-17.5)&(V<36.2)
    center=(X+Y*.052)
    # feather subgrade transitions. Minimum clearance includes terrain quantisation.
    width=5.6+np.minimum(4.,np.abs(ground-close)*1.65)
    width=np.where((X<-125)&(abs(Y+178)<24),3.1,width)
    width=np.where((U>-111)&(U<-90)&(abs(V)<52),3.5,width)
    blend=1.-smooth((D-1.48)/width)
    target=close-.059
    target-=.012*np.clip(D,0,1)
    ground=ground*(1-blend)+target*blend
    # End joins beyond the closed course taper at either end, with clear contact all along the stage.
    gate=(X<-332)&(abs(Y+470)<9)
    ground+=np.where(gate,smooth((-X-332)/5.5)*.048,0.)
    # Grade the actual embankment between the two approaches, line by
    # line. Nearest-road projection alone leaves a vertical ridge where
    # two cross sections compete for the same terrain cells.
    import verges
    verges.slopes(ground,X,Y)
    import embankment
    embankment.formation(ground,layers,D,X,Y,meshes)
    from bank_corner import west_grade
    west_grade(ground,layers,D,X,Y)
    # Release the ground beneath the suspended deck. No fill at the two river crossings.
    m=(U>354)&(U<371)&(abs(V)<11)
    ground[m]=np.minimum(ground[m],bridge.Z(U[m]+96)-.20)
    m=(U>369)&(U<392)&(abs(V)<11)&(D>0)
    ground[m]=np.minimum(ground[m],bridge.Z(U[m]+96)-.137)
    # Asphalt remains a fallback ground model underneath the mesh.
    layers[(D<1.45)]=5
    layers[(D>=1.45)&(D<2.3)]=6
    layers[(D>=2.3)&(D<4.1)&((old==5)|(old==255))]=9
    # Former automatic gateball court and field slabs are removed. Replace their terrain paint.
    old_pitch=(((X>-95)&(X<-17)&(Y>-35)&(Y<92))|((X>-56)&(X<84)&(Y>295)&(Y<475)))&(D>2.3)
    layers[old_pitch]=9
    # Under the main bridge a direct support slab and no floating stripe of roadway paint.
    under=(U>-94)&(U<356)&(abs(V)<6)&(D>2.3)&(old==5)
    layers[under]=1
    out=np.uint16(np.round(ground*65536/70))
    ground=out.astype(float)*70/65536
    from civil import prepare
    prepare(ground,layers,D,X,Y,U,V)
    # Check both possible BeamNG terrain cell diagonals. Correct only offending nodes.
    p=grid_crossings(meshes,grade,deck)
    active=(p[:,0]>-330)
    for it in range(3):
        h=sample(ground,*p[:,:2].T)
        err=p[:,2]-h
        hit=(err<.022)&active
        if not hit.any():break
        i,j=np.floor(p[hit,:2]).astype(int).T
        for dx in [0,1]:
            for dy in [0,1]:
                at=(j+dy-ymin,i+dx-xmin)
                np.minimum.at(ground,at,ground[at]-.026+err[hit])
    print('grade check',len(p),'samples. Before final quantisation',np.round(np.percentile(err[active],[0,2,50,98,100]),4),'m',flush=True)
    out=np.uint16(np.round(ground*65536/70));ground=out.astype(float)*70/65536
    if np.min(p[active,2]-sample(ground,*p[active,:2].T))<.020:
        raise ValueError('terrain too close to the engineered surface')
    # Material tint is generated from a procedural description of the cleared surface.
    # Color cover only, never height noise.
    rgb=cv.imdecode(np.frombuffer(z.read(b+'art/terrains/terrain.png'),np.uint8),cv.IMREAD_COLOR)
    painted=rgb[::-1][sy,sx]
    # Preserve the existing course tints when extending the edit area east.
    n=776-xmin
    sm=np.empty_like(ground)
    for i,q in enumerate((sm[:,:n],sm[:,n:])):
        q[:]=gaussian_filter(np.random.default_rng(14+i).normal(size=q.shape),2.55)*44
    turf=np.clip(np.array([55,95,88])+sm[...,None],0,255)
    source=painted.copy().astype(float)
    mixed=np.clip((3.3-D)*.52,0,1)[...,None]
    mat=np.where((D<=.8)[...,None],np.array([72,73,75]),np.array([77,88,92])+sm[...,None])
    restore=old_pitch|under|((D<5.5)&(D>1)&(old==5))
    source[restore]=turf[restore]
    from park import mark_fields
    mark_fields(X,Y,U,V,D,ground,layers,source,sm)
    from canal import canal_ground
    canal_ground(ground,layers,source,sm,X,Y,D)
    from yahagi import channel
    channel(ground,layers,source,sm,X,Y,D)
    import town_roads
    town_roads.edge_grade(ground,layers,D,X,Y,meshes)
    town_roads.landscape(X,Y,D,layers,source,sm)
    import liaison
    liaison.verges(ground,X,Y,D,layers,source,sm)
    import kamo_fields, kamo_river
    kamo_fields.colours(X,Y,ground,layers,source,sm,D)
    kamo_river.grade(ground,layers,D,source,sm,X,Y)
    kamo_fields.farm_lane(X,Y,ground,layers,source,sm,D)
    # The shoulders also cross oblique terrain cells. Keep a small recess
    # under the asphalt after blending the six distant road ends.
    east=p[(p[:,0]>647.) & (p[:,1]>-190.) & (p[:,1]<318.)]
    clear=east[:,2]-sample(ground,*east[:,:2].T)
    hit=clear<.009
    i,j=np.floor(east[hit,:2]).astype(int).T
    for dx,dy in ((0,0),(1,0),(0,1),(1,1)):
        cells=(j+dy-ymin,i+dx-xmin)
        np.minimum.at(ground,cells,ground[cells]+clear[hit]-.009)
    out=np.uint16(np.round(ground*65536/70));ground=out.astype(float)*70/65536
    painted[:]=np.uint8(np.clip((1.-mixed)*source+mixed*mat,0,255))
    nw=bytearray(ter)
    orig=np.frombuffer(nw,dtype='<u2',count=4096**2,offset=5).reshape(4096,4096)
    orig[sy,sx]=out
    layer=np.frombuffer(nw,dtype='u1',count=4096**2,offset=5+2*4096**2).reshape(4096,4096)
    layer[sy,sx]=layers
    print('graded cells',int(np.sum(abs(grid[sy,sx]-ground)>.0001)),'repaired hole cells',int(oldholes.sum()),'remaining holes near stage',int(np.sum((layers==255)&(D<3))))
    def png(im):return cv.imencode('.png',im,[cv.IMWRITE_PNG_COMPRESSION,2])[1].tobytes()
    changed={b+'art/terrains/terrain.ter':bytes(nw),b+'art/terrains/terrain.terrainheightmap.png':png(orig[::-1]),b+'art/terrains/terrain.png':png(rgb)}
    return SimpleNamespace(files=changed,h=ground,d=D,layers=layers,deck=deck,plan=grade)
if __name__=='__main__':
    import paving
    m=paving.make()
    s=groundworks(m)
    for x in [(-140,-178),(-79,280),(-85,255),(-68,253),(-116,221),(-85,217),(-21,209),(-87,326)]:
        print(x,at(*x),s.h[x[1]-ymin,x[0]-xmin])

