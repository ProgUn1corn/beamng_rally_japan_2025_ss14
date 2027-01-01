"""Public road ends outside the competitive line, in the original metre grid.
Each transition starts with the full cross-section of the engineered road.
At the other end meet the OSM centreline tangent, width and ground elevation.
"""
from fabric import *
from surfaces import main,runout,br,smooth,left
from scipy.interpolate import PchipInterpolator
from skyhall import loc,local,E,N,D,L,entry
from dataclasses import dataclass

def interp(a,k):
    t=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    return np.stack([np.interp(k,t/t[-1],c) for c in a.T],axis=-1)

def section(x,y,z,dx,dy,n=7,crown=.027):
    u=np.linspace(-.5,.5,n)
    return np.array([x,y,z])+u[:,None]*np.array([dx,dy,0.])-np.abs(u[:,None])*2.*crown*Z

def panel(ms,name,points,*,fade=True,style='dashes',kerbs=0.,end=0,cap='main',mat='city',step=2.85):
    from paving import mapping
    m=Mesh('street_'+name,'Visible Mesh','ss14_surface')
    n=len(points[0])
    rows=[points[0]]
    for q in points[1:]:
        p=rows[-1]
        if isinstance(q,tuple):q=section(*q,n)
        if len(q)!=n:q=interp(q,np.linspace(0.,1.,n))
        dist=np.linalg.norm(q-p,axis=1).max()
        rows.extend(p[None]+np.linspace(0.,1.,max(2,int(np.ceil(dist/step)+1)))[1:,None,None]*(q-p))
    p=np.stack(rows)
    # Lateral direction is always left looking along the adjoining street.
    if np.cross(p[1,0]-p[0,0],p[0,-1]-p[0,0])[2]<0:p=p[:,::-1].copy()
    a,b,c,d=p[:-1,:-1],p[1:,:-1],p[1:,1:],p[:-1,1:]
    det=np.minimum(np.cross(b-a,c-a)[...,2],np.cross(c-a,d-a)[...,2])
    if det.min()<=0:
        i,j=np.unravel_index(np.argmin(det),det.shape)
        raise ValueError((name,i,j,det.min(),p[i:i+2,[0,-1]].round(2)))
    # The lightly coloured terminal band softens the change to city asphalt.
    if fade and len(p)>=5:
        split=max(2,len(p)-5)
        m.grid(mat,p[:split+1],mapping(p[:split+1]))
        m.grid('public_worn',p[split:],mapping(p[split:]))
    else:m.grid(mat,p,mapping(p))
    m.street=(p,fade,style,kerbs,cap)
    ms.append(m)
    return p
def branch(ms,n):
    return next(t.edgepos[:,-1] for t in ms if t.name=='road_side_'+n)
