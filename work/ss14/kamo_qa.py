"""Bridge profile and handover checks in the isolated test profile."""
import kamo_road as k
import numpy as np
import json
from ohashi import spacing
from kamo_detail import mid
from drive import q

def views(look):
    look('kamo_all',[1180.,-241.,399.],[655.,54.,10.],51.)
    look('kamo_oblique',[849.,48.,46.],[755.,12.,12.7],44.)
    look('kamo_side',[704.,-9.,15.71],[753.,16.,11.96],36.)
    look('kamo_up',[756.89,-45.,14.72],[752.,20.,15.1],53.)
    look('kamo_down',[747.95,50.0,15.26],[755.,-7.,14.38],54.)
    look('kamo_far',[751.,82.,49.],[804.,-187.,11.8],50.)
    look('kamo_light',[752.01,20.,15.56],[740.52,56.,14.58],55.)
    look('kamo_school',[651.,218.,12.46],[705.,231.,11.46],57.)
    look('kamo_south',[719.61,123.,13.99],[733.,83.,14.23],47.)
    look('kamo_inter',[700.,60.,51.],[738.,46.,11.7],52.)
    look('kamo_east',[648.,14.66,15.35],[722.,-30.,12.93],46.)
    look('kamo_exit',[689.,19.,15.13],[754.,48.,14.51],52.)
    look('kamo_301',[331.,-210.,41.6],[345.,-240.,11.83],52.)
    look('kamo_junction',[301.,-224.,15.65],[370.,-256.,13.14],50.)
    look('kamo_lots',[373.,-191.,29.6],[426.,-235.,12.9],52.)
    look('kamo_distant',[735.,-10.,72.],[1043.,27.,20.],53.)
    look('kamo_fields',[550.,-57.,15.39],[622.,-168.,12.29],45.)
    look('kamo_bank',[646.,-7.,19.12],[530.,-82.,11.7],42.)
    look('kamo_1',[658.,164.,14.44],[697.,97.,13.12],57.)
    look('kamo_2',[328.,-146.,16.67],[432.,-209.,13.84],54.)
    look('kamo_night',[753.84,-6.,15.49],[741.,48.,14.21],53.,3,.5)
    look('kamo_canal_east',[864.,-35.,65.],[743.,26.,13.],51.,3,.946)
    look('kamo_true',[835.,30.,34.],[752.,15.5,13.2],45.,3,.945)
    look('kamo_town',[1122.,18.,240.],[657.,31.,11.],46.,3,.94)
    look('kamo_go',[737.42,39.95,15.24],[724.,31.,14.6],53.)
    look('kamo_apron',[626.68,5.,15.75],[667.,-20.,12.6],55.)
    look('kamo_west',[713.,94.,46.],[643.,81.,12.8],47.)
    look('kamo_rural',[745.,-117.,12.49],[752.,-49.,14.56],55.)
    look('kamo_sedge',[781.,68.,23.],[688.,9.6,12.7],36.)
    look('kamo_301close',[365.,-252.,12.78],[421.,-230.,13.36],52.)
    look('kamo_service_2',[378.,-173.,42.],[279.,-137.,11.],52.)
    look('kamo_avenue',[610.,-28.,15.32],[553.,-61.,14.1],54.)

def samples():
    from link_qa import test_mesh
    import liaison as l
    top=test_mesh()
    s=spacing(-171.83,306.92,.203)[:,None]
    parts=[]
    for side in [-1.,1.]:
        q0=(mid(s)+side*1.07)/k.width(s)
        p=k.spine(s,q0+(side*.92-q0)*np.linspace(0.,1.,7))
        parts.append(('bridge_'+str(int(side)),p))
    for turn in k.branches():
        s=spacing(.024,turn.L-.034,.18)[:,None]
        parts.append((turn.name,turn(s,np.linspace(-.91,.91,7))))
    x=spacing(303.,366.,.21)[:,None]
    for side in [-1.,1.]:
        parts.append(('route_301_'+str(int(side)),l.section(x,side*np.linspace(.129,.933,7))))
    # Retest the exact world position in the first build, and its immediate
    # neighbours on both sides of the shared edge at the stadium entrance.
    cx,cy=736.78332,41.87205
    d=np.array([-.14,-.045,-.003,0.,.003,.045,.14])
    y,x=np.meshgrid(d,d)
    parts.append(('park_seam',np.stack([cx+x,cy+y,np.full_like(x,13.81)],axis=-1)))
    for name,p in parts:
        z=top(p,guess=-50.,fallback=False)
        if z.min()<0:raise ValueError((name,p[z<0][:3]))
        p[...,2]=z
        yield name,p

def probes():
    file=q/'qa_views.json'
    config=json.loads(file.read_text())
    config['link']=True
    grid=q/'link_grid.json'
    data=[]
    seg={}
    for label,p in samples():
        seg[label]=[len(data),len(data)+7*len(p)]
        data.extend(p.reshape(-1,3).round(5).tolist())
    print('Kamo and access road grid',len(data),'rays')
    grid.write_text(json.dumps(data,separators=(',',':')))
    file.write_text(json.dumps(config))
    (q/'kamo_ranges.json').write_text(json.dumps(seg))

def report():
    samples=np.array(json.loads((q/'link_grid.json').read_text()))
    dz=np.array(json.loads((q/'link_actual.json').read_text()))
    assert len(samples)==len(dz)
    for name,(lo,hi) in json.loads((q/'kamo_ranges.json').read_text()).items():
        p=samples[lo:hi];d=dz[lo:hi]
        print(name,len(d),np.round([d.min()*1000,d.max()*1000],3),'mm, >8mm',int((abs(d)>.008).sum()))
        if max(abs(d))>.008:print(p[abs(d).argmax()],d[abs(d).argmax()])
def crossings():
    from drive import drive,runs,setup
    from link_qa import test_mesh
    import liaison as l
    top=test_mesh()
    def test(name,p,speed):
        p=p[:,:2]
        z=top(p,guess=-50.,fallback=False)
        if (z<0.).any():raise ValueError(p[z<0][:4])
        drive(name,np.c_[p,z],speed,2.38,3.26,2.48,.76,4.,60,planar=True)
    test('kamo_north',k.spine(spacing(-144.,281.,.24),.614),49.)
    a=k.branches()[0]
    # Isolated probe car, up the bridge and left into the service apron.
    # No steering inputs from the user's recording are used.
    approach=k.spine(spacing(-101.,31.,4.),.607)[:,:2]
    west=a(spacing(6.1,a.L,4.25),.486)[:,:2]
    onward=l.park(spacing(l.park.L-5.,380.66,4.65),-.485)[:,:2]
    entry=l.link(spacing(183.15,78.,4.49))
    controls=np.vstack([approach,[(745.98,33.57),(744.17,37.88),(741.86,39.95),(738.97,40.375)],west,onward,entry])
    line=l.Line('kamo_arrival',controls)
    test('kamo_arrival',line(line.samples(.29)),[(0.,41.),(109.,35.),(131.,17.),(150.,19.),(198.,37.),(245.,35.),(261.,19.),(278.,17.),(308.,24.)])
    setup()
    (q/'ss14_drive.json').write_text(json.dumps(runs,separators=(',',':')))

if __name__=='__main__':
    import sys
    if '--drive' in sys.argv:crossings()
    else:report()

