"""Off-line BeamNG scene checks. Nothing in this file goes into the map ZIP."""
from pathlib import Path
from zipfile import ZipFile
from surfaces import *
from stations import camera
from ohashi import on
import json,shutil,sys
q=Path('../../../../../../temp/ss14_qa/current')
def data():
    beams=[];heads=[];zones=[]
    with ZipFile(q/'mods/toyota_city_4k.zip') as z:
        for n in z.namelist():
            if '/ss14_' not in n or not n.endswith('items.level.json'):continue
            for line in z.read(n).splitlines():
                o=json.loads(line)
                if o.get('nightLight')=='1':beams.append(o['name'])
                if o.get('nightEmissive')=='1':heads.append(o['name'])
                if o['class']=='SFXSpace':
                    if 'ohashi' in o['name']:
                        p=[roundabout.P(40.),roundabout.P(73.),turn.P(46.),turn.P(68.),roundabout.P(0.),north.P(15.),ramp.P(8.),bridge.P(25.),bridge.P(75.),bridge.P(120.)]
                        p += [np.r_[br(u,v),11.8] for u,v in [(-69.,-31.),(-64.,-39.),(-20.,-33.),(12.,-32.),(-4.,53.),(12.,61.),(-66.,-48.),(8.,71.)]]
                    else:p=[main.P(615.),main.P(620.),main.P(625.),main.P(590.),main.P(647.),np.array([-140.,-177.,17.3])]
                    zones.append(dict(name=o['name'],preset=o['soundAmbience'],samples=[(v+[0.,0.,1.36]).tolist() for v in p]))
    assert len(zones)==2 and len(beams)>80 and len(heads)>=55
    return dict(heads=heads,beams=beams,zones=zones)
def frames(small=False):
    result=[]
    def shot(tag,p,t,fov=59,ss=1,tod=.50):
        result.append([tag,*np.round(p,5),*np.round(t,5),fov,ss,tod])
    def see(tag,i,t=.5):
        v=camera(i,1);v[0]=tag;v.append(t);result.append(v)
    def pad(tag,u,v,z,a,b,h,f=62,t=.5):
        p=br(u,v);r=br(a,b)
        shot(tag,np.r_[p,base_z(p)+z],np.r_[r,base_z(r)+h],f,tod=t)
    see('nt_start',0)
    see('nt_school',1)
    see('nt_south',9)
    see('nt_court',12)
    see('nt_trees',18)
    pad('nt_enter',26.,-14.,1.56,23,4,1.38,64)
    pad('nt_donut',19.,2.7,1.46,-22,-.1,1.33,54)
    pad('nt_drum',-11.,6.4,1.7,-23.,0.,.92,58)
    pad('nt_exit',-16.,-4.74,1.51,16.1,-4.,1.14,58)
    pad('nt_drop',19.4,-3.8,1.44,36.,6.,1.,58)
    pad('nt_back',-64.,19.,1.52,-65.21,-7.,1.21,60)
    pad('nt_pin',-62.,4.,1.48,-73.,-2.3,1.16,61)
    pad('nt_grass',-61.44,-35.64,1.73,-71.,6.,1.84,53)
    from lawn_view import views
    result.extend(views())
    if not small:
        v=list(views())[-1]
        result.append(['day_wide',*v[1:-1],.055])
    shot('nt_arch',on(-44.,2.12,1.42),on(44.,2.14,4.75),50.)
    shot('nt_arch_front',on(-5.,2.12,1.46),on(37.,2.,6.55),57.)
    shot('nt_flying',on(63.,2.12,1.44),on(154.,2.12,5.14),49.)
    shot('nt_highlights',on(79.,2.12,1.44),on(151.,2.12,9.36),54.,2)
    shot('nt_profile',on(80.,-94.,9.),on(79.,0.,14.),52.)
    shot('nt_approach',on(-95.,2.,1.5),on(-47.,2.,1.54),54.)
    if not small:
        see('nt_301',4)
        see('nt_north',25)
        shot('nt_north_turn',north.P(319.,.25)+[0,0,1.52],north.P(336.,-1)+[0,0,1.85],57.)
        shot('day_north_apex',north.P(321.,.25)+[0,0,1.52],north.P(336.,-1)+[0,0,1.85],57.,tod=.055)
        pad('day_lawn_join',-67.,-26.,15.,-69.,-6.,0.,64,.055)
        pad('day_parking_tip',-68.,14.,5.1,-69.,24.,0.,62,.055)
        see('nt_hill',32)
        see('nt_crest',34)
        see('nt_stop',41)
        shot('nt_stop_far',on(340.,2.2,1.5),on(377.,1.,3.1),54.,2)
        shot('nt_control_lamp',on(362.,1.61,1.66),on(378.,-.6,3.29),57.,2)
        shot('nt_stand_east',on(351.,2.1,1.78),on(401.,-28.,19.34),56.,2)
        shot('day_stop_pole',on(370.,-2.7,1.70),on(374.7,-6.24,1.22),63.,1,.055)
        shot('day_stop_far',on(389.,2.5,1.72),on(394.4,6.24,1.22),64.,1,.055)
    shot('dusk_arch',on(-5.,2.12,1.46),on(37.,2.,6.55),57.,tod=.15)
    pad('dusk_grass',-61.44,-35.64,1.73,-71.,6.,1.84,53,.15)
    pad('dusk_turn',-62.,4.,1.48,-73.,-2.3,1.16,61,.15)
    see('dusk_tower',0,.15)
    return result
def compare():
    from field_views import shots
    block=frames(False)
    dark=[v for v in block if v[-1]==.5]
    light=[v for v in block if v[-1]!=.5]
    for i in range(42):
        for name,t,b in [('night_',.5,dark),('day_',.055,light)]:
            item=camera(i,2)
            item[0]=name+str(i).zfill(2)
            item.append(t)
            b.append(item)
    for v in shots():
        v[-1]=3
        light.append([*v,.055])
    return dark+light
def setup(views,physical=False):
    a=dict(night=data(),views=views,physical=physical,venue=True)
    if not (q/'venue_feet.json').exists():(q/'venue_feet.json').write_text('[]')
    (q/'qa_views.json').write_text(json.dumps(a))
    shutil.copyfile('ss14qa.lua',q/'lua/ge/extensions/ss14qa.lua')
    print('Local QA',len(a['night']['beams']),'lights,',len(a['night']['heads']),'heads,',len(views),'shots')
if __name__=='__main__':
    setup(compare() if '--compare' in sys.argv else frames('--small' in sys.argv),'--physical' in sys.argv)