def build(ms):
    from civil import west_grade
    from crossroads import pos
    from route301 import strip
    # South levee, continuation behind the marshal-controlled first hairpin.
    panel(ms,'south_bound',[branch(ms,'south_levee'),(-43.06,-586.6,16.075,6.47,2.24),
        (-39.42,-594.73,16.063,5.89,2.06),(-33.26,-609.1,16.059,5.38,1.92),
        (-26.06,-629.86,16.029,5.199,1.79)],style='yellow')
    # Continue the second, upper, arm into the southern carriageway of Route 301.
    south=strip(-1)[1][-5:,0][::-1]
    panel(ms,'south_rise',[branch(ms,'split'),(-107.89,-263.,16.53,-6.44,-.91),
        (-110.13,-242.,16.936,-6.49,-.65),(-112.01,-223.,17.341,-6.46,-.72),
        (-114.18,-211.78,17.595,-6.42,-1.19),(-117.13,-202.1,17.86,-6.58,-1.93),
        (-118.97,-195.1,18.039,-6.84,-1.19),south],style='street',fade=False,kerbs=.52)
    # Small road at the raised crosswalk by the park.
    panel(ms,'park_gate',[branch(ms,'park_access'),(-166.74,-85.87,11.672,.77,5.42),
        (-174.36,-83.27,11.47,.91,4.91),(-181.3,-82.11,11.32,.46,4.54),
        (-187.29,-81.59,11.043,.383,4.38)],style='lane')
    # Northbound street forks just past the hilltop. One branch drops under
    # the bridge. The second follows the crest to the Toyota Ohashi junction.
    mouth=branch(ms,'shirahama_jct')[::-1]
    fork=panel(ms,'levee_head',[mouth,(-128.91,55.6,16.575,-7.26,-.51),
        (-130.35,64.,16.55,-8.18,-.94),(-131.67,70.4,16.562,-9.56,-.49),
        (-132.02,75.18,16.573,-11.54,-.22)],fade=False,style='fork')[-1]
    k=len(fork)//2
    north=next(o for o in ms if o.name=='road_levee_south')
    final=north.parts[0][1][-7:][::-1]
    panel(ms,'levee_high',[fork[:k+1],(-127.68,82.75,16.621,-5.92,1.06),
        (-125.58,92.37,16.68,-5.94,1.177),(-124.47,101.74,16.723,-6.12,.60),
        final],style='street',fade=False,kerbs=.82)
    panel(ms,'levee_low',[fork[k:],(-135.33,86.31,16.512,-5.65,-.37),
        (-136.17,100.5,16.056,-5.59,-.49),(-138.24,119.45,14.91,-5.59,-.62),
        (-140.45,140.,13.716,-5.58,-.55),(-141.92,158.,12.735,-5.53,-.28),
        (-142.06,173.,11.907,-5.51,.09),(-141.993,180.88,11.443,-5.49,.20)],style='dashes')
    # The 4.7-m station sidewalks narrow into the residential side paths.
    half=5.24
    west=xyz(br(-222.,np.linspace(half,-half,9)),west_grade(-222.))
    panel(ms,'downtown',[west,(-229.65,226.68,11.782,-1.80,-9.9),
        (-236.77,229.06,11.439,-3.35,-8.123),(-244.99,234.36,11.095,-3.48,-6.319),
        (-251.36,238.,10.919,-1.63,-5.629),(-256.33,239.11,10.822,-.79,-5.446)],kerbs=4.73,style='yellow')
    # The new stadium ring shares runout.points[-1] at the west stop line.
    hall_axis(ms)


# Permanent street on the west side of the Sky Hall forecourt.
def street_x(y):return -89.61+.0084*(np.asarray(y)+35.)
def street_z(y):return 8.786+.00058*(np.asarray(y)+39.)-.022*np.cos((np.asarray(y)+22.)*.054)
def axis(y,d=0.):
    return xyz(loc(street_x(y)+d,y),street_z(y)-.0088*np.abs(d))
def hall_axis(ms):
    left_edges=[(-74.45,4.12,(-382.72,-479.85,8.654,-1.11,-5.40),'station'),
                (-38.97,3.27,(-382.69,-434.96,8.884,-.551,-4.379),'park'),
                (28.77,3.68,(-382.62,-367.01,9.008,-.641,-5.461),'north'),
                (95.35,3.74,(-370.88,-301.46,8.909,-.663,-5.462),'sky_north')]
    lanes=[-99.,-89.3,-84.,-20.,-10.,0.,8.,18.,37.,*np.linspace(39.27,52.33,9),56.,68.,83.,108.]
    for c,w,_,_ in left_edges:lanes.extend(np.linspace(c-w,c+w,7))
    strip=panel(ms,'sky_boulevard',[axis(y,np.linspace(3.74,-3.74,7)) for y in sorted(lanes)],
        fade=False,style='boulevard',kerbs=0.)
    panel(ms,'sky_boulevard_s',[strip[0,::-1],(-365.58,-505.36,8.703,6.61,-.72),
        (-366.82,-515.27,8.64,5.475,-.615)],style='dashes')
    # The north continuation shares this terminal section with the
    # approach from Route 301. The visitor entrance is open at y=45.8.
    for center,width,p,title in left_edges:
        src=axis(np.linspace(center+width,center-width,7),-3.74)
        q=section(*p)
        mid=(.60*src+.40*q)
        mid[:,2]-=.021
        panel(ms,'sky_local_'+title,[src,mid,q],style='side')
    # Use precisely the same seven vertices as the existing west entrance.
    a=axis(np.linspace(-78.57,-70.33,7),3.74)
    e=next(o for o in ms if o.name=='road_school_west')
    last=e.parts[0][1][:7]
    p=panel(ms,'sky_exit',[a,.54*a+.46*last,last],fade=False,style='school',step=2.15)
    # Keep the alley on the south side connected to the main road.
    w=e.parts[0][1].reshape(-1,7,3)
    low=np.vstack((p[-3:-1,0],w[:2,0]))
    panel(ms,'sky_alley',[low,(-338.41,-480.54,9.079,4.715,.23),
        (-338.24,-493.11,9.197,4.,-.083)],style='lane')
