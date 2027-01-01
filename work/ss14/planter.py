"""Low pale flower beds just before the western arch."""
from directions import *
from furnish import course_cone
from ohashi import slab
def make(ms,props,work):
    m=Mesh('bridge_flowers','None','ss14_landscape');ms.append(m)
    # A service gap separates the beds at the corner, clearly visible at
    # 127.88 s in the i20 roof recording. Dimensions estimated from the curb.
    rng=np.random.default_rng(14)
    name='s_gc_white_flower_01.dae'
    work.files[ART+'garden/'+name+'.link']=(json.dumps(dict(path='/levels/Utah/art/shapes/groundcover/'+name,type='normal'))+'\n').encode()
    seq=0
    for i,(a,b,h) in enumerate([(208.06,218.23,.461),(219.28,225.16,.414)]):
        s=spacing(a,b,.47)
        p=ramp.P(s,ramp.edge(s,1)+.035)
        n=xyz(ramp.N(s),0)
        m.sweep('chalk',p,n,Z,slab(.0,1.037,-.46,h-.071),caps=True)
        for j in (0.,.957):
            m.sweep('parapet',p,n,Z,slab(j,j+.08,h-.073,h),caps=True)
        for j in (0,-1):
            t=xyz(ramp.T(s[j]),0)
            m.box('parapet',p[j]+.5185*n[j]+(h-.036)*Z+t*.038*(1 if j==0 else -1),.076*t,.885*n[j],.072*Z)
        m.sweep('brown',p,n,Z,slab(.08,.957,h-.07,h-.046),caps=True)
        m.col.sweep('concrete',p,n,Z,slab(.0,1.037,-.391,h),caps=True)
        c=dist(p)
        for k,t in enumerate(np.interp(np.arange(.27,c[-1]-.19,.286),c,s)):
            d=ramp.edge(t,1)+(.337 if k%2 else .759)+rng.uniform(-.07,.07)
            o=ramp.P(t,d);o[2]=ramp.z(t,ramp.edge(t,1))+.026+h
            angle=rng.random()*2.*pi
            axis=np.array([np.cos(angle),np.sin(angle)])
            size=rng.uniform(.847,1.28)*(.898 if i==0 else 1.)
            props.append(shape('blossom_'+str(seq),'/' +ART+'garden/'+name,o,orient(axis),[size,size,size*(.619 if i==0 else .794)],group='ss14_landscape'))
            seq+=1
    # A slim blue and white information board before the bridge barrier.
    a=ramp.P(225.81,ramp.edge(225.81,1)+.473)+.1*Z
    n=-D;x=-N
    for j in [-1.,1.]:
        m.tube('alloy',a+j*x*.236-.12*Z,a+j*x*.236+Z*1.928,.024,8)
    b=a+.041*n+.976*Z
    m.box('white_sign',b,x*.615,-n*.043,Z*1.833)
    panel(m,'blue_sign',b+.66*Z+.024*n,x,Z,.597,.452)
    panel(m,'blue_sign',b+.024*n-.138*Z,x,Z,.583,.924)
    panel(m,'white_sign',b+.026*n-.138*Z,x,Z,.535,.876)
    for d in [.066,-.093,-.26]:panel(m,'blue_sign',b+.031*n+d*Z,x,Z,.387,.029)
    stroke(m,'white_sign',b+.667*Z+n*.031,x,Z,[(.16,0),(-.154,0)],.064)
    stroke(m,'white_sign',b+.667*Z+n*.034,x,Z,[(-.039,-.118),(-.166,0),(-.039,.118)],.059)
    course_cone(props,ramp.P(226.49,3.913),ramp.T(226.49),CONTROL)

