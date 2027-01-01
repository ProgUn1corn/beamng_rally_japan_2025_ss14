"""Build input for isolated BeamNG scripted driving tests. Never added to the level."""
from surfaces import *
import json,sys,shutil
from pathlib import Path
q=Path('../../../../../../temp/ss14_qa/current')
from course_length import wheel_path

def setup():
    (q/'lua/ge/extensions').mkdir(parents=True,exist_ok=True)
    (q/'lua/vehicle/extensions').mkdir(parents=True,exist_ok=True)
    shutil.copyfile('ss14drive.lua',q/'lua/ge/extensions/ss14qa.lua')
    shutil.copyfile('ss14sensor.lua',q/'lua/vehicle/extensions/ss14sensor.lua')
runs=[]
def drive(tag,p,speed,throttle=4,brake=4.0,alat=3.7,spacing=1.5,extra=5,rate=100,planar=False):
    s=dist(p)
    s1=np.linspace(0,s[-1],1+int(s[-1]/spacing))
    p=np.column_stack([np.interp(s1,s,a) for a in p.T])
    d=unit(np.gradient(p,axis=0))
    if planar:d=unit(np.gradient(p[:,:2],axis=0))
    curv=np.linalg.norm(np.gradient(d,s1,axis=0),axis=1)
    if callable(alat):alat=alat(s1)
    cap=3.6*np.sqrt(alat/(curv+.00001))
    u=np.minimum(cap,np.interp(s1,*np.asarray(speed).T) if type(speed) in [list,tuple] else speed)/3.6
    u[0]=0.;u[-1]=0.
    for i in range(1,len(u)):
        u[i]=min(u[i],np.sqrt(u[i-1]**2+2*throttle*(s1[i]-s1[i-1])))
    for i in range(len(u)-2,-1,-1):
        u[i]=min(u[i],np.sqrt(u[i+1]**2+2*brake*(s1[i+1]-s1[i])))
    t=np.r_[0.,np.cumsum(2*np.diff(s1)/(u[:-1]+u[1:]))]
    path=[dict(x=x,y=y,z=z,t=time) for (x,y,z),time in zip(p.round(5),t.round(6))]
    if planar:d=unit(np.gradient(p,axis=0))
    path[0]['dir']=d[0].round(6).tolist()
    path[0]['up']=unit(np.cross(d[0],np.r_[left(d[0,:2]),0])).round(6).tolist()
    runs.append(dict(name=tag,path=path,startDelay=.65,externalForce=False,duration=round(t[-1]+extra,2),rate=rate))
    print(tag,len(t),'points',round(t[-1],2),'s', np.round(u.max()*3.6,1),'km/h')
def bank():
    pts=np.vstack((turn.P(turn.samples(.22,turn.L-24.,turn.L)[:-1]),ramp.P(ramp.samples(.21,0.,80.))))
    drive('toe_moderate',pts,49,4.2,4.6,5.0,.86,3,200)
    drive('toe_fast',pts,71,5.55,4.7,8.,.86,3,200)
def approach():
    t=turn.samples(.22,turn.L-25.,turn.L)[:-1]
    s=ramp.samples(.21,0.,81.)
    drive('toe_check',np.vstack((turn.P(t),ramp.P(s))),49,4.2,4.6,5.0,.86,3,200)
    # Steering line through the two bends, cut across the 5.25 m pavement.
    pos=Line('test_line',[tuple(turn(turn.L-25)),tuple(turn(turn.L-14)),(-81.42,248.),(-79.68,259.),(-78.63,271.7),(-79.09,279.4),(-80.46,286.2),(-81.43,294),(-82.,305.),(-82.42,319.),(-83.3,330.)])
    p=pos(pos.samples(.24))
    a=ramp.near(p)
    u=(a<100)&(p[:,1]>=250.8)
    d=np.einsum('ij,ij->i',p-ramp(a),ramp.N(a))
    v=np.where(u,ramp.z(a,d),base_z(p))
    pts=np.c_[p,v]
    print('path max abs offset',abs(d[u]).max())
    drive('toe_attack',pts,64,5.1,4.8,9.7,.92,4,200)
    drive('toe_sprint',pts,75,6.8,6.0,12.3,.92,4,200)
def bank_line(y):
    return CubicSpline([217,245,256,267,274,281,291,300,310,319,330],
                       [-80.93,-80.92,-79.52,-78.53,-78.78,-79.75,-81.32,-82.06,-82.13,-82.17,-83.55])(y)
def bank_speed():
    # Accelerate away from the second drum. Only the turns limit the
    # scripted target speed. Do not brake in response to vertical curvature.
    y=np.linspace(217.,330.,571)
    p=np.c_[bank_line(y),y]
    s=ramp.near(p)
    d=np.sum((p-ramp(s))*ramp.N(s),axis=1)
    xyz0=np.c_[p,np.where(y>250.52,ramp.z(s,d),base_z(p))]
    for cap,acc in [(79.,6.9),(97.,8.1),(107.,9.9)]:
        drive('bank_'+str(int(cap)),xyz0,cap,acc,7.7,14.8,.84,4,200,planar=True)
