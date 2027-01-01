"""Japanese road signs and rally plates visible in the user-supplied onboards."""
from surfaces import *
from fabric import *
from ohashi import D,N,ellipse,spacing
from marking import stop,arrow,fifty,zero
from furnish import place,ground,CONTROL
def panel(m,mat,c,x,y,w,h):
    m.patch(mat,c-.5*x*w-.5*y*h,c+.5*x*w-.5*y*h,c+.5*x*w+.5*y*h,c-.5*x*w+.5*y*h)
def stroke(m,mat,c,x,y,path,width):
    a=np.array(path)
    delta=unit(np.diff(a,axis=0))
    n=unit(np.vstack((delta[0],delta))+np.vstack((delta,delta[-1])))
    pts=a[:,None,:]+left(n)[:,None,:]*np.array([-.5,.5])[None,:,None]*width
    p=c+pts[...,0:1]*x+pts[...,1:2]*y
    m.grid(mat,p)
def turning(m,base,t,left_turn=True,count=4,unit_width=.28,height=.61,top=1.47):
    # x is viewer's right, n faces the driver.
    n=-unit(xyz(t,0));x=np.cross(Z,n)
    width=unit_width*count+.113
    p=base+Z*(top-.5*height)
    m.box('alloy',p,width*x,.049*(-n),height*Z)
    for i in [-1,1]:
        a=base+x*i*width*.317-.055*n
        m.beam('iron',a-.196*Z,a+(top-.028)*Z,.044)
        if top<1.0:
            m.box('rubber',a+.049*Z,.21*x,-.463*n,.09*Z)
    p=p+n*.029
    panel(m,'white_sign',p,x,Z,width-.018,height-.018)
    # Four red arrows on white. The shared corner needs one common edge.
    s=-1 if left_turn else 1
    for u in (np.arange(count)-(count-1)*.5)*unit_width:
        rows=[]
        for z,d in ((-.474,-.213),(0,.284),(.474,-.213)):
            rows.append([p+.003*n+(u+(s*d+i)*unit_width)*x+height*z*Z for i in [-.229,.229]])
        m.grid('red_sign',np.array(rows),reverse=True)
def course(ms,props,work):
    m=Mesh('direction_plates','None','ss14_directions')
    ms.append(m)
    def face(pos,t,l=True,high=True,scale=1.):
        c=np.asarray(pos)
        p=xyz(c[:2],work.surface(c))
        turning(m,p,t,l,4,.294*scale,.628*scale,(1.56 if high else .755)*scale)
    # Outside aprons. The low left board at the courts sits on rubber feet.
    face([-56.51,-540.84,16.1],main.T(243.),True,False,.916)
    face([-132.2,1.54,16.5],main.T(788.),False,True,1.05)
    face(main.P(946.96,-2.81),main.T(940.))
    face(main.P(1001.5,-2.81),main.T(994.))
    face(xyz(court(58.46,-16.84),10.55),[.054,1.],True,False,1.02)
    face(xyz(court(25.5,-20.98),10.55),[-1,0],False,True,.945)
    face(xyz(court(57.12,16.84),10.55),[1,0],True,True,.91)
    face(xyz(br(23.7,12.94),11.63),bn,True,True,.94)
    face(xyz(br(44.09,-2.23),11.42),bd,True,False,.99)
    face(north.P(209.966,2.64),north.T(205.),False,False,.72)
    face([13.27,515.65,12.61],north.T(329.))
    face(north.P(528.58,3.12),north.T(518.),False,True,.86)
    from bank_corner import chevron
    face(xyz(chevron,16.78),summit.T(1.),True,True,1.01)
    face(xyz(br(-112.75,-.04),17.80),ramp.T(203.),True,True,1.18)
def disc(m,mat,c,x,y,r):
    # A structured square-to-disc map. No centre fan or collapsed corners.
    a=np.linspace(-1.,1.,7)
    u,v=np.meshgrid(a,a,indexing='ij')
    m.grid(mat,c+r*(u*np.sqrt(1.-v*v*.5))[...,None]*x+r*(v*np.sqrt(1.-u*u*.5))[...,None]*y)
