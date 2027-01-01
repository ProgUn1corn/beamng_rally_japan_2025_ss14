"""Temporary site lighting away from the bridge. Native time-of-day groups."""
import numpy as np
from fabric import Z,unit,Mesh,shape,key,ART,orient
from furnish import ground
from wayfinding import board

def wash(add):
    # The surrounding buildings, service tents and hard surfaces return
    # light across the field. Use wide, unshadowed lobes for this component
    # while keeping the portable luminaires as the brightest local sources.
    warm=[1.,.824,.614]
    neutral=[.805,.904,1.]
    lots=[
        (-101.,-133.),(-49.,-129.),(-86.,-82.),(-41.,-81.),(-105.,-32.),
        (-58.,-32.),(-15.,-33.),(-81.,10.),(-31.,11.),(8.,11.),
        (-85.,58.),(-31.,56.),(10.,60.),(-76.,104.),(-28.,102.),(14.,105.),
        (-73.,145.),(-24.,146.),(14.,151.),
        (-48.,249.),(-5.,245.),(32.,251.),(-57.,291.),(-12.,286.),(34.,293.),
        (-65.,336.),(-26.,335.),(41.,333.),(-50.,383.),(-5.,383.),(58.,380.),
        (-38.,425.),(9.,425.),(63.,424.),(-13.,469.),(39.,472.),(79.,470.),
        (-32.,517.),(22.,514.)]
    for i,(x,y) in enumerate(lots):
        # The baseball diamond already receives its own intense flood.
        # Keep the bright side of the wash on the spectators and footpath.
        p=np.array([x-4.3,y+3.2,36.6])
        target=np.array([x+2.,y-3.,12.])
        power=46100. if y<240. else 39900.
        if 305.<y<488. and x>16.:target[0]+=12.1
        if i in [25,28,31,34]:power=24400.
        add('venue_return_%02d'%i,p,neutral if i%3 else warm,power,61.,target-p,75.,142.)
    # Spill from the hall entrance, regroup, embankment road and control.
    for i,(x,y) in enumerate([(-322.,-424.),(-278.,-425.),(-231.,-427.),(-182.,-438.),
                     (-314.,-378.),(-268.,-375.),(-220.,-382.),(-182.,-372.),
                     (-137.,-310.),(-116.,-259.),(-108.,-209.),
                     (420.,191.),(473.,191.),(525.,191.),(580.,203.)]):
        p=np.array([x,y,32.83 if i<11 else 34.14])
        add('plaza_return_%02d'%i,p,[.886,.939,1.],49100 if i<8 else 23700,59.,-Z,83.,142.)
    for i,x in enumerate([-317.,-283.,-249.,-216.,-181.]):
        add('gym_entry_%d'%i,np.array([x,-362.-.103*(x+300.),17.4]),
            warm,24760.,38.,np.array([.15,1.,.067]),47.,113.)
    for i,(x,y) in enumerate([(-71.5,139.5),(-71.5,143.4),(-73.7,133.7)]):
        add('broadcast_%d'%i,np.array([x,y,15.45]),[1.,.87,.707],
            3330. if i<2 else 4310.,14.8,unit([-.55 if i<2 else 1.,0.,-.71]),49.,121.)
    add('broadcast_top',np.array([-69.8,142.1,17.71]),[1.,.89,.741],
        4200.,12.,unit([-1.,0.,-.23]),71.,137.)
    # Open areas between the balloon rows, especially the audience's backs.
    for j,(x,y) in enumerate([(-46.,168.),(-3.,168.),(-72.,268.),(9.,270.),
                               (-120.,-104.),(-39.,-147.),(8.,31.),(-28.,416.)]):
        add('bank_fill_%d'%j,np.array([x,y,32.]),warm,18070.,49.,-Z,77.,152.)
    add('screen_return',np.array([-68.7,133.8,15.2]),[.514,.729,1.],5840,16.4)

