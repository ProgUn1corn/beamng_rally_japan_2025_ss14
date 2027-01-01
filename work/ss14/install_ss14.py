"""Publish loose SS14 files. Run this script alone to check the live level."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import shutil
import tempfile

PROJECT = Path(__file__).resolve().parents[2]
WORK = PROJECT / 'work'
BASE_ID = 'toyota_city_4k'
LEVEL = 'rally_japan_2025_ss14'
LIVE = PROJECT / 'levels' / LEVEL
SOURCE = WORK / 'sources'
STATE = SOURCE / 'last_build.json'


def verify(folder):
    if not __debug__:
        raise RuntimeError('Checking requires Python assertions')
    def load(name):
        return json.loads((folder / name).read_bytes())
    cfg = load('info.json')
    spawns = cfg['spawnPoints']
    assert [s['objectname'] for s in spawns] == [
        'spawn_default', 'ss14_regroup', 'ss14_service_1', 'ss14_service_2']
    for s in spawns:
        assert s['preview'] == s['objectname'] + '.jpg'
        assert (folder / s['preview']).is_file()
    assert not load('facilities/facilities.facilities.json')['gasStations']
    assert not (folder / 'gasStations').exists()
    trunk, spur = load('map.json')['segments']
    assert set(trunk['nodes']) & set(spur['nodes']) == {spur['nodes'][-1]}
    assert all(s['oneWay'] and not s['hiddenInNavi'] for s in (trunk, spur))
    route = load('quickrace/toyota_ss14.race.json')
    assert len(route['pathnodes']) == 40 and len(route['segments']) == 39
    sky = folder / 'main/MissionGroup/sky_and_sun/items.level.json'
    clock, = [o for o in map(json.loads, sky.read_bytes().splitlines()) if o['class'] == 'TimeOfDay']
    assert 0 <= clock['startTime'] <= 1
    assert (folder / 'mainLevel.lua').is_file()
    assert (folder / 'art/terrains/terrain.ter').is_file()
    print(cfg['title'], folder, 'startTime', clock['startTime'], flush=True)


def files(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob('*') if p.is_file()}


def keep_edits(previous, current, generated):
    # A direct edit wins if the generator still emits the previous version.
    # Never silently choose between two different edits to the same file.
    for name in previous.keys() | current.keys():
        if current.get(name) in (previous.get(name), generated.get(name)):
            continue
        if previous.get(name) != generated.get(name):
            raise RuntimeError('Both the level and generator changed ' + name)
        yield name


def publish(entries):
    if any((PROJECT.parent.parent / (name + '.zip')).exists() for name in (BASE_ID, LEVEL, 'beamng_' + LEVEL)):
        raise RuntimeError('Move the old level ZIP outside mods before rebuilding.')
    if LIVE.exists() and not STATE.exists():
        raise RuntimeError('Cannot identify manual edits without ' + str(STATE))
    # Stage outside levels. Keep the previous version only until the swap succeeds.
    temp = WORK / 'cache'
    temp.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=temp, prefix='build_') as tmp:
        stage = Path(tmp) / 'new'
        generated = {}
        for name, data in entries:
            rel = PurePosixPath(name).relative_to('levels/' + LEVEL)
            if '..' in rel.parts or ':' in name or '\\' in name:
                raise ValueError(name)
            if rel.suffix.lower() in ('.mp4', '.mkv', '.mp3', '.wav', '.blend', '.avi', '.obj', '.exe'):
                raise ValueError(name)
            if '/gasStations/' in name or 'eca_gastation_pumps' in name:
                raise ValueError(name)
            target = stage / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as f:
                f.write(data)
            generated[rel.as_posix()] = hashlib.sha256(data).hexdigest()
        if LIVE.exists():
            current = files(LIVE)
            previous = json.loads(STATE.read_bytes())
            edits = list(keep_edits(previous, current, generated))
            for name in edits:
                target = stage / name
                if name in current:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(LIVE / name, target)
                else:
                    target.unlink()
            print('Preserved local edits:', len(edits), flush=True)
            if previous == generated:
                verify(LIVE)
                print('Generated files unchanged.')
                return
        verify(stage)
        manifest = Path(tmp) / 'last_build.json'
        manifest.write_text(json.dumps(generated, sort_keys=True), encoding='utf8')
        LIVE.parent.mkdir(exist_ok=True)
        old = Path(tmp) / 'old'
        if LIVE.exists():
            if files(LIVE) != current:
                raise RuntimeError('Level changed during build. Run again.')
            LIVE.rename(old)
        try:
            stage.rename(LIVE)
            manifest.replace(STATE)
        except Exception:
            if not stage.exists():
                LIVE.rename(stage)
            if old.exists():
                old.rename(LIVE)
            raise
        print('Installed', len(generated), 'files in', LIVE, flush=True)


if __name__ == '__main__':
    verify(LIVE)