def disk_plate(m,a,t,style='no_parking',h=2.75,side=.61,post=True):
    n=-xyz(unit(t),0);x=np.cross(Z,n)
    c=a+h*Z
    if post:
        m.tube('alloy',a-.39*Z,c+.063*Z,.036)
        m.box('concrete_dim',a+.026*Z,.192*x,-.19*n,.129*Z)
    if style=='turn_left':
        p=c+n*.046
        for r,mat,d in [(.317,'alloy',.0),(.316,'blue_sign',.004),(.295,'white_sign',.008),(.279,'blue_sign',.012)]:
            disc(m,mat,p+n*d,x,Z,r)
        disc(m,'alloy',p-.003*n,-x,Z,.317)
        stroke(m,'white_sign',p+.016*n,x,Z,[(.119,-.189),(.119,-.069),(.094,-.013),(.058,.021),(-.006,.045),(-.165,.045)],.059)
        stroke(m,'white_sign',p+.019*n,x,Z,[(-.068,.157),(-.183,.045),(-.068,-.064)],.057)
        return
    if style=='walk':
        pts=np.array([[-.348,-.25],[.348,-.25],[.017,.341],[-.017,.341]])
        for f,d,mat in [(1.,.044,'alloy'),(.997,.047,'blue_sign'),(.941,.051,'white_sign'),(.883,.054,'blue_sign')]:
            m.patch(mat,*[c+n*d+x*u*f+Z*v*f for u,v in pts])
        m.patch('alloy',*[c+n*.043+x*u+Z*v for u,v in pts],reverse=True)
        p=c+.059*n
        disc(m,'white_sign',p+.086*Z-.032*x,x,Z,.036)
        for path in [[(-.026,.032),(.006,-.073),(-.082,-.158)],[(.003,-.071),(.084,-.158)],[(-.085,-.058),(-.017,.008),(.085,-.053)]]:
            stroke(m,'white_sign',p+.003*n,x,Z,path,.029)
        for u in np.arange(-.139,.181,.07):panel(m,'white_sign',p-.178*Z+x*u,x,Z,.045,.021)
        return
    if style=='bend_right':
        # Japanese right-angle bend warning at the small canal.
        p=c+n*.046
        outer=unit(x+Z)
        up=unit(Z-x)
        m.box('alloy',p,side*outer,-.038*n,side*up)
        for f,k,mat in [(.995,.021,'flag_yellow'),(.936,.023,'rubber'),(.876,.025,'flag_yellow')]:
            panel(m,mat,p+n*k,outer,up,f*side,f*side)
        stroke(m,'rubber',p+n*.029,x,Z,[(-.084,-.216),(-.084,.069),(-.064,.108),(.145,.108)],.069)
        stroke(m,'rubber',p+n*.031,x,Z,[(.064,.198),(.185,.108),(.064,.018)],.054)
        return
    if style=='crossing':
        p=c+n*.045
        m.box('blue_sign',p,side*.9*x,-.045*n,side*.9*Z)
        pts=[(-.202,-.157),(.190,-.157),(.021,.195),(-.019,.195)]
        m.patch('white_sign',*[p+.027*n+x*u+Z*v for u,v in pts])
        disc(m,'blue_sign',p+.032*n+.061*Z-.029*x,x,Z,.025)
        for path in [[(-.021,.028),(.005,-.048),(-.061,-.135)],[(.0,-.041),(.07,-.112)],[(-.083,-.018),(-.02,.016),(.056,-.031)]]:
            stroke(m,'blue_sign',p+.034*n,x,Z,path,.026)
        return
    if style=='stop':
        pts=np.array([[-.022,-.443],[.022,-.443],[.41,.21],[-.41,.21]])
        for r,mat,d in [(1.,'alloy',.025),(.997,'red_sign',.031),(.937,'white_sign',.034),(.894,'red_sign',.037)]:
            p=c+n*d
            m.patch(mat,*[p+x*u*r+Z*v*r for u,v in pts])
        m.patch('alloy',*[c+.024*n+x*u+Z*v for u,v in pts],reverse=True)
        for i,letter in enumerate(stop):
            for j,path in enumerate(letter):
                stroke(m,'white_sign',c+x*(i-1)*.153+Z*.058+n*(.042+.0005*j),x,Z,(np.array(path)-.5)*.12,.012)
        return
    r=side*.5
    c=c+.046*n
    disc(m,'alloy',c,-x,Z,r)
    for f,mat,k in [(1.,'red_sign',.005),(.822,'white_sign' if style in ('50','no_trucks') else 'blue_sign',.008)]:
        disc(m,mat,c+n*k,x,Z,r*f)
    if style=='no_trucks':
        p=c+n*.014
        panel(m,'blue_sign',p-.055*x+.026*Z,x,Z,.224,.126)
        panel(m,'blue_sign',p+.123*x-.006*Z,x,Z,.106,.061)
        panel(m,'blue_sign',p+.105*x+.027*Z,x,Z,.071,.073)
        for v in (-.111,.112):disc(m,'blue_sign',p+v*x-.069*Z,x,Z,.038)
        panel(m,'red_sign',p+.005*n,unit(x-Z),unit(x+Z),1.83*r,.050)
    elif style=='50':
        for i,glyph in enumerate([fifty,zero]):
            for path in glyph:
                stroke(m,'blue_sign',c+n*.011+(i-.5)*2*r*.261*x,x,Z,(np.array(path)-.5)*np.array([.126,.204]),.032)
    else:
        t=unit(x-Z)
        panel(m,'red_sign',c+n*.014,t,unit(x+Z),1.789*r,.059)
        if style=='no_stopping':
            panel(m,'red_sign',c+n*.015,unit(x+Z),-t,1.789*r,.059)
