"""Optional BeamNG Time Trial. The ordered gates distinguish the two uses of
the oval merge and the three half-turns around the drum under Toyota Ohashi.
The race file uses the native timing and recovery system.
"""
from surfaces import *
from scipy.spatial.transform import Rotation
import json
def num(v):return np.asarray(v).round(7).tolist()
def frame(l,s,d):
    y=unit(l.P(s+.03,d)-l.P(s-.03,d))
    z=unit(np.cross(y,l.P(s,d+.03)-l.P(s,d-.03)))
    x=unit(np.cross(y,z))
    return np.stack((x,y,z))
def get():
    nodes=[];positions=[]
    def start_slot(l,s,d,name):
        rot=frame(l,s,d)
        p=l.P(s,d)+[0.,0.,.112]
        id=1+len(positions)
        # Torque convention. Stored q acts on a vector as inverse(q) v q.
        positions.append(dict(oldId=id,name=name,group='recovery' if positions else 'start',pos=num(p),rot=num(Rotation.from_matrix(rot).as_quat())))
        return id
    start_slot(main,start-start_slot_offset,start_lane,'Sky Hall start')
    def check(name,p,n,r,split=False,show=True,slot=-1):
        nodes.append(dict(mode='manual',name=name,pos=num(p),normal=num(unit(n)),radius=round(float(r),4),navRadiusScale=1.,oldId=101+len(nodes),visible=show,useAsSplit=split,recovery=slot,reverseRecovery=-1,sidePadding=[0,0]))
    def gate(l,s,name,split=False,recover=False,show=True,d=0,r=None):
        p=l.P(s,d)
        slot=start_slot(l,s+2.,d,'Recovery '+name) if recover else -1
        check(name,p,frame(l,s,d)[1],r if r else .5*l.W(s)+.54,split,show,slot)
    gate(main,start,'Sky Hall',d=.15)
    gate(main,144.,'School curve')
    gate(main,243.,'South hairpin')
    gate(main,334.,'Levee',recover=True,show=False)
    gate(main,491.,'Keep left')
    gate(main,622.,'Route 301',True,True)
    gate(main,740.,'Shirahama climb',show=False)
    gate(main,820.,'Park gate')
    gate(main,909.,'Descent',False,True,False)
    gate(main,970.,'South paddock')
    gate(main,1042.,'Service road',show=False)
    gate(main,1146.,'Court approach',r=4.12)
    gate(entry,25.5,'Enter oval',True)
    gate(ring,51.,'Oval north')
    gate(ring,153.,'Oval west',False,True)
    gate(ring,246.,'Oval south')
    gate(ring,292.,'Return to junction',show=False)
    gate(exit,31.,'Exit oval',True)
    gate(river,75.,'Riverside',recover=True)
    gate(roundabout,33.,'Under Toyota Ohashi',d=.2,r=3.75)
    # A point at 0 degrees is east of the drum. Give each pass a new id.
    # The physical island lies between the opposite checkpoint planes.
    for i,(deg,title) in enumerate([(180,'West 1'),(270,'South 1'),(360,'Return east'),(450,'North'),(540,'West 2'),(630,'South 2')]):
        a=np.deg2rad(float(deg))
        p=br(hub[0]+5.92*cos(a),hub[1]+5.92*sin(a))
        check('Drum '+title,np.r_[p,base_z(p)],np.r_[bn*cos(a)-bd*sin(a),0.],4.84)
    gate(roundabout,142.,'Leave drum',True,r=3.86)
    gate(north,65.,'North riverside',recover=True)
    gate(north,203.,'Baseball grounds',show=False)
    gate(north,289.,'Boundary road')
    gate(north,371.,'North hairpin',True,True)
    gate(north,523.,'Dogleg')
    gate(north,603.,'Southbound',show=False)
    gate(turn,turn.near(br(return_hub[0],return_hub[1]-8.5)),'Pier hairpin',r=5.33)
    gate(ramp,18.,'Ramp foot',True)
    gate(ramp,69.,'Ramp crest',show=False)
    gate(ramp,132.,'Upper road',recover=True)
    gate(bridge,34.,'Toyota Ohashi',True,True,d=2.19,r=2.75)
    gate(bridge,151.,'West arch',d=2.19,r=2.75,show=False)
    gate(bridge,finish,'Flying finish',True,d=2.16,r=2.78)
    legs=[dict(name=a['name']+' to '+b['name'],oldId=301+i,mode='waypoint',to=b['oldId'],capsules=[],**{'from':a['oldId']}) for i,(a,b) in enumerate(zip(nodes,nodes[1:]))]
    c=dict(allowRollingStart=False,branching=False,closed=False,reversible=False)
    return dict(name='SS14  Toyota City SSS',authors='ProgUn1corn',description='From Sky Hall, take one counterclockwise lap of the oval. Under the bridge, turn counterclockwise around the drums one and a half times. Return via the ramp and finish in the left lane on Toyota Ohashi.',difficulty=57,classification=c,defaultLaps=1,defaultStartPosition=1,hideMission=False,ignoreAsMission=True,reverseStartPosition=-1,rollingReverseStartPosition=-1,rollingStartPosition=-1,startPositions=positions,startNode=nodes[0]['oldId'],endNode=nodes[-1]['oldId'],pathnodes=nodes,segments=legs,pacenotes=[],forwardPrefabs=[],reversePrefabs=[],prefabs=[])
if __name__=='__main__':
    race=get()
    print(len(race['pathnodes']),'gates',race['startPositions'][0])
    print(race['pathnodes'][0])
    print(race['pathnodes'][-1])

