"""Yahagi River. Join the simulated channel upstream and downstream of
Shirahama. The waterline follows the GSI aerial image. Depth is an estimate.
"""
from surfaces import *
# Map Y, west and east water edges. The meanders outside the orthophoto
# join the original OSM river polygon at the adjoining BeamNG river nodes.
limits=np.array([
 (-864.04,142.,232.3),(-820.,121.,226.),(-772.,98.,188.),(-730.,78.,169.5),
 (-690.,59.4,139.1),(-650.,40.,118.),(-610.,22.,96.),(-573.,9.,72.),
 (-546.,-.5,61.),(-511.,-11.,55.),(-478.,-15.5,51.),(-447.,-13.,46.),
 (-417.,-10.5,43.),(-386.,-16.,40.5),(-351.,-25.,45.),(-317.,-31.,56.),
 (-292.,-26.,61.),(-255.,-13.,68.),(-217.,-2.,73.),(-182.,15.,79.3),
 (-148.,22.,86.),(-119.,27.,90.),(-94.,39.,95.),(-73.,44.,101.),
 (-39.,39.,108.),(-15.,43.,112.),(9.,48.,121.),(32.,53.3,126.),
 (64.,64.,124.),(91.,73.,130.),(113.,78.,142.),(133.,83.,150.),
 (158.,88.,152.),(183.,92.,158.7),(213.,99.,165.),(245.,104.6,170.),
 (269.,111.,173.),(301.,116.,177.),(330.,120.,181.),(365.,125.,187.),
 (405.,126.5,192.),(440.,126.,195.2),(465.,127.,195.),(498.,128.,194.),
 (530.,131.,194.),(556.,134.,195.),(586.,148.,207.),(616.,174.,219.),
 (648.,182.,222.),(676.,178.,220.),(705.,166.,217.),(731.,155.,212.),
 (754.,141.5,205.),(779.887,128.9,193.86)])
yLO=limits[0,0];yHI=limits[-1,0]
banks=PchipInterpolator(limits[:,0],limits[:,1:],axis=0)
level=PchipInterpolator([yLO,-600.,-350.,-185.,50.,200.,500.,yHI],[4.16,4.519,4.784,4.963,5.108,5.20,5.325,5.425])
def margins(x,y):
    y=np.clip(y,yLO,yHI)
    a=banks(y)
    return np.minimum(x-a[...,0],a[...,1]-x)
def channel(ground,layers,source,sm,X,Y,D):
    # Only edit the river bed and a short transition over the banks. The
    # course and overpasses are independent of this terrain.
    y=Y[:,0];z=level(np.clip(y,yLO,yHI))[:,None]
    a=banks(np.clip(y,yLO,yHI))
    d=np.minimum(X-a[:,0:1],a[:,1:2]-X)
    blend=smooth((d+9.)/5.)*smooth((Y-yLO+18.)/66.)*smooth((yHI+18.-Y)/58.)
    blend*=smooth((D-7.)/12.)
    water=d>0
    bed=z-.085-.158*np.clip(d,0.,4.)-1.105*smooth((d-4.)/19.)+.022*sm
    dry=np.maximum(z+.077-.12*d,ground)
    beach=z+.11-.187*d
    bank=beach+(dry-beach)*smooth((-d-.5)/3.2)
    t=np.where(water,np.minimum(z-.02,bed),bank)
    ground+=(t-ground)*blend
    for cond,c in [(water,[55,76,72]),((-2.3<d)&(d<=0),[96,111,115])]:
        mask=cond&(blend>.28)
        layers[mask]=6
        source[mask]=np.array(c)+sm[mask,None]
    mid=(Y>=-575)&(Y<=560)
    print('Yahagi exposed bed cells',np.count_nonzero(mid&(d>1.4)&(ground>=z)),'water cells',np.sum(mid&water),'nearest track pavement',round(float(D[water].min()),1),flush=True)
def water(arr):
    r=next(o for o in arr if o.get('name')=='river_23')
    y=np.linspace(yHI,yLO,164)
    edges=banks(y)
    mid=edges.mean(axis=1)
    grad=np.gradient(mid,y)
    width=(edges[:,1]-edges[:,0]+14.5+6.*np.exp(-((y+15.)/47.)**2))/np.sqrt(1.+grad**2)
    # Overlap each neighbouring river by just the native end section.
    width[:2]=[66.4,68.7]
    width[-2:]=[95.8,92.1]
    z=level(y)
    r['nodes']=np.c_[mid,y,z,width,np.broadcast_to(np.array([4.,0.,0.,1.]),(len(y),4))].round(5).tolist()
    r.update(position=r['nodes'][0][:3],baseColor=[42,79,76,255],depthGradientMax=3.25,clarity=.23,
             reflectivity=.32,overallWaveMagnitude=.014,overallRippleMagnitude=.56,
             underwaterColor=[45,73,63,234],waterFogDensity=.42)
    return arr
