"""The narrow low-flow bed of the Kamo under the two stadium approach roads."""
import numpy as np
from surfaces import smooth
from scipy.interpolate import PchipInterpolator as Pchip
from fabric import unit,xyz,Z,Mesh
from ohashi import spacing,slab

# Northings of the dark water line. OpenStreetMap follows the wider
# maintenance reserve. The low flow channel is offset towards the stadium.
course=Pchip(*np.array([(272.,-342.2),(286.,-320.85),(306.303,-292.288),
  (320.4,-269.6),(331.9,-242.6),(342.,-222.4),(356.,-204.2),
  (378.,-187.2),(402.,-173.6),(414.,-166.7),(472.,-134.5),
  (534.,-101.7),(599.,-66.5),(660.,-33.24),(722.,.53),(753.,15.68),
  (788.,34.33),(823.,54.1),(884.,97.93),(927.,131.7),
  (953.,145.12),(979.,149.13),(1015.812,155.836),(1035.693,154.767)]).T)
# Leave the far upstream/downstream joining points on the existing water.
stage=Pchip(*np.array([(274.,7.35),(286.,9.219),(301.,9.59),(325.,9.62),(380.,9.62),
     (540.,9.729),(760.,10.33),(837.,10.48),(900.,10.56),(950.,10.65),
     (990.,11.31),(1015.812,12.779),(1035.693,12.944)]).T)
def bed(x):
    return xyz(np.stack([x,course(x)],axis=-1),stage(x))
def offset(x,y):
    # Signed distance in the local cross section, positive to the north.
    t=np.clip(x,280.,1035.)
    for _ in range(3):
        g=course(t,1)
        t=np.clip(t+((x-t)+(y-course(t))*g)/(1.+g*g),278.,1036.)
    return t,((y-course(t))-(x-t)*course(t,1))/np.hypot(1.,course(t,1))
def water(src):
    a=next(v for v in src if v.get('name')=='river_18')
    b=next(v for v in src if v.get('name')=='river_19')
    x=spacing(1015.812,286.,4.23)
    w=4.48+1.02*np.sin((x-306.)/115.)**2+6.7*smooth((x-961.)/55.)
    nodes=np.c_[bed(x),w,np.broadcast_to([.87,0.,0.,1.],(len(x),4))].round(5).tolist()
    a['nodes']=[a['nodes'][0]]+nodes
    b['nodes']=[nodes[-1]]+[p for p in b['nodes'] if p[0]<280.]
    b['position']=b['nodes'][0][:3]
    return src

def grade(ground,layers,d,source,noise,X,Y):
    selected=(X>263)&(X<1022)&(Y>-346)&(Y<186)
    selected[selected]=abs(Y[selected]-course(X[selected]))<78.
    x,y=X[selected],Y[selected]
    t,v=offset(x,y)
    w=abs(v)
    z=stage(t)
    # Under an ordinary embankment the bottom is recessed. At both
    # bridges maintain the same clear opening under the slab and its verges.
    taper=smooth((t-286.)/19.)*smooth((1015.812-t)/31.)
    bridge=(abs(t-333.)<21.) | (abs(t-754.)<21.7)
    bank=np.where(v>0.,12.95,17.62)
    wall=smooth((bank+1.5-w)/5.4)*taper
    h=ground[selected]
    level=z-.385+.997*smooth((w-1.74)/2.04)+.063*np.maximum(0.,w-3.78)
    level+=1.41*smooth((w-9.2)/6.4)
    width=np.where(bridge,18.1,bank)
    wall=np.where(bridge,np.maximum(wall,smooth((width-w)/6.69)*taper),wall)
    dst=d[selected]
    wall*=np.where(bridge,1.,smooth((dst-1.25)/3.45))
    h+=wall*(np.minimum(level,h+np.where(dst>4.92,1.16,0.))-h)
    # Keep the designed bed dry on the flanks, with the surface below the deck.
    f=(w<4.2)&(t>298.)&(t<973.)
    h[f]=level[f]
    ground[selected]=h
    c=source[selected]
    cell=layers[selected]
    k=(wall>.14)&(w<16.3)
    cell[k]=9
    c[k]=np.array([54.,98.,86.])+noise[selected][k,None]*1.34
    cell[k&(w<3.71)]=7
    c[k&(w<3.71)]=np.array([71.,80.,81.])+noise[selected][k&(w<3.71),None]
    layers[selected]=cell
    source[selected]=c

