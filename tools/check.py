"""Offline checks for a clean checkout. Uses only Python's standard library."""
from collections import Counter
import csv
from pathlib import Path
import re
import struct
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'B11'


def links():
    for path in ROOT.rglob('*.md'):
        if any(s.startswith('.') and s != '.github' for s in path.relative_to(ROOT).parts):
            continue
        for ref in re.findall(r'\]\(([^)#]+)', path.read_text(encoding='utf-8')):
            if '://' in ref or ref.startswith('mailto:'):
                continue
            target = path.parent / unquote(ref)
            assert target.exists(), (path, ref)
    print('Local Markdown paths OK')


def stl_size(path):
    raw = path.read_bytes()
    triangles, = struct.unpack_from('<I', raw, 80)
    assert triangles and len(raw) == 84 + 50 * triangles, path
    coords = list(struct.iter_unpack('<12x9f2x', raw[84:]))
    dim = []
    for i in range(3):
        values = [v for tri in coords for v in tri[i::3]]
        assert abs(min(values)) < .001, (path, i, min(values))
        dim.append(max(values) - min(values))
    return dim


def objects(plate):
    with zipfile.ZipFile(plate) as archive:
        assert archive.testzip() is None
        doc = ET.fromstring(archive.read('3D/3dmodel.model'))
    assert doc.get('unit') == 'millimeter', plate
    index = {x.get('id'): x.get('name') for x in doc.findall('.//{*}object')}
    return [index[x.get('objectid')] for x in doc.findall('.//{*}item')]


def inventory():
    with (KIT / 'BOM.csv').open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.reader(stream, delimiter=';'))[1:]
    names = {r[0]: Path(r[2]).stem for r in rows}
    assert len(rows) == len(names) == 37
    assert {p.stem for p in (KIT / 'stl').glob('*.stl')} == set(names.values())
    for row in rows:
        dims = stl_size(KIT / row[2])
        assert all(abs(n - float(d)) < .002 for n, d in zip(dims, row[-3:])), row
    plates = sorted((KIT / 'plates').glob('*.3mf'))
    assert len(plates) == 6
    assert Counter(o for p in plates for o in objects(p)) == Counter(names.values())
    assert sorted(objects(KIT / 'B11_02_05.3mf')) == [names['02'], names['05']]
    print('37 STL dimensions and 6 plates agree with BOM. Upgrade includes 02 and 05.')


def package():
    with zipfile.ZipFile(KIT / 'B11_SM-X205.zip') as archive:
        assert archive.testzip() is None
        expected = {p.relative_to(KIT).as_posix() for pattern in
                    ('*.step', '*.3mf', '*.html', 'BOM.csv', 'README.md',
                     'plates/*.3mf', 'stl/*.stl', 'checks/*.txt') for p in KIT.glob(pattern)}
        assert set(archive.namelist()) == expected | {'THIRD_PARTY.md'}
        for name in archive.namelist():
            file = (ROOT if name == 'THIRD_PARTY.md' else KIT) / name
            assert archive.read(name) == file.read_bytes(), name
        print(len(archive.namelist()), 'published files match the ZIP')


if __name__ == '__main__':
    links()
    inventory()
    package()
