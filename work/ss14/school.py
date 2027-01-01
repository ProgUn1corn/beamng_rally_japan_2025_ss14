"""Motoshiro school block on the right of the start and the south footbridge.
Outer bays and wall heights follow PLATEAU Toyota building records 154909,
154904 and 153151. Openings are visual estimates from the rally photographs.
"""
from surfaces import *
from fabric import *
from site_data import z,b
from lxml import etree as et
from ohashi import spacing,ellipse,slab
T=xyz(main.T(44.),0.)
L=np.cross(Z,T)
origin=xyz(main(44.),0.)-44.*T
def pt(u,d,h):
    return origin+np.asarray(u)[...,None]*T+np.asarray(d)[...,None]*L+np.asarray(h)[...,None]*Z
def trim(work):
    # The automatically generated tile spans other properties as well.
    # Remove only faces inside the school lot, in both LODs and the proxy.
    fn=b+'map_assets/custom_assets/osm_objects/buildings/bld_-1_-2.dae'
    doc=et.fromstring(z.read(fn));cnt=[]
    for node in doc.findall('.//{*}geometry'):
        mesh=node.find('{*}mesh')
        src=mesh.find('{*}vertices/{*}input[@semantic="POSITION"]').get('source')[1:]
        p=np.fromstring(mesh.find('{*}source[@id="'+src+'"]/{*}float_array').text,sep=' ').reshape(-1,3)+[-128,-384,0]
        s,d=((p-origin)@np.c_[T,L]).T
        flag=(s>=16.)&(s<=110.)&(d<-7.)&(d>-56.)
        removed=remain=0
        for a in mesh.findall('{*}triangles'):
            assert all(k.get('offset')=='0' for k in a.findall('{*}input'))
            inds=a.find('{*}p')
            faces=np.fromstring(inds.text,sep=' ',dtype=int).reshape(-1,3)
            cut=flag[faces]
            assert (cut.all(axis=1)==cut.any(axis=1)).all()
            v=faces[~cut[:,0]]
            removed+=len(faces)-len(v)
            remain+=len(v)
            if not len(v):
                mesh.remove(a);continue
            inds.text=' '.join(map(str,v.ravel()))
            a.set('count',str(len(v)))
        assert removed and remain
        cnt.append((removed,remain))
    work.files[fn]=et.tostring(doc,encoding='UTF-8',xml_declaration=True)
    print('School tile faces removed / retained',cnt,flush=True)
def buildings(m,detail):
    def block(a,b,d0,d1,h,mat='chalk',roof='school_roof'):
        mid=pt((a+b)/2.,(d0+d1)/2.,(8.25+h)*.5)
        x=(b-a)*T;y=(d1-d0)*L;z=(h-8.25)*Z
        m.box(mat,mid,x,y,z)
        m.col.box('concrete',mid,x,y,z)
        m.box(roof,mid+(.5*z+.097*Z),x+.159*T,y+.17*L,.194*Z)
        peak=pt((a+b)/2.,d1+.024,h+.281)
        m.box(mat,peak,x+.054*T,L*.143,.576*Z)
        m.box('porcelain',peak+.303*Z,x+.129*T,.194*L,.047*Z)
    def glazing(o,v,n,w,h,split=4,walk=False):
        # v runs to the right as seen from outside; front is -v cross Z.
        co=o+.036*n
        m.box('window_border',co,v*w,n*.10,h*Z)
        glass=co+.071*n
        m.box('window_glass',glass,(w-.116)*v,n*.046,(h-.124)*Z)
        mid=glass+n*.027
        m.box('aluminium',mid+.219*h*Z,v*(w-.094),n*.068,.054*Z)
        m.box('aluminium',mid+np.linspace(-w*.5,w*.5,split+1)[:,None]*v,v*.052,n*.071,h*Z)
        m.box('chalk',mid-h*.5*Z,(w+.166)*v,n*.33,.082*Z)
        if walk:
            floor=o-.5*h*Z+n*.436
            m.box('chalk',floor-.079*Z,v*(w+.226),n*1.02,.149*Z)
            detail.box('porcelain',floor+n*.91+.946*Z,v*(w+.12),n*.069,.062*Z)
            rib=floor+n*.91+np.linspace(-.5*w,.5*w,round(w/.174)+1)[:,None]*v
            detail.box('porcelain',rib+.467*Z,.033*v,.045*n,.94*Z)
    def window_bays(a,b,d,k,levels,s=1.82):
        w=(b-a)/k
        for i in range(k):
            x=a+(i+.5)*w
            for j,l in enumerate(levels):
                glazing(pt(x,d,l),T,L,w-.424,s,4,walk=j==0)
        for x in [a+.21,b-.17]:
            m.box('jamb',pt(x,d+.127,(9.+levels[-1])*0.5),T*.395,L*.36,Z*(levels[-1]-9.+2.81))
            detail.tube('alloy',pt(x-.1,d+.411,9.29),pt(x-.1,d+.411,levels[-1]+1.21),.065,7)
    # Northern teaching wing, with the recessed open corridor and eaves.
    block(22.58,46.98,-22.81,-11.06,20.71)
    block(46.98,63.05,-22.91,-10.55,20.72)
    block(49.44,57.53,-10.55,-9.699,20.96,'chalk')
    window_bays(22.88,46.71,-11.06,5,[11.52,15.21,18.89])
    window_bays(49.81,57.23,-9.699,2,[11.54,15.23,18.92],1.79)
    window_bays(57.69,62.85,-10.55,1,[11.51,15.201,18.88],1.79)
    for x in [47.5,48.5]:
        for z in [11.77,15.46,19.12]:
            glazing(pt(x,-10.55,z),T,L,.76,2.09,1)
    for u,d,side in [(63.05,-22.91,1),(22.58,-22.81,-1)]:
        for low in [d+2.96,d+8.48]:
            for z in (11.52,15.21,18.89):glazing(pt(u,low,z),-side*L,side*T,4.09,1.79)
    # Rear school, annex and transverse corridor stay behind the near elevation.
    block(20.26,76.65,-54.28,-42.4,20.78)
    block(38.23,49.24,-42.4,-35.46,20.82)
    block(57.36,76.65,-42.4,-35.5,20.68)
    window_bays(57.83,76.35,-35.50,4,[11.59,15.26,18.96])
    for level in [11.4,15.14]:
        x0=pt(43.6,-22.75,level);x1=pt(58.2,-36.,level)
        m.beam('window_glass',x0,x1,3.07,3.14)
        overhang=unit(x1-x0)*.118
        m.beam('chalk',x0+1.64*Z-overhang,x1+1.64*Z+overhang,3.3,.31)
        m.col.beam('concrete',x0,x1,3.1,3.73)
    # Single-storey link and gym. The tall north and east windows are inset
    # behind paired columns, as seen over the hedge from the initial curve.
    block(78.62,80.68,-47.,-11.77,12.73)
    block(78.66,101.89,-51.68,-47.,12.7)
    block(80.68,108.05,-47.,-10.83,19.32,'gym_wall')
    for a,b,v,n,num in [(pt(80.81,-10.83,0),pt(107.91,-10.83,0),T,L,6),
                        (pt(108.05,-11.,0),pt(108.05,-46.84,0),-L,T,8),
                        (pt(80.68,-46.87,0),pt(80.68,-11.03,0),L,-T,8)]:
        w=np.linalg.norm(b-a)/num
        for i in range(num):
            c=a+v*(i+.5)*w
            glazing(c+Z*16.8,v,n,w-.624,2.88)
            m.box('jamb',c+Z*12.95+n*.104,v*(w-.627),.192*n,Z*3.61)
            m.box('window_border',c+Z*14.86+n*.232,v*(w-.46),.072*n,Z*.103)
        q=np.linspace(a,b,num+1)
        m.box('chalk',q+.277*n+14.154*Z,v*.424,n*.735,10.426*Z)
        m.box('porcelain',(a+b)*.5+19.311*Z+.392*n,v*(num*w+.59),.837*n,Z*.209)
    m.box('school_roof',pt(94.41,-28.8,19.639),T*16.8,L*30.3,.214*Z)
