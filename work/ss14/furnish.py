"""Installed BeamNG props. Map holds references only."""
from surfaces import *
from fabric import *
from ohashi import spacing,on,N,D
from earthwork import sample
from itertools import count
from pathlib import Path
RALLY='/art/shapes/race/rally/rally_assets/'
OBJ='/art/shapes/objects/'
SUPPORT='ss14_support'
BARRIER='ss14_guard'
CONTROL='ss14_controls'
FAN='ss14_spectator'
BARREL='levels/west_coast_usa/art/shapes/objects/sandbarrel.dae'
def ground(xy,work):
    p=np.asarray(xy)
    return xyz(p,sample(work.h,*np.moveaxis(p,-1,0)))
def asset(ref):
    if ref in ('sandbarrel','guardrail1_white'):return '/'+ART+'wca/'+ref+'.dae'
    if ref in ('cone','s_concrete_arrow_barrier'):return '/art/shapes/race/'+ref+'.dae'
    if ref.startswith('s_') and ref!='s_bollard_big_lightpole':return RALLY+ref+'.dae'
    return OBJ+ref+'.dae'
def place(props,ref,pos,x,scale=None,col='None',group=SUPPORT,name=None):
    if isinstance(scale,(float,int)):scale=[scale]*3
    if name is None:name=ref+'_'+str(len(props)).zfill(5)
    props.append(shape(name,asset(ref),pos,orient(x),scale,col,group))
def barrel(props,work,uv,n=5,spacing=.594,dir=bd):
    # Local .link lets the virtual filesystem resolve the installed WCA
    # prop with its own LODs. A light reflective sleeve covers the centre.
    work.files[ART+'wca/sandbarrel.dae.link']=(json.dumps(dict(path='/'+BARREL,type='normal'))+'\n').encode()
    for i in range(n):
        c=br(*uv)+(i-.5*(n-1))*spacing*dir
        place(props,'sandbarrel',xyz(c,base_z(c)-.007),dir,[.45,.45,.521],'Collision Mesh',CONTROL)
def cone(props,p,tangent,group=SUPPORT,sc=1.):
    place(props,'cone',p,tangent,1.26*sc,group=group)
def course_cone(props,p,tangent,group=SUPPORT):
    # Use the small orange single-band physical cone on the driving route.
    # The static cones behind closures and at service tents stay instanced.
    name='cone_'+str(len(props)).zfill(5)
    props.append(shape(name,'/vehicles/cones/small_orange_white_single.pc',p,
                       orient(tangent),group=group,physicsProp='cones'))
def marker(props,line,s,d,side=1):
    # Keep the slot in the placement sequence so other prop IDs stay stable.
    # package.py passes these references to the level script, never TSStatic.
    name='anticut_'+str(len(props)).zfill(5)
    props.append(shape(name,'/vehicles/anticut/default.pc',line.P(s,d),
                       orient(line.T(s)*side),group=CONTROL,physicsProp='anticut'))
