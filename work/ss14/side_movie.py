"""Synchronize a slow motion side camera to the local BeamNG measurements."""
import json
import sys
from pathlib import Path
import numpy as np
from measured import read,q
from roof_movie import check,encode

def stamps(tag):
    h=read(tag)
    poses=np.array(json.loads((q/('poses_'+tag+'.json')).read_text()),float)
    pos=h['p']
    # Ignore the inbound trip before the right hairpin.
    i=np.argmin(pos[:,1])
    k=np.arange(i,np.argmax(pos[:,1]))
    k=k[(pos[k,1]>251.)&(pos[k,1]<318.)]
    assert len(k)>1 and np.all(np.diff(pos[k,1])>0)
    tt=np.interp(poses[:,2],pos[k,1],h['time'][k])
    idx=np.arange(len(tt))
    step=np.median(np.diff(tt))
    print(tag,len(tt),'frames, step range in ms',np.percentile(np.diff(tt)*1000,[0,1,50,99,100]).round(4))
    print('camera speed error km/h',np.percentile(np.abs(poses[:,4]-np.interp(tt,h['time'],h['speed'])),[0,50,99,100]).round(4))
    print('captured Y range',poses[[0,-1],2].round(4))
    return poses,tt

def export(tag):
    poses,t=stamps(tag)
    dt=1./200.
    offset=np.median(t-dt*np.arange(len(t)))
    err=t-(offset+dt*np.arange(len(t)))
    print('frame clock residual ms',np.percentile(np.abs(err*1.e3),[0,50,95,99,100]).round(4))
    assert np.max(np.abs(err))<.00175
    assert poses[0,2]<258. and poses[-1,2]>311.
    assert np.min(poses[:,4])>15.
    folder=q/'screenshots'/tag
    repeat=check(folder,len(t))
    assert not len(repeat)
    file='ss14_'+tag+'.mp4'
    encode(folder,len(t),50,file)
    data=dict(tag=tag,start=round(float(offset),6),file=file,hz=200,rate=4,frames=len(t))
    index=tag.split('_')[0]+'_side'
    Path('sync_'+index+'.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':
    for key in sys.argv[1:]:export(key)

