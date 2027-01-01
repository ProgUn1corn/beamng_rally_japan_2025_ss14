"""Walk a reference trajectory through the exported gate planes; also test two shortcuts."""
from trial import *
def detect(points,route):
    # A gate plane can be crossed between samples. BeamNG tests wheel centres.
    mark=0;crossings=[]
    for node in route['pathnodes'][1:]:
        q=points[mark:]-node['pos']
        h=q@node['normal']
        idx=np.flatnonzero((h[:-1]<0)&(h[1:]>=0)&(np.linalg.norm(q[:-1],axis=1)<node['radius']))
        if not len(idx):return crossings,node['name']
        mark+=int(idx[0])+1
        crossings.append((node['name'],mark))
    return crossings,None
def check():
    p,s,labels=stages3()
    race=get()
    sp=np.vstack([a['pos'] for a in race['pathnodes']])
    paths=[('nominal',p),('skip oval',p[labels!='oval'])]
    donut=np.where(labels=='donut')[0]
    remove=np.where((roundabout.samples(.35)>roundabout.S[8])&(roundabout.samples(.35)<roundabout.S[28]))[0]
    paths.append(('skip one circle',np.delete(p,donut[remove],axis=0)))
    for tag,pts in paths:
        gates,missing=detect(pts,race)
        print(tag,len(gates),'missed',missing)
        assert (tag=='nominal')==(missing is None)
    return gates
if __name__=='__main__':
    import sys
    check()
    from measured import read
    for name in sys.argv[1:]:
        h=read(name)
        c,miss=detect(h['p'],get())
        print('recorded',name,'gates',len(c),'missed',miss)
        for g,i in c:print(g,round(h['time'][i],2),round(h['speed'][i],1))

