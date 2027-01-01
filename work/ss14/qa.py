from surfaces import *
import json,shutil,sys
from pathlib import Path
q=Path('../../../../../../temp/ss14_qa/current')
(q/'lua/ge/extensions').mkdir(parents=True,exist_ok=True)
shutil.copyfile('ss14qa.lua',q/'lua/ge/extensions/ss14qa.lua')
pts=[];tags=[]
for line,s in stageparts():
    for k in [-1.12,0,1.12]:
        points=line.P(s,(2.15 if line is bridge else 0)+k)
        pts.extend(points.round(5).tolist())
        tags.extend([[line.name,k,round(t,3)] for t in s])
Path('ray_labels.json').write_text(json.dumps(tags))
(q/'test_points.json').write_text(json.dumps(pts))
views=[
 ['ss_start',-198,-446,10.75,-167,-441,10.2,61],
 ['ss_park',5,-62,43,-50,32,10.8,64],
 ['ss_ramp',-83,255,14,-79.5,295,14,57],
 ['ss_wide',-195,102,104,70,213,15,65],
 ['ss_stadium',235,170,34,440,55,31,62]]
if len(sys.argv)>1:views=json.loads(Path(sys.argv[1]).read_text())
(q/'qa_views.json').write_text(json.dumps(views))
print('qa',len(pts),len(views))
checks=[];ctags=[]
def add(label,origin,direction,target):
    checks.append([*np.round(origin,5),*np.round(direction,7),target]);ctags.append(label)
for line,sr in stageparts():
    for s in sr[::3]:
        d=2.15 if line is bridge else 0.
        p=line.P(s,d);lat=line.N(s)
        for v in [-1,1]:
            add([line.name,float(s),v],p+[0,0,.495],np.r_[lat*v,0],1.39)
        add([line.name,float(s),0],p+[0,0,.15],[0.,0.,1.],2.18)
if Path('block_layout.json').exists():
    for name,x,y,z,v1,v2,v3,w in json.loads(Path('block_layout.json').read_text()):
        lat=np.r_[unit([-v2,v1]),0.]
        for side in [-1,1]:
            add([name,side,'water'],np.array([x,y,z+.356])+lat*side*.65,-side*lat,.875)
for u in [-59.,128.,188.,305.]:
    p=bridge.P(u+96.,2.06)
    add(['barrier',u,'fixed'],p+[0,0,.382],np.r_[bn,0],3.1)
for s0 in [150.,282.,543.,727.]:
    d=1 if s0>245 else -1
    p=main.P(s0,0.)
    add(['w_beam',s0,'fixed'],p+[0,0,.592],np.r_[main.N(s0)*d,0],5.)
for u,v,d in [(-80.,0.,-1),(-21.,0.,-1),(9.,0.,1),(9.,0.,-1)]:
    xy=br(u,v);p=np.r_[xy,base_z(xy)]
    add(['overhead',u,'roof'],p+[0,0,.3],[0.,0.,1.],8.)
for l,t in [(bridge,bridge.samples(.5,finish,bridge.L)),(runout,runout.samples(.5,0.,runout.L))]:
    for s0 in t:
        d=2.15 if l is bridge else 1.85
        p=l.P(s0,d)
        add([l.name,float(s0),'runout'],p+[0,0,1.65],[0.,0.,-1.],4.22)
        add([l.name,float(s0),'sky'],p+[0.,0.,.2],[0.,0.,1.],4.08)
        for side in [-1,1]:
            add([l.name,float(s0),'edge'],p+[0.,0.,.49],np.r_[l.N(s0)*side,0],1.36)
# Sample the two wheel paths, centre line and headroom of the arrival loop separately.
from skyhall import pregrid
from props_audit import load
ms,w=load()
st=pregrid.samples(.34)
for d in [-1.12,0,1.12]:
    xy=pregrid(st,d)
    p=np.c_[xy,w.surface(xy)]
    for k,s0 in enumerate(st):
        add(['regroup',float(s0),'inbound'],p[k]+[0.,0.,1.65],[0.,0.,-1.],3.51)
        if d==0:
            add(['regroup',float(s0),'inbound_roof'],p[k]+[0.,0.,.14],[0.,0.,1.],2.2)
            for sign in (-1,1):add(['regroup',float(s0),'inbound_side'],p[k]+[0.,0.,.48],np.r_[pregrid.N(s0)*sign,0],1.29)
# Drive beyond the terminal asphalt onto the generated terrain, just
# downstream of the final pedestrian crossing. Test both sides of the seam.
for d in np.linspace(-6.06,6.06,33):
    for t in [-.048,-.008,.008,.048,.3,.82]:
        p=runout.P(runout.L,d)
        p=p+np.r_[t*runout.T(runout.L),0.]
        add([round(float(d),4),t,'join'],p+[0.,0.,1.65],[0.,0.,-1.],3.37)
# West side street under Toyota Ohashi. Verify the opening rather
# than the high deck recorded by the DEM at this location.
from west_tunnel import axis,pavement
from fabric import xyz
for v in np.arange(-16.,16.1,.33):
    for d in [-2.48,-1.25,0.,1.24,2.48]:
        a=xyz(br(axis(v)+d,v),pavement(v)-abs(d)*.009)
        add([round(float(v),2),d,'passage'],a+[0.,0.,1.65],[0.,0.,-1.],3.54)
        add([round(float(v),2),d,'portal'],a+[0.,0.,.1],[0.,0.,1.],7.2)
# Both opposite carriageways of Route 301 over Sky Hall's channel.
from route301 import strip
for sign in [-1,1]:
    x,arr=strip(sign)
    for side in [.158,.332,.67,.841]:
        for a,b0 in zip(arr[:-1],arr[1:]):
            k=side*2.
            g=np.stack([a[0],(a[0]+a[1])*.5,a[1]])
            h=np.stack([b0[0],(b0[0]+b0[1])*.5,b0[1]])
            ii=int(k);k-=ii
            for t in [.014,.25,.5,.75,.986]:
                if t>=k:p=(1-t)*g[ii]+(t-k)*h[ii]+k*h[ii+1]
                else:p=(1-k)*g[ii]+(k-t)*g[ii+1]+t*h[ii+1]
                key=[round(float(p[0]),4),sign*side]
                add(key+['carriageway'],p+[0.,0.,1.65],[0.,0.,-1.],3.54)
                add(key+['highway_roof'],p+[0.,0.,.11],[0.,0.,1.],3.98)
from width_test import make
new,labels=make(w)
checks.extend(new);ctags.extend(labels)
Path('clearance_tags.json').write_text(json.dumps(ctags))
(q/'clearance.json').write_text(json.dumps(checks))
print(len(checks),'other collision checks')

