"""Kamo riverside bridge and streets. Heights follow the shared asphalt grids."""
import numpy as np
import kamo_road as k
import liaison as l
from fabric import Mesh,Z,unit,xyz
from alignment import dist
from surfaces import smooth
from ohashi import spacing,slab
from link_detail import rail,normal,arrow,signal,streetlight
from town_roads import paint,zebra,walk,path_only,interp
from paving import mapping

group='ss14_streets'

def spans(ms):
    # The same surface that carries the car caps the girder. No second
    # road surface, hidden ramps or parallel bridge pieces under the car.
    body=Mesh('kamo_abutments','None',group)
    trim=Mesh('kamo_parapets','None',group)
    ms.extend([body,trim])
    def cross(fn,s,q):
        x=fn(s,q)
        v=fn(s+.071,q)-fn(s-.071,q)
        n=unit(np.cross(Z,v))
        return x,n
    def grid(p,mat,reverse=False,col=True):
        for part in ((body,body.col) if col else (trim,)):
            part.grid(mat,p,mapping(p,3.8),reverse=reverse,smooth=False)
    for fn,lo,hi,c0,c1,sidepath in [(k.spine,-5.67,35.5,3.26,28.78,2.03),
                                     (l.section,314.,350.,323.9,342.34,2.29)]:
        s=spacing(lo,hi,1.35)
        right,nr=cross(fn,s,-1.)
        left,nl=cross(fn,s,1.)
        a=right-sidepath*nr
        b=left+sidepath*nl
        # Cast slab with a lowered web between the two cantilevers.
        def section(u,high):
            return a+u*(b-a)+high*Z
        run=[(0.,-.02),(0.,-.471),(.087,-.471),(.103,-.86),
             (.897,-.86),(.913,-.471),(1.,-.471),(1.,-.02)]
        for i,((u,h),(v,z)) in enumerate(zip(run,run[1:])):
            r=np.stack([section(u,h),section(v,z)],axis=1)
            grid(r,'concrete_dim' if i in (1,3,5) else 'concrete',True)
        for u in np.linspace(.134,.866,6):
            w=section(u,-.89)
            trim.sweep('parapet',w,normal(w),Z,slab(-.14,.14,-.149,.061),caps=True)
        # Skew bank seats, continued down below the graded embankments.
        # The joins are cross-sections of the deck, not perpendicular boxes.
        for j,direction in [(c0,-1),(c1,1)]:
            e=spacing(j,j+direction*7.85,1.6)
            m,r=cross(fn,e,-1.)
            n,t=cross(fn,e,1.)
            u=m-r*(sidepath-.133)
            v=n+t*(sidepath-.133)
            for obj in (body,body.col):
                wall=np.stack([u[0],v[0]])
                obj.grid('concrete',np.stack([wall-5.6*Z,wall-.442*Z],1),reverse=direction>0)
                obj.beam('concrete',wall[0]-.823*Z,wall[1]-.823*Z,.925,.891)
                obj.beam('concrete_dim',wall[0]-2.96*Z,wall[1]-2.96*Z,.702,4.26)
                for a0,side in [(u,-1),(v,1)]:
                    obj.grid('concrete',np.stack([a0-5.71*Z,a0-.39*Z],1),reverse=direction*side>0)
            for u0 in [.096,.901]:
                p=wall[0]+u0*(wall[1]-wall[0])
                trim.beam('concrete',p-3.77*Z,p-.47*Z,.65,.77)
            # Expansion strip below the paint, cut to the exact camber.
            v=fn(j,np.linspace(-.999,.999,15))
            t=unit(fn(j+.035)-fn(j-.035))
            trim.grid('iron',np.stack([v+.0045*Z+.032*t,v+.0045*Z-.032*t],1))
        for side in (-1.,1.):
            low,high=(-7.71,33.77) if fn is k.spine else (325.78,352.36)
            t=spacing(low,high,2.018)
            p,n=cross(fn,t,side)
            out=side*n
            base=p+out*(sidepath-.187)+.133*Z
            # Outside white tubular parapets on pale square concrete copings.
            for obj in (body,body.col):
                obj.sweep('concrete',base,n,Z,slab(-.194,.194,-.587,.12),caps=True)
            rail(trim,body,base+Z*.118)
            for j in (0,-1):
                pt=base[j]
                body.box('concrete',pt+.51*Z,n[j]*.408,np.cross(Z,n[j])*.472,1.01*Z)
                trim.box('iron',pt+1.022*Z,n[j]*.434,np.cross(Z,n[j])*.498,.037*Z)
                trim.box('alloy',pt+.662*Z-out[j]*.208,n[j]*.014,np.cross(Z,n[j])*.301,.154*Z)
    return body,trim