def streets(ms,work):
    m=Mesh('street_signs','None','ss14_directions');ms.append(m)
    for l,s,side,style,travel in [
        (main,area_end+.37,1,'no_parking',1),(main,99.96,1,'no_trucks',1),
        (main,102.53,1,'bend_right',1),(main,107.68,1,'no_parking',1),(main,125.6,-1,'no_parking',1),(main,182.,1,'50',-1),
        (main,262.,1,'50',1),(main,423.,1,'no_parking',1),(main,499.,1,'50',1),
        (main,648.,-1,'no_parking',-1),(main,697.,1,'crossing',1),(main,712.6,-1,'crossing',-1),
        (main,781.6,1,'crossing',1),(main,807.9,-1,'stop',-1),(main,827.42,-1,'50',1),
        (ramp,126.5,1,'stop',-1),(ramp,bank_out+.5,-1,'no_parking',-1),(ramp,193.72,1,'turn_left',1)]:
        p=l.P(s,l.edge(s,side)+side*(.875 if s<767 and l is main else .56))
        p[2]=np.clip(work.surface(p),p[2]-.23,p[2]+.05)
        if l is main and s<=99.:p[2]=l.z(s,l.edge(s,side))+.126
        if style=='turn_left':
            disk_plate(m,p,l.T(s),style,3.412)
            disk_plate(m,p,l.T(s),'walk',2.548,post=False)
            continue
        disk_plate(m,p,l.T(s)*travel,style,2.478 if style=='stop' else (2.91 if style=='bend_right' else 2.61))

    # The inverted STOP triangle hangs above the entry lane. Its mast
    # stands on the far shoulder (i20 roof 125.40 s), clear of both rails.
    s=201.87
    a=ramp.P(s,-4.19);a[2]=work.surface(a)
    b=ramp.P(s,1.06);b[2]=a[2]
    t=ramp.T(s);f=xyz(t,0)
    m.tube('alloy',a-.42*Z,a+5.64*Z,.074,10)
    m.tube('iron',a-.027*Z,a+.387*Z,.109,10)
    m.tube('alloy',a+5.31*Z,b+5.31*Z,.047,8)
    m.tube('alloy',a+4.14*Z,a+.317*(b-a)+5.31*Z,.034,8)
    m.tube('alloy',b+5.31*Z,b+4.78*Z,.033,8)
    disk_plate(m,b-.016*f,t,'stop',4.98,post=False)

def marker_pole(m,o,n,number,flag):
    # Black intervention-point number on the blue post inside the turn.
    x=np.cross(Z,n)
    m.tube('blue_sign',o-.024*Z,o+1.779*Z,.024,8)
    m.box('rubber',o+.033*Z,x*.181,-n*.21,Z*.08)
    b=o+Z*1.249
    m.box('white_sign',b,x*.312,-n*.032,Z*.379)
    panel(m,'rubber',b+n*.018,x,Z,.278,.344)
    paths={'1':[(-.044,.052),(.006,.098),(.008,-.099)],
        '3':[(-.045,.096),(.051,.096),(.003,.009),(.04,.004),(.058,-.031),(.056,-.075),(.021,-.099),(-.02,-.099),(-.05,-.07)],
        '2':[(-.05,.05),(-.046,.077),(-.015,.098),(.015,.098),(.047,.078),(.052,.043),(.025,.003),(-.05,-.093),(.061,-.093)],
        '0':[(-.019,.098),(.019,.098),(.047,.078),(.05,-.079),(.016,-.098),(-.017,-.098),(-.048,-.075),(-.048,.077),(-.014,.098)]}
    for i,k in enumerate(number):
        stroke(m,'white_sign',b+n*.021+x*(i-.5)*.128,x,Z,paths[k],.029)
    p=o+Z*1.543
    x=x*flag
    m.grid('flag_yellow',[[p,p+.223*Z],[p+x*.089+n*.03+Z*.036,p+x*.089+n*.03+.185*Z],
                          [p+x*.255+n*.02+.106*Z,p+x*.255+n*.02+.115*Z]])
