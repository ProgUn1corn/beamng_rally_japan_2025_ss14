"""Temporary interlocking, two-tone reflector barriers used at Shirahama.
The two visual shells are instanced. Each uninterrupted row has a shared
collision surface, independent of the moulded handles, slots and feet.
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
    m.tube(mat,[.0,0,.731],[0.,0.,.769],.079,10)
    m.box(mat,[0,0,.759],.132*X,.132*Y,Z*.019)
    # This shell is only for distant views.
    q=[[-.227,-.024],[.227,-.024],[.227,.209],[.14,.46],[.14,.736],[-.14,.736],[-.14,.46],[-.227,.209]]
    v=np.array([[x,y,z] for x in (-.66,.66) for y,z in q])
    f=[[i,(i+1)%8,(i+1)%8+8,i+8] for i in range(8)]
    f.extend([[0,7,2,1],[7,6,3,2],[6,5,4,3],[8,9,10,15],[15,10,11,14],[14,11,12,13]])
    m.lod.add(mat,v,f,smooth=False)
    for sign in [-1,1]:
        y=sign*.145
        m.lod.patch('reflector',[-.356,y,.527],[.356,y,.527],[.356,y,.592],[-.356,y,.592],reverse=sign>0)
    return m

def joined_rows(layout):
    """Follow the ends of adjacent modules, including joins between layout runs."""
    from scipy.spatial import cKDTree
    a=np.array([r[1:] for r in layout])
    delta=a[:,3:6]*a[:,6:]*.5
    ends=np.stack((a[:,:3]-delta,a[:,:3]+delta),axis=1).reshape(-1,3)
    links={}
    for i,j in sorted(cKDTree(ends).query_pairs(.15)):
        # The largest intentional seam at a layout boundary is 12 cm.
        # A fork is ambiguous, so do not silently bridge a course opening.
        assert i not in links and j not in links and i//2!=j//2
        ends[i]=ends[j]=(ends[i]+ends[j])*.5
        links[i]=j
        links[j]=i
    visited=set()
    for start in sorted(range(len(ends)),key=lambda k:k in links):
        if start//2 in visited:continue
        path=[ends[start]]
        ids=[]
        i=start
        while i//2 not in visited:
            visited.add(i//2)
            ids.append(i//2)
            path.append(ends[i^1])
            if i^1 not in links:break
            i=links[i^1]
        closed=(i^1 in links)
        if closed:assert i==start
        yield ids,np.array(path),closed
    assert len(visited)==len(layout)

def wall_strip(m,p,closed):
    # Round the direction change locally. Each side has one shared edge
    # through the full height, without a ledge for the wheel to climb.
    if closed:p=p[:-1]
    curve=[]
    for i,v in enumerate(p):
        if not closed and i in (0,len(p)-1):
            curve.append(v)
            continue
        a,b=unit(v-p[i-1]),unit(p[(i+1)%len(p)]-v)
        if a@b>.99985:
            curve.append(v)
            continue
        for t in np.linspace(0.,1.,5 if a@b<.94 else 3):
            curve.append(v+.32*(t*t*b-(1.-t)**2*a))
    c=np.array(curve)
    if closed:c=np.vstack((c,c[0]))
    t=unit(np.diff(c,axis=0))
    n=unit(np.cross(Z,t))
    prev=n[-1] if closed else n[0]
    last=n[0] if closed else n[-1]
    a,b=np.vstack((prev,n)),np.vstack((n,last))
    lateral=(a+b)/(1.+np.sum(a*b,axis=1)[:,None])
    # Keep both rim and foot inside the visual profile. The slightly
    # tapered wall replaces the stepped feet and separate module caps.
    section=np.array([[-.216,-.025],[.216,-.025],[.143,.735],[-.143,.735]])
    corners=c[:,None,:]+lateral[:,None,:]*section[None,:,0:1]+Z*section[None,:,1:2]
    assert np.min(np.sum(np.diff(corners,axis=0)*t[:,None,:],axis=2))>0.
    m.col.sweep('red_shell',c,lateral,Z,section,caps=not closed)

def contacts(ms,layout):
    # The small black filler caps render on the same static object as the
    # continuous collider. Keep all shell and LOD meshes instanced.
    zones={}
    for ids,p,closed in joined_rows(layout):
        name=layout[ids[0]][0].rsplit('_',1)[0]
        if name not in zones:
            zones[name]=Mesh('caps_'+name,'None','ss14_blocks')
            ms.append(zones[name])
        m=zones[name]
        a=np.array([layout[i][1:] for i in ids])
        x=a[:,3:6]
        y=unit(np.cross(Z,x))
        z=unit(np.cross(x,y))
        axis=x*(a[:,6:]-.012)/LEN
        for end in (-.405,.405):
            m.box('iron',a[:,:3]+end*axis+.741*z,.133*axis,.089*y,.012*z)
        wall_strip(m,p,closed)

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
        self.props.append(shape(name,ref,p,orient(x),scale,'None',group))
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