def paths(stone,steel,props):
    # Do not box across any of the six slip roads. Lower the pedestrian
    # kerbs in line with the crossings, taper only at the terrain joins.
    y=k.rows()
    for side in (-1.,1.):
        ts=[t for t in k.branches() if t.sign==-side]
        ends=sorted([k.first,k.last,*[s for t in ts for s in (t.y-t.opening,t.y+t.opening)]])
        for lo,hi in zip(ends[::2],ends[1::2]):
            s=y[(y>lo-.0001)&(y<hi+.0001)]
            p=k.spine(s,side);out=side*normal(p)
            f=smooth((s-k.first)/12.)*smooth((k.last-s)/12.)
            h=.137*f+.002
            for t in ts[:2]:
                h=np.minimum(h,.022+.117*smooth((np.abs(abs(s-t.y)-t.opening-2.66)-1.51)/1.56))
            w=(1.66+.37*smooth((s+32.)/17.))*(.26+.74*f)
            walk(stone,p,out,w,h,side)
            # Drain openings are flush at the outer edge of the gutter.
            ix=np.flatnonzero((h>.125)&((s<-11.)|(s>40.)))[3::13]
            if len(ix):
                nr=out[ix];t=np.cross(Z,nr)
                c=p[ix]-.154*nr+.009*Z
                steel.box('iron',c,nr*.248,t*.484,Z*.014)
                for u in np.linspace(-.19,.19,6):
                    steel.box('alloy',c+t*u+.009*Z,nr*.219,t*.025,Z*.009)
        for lo,hi in [(-151.,-84.),(-65.,-9.),(64.,110.),(122.,205.),(250.,285.)]:
            t=spacing(lo,hi,2.72)
            p=k.spine(t,side)
            rail(steel,stone,p+side*normal(p)*.494+.14*Z)
    for t in k.branches():
        if t.name.endswith('lane'):continue
        s=t.rows()
        for side in (-1.,1.):
            p=t(s,side)
            out=side*normal(p)
            w=(1.63 if side>0 else 2.01) if t.name=='park' else (1.77 if t.name!='stop' else .82)
            fade=smooth((t.L-s)/9.) if t.end is None else np.ones_like(s)
            # Shrink the return before the bend becomes tighter than the path.
            width=(.23+(w-.23)*smooth(s/4.6))*(.31+.69*fade)
            h=.139*fade+.002
            if t.name!='stop':
                h=np.minimum(h,.022+.119*smooth((abs(s-6.65)-1.47)/1.58))
            walk(stone,p,out,width,h,side)
        if t.name in ('park','canal'):
            s=spacing(12.,t.L-1.,2.66)
            side=-t.sign
            p=t(s,side)
            rail(steel,stone,p+side*normal(p)*.564+.139*Z)
        if t.name in ('school','canal'):
            for j,u in enumerate(np.arange(19.,t.L-6.,39.)):
                side=(-1.)**j
                p=t(u,side)
                n=unit(np.cross(Z,t(u+.03,side)-p))*side
                streetlight(props,p+n*.87+Z*.139,-n)
    s=spacing(422.,l.park.L-1.,2.68)
    p=l.park(s,-1.)
    rail(steel,stone,p-normal(p)*.551+.128*Z)
    for j,u in enumerate([-131.,-95.,-56.,-19.,17.2,66.8,99.,132.,165.,198.,246.,281.]):
        side=(-1.)**j
        p=k.spine(u,side)
        n=unit(np.cross(Z,k.spine(u+.03,side)-p))*side
        streetlight(props,p+n*1.082+Z*.138,-n,.795)