def street(m):
    # Back of the direction panel just beyond the foot of the school stairs.
    a=main.P(60.21,-4.83)
    lat=xyz(main.N(60.21),0);v=xyz(main.T(60.21),0)
    m.tube('alloy',a-.18*Z,a+6.22*Z,.132,12)
    m.box('iron',a+.19*Z,.55*v,.55*lat,.334*Z)
    for z in [4.965,5.95]:
        p=a+Z*z
        m.tube('alloy',p,p+lat*3.76,.074,9)
        m.tube('alloy',p-lat*.09,p+lat*.37,.154,10)
    c=a+Z*5.451+lat*2.33+v*.111
    m.box('alloy',c,v*.055,lat*2.871,Z*1.751)
    for u in [-1.21,-.484,.484,1.21]:
        m.box('porcelain',c-v*.045+lat*u,v*.042,.076*lat,1.607*Z)
    m.box('blue_sign',c+v*.042,v*.023,lat*2.77,Z*1.645)
    # Pavement between stair and gate. Keep the school's low wall off the
    # public footway and leave the gap to the gym clear.
    for lo,hi,d in [(16.74,30.,-8.92),(33.62,40.9,-8.88),(42.,63.46,-8.895),(74.2,108.85,-8.912)]:
        g=pt((lo+hi)*.5,d,9.425)
        m.box('chalk',g,T*(hi-lo),.21*L,1.554*Z)
        m.col.box('concrete',g,T*(hi-lo),.21*L,1.55*Z)
        m.box('concrete_dim',g+.812*Z,T*(hi-lo+.08),.273*L,.081*Z)
        for s in [lo,hi]:
            m.box('jamb',pt(s,d,9.717),T*.411,.415*L,1.569*Z)
    # Paved approach to the school entrance, meeting the back of the public path.
    base=pt(68.89,-19.70,9.292)
    m.box('concrete_dim',base,T*10.76,L*22.58,.433*Z)
    m.col.box('concrete',base,T*10.75,L*22.56,.431*Z)
    m.box('chalk',pt(68.89,-9.3,9.512),T*10.76,L*1.84,.048*Z)
    # Entrance shelter.
    a=pt(68.83,-15.2,12.3)
    m.box('porcelain',a,9.82*T,11.247*L,.211*Z)
    for u in [-4.36,4.36]:
        for v in [-4.99,-.35,4.81]:
            p=a+T*u+L*v
            m.box('alloy',p-Z*1.602,T*.179,L*.183,Z*3.239)
            m.col.box('alloy',p-Z*1.602,T*.179,L*.183,Z*3.239)
def make(ms,props,work):
    trim(work)
    m=Mesh('motoshiro_school','None','ss14_venues')
    detail=Mesh('school_detail','None','ss14_venues')
    ms.extend([m,detail])
    buildings(m,detail);street(detail)
if __name__=='__main__':
    from types import SimpleNamespace
    ms=[];make(ms,[],SimpleNamespace(files={}))
    for m in ms:print(m.name,len(m),len(m.col))

