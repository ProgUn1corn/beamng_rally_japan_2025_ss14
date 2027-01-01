"""Race night fixtures and bridge spaces. The engine's environment manager
controls only the emitters and emissive instances, with no level update loop.
"""
from pathlib import Path
from fabric import Mesh,orient,uid,key,row,unit,xyz,np,Z
from surfaces import br,inv,bd,bn,base_z
from ohashi import on,D,N,h,arch_frame

# Coordinates of the north fascia in the installed PLATEAU stadium's frame.
# The roof camera sees this band above the STOP control. Nothing is added to
# the building collision, and the two free ends follow the existing cornice.
_stadium=np.array([450.52408,47.976918,7.659521])
_eave=np.array([[-70.09,94.07],[-49.79,100.62],[-37.91,104.03],
                [-28.63,106.57],[-17.56,109.32],[-7.12,111.67],[2.87,113.84]])
def stadium_rim(meshes):
    q=_stadium+xyz(_eave,44.34)
    outward=unit(np.cross(Z,np.gradient(q,axis=0)))
    m=Mesh('stadium_eave','None','ss14_ohashi')
    m.sweep('eave_light',q+.136*outward,outward,Z,
            [(-.059,-.07),(.059,-.07),(.059,.07),(-.059,.07)],caps=True)
    meshes.append(m)

def facade_lighting(add):
    # Restrict the wash to the visible north face. These are the lit patches
    # on the wall, not an extra row of lamps along the rally course.
    for i,x in enumerate((-64.,-51.,-39.,-27.,-15.,-3.)):
        y=np.interp(x,*_eave.T)
        at=_stadium+np.array([x,y,44.34])
        outward=unit(np.array([-.26,1.,0.]))
        p=at+outward*10.54-.67*Z
        add('eave_%02d'%i,p,[1.,.494,.336],65700.,34.,
            at-p-11.4*Z,37.,109.)
        if i in (0,2,4,5):
            p=at+outward*(10.9 if i==2 else 7.95)-22.*Z
            add('entry_%02d'%i,p,[1.,.453,.214],19000.,21.,
                at-p-31.35*Z,48.,93.)

def arch_lamps(meshes):
    # Small downlight apertures, set into the inside of each auxiliary arch.
    # Keep these out of the rib mesh and out of the road collision model.
    m=Mesh('ohashi_downlights','None','ss14_ohashi')
    for start in (9.,149.):
        for near,d in [(start,1),(start+140.,-1)]:
            for side in (-1,1):
                a=on(near+d*14.5,side*10.1,.28+8.65)
                axis=unit(d*D-side*6.8/29*N)
                inward=unit(-side*d*np.cross(Z,axis))
                c=a+1.163*inward-.17*Z
                m.box('alloy',c,.55*D,.32*N,.291*Z)
                m.box('swan_lens',c-.16*Z,.44*D,.27*N,.052*Z)
                # The two small white pairs in each half-span sit under
                # the solid margins of the main arch, clear of its ports.
                for s,v in ((29.6,5.82),(56.4,3.05)):
                    z,g=arch_frame(s)
                    a=unit(d*D+g*Z)
                    up=unit(Z-d*g*D)
                    depth=1.03+.21*abs(s-70.)/70.
                    c=on(near+d*s,side*v,z)-(depth+.088)*up
                    m.box('alloy',c,.554*a,.407*N,.203*up)
                    m.box('swan_lens',c-.127*up,.456*a,.351*N,.056*up)
    meshes.append(m)

def night_mesh(o,tint):
    o.update(nightEmissive='1',nightEmissiveColor=' '.join(str(s) for s in tint),
             instanceColor=[0.,0.,0.,1.],useInstanceRenderData=True)

