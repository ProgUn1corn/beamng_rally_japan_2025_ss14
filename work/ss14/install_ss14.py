"""Verify a build against the live base. Install only with --install."""
from pathlib import Path
from zipfile import ZipFile
import hashlib, json, shutil, sys, os
from site_data import BaseCity,z,b

live=Path('../../../../toyota_city_4k.zip').resolve()
candidate=Path('../../../../../../temp/ss14_qa/current/mods/toyota_city_4k.zip').resolve()
delta=Path('original_entries.delta').resolve()

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(p):
    with ZipFile(p) as a:
        names=a.namelist()
        assert len(names)==len(set(names))
        assert all(n=='levels/' or n.startswith(b) and '..' not in Path(n).parts for n in names)
        assert not any(n.lower().endswith(('.mp4','.mkv','.mp3','.wav','.blend','.avi','.obj','.exe')) for n in names)
        assert a.testzip() is None
        cfg=json.loads(a.read(b+'info.json'))
        assert [s['objectname'] for s in cfg['spawnPoints']]==['spawn_default','ss14_regroup','ss14_service_1','ss14_service_2']
        assert all(b+s['preview'] in names for s in cfg['spawnPoints'])
        assert all(s['preview']==s['objectname']+'.jpg' for s in cfg['spawnPoints'])
        assert not json.loads(a.read(b+'facilities/facilities.facilities.json'))['gasStations']
        assert not any('/gasStations/' in n or 'eca_gastation_pumps' in n for n in names)
        trunk,spur=json.loads(a.read(b+'map.json'))['segments']
        assert set(trunk['nodes'])&set(spur['nodes'])=={spur['nodes'][-1]}
        assert all(s['oneWay'] and not s['hiddenInNavi'] for s in (trunk,spur))
        route=json.loads(a.read(b+'quickrace/toyota_ss14.race.json'))
        assert len(route['pathnodes'])==40 and len(route['segments'])==39
        print(cfg['title'],len(names),'files',p.stat().st_size,'bytes',flush=True)

def check():
    assert live.is_file() and live.parent.name=='mods' and candidate!=live
    before=digest(live)
    verify(candidate)
    d=Path('candidate.delta') if z.delta else delta
    rebuilt=BaseCity(candidate,d)
    assert rebuilt.delta and z.namelist()==rebuilt.namelist()
    for n in z.namelist():
        assert z.read(n)==rebuilt.read(n),n
    print('Restorable source entries',len(z.namelist()),'including',len(rebuilt.saved),'from delta',flush=True)
    rebuilt.delta.close()
    rebuilt.archive.close()
    z.archive.close()
    if z.delta:z.delta.close()
    return before,d

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Checking requires Python assertions')
    old,patch=check()
    if '--install' in sys.argv:
        incoming=live.with_suffix('.ss14_incoming')
        assert not incoming.exists()
        with incoming.open('xb') as g,candidate.open('rb') as f:
            shutil.copyfileobj(f,g,length=2**20);g.flush();os.fsync(g.fileno())
        new=digest(candidate)
        assert digest(incoming)==new
        assert digest(live)==old,'Live archive changed during validation'
        # The original is reconstructable from either city archive and
        # its matching delta. Update the delta only for a subsequent build.
        os.replace(incoming,live)
        if patch!=delta:os.replace(patch,delta)
        assert digest(live)==new
        verify(live)
        print('Installed',live,flush=True)
    else:
        print('Validation only')
