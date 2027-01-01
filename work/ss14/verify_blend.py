"""Check the saved Blender file independently of the in-memory generator."""
from pathlib import Path
import bpy, json, math
from mathutils import Vector
root=Path.cwd()
bpy.ops.wm.open_mainfile(filepath=str(root/'ss14_quads.blend'), load_ui=False)
scene=bpy.context.scene
d=json.loads((root/'source_assembly.json').read_text())
assert abs(scene['reference_length_m']-d['length'])<1e-4
seen=set()
counts={'collision':0,'visible':0}
short=[]
for o in scene.objects:
    if o.type!='MESH' or o.data in seen:continue
    seen.add(o.data)
    role='collision' if o.name.startswith('rj25_collision_') else 'visible'
    counts[role]+=len(o.data.polygons)
    if not o.data.uv_layers:short.append((o.name,'uv'))
    for m in o.data.materials:
        if not m or not m.get('beamng_material') or '.' in m.name:
            short.append((o.name,getattr(m,'name','None')))
    if any(len(f.vertices)!=4 or f.area<=.000000001 for f in o.data.polygons):short.append((o.name,'invalid face'))
    if o.data.validate(verbose=False):short.append((o.name,'invalid mesh'))
print('Blender verification',len(seen),'meshes:',counts,'issues',len(short),short[:10],flush=True)
assert not short
o=scene.objects['rj25_road_shirahama_0']
assert (o.matrix_world@o.data.vertices[0].co-Vector((-243.472501,-450.330294,9.094239))).length<.001
for n in ('05_reference_lines','06_installed_asset_positions','07_collision_proxies','08_shared_mesh_sources'):
    assert bpy.data.collections[n].hide_viewport and bpy.data.collections[n].hide_render
assert not bpy.data.texts
assert scene['night_sources']>=110 and scene['bridge_ambiences']==2
assert scene['spectators_and_staff']==len([r for r in d['objects'].values() if r['name'].startswith('rj25_visitor_')])>0
assert len(d['spawns'])==4
atlas=bpy.data.images['ss14_jacket_palette']
assert atlas.packed_file and tuple(atlas.size)==(len(d['swatches']),4)
assert len(set(round(255*v) for v in list(atlas.pixels)[0:256:4]))>20
group=bpy.data.collections['ss14_audience']
assert len(group.all_objects)==scene['spectators_and_staff']
assert scene['standing_spectators']>scene['seated_spectators']>0
print('Crowd',scene['standing_spectators'],'standing,',scene['seated_spectators'],'seated,',len(group.children),'groups')
for group in ('11_night_fixtures','12_bridge_acoustics'):
    assert bpy.data.collections[group].hide_render and bpy.data.collections[group].hide_viewport
for name in ('rj25_ohashi_rib_west','rj25_ohashi_rib_east'):
    mesh=scene.objects[name].data
    print(name,len(mesh.polygons),'smooth',sum(p.use_smooth for p in mesh.polygons),'custom normals',mesh.has_custom_normals)
    assert len(mesh.polygons)==5092 and mesh.has_custom_normals
print('Night and reverb',scene['night_sources'],scene['bridge_ambiences'])
print('Geometry, materials, units and references passed',len(bpy.data.materials),scene['shared_blocks'],scene['native_references'])

