"""Southwest bank at Toyota Ohashi. The two flights and diagonal path meet
at shared corners. Heights are broad landings from GSI DEM1A. Individual
steps are inferred. The sloping collision ramp is distinct from the treads.
"""
import numpy as np
from ohashi import *
from crossroads import pos, sidewalk, node_rows
from scipy.interpolate import PchipInterpolator as Pchip

# Across the levee from the guard rail to the park. Units are local metres.
# Each pair of points delimits one path. S increases southwards.
lines=np.array([
# S      upper path      diagonal         lower path
[17.,   -105.38,17.56,   -95.06,12.37,   -78.2,12.26],
[24.,   -106.17,17.49,   -92.89,12.34,   -76.6,12.26],
[32.,   -107.25,17.25,   -90.93,12.27,   -75.0,12.22],
[39.4,  -108.28,16.96,   -89.38,12.24,   -74.2,12.19],
[67.7,  -107.54,15.90,   -96.71,13.54,   -76.06,12.16],
[74.2,  -107.24,15.61,   -98.26,13.82,   -76.45,12.13],
[83.,   -106.10,15.28,  -100.38,14.14,   -77.02,12.09],
[99.9,  -105.88,14.61,  -103.46,14.61,   -78.03,11.99],
[101.,  -105.88,14.61,  -103.46,14.61,   -78.08,11.98]])
spine=Pchip(lines[:,0],lines[:,1:],axis=0)
# The asphalt rounds back towards the footpath behind the western lamp.
# The grass in the lawn photograph extends behind the front row.
plaza_edge=np.array([-62.,-61.6,-61.32,-61.12,-60.91,-62.12,-64.27,-66.9,-68.57,-69.65,-70.49,-71.42])
def control(s):
    a,ha,b,hb,c,hc=spine(s)
    u=np.array([a-.96,a+.96,b-.94,b+.94,c-2.2,c+2.2])
    z=np.repeat([ha,hb,hc],2)
    t=s+(u+105.6)*.093*smooth((s-39.4)/22.)
    p=xyz(br(u,-t),z)
    if s==17.:
        p[2:]=xyz(p[2:,:2],base_z(p[2:,:2]))
    # Pick up the eastern edge of the actual municipal sidewalk.
    rows=node_rows()
    pts=sidewalk(rows)
    q=np.array([np.interp(s,rows,c) for c in pts.T])
    return np.vstack([q,p])
def panels(a,b,n):
    f=np.linspace(0.,1.,n+1)
    return a[:,None,:]+f[None,:,None]*(b-a)[:,None,:]
def pavement(ms,mapping):
    m=Mesh('road_south_promenade','None','ss14_surface')
    detail=Mesh('promenade_risers','None','ss14_crossings')
    ms.extend([m,detail])
    def fill(p,mat='concrete',n=1):
        v=panels(p[:,0],p[:,1],n)
        m.grid(mat,v,mapping(v,3.35));m.col.grid(mat,v,mapping(v,3.35))
    def flight(p,n,middle=False):
        a=p[:,0];b=p[:,1]
        base=panels(a,b,n)
        m.col.grid('concrete',base,mapping(base))
        # Every row shares the same tread edge. Rise changes continuously
        # across the broad fan. Flat landings at both ends have no overlap.
        z=np.linspace(a[:,2],b[:,2],n).T
        for i in range(n):
            q=base[:,i:i+2].copy()
            q[:,:,2]=z[:,i,None]
            m.grid('concrete',q,mapping(q))
            if i:
                v=np.repeat(q[:,:1],2,axis=1)
                v[:,0,2]=z[:,i-1]
                detail.grid('concrete_dim',v,mapping(v+v[:,:,2,None]*D))
        for j in [0,-1]:
            detail.beam('concrete',a[j]-.019*Z,b[j]-.019*Z,.108,.475)
        if middle:
            j=len(a)//2
            line=a[j]+(b[j]-a[j])*np.linspace(.035,.965,8)[:,None]
            detail.beam('alloy',line[0]+Z,line[-1]+Z,.065)
            detail.beam('alloy',line[0]+.56*Z,line[-1]+.56*Z,.046)
            detail.beam('alloy',line-.13*Z,line+Z,.068)
            detail.col.beam('alloy',line[0]+.496*Z,line[-1]+.496*Z,.072,1.09)
    rows=[
      ([17.,19.,21.,23.,25.,27.,29.,31.,33.,35.,37.,39.4],'plaza'),
      (np.linspace(39.4,66.68,13),'grass'),
      ([66.68,68.71],'middle'),
      (np.linspace(68.71,98.88,16),'grass'),
      ([98.88,100.92],'lower')]
    for sam,kind in rows:
        a=np.stack([control(s) for s in sam])
        for j in range(6):
            v=a[:,j:j+2]
            if j%2==1:fill(v,'concrete' if j<5 else 'court_border',1 if j<5 else 2)
            elif kind=='grass':
                fill(v,'verge_turf',3 if j==0 else 6)
            elif j==2 and kind=='plaza':flight(v,30,True)
            elif j==0 and kind=='lower':flight(v,13)
            elif j==2 and kind=='middle':flight(v,15)
            elif j==4 and kind=='middle':flight(v,9)
            elif j==4 and kind=='lower':flight(v,16)
            elif j==0 and kind=='middle':flight(v,5)
            else:fill(v,'concrete',3)
    # Fascias at the outside edges prevent visible gaps above the grass.
    def wall(p,depth=.69,rev=False):
        v=np.stack([p-Z*depth,p],axis=1)
        detail.grid('concrete_dim',v,reverse=rev)
        detail.col.grid('concrete',v,reverse=rev)
    for sam,kind in rows:wall(np.stack([control(s)[-1] for s in sam]),.74,True)
    wall(control(100.92),.83)
    wall(control(17.)[2:4],5.50,True)
    corner(m,detail,mapping)
    # Close the remainder of the plaza to its southern lip at V=-17.
    p=np.stack([control(s)[-1] for s in rows[0][0]])
    x=plaza_edge
    q=br(x,-np.array(rows[0][0]));q=xyz(q,base_z(q))
    fill(np.stack([p,q],axis=1),'apron',3)
    wall(q[4:],.72,True)
    wall(np.vstack([p[-1],q[-1]]))
