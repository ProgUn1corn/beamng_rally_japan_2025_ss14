"""Build the playable SS14 level as loose files in this unpacked mod."""
from install_ss14 import publish
from site_data import *
import os, sys, json, collections, time
from pathlib import Path
import paving, earthwork, palette, city_bounds
from surfaces import *
from fabric import *
from scipy.spatial import cKDTree
P=b+'main/MissionGroup/'
ROOT=P+'items.level.json'
DROP=P+'PlayerDropPoints/items.level.json'
BOOK=P+'CameraBookmarks/items.level.json'
def serialize(a):return (json.dumps(a,ensure_ascii=False,indent=2)+'\n').encode()
def lines(a):return (''.join(json.dumps(o,ensure_ascii=False,separators=(',',':'))+'\n' for o in a)).encode()
def spawns():
    def spawn(l,s,d,n,title,rot=None):
        p=l.P(s,d)
        t=l.T(s) if rot is None else rot
        m=orient(left(t))
        return (dict(name=n,position=row(p+[0,0,.36]),rotationMatrix=m,persistentId=uid(n),__parent='PlayerDropPoints',dataBlock='SpawnSphereMarker',radius=1.2,**{'class':'SpawnSphere'}),dict(name=title,objectname=n,preview='preview.png',translationId=title))
    from skyhall import pregrid
    from liaison import link,customer
    return [
        spawn(main,start_ref,start_lane,'spawn_default','SS14  Sky Hall start',main.T(start)),
        spawn(pregrid,8.,0.,'ss14_regroup','SS14  Sky Hall regroup'),
        spawn(link,0.,0.,'ss14_service_1','SS14  Service Park 1'),
        spawn(customer,0.,0.,'ss14_service_2','SS14  Service Park 2')]
def add_start_control(script,devices):
    assert 'function M.onUpdate(dtReal)' in script and 'function M.onVehicleSpawned' not in script
    pos=main.P(start,start_lane)
    axis=xyz(main.T(start),0.)
    def lua(v):return ', '.join(f'{x:.9f}' for x in v)
    code=Path('start_control.lua').read_text(encoding='utf8')
    code=f'local ss14Mark, ss14Axis = vec3({lua(pos)}), vec3({lua(axis)})\n'+code
    assert len({o['name'] for o in devices})==len(devices)
    assert collections.Counter(o['physicsProp'] for o in devices)=={'anticut':32,'staticPost':1}
    rows=[]
    for o in devices:
        dx,dy=o['rotationMatrix'][:2]
        pose=lua([*o['position'],dy,-dx])
        if o['physicsProp']=='staticPost':pose+=', true'
        rows.append(f'  {{"{o["name"]}", {pose}}}')
    code+='\nlocal ss14Devices = {\n'+',\n'.join(rows)+'\n}\n'+Path('course_props.lua').read_text(encoding='utf8')
    update='function M.onUpdate(dtReal)'
    return script.replace(update,code+'\n'+update+'\n  if pending or spawned then positionStartCar() end\n  updateCoursePosts()')

