"""Keep the city centre detailed. Use the existing MapNG low-detail meshes,
terrain imagery and road textures outside the outline supplied by the driver.
The outline was registered against two fixed BeamNG aerial views, not GPS.
"""
from pathlib import Path
from collections import Counter
import numpy as np
import shapely as sh
from lxml import etree as et
from site_data import z,b,items

outline=[(1541,1124),(1440,1204),(1120,1342),(817,1523),(518,1614),
    (35,1541),(-139,1461),(-494,1172),(-628,1011),(-870,544),(-961,246),
    (-970,83),(-906,-295),(-808,-610),(-724,-763),(-510,-914),(-194,-996),
    (287,-1007),(499,-976),(690,-913),(1106,-697),(1284,-566),(1512,-329),
    (1667,-98),(1838,249),(1886,440),(1874,648),(1831,777)]
core=sh.Polygon(outline)
assert core.is_valid
# Keep the whole stage and the park detailed, taper to skyline blocks
# beyond the first few streets. The old 4 km outskirts no longer ship.
core=core.intersection(sh.box(-535.,-751.,903.,793.).buffer(54.))
seam=core.buffer(42.)
blocks=core.buffer(83.)
for area in (core,seam,blocks):sh.prepare(area)
def inside(p,area=core):
    q=np.asarray(p)
    return sh.intersects_xy(area,q[...,0],q[...,1])

def vegetation(pts,tree):
    # Keep a scattering of large trees across the transition. The ground
    # cover and shadows in the city orthophoto stay at their native resolution.
    x,y=pts.T
    seed=((np.rint(x*23.).astype(np.int64)*73856093)^(np.rint(y*29.).astype(np.int64)*19349663))%100
    if not tree:return ~inside(pts,seam)
    return ~inside(pts)&(seed>=np.where(inside(pts,blocks),55,12))

def trim_roads(o,points):
    # The wide roads remain as a single static texture. Fine markings and
    # small streets end at junctions. Never clip a decal mid-intersection.
    if o.get('material')=='road_invisible':return True
    if o.get('material')=='road_asphalt_2lane' and points[:,3].max()>=6.4:return False
    if inside(points,seam).any():return False
    return not sh.intersects(seam,sh.LineString(points[:,:2]))

def detail_mask(nm,arr,pts):
    if '/tunnels/' in nm or '/gasStations/' in nm:return np.zeros(len(pts),bool)
    keep=inside(pts)
    # Give light, halo and physical mast the same decision. Likewise with
    # pairs of MapNG signal poles and their separately placed heads.
    anchor={o.get('name',''):i for i,o in enumerate(arr)}
    for i,o in enumerate(arr):
        name=o.get('name','')
        pole=name.removeprefix('lamp_glow_').removesuffix('_light')
        if name.startswith('signal_head_'):
            pole='signal_pole_'+str(int(name.rsplit('_',1)[-1])-1)
        if pole in anchor:keep[i]=keep[anchor[pole]]
    return ~keep

def near_mesh(path):
    doc=et.fromstring(z.read(path))
    for m in doc.findall('.//{*}geometry/{*}mesh'):
        p=np.fromstring(m.find('{*}source/{*}float_array').text,sep=' ').reshape(-1,3)
        if inside(p,seam).any():return True
    return False

def lite(path,kind,stats):
    doc=et.fromstring(z.read(path))
    visible=set()
    # Retain the existing textured meshes and bindings for the light
    # representation. Drop unused geometry, including the collision copy.
    for node in doc.findall('.//{*}visual_scene//{*}node'):
        geom=node.find('{*}instance_geometry')
        if geom is None:continue
        n=node.get('name','')
        use=(n.startswith('litea') if kind=='buildings' else
            n=='track_ballast' if kind=='railways' else n=='bridge_deck')
        if use:visible.add(geom.get('url')[1:])
        else:node.getparent().remove(node)
    if not visible:
        # Small single-mesh tiles already have no collision or closer tier.
        assert kind=='buildings' and not doc.findall('.//{*}geometry[@id="Colmesh-1-mesh"]')
        return None
    keep=set()
    for geo in doc.findall('.//{*}geometry'):
        if geo.get('id') in visible:keep.add(geo.get('id'));continue
        stats['removed_faces']+=sum(int(m.get('count')) for m in geo.findall('.//{*}triangles'))
        geo.getparent().remove(geo)
    assert visible==keep
    return et.tostring(doc,encoding='UTF-8',xml_declaration=True)

def simplify(o,changed,stats):
    fn=o.get('shapeName','').lstrip('/')
    kind=Path(fn).parent.name
    if kind=='power_lines':
        # Reconstruct only spans for which both poles still exist.
        return True
    if kind=='sidewalks':return not near_mesh(fn)
    if kind not in ('buildings','bridges','railways'):return False
    if inside(o['position'],blocks):return False
    slim=lite(fn,kind,stats)
    if slim:
        changed[fn]=slim
        stats['far_'+kind]+=1
    o.update(collisionType='None',decalType='None',castShadows=False,prebuildCollisionData=False)
    return False

