"""SS14 crowd, in metres. Anonymous original figures. +X faces the course.
Use a single colour atlas and shared near/far meshes, never physical actors.
The front two rows fit the installed rally chair. Bodies pivot at seat level.
"""
import struct
import numpy as np
from fabric import Mesh,ART,Z,unit
STYLES={'stand':40,'seat':24,'staff':6}
X=np.array([1.,0.,0.])
Y=np.array([0.,1.,0.])
# Clothing, skin, hats, hair, trim and photographic equipment.
swatches=('181d24 212632 272f3a 363a43 4d5358 6c747e 9ca2a0 dddcd2 '
          '1b2843 213963 285493 3278bf 4199c7 226b77 1e4b54 214035 '
          '454c31 727750 b3ab8c d2c5a8 cfa36e ca821c f2ba24 f2d861 '
          '551e2b 7b2231 a72936 c4242c d43639 ef5e25 f67c27 e2999d '
          '47354f 56367a 76618c 914065 e85886 596d83 8cabc3 dce4e5 '
          'c4845c e4ac85 eac09c d79a72 a96948 c79071 f1c8a9 b17c58 '
          '120f12 201b1a 2c211c 402e27 654332 9a9a95 565351 b19160 '
          '101319 293038 486177 7798ab b6d3dd f3efe6 cee451 f68130').split()