def cut_source(work):
    # Geometry near either bridge level and in the paved courts must be clear.
    import shapely as sh
    ps,_,labs=stages3()
    ps=np.vstack((ps[:,:2],bridge(bridge.samples(.5)),runout(runout.samples(.55,0.,runout.L-3.)),main(main.samples(.5,0,start))))
    tree=cKDTree(ps)
    def distances(xy):
        xy=np.array(xy)
        i,j=np.round(xy).astype(int).T
        mask=(i>earthwork.xmin)&(i<earthwork.xmax)&(j>earthwork.ymin)&(j<earthwork.ymax)
        d=np.full(len(xy),1.e4)
        d[mask]=work.d[j[mask]-earthwork.ymin,i[mask]-earthwork.xmin]
        return d,tree.query(xy)[0]
    changed={};removed=set();stats=collections.Counter()
    # Omit MapNG filling stations as a unit. The cafe sign still uses
    # eca_bld_cleanmetal from the shared stock material library.
    matdir=b+'map_assets/official_assets/'
    removed.update(k for k in z.namelist() if k.startswith(matdir+'fuelstation_materials/')
                   or k.lower().endswith('/eca_gastation_pumps.dae.link'))
    remove_models={'sidewalks_m1_m1','sidewalks_m1_m2','sidewalks_m1_0','sidewalks_m1_1','bridge_b068','bridge_b068_deck','bridge_b013','bridge_b013_deck','bridge_b030','bridge_b030_deck','bridge_b059','bridge_b059_deck','bridge_b021','bridge_b021_deck','bridge_b069','bridge_b069_deck','buildings_y-1_0','buildings_y0_1','power_wires_m1_m1','power_wires_m1_m2','power_wires_m1_0','power_wires_m1_1','power_wires_0_1','power_wires_0_0','power_wires_1_0'}
    # Both carriageways of the river crossing and the short culvert to the east.
    for pair in ('014','029','015','028','076','077'):
        remove_models.update(['bridge_b'+pair,'bridge_b'+pair+'_deck'])
    # Remove dedicated TSStatic resources only if their scene instance is removed.
    import district,kamo_road,kamo_fields
    # Disable the generated city traffic controllers. Their private node IDs
    # do not refer to the competition course. Keep the local signal meshes.
    removed.add(b+'signals.json')
    # The colour atlases were aerial photographs draped across the walls.
    # Keep the source notice, replace the models and all material bindings.
    removed.update(k for k in z.namelist() if '/art/shapes/plateau/' in k and k.endswith(('.dds','main.materials.json')))
    deleted=set();kept=set();empty_roads=set()
    for nm in z.namelist():
        if nm.startswith(P+'gasStations/') or 'tunnel_t00' in nm:removed.add(nm);continue
        if nm==P+'Water/items.level.json':
            from yahagi import water
            from canal import water as connector
            import kamo_river
            changed[nm]=lines(city_bounds.water(kamo_river.water(connector(water(items(nm))))))
            continue
        if nm.endswith('.forest4.json'):
            arr=items(nm)
            if not arr:continue
            pts=np.array([o['pos'][:2] for o in arr])
            edge,dist=distances(pts)
            r=4.7 if any(w in nm for w in ('tree','oak','beech','pine')) else 1.9
            skip=(edge<r)|(dist<r+4.8)|district.vegetation(pts,r>2.)
            x,y=pts.T
            skip|=~city_bounds.inside(x,y,4.)
            farm=(x>767)&(x<791)&(y>-81)&(y<-6)
            farm[farm]=abs(x[farm]-kamo_fields.track_x(y[farm])) < 2.52+r
            skip|=farm
            from yahagi import margins
            skip |= (y>-845.)&(y<756.)&(margins(x,y)>-4.9)
            skip |= ((-102.<x)&(x<103.)&(y>-159)&(y<541))
            skip |= ((-151.<x)&(x<-98.)&(y>-146)&(y<0))
            skip |= (x>382)&(x<539)&(abs(y-(178.+(x-395.)*.097))<18.)
            skip |= ((-441.<x)&(x<-146.)&(y>-525.)&(y<-251.))
            skip |= ((-152.<x)&(x<-108.)&(y>-29.)&(y<195.))
            skip |= ((-274.<x)&(x<-215.)&(y>211.)&(y<249.))
            skip |= ((-94.<x)&(x<-9.)&(y>-647.)&(y<-511.)&(edge<7.8))
            if hasattr(work,'properties'):
                inside,_=work.properties.query(sh.points(pts),predicate='dwithin',distance=1.19 if r>2. else .21)
                skip[inside]=True
            # Replace the auto-forest only in the park, the start and race corridor.
            planted=getattr(work,'plantings',{}).get(nm,[])
            if np.any(skip) or planted:
                stats['forest']+=sum(skip);changed[nm]=lines([o for o,k in zip(arr,skip) if not k]+planted)
            continue
        if not nm.endswith('items.level.json') or nm in (ROOT,DROP):continue
        arr=items(nm);filtered=[]
        if not arr:continue
        if nm.endswith(('/parking_markings/items.level.json','/traffic_signals/items.level.json')):
            # The original city contains repeated parking bars and signal heads.
            # Keep separate heads at the same location if the orientation,
            # model or any other scene property differs.
            seen=set();unique=[]
            for o in arr:
                if o.get('class') in ('TSStatic','DecalRoad'):
                    sig=json.dumps({k:v for k,v in o.items() if k not in ('name','persistentId')},sort_keys=True)
                    if sig in seen:
                        stats['duplicate_'+o['class']]+=1
                        continue
                    seen.add(sig)
                unique.append(o)
            if len(unique)!=len(arr):
                arr=unique
                changed[nm]=lines(arr)
        if any(o['class']=='DecalRoad' for o in arr):
            # Race navigation is authored once in stage_map. A painted or
            # trimmed MapNG decal must not add broken branches to this graph.
            dirty=True
            fragments=[e for r in arr for e in (city_bounds.clip(r) if r['class']=='DecalRoad' else [r])]
            for o in fragments:
                if o['class']=='DecalRoad':
                    o.update(drivability=-1,hiddenInNavi=True)
                if o['class']!='DecalRoad' or len(o.get('nodes',[]))<2:
                    filtered.append(o);continue
                kamo_fields.extend(o,work)
                if o['name'].startswith(('dr_r_301_4_s1_', 'dr_r_301_5_s1_', 'dr_r_301_48_s1_', 'dr_road_146758127_seg_0_')):
                    # Keep the decal guides and their editor handles on the regraded road.
                    p=np.array(o['nodes'],dtype=float)
                    use=(p[:,0]>380.)&(p[:,0]<450.)&(p[:,1]<-219.)
                    p[use,2]=earthwork.sample(work.h,*p[use,:2].T).round(4)
                    o['nodes']=p.tolist()
                    o['position']=o['nodes'][0][:3]
                points=np.array(o['nodes'])
                if district.trim_roads(o,points):
                    stats['distant_decals']+=1
                    continue
                if (points[:,:2].min(axis=0)>[1000,682]).any() or (points[:,:2].max(axis=0)<[-405,-565]).any():
                    filtered.append(o);continue
                ed,ds=distances(points[:,:2])
                w=np.minimum(6,points[:,3]*.45+.6)
                erase=(ed<w)|(ds<w+3.5)
                x,y=points[:,:2].T
                name=o.get('name','')
                # The overpass has two physical carriageways and kerbs. Decals
                # from the former upper road otherwise project onto the cut.
                if any(k in name for k in ('dr_r_301_','footway_1456851534_','footway_1456851536_','footway_1461294972_','footway_1461294973_')):
                    erase|=(x>-261.3)&(x<-116.6)&(abs(y+176.)<15.5)
                # Only trim old footways where the stairs or sports fields
                # replace them. Keep paths on the far bank and the housing side.
                if 'footway_144853206' in name or 'footway_1448532070_' in name or 'footway_494853117_' in name:
                    erase|=(x>-122.)&(x<-62.)&(y>109.)&(y<211.)
                if any(k in name for k in ('dr_service_parking','parking_line_','dr_road_419375770','dr_path_419375768')):
                    from canal import curve
                    erase|=(x>curve(y)-5.65)&(x<-134.)&(y>-306.)&(y<-181.3)
                if 'footway_1461294967_' in name:
                    erase|=(x>-271.)&(x<-118.)&(y>-461.)&(y<-418.)
                if any(k in name for k in ('footway_494853118_','footway_964809195_')):
                    erase|=(x>-101.)&(x<99.)&(y>244.)&(y<525.)
                if 'footway_494853111_' in name:
                    erase|=(x>-31.)&(x<-22.)&(y>-100.)&(y<-87.)
                if 'road_146761295_' in name:
                    erase|=(y>-179.)&(y<-31.)
                if name.startswith('dr_road_526172779_seg_0'):
                    from bank_corner import west_decal
                    item,points,erase=west_decal(o,points,erase)
                    if item is not o:dirty=True
                    o=item
                import town_roads
                erase=kamo_road.overlay(o,points,town_roads.overlay(o,points,erase))
                if not erase.any():filtered.append(o);continue
                dirty=True;stats['decal']+=1
                first=True
                for idx in np.split(np.arange(len(points)),np.flatnonzero(np.diff(erase))+1):
                    if erase[idx[0]] or len(idx)<2 or np.linalg.norm(points[idx[-1],:2]-points[idx[0],:2])<2.:continue
                    obj=o.copy();obj['nodes']=[o['nodes'][i] for i in idx];obj['position']=obj['nodes'][0][:3]
                    if not first:
                        obj['name']=key(o['name']+'_'+str(idx[0]));obj['persistentId']=uid(obj['name'])
                    filtered.append(obj);first=False
            if not filtered and '/Decal_Roads/' in nm:
                empty_roads.add(nm.split('/')[-2])
                removed.add(nm)
                changed.pop(nm,None)
            elif dirty:changed[nm]=lines(filtered)
            continue
        pts=np.array([o.get('position',[0,0])[:2] for o in arr])
        ed,ds=distances(pts)
        outer=district.detail_mask(nm,arr,pts)
        reseated=False
        for i,o in enumerate(arr):
            cl=o['class'];name=o.get('name','')
            if cl=='SimGroup' and name.startswith('tunnel_t00'):stats['auto_tunnel']+=1;continue
            if cl=='TerrainBlock':
                o.update(position=[city_bounds.W,city_bounds.S,0],baseTexSize=city_bounds.SIZE)
            if cl in ('TSStatic','SpotLight','PointLight','BeamNGGameplayArea','BeamNGPointOfInterest') and nm!=scene:
                if not city_bounds.keep(o,2.):continue
            if cl in ('TSStatic','SpotLight','PointLight'):
                xy=pts[i];is_group=nm==scene
                if is_group:
                    remove=name in remove_models or not city_bounds.stays(o) or district.simplify(o,changed,stats)
                    if name in ('rj25_toyota_stadium','rj25_toyota_sky_hall'):
                        remove=True
                else:
                    u,v=inv(xy)
                    remove=outer[i] or ed[i]<4.4 or ds[i]<9.25 or (-125<u<383 and abs(v)<15.0)
                    if -398.<xy[0]<-331. and -521.<xy[1]<-290. and name.startswith(('street_lamp_gen_','lamp_glow_street_lamp_gen_','sign_','utility_pole_')):remove=True
                    # Retire the auto-generated poles along the new deck
                    # and the lights standing in the original crossroads.
                    x,y=xy
                    if name.startswith('sign_') and 387.<x<453. and -313.<y<-229.:
                        o['position'][2]=round(float(earthwork.sample(work.h,x,y)),4)
                        reseated=True
                    if -120<x<194 and abs(y+185.+x*.061)<21. and 'bridge_lamp_' in name:remove=True
                    if ((-395<x<-263 and -207<y<-158) or (-355<x<-310 and -302<y<-155) or
                        (146<x<404 and -303<y<-166 and abs(y+177.+(x-150)*.397)<43.) or
                        (315<x<707 and abs(y+354.-.54*x)<31.)):
                        if name.startswith(('signal_pole_','signal_head_','street_lamp_gen_','lamp_glow_street_lamp_gen_','sign_','utility_pole_','bridge_lamp_')):remove=True
                    if name.startswith('signal_head_'):
                        o.pop('signalInstance',None)
                        o.pop('internalName',None)
                        o.update(dynamic=False,useInstanceRenderData=True)
                    if name in ('bridge_lamp_50','bridge_lamp_50_light','bridge_lamp_59','bridge_lamp_59_light','bridge_lamp_60','bridge_lamp_60_light'):remove=True
                    if hasattr(work,'properties') and (-290<xy[0]<-81 and -340<xy[1]<590 or 194<xy[0]<1279 and -756<xy[1]<723):
                        if len(work.properties.query(sh.Point(xy),predicate='dwithin',distance=.13)):remove=True
                    if x>240. and kamo_road.retire(name,xy):remove=True
                    if 'power' in o.get('shapeName','').lower() and -166<xy[0]<-99 and -184<xy[1]<-72:remove=True
                    if name in ('utility_pole_2509','utility_pole_2510','utility_pole_2087'):remove=True
                    if -172<xy[0]<-115 and -195<xy[1]<-160:remove=True
                fn=o.get('shapeName','').lstrip('/')
                if remove:
                    stats[cl]+=1
                    if is_group:deleted.add(fn)
                    continue
                kept.add(fn)
            filtered.append(o)
        if reseated or len(filtered)<len(arr) or nm==scene or '/traffic_signals/' in nm:changed[nm]=lines(filtered)
    if empty_roads:
        dr=P+'Decal_Roads/items.level.json'
        changed[dr]=lines([o for o in items(dr) if o['name'] not in empty_roads])
    removed.update(deleted-kept)
    print('replaced',dict(stats),'removed dedicated entries',len(removed),flush=True)
    return changed,removed