def nodes(ms):
    return (m.street for m in ms if hasattr(m,'street'))
def edge_grade(ground,layers,D,X,Y,ms):
    # The gap between the mesh and the editable terrain decreases to 9 mm
    # at a decal. A short shared slope prevents a kick on the last quad.
    terminals=[p for p,fade,*_ in nodes(ms) if fade]
    terminals.extend(m.fade_out for m in ms if hasattr(m,'fade_out'))
    for p in terminals:
        a=p[-1].mean(axis=0)
        t=unit((a-p[-2].mean(axis=0))[:2]);n=left(t)
        hit=(abs(X-a[0])<15)&(abs(Y-a[1])<15)
        x=X[hit]-a[0];y=Y[hit]-a[1]
        k=x*t[0]+y*t[1];u=x*n[0]+y*n[1]
        w=np.linalg.norm(p[-1,0]-p[-1,-1])*.5
        slope=(a[2]-p[-2,:,2].mean())/np.linalg.norm((a-p[-2].mean(axis=0))[:2])
        h=np.interp(u,(p[-1,:,:2]-a[:2])@n,p[-1,:,2])+slope*k-.011
        fade=smooth((k+5.)/4.25)*smooth((7.3-k)/5.)*smooth((w+2.-abs(u))/1.32)
        ground[hit]+=fade*(h-ground[hit])
        cells=layers[hit]
        cells[(fade>.17)&(abs(u)<w+.4)]=5
        layers[hit]=cells

def overlay(o,points,erase):
    """Keep one patch of asphalt per street and retain adjacent sidewalks."""
    name=o.get('name','')
    x,y=points[:,:2].T
    if any(s in name for s in ('826046609','826046610','539656810','539656815')):
        return np.ones(len(x),bool)
    # The new Route 301 contains both complete carriageways on the bridge.
    # Keep the ends of each city road just below its new terminal.
    apron=name.endswith(('_b','_b1'))
    pad=1.93 if apron else -.26
    if name.startswith('dr_r_301_'):
        return (x>-389.94+pad)&(x<388.+.423*(y+268.31)-pad)
    for key,side in [('146765867',x-703.),('146767775',-y-305.7),('146749872',x*0.-10.),
            ('146749999',y+129.09),('146752847',-x-370.28),('146758683',x*0.-10.),
            ('608921385',x*0.-10.),('146761633',x*0.-10.),('146766252',-y-257.12),
            ('595711304',y+132.65)]:
        if key in name:return side < -pad
    # Extend the intact decal a short distance *under* the mesh terminal.
    # Markings stop a little earlier, where the newly painted line begins.
    asphalt=name.endswith(('_b','_b1'))
    r=2.25 if asphalt else -.19
    if any(k in name for k in ('146753272','146753940','146756649','146760165','146751417_seg_0_3','844799682')):
        return np.ones(len(x),bool)
    rules=[('526167628',y-180.87),('146900381',-y-629.84),
           ('146767000',-x-187.275),('112183273_seg_0_2',-x-256.32),('963551391',x-709.33),
           ('146757364_seg_0_4',-x-382.7),('146762983',-x-382.66),
           ('146755485',-x-382.60),('146766462',-x-370.85),
           ('146766142',-y-515.25),('146762080',-y-493.08)]
    for key,d in rules:
        if key in name:return d < -r
    if '972309820' in name:erase|=(y<-180.)&(y>-283.)
    if any(s in name for s in ('1461294949','1461294945','1241563296','1448532038')):erase[:]=True
    if 'footway' in name or 'jm_' in name:
        erase|=(x<-326.)&(x>-372.)&(y>-501.)&(y<-286.)
        erase|=(x>-260)&(x<-204)&(y>213)&(y<244)
    # Restore the two arms of the through road at the exit crossing.
    if '146752658' in name or '608923556' in name or '963551393' in name:
        erase[(y>213.)&(y<245.)]=False
    return erase