def signage(props,work):
    def board(name,line,s,d,side=1,base=.19,sc=1.):
        p=line.P(s,d)+Z*base
        place(props,'s_rally_signboard_'+name,p,-line.N(s)*side,sc,group=CONTROL)
    # The lamp stands by the brown rail opposite the active clock. The
    # timing beam is just in front of the chalk line, upstream of both.
    lc=main.P(*start_clock)
    place(props,'s_rally_start_tree',lc,-main.N(start),1.,group=CONTROL)
    # The built-in rally clock extension creates its own display mesh.
    for d in start_cells:
        place(props,'s_rally_start_sensor',main.P(start+start_beam,d),main.T(start)*np.sign(d),.96,group=CONTROL)
    for d in start_flags:board('start',main,start,d,base=.105)
    board('end_of_area',main,area_end,3.359,base=.807,sc=.98)
    board('medical_point',main,first_aid,3.344,base=.818,sc=1.02)
    for s in (38.46,51.93):course_cone(props,main.P(s,3.291),main.T(s))
    for s in (7.,10.,15.,18.,21.):
        course_cone(props,main.P(s,-3.08),main.T(s))
    # At the flying finish the official yellow boards and red boards are
    # about 100 m apart. The control itself is beyond both arches.
    for u,kind in [(finish_u-100.,'finish_entry'),(finish_u,'finish')]:
        for d in (4.01,.37):board(kind,bridge,u+96,d,1,.20,1.01)
    # The final zone ends on the far side of the bridge abutment.
    board('end_of_area',runout,.18,4.634,1,.34,.98)
    for u in (finish_u-102.,finish_u-98.,finish_u-2.,finish_u+2.):
        course_cone(props,bridge.P(u+96,3.913),bd)
    for u in (362.4,372.2,377.61):course_cone(props,bridge.P(u+96,4.06),bd)
    # Small station for the start officials along the school footpath.
    from east import gazebo
    def path_base(s,d):
        p=main.P(s,d)
        p[2]=main.z(s,main.edge(s,np.sign(d))+.12*np.sign(d))+.117
        return p
    base=path_base(40.63,-5.779)
    gazebo(props,work,base,main.T(40.63),'sky_hall_canopy',(.548,.545,.61))
    place(props,'s_rally_fold_table_01',base+xyz(main.N(40.63)*1.02,0),main.N(40.63),group=CONTROL)
    for s in [-.45,.49]:place(props,'s_rally_fold_chair_01',base+xyz(main.T(40.63)*s,0),main.N(40.63),group=CONTROL)
    for i in range(2):
        ref='/art/shapes/garage_and_dealership/Clutter/clutter_workshop_fire_extinguisher.dae'
        props.append(shape('extinguisher_'+str(i),ref,path_base(42.53+.26*i,-4.26),orient(main.T(42.55)),group=CONTROL))
    lamp='floodlight_portable.dae'
    work.files[ART+'wca/'+lamp+'.link']=(json.dumps(dict(path='/levels/west_coast_usa/art/shapes/objects/'+lamp,type='normal'))+'\n').encode()
    props.append(shape('timing_tower','/'+ART+'wca/'+lamp,path_base(52.74,4.94),orient(main.T(52.74)),[.464,.465,.469],group=CONTROL))
    for s in np.arange(446.,467.,3.55):course_cone(props,main.P(s,-3.236),main.T(s))
    for s in np.arange(468.,484.,3.6):course_cone(props,main.P(s,-3.47),main.T(s))
    for s,d in [(796.,-3.154),(804.,-3.129),(938.,2.76),(954.,2.24),(983.,3.58),(1011.,2.45),(1104.,3.82)]:
        marker(props,main,s,d)
    for s,d in [(205.1,2.13),(208.81,2.19),(230.,2.21),(506.,2.41),(513.,2.32)]:
        marker(props,north,s,d)
    for l,s,d,side in [(main,219.,-3.,-1),(main,369.,3.18,1),(main,642.2,3.3,1),(main,699.1,-3.23,-1),(main,712.,-3.17,-1),(main,833.,-3.21,-1),(main,843.7,2.25,1),(main,850.,-2.53,-1),(ramp,206.,-3.386,-1)]:
        marker(props,l,s,d,side)
    for l,s,d,ref in [(main,228.,-3.19,'left'),(main,780.,3.19,'right'),(main,834.,-3.1,'left'),(main,926.,-2.65,'left'),(main,985.45,-2.79,'left'),(main,1058.83,2.93,'right'),(main,1150.,-3.46,'left'),(river,11.,-3.83,'straight'),(north,515.,-2.69,'left'),(ramp,195.93,-3.25,'left')]:
        place(props,'s_corner_dir_'+ref,l.P(s,d),-l.T(s),.9,group=CONTROL)
def steel_path(props,p,sign,omit_first=False):
    # Use the installed two-metre W-beam and post. The road chord sets
    # the pitch of every span, including both returns into a closed street.
    for low,high in zip(p,p[1:]):
        vec=high-low
        place(props,'guardrail1_white',.5*(low+high)+Z*.623,vec*sign,[(np.linalg.norm(vec)+.034)/2.04,1.,1.012],'Collision Mesh',BARRIER)
    ts=unit(np.gradient(p[:,:2],axis=0))
    for i,t in enumerate(p):
        if not i and omit_first:continue
        place(props,'guardrailpost',t+.132*xyz(left(ts[i]),0.)*sign-.342*Z,sign*ts[i],[1.15,.85,1.],group=BARRIER)
def steel(props,line,a,b,sign):
    s=spacing(a,b,2.02)
    d=line.edge(s,sign)+sign*.375
    p=line.P(s,d)
    steel_path(props,p,sign)
    return p
def levee_returns(ms,props,m):
    # The T-junction is behind the first hairpin. The barrier at the
    # closed street lies behind two white rail returns, not on the apex.
    q=next(o.edgepos for o in ms if o.name=='road_side_south_levee')
    for side,s,edge in [(-1,239.,q[0]),(1,254.,q[-1])]:
        k=dist(edge)
        tangent=unit(np.gradient(edge[:,:2],axis=0))
        p=edge+side*.36*xyz(left(tangent),0.)
        p[0]=main.P(s,main.edge(s,-1)-.375)
        for a,b in ([(0.,k[4]),(k[4],k[-1]-1.2)] if side<0 else [(0.,3.63),(5.97,k[-1]-1.2)]):
            st=spacing(a,b,2.02)
            pts=np.stack([np.interp(st,k,y) for y in p.T],axis=1)
            steel_path(props,pts,side,a<.01 or side<0)
    # Back of the two vertical sign panels seen above the portable arrow.
    x=xyz(unit(q[-1,0,:2]-q[-1,1,:2]),0.)
    y=np.cross(Z,x)
    c=np.array([-55.78,-540.49,16.09])
    for i in (-1,1):
        a=c+i*.234*x
        m.tube('alloy',a-.39*Z,a+2.147*Z,.033)
        m.box('jamb',a+1.492*Z+.065*y,.403*x,.059*y,1.31*Z)
        for dz in (.952,2.026):
            m.box('aluminium',a+dz*Z+.019*y,.383*x,.036*y,.035*Z)
