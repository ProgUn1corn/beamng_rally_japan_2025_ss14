import zipfile,os,json,collections,pathlib
from pathlib import Path
b='levels/toyota_city_4k/'
class BaseCity:
    """Expose the original city after the single installed ZIP is replaced.
    The delta stores only entries superseded or removed by the course.
    """
    def __init__(self,main,delta='original_entries.delta'):
        self.archive=zipfile.ZipFile(main)
        self.delta=None
        self.names=self.archive.namelist()
        if b+'art/shapes/ss14/rj25_road_shirahama_0.dae' not in self.names:return
        self.delta=zipfile.ZipFile(delta)
        self.saved=set(self.delta.namelist())-{'_new_entries.json','_base_order.json'}
        new=set(json.loads(self.delta.read('_new_entries.json')))
        if new-set(self.names):
            raise ValueError('The installed map and replacement delta do not match')
        keep=[n for n in self.names if n not in new]
        self.names=keep+sorted(self.saved-set(keep))
        if '_base_order.json' in self.delta.namelist():
            order=json.loads(self.delta.read('_base_order.json'))
            assert set(order)==set(self.names)
            self.names=order
    def namelist(self):return self.names
    def read(self,n):
        if self.delta and n in self.saved:return self.delta.read(n)
        return self.archive.read(n)
z=BaseCity('../../../../toyota_city_4k.zip')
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

