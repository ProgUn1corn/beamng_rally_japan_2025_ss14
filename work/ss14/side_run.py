"""Film a physical approach from under Toyota Ohashi in the isolated game."""
from drive import *
import argparse,re


def route(name):
    # Use the same road and steering line as the timed attempt. Begin before
    # the right hairpin and brake only when approaching the top of the bank.
    event_run()
    raw=runs.pop()
    pts=np.array([[a['x'],a['y'],a['z']] for a in raw['path']])
    a=np.argmin(np.linalg.norm(pts-north.P(570.),axis=1))
    b=np.argmin(np.linalg.norm(pts-ramp.P(81.),axis=1))
    assert a<b
    p=pts[a:b+1]
    def limits(s):
        return np.where(s>dist(p)[-1]-97.,14.6,7.55)
    drive(name,p,[(0,92.),(85.,92.),(144.,97.),(200.,97.)],6.65,7.5,limits,.86,5,200,planar=True)
    return runs.pop()

def prep(name,ss,limit,eye,fov):
    assert re.fullmatch('[a-z0-9_]+',name)
    assert not (q/('measured_'+name+'.json')).exists()
    assert not (q/'screenshots'/name).exists()
    c=route(name)
    assert not c['externalForce']
    c.update({'from':256.,'to':315.,'hz':200,'ss':ss,'eye':eye,'fov':fov,'limit':limit})
    setup()
    shutil.copyfile('ss14side.lua',q/'lua/ge/extensions/ss14qa.lua')
    (q/'ss14_drive.json').write_text(json.dumps([c],separators=(',',':')))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--ss',type=int,default=4)
    p.add_argument('--limit',type=int,default=900)
    p.add_argument('--eye',nargs=3,type=float,default=[-60.6,283.5,13.79])
    p.add_argument('--fov',type=float,default=15.6)
    prep(**vars(p.parse_args()))