def paint(m,top,p,w=.12,mat='paint',rise=.009):
    # Resample both edges after widening so stripes follow the actual crown.
    a=np.array(p)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
    if t[-1]<.022:return
    ss=np.unique(np.r_[t,np.linspace(0,t[-1],2+int(t[-1]/.82))])
    v=np.stack([np.interp(ss,t,r) for r in a.T],axis=1)
    v=v[np.r_[True,np.diff(ss)>.0001]]
    n=unit(left(np.gradient(v[:,:2],axis=0)))
    edge=v[:,None,:]+xyz(n,0.)[:,None,:]*np.array([-.5*w,.5*w])[None,:,None]
    edge[:,:,2]=top(edge)+rise
    m.grid(mat,edge)
def zebra(m,top,o,t,width=6.6,length=3.27,n=8):
    v=xyz(unit(t)[:2],0.);u=np.cross(Z,v)
    for i in range(n):
        c=o+width*((i+.5)/n-.5)*u
        paint(m,top,[c-length*.5*v,c+length*.5*v],width*.52/n,'paint',.011)
def path_only(v,lo,hi):
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
    lo=max(0.,lo);hi=min(hi,s[-1])
    if hi<lo+.14:return []
    return np.vstack([interp(v,lo/s[-1]),v[(s>lo+.01)&(s<hi-.01)],interp(v,hi/s[-1])])
def walk(m,p,out,w,h,side,tiles=True):
    from paving import mapping
    v=p+np.broadcast_to(h,(len(p),))[:,None]*Z
    b=v+out*np.broadcast_to(w,(len(v),))[:,None]
    r=v+(b-v)*.13
    for x in (m,m.col):
        mat=np.stack([v,b],axis=1)
        x.grid('concrete',mat,mapping(mat,3.2),reverse=side<0)
        x.grid('concrete_dim',np.stack([p-.076*Z,v],axis=1),reverse=side<0)
        x.grid('concrete_dim',np.stack([b,b-.48*Z],axis=1),reverse=side<0)
        for i in [0,-1]:
            x.patch('concrete_dim',v[i],b[i],b[i]-.45*Z,v[i]-.45*Z,reverse=(side<0)^(i==-1))
    if tiles:
        # Split expansion joints around the accessible kerb ramps.
        s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
        ix=np.arange(1.1,s[-1]-.4,2.24)
        if len(ix):
            c=interp(v,ix/s[-1]);d=interp(b,ix/s[-1])
            m.beam('jamb',c+.003*Z,d+.003*Z,.016,.005)
        m.beam('parapet',v[1:]-.005*Z,v[:-1]-.005*Z,.08,.023)
    return b
