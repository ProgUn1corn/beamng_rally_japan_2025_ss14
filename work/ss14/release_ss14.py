"""Build the player ZIP from the live level, without regenerating it."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from install_ss14 import LEVEL, LIVE, PROJECT, verify

OUTPUT = PROJECT / 'release' / f'beamng_{LEVEL}.zip'
CREDITS = {'mapng_source/LICENSE.txt', 'art/shapes/plateau/source.txt',
           'art/shapes/ss14/sources.txt'}
ASSETS = {'.json', '.dae', '.link', '.png', '.dds', '.jpg', '.ter'}
METADATA = {'mapng.json', 'mapng_probes.json', 'export_report.md'}


def include(rel: Path):
    name = rel.as_posix()
    if name in CREDITS or name == 'mainLevel.lua':
        return True
    if name in METADATA or rel.parts[0] == 'mapng_source':
        return False
    if any(part.startswith('.') or part in {'work', 'ref', 'cache', 'backup'}
           for part in rel.parts):
        return False
    return rel.suffix.lower() in ASSETS


def release():
    verify(LIVE)
    OUTPUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT.parent) as tmp:
        target = Path(tmp) / OUTPUT.name
        with ZipFile(target, 'w', ZIP_DEFLATED, compresslevel=6) as archive:
            for path in sorted(LIVE.rglob('*')):
                rel = path.relative_to(LIVE)
                if path.is_file() and include(rel):
                    if path.is_symlink() or not path.resolve().is_relative_to(LIVE.resolve()):
                        raise ValueError(path)
                    archive.write(path, f'levels/{LEVEL}/{rel.as_posix()}')
        with ZipFile(target) as archive:
            bad = archive.testzip()
            if bad is not None:
                raise ValueError(bad)
            for name in CREDITS | {'info.json', 'mainLevel.lua', 'art/terrains/terrain.ter'}:
                archive.getinfo(f'levels/{LEVEL}/{name}')
            count = len(archive.namelist())
        target.replace(OUTPUT)
    print('Packaged', count, 'files in', OUTPUT)


if __name__ == '__main__':
    release()
