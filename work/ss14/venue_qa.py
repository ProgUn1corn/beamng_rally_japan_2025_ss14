"""Fixed-camera and native navigation checks in the isolated profile."""
from night_qa import *
from return_survey import view,wide,zoom

def inspection():
    a=[view(wide),view(zoom)]
    a[0][8]=3
    evening=a[0].copy()
    evening[0]='venue_evening'
    evening[-1]=.5
    a.append(evening)
    def look(name,pos,target,fov=53.,ss=2,t=.055):
        a.append([name,*pos,*target,fov,ss,t])
    def west(name,eye,target,fov=53.,ss=2,t=.055):
        def point(uvh):
            p=br(*uvh[:2])
            return [*p,base_z(p)+uvh[-1]]
        look('venue_'+name,point(eye),point(target),fov,ss,t)
    west('tip',[-73.5,72.,3.8],[-73.,13.,.55],29.)
    west('in',[-75.,41.,1.59],[-70.42,1.,.6],53.)
    west('out',[-79.,1.,1.5],[-80.,48.,1.2],54.)
    west('over',[-76.,76.,41.],[-75.,22.,.1],50.)
    west('grass',[-76.,-44.,4.38],[-72.,2.,1.3],47.)
    west('gallery',[-62.3,-45.52,3.47],[-70.42,2.16,-1.2],43.,3)
    west('gallery_night',[-62.3,-45.52,3.47],[-70.42,2.16,-1.2],43.,3,.5)
    west('gallery_tall',[-61.,-48.08,8.45],[-61.,-30.5,.66],42.,3)
    west('front',[-67.9,-11.4,1.69],[-62.,-34.6,1.3],30.,3)
    west('front_night',[-67.9,-11.4,1.69],[-62.,-34.6,1.3],30.,3,.5)
    west('rows',[-69.,-26.46,4.7],[-58.,-36.,.7],34.,3)
    west('lawn_side',[-80.,-29.,2.47],[-57.,-32.12,1.31],31.,3)
    west('pier',[-69.23,-20.31,1.95],[-52.8,-5.41,1.4],35.,3)
    west('steps',[-64.,-19.25,2.85],[-85.,4.1,.65],53.,3)
    look('venue_half',[48.,-1740.,1410.],[40.,180.,1.],40.,3)
    look('venue_park',[-33.,-375.,488.],[-26.,185.,5.],64.,2)
    look('venue_kuzumi',[-65.,-155.,19.5],[-45.,-68.,12.36],48.5,3)
    look('venue_north',[26.,192.,181.],[26.,393.,11.5],59.)
    look('venue_south',[-60.,-236.,130.],[-45.,-58.,11.5],57.)
    look('venue_regroup',[-191.,-553.,94.],[-256.,-404.,9.],48.)
    look('venue_top',[0.,-10.,2460.],[0.,0.,0.],81.,3)
    look('venue_bridge',[102.,214.,21.],[362.,185.,19.],57.)
    look('venue_view',[-139.,-203.,18.],[-115.,-28.,20.],55.)
    west('gloaming',[-62.,-36.,1.86],[-72.,2.,2.1],51.,2,.5)
    return a

def audience_views():
    shots=[]
    def look(name,pos,target,fov=50.,ss=2,t=.055):
        shots.append(['fans_'+name,*pos,*target,fov,ss,t])
    look('lawn',[-68.,195.4,13.87],[-50.8,183.2,12.97],39.,3)
    look('seats',[-57.,184.5,13.28],[-55.,182.24,13.02],45.,3)
    look('donut',[-22.4,206.,13.4],[-23.,181.2,12.77],43.)
    look('riverside',[33.4,270.,13.4],[6.,261.,13.7],45.)
    look('north',[80.,402.,13.67],[61.86,431.4,13.11],36.,2)
    look('work',[-60.3,204.6,13.48],[-54.7,206.34,13.48],45.,3)
    look('plaza',[-311.,-399.,14.88],[-303.,-368.,10.41],38.,3)
    look('start_bank',[-172.,-452.,13.58],[-173.,-432.,10.1],36.,3)
    look('start_back',[-178.,-413.,14.1],[-171.,-430.,9.67],39.,3)
    look('warm_upper',[-243.,-382.,36.],[-285.,-385.,9.2],48.,2)
    look('north_lane',[-63.5,302.,13.82],[-51.9,274.,12.98],48.,3)
    look('north_seats',[-84.,247.,16.72],[-37.,269.,12.83],36.,3)
    look('south_sit',[-28.,-105.,14.62],[-49.9,-95.25,12.18],38.,3)
    look('river_face',[39.7,188.2,14.5],[-15.,155.1,12.9],30.,3)
    look('stand',[-58.,235.,13.45],[-54.7,262.4,13.6],39.)
    look('side',[-73.2,339.,17.37],[-69.3,377.,14.7],48.)
    look('south',[-50.,-163.,20.49],[-56.,-71.,11.11],36.,3)
    look('south_low',[-70.,-143.,12.62],[-64.,-123.,11.76],44.)
    look('south_top',[-59.,-127.,85.],[-52.,-80.,11.],61.)
    look('court',[-78.,77.,12.08],[-40.,102.,12.36],47.)
    look('sky',[-303.,-441.,15.2],[-266.,-377.,10.6],48.)
    look('warm',[-267.,-393.,11.],[-272.,-394.,10.56],53.)
    look('start',[-187.,-440.,11.],[-162.,-432.,10.4],40.)
    look('field',[-21.,289.,162.],[9.,389.,11.],66.)
    look('lawn_night',[-65.,202.8,13.67],[-48.,183.25,12.89],48.,2,.5)
    look('north_night',[78.,379.,13.26],[61.,406.,13.03],49.,2,.5)
    look('return_night',[-75.,184.,14.02],[-70.,215.,13.86],44.,2,.5)
    return shots

def galleries():
    # Emit floor samples over the nominal footprint. Read these only in the
    # test profile. Publish neither the test script nor the data in the ZIP.
    p=[]
    for section,kind,k,x,y,z,n,m,row,j in json.loads(Path('public_layout.json').read_text()):
        v=np.array([n,m]);t=np.array([-m,n])
        offsets=[(0.,0.),(.21,.19),(.21,-.19),(-.21,-.19),(-.21,.19)] if kind in ('seat','empty') else [(0.,0.),(0.,.135),(0.,-.135)]
        p.extend([[*np.round([x,y]+a*v+b*t,5),z,.68] for a,b in offsets])
    (q/'venue_feet.json').write_text(json.dumps(p,separators=(',',':')))
    print('Ground probes',len(p))
def event_views():
    shots=inspection()+audience_views()
    day=[v for v in shots if v[9]==.055]
    dark=[v for v in shots if v[9]==.5]
    return day+dark+hud_views()
def hud_views():
    return [['venue_hud',-210.81,-448.23,12.94,-182.,-443.3,11.2,55.,1,.055],
            ['venue_hud_return',-69.72,251.35,14.26,-69.35,209.92,13.42,51.,1,.055],
            ['venue_hud_crest',-82.91,304.85,18.37,-83.95,335.36,17.93,51.,1,.055]]

if __name__=='__main__':
    import sys
    if '--physical' in sys.argv:
        opts=sys.argv[1:]
        sys.argv=['qa.py']
        import qa
        from corner_checks import probes
        probes()
        sys.argv+=opts
    galleries()
    setup(event_views(),physical='--physical' in sys.argv)

