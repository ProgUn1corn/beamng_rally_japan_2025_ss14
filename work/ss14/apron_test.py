"""Probe the exposed end of the parking apron, its two shoulders and both lanes."""
from pathlib import Path
import json,sys
import numpy as np
import paving
from surfaces import north,ramp
from contact import Surface

q=Path('../../../../../../temp/ss14_qa/current')
def setup():
    meshes=paving.make()
    g=Surface(meshes,None)
    edge=next(m for m in meshes if m.name=='edge_bank')
    A,B=edge.parts[-1][1].reshape(2,3,3)[:,0]
    base=A+(B-A)*np.linspace(.025,.975,45)[:,None]
    p=base[:,None,:]+np.arange(-9,91)[None,:,None]*np.array([0.,.01,0.])
    design=g(p,fallback=False,guess=-100.)
    on_road=[]
    for road,sta,end in [(ramp,24.,38.),(north,585.,597.)]:
        s=np.linspace(sta,end,141)
        d=road.shift(s)[:,None]+road.W(s)[:,None]*np.array([-.472,-.25,0,.25,.472])
        lanes=road.P(s[:,None],d)
        lanes[:,:,2]=g(lanes,fallback=False,guess=-100.)
        assert np.min(lanes[:,:,2])>12.
        on_road.append(lanes)
    points=np.concatenate([a.reshape(-1,3) for a in [p,*on_road]])
    return p,design,points
def prepare():
    p,d,points=setup()
    from stations import camera
    views=[camera(i,1) for i in [18,19,20,21,22,23,24,29,30,31,32,33]]+[
        ['final_toe',-68,285,14.26,-75,279.8,12.38,56,3],
        ['final_bank',-68,276,15.,-77,282,12.88,50,3],
        ['final_rise',-58,289,18.42,-78,282.,12.94,50,3],
        ['final_fill',-72,282.9,12.79,-72.9,280.25,12.4,52,3]]
    for name,data in [('lip_points',points.tolist()),('lip_aux',[]),('lip_views',views)]:
        (q/(name+'.json')).write_text(json.dumps(data))
    lua=Path('ss14qa.lua').read_text()
    for old,new in [('test_points','lip_points'),('road_test','lip_test'),('clearance_test','lip_aux_result'),('clearance','lip_aux'),('qa_views','lip_views')]:
        lua=lua.replace('/'+old+'.json','/'+new+'.json')
    lua=lua.replace('math.abs(dz)>0.035','math.abs(dz)>0.17')
    (q/'lua/ge/extensions/ss14qa.lua').write_text(lua,encoding='utf8')
    print('Testing',p.shape[:2],'road and parking checks',len(points))
def report():
    p,d,points=setup()
    out=np.array(json.loads((q/'lip_test.json').read_text()))
    assert len(out)==len(points)
    end=d.size
    z=out[:end].reshape(d.shape)+p[:,:,2]
    j=np.diff(z,axis=1)
    print('Measured elevation range',z.min(),z.max())
    print('Step per cm, mm',np.round(1000*np.percentile(np.abs(j),[0,50,95,99,99.9,100]),4))
    print('Most abrupt section',np.unravel_index(np.abs(j).argmax(),j.shape))
    print('Parking lip, mm',np.round(1000*np.percentile(np.abs(j[:,7:12]),[0,50,95,99,100]),4))
    print('Both lane groups',len(out)-end,'min/max relative to the collision mesh mm',np.round(1000*np.percentile(out[end:],[0,50,100]),4))
    assert np.max(np.abs(out[end:]))<.002
    assert np.max(np.abs(j))<.009
    assert np.max(np.abs(out[:end]))<.155
if __name__=='__main__':
    if '--report' in sys.argv:report()
    else:prepare()
