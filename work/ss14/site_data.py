import zipfile,os,json,collections,pathlib
from pathlib import Path
from install_ss14 import SOURCE,LEVEL,BASE_ID
b=f'levels/{LEVEL}/'
class BaseCity:
    """Read the original city from the local source archive without mounting a level."""
    def __init__(self):
        self.archive=zipfile.ZipFile(SOURCE/'mapng_city.zip')
    def namelist(self):
        return [b+n for n in self.archive.namelist()]
    def read(self,n):
        if not n.startswith(b):
            raise KeyError(n)
        data=self.archive.read(n[len(b):])
        if n.endswith(('.json','.md','.lua','.link')):
            data=data.replace(BASE_ID.encode(),LEVEL.encode())
        return data
z=BaseCity()
game=Path('../../../../../../../BeamNG.drive')
scene=b+'main/MissionGroup/level_objects/items.level.json'
fields=[json.loads(a) for a in z.read(scene).splitlines() if a.strip()]
import numpy as np
data=Path('../mapng/scratch/areas/toyota_4k')
# Exact geographic limits used by this 4096 m MapNG base.
bounds=dict(north=35.10263007686757,south=35.06570992313243,west=137.14348252782824,east=137.18839747217177)
def xy(lng,lat):
    return [(lng-bounds['west'])*4096/(bounds['east']-bounds['west'])-2048,(lat-bounds['south'])*4096/(bounds['north']-bounds['south'])-2048]
def geo(x,y):
    return [bounds['south']+(y+2048)*(bounds['north']-bounds['south'])/4096,bounds['west']+(x+2048)*(bounds['east']-bounds['west'])/4096]
def path(o):
    return np.array([xy(p['lng'],p['lat']) for p in o['geometry']])
def near(o,box=(-190,-550,210,525)):
    p=path(o)
    return len(p)>0 and (p.max(axis=0)>=box[:2]).all() and (p.min(axis=0)<=box[2:]).all()
ter=z.read(b+'art/terrains/terrain.ter')
grid=np.frombuffer(ter,offset=5,dtype='<u2',count=4096**2).reshape(4096,4096)*70./65536
def at(x,y):
    return grid[np.int32(np.rint(y))+2048,np.int32(np.rint(x))+2048]
def items(p):
    return [json.loads(a) for a in z.read(p).splitlines() if a.strip()]