def make(ms,props,work):
    from landscape import linked
    from directions import disk_plate
    paintwork=Mesh('public_street_paint','None','ss14_streets')
    stone=Mesh('public_walks','None','ss14_streets')
    extra=Mesh('boulevard_detail','None','ss14_streets')
    ms.extend([stone,paintwork,extra])
    top=work.surface
    for p,fade,style,width,cap in nodes(ms):
        if style=='boulevard':continue
        center=(p[:,0]+p[:,-1])*.5
        length=np.linalg.norm(np.diff(center,axis=0),axis=1).sum()
        n=unit(p[:,-1]-p[:,0])
        if style in ('lane','side'):limit=4.8
        elif style=='school':limit=6.8
        else:limit=0.
        end=length-(1.9 if fade else 0.)
        for i,sign in [(0,-1),(-1,1)]:
            if style!='junction':
                side=p[:,i]-n*sign*(.22 if style in ('lane','side') else .37)
                line=path_only(side,limit,end)
                if len(line)>1:paint(paintwork,top,line,.122,'old_paint')
            if width>0:
                t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,i],axis=0),axis=1))]
                r=smooth(t/t[-1])
                if width>4.:
                    out=unit(xyz(left(unit(np.gradient(center[:,:2],axis=0))),0.))*sign
                    out[0]=unit(xyz(br(-222.,-1.)-br(-222.,0.),0.))*sign
                    # A regular miter on the inside of this short bend avoids
                    # cutting into the houses around the skewed T-junction.
                    out=unit(.67*out+.33*n*sign)
                    out[0]=n[0]*sign
                    board=(width*(1.-r)+r*1.32)
                    h=.116*(1.-smooth((t-t[-1]+6.45)/6.45))+.003*r
                    walk(stone,p[:,i],out,board,h,sign)
                elif style=='street':
                    wid=.17+(width-.17)*np.sin(np.pi*t/t[-1])
                    walk(stone,p[:,i],n*sign,wid,.085*np.sin(np.pi*t/t[-1])+.012,sign,False)
        if style=='yellow':
            paint(paintwork,top,path_only(center,0.,end*.59),.154,'yellow')
        if style in ('dashes','yellow','school','street','side','fork'):
            start=end*.59+1.61 if style=='yellow' else limit+1.5
            for d in np.arange(start,end-1.,7.65):
                line=path_only(center,d,min(d+3.57,end))
                if len(line)>1:paint(paintwork,top,line,.123,'old_paint')
        if style=='junction':
            for d in [3.7,23.6]:
                line=path_only(center,d,d+1.3)
                if len(line)>1:zebra(paintwork,top,line[0],line[-1]-line[0],6.77,2.91)
            for d in [8.02,18.73,28.]:
                line=path_only(center,d,d+1.79)
                if len(line)>1:paint(paintwork,top,line,.128,'old_paint')
        if style in ('side','school'):
            # Give-way marks stop at the edge of the pedestrian crossing.
            v=unit(center[1]-center[0])
            if length>10.7:
                zebra(paintwork,top,center[0]+v*2.12,v,5.46,2.19,7)
                stop=center[0]+v*4.45
                paint(paintwork,top,[stop+n[0]*.27,stop+n[0]*2.47],.293,'paint')
    # Sky Hall avenue. Ramped pavement at each minor road and clean drain
    # returns, with a real central gap where spectators arrive on foot.
    for sign in [1,-1]:
        spans=[(-97.,-79.1),(-69.9,38.99),(52.67,107.)] if sign>0 else [(-97.,-79.1),(-69.9,-42.63),(-35.27,24.72),(32.9,91.04),(99.65,107.)]
        for a,b in spans:
            v=np.linspace(a,b,int((b-a)/1.48)+2)
            edge=axis(v,sign*3.74)
            u=np.minimum(v-a,b-v)
            w=(1.96 if sign>0 else 1.68)+.43*smooth(u/2.7)
            h=.015+.111*smooth((u-.78)/1.32)
            walk(stone,edge,np.broadcast_to(D*sign,edge.shape),w,h,-sign)
            paint(paintwork,top,axis(v,sign*3.39),.135,'paint')
            if b-a>8.:
                pos=axis(np.arange(a+4.,b-1.3,9.85),sign*3.609)
                extra.box('iron',pos+.011*Z,D*.216,L*.595,Z*.023)
                for tick in np.linspace(-.23,.23,6):
                    extra.box('alloy',pos+tick*L+.027*Z,D*.19,L*.021,Z*.011)
    for a,b in [(-97.,-87.),(-62.,-45.),(-32.,21.),(34.,87.),(101.,107.)]:
        v=np.arange(a,b-1.,7.78)
        for t in v:paint(paintwork,top,axis(np.array([t,min(t+3.92,b)])),.136,'old_paint')
    for t in [-82.4,-66.1,23.19,101.47]:
        zebra(paintwork,top,axis(t),N,6.62,3.27)
        q=axis(t+(-3.48 if t< -73. else 3.48))
        d=-1 if t< -73. else 1
        paint(paintwork,top,[q+.05*d*D,q+3.33*d*D],.304)
    # White tubular pedestrian panels, with open crossings and driveways.
    for j,(a,b) in enumerate([(-61.,-46.),(-34.8,-10.),(-6.,17.9),(34.78,37.19),(57.,65.),(69.,89.)]):
        q=axis(np.linspace(a,b,1+int(np.ceil((b-a)/2.7))),4.09)+.122*Z
        extra.beam('porcelain',q,q+1.059*Z,.072)
        for h in (.365,.698,1.011):
            extra.beam('porcelain',q[:-1]+h*Z,q[1:]+h*Z,.057)
        stone.col.beam('alloy',q[:-1]+.552*Z,q[1:]+.552*Z,.075,.96)
    for i,(t,side) in enumerate([(-87.,1.),(-57.,-1.),(-25.,1.),(10.,-1.),(58.,1.),(72.,-1.),(90.,1.)]):
        p=axis(t,4.69*side)+.125*Z
        props.append(shape('boulevard_post_'+str(i),linked('pole_light_single'),p,orient(-E*side),[.735,.735,.76],group='ss14_streets'))
    for t,side in [(-56.,1.),(-12.,-1.),(36.,1.),(76.,1.)]:
        disk_plate(extra,axis(t,4.71*side)+.113*Z,N*side,'no_parking',2.55)
    # Keep the closed top street protected behind the spectator section.
    from furnish import cone
    for y,x in [(-152.,-120.),(-58.,-125.1)]:
        for i in [-2,-1,0,1,2]:
            p=np.array([x+1.28*i,y,17.])
            p[2]=top(p)
            cone(props,p,np.array([0.,1.]),sc=1.01)


    frontage(ms,props,work,extra,stone)