# The unpacked mod adds a long Windows path ahead of each resource.
# Shorten MapNG's nested aliases. Leave the stock targets in .link files intact.
STOCK_PATHS={
    b+f'map_assets/official_assets/{level}_assets/levels/{level}/art/':b+f'art/stock/{short}/'
    for level,short in [('east_coast_usa','eca'),('west_coast_usa','wca'),('italy','it'),
                        ('driver_training','dt'),('hirochi_raceway','hr'),('johnson_valley','jv')]
}
def unpacked_entry(name,data):
    for old,new in STOCK_PATHS.items():
        if name.startswith(old):
            name=new+name[len(old):]
        if name.endswith('.json') and b'official_assets/' in data:
            data=data.replace(old.encode(),new.encode())
    return name,data

def export(meshes,props,work,source=False):
    changed,removed=cut_source(work)
    import cables
    cables.restore(meshes,work,removed,changed)
    changed.update(work.files)
    # In free roam, ask the installed clock controller for its display.
    # With a timed rally session already running the game's controller owns it.
    script=z.read(b+'mainLevel.lua').decode('utf8')
    assert 'function M.onClientStartMission()' in script
    script=script.replace('function M.onClientStartMission()',"""local ss14OwnClock = false
function M.onClientStartMission()
  if not gameplay_rallyStartClock and FS:fileExists('/lua/ge/extensions/gameplay/rallyStartClock.lua') then
    extensions.load('gameplay_rallyStartClock')
    ss14OwnClock = gameplay_rallyStartClock ~= nil
  end""")
    script=script.replace('function M.onClientEndMission()',"""function M.onClientEndMission()
  if ss14OwnClock and gameplay_rallyStartClock then extensions.unload('gameplay_rallyStartClock') end
  ss14OwnClock = false""")
    devices=[o for o in props if o.get('physicsProp')]
    changed[b+'mainLevel.lua']=add_start_control(script,devices).encode()
    # Static posts load before the first vehicle requests the stock material.
    changed[ART+'post/main.materials.json.link']=(json.dumps(dict(path='/vehicles/anticut/main.materials.json',type='normal'))+'\n').encode()
    groups=collections.defaultdict(list)
    mats=palette.palette()
    names=set()
    for m in meshes:
        if not len(m):continue
        for mat,_,_,_,_ in m.parts:assert key(mat) in mats,mat
        assert key(m.name) not in mats,m.name
        fn,data,o=m.dae()
        assert fn not in changed
        changed[fn]=data
        if getattr(m,'instanced',False):
            assert np.max(np.abs(o['position']))==0.
            continue
        groups[m.group].append(o)
        names.add(o['name'])
    import night_scene
    ambience=night_scene.create(meshes,props,groups)
    if source:
        with open('ss14_quads.obj','w',encoding='utf-8') as f:
            f.write('# SS14. Z up, world metres. Source geometry only. Native props stay in BeamNG.\n')
            offsets=(0,0)
            for m in meshes:
                if len(m) and not getattr(m,'instanced',False):offsets=m.obj(f,offsets)
        # Instance sources and placements remain separate for efficient editing.
        with open('ss14_prototypes.obj','w',encoding='utf8') as f:
            offsets=(0,0)
            for m in meshes:
                if len(m) and getattr(m,'instanced',False):offsets=m.obj(f,offsets)
        Path('ss14_instances.json').write_bytes(unpacked_entry('ss14_instances.json',serialize(props))[1])
        with open('ss14_collision.obj','w',encoding='utf8') as f:
            offsets=(0,0)
            for m in meshes:
                if not m._collision:continue
                original=m.col.name
                m.col.name='collision_'+m.name
                offsets=m.col.obj(f,offsets)
                m.col.name=original
    from audience import batch_standing
    # All posts keep a static render mesh. Lua hides it while a physical post is here.
    for device in devices:device.pop('physicsProp')
    props=batch_standing(props,changed)
    for o in props+ambience:
        assert o['name'] not in names and o['name'] not in mats,o['name'];names.add(o['name'])
        groups[o['__parent']].append(o)
    print('SS14',len(names),'static objects in',len(groups),'groups',sum(map(len,meshes)),'source quads',flush=True)
    import stage_map
    nav,mapdata=stage_map.network()
    names.update(o['name'] for o in nav)
    groups[stage_map.group]=nav
    changed[b+'map.json']=serialize(mapdata)
    root=[o for o in items(ROOT) if o.get('name')!='gasStations']
    for n,objs in groups.items():
        root.append({'class':'SimGroup','name':n,'__parent':'MissionGroup','persistentId':uid(n)})
        changed[P+n+'/items.level.json']=lines(objs)
    changed[ROOT]=lines(root)
    changed[ART+'main.materials.json']=serialize(mats)
    # Local civil time on 8 November 2025. BeamNG counts days from noon.
    start_time=(16-12)/24
    sky=P+'sky_and_sun/items.level.json'
    group=items(sky)
    for obj in group:
        if obj['class']=='TimeOfDay':
            obj.update(version=2,year=2025,month=11,day=8,utcOffset='9',play=False,
                       startTime=start_time,time=start_time)
        elif obj['class']=='ScatterSky':
            obj.update(nightColor=[0.,0.,0.,1.],nightFogColor=[0.,0.,0.,1.])
            obj.pop('moonBrightnessEV',None)
    changed[sky]=lines(group)
    info=json.loads(z.read(b+'info.json'))
    city_bounds.terrain(changed,info,serialize)
    spawn=spawns()
    info.update(title='Rally Japan 2025 SS14 - Toyota City SSS',biome='Urban and riverside park',supportsTraffic=False,defaultDate={'year':2025,'month':11,'day':8},spawnPoints=[v[1] for v in spawn],description='Rally Japan 2025 SS14, Toyota City. Follow the REGROUP signs from either service park to Sky Hall or start the stage at Sky Hall. Race through Shirahama Park to Toyota Ohashi. The default start is at dusk, with the stage lights on.',features='Hand-built asphalt, riverside circuit, double arch bridge and PLATEAU venues.',roads='Event course and city streets',suitablefor='Free Roam, Time Trials, Rally',authors='ProgUn1corn, MapNG')
    # SimGroups, materials, shapes and SpawnSpheres share a Torque namespace.
    # A duplicate may resolve to a SimGroup without getPosition on the big map.
    identifiers=[*mats,*groups,*names,*(v[0]['name'] for v in spawn)]
    collisions={k for k,v in collections.Counter(s.casefold() for s in identifiers).items() if v>1}
    assert not collisions,collisions
    changed[DROP]=lines([v[0] for v in spawn])
    import trial
    changed[b+'quickrace/toyota_ss14.race.json']=serialize(trial.get())
    changed[b+'info.json']=serialize(info)
    changed[ART+'sources.txt']=Path('sources.txt').read_bytes()
    if Path('extra_preview.jpg').exists():
        changed[b+'ss14_preview.jpg']=Path('extra_preview.jpg').read_bytes()
        info['previews']=['ss14_preview.jpg','preview.png']
        changed[b+'quickrace/toyota_ss14.jpg']=Path('extra_preview.jpg').read_bytes()
        for x in info['spawnPoints']:
            file=Path(x['objectname']+'.jpg')
            if file.exists():
                x['preview']=file.name;changed[b+file.name]=file.read_bytes()
        changed[b+'info.json']=serialize(info)
    assert not (set(changed)&removed)
    def entries():
        for nm in z.namelist():
            if not nm.endswith('/') and nm not in changed and nm not in removed:
                yield unpacked_entry(nm,z.read(nm))
        for nm,data in sorted(changed.items()):
            yield unpacked_entry(nm,data)
    publish(entries())

