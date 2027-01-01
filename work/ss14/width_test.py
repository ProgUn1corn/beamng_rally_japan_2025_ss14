"""Probe the actual driving surface outward to 97 percent of half-width.
Keep deliberate hits on event equipment separate from the bare-road test.
"""
from surfaces import *
from pathlib import Path
from collections import Counter
import json
def make(w):
    tags=[];checks=[]
    for l in roads+[entry,exit,turn,roundabout]:
        s=l.samples(.34)
        if l is ramp:s=s[(s<=bank_in)|(s>=bank_out)]
        for side in (-1,1):
            for frac in [.54,.716,.821,.901,.972]:
                d=l.shift(s)+(l.edge(s,side)-l.shift(s))*frac
                if l is bridge:d=np.full_like(s,2.15+side*frac*2.09)
                if l in [entry,exit,turn,roundabout]:d=np.full_like(s,side*frac*2.43)
                p=l.P(s,d)
                r=w.surface(p)
                p[:,2]=r+1.65
                v=np.zeros((len(p),4));v[:,2]=-1;v[:,3]=3.99
                checks.extend(np.c_[p.round(5),v].tolist())
                tags.extend([[l.name,round(float(t),3),'width',round(float(d0),3),side*frac] for t,d0 in zip(s,d)])
    return checks,tags
def classify(rr,tt,pp,kind='width'):
    blocks=json.loads(Path('block_layout.json').read_text())
    arr=np.array([row[1:] for row in blocks])
    tree=cKDTree(arr[:,:2])
    take=np.where([t[2]==kind for t in tt])[0]
    if not len(take):return
    error=1.65-np.asarray(rr)[take]
    other=Counter();fail=[];seen=[];pts=[]
    for j in np.where(abs(error)>.005)[0]:
        i=take[j];x,y,z=pp[i][:3];q=np.array([x,y,z-rr[i]])
        who=None
        for k in tree.query_ball_point(q[:2],1.4):
            p=arr[k,:3];f=arr[k,3:6];width=arr[k,6]
            lat=np.array([-f[1],f[0],0]);lat/=np.linalg.norm(lat)
            along=(q-p)@f
            a=abs((q-p)@lat)
            dz=(q-p)@np.cross(f,lat)
            if a<.229 and abs(along)<(width-.012)*(.674/1.35)+.003 and -.027<dz<.739:
                expected=np.interp(a,[0,.14,.227],[.736,.46,.209]) if a>.14 else .736
                # A sloped block can also be hit on its vertical end cap.
                end=abs(abs(along)-(width-.012)*(.674/1.35))<.001
                top=abs(dz-.736)<.001 and a<=.1405
                if abs(dz-expected)<.001 or top or (end and dz<=expected+.002):
                    who='event_barriers'
                    break
        if who is None:
            fail.append((tt[i],round(float(error[j]),4),np.round(q,3).tolist()))
            pts.append(q)
        else:
            other[who]+=1;seen.append(j)
    miss=np.where(abs(error)<=.005)[0]
    print('Road '+kind,len(take),'exposed',len(miss),'max offset mm',round(abs(error[miss]).max()*1000,3),'identified',dict(other),'unclassified',len(fail))
    if fail:
        print('by section',dict(Counter(v[0][0] for v in fail)))
        for f in fail[:4]:print(f)
    Path(kind+'_exceptions.json').write_text(json.dumps(fail,indent=1))
    bare=np.delete(error,seen)
    return bare
if __name__=='__main__':
    from qa_summary import q,read
    classify(read(q/'clearance_test.json'),read('clearance_tags.json'),read(q/'clearance.json'))