def landscape(X,Y,D0,layers,source,noise):
    # Suppress baked roofs and volunteer weeds between the new curb returns.
    def colour(cond,rgb,kind,falloff=1.):
        k=cond&(D0>=1.5)
        layers[k]=kind
        source[k]=np.array(rgb)+noise[k,None]*falloff
    x=(X+264.62)*E[0]+(Y+408.50)*E[1]
    y=(X+264.62)*N[0]+(Y+408.50)*N[1]
    width=abs(x-street_x(y))
    lot=(x<-82.)&(x>-160.)&(y>-112.)&(y<114.)
    hue=(x>-81.)&(x<55.)&(y>-119.)&(y<-54.+.258*(x+11.))
    colour(lot|hue,(89,96,98),7,.81)
    colour(lot&(width>6.4)&(width<8.8),(55,92,81),9)
    for a,b in [(-65.,-46.),(-33.,22.),(36.,87.)]:
        colour(lot&(x<-134.)&(y>a)&(y<b),(61,87,79),9)
    colour((width<7.12)&(y>-111)&(y<114),(117,122,122),7)
    colour((x>street_x(y)+6.24)&(x<-77.7)&(y>-66)&(y<49.0),(49,92,75),9)
    colour((x>-79.)&(x<24.)&(y>=49.2)&(y<91.),(145,152,160),7,.47)
    colour((x>24.)&(x<102.)&(y>23.)&(y<89.),(123,127,128),7,.53)
    colour((x<-12.)&(x>-79.)&(y<-39.)&(y>-52.+.26*(x+11.)),(50,90,79),9,.88)
    colour((X<-107.)&(X>-143.)&(Y>-143)&(Y<.0)&(D0>2.18),(57,101,87),9)
    colour((X<-112.)&(X>-142.)&(Y>27.)&(Y<183.)&(D0>1.92),(53,95,82),9)
    colour((X<-102.)&(X>-143.)&(Y<-194.)&(Y>-280.)&(D0>2.11),(52,95,81),9)
    colour((X<-22.)&(X>-77.)&(Y<-552.)&(Y>-660.)&(D0>2.16)&(D0<12.),(51,98,82),9)

