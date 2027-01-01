from surfaces import *
from pathlib import Path
import json
def driving(name,l,s,d=0,sign=1,e=23,h=1.39,fov=59,looking=None):
    p=l.P(s,d)+[0,0,h]
    dest=l.P(np.clip(s+sign*e,0,l.L),d)+[0,0,h-.34] if looking is None else looking
    return [name,*np.round(p,4),*np.round(dest,4),fov]
def write(name,items):
    Path(name+'.json').write_text(json.dumps(items,indent=1))
if __name__=='__main__':
    v=[driving('pr_'+str(s),main,s,d,e=e) for s,d,e in [(4,1.43,15),(30,1.43,18),(41,1.39,22),(74,1.19,25),(151,.8,27),(216,1.,23),(265,1.65,25),(424,1.35,39),(544,1.37,43),(611,.32,29),(648,1.51,29),(687,1.22,25),(775,1.38,23),(806,.72,17),(903,.28,25),(1124,.37,25)]]
    v.extend([driving('pr_cr',main,820,-1.39,sign=-1,e=19),driving('pr_bank',ramp,19,e=25),driving('pr_crest',ramp,62,e=23),driving('pr_up',ramp,136,1.36),driving('pr_l',ramp,190,1.38,e=19),driving('pr_west',bridge,56,2.15),driving('pr_yellow',bridge,151,2.15),driving('pr_ff',bridge,261.,2.15),driving('pr_ff2',bridge,266.,2.15),driving('pr_50',bridge,291.,2.15),driving('pr_tc',bridge,452.,2.15),driving('pr_canopy',bridge,469.,2.15,e=12,looking=bridge.P(469.,7.)+[0,0,1.4]),['pr_barrel',-10,213,13.47,-20.,209.44,12.28,48],['pr_turn',-72,224,13.73,-79,213,13.,53],['pr_fork',-116,7,33,-125,-6,15,62],['pr_hatch',-83,-355,42,-105,-328,16,58]])
    write('props_views',v)

