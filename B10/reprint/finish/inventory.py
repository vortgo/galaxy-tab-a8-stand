"""Reconcile the actual 3MF objects for B10 with the one-of-each assembly BOM."""
import csv
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

rep = Path(__file__).resolve().parents[1]
jobs = {
    '00': '../FlashStudio/B10_00_Fit_PLA1.3mf',
    '01R': 'B10_01R_Base_PLA1.3mf',
    '02G5': 'B10_02G_Post5_PLA1.3mf',
    '03G': 'economy/W4D15/B10_03G_Carriage_PLA1.3mf',
    'Mini': 'B10_Mini_17_21_020_PLA1.3mf',
    '04G': 'B10_04G_Tilt_PLA1.3mf',
    '05G': 'B10_05G_Carrier_PLA1.3mf',
    '06D': 'B10_06D_Duo_PLA12.3mf',
}
variants = {'G_Foot_key': '04', 'K_Pinion': '13', 'F6_Foot_pin': '03', '14L6_Shaft': '14'}
notes = {'04': 'Проверить наличие G', '13': 'Есть, примерена с L6'}
with (rep.parent/'BOM.csv').open(encoding='utf-8-sig', newline='') as f:
    parts = {r['№']: r for r in csv.DictReader(f, delimiter=';')}
assert len(parts) == 36 and all(v['Кол-во']=='1' for v in parts.values())
items = {}
for batch, src in jobs.items():
    with zipfile.ZipFile(rep/src) as z:
        config = ET.fromstring(z.read('Metadata/model_settings.config'))
        models = ET.fromstring(z.read('3D/3dmodel.model')).find('{*}build')
        objects = {o.get('id'): {e.get('key'): e.get('value') for e in o.findall('metadata')}
                   for o in config.findall('object')}
        for instance in models:
            obj = objects[instance.get('objectid')]
            name = obj['name']
            if batch == '00' and name not in ('G_Foot_key', 'K_Pinion'):
                continue
            if (batch, name) in (('03G', 'L6_Drive'), ('06D', '25L_Guide')):
                continue
            key = variants.get(name, name.partition('_')[0])
            assert key in parts and key not in items, (batch, key, name)
            status = 'Напечатано'
            if batch == '04G' or (batch == '05G' and key != '25'):
                status = 'Задание отправлено, сверить наличие'
            color = {'1': 'T1 чёрный', '2': 'T2 красный'}[obj['extruder']]
            items[key] = [key, parts[key]['Деталь'], batch, name, color, notes.get(key, status)]
assert items.keys() == parts.keys()
assert {k for k, v in items.items() if v[4]=='T2 красный'} == {'14','15','19'}
with (rep/'printed.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f, delimiter=';')
    writer.writerow(['№', 'Деталь', 'Набор', 'Объект в 3MF', 'PLA', 'Статус'])
    writer.writerows(items[k] for k in parts)
print(len(items), 'BOM positions, each mapped once.')
