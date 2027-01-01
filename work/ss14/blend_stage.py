"""Run in an isolated, factory-startup Blender process, not the user's open scene."""
from pathlib import Path
import bpy,json,math
from mathutils import Vector,Matrix,Euler
work=Path.cwd()
data=json.loads((work/'source_assembly.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='rally_japan_2025_ss14'
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1.
scene.unit_settings.length_unit='METERS'
scene['source_frame']='Toyota City 4k, world metres, X east, Y north, Z up'
scene['timing_line']='Approximate positions derived from public route plans and onboards'
scene['official_distance_m']=3050.
scene['reference_length_m']=data['length']
scene['race_date']='2025-11-08'
scene['level_id']='rally_japan_2025_ss14'
def group(name,parent=None,hidden=False,render=True):
    g=bpy.data.collections.new(name)
    (parent or scene.collection).children.link(g)
    g.hide_viewport=hidden
    g.hide_render=not render
    return g
surface=group('01_pavement')
civil=group('02_structures')
event=group('03_event')
marks=group('04_markings')
lines=group('05_reference_lines',hidden=True,render=False)
native=group('06_installed_asset_positions',hidden=True,render=False)
proxy=group('07_collision_proxies',hidden=True,render=False)
modules=group('08_shared_mesh_sources',hidden=True,render=False)
cameras=group('09_inspection_cameras',render=False)
lighting=group('10_work_lighting')
pools={}
def sub(parent,n):
    if n not in pools:pools[n]=group(n,parent)
    return pools[n]
def relocate(o,c):
    for g in list(o.users_collection):g.objects.unlink(o)
    c.objects.link(o)
def origin(o,p):
    # World-space geometry remains stationary. Set the pivot to the origin
    # used by BeamNG to avoid large offsets in local edit mode.
    anchor=Vector(p)
    o.data.transform(Matrix.Translation(-anchor))
    o.location=anchor
def bring(name):
    names=set(o.name for o in bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=str(work/(name+'.obj')),forward_axis='Y',up_axis='Z',use_split_objects=True,use_split_groups=False,validate_meshes=True)
    imported=[o for o in bpy.data.objects if o.name not in names]
    for o in imported:
        assert o.type=='MESH'
        assert all(len(p.vertices)==4 for p in o.data.polygons),o.name
        assert o.name.startswith('rj25_')
        assert o.data.uv_layers
    return imported
def assign(o,ref):
    o['beamng_group']=ref['__parent']
    o['shape_path']=ref['shapeName']
    o['collision_type']=ref.get('collisionType','None')
    o['persistent_id']=ref.get('persistentId','')
def matrix(obj):
    x=Matrix([obj.get('rotationMatrix',[1,0,0,0,1,0,0,0,1])[k:k+3] for k in (0,3,6)]).transposed().to_4x4()
    x.translation=Vector(obj['position'])
    return x@Matrix.Diagonal([*obj.get('scale',[1.,1.,1.]),1.])
# These disabled work collections are editable references to the installed
# BeamNG scene. Retain physical units on each lamp; the Blender viewport uses
# angular equivalents only, not an attempted match to the game's exposure.
night=group('11_night_fixtures',hidden=True,render=False)
audio=group('12_bridge_acoustics',hidden=True,render=False)
for name,ref in data.get('environment',{}).items():
    kind=ref['class']
    if kind=='SFXSpace':
        o=bpy.data.objects.new(name,None)
        audio.objects.link(o)
        o.empty_display_type='CUBE'
        o.empty_display_size=.5
        o.matrix_world=matrix(ref)
        o['sound_ambience']=ref['soundAmbience']
    elif kind in ('SpotLight','PointLight'):
        is_spot=kind=='SpotLight'
        l=bpy.data.lights.new(name,'SPOT' if is_spot else 'POINT')
        l.color=ref['color'][:3]
        l.use_custom_distance=True
        l.cutoff_distance=ref['range' if is_spot else 'radius']
        if is_spot:
            l.spot_size=math.radians(ref['outerAngle'])
            l.spot_blend=1.-ref['innerAngle']/ref['outerAngle']
        l.use_shadow=ref['castShadows']
        l.energy=ref['intensity']*(2*math.pi*(1-math.cos(l.spot_size*.5)) if is_spot else 1.)/683.
        o=bpy.data.objects.new(name,l)
        night.objects.link(o)
        o.location=Vector(ref['position'])
        if is_spot:
            o.rotation_euler=Vector(ref['rotationMatrix'][3:6]).to_track_quat('-Z','Y').to_euler()
        o['beamng_intensity']=ref['intensity']
        o['beamng_intensity_unit']=ref['intensityUnit']
        o['night_light']=True
    else:raise ValueError(kind)
    o['persistent_id']=ref['persistentId']
    o['beamng_group']=ref['__parent']
scene['night_sources']=len(night.objects)
scene['bridge_ambiences']=len(audio.objects)
objects=data['objects']
fixed=bring('ss14_quads')
for o in fixed:
    info=objects[o.name]
    category=info['__parent']
    parent=surface if category in ('ss14_surface','ss14_edge') else marks if category=='ss14_paint' else event if category in ('ss14_directions','ss14_controls') else civil
    relocate(o,sub(parent,category))
    origin(o,info['position'])
    assign(o,info)
    o.data.name=o.name+'_quads'
originals=bring('ss14_prototypes')
prototypes={}
for o in originals:
    relocate(o,modules)
    prototypes[o.name]=o
    o.data.name=o.name+'_shared_quads'
ref_count=0
copies=0
for n,ref in objects.items():
    if n in bpy.data.objects or not ref.get('shapeName'):continue
    source=Path(ref['shapeName']).stem
    if source in prototypes:
        o=bpy.data.objects.new(n,prototypes[source].data)
        if ref['__parent']=='ss14_public' and '/rj25_fan_' in ref['shapeName']:
            # One linked mesh per design and one switch per gallery.
            area=n.removeprefix('rj25_visitor_').rsplit('_',1)[0]
            sub(sub(event,'ss14_audience'),'spectators_'+area).objects.link(o)
        else:
            sub(event,ref['__parent']).objects.link(o)
        copies+=1
    else:
        o=bpy.data.objects.new(n,None)
        sub(native,'refs_'+ref['__parent']).objects.link(o)
        o.empty_display_type='ARROWS'
        o.empty_display_size=.58
        ref_count+=1
    o.matrix_world=matrix(ref)
    assign(o,ref)
if (work/'ss14_collision.obj').is_file():
    for o in bring('ss14_collision'):
        name=o.name.replace('_collision_','_')
        if name in objects:origin(o,objects[name]['position'])
        relocate(o,proxy)
        o['render_object']=name
        o.display_type='WIRE'
        o.color=(.06,.48,1.,1.)
# Blender colour swatches and genuine engine material IDs. Texture files
# stay in the user's installed game and are not redistributed here.
tones={'city':(.145,.152,.16),'apron':(.23,.219,.211),'deck':(.112,.119,.121),'event':(.082,.084,.086),'path':(.205,.195,.18),'gutter':(.25,.24,.21),'grit':(.325,.285,.219),'concrete':(.49,.48,.44),'concrete_dim':(.31,.316,.34),'parapet':(.65,.633,.605),'arch':(.68,.724,.764),'skid':(.027,.027,.027),'track_rubber':(.047,.048,.049)}
for m in list(bpy.data.materials):
    key=m.name.split('.')[0]
    if m.name!=key and key in bpy.data.materials:
        m.user_remap(bpy.data.materials[key])
        bpy.data.materials.remove(m)
        continue
    info=data['materials'].get(key)
    if not info:continue
    stage=info['Stages'][0]
    c=stage['baseColorFactor']
    rgb=tones.get(key[5:],c[:3])
    m.diffuse_color=(*rgb,c[3])
    m.roughness=stage.get('roughnessFactor',.72)
    m.metallic=stage.get('metallicFactor',0.)
    if key in ('rj25_venue_letters','rj25_venue_display','rj25_link_print'):
        img=bpy.data.images.load(str(work/('link_signs.png' if key=='rj25_link_print' else 'wayfinding.png')))
        img.pack()
        m.use_nodes=True
        nodes=m.node_tree.nodes
        bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        panel=nodes.new('ShaderNodeTexImage')
        panel.image=img
        panel.location=(bsdf.location.x-330,bsdf.location.y)
        m.node_tree.links.new(panel.outputs['Color'],bsdf.inputs['Base Color'])
    if key=='rj25_fan_fabric':
        # This is our own 64-colour strip, shared by the crowd. Store the
        # swatches in the blend so no external DDS decoding is needed.
        colors=data['swatches']
        img=bpy.data.images.new('ss14_jacket_palette',width=len(colors),height=4,alpha=False)
        img.colorspace_settings.name='sRGB'
        img.pixels[:]=[v/255. for c in colors for v in (*bytes.fromhex(c),255)]*4
        img.update()
        img.pack()
        m.use_nodes=True
        nodes=m.node_tree.nodes
        bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=img
        tex.interpolation='Closest'
        tex.location=(bsdf.location.x-310,bsdf.location.y)
        m.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
        nodes.active=tex
        bsdf.inputs['Roughness'].default_value=m.roughness
    m['beamng_material']=key
    m['ground_type']=info.get('groundType','')
    for tag in ['baseColorMap','normalMap','roughnessMap','opacityMap']:
        if tag in stage:m[tag]=stage[tag]
for leg in data['routes']:
    name='guide_'+leg['name']
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=.029
    c.bevel_resolution=0
    c.resolution_u=1
    l=c.splines.new('POLY')
    l.points.add(len(leg['points'])-1)
    for vertex,p in zip(l.points,leg['points']):vertex.co=(*p,1.)
    o=bpy.data.objects.new(name,c)
    lines.objects.link(o)
    o.color=(1.,.235,.016,1.)
    o.show_in_front=True
    o['kind']='Driving reference, not exported to BeamNG'
for t,(obj,meta) in enumerate(data['spawns']):
    o=bpy.data.objects.new(obj['name'],None)
    lines.objects.link(o)
    o.empty_display_size=1.22
    o.empty_display_type='SINGLE_ARROW'
    o.matrix_world=matrix(obj)@Matrix.Rotation(-math.pi/2,4,'X')
    o['description']=meta['name']
def camera(name,pos,target,fov):
    a=bpy.data.cameras.new(name)
    o=bpy.data.objects.new(name,a)
    cameras.objects.link(o)
    o.location=pos
    o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    a.angle=math.radians(fov)
    a.clip_start=.075
    a.clip_end=5900
    a.display_size=1.25
    return o
scene.camera=camera('cam_ohashi',(278.,-80.,137.),(132.,198.,21.),82.)
camera('cam_align',(-27.,13.,1230.),(-27.,13.,12.),81.)
camera('cam_start',(-207.,-447.51,10.95),(-168.,-442.14,10.24),74.)
camera('cam_lower',(-117.,-167.,68.),(-42.,6.,10.8),72.)
camera('cam_ring',(-19.,-69.,131.),(-49.,26.,10.8),76.)
camera('cam_quay',(-1.,201.2,14.1),(-19.8,209.9,12.4),73.)
camera('cam_grade',(-77.,265.,13.82),(-79.7,296.,14.75),70.)
camera('cam_finish',(149.,197.,20.1),(201.,194.,19.5),73.)
for n,loc,rot,power in [('sun',(184.,267.,780.),(.48,-.58,-.69),2.45),('fill',(-260.,30.,180.),(.39,.59,.95),.48)]:
    l=bpy.data.lights.new(n,'SUN')
    l.energy=power;l.angle=math.radians(4.)
    o=bpy.data.objects.new(n,l)
    lighting.objects.link(o)
    o.location=loc;o.rotation_euler=rot
scene.world=bpy.data.worlds.new('work_sky')
scene.world.color=(.32,.4,.51)
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
# A consistent initial orthographic working view. No default cube or scripts.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        s=area.spaces.active
        s.clip_start=.12;s.clip_end=6200.
        s.overlay.show_floor=False;s.overlay.show_axis_x=False;s.overlay.show_axis_y=False
        s.overlay.show_extras=False
        s.shading.type='SOLID'
        s.shading.light='STUDIO';s.shading.color_type='TEXTURE'
        s.shading.show_cavity=True;s.shading.cavity_type='WORLD'
        s.shading.background_type='VIEWPORT';s.shading.background_color=(.042,.052,.064)
        v=s.region_3d
        v.view_location=Vector((72.,89.,14.))
        v.view_distance=587.
        v.view_rotation=Euler((math.radians(53),0.,math.radians(-35.))).to_quaternion()
        v.view_perspective='ORTHO'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=None
visitors=[o for o in objects.values() if o['__parent']=='ss14_public' and '/rj25_fan_' in o['shapeName']]
scene['spectators_and_staff']=len(visitors)
scene['standing_spectators']=sum('/rj25_fan_stand_' in o['shapeName'] for o in visitors)
scene['seated_spectators']=sum('/rj25_fan_seat_' in o['shapeName'] for o in visitors)
scene['shared_blocks']=copies-len(visitors)
scene['native_references']=ref_count
scene['surface_objects']=len(fixed)
print('Custom meshes',len(fixed),len(originals),'placements',copies,'native empties',ref_count)
print('Faces',sum(len(o.data.polygons) for o in fixed+originals),'collision objects',len(proxy.objects))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(work/'ss14_quads.blend'),compress=True,check_existing=False)

