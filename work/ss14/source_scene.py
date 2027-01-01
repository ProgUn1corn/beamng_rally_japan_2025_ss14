"""Prepare material, route and placement information for the native quad source."""
import json,numpy as np
from pathlib import Path
from surfaces import *
from fabric import key
from palette import palette
from package import OUT,spawns,b
import zipfile
def save():
    # Only our own geometry goes into the source. Native prop references
    # are retained as hidden empties with their exact resource paths.
    from people import swatches
    meta=dict(routes=[],spawns=spawns(),materials=palette(),objects={},environment={},length=float(stages3()[1][-1]),swatches=swatches)
    from skyhall import pregrid
    from liaison import link,customer
    for line,s in [(customer,customer.samples(.32)),(link,link.samples(.38)),(pregrid,pregrid.samples(.34)),*stageparts(),(bridge,bridge.samples(.32,finish,bridge.L)),(runout,runout.samples(.44))]:
        ss=s if line is summit else np.r_[s[:-1:4],s[-1]]
        q=line.P(ss,2.15 if line is bridge else 0.)
        suffix='_coast' if line is bridge and ss[0]==finish else ('_upper' if line is ramp and ss[0]>0 else '')
        meta['routes'].append(dict(name=line.name+suffix,points=q.round(6).tolist()))
    with zipfile.ZipFile(OUT) as level:
        for n in level.namelist():
            if n.startswith(b+'main/MissionGroup/ss14_') and n.endswith('/items.level.json'):
                for l in level.read(n).splitlines():
                    obj=json.loads(l)
                    section='objects' if obj['class']=='TSStatic' else 'environment'
                    meta[section][obj['name']]=obj
        # The game batches standing spectators with its forest renderer.
        # Keep the individual editable transforms in the Blender source.
        instances=json.loads(Path('ss14_instances.json').read_text())
        for o in instances:
            if o.get('physicsProp')=='anticut':
                meta['objects'][o['name']]=dict(o,collisionType='JBeam')
        standing=[o for o in instances
                  if '/rj25_fan_stand_' in o.get('shapeName','')]
        assert len(standing)==sum(len(level.read(n).splitlines()) for n in level.namelist()
            if n.startswith(b+'forest/rj25_gallery_') and n.endswith('.forest4.json'))
        for obj in standing:
            assert obj['name'] not in meta['objects']
            meta['objects'][obj['name']]=obj
    Path('source_assembly.json').write_text(json.dumps(meta,separators=(',',':')))
if __name__=='__main__':save()