def mid(s):
    return np.interp(s,[-70.,-32.,-4.,32.,60.,87.,124.,151.,182.,214.,241.,274.,303.],
                          [0.,0.,-1.39,-1.49,1.49,1.46,0.,0.,-1.44,-1.47,1.47,1.36,0.])
def centre(s,d=0.):
    return k.spine(s,(mid(s)+d)/k.width(s))

def divider(body,steel,lines,top,work):
    import landscape
    # Low wire screen on the bridge. The dividing strip changes from
    # hedge to metal before the right-turn pocket starts.
    for a,b in [(-158.,-81.25),(-67.3,32.2)]:
        s=spacing(a,b,1.446)
        p=centre(s);n=normal(p)
        width=(.232+.492*smooth((-s-2.)/23.))*(.462+.538*smooth(np.minimum(s-a,b-s)/1.61))
        section=np.empty((len(s),4,2))
        section[:,:,0]=width[:,None]*[-1,1,1,-1]
        section[:,:,1]=[-.063,-.063,.153,.153]
        for obj in (body,body.col):
            obj.sweep('concrete',p,n,Z,section,caps=True)
        for sign in (-1,1):
            paint(lines,top,centre(s,sign*(width+.179)),.127,'yellow' if sign==1 and b<0 else 'paint')
        # The planted part is low enough to see across from a car.
        hedges=p[(s<-24.)&(s>a+2.)&(s<b-2.)]
        if len(hedges)>2:
            steel.sweep('rivergrass',hedges,normal(hedges),Z,slab(-.553,.553,.109,.164),caps=True)
            if not hasattr(work,'kamo_garden'):
                old=work.plantings
                garden=landscape.Garden(work)
                garden.rng=np.random.default_rng(8646)
                garden.out=work.plantings=old
                work.kamo_garden=garden
            pts=interp(hedges,np.linspace(0.,1.,len(hedges)*3-1))
            work.kamo_garden.add(landscape.BUSH,pts[:,:2],(.346,.439),0.)
    s=spacing(-1.13,30.93,2.19)
    p=centre(s);n=normal(p)
    steel.beam('alloy',p+.149*Z,p+1.014*Z,.061)
    for z,w in ((.282,.036),(.515,.013),(.72,.013),(.973,.055)):
        steel.beam('alloy',p[:-1]+z*Z,p[1:]+z*Z,w)
    v=centre(spacing(s[0],s[-1],.218))
    steel.beam('iron',v+.282*Z,v+.987*Z,.013)
    body.col.sweep('concrete',p,n,Z,slab(-.043,.043,.15,1.01),caps=True)
    for j in [0,-1]:
        steel.box('reflector',p[j]+.817*Z,n[j]*.182,np.cross(Z,n[j])*.137,Z*.12)
    for a,b in [(60.4,212.97),(243.1,302.2)]:
        t=spacing(a,b,1.85)
        paint(lines,top,centre(t),.148,'yellow')
        # Tapered hatched separation where the turn lanes narrow.
        for start,stop,sign in [(60.5,109.,-1.),(164.,212.74,-1.),(243.2,285.,-1.)]:
            if not a<start<b:continue
            s=spacing(start,stop,1.36)
            h=np.minimum(s-start,stop-s)
            w=np.minimum(.14+.125*h,1.06)
            paint(lines,top,k.spine(s,sign*(1.-(.39+w)/k.width(s))),.129)
            for u in np.arange(start+2.46,stop-1.4,1.84):
                v=np.array([u,u+.77])
                a0=np.interp(v,s,w)
                paint(lines,top,k.spine(v,sign*(1.-(.39+a0*np.array([.05,.954]))/k.width(v))),.19)