def stage(ms,props,work):
    # East-facing stage truck behind the lawn. Position inferred from the
    # bank and public walkway in the spectator view. No broadcast footage.
    from service_park import Stand,E,N,cylinder,people
    from landscape import fence
    m=Mesh('lawn_stage','None','ss14_public')
    ms.append(m)
    p=ground([-74.6,142.1],work)
    t=Stand(m,p,E)
    t.a=E;t.b=N
    b=t.box
    # Frame, partly raised side wall, worktop and an open front.
    b('iron',0,1.,.761,2.33,10.45,.467)
    b('porcelain',0,0.,1.022,2.509,8.61,.244)
    b('porcelain',-1.201,0.,2.427,.149,8.6,2.84)
    b('porcelain',0.,[-4.199,4.199],2.421,2.4,.13,2.798)
    b('porcelain',0.,0.,3.85,2.73,8.744,.124)
    b('service_ink',-1.12,0.,1.96,.073,8.19,1.5)
    t.billboard('japan',-1.063,0.,2.984,4.886,1.193)
    b('service_navy',.693,0.,1.563,.89,5.31,.854)
    b('porcelain',.693,0.,1.992,.944,5.367,.081)
    for i in range(12):
        b('porcelain',1.153,-2.41+i*.437,[1.271+.192*(i%2),1.655+.192*(i%2)],.033,.428,.184)
    for y in [-1.84,-.584,.64,1.87]:
        k=int((y+2.)*6)
        ref='/'+ART+key('fan_stand_'+str(k).zfill(2))+'.dae'
        props.append(shape('visitor_stage_'+str(k),ref,t.at(-.143,y,1.943),orient(E),[1.]*3,group='ss14_public'))
        m.beam('rubber',t.at(.85,y,2.),t.at(.4,y,2.471),.04)
        b('workstrip',.37,y,3.728,1.013,.364,.085)
    m.beam('aluminium',t.at(1.265,0,3.784),t.at(2.122,0,5.263),8.661,.158)
    m.beam('porcelain',t.at(2.112,0,5.287),t.at(3.796,0,5.37),8.751,.114)
    for y in np.arange(-4.12,4.26,.76):
        m.beam('porcelain',t.at(1.36,y,3.772),t.at(2.216,y,5.25),.054,.088)
    # Cab, fairing, glazing and chassis.
    b('porcelain',0,5.548,1.917,2.432,2.27,2.438)
    b('porcelain',0,5.14,3.25,2.32,1.557,.564)
    b('port_glass',0,6.70,2.437,2.291,.063,1.051)
    b('rubber',0,6.734,1.342,1.569,.088,.684)
    for s in [-1.,1.]:
        b('lens',s*.982,6.727,1.226,.314,.102,.257)
        b('port_glass',s*1.23,5.823,2.482,.063,1.495,.886)
        b('iron',s*1.335,6.64,2.62,.118,.26,.468)
        for y in [-3.01,-1.82,5.33]:
            c=t.at(s*1.099,y,.54)
            cylinder(m,'rubber',c,E,.527,.402)
            cylinder(m,'iron',c+s*.195*E,E,.288,.073)
    # Trailer video wall and PA scaffolds.
    b('service_ink',0.,-8.12,2.85,.581,6.521,4.146)
    b('alloy',0.,[-10.84,-5.34],.51,.19,.217,1.355)
    for i in range(5):
        b('red_shell',.297,-8.12,1.14+i*.68,.054,6.168,.185)
    t.billboard('japan',.367,-8.12,2.97,6.135,2.436)
    m.parts[-1]=('venue_display',*m.parts[-1][1:])
    for y in [-13.1,10.67]:
        for s in [-.69,.69]:
            b('alloy',[-.54,.54],y+s,1.53,.083,.089,3.31)
            m.beam('alloy',t.at(-.54,y+s,.108),t.at(.54,y+s,3.099),.057)
        b('iron',0.,y,3.09,1.359,1.67,.158)
        b('rubber',0.,y,[3.58,4.46],.969,.886,.832)
        b('cable',.49,y,[3.58,4.46],.063,.76,.703)
    fence(props,work,[[-70.1,130.1],[-70.1,147.1]])
    # Standing spectators turn toward the stage and leave the side aisles clear.
    for y in [-8.37,-2.841,2.684]:
        people(t.shift(0.,y),props,5.36,4.317,3,12452+int(3*y),interval=.814)