def donut():
    for i,r in enumerate((5.76,6.45,7.2)):
        p=np.vstack([river.P(river.samples(.4,river.L-36,river.L)[:-1]),wheel_path(r),north.P(north.samples(.4,0,28)[1:])])
        drive('rotation_'+str(i),p,54,3.8,3.5,4.2,1.15,12,50)
def course():
    p,s,l=stages3()
    i=np.flatnonzero(l=='donut')
    p=np.vstack([p[:i[0]],wheel_path(),p[i[-1]+1:]])
    stop=bridge.P(bridge.samples(.4,finish+1.,96+366),2.15)
    p=np.vstack((p,stop))
    return p
def full():
    drive('stage',course(),76,3.1,3.25,3.62,1.18,42,30)
def trial():
    drive('trial',course(),96,4.35,4.7,5.3,1.08,34,45)
    runs[-1]['timed']=True
def fast_trial():
    # Higher approach speeds, limited in the spin zone as ScriptAI has
    # neither a handbrake entry nor the onboard driver's throttle strategy.
    p=course()
    i=np.flatnonzero((np.linalg.norm(p[:,:2]-br(-20.),axis=1)<22.)&(p[:,2]<14))
    st=dist(p);a,b=st[i[0]],st[i[-1]]
    drive('fast_trial',p,[(0.,148.),(a-40,117.),(a-4,42.),(a,30.),(b,30.),(b+52,124.),(st[-1],156.)],5.25,5.55,6.65,.995,31,55)
    runs[-1]['timed']=True
def regroup():
    from props_audit import load
    from skyhall import pregrid
    ms,w=load()
    p=pregrid(pregrid.samples(.19,7.,pregrid.L))
    pts=np.c_[p,w.surface(p)]
    drive('prestart',pts,42,2.9,3.25,3.2,.819,8,70)
def approach_bridge():
    # Run the deck and brake to the control at several speeds.
    a=bridge.samples(.24,28.,96+371.5)
    for vmax,accel in [(115.,5.45),(162.,7.5)]:
        drive('deck_'+str(int(vmax)),bridge.P(a,2.15),vmax,accel,6.35,9.,1.35,5,160)

def event_run(tag='event_run'):
    p=course()
    st=dist(p)
    j=st<92.
    p[j]=main.P(start+st[j],1.43*(1.-smooth((st[j]-26.)/66.)))
    # Keep the driver's front wheels out wide as the two tight lefts
    # begin. The actual steering model trails the requested line at the apex.
    idx=np.flatnonzero((st>837.)&(st<993.))
    q0=main.samples(.35,start)
    k=q0[idx]
    bias=-.76*np.exp(-((k-945.6)/11.5)**2)-.69*np.exp(-((k-1001.1)/11.5)**2)
    p[idx]=main.P(k,bias)
    i0=np.argmin(np.linalg.norm(p-turn.P(turn.L-26.),axis=1))
    i1=np.argmin(np.linalg.norm(p-summit.P(4.),axis=1))
    y=p[i0:i1,1].copy()
    w=smooth((y-229.)/16.)*smooth((326.-y)/14.)
    p[i0:i1,0]+=w*(bank_line(y)-p[i0:i1,0])
    a=p[i0:i1,:2]
    s=ramp.near(a)
    d=np.sum((a-ramp(s))*ramp.N(s),axis=1)
    p[i0:i1,2]=np.where(y>250.52,ramp.z(s,d),base_z(a))
    p=np.vstack((p,bridge.P(np.linspace(462.4,468.11,16),2.15)))
    i=np.flatnonzero((np.linalg.norm(p[:,:2]-br(-20.),axis=1)<22.)&(p[:,2]<14))
    st=dist(p);a,b=st[i[0]],st[i[-1]]
    def side(s):
        return np.where((s>st[i0]+11)&(s<st[i1]-9),14.6,7.55)
    drive(tag,p,[(0.,152.),(a-40,117.),(a-4,42.),(a,30.),(b,30.),(b+52,124.),(st[i0]-6,148.),(st[i0]+15,93.),(st[i1],93.),(st[i1]+56,158.),(st[-1],158.)],5.95,6.45,side,.92,28,75,planar=True)
    runs[-1]['timed']=True

def revision():
    event_run('revision')
    runs[-1]['qaTag']='revision_'

def final_run():
    event_run('final_run')

if __name__=='__main__':
    import argparse
    tests={f.__name__:f for f in (bank,approach,bank_speed,donut,full,trial,fast_trial,regroup,approach_bridge,event_run,final_run,revision)}
    parser=argparse.ArgumentParser()
    parser.add_argument('--car',choices=('vivace','r1','r2'),default='vivace')
    parser.add_argument('runs',nargs='*',help='Tests to prepare, e.g. bank_speed or final_run')
    opt=parser.parse_args()
    for k in opt.runs or ['bank']:
        if k not in tests:parser.error('Unknown test '+k)
        tests[k]()
    if opt.car!='vivace':
        model={'r1':'rally1_ICE.pc','r2':'rally2_tarmac_balanced.pc'}[opt.car]
        for run in runs:
            run['name']=opt.car+'_'+('stage' if run['name']=='final_run' else run['name'])
            run['qaTag']=opt.car+('_revision_' if run['name'].endswith('_revision') else '_')
            run['expectedConfig']=model
    setup()
    (q/'ss14_drive.json').write_text(json.dumps(runs,separators=(',',':')))

