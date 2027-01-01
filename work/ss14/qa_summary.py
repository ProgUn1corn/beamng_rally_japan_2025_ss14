from pathlib import Path
import json,numpy as np,collections
from itertools import groupby
q=Path('../../../../../../temp/ss14_qa/current')
def read(path):return json.loads(Path(path).read_text())
def analyze():
    r=np.array(read(q/'road_test.json'))
    t=read('ray_labels.json');p=read(q/'test_points.json')
    print('road',len(r),'absolute error in mm',np.percentile(abs(r)*1000,[50,95,99,100]).round(3))
    for i in np.flatnonzero(abs(r)>.014)[:12]:print(t[i],p[i],round(r[i],4))
    rr=np.array(read(q/'clearance_test.json'))
    tt=read('clearance_tags.json');pp=read(q/'clearance.json')
    assert len(rr)==len(tt)==len(pp)
    from width_test import classify
    classify(rr,tt,pp)
    classify(rr,tt,pp,'verge')
    bad=collections.defaultdict(list);counts=collections.Counter()
    for k,(tag,len0,x) in enumerate(zip(tt,rr,pp)):
        if tag[2]=='verge':continue
        if tag[2] in ('kerb','pad'):
            kind=tag[2]
            counts[kind]+=1
            if abs(len0-.32)>.003:bad[kind].append((tag,round(len0-.32,5)))
            continue
        if tag[2]=='pipe':
            kind=tag[2]
            counts[kind]+=1
            expected=.95
            if abs(len0-expected)>.004:bad[kind].append((tag,round(len0-expected,5)))
            continue
        if tag[2]=='join':
            counts['join']+=1
            if abs(len0-1.65)>.004:bad['join'].append((tag,round(len0-1.65,5)))
            continue
        if tag[2]=='width':continue
        if tag[2] in ('carriageway','highway_roof'):
            typ=tag[2];counts[typ]+=1
            if abs(len0-1.65)>.004 if typ=='carriageway' else len0<3.979:bad[typ].append((tag,round(len0,5)))
            continue
        if tag[2] in ('portal','passage'):
            typ=tag[2];counts[typ]+=1
            if (abs(len0-1.65)>.023 if typ=='passage' else len0<4.03):
                bad[typ].append((tag,round(len0,4)))
            continue
        if tag[2]=='water':
            counts['water']+=1
            if abs(len0-.48)>.113:bad['water'].append((tag,round(len0,3)))
        elif tag[2] in ('runout','edge','sky','inbound','inbound_roof','inbound_side'):
            typ=tag[2];counts[typ]+=1
            if (abs(len0-1.65)>.015 if typ in ('inbound','runout') else len0<x[-1]-.0001):bad[typ].append((tag,round(len0,4)))
        elif tag[2] in ['fixed','roof']:
            print(tag,round(len0,3))
        else:
            typ='lateral' if tag[2] else 'vertical'
            counts[typ]+=1
            if len0<x[-1]-.0001:bad[typ].append((tag,round(len0,3)))
    headroom=[float(h) for a,h in zip(tt,rr) if a[2]=='portal']
    if headroom:print('Minimum opening m',round(min(headroom)+.1,3))
    seam=[(tag[1],1.65-float(height)) for tag,height in zip(tt,rr) if tag[2]=='join']
    if seam:
        k=np.array(seam).reshape(-1,6,2)[:,:,1]
        print('terminal join offset mm',np.round(np.array([k.min(),k.max(),np.max(abs(k[:,2]-k[:,1]))])*1000,3))
    for typ,val in counts.items():
        print(typ,val,'exceptions',len(bad[typ]))
        for e in bad[typ][:12]:print(e[0],e[1])
if __name__=='__main__':analyze()
