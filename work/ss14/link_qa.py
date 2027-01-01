"""Liaison tests for the isolated profile only. Never included in the map."""
import numpy as np
from pathlib import Path
import json,sys
from liaison import link,customer,merge
from drive import q

def test_mesh():
    import paving,route301,earthwork
    from types import SimpleNamespace
    from contact import Surface
    from fabric import Mesh
    ms=paving.make()
    route301.build(ms,Mesh('overpass'),Mesh('paint'))
    original=SimpleNamespace(h=earthwork.grid[earthwork.sy,earthwork.sx])
    return Surface(ms,original,extra=['link_river_deck','kuzumi_carriageways'])

def probes():
    top=test_mesh()
    s=link.samples(.20)
    d=np.array([-1.65,-1.22,-.82,0.,.82,1.22,1.65])
    p=np.vstack([link.P(s[:,None],d),customer.P(customer.samples(.20)[:,None],d)])
    assert np.all(top(p,guess=-50.,fallback=False)>0.)
    p[...,2]=top(p)
    (q/'link_grid.json').write_text(json.dumps(p.reshape(-1,3).round(5).tolist(),separators=(',',':')))
    file=q/'qa_views.json'
    config=json.loads(file.read_text())
    config['link']=True
    file.write_text(json.dumps(config))
    print('Liaison',round(link.L,2),round(customer.L+link.L-merge,2),'m',len(p)*len(d),'samples')

def report():
    p=np.array(json.loads((q/'link_grid.json').read_text())).reshape(-1,7,3)
    residual=np.array(json.loads((q/'link_actual.json').read_text())).reshape(-1,7)
    z=p[...,2]+residual
    print('height residual mm',np.round(np.percentile(residual,[0,5,50,95,100])*1000,3))
    print('outliers > 8mm',np.sum(abs(residual)>.008))
    for i in np.where(np.any(abs(residual)>.008,axis=1))[0][:7]:
        first=i<len(link.samples(.20))
        at=i if first else i-len(link.samples(.20))
        print('park',1 if first else 2,round(at*.2,1),p[i,3].round(4),residual[i].round(3))
    k=len(link.samples(.20))
    for name,seg in [('Park 1',z[:k]),('Park 2',z[k:])]:
        print(name,'max step / change in slope',*(round(abs(np.diff(seg,n=r,axis=0)).max(),5) for r in [1,2]))

def drive_test():
    from drive import drive,runs,setup
    top=test_mesh()
    speed=[(0.,30.),(65.,29.),(115.,23.),(178.,23.),(197.,40.),(523.,46.),
           (575.,35.),(615.,49.),(802.,58.),(1090.,56.),(1196.,44.),
           (1249.,31.),(1320.,36.),(1380.,24.),(1400.,18.),(1453.,16.)]
    if '--south' in sys.argv:
        p=np.vstack([customer.P(customer.samples(.27))[:-1],link.P(link.samples(.32,merge))])
        p[:,2]=top(p)
        speed=[(0.,24.),(65.,25.),(92.,18.),(120.,16.),(140.,28.)]+[(t-merge+customer.L,v) for t,v in speed if t>=523.]
        drive('park_two',p,speed,2.3,2.96,2.77,.88,6,60,planar=True)
    else:
        p=link.P(link.samples(.32))
        p[:,2]=top(p)
        drive('paddock_road',p,speed,2.3,2.96,2.77,.88,6,60,planar=True)
    setup()
    (q/'ss14_drive.json').write_text(json.dumps(runs,separators=(',',':')))

if __name__=='__main__':
    if '--drive' in sys.argv:drive_test()
    if '--probe' in sys.argv:probes()
    if '--report' in sys.argv:report()