def build(source=False):
    m=paving.make()
    work=earthwork.groundworks(m)
    props=[]
    from contact import Surface
    import structures,marking,furnish,event,directions,east,landscape,annex,skyhall,canal,school,notices,neighborhood,northlot,planter,crossroads,west_tunnel,road_detail
    structures.make(m,props,work)
    work.surface=Surface(m,work)
    import venue_finish
    for module in (marking,furnish,event,directions,east,landscape,venue_finish,skyhall,canal,school,notices,neighborhood,northlot,planter,crossroads,west_tunnel,road_detail):
        module.make(m,props,work)
    import channel_lot,night_scene
    channel_lot.make(m,props,work)
    import town_roads
    town_roads.make(m,props,work)
    import service_park
    service_park.make(m,props,work)
    import link_detail
    link_detail.make(m,props,work)
    import venue_light
    venue_light.stage(m,props,work)
    import audience
    audience.make(m,props,work)
    import kamo_detail,kamo_fields,higashi
    kamo_detail.make(m,props,work)
    higashi.houses(m,work)
    kamo_fields.court(m,work)
    higashi.edges(work)
    night_scene.arch_lamps(m)
    night_scene.stadium_rim(m)
    export(m,props,work,source)
if __name__=='__main__':build('--source' in sys.argv)

