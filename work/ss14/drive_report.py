"""Extract only the measurements used for checking the drive and the ramp."""
from measured import *
from test_trial import detect,get
from collections import Counter
def stage(tag,show=True):
    f=q/('measured_'+tag+'.json')
    h=read(tag);o=json.loads(f.read_text())
    xy=inv(h['p'][:,:2])-np.array(hub);r=np.linalg.norm(xy,axis=1)
    i=(r<10)&(h['p'][:,2]<14.)
    phi=np.rad2deg(np.unwrap(np.arctan2(xy[i,1],xy[i,0])))
    t=h['time'];s=h['speed']
    gates,miss=detect(h['p'],get())
    print(tag,'end time, XYZ',round(t[-1],2),h['p'][-1].round(3),'ordered checks',len(gates),'missed',miss)
    if i.any():print('drum entry, exit, sweep',np.round([phi[0],phi[-1],phi[-1]-phi[0]],1),'closest radius',round(r[i].min(),2))
    print('Vmax',round(s.max(),2),'reverse samples',sum(h['gear']<0),'frames',len(t),'deformed or broken',len(o['events']))
    print('contacts',len(o['contact']), Counter((k[2] for k in o['contact'])).most_common(6))
    if o['contact']:print('first and last',o['contact'][0],o['contact'][-1])
    if gates:
        for name,ix in gates:
            if show and (name in ('Route 301','Enter oval','Oval west','Exit oval','Under Toyota Ohashi','Leave drum','North hairpin','Pier hairpin','Ramp foot','Upper road','Flying finish')):print(name,round(t[ix],1),round(s[ix],1))
    j=np.argmin(np.linalg.norm(h['f'][:,:2]-ramp(30.),axis=1))
    print('Speed at ramp',round(s[j],1),'km/h')
    return h
if __name__=='__main__':
    for n in sys.argv[1:] or ['stage']:stage(n)