def frontage(ms,props,work,detail,stone):
    from landscape import Garden,NAMES,SMALL,BUSH,linked
    import neighborhood as hood
    from earthwork import sample
    import shapely as sh
    # Fill the empty parcels on the *opposite* side of the street, keeping
    # every existing building. Their architecture is indicative.
    city=Mesh('hall_residential','None','ss14_neighborhood')
    city.lod=Mesh('hall_residential_far')
    city.threshold=156
    raw,paths=hood.existing()
    bases=[]
    for j,(x,y,w,d,h) in enumerate([
        (-108.,-57.3,13.,16.,7.7),(-124.8,-56.,12.,14.,6.78),(-141.,-55.,12.,18.,7.2),
        (-106.45,-23.9,12.1,10.9,7.22),(-107.3,-6.8,14.8,11.,9.78),(-106.41,10.3,13.2,12.5,6.76),
        (-125.,-21.,11.,16.,6.8),(-126.,-.5,12.,15.,7.21),(-124.6,15.,12.3,8.3,4.25),
        (-146.,-15.,16.,17.,7.75),(-144.,7.4,15.,14.,10.9),(-105.9,47.,12.1,13.7,7.75),
        (-107.4,70.,14.37,16.,10.6),(-128.,54.,15.,26.,8.16),(-128.,79.,16.,12.,6.21),
        (-106.,-92.,11.,11.,6.92),(-124.6,-99.,13.,12.,7.16),
        (-79.,-94.,10.8,14.,6.5),(-56.,-88.,12.6,16.5,6.3),(-38.,-86.,14.,13.2,7.86),
        (-19.,-78.,13.,18.,6.94),(-2.,-76.,11.3,9.9,6.1)]):
        p=loc(x+w*np.array([-.5,.5,.5,-.5]),y+d*np.array([-.5,-.5,.5,.5]))
        q=sh.Polygon(p)
        if len(raw.query(q,predicate='dwithin',distance=.87)) or len(paths.query(q,predicate='dwithin',distance=.71)):continue
        z=sample(work.h,*p.T)
        if np.ptp(z)>1.8:continue
        hood.building(city,j+340,q,h,np.median(z)+.06,z.min()-.39)
        bases.append(q)
    if len(city):
        ms.append(city)
        work.properties=sh.STRtree(list(work.properties.geometries)+bases)
    print('Sky Hall streetscape',len(bases),'infill buildings',flush=True)
    # New park-side tree wells, separate from the forest generated by MapNG.
    g=Garden.__new__(Garden)
    g.work=work;g.rng=np.random.default_rng(41038);g.out=work.plantings
    from site_data import z as archive
    g.paths={s:next(k for k in archive.namelist() if k.endswith('_'+s+'.forest4.json')) for s in NAMES+SMALL+BUSH}
    for y in [-58.,-44.,-25.,-10.,4.,17.,46.,60.,75.,84.]:
        a=street_x(y)+7.25
        if -40<y<55:continue
        g.add(SMALL,loc(a,y),(.48,.71),1.8)
        g.add(BUSH,loc(a+g.rng.uniform(-.48,.53,10),y+g.rng.uniform(-3.11,3.12,10)),(.29,.49),2.45)
    for y in [-65.,-47.,-29.,-15.,4.,18.,42.,58.,81.]:
        c=axis(y,-6.88)
        if not len(raw.query(sh.Point(c[:2]),predicate='dwithin',distance=2.45)):
            g.add(SMALL,c[:2],(.46,.7),2.7)
            g.add(BUSH,loc(street_x(y)-6.91,y+np.linspace(-2.22,2.22,6)),(.36,.54),2.)
    # Lined plaza and short bays around the regroup. Continue the walking
    # routes around the tree pits and keep all five viewing rows clear.
    for a,b in [(-70.,-51.),(-37.,-14.)]:
        c=loc((a+b)*.5,50.46)
        root=xyz(c,sample(work.h,*c))
        for t in [a+.72,b-.72]:
            p=loc(t,50.33)
            z=sample(work.h,*p)
            v=xyz(p,z)
            detail.box('parapet',v+.208*Z,D*2.14,L*.57,Z*.44)
            detail.box('bronze_rail',v+.451*Z,D*2.22,L*.64,Z*.055)
    # Shelter and signed access point at the far side of the regroup.
    from furnish import place,CONTROL
    from skyhall import lot
    for x in [-68.63,-65.45]:
        a=lot(x,24.8)
        for part in ('frame','cover_dkblue'):
            place(props,'s_rally_gazebo_mod_'+part+'_3x3',a,E,group=CONTROL)
        place(props,'s_rally_fold_table_01',a-.75*L,E,group=CONTROL)
        place(props,'s_rally_fold_chair_01',a+.56*L,-N,group=CONTROL)
    for y in [-31.,-13.,6.,19.]:
        c=lot(-76.88,y)
        detail.beam('alloy',c,c+2.78*Z,.052)
        for side in [1.,-1.]:
            # Painted parking panels face the aisles.
            q=c+Z*2.41
            if side==1:detail.box('blue_sign',q,D*.061,L*.58,Z*.63)
            a=q+side*.036*D
            u=side*L
            for k,l in [((-.105,-.19),(-.105,.19)),((-.105,.19),(.102,.19)),((.102,.19),(.102,.01)),((-.105,.01),(.102,.01))]:
                detail.beam('white_sign',a+u*k[0]+Z*k[1],a+u*l[0]+Z*l[1],.046,.049)

