from surfaces import *
from pathlib import Path
import sys,json
q=Path('../../../../../../temp/ss14_qa/current')
def read(tag):
    o=json.loads((q/('measured_'+tag+'.json')).read_text())
    a=np.array(o['rows'],float)
    h={x:y for x,y in zip(o['head'],a.T)}
    p=a[:,1:4];f=a[:,13:16];v=a[:,4:7]
    h['pitch']=np.rad2deg(np.arcsin(h['dirZ']))
    h['speed']=3.6*np.linalg.norm(v,axis=1)
    h['roll']=np.rad2deg(np.arctan2(np.sum(a[:,10:12]*left(a[:,7:9]),axis=1),a[:,12]))
    h['total']=sum(val for k,val in h.items() if k.endswith('_load'))
    h['fl']=sum(val for k,val in h.items() if k.endswith('_load') and 'F' in k)
    h['rl']=h['total']-h['fl']
    for k in ['F','R']:
        ww=[val for n,val in h.items() if n.endswith('_wheelZ') and k in n]
        if ww:h[k+'ax']=np.mean(ww,axis=0)
    h['p'],h['f'],h['v']=p,f,v
    return h
def toe(tag,verbose=True):
    h=read(tag)
    f=h['f'];p=h['p'];a=ramp.near(f[:,:2]);b0=ramp.near(p[:,:2])
    d=np.linalg.norm(p[:,:2]-ramp(b0),axis=1)
    print(tag,'rows',len(a),'time',h['time'][-1],'s',a.min(),a.max(),'vmax',round(h['speed'].max(),2),'max damage',h['dmg'].max())
    print('wheels',[(k,np.unique(h[k]).tolist()) for k in h if '_mat' in k])
    print('m   km/h   time   pitch    Vz   Front    Rear    travelZ   max.d')
    for lo,hi in [(8,21),(23,29.4),(29.4,31.7),(31.7,35),(35,40),(40,53),(53,68),(68,74)]:
        e=(a>=lo)&(a<hi)
        if not e.any():continue
        i=np.where(e)[0][0]
        def vals(k,ratio):return '/'.join(str(round(v*ratio,2)) for v in np.percentile(h[k][e],[0,100]))
        print(lo,*(round(h[k][i],2) for k in ('speed','time')),vals('pitch',1),vals('vz',1),vals('fl',.001),vals('rl',.001),vals('Fax',1000) if 'Fax' in h else '-',round(np.max(d[e]),2))
    return h
if __name__=='__main__':
    for k in sys.argv[1:] or ['toe_moderate','toe_fast']:toe(k)

