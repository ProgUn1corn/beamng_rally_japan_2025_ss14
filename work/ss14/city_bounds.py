"""A native 2048 square, at the original 1 m pitch. All stage, level-object
and gameplay coordinates remain in the source city's metric frame.
"""
from site_data import z,b,geo,items
from fabric import uid
import numpy as np, cv2 as cv, struct,json
from pathlib import Path
from functools import lru_cache
from lxml import etree as et

SIZE=2048
W,S=-768,-1024
E,N=W+SIZE,S+SIZE
def inside(x,y,r=0.):
    return (x>=W+r)&(x<E-r)&(y>=S+r)&(y<N-r)
def keep(o,r=0.):
    return inside(*o.get('position', [0.,0.])[:2],r)
def clip(o):
    # Clip independent pieces rather than joining unrelated boundary points.
    pts=np.array(o['nodes'])
    if len(pts)<2:return []
    good=inside(*pts[:,:2].T,2.5)
    if good.all():return [o]
    if not good.any():return []
    out=[]
    for i in np.split(np.flatnonzero(good),np.where(np.diff(np.flatnonzero(good))>1)[0]+1):
        if len(i)<2:continue
        entry=o.copy()
        entry['nodes']=[o['nodes'][j] for j in i]
        entry['position']=entry['nodes'][0][:3]
        if out:
            entry['name']=o['name']+'_town_'+str(i[0])
            entry['persistentId']=uid(entry['name'])
        out.append(entry)
    return out
def water(seq):
    for o in seq:
        if o['class']=='River':yield from clip(o)
        elif o['class']=='WaterPlane' or keep(o,max(o.get('scale',[0.,0.])[:2])*.5):yield o
def stays(o):
    path=o.get('shapeName','').lstrip('/')
    kind=Path(path).parent.name
    if kind=='sidewalks':
        root=et.fromstring(z.read(path))
        p=[np.fromstring(m.find('{*}source/{*}float_array').text,sep=' ').reshape(-1,3) for m in root.findall('.//{*}geometry/{*}mesh')]
        return inside(*np.vstack(p)[:,:2].T,1.).all()
    if kind in ('bridges','railways'):
        if not keep(o):return False
        if keep(o,195.):return True
        doc=et.fromstring(z.read(path))
        for m in doc.findall('.//{*}geometry/{*}mesh'):
            p=np.fromstring(m.find('{*}source/{*}float_array').text,sep=' ').reshape(-1,3)
            if not inside(*(p+o['position'])[:,:2].T,1.3).all():return False
    return keep(o,1.)
def terrain(changed,info,serialize):
    src=b+'art/terrains/terrain'
    data=changed[src+'.ter']
    assert data[:5]==struct.pack('<BI',9,4096)
    y=slice(S+2048,N+2048);x=slice(W+2048,E+2048)
    def read(t,offset):
        return np.frombuffer(data,dtype=t,count=4096**2,offset=offset).reshape(4096,4096)[y,x].copy()
    height=read('<u2',5);layer=read('u1',5+2*4096**2)
    tail=data[5+3*4096**2:]
    assert len(tail)==105 and layer.shape==(SIZE,SIZE)
    changed[src+'.ter']=struct.pack('<BI',9,SIZE)+height.tobytes()+layer.tobytes()+tail
    img=cv.imdecode(np.frombuffer(changed[src+'.png'],np.uint8),cv.IMREAD_UNCHANGED)
    assert img.shape[:2]==(4096,4096)
    def png(d):return cv.imencode('.png',d,[cv.IMWRITE_PNG_COMPRESSION,3])[1].tobytes()
    changed[src+'.png']=png(img[::-1][y,x][::-1])
    changed[src+'.terrainheightmap.png']=png(height[::-1])
    palette=b+'art/terrains/main.materials.json'
    mats=json.loads(z.read(palette))
    for item in mats.values():
        if item.get('class')=='TerrainMaterialTextureSet':
            item['baseTexSize']=[SIZE,SIZE]
        for k,v in item.items():
            if v==4096 and (k.endswith('BaseTexSize') or k=='diffuseSize'):item[k]=SIZE
    changed[palette]=serialize(mats)
    for name in ('ao','nm','r'):
        fn=b+'art/terrains/shared_'+name+'.png'
        image=cv.imdecode(np.frombuffer(z.read(fn),np.uint8),cv.IMREAD_UNCHANGED)
        changed[fn]=png(image[::-1][y,x][::-1])
    facility=b+'facilities/facilities.facilities.json'
    fuel=json.loads(z.read(facility))
    fuel['gasStations']=[]
    changed[facility]=serialize(fuel)
    file=b+'terrain.terrain.json'
    meta=json.loads(z.read(file))
    meta.update(size=SIZE,heightMapSize=SIZE**2,layerMapSize=SIZE**2)
    changed[file]=serialize(meta)
    info.update(size=[SIZE,SIZE],minimap=[dict(file='art/terrains/terrain.png',size=[SIZE,SIZE],offset=[W,N])])
    # Keep the metadata useful for subsequent map work.
    south,west=geo(W,S);north,east=geo(E,N)
    bounds=dict(west=west,north=north,east=east,south=south)
    lat,lng=geo((W+E)/2.,(S+N)/2.)
    cfg=json.loads(z.read(b+'mapng.json'))
    cfg.update(bounds=bounds,center=dict(lat=lat,lng=lng),resolution=SIZE,sizeMeters=SIZE,worldOrigin=[W,S])
    changed[b+'mapng.json']=serialize(cfg)
    loc=json.loads(z.read(b+'city.sites.json'))
    loc['parkingSpots']=[p for p in loc['parkingSpots'] if inside(*p['pos'][:2],5.)
        and not (-410<p['pos'][0]<760 and -608<p['pos'][1]<652)]
    changed[b+'city.sites.json']=json.dumps(loc,separators=(',',':')).encode()
    probes=json.loads(z.read(b+'mapng_probes.json'))
    probes.update(geo=dict(bounds=bounds,worldSize=SIZE,worldOrigin=[W,S]))
    probes['probes']=[p for p in probes['probes'] if inside(p['x'],p['y'])]
    changed[b+'mapng_probes.json']=json.dumps(probes,separators=(',',':')).encode()
    print('Native city',SIZE,'bounds',W,S,E,N,'holes',int((layer==255).sum()),flush=True)

