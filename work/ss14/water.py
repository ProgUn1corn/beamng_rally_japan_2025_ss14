"""Temporary interlocking, two-tone reflector barriers used at Shirahama.
Only two static shapes are loaded. Each has a linked low-poly detail and a
smooth contact hull, isolated from the handles, reflector strips and feet.
"""
from surfaces import *
from fabric import *
from ohashi import D,N,spacing,slab
LEN=1.35
def module(ms,color):
    m=Mesh('water_'+color,'None','ss14_blocks')
    m.instanced=True
    mat=color+'_shell'
    m.lod=Mesh('distant_'+color)
    ms.append(m)
    X=np.array([1.,0,0]);Y=np.array([0.,1.,0])
    levels=[(.048,.620,.208),(.083,.664,.234),(.194,.664,.234),(.234,.652,.212),(.422,.645,.126),(.461,.650,.125),(.47,.661,.143),(.638,.661,.143),(.653,.652,.133),(.72,.63,.119),(.738,.591,.099)]
    rows=[]
    for z,l,w in levels:
        q=min(w*.37,.039)
        rows.append([[-l+q,-w,z],[l-q,-w,z],[l,-w+q,z],[l,w-q,z],[l-q,w,z],[-l+q,w,z],[-l,w-q,z],[-l,-w+q,z],[-l+q,-w,z]])
    m.grid(mat,rows,reverse=True,smooth=False)
    for row,back in ((rows[0],True),(rows[-1],False)):
        # Eight edges are capped with three quads across the section.
        v=np.array(row[:-1])
        m.add(mat,v,[[0,1,4,5],[1,2,3,4],[5,6,7,0]] if not back else [[5,4,1,0],[4,3,2,1],[0,7,6,5]],smooth=False)
    # Molded rests and two recessed fork slots.
    for x in [-.505,0.,.505]:
        m.box(mat,[x,0,.038],(.303 if x!=0 else .21)*X,Y*.42,Z*.084)
    for x in (-.45,.45):
        m.box(mat,[x,0.,.236],X*.103,Y*.43,Z*.061)
        for sign in (-1,1):
            a=x*X+Y*(sign*.209)+Z*.249
            b=x*X+Y*(sign*.126)+Z*.454
            m.beam(mat,a,b,.076,.037)
    # Alternating red and white doubly reflective front and back faces.
    for sign in (-1,1):
        y=Y*sign*.145
        m.box('reflector',y+Z*.555,.703*X,Y*.008,Z*.071)
        m.box('lens',y+Z*.589,.691*X,Y*.009,Z*.005)
        m.box(mat,y+Z*.215,.828*X,Y*.058,Z*.036)
        m.box(mat,y+Z*.682-.075*sign*Y,X*1.10,Y*.141,Z*.044)
        for x in [-.486,.486]:
            m.box(mat,x*X+y+Z*.553,.047*X,Y*.031,Z*.171)
        # Overlapping ears take the interlocking pin on the short end.
        for z in ((.147,.493) if sign>0 else (.28,.587)):
            m.box(mat,sign*.664*X+z*Z,.082*X,Y*.145,Z*.074)
    for x in (-.405,.405):
        m.box('iron',x*X+.741*Z,.133*X,Y*.089,Z*.012)
    m.tube(mat,[.0,0,.731],[0.,0.,.769],.079,10)
    m.box(mat,[0,0,.759],.132*X,.132*Y,Z*.019)
    # Three continuous contact faces per side prevent snagging on trim.
    q=[[-.227,-.024],[.227,-.024],[.227,.209],[.14,.46],[.14,.736],[-.14,.736],[-.14,.46],[-.227,.209]]
    for mo,x in ((m.col,.674),(m.lod,.66)):
        v=np.array([[-x,y,z] for y,z in q]+[[x,y,z] for y,z in q])
        f=[[i,(i+1)%8,(i+1)%8+8,i+8] for i in range(8)]
        f.extend([[0,7,2,1],[7,6,3,2],[6,5,4,3],[8,9,10,15],[15,10,11,14],[14,11,12,13]])
        mo.add(mat,v,f,smooth=False)
    for sign in [-1,1]:
        y=sign*.145
        m.lod.patch('reflector',[-.356,y,.527],[.356,y,.527],[.356,y,.592],[-.356,y,.592],reverse=sign>0)
    return m

class Blocks:
    def __init__(self,ms,props,work):
        self.protos=[module(ms,c) for c in ['red','white']]
        self.props=props;self.work=work;self.count=0;self.runs=0
        self.layout=[]
    def item(self,a,b,group,idx,name):
        x=unit(b-a)
        p=(a+b)*.5
        length=np.linalg.norm(b-a)
        if not .77<length<2.05:raise ValueError((length,a,b,name))
        obj=self.protos[idx%2]
        scale=[(length-.012)/LEN,1.,1.]
        ref='/'+ART+key(obj.name)+'.dae'
        self.props.append(shape(name,ref,p,orient(x),scale,'Collision Mesh',group))
        self.layout.append([name,*p,*x,length])
        self.count+=1
    def run(self,name,points,zone='park',pitch=LEN,gap=0.,first=0,fit=True):
        points=np.asarray(points)
        d=dist(points)
        p=d[-1]
        n=max(1,int(round((p+gap)/(pitch+gap))))
        if np.linalg.norm(points[0]-points[-1])<.001:n+=n%2
        x=np.linspace(0.,p+gap,n+1)
        x=np.stack([x[:-1],x[1:]-gap],axis=-1)
        q=np.stack([np.interp(x,d,row) for row in points.T],axis=-1)
        if fit:
            q[:,:,2]=self.work.surface(q)
        for i,(a,b) in enumerate(q):
            self.item(a,b,'ss14_'+zone,i+first,name+'_'+str(i).zfill(3))
        self.runs+=1
    def line(self,name,l,a,b,side,zone='park',setback=.33,**opts):
        s=spacing(a,b,.46)
        q=setback(s) if callable(setback) else setback
        d=l.edge(s,side)-side*q
        self.run(name,l.P(s,d),zone,**opts)
    def xy(self,name,points,h,zone='park',**opts):
        p=np.asarray(points)
        q=xyz(p,h(p) if callable(h) else h)
        self.run(name,q,zone,**opts)
    def uv(self,name,points,zone='quay',**opts):
        self.xy(name,br(*np.array(points).T),base_z,zone,**opts)
    def court(self,name,points,**opts):
        self.xy(name,court(*np.array(points).T),oval_z,'courts',**opts)
    def across(self,name,line,s0,d0,s1,d1,zone='levee',**opts):
        self.run(name,[line.P(s0,d0),line.P(s1,d1)],zone,**opts)