assert len(swatches)==64
def texture():
    # 16 texels per swatch with flat guard bands. No portraits or logos.
    w=1024;h=16
    # BC7 mode 6. The two endpoints coincide. This encodes each solid
    # 4 x 4 block with the same sRGB format as the other venue assets.
    # Endpoints carry seven bits and one shared low bit for each colour.
    header=[124,0x81007,h,w,w*h,1,1]+[0]*11+[32,4,0x30315844,0,0,0,0,0]+[0x1000,0,0,0,0]
    scan=bytearray()
    for rgb in swatches:
        bits=64|(3<<63)
        for j,col in enumerate([*bytes.fromhex(rgb),255]):
            bits|=(col>>1)<<(7+14*j)
            bits|=(col>>1)<<(14+14*j)
        scan+=bits.to_bytes(16,'little')*4
    return b'DDS '+struct.pack('<36I',*(header+[99,3,0,1,0]))+bytes(scan)*(h//4)
def bake(m):
    # The object origin lies inside the body. All copies share the same
    # local vertex positions and have a ground offset of 0.84 times scale.
    t=[]
    for slot,p,f,n,uv in m.parts:
        p=p-.84*Z
        u=(slot+.5+.14*p[:,1]+.036*p[:,0])/64.
        v=.5+.27*p[:,2]+.043*p[:,0]
        t.append(('fan_fabric',p,f,n,np.c_[u,v]))
    m.parts=t

def band(m,c,rows,n=8,caps=(False,False),rot=0.):
    # Each row gives the centre followed by the two radii of a section.
    s=np.arange(n)*2.*np.pi/n+rot
    points=np.array([o+np.cos(s)[:,None]*u+np.sin(s)[:,None]*v for o,u,v in rows])
    a=np.arange(n*(len(points)-1))
    b=a-a%n+(a+1)%n
    m.add(c,points,np.c_[a,b,b+n,a+n],smooth=True)
    # Cap an even-sided ring with a strip of quads. No central triangle fan.
    for index,enabled in enumerate(caps):
        if enabled:
            q=np.arange(n//2-1)
            f=np.c_[q,q+1,n-2-q,n-1-q]
            m.add(c,points[-1 if index else 0],f if index else f[:,::-1],smooth=False)

def torso(m,c,xy,prof,n=8,caps=(False,False),D=X,N=Y):
    band(m,c,[(xy+D*x+Z*z,D*a,N*b) for z,x,a,b in prof],n,caps)
def segment(m,c,a,b,r,t,n=6,caps=False):
    w=unit(np.array(b)-a)
    u=unit(np.cross(Y if abs(w@Y)<.87 else X,w));v=np.cross(w,u)
    band(m,c,[(a,u*r,v*r),(b,u*t,v*t)],n,(caps,caps))
def base_style(i,kind):
    jacket=[1,9,2,0,26,15,1,10,3,8,19,2,13,4,27,2,17,3,24,1,6,22,0,28,
            8,1,18,11,25,0,37,4,7,9,1,16,35,2,13,6,1,26,8,7,20,0,14,4]
    rng=np.random.default_rng(2980701+37*i+(199 if kind=='seat' else 0))
    cloth=jacket[i%len(jacket)]
    if kind=='staff':cloth=63
    trousers=int(rng.choice([1,2,3,4,8,9,16,37,17,0,0]))
    trim=61 if cloth in (1,8,9,26,27,28,10,63) else int(rng.choice([0,2,8,24,4]))
    shoes=int(rng.choice([0,56,56,3,7,8]))
    skin=int(rng.choice([40,41,42,43,45,46,47]))
    hair=int(rng.choice([48,48,48,49,49,49,50,51,52,54,53]))
    cap=int(rng.choice([0,1,8,9,10,17,19,27,28,37,61])) if i%5 in (0,1) else None
    if kind=='staff':cap=0
    return (cloth,trousers,trim,shoes,skin,hair,cap,rng)

def limb(m,c,a,b,d,radii,sides):
    # Shared elbow/knee loop, without a pair of overlapping rounded joints.
    v0=unit(b-a);v1=unit(d-b)
    lateral=Y if max(abs(v0@Y),abs(v1@Y))<.89 else X
    rings=[]
    for p,v,r in zip((a,b,d),(v0,unit(v0+v1),v1),radii):
        x=unit(np.cross(lateral,v));y=unit(np.cross(v,x))
        rings.append((p,r*x,r*y))
    band(m,c,rings,sides,(True,True))

def actor(i,kind):
    seat=kind=='seat';crew=kind=='staff'
    m=Mesh('fan_'+kind+'_'+str(i).zfill(2),'None','ss14_public')
    m.instanced=True
    m.threshold=63
    mid=m.medium=Mesh('middle_'+m.name)
    m.medium_threshold=17
    far=m.lod=Mesh('far_'+m.name)
    cloth,denim,trim,shoes,skin,hair,cap,rng=base_style(i,kind)
    mode=i%8 if not crew else (0,3,0,4,1,7)[i%6]
    if seat and mode==6:mode=1
    # Keep the same joints, silhouette and colours at each distance.
    lean=rng.uniform(.028,.129) if seat else rng.uniform(-.028,.051)
    width=rng.uniform(.865,1.053)
    hips=np.array([-.052 if seat else 0.,0.,.50 if seat else .914])
    toe=rng.uniform(.029,.089)
    for sign in [-1,1]:
        hip=hips+Y*(sign*.103)
        knee=hip+[.366 if seat else .036+sign*toe*.47,.029*sign,-.026 if seat else -.434]
        foot=knee+[(.015+toe*sign) if seat else (-.032+toe*.49*sign),.012*sign,-knee[2]+.08]
        shoe=foot+.049*X
        limb(m,denim,hip+.022*Z,knee,foot,(.103,.083,.061),6)
        torso(m,shoes,shoe,[(-.079,0.,.151,.071),(-.022,.003,.157,.071),(.044,-.036,.096,.062)],6,(True,True))
        if seat:limb(mid,denim,hip+.035*Z,knee,foot,(.11,.1,.069),4)
        else:segment(mid,denim,hip+.05*Z,foot-.02*Z,.112,.079,4,True)
        mid.box(shoes,shoe-.027*Z,.254*X,.119*Y,.105*Z)
        if seat:segment(far,denim,hip,knee,.114,.096,4)
        segment(far,denim,knee if seat else hip+.04*Z,foot-.065*Z,.115,.09,4,True)
    coat=.01 if seat else (-.187 if i%7==2 and not crew else -.087)
    dims=[(coat,0.,.138,.201),(.16,lean*.28,.149,.201),(.415,lean,.157,.237),(.522,lean,.109,.143)]
    torso(m,cloth,hips,[(z,x,w,d*width) for z,x,w,d in dims],8,(True,True))
    torso(mid,cloth,hips,[(coat,0.,.159,.226*width),(.41,lean,.163,.247*width),(.539,lean,.131,.153)],6,(True,True))
    # Simplified distant jacket and head remain solid from all four sides.
    torso(far,cloth,hips,[(coat-.021,0.,.212,.34*width),(.53,lean,.185,.301*width)],4,(True,True))
    anchor=hips+lean*X
    if not crew and i%6 in (0,1,4):
        torso(m,cloth,anchor,[(.35,-.133,.064,.103),(.466,-.116,.094,.158),(.55,-.052,.104,.135)],6,(True,True))
    if i%4==1 and not seat and not crew:
        torso(m,2,hips,[(.043,-.145,.088,.14),(.262,-.167,.107,.171),(.435,-.148,.071,.108)],6,(True,True))
        for s in [-1,1]:m.beam(56,anchor+[.02,s*.122,.49],hips+[.136,s*.094,.225],.027,.021)
    if i%3==0 or crew:
        for dz in ([.14,.365] if crew else [.399]):
            torso(m,trim,anchor,[(dz,-.003,.161,.229*width),(dz+(.044 if crew else .029),-.002,.16,.229*width)],8)
            if crew:torso(mid,trim,anchor,[(dz,-.003,.177,.256*width),(dz+.05,-.002,.174,.256*width)],6)
    if i%3!=1:
        m.box(trim,anchor+[.142,.055,.355],X*.014,Y*.055,Z*.028)
    # Vary the direction of gaze independently of the shoulders.
    yaw=rng.uniform(-.313,.313) if mode in (0,1,3,5) else rng.uniform(-.106,.106)
    D=X*np.cos(yaw)+Y*np.sin(yaw);N=np.cross(Z,D)
    head=anchor+Z*(.656+rng.uniform(-.018,.018))+X*(.047 if seat else .016)
    segment(m,skin,anchor+Z*.502,head-Z*.059,.067,.069,6)
    torso(m,skin,head,[(-.127,.024,.068,.058),(-.046,.016,.096,.09),(.058,0.,.098,.092),(.113,-.009,.068,.067)],8,(True,True),D,N)
    torso(mid,skin,head,[(-.134,.016,.083,.086),(.055,0.,.109,.094)],6,(True,False),D,N)
    hairline=-.22 if not crew and i%4==2 else -.097
    torso(m,hair,head,[(hairline,-.072,.053,.084),(.012,-.038,.081,.096),(.064,-.002,.106,.099),(.128,-.018,.067,.072)],8,(True,True),D,N)
    if i%7 in (2,3):
        m.box(56,head+.104*D+.006*Z,D*.017,.156*N,Z*.036)
        for s in [-1,1]:m.box(56,head+.05*D+s*.087*N+.013*Z,D*.112,N*.011,Z*.014)
    elif mode not in (4,7):
        for s in [-1,1]:m.box(50,head+.101*D+s*.034*N+.006*Z,D*.01,N*.017,Z*.008)
    if i%8==4 or (crew and i%2):
        torso(m,7 if i%2 else 1,head,[(-.107,.047,.062,.076),(-.034,.04,.084,.091)],6,(True,True),D,N)
    elif mode not in (4,7):m.box(51,head+.103*D-.066*Z,.015*D,.028*N,.007*Z)
    hat=cap if cap is not None else hair
    if cap is not None or i%5==3:
        if cap is None:hat=cloth
        torso(m,hat,head,[(.044,0.,.118,.107),(.117,-.008,.106,.097),(.155 if cap is not None else .185,-.018,.059,.058)],8,(False,True),D,N)
        if cap is not None:
            m.box(cap,head+.137*D+.047*Z,D*.145,N*.161,Z*.017)
            mid.box(cap,head+.132*D+.047*Z,D*.158,N*.161,Z*.019)
    torso(mid,hat,head,[(.025,-.004,.116,.104),(.138,-.012,.086,.082)],6,(False,True),D,N)
    mid.box(hair,head-.069*D+Z*(hairline*.41),D*.091,N*.156,Z*(.076-hairline))
    far.box(hat,head+.008*Z,.195*D,.189*N,.235*Z)
    # A compact camera, telephone or a waving hand breaks the shoulder line.
    lens=head+D*.17
    if mode==4:
        m.box(56,lens,.086*D,.173*N,.092*Z)
        segment(m,56,lens,lens+.142*D,.049,.046,6,True)
        segment(m,59,lens+.141*D,lens+.145*D,.035,.035,6,True)
        mid.box(56,lens+.052*D,.2*D,.173*N,.088*Z)
    elif mode in (2,7):
        phone=head+D*.302+Z*(.041 if mode==7 else -.073)
        a,h=(.148,.079) if mode==2 else (.079,.149)
        m.box(56,phone,.018*D,a*N,h*Z)
        mid.box(56,phone,.022*D,a*N,h*Z)
    for s in (-1,1):
        shoulder=anchor+np.array([0.,.182*width*s,.412])
        elbow=anchor+np.array([.038,.229*width*s,.16])
        hand=anchor+np.array([.105,.213*width*s,-.071])
        if seat:hand=hips+[.33,.123*s,.082]
        if mode==4:
            elbow+=np.array([.116,.01*s,.112])
            hand=lens+D*(.084 if s>0 else 0.)+N*(.072*s)-Z*.032
        elif mode in (2,7):
            elbow+=np.array([.149,0.,.161 if mode==7 else .116])
            hand=phone+N*((a/2+.009)*s)-Z*.025
        elif mode==1 or (mode==6 and s<0):
            elbow+=np.array([.03,0.,.038])
            hand=anchor+[.173,.043*s,.147]
        elif mode==6:
            elbow=anchor+[.107,.267,.645];hand=elbow+[.059,.008,.236]
        elif mode==3 and not seat:
            hand=anchor+[.094,.153*s,.071]
            elbow+=np.array([-.094,.0,.001])
        elif mode==5 and not seat:
            elbow+=np.array([.096,0.,.039])
            hand=anchor+[.187,-.117*s,.28+.042*s]
        cuff=hand+.04*unit(elbow-hand)
        limb(m,cloth,shoulder+Z*.038,elbow,cuff,(.098,.078,.056),6)
        segment(m,skin,cuff+.009*unit(elbow-hand),hand+.046*unit(hand-elbow),.047,.038,6,True)
        limb(mid,cloth,shoulder+.057*Z,elbow,hand,(.098,.082,.061),4)
        if mode==6 and s>0:segment(far,cloth,shoulder,hand,.099,.058,4,True)
    bake(m);bake(mid);bake(far)
    return m

if __name__=='__main__':
    for kind,n in STYLES.items():
        arr=[actor(i,kind) for i in range(n)]
        print(kind,'quads',np.mean(list(map(len,arr))),np.mean([len(m.medium) for m in arr]),np.mean([len(m.lod) for m in arr]))
        for m in arr:assert m.dae()[2]['position']==[0.,0.,0.]
    print('texture',len(texture()))