def corner(m,detail,mapping):
    from civil import west_grade
    rows=node_rows()
    mask=(rows>=10.38)&(rows<=17.)
    west=sidewalk(rows)[mask]
    s=rows[mask]
    mix=(s-10.38)/(17.-10.38)
    a=control(17.)
    cols=[west]
    for i in (1,2):
        x=inv(a[i,:2])[0]
        z=(west_grade(x)+.113)*(1.-mix)+a[i,2]*mix
        cols.append(xyz(br(x,-s),z))
    p=np.stack(cols,axis=1)
    m.grid('concrete',p,mapping(p))
    m.col.grid('concrete',p,mapping(p))
    wall=np.stack([p[:,-1]-4.1*Z,p[:,-1]],axis=1)
    for o in (detail,detail.col):o.grid('concrete_dim',wall,reverse=True)
    # Face the toe of the abutment. The upper lookout and the space below
    # the deck are independent collision levels.
    x=np.array([-101.,-99.91,-98.,-96.])
    v=br(x[None,:],-np.array([6.91,10.2,13.,17.])[:,None])
    pad=xyz(v,base_z(v))
    m.grid('apron',pad,mapping(pad));m.col.grid('apron',pad,mapping(pad))
    w=xyz(br(-99.87,np.array([-6.87,-10.16,-13.,-17.])),np.array([15.68,15.68,15.51,15.35]))
    for o in [detail,detail.col]:
        o.sweep('concrete',w,D,Z,slab(-.44,.02,-4.62,.088),caps=True)
    band=np.stack([p[:,-1]-.04*Z,p[:,-1]-.16*Z+1.74*D],axis=1)
    for o in [detail,detail.col]:
        o.grid('concrete',band)
        o.grid('concrete_dim',np.stack([band[:,-1]-3.12*Z,band[:,-1]],axis=1),reverse=True)
    # Steel rail follows the outer edge of the lookout and turns onto the deck.
    x=np.linspace(-103.71,-96.,6)
    r=xyz(br(x,-10.18),west_grade(x)+.114)
    b=p[:,-1][::-1]+.67*D-.06*Z
    line=np.vstack([b,r])
    n=unit(np.cross(Z,np.gradient(line,axis=0)))
    for rise in [.12,.53,1.092]:
        detail.sweep('porcelain',line+rise*Z,n,Z,slab(-.042,.042,-.042,.042),caps=True)
    detail.beam('porcelain',line-Z*.104,line+Z*1.113,.115)
    detail.col.sweep('concrete',line+.5*Z,n,Z,slab(-.037,.037,-.612,.612),caps=True)
if __name__=='__main__':
    from paving import mapping
    from earthwork import tris
    ms=[];pavement(ms,mapping)
    for m in ms:
        print(m.name,len(m),len(m.col))
        if m.group=='ss14_surface':
            for ii,t in enumerate(tris(m)):
                z=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]
                assert np.min(z)>1.e-7,(ii,z.min())

