"""Prepare the ramp plot from BeamNG physics samples. No video-derived loads."""
from measured import read,q,ramp
import json
import numpy as np

def peak_gap(t,mask):
    index=np.flatnonzero(mask)
    if not len(index):return 0.
    spans=np.split(index,np.where(np.diff(index)>1)[0]+1)
    dt=np.gradient(t)
    return float(max(dt[group].sum() for group in spans))

def series(tag,video=None):
    h=read(tag)
    t=h['time'];f=h['f']
    toe=ramp.P(30.)
    i=np.argmin(np.linalg.norm(f-toe,axis=1))
    assert abs(f[i,1]-toe[1])<.46
    sel=(t>=t[i]-.86)&(t<=t[i]+1.4)
    rel=t[sel]-t[i]
    data=np.column_stack([rel,h['speed'][sel],h['pitch'][sel],h['fl'][sel]*.001,h['rl'][sel]*.001])
    impact=[]
    sample=json.loads((q/('measured_'+tag+'.json')).read_text())
    events=sample['contact']
    damage=h['dmg'][sel]
    damaged=np.flatnonzero(np.diff(damage)>1.e-6)+1
    deformations=[e for e in sample['events'] if rel[0]<=e[0]-t[i]<=rel[-1]]
    names={'ardente_bumper_F_race':'前唇','vivace_skidplate_rally_R':'后护板',
           'ardente_bumper_R_race':'后保险杠','Astral_lip_rally1':'前唇',
           'Astral_lip_rally2':'前唇','Astral_guard_F':'前护板',
           'Astral_bumper_F_rally2':'前保险杠','Astral_bumper_F_rally1':'前保险杠'}
    # The common underguard part has multiple node groups. Distinguish them.
    def part(e):
        if e[2]=='Astral_guard':
            return '后护板' if str(e[1]).startswith('rg') else '车底护板'
        return names.get(e[2],e[2])
    group={}
    for e in events:
        dt=e[0]-t[i]
        if -.86<=dt<=1.4:group.setdefault(part(e),[]).append(dt)
    step=.008 if np.median(np.diff(t))>.01 else .002
    for label,ticks in group.items():
        g=np.unique(ticks)
        for j in np.split(g,np.where(np.diff(g)>step+.0006)[0]+1):
            if len(j):impact.append([label,round(float(j[0]),5),round(float(j[-1]),5)])
    impact.sort(key=lambda row:row[1])
    active=sel&(f[:,1]>275)&(f[:,1]<306)
    what='全程' if tag.endswith(('_stage','_revision')) or tag in ('final_run','revision','field_run') else '单测'
    vehicle='Vivace'
    config='原厂 Vivace 沥青拉力配置'
    if tag.startswith('r1_'):
        vehicle='Astral Rally1'
        config='Astral 2025 Rally1 ICE 沥青预设'
    if tag.startswith('r2_'):
        vehicle='Astral Rally2'
        config='Astral Rally2 沥青均衡预设'
    if '_side' in tag:what='侧拍'
    clip=round(float(t[i]-video['start']),6) if video else None
    if video and 'hz' in video:assert clip+rel[0]>0 and clip+rel[-1]<(video['frames']-1)/video['hz']
    return dict(speed=round(float(h['speed'][i]),1),impact=impact,tag=tag,car=vehicle,config=config,what=what,
                damage=round(float(damage[-1]-damage[0]),2),events=len(deformations),
                onset=round(float(rel[damaged[0]]),4) if len(damaged) else None,
                gap=round(peak_gap(t,active&(h['rl']<2)),3),hz=round(1./np.mean(np.diff(t))),
                clip=clip,file=video.get('file','ss14_day_run.mp4') if video else None,
                rate=video.get('rate',1) if video else 1,rows=data.round(5).tolist())

def current_runs():
    results=[]
    for tag in ['revision','r1_revision','r2_revision']:
        record=q/('trial_'+tag+'_pass.json')
        if not record.is_file() or not (q/('measured_'+tag+'.json')).is_file():continue
        gates=json.loads(record.read_text())
        if len(gates)==40 and gates[-1]['target']=='COMPLETE':
            results.append(series(tag))
    return results

def results(movie):
    from pathlib import Path
    tests=[series(tag,movie if tag==movie['tag'] else None)
           for tag in (movie['tag'],'bank_79','bank_97','bank_107')]
    for car in ('r1','r2'):
        # Additional local vehicle tests are optional. No vehicle files are
        # copied into the level, the authoring scene or the comparison page.
        side=Path('sync_'+car+'_side.json')
        if side.is_file():
            meta=json.loads(side.read_text())
            if Path(meta['file']).is_file():tests.append(series(meta['tag'],meta))
        for k in ('revision','stage','bank_79','bank_97','bank_107'):
            tag=car+'_'+k
            if not (q/('measured_'+tag+'.json')).is_file():continue
            if k=='revision':
                record=q/('trial_'+tag+'_pass.json')
                if not record.is_file() or json.loads(record.read_text())[-1]['target']!='COMPLETE':continue
            if k=='stage' and not (q/('trial_'+car+'_pass.json')).is_file():continue
            tests.append(series(tag))
    for test in tests:
        if test['tag']!=movie['tag'] and not test['tag'].endswith('_revision'):
            test['what']='首版'+test['what']
            test['config']+='（首版坡脚测试）'
    return tests
if __name__=='__main__':
    from pathlib import Path
    for r in results(json.loads(Path('roof_markers.json').read_text())):
        print(r['speed'],r['hz'],r['gap'],r['impact'],np.round(np.amax(r['rows'],axis=0),2))