def arrows(m):
    # A continuous sleeve around four stock barrels. Reflective chevrons
    # point to the right on the near face as the car passes to the north.
    span=3*.594
    rad=.287
    cycle=2*(span+pi*rad)
    o=br(*hub)
    def wrap(s,h):
        s=np.asarray(s)%cycle
        i=s>cycle*.5
        t=np.where(i,s-cycle*.5,s)
        theta=np.maximum(t-span,0.)/rad
        sign=np.where(i,-1.,1.)
        r=np.interp(h,[.116,.312,.635,.691],[.255,.264,.291,.298])
        u=sign*(np.minimum(span,t)-span*.5+r*np.sin(theta))
        v=-sign*r*np.cos(theta)
        p=o+u[...,None]*bd+v[...,None]*bn
        return xyz(p,base_z(p)+h)
    for a,b in [(.123,.145),(.627,.654)]:
        m.grid('lime',wrap(np.linspace(0,cycle,66)[:,None],np.array([[a,b]])))
    for i in range(24):
        width=cycle/24.
        s=width*np.linspace(i,i+1,3)[:,None]
        m.grid('red_sign' if i%2 else 'white_sign',
               wrap(s+np.array([0.,.093,0.]),np.array([.145,.39,.627])))
def sleeves(ms,work):
    m=Mesh('drum_reflectors','None','ss14_directions');ms.append(m)
    arrows(m)
    # The return hairpin has individual chequered sleeves and lime tape.
    for dist0 in (-.297,.297):
        pt=br(*return_hub)+bd*dist0
        c=xyz(pt,base_z(pt)-.007)
        def band(a,b,r0,r1,mat):
            angles=np.linspace(a,b,3)
            vec=np.stack([np.cos(angles),np.sin(angles),np.zeros_like(angles)],axis=1)
            levels=[]
            for h in [r0,r1]:
                radius=np.interp(h,[.092,.288,.61,.69],[.253,.264,.289,.298])
                levels.append(c+Z*h+vec*radius)
            m.grid(mat,np.stack(levels),reverse=True,smooth=True)
        for j in range(12):
            a=2*pi*j/12;b=2*pi*(j+1)/12
            for idx,(h0,h1) in enumerate([(.100,.131),(.131,.298),(.298,.379),(.379,.438),(.438,.598),(.641,.672)]):
                mat='lime' if idx in (0,5) else ('red_sign' if (idx+j)%2 else 'white_sign')
                band(a,b,h0,h1,mat)
    # Amber lids and straps on the stock sand barrels. The return flag
    # faces the approaching driver, leaving its plain reverse to the crowd.
    for ctr,count in ((hub,4),(return_hub,2)):
        for k in range(count):
            p=br(*ctr)+bd*(k-.5*(count-1))*.594
            c=xyz(p,base_z(p)-.007)
            m.tube('yellow',c+.624*Z,c+.83*Z,.297,20)
            disc(m,'yellow',c+.83*Z,D,N,.297)
            m.tube('flag_yellow',c+.733*Z,c+.766*Z,.299,20)
            m.tube('yellow',c+.063*Z,c+.119*Z,.292,20)
            m.tube('yellow',c+.364*Z,c+.401*Z,.283,20)
    # No. 13 is readable at 80.38 s on the i20 roof. No. 20 is tentative
    # from Yaris Rally1 at 110.5 s. Both posts are independent of collision.
    for p,n,num,f in [(br(*hub)+bd*1.174,D,'13',1),
                      (br(*return_hub)+bn*.293-.074*bd,unit(N+.112*D),'20',-1)]:
        marker_pole(m,xyz(p,base_z(p)),n,num,f)
def make(ms,props,work):
    course(ms,props,work)
    streets(ms,work)
    sleeves(ms,work)