def emitter(name,p,rgb,power,reach,aim=None,inner=34.,outer=137.,shadow=False):
    # Keep the exposure change local to the low riverside course. Leave
    # the overhead road, illuminated arches and luminous lenses alone.
    if name.startswith(('apron_tower_', 'reflected_', 'stand_', 'forecourt_',
                        'pier_tower_', 'ground_tower_turn_', 'ground_tower_drum_',
                        'diffuse_tower_turn_', 'diffuse_tower_drum_', 'bounce_',
                        'soffit_', 'north_web_', 'terrace')):
        power *= .65
    elif name.startswith(('lawn_', 'seat_spill_', 'bank_fill_', 'yahagi_')):
        power *= .78
    elif name.startswith(('venue_return_', 'public_fill_', 'diffuse_tower_',
                          'ground_tower_')) and -140. < p[0] < 100.:
        # Ease back into the existing field lighting away from the bridge.
        power *= np.interp(abs(p[1]-210.), [0.,55.,155.], [.67,.75,1.])
    o=dict(name=key('LGT_'+name),__parent='ss14_night',persistentId=uid('LGT_'+name),
           position=row(p),color=row([*rgb,1.]),useColorTemperature='false',
           intensity=power,isEnabled=False,nightLight='1',castShadows=shadow)
    if aim is None:
        o.update(radius=reach,intensityUnit='lm',brightness=round(power/(5000*4*np.pi),7))
        o['class']='PointLight'
    else:
        y=unit(aim)
        x=unit(np.cross(y,Z)) if np.linalg.norm(y[:2])>.0001 else np.array([1.,0.,0.])
        o.update(range=reach,intensityUnit='cd',innerAngle=inner,outerAngle=outer,
                 brightness=round(power/5000.,6),rotationMatrix=orient(x,y))
        o['class']='SpotLight'
    return o

def spaces():
    # Authored by the spectator in the world editor. Keep the full transform,
    # the tuned BeamNG preset and the existing IDs when rebuilding the map.
    import json
    return json.loads(Path(__file__).with_name('bridge_audio.json').read_text(encoding='utf8'))

def river_lights(add):
    # Keep the river material unchanged. The deck scatters a little light
    # onto the piers. Aim the wider beams along the channel, clear of the banks.
    for i,u in enumerate((110.,127.,142.)):
        for j,side in enumerate((-1.,1.)):
            tag=f'yahagi_{i}{j}'
            add(tag,on(u,side*9.,-6.),[.69,.81,1.],9500,30.)
            p=on(u,side*9.,-4.)
            aim=on(u+side*3.,side*16.,-14.8)-p
            add(tag+'_water',p,[.57,.78,1.],26000,42.,aim,48.,120.)