def street_paint(m,steel,top):
    def dashed(v,step=6.89,w=.125):
        for u in np.arange(0.,dist(v)[-1]-.7,step):
            p=path_only(v,u,u+step*.517)
            if len(p)>1:paint(m,top,p,w)
    for a,b in [(-169.7,-79.14),(-69.32,33.16),(60.3,213.2),(243.,305.)]:
        s=spacing(a,b,1.78)
        for side in [-1.,1.]:
            paint(m,top,k.spine(s,side*(1.-.392/k.width(s))),.144)
    for a,b,side in [(-13.5,32.61,1.),(60.66,102.22,-1.),(176.,212.82,1.),(243.,278.6,-1.)]:
        s=spacing(a,b,1.44)
        dashed(centre(s,side*(3.52 if a<0. else 3.62)),5.72,.135)
        for d in [8.55,24.3]:
            u=b-d if side>0. else a+d
            t=unit(k.spine(u+.03)-k.spine(u))*side
            arrow(m,top,centre(u,side*(5.12 if a<0. else 5.005)),t,.888)
            if d>12.:continue
            p=centre(u,side*1.946)
            n=unit(np.cross(t,Z))
            paint(m,top,[p-1.667*t,p+.416*t,p+.784*t+.255*n,p+.784*t+.965*n],.158)
            for k0 in [-1,1]:
                paint(m,top,[p+(.784+k0*.387)*t+.522*n,p+.784*t+1.085*n],.17)
    for y,half in [(k.northing,8.46),(k.finish_arm,10.28)]:
        for direction in (-1.,1.):
            u=y-direction*(half+2.53)
            # Place the crossing along the skew line, like the kerb ramps.
            for d in np.linspace(-.908,.908,13):
                p=k.spine(u,d)
                t=unit(k.spine(u+.035,d)-p)
                paint(m,top,[p-1.44*t,p+1.44*t],.487,'paint',.01)
            u-=direction*2.81
            paint(m,top,k.spine(u,np.linspace((mid(u)+direction*.36)/k.width(u),direction*.936,7)),.343)
            v=y+direction*(half+5.619)
            p=k.spine(v,direction)
            t=unit(k.spine(v+.06,direction)-p)*direction
            n=unit(np.cross(Z,t))
            signal(steel,p+.955*n+.138*Z,t,-n*4.49,y==k.northing)
        # Two stand-off stop lines on opposing minor streets. The one
        # towards Toyota Bridge is already part of the STOP run-out.
    for arm in k.branches():
        if arm.name=='stop':
            # The light marks the westbound lane opposite the old runout.
            p=arm(5.25,-1.)
            t=unit(arm(5.35)-arm(5.25))
            n=unit(np.cross(Z,t))
            signal(steel,p-.532*n+.132*Z,t,n*3.95,True)
            continue
        if arm.name.endswith('lane'):
            paint(m,top,arm(5.4,np.array([-.83,-.008])),.281)
            continue
        u=6.65
        t=unit(arm(u+.01)-arm(u))
        width=np.linalg.norm(arm(u,1.)-arm(u,-1.))
        zebra(m,top,arm(u),t[:2],width-.76,2.91,13 if arm.name=='school' else 7)
        paint(m,top,arm(9.46,np.linspace(-.912,-.035,6)),.326)
        v=spacing(9.94,arm.L-(.074 if arm.name=='park' else 2.6),1.48)
        for side in (-1.,1.):
            p=arm(v,side)
            paint(m,top,p-side*normal(p)*.341,.131)
        if arm.name=='school':
            paint(m,top,arm(v),.145,'yellow')
            for side in [-1.,1.]:
                dashed(arm(v,side*.496),8.81)
        else:
            dashed(arm(v),7.71)
        p=arm(12.55,-1.)
        t=unit(arm(12.61)-arm(12.55))
        n=unit(np.cross(Z,t))
        signal(steel,p-.844*n+.139*Z,t,n*3.077,arm.name=='school')
        arrow(m,top,arm(18.,-.433),-t,.81)
    # Width markers and an oblique stripe across each stop-line gap.
    for c in [k.northing,k.finish_arm]:
        p=k.spine(c)
        t=unit(k.spine(c+1)-p);n=np.cross(Z,t)
        for sign in [-1.,1.]:
            for side in [-1.,1.]:
                a=sign*n+side*t
                paint(m,top,[p+.42*a,p+1.45*a],.121,'old_paint')

def make(ms,props,work):
    body,trim=spans(ms)
    stone=Mesh('kamo_footways','None',group)
    line=Mesh('kamo_street_lines','None',group)
    ms.extend([stone,line])
    paths(stone,trim,props)
    divider(stone,trim,line,work.surface,work)
    street_paint(line,trim,work.surface)