def reflectors(m,p):
    from directions import disc
    for j in range(1,len(p),4):
        t=unit(xyz((p[j]-p[j-1])[:2],0.))
        n=np.cross(Z,t)
        b=p[j]-.122*n
        m.beam('alloy',b+.679*Z,b+.949*Z,.028)
        m.tube('aluminium',b-.032*t+.938*Z,b+.031*t+.938*Z,.066)
        disc(m,'reflector',b-.034*t+.938*Z,-n,Z,.058)
        disc(m,'lens',b+.034*t+.938*Z,n,Z,.059)
def side_rails(ms,props):
    hardware=Mesh('junction_hardware','None',BARRIER)
    ms.append(hardware)
    if any(m.name=='road_side_south_levee' for m in ms):levee_returns(ms,props,hardware)
    for side,pairs in [(-1,[(130.,184.),(188.,207.),(216.,239.),(254.,389.),(392.,397.4),(792.,793.)]),(1,[(120.6,132.8),(268.5,284.5),(292.,349.),(467.,603.88),(643.6,699.3),(713.8,787.3)])]:
        for a,b in pairs:
            if b-a>1.4:
                p=steel(props,main,a,b,side)
                if side<0 and a<=254.:reflectors(hardware,p)
    steel(props,main,924.5,939.1,1)
    course_cone(props,main.P(939.18,2.55),main.T(939.))
    for s in [208.,210.,212.,214.,700.8,703.5,707.5,710.3]:
        marker(props,main,s,main.edge(s,-1)-.24,-1)
    # Separate Japanese three-pipe pedestrian rail. Native W-beams cannot
    # represent this open white tubular fence at the school and the crest.
    for label,lines,color in [
      ('school',[(main,1.,90.22,1),(main,99.7,110.,1)],'bronze_rail'),
      ('canal',[(main,1.,38.76,-1),(main,43.07,61.51,-1),(main,75.8,109.62,-1)],'porcelain'),
      ('bank',[(main,805.59,833.35,1),(main,840.,847.,-1),(main,888.,934.5,1),(ramp,bank_out,198.,-1),(ramp,bank_out,193.6,1)],'porcelain')]:
        m=Mesh('pipe_rail_'+label,'None',BARRIER);ms.append(m)
        for line,a,b,sign in lines:
            s=spacing(a,b,3.01 if label=='school' else 2.03)
            d=line.edge(s,sign)+sign*(.298 if label!='bank' else .31)
            p=line.P(s,d)
            if label!='bank':p[:,2]+=.132
            else:p[:,2]-=.046
            l=xyz(line.N(s),0)
            f=xyz(line.T(s),0)
            if line is ramp:
                from bank_corner import rail
                p,n=rail(sign,b)
                p[:,2]-=.046
                l=xyz(n,0.)
                f=xyz(-left(unit(n)),0.)
            if line is ramp and sign<0:
                # Slim marked upright just behind the terminal post.
                base=p[0]-.145*l[0]
                m.tube('alloy',base-.246*Z,base+2.94*Z,.066,10)
                for h in (.88,1.23):
                    m.tube('reflector',base+h*Z,base+(h+.078)*Z,.069,10)
            m.tube(color,p-.212*Z,p+1.053*Z,.058,8)
            m.box(color,p+1.04*Z,f*.112,unit(l)*.116,Z*.036)
            if line is ramp:
                q=p[::3]+1.064*Z
                m.tube('reflector',q,q+.085*Z,.05,8)
            if label=='school':
                m.tube('reflector',p[::3]+Z*1.053,p[::3]+Z*1.079,.048,8)
            for z in ([.307,.625,.988] if label=='school' else [.342,.61,.94]):
                m.sweep(color,p+z*Z,l,Z,__import__('ohashi').ellipse(.035,.035,7),smooth=True)
            m.col.sweep('alloy',p,l,Z,[[-.05,-.01],[.05,-.01],[.05,1.043],[-.05,1.043]],caps=True)
def make(ms,props,work):
    signage(props,work)
    barrel(props,work,hub,4)
    barrel(props,work,return_hub,2,.594,bd)
    work.files[ART+'wca/guardrail1_white.dae.link']=(json.dumps(dict(path='/levels/west_coast_usa/art/shapes/objects/guardrail1_white.dae',type='normal'))+'\n').encode()
    side_rails(ms,props)
if __name__=='__main__':
    m=[];p=[];make(m,p,SimpleNamespace(files={}))
    print('Native',len(p),sum(map(len,m)),[o['shapeName'] for o in p[:3]])
    paths=set(v for f,v in json.loads(Path('resources.json').read_text()))
    print(set(o['shapeName'] for o in p if o['shapeName'][1:] not in paths))