def create(meshes,props,groups):
    out=[]
    def add(*args,**kwargs):out.append(emitter(*args,**kwargs))
    for o in props:
        shape=Path(o['shapeName']).stem
        if shape not in ('pole_light_single','floodlight_portable'):continue
        name=o['name'][5:]
        rot=np.array(o['rotationMatrix']).reshape(3,3);scale=np.array(o['scale'])
        centre=np.array(o['position'])
        if shape=='pole_light_single':
            # The same local socket as WCUSA. The pole has non-uniform scale.
            p=centre+([5.2,0.,12.3]*scale)@rot
            night_mesh(o,(196,225,255))
            add('street_'+name,p,[.765,.882,1.],3200,31.,-Z,30,145)
        else:
            timing=name=='timing_tower'
            under=name in ('tower_turn_pier','tower_turn_steps','tower_drum_pier','tower_drum_steps')
            if timing:
                p=centre+([-1.52,0.,12.08]*scale)@rot
            else:
                p=centre-.358*rot[0]+Z*(12.10*scale[2])
            night_mesh(o,(255,230,202))
            # The porous fabric scatters into the bridge ceiling and the
            # spectator side. Limit the bounce to below deck and keep a
            # separate, downward pool of light outside the housing.
            tint=[1.,.706,.441] if under else [1.,.869,.714]
            add('diffuse_'+name,p,tint,6900 if under else 7640,
                2.47 if under else 13.6)
            add('ground_'+name,p-.38*Z,tint,3940 if under else (4650 if timing else 1860),
                21. if under else 25.,-Z,68.,164.,timing)
            if under:
                # Aim from the actual balloon toward the turn rather than
                # flooding the entire block from above the bridge.
                uv={'tower_turn_steps':(-78.,-4.),'tower_turn_pier':(-64.,-1.),
                    'tower_drum_pier':(-25.,-1.),'tower_drum_steps':(-7.,3.)}[name]
                t=br(*uv);target=xyz(t,base_z(t)+.18)
                direction=unit(target-p)
                add('apron_'+name,p+.566*direction,tint,21400 if name=='tower_drum_steps' else 24500,
                    38.,direction,58,101,True)
                # Secondary light from the fabric reaches the girders.
                # Use shadows here to keep the wash below the bridge.
                u,v=inv(p[:2])
                to=on(.75*uv[0]+.25*u,.82*v,-1.26)
                d=unit(to-p)
                add('soffit_'+name,p+.71*d,[1.,.684,.363],
                    4450 if name=='tower_drum_steps' else (24200 if 'turn' in name else 11600),34.,d,32,82,True)
                # The free-standing balloon is also visible from behind.
                # Its back half lights the terrace or the face of a pier.
                # Use the same socket, outside the diffuser, for both lobes.
                if name=='tower_turn_steps':
                    q=xyz(br(-98.,5.9),13.16)
                    side_dir=unit(q-p)
                    add('terrace',p+.58*side_dir,[1.,.716,.451],54500,49.,side_dir,54.,102.,True)
                elif name in ('tower_turn_pier','tower_drum_pier','tower_drum_steps'):
                    u,v,flood={'tower_turn_pier':(-50.37,-2.,8150),
                               'tower_drum_pier':(-47.63,-3.,5800),
                               'tower_drum_steps':(8.5,14.5,8700)}[name]
                    side_dir=unit(xyz(br(u,v),13.48)-p)
                    add('pier_'+name,p+.59*side_dir,[1.,.786,.565],flood,18.,side_dir,59.,124.,True)
    # Oblique spill gives the public standing at the lamp a visible face.
    for j,(x,y,dx,dy) in enumerate([(-47.,119.,0.,-17.),(-16.,113.,12.,5.),
                                   (-30.,277.,0.,-15.),(18.,271.,-7.,-10.),
                                   (-121.,-110.,0.,22.),(-49.,149.,-19.,-10.),
                                   (-40.,304.,-2.,21.),(33.,304.,-5.,23.),
                                   (-64.,-109.,-3.,26.),(-48.,-66.,15.,12.)]):
        add('public_fill_%d'%j,np.array([x,y,17.8]),[1.,.826,.641],9020.,
            39.,np.array([dx,dy,-5.3]),56.,131.)
    # Soft reflection at the western end of the stand and along the low
    # concrete spans. Keep the cones aimed well below the deck.
    for j,(u,v,tu,tv,energy) in enumerate([
        (-90.,4.2,-99.,21.,15500),(-81.,-4.8,-69.,-11.2,4350),
        (-62.,.0,-67.,14.,3610),(-79.,2.,-85.,21.,5300),
        (-38.,-5.,-20.,-10.,5020),(-5.,7.,-16.,9.,5740)]):
        p=on(u,v,-2.4)
        target=xyz(br(tu,tv),13.15 if not j else 12.)
        add('stand_%02d'%j,p,[1.,.784,.562],energy,35.,target-p,68.,134.)
    # Approximate the warm return from the broad underside. All cones
    # face down so they don't re-light the travel lanes on top.
    for i,(u,v) in enumerate(((-84,-5),(-72,4),(-63,-5),(-35,-4),(-23,6),(-14,-3),(3,6))):
        add('reflected_%02d'%i,on(u,v,-2.03),[1.,.777,.536],
            4460 if i!=4 else 2950,23.,-Z,78,166)
    # The turn and the audience-side barrier also receive light from
    # the south side of the apron, visible in photo 6471.
    for i,u in enumerate((-86.,-68.,-51.,-29.,-6.)):
        p=on(u,-20.7,-2.92)
        add('forecourt_%02d'%i,p,[1.,.771,.517],6620 if u<-50 else 3220,25.,
            on(u,-12.,-5.78)-p,78,148)
    # Low-angle spill along the south edge highlights the painted web
    # and stiffeners. The short range ends at the deck parapet.
    for i,u in enumerate((-88.,-76.,-63.,-52.,-39.,-25.,-11.,1.)):
        p=on(u,-10.5,-3.55)
        add('bounce_%02d'%i,p,[1.,.680,.359],7840 if u<-50 else 2410,11.2,
            on(u,-5.7,-1.76)-p,84,149)
    # Grass and return-side spill. Match the lantern colour, leaving
    # a neutral ambient shadow on the north side of the box girder.
    for i,u in enumerate((-86.,-71.,-56.,-35.,-18.,1.)):
        p=on(u,10.2,-3.94)
        add('north_web_%02d'%i,p,[1.,.839,.666],3490 if i<3 else 1650,12.,
            on(u,4.4,-1.76)-p,70,134)
    for i,u in enumerate((-86.,-69.,-52.,-35.,-18.,-.5,14.)):
        p=on(u,-16.6,-2.936)
        add('lawn_%02d'%i,p,[1.,.751,.472],32600 if i<3 else 19800,29.,
            on(u,-30.,-4.58)-p,53,117)
    # Indirect light from the service area behind the eight standing rows.
    # Its origin stays above and behind the crowd, outside the rear aisle.
    for i,u in enumerate((-76.,-62.,-48.,-34.,-20.,-6.,8.)):
        p=on(u,-44.6 if u<-41. else -40.,.06)
        add('seat_spill_%02d'%i,p,[1.,.808,.647],4350,20.5,
            on(u,-31. if u<-41. else -27.,-5.1)-p,61,133)
    strips=0
    for m in meshes:
        if m.name not in ('kuzumi_headwalls','west_underpass'):continue
        ob=next(o for o in groups[m.group] if o['name']==key(m.name))
        night_mesh(ob,(210,229,255))
        for material,p,f,n,uv in m.parts:
            if material!='strip_cover':continue
            c=p.mean(axis=0)
            if m.name=='kuzumi_headwalls':
                from surfaces import main
                lateral=main.N(620.)
                inward=np.sign((main(620.)-c[:2])@lateral)*xyz(lateral,0.)
            else:
                lateral=unit(D-.1152*N)
                inward=np.sign((on(-138.47,0.)-c)@lateral)*lateral
            # The onboards show a dark short underpass at 0:20. Leave
            # headlamps dominant. Give the tube only a soft wall pool.
            add('passage_%02d'%strips,c+inward*.124-.071*Z,[.74,.86,1.],
                138 if m.name=='kuzumi_headwalls' else 234,9.8,.72*inward-Z,48.,127.)
            strips+=1
    assert strips==12,strips
    heads=0
    for m in meshes:
        if m.name not in ('ohashi_swan_necks','ohashi_downlights','park_lanterns'):continue
        ob=next(o for o in groups[m.group] if o['name']==key(m.name))
        if m.name=='park_lanterns':
            night_mesh(ob,(255,231,202))
            continue
        night_mesh(ob,(255,244,203))
        # Source and spotlight share the centre of each actual lens.
        for material,p,f,n,uv in m.parts:
            if material!='swan_lens':continue
            c=p.mean(axis=0)
            u,v=inv(c[:2])
            wing=m.name=='ohashi_downlights'
            d=on(u,np.sign(v)*1.6,.02)-c
            high=c[2]-h(u)>14.
            if not wing and u>369.:
                # The stadium end has staggered poles. Each serves the full
                # carriageway and the opposite footpath at the control.
                d=on(u-.5,-np.sign(v)*1.1,.12)-c
                add('deck_%02d'%heads,c-.084*Z,[1.,.953,.845],5520,
                    26.,d,55.,144.,True)
            else:
                add('deck_%02d'%heads,c-.084*Z,[1.,.931,.782],
                    (19500 if high else 4960) if wing else 2960,
                    53. if high else (26. if wing else 24.),d,29. if high else 34.,
                    83. if high else (116. if wing else 133.))
            heads+=1
    assert heads==46
    rim=next(o for o in groups['ss14_ohashi'] if o['name']==key('stadium_eave'))
    night_mesh(rim,(86,62,255))
    facade_lighting(add)
    # Both GR Yaris roof views show an amber pool at each arch foot and
    # a cooler, violet-blue underside. Use narrow spots aimed off the lane.
    for i,start in enumerate((9.,149.)):
        for j,(end,d) in enumerate(((start,1.),(start+140.,-1.))):
            for k,side in enumerate((-1.,1.)):
                code=f'{i}{j}{k}'
                # A warm highlight on the inner face, fading gradually
                # to the cooler light over the carriageway.
                p=on(end+d*13.4,side*8.55,.78)
                q=on(end+d*11.53,side*9.73,7.33)
                add('foot_'+code,p,[1.,.263,.069],3600,23.,q-p,32,82)
                p=on(end-d*3.85,side*10.52,.872)
                q=on(end+d*5.36,side*11.85,5.64)
                add('heel_'+code,p,[1.,.35,.117],2780,25.,q-p,27,68)
                p=on(end+d*8.3,side*4.83,1.18)
                q=on(end+d*14.,side*9.54,7.64)
                add('wing_'+code,p,[1.,.929,.904],2370,26.,q-p,55,109)
                p=on(end+d*1.7,side*6.35,.94)
                q=on(end+d*17.3,side*8.03,14.17)
                add('limb_'+code,p,[.872,.809,1.],6170,39.,q-p,16,48)
                p=on(end+d*34.32,side*5.01,1.08)
                q=on(end+d*24.5,side*6.75,18.22)
                add('rise_'+code,p,[.517,.394,1.],10870,49.,q-p,41,78)
                p=on(end+d*29.,side*6.32,1.03)
                q=on(end+d*57.,side*1.42,32.05)
                add('crown_'+code,p,[.335,.225,1.],45300,76.,q-p,23,64)
    river_lights(add)
    from venue_light import wash
    wash(add)
    from service_park import lights
    lights(add)
    print('SS14 night',len(out),'sources,',heads,'bridge lenses,',sum(o['castShadows'] for o in out),'shadowed')
    return out+spaces()

