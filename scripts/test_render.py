import subprocess
import sys
import tempfile
import json
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET


class RenderTest(unittest.TestCase):
    def test_external_workspace(self):
        script = Path(__file__).with_name('render.py').resolve()
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            (work / 'my keys.json').write_bytes(Path('tests/keymap.json').read_bytes())
            doc = work / 'README.md'
            doc.write_text('intro\n<!-- keymap:start -->\n<!-- keymap:end -->\nnotes')
            subprocess.run([sys.executable, script, 'my keys.json'], cwd=work, check=True)
            self.assertTrue((work / 'keymap/layer-0.svg').is_file())
            self.assertTrue(doc.read_text().startswith('intro\n'))
            self.assertTrue(doc.read_text().endswith('\nnotes'))
            self.assertIn('keymap/layer-0.svg', doc.read_text())

    def test_formats(self):
        import shutil
        import struct
        if not any(shutil.which(x) for x in ('google-chrome', 'chromium', 'chromium-browser')):
            self.skipTest('Chrome required for PNG tests')
        script = Path(__file__).with_name('render.py').resolve()
        for fmt, extensions in [('png', ['png']), ('both', ['png', 'svg']), ('svg', ['svg'])]:
            with self.subTest(fmt=fmt), tempfile.TemporaryDirectory() as folder:
                work = Path(folder)
                doc = work / 'README.md'
                doc.write_text('<!-- keymap:start -->\n<!-- keymap:end -->')
                subprocess.run([sys.executable, script, '--format', fmt,
                                Path('tests/keymap.json').resolve()], cwd=work, check=True)
                self.assertEqual(sorted(p.suffix[1:] for p in (work / 'keymap').iterdir()), extensions)
                self.assertIn('layer-0.' + extensions[-1], doc.read_text())
                if 'png' in extensions:
                    png = (work / 'keymap/layer-0.png').read_bytes()
                    self.assertTrue(png.startswith(b'\x89PNG\r\n\x1a\n'))
                    self.assertEqual(struct.unpack('>II', png[16:24]), (1470, 656))

    def test_controls(self):
        import render
        data = json.loads(Path('tests/keymap.json').read_text(encoding='utf-8'))
        data['knobs'] = [dict(layer=0, ei=i, left=4+i, right=7+i) for i in (2, 0, 1)]
        tree = ET.fromstring(render.generate(data)[0])
        self.assertIn('monospace', tree.get('font-family', ''))
        for name, up, down in [('WHEEL', 'A', 'D'), ('LEFT PAD', 'B', 'E'), ('RIGHT PAD', 'C', 'F')]:
            group = tree.find(f'.//*[@data-control="{name}"]')
            assert group is not None
            if name == 'WHEEL':
                wheel = group.find('.//*[@id="roller"]')
                assert wheel is not None
                self.assertGreater(float(wheel.attrib['height']), 1.8 * float(wheel.attrib['width']))
            else:
                self.assertIsNotNone(group.find('.//*[@data-zone="tap"]'))
                self.assertEqual(len(group.findall('{*}path')), 0)
                col = 6 if name == 'LEFT PAD' else 7
                self.assertIsNotNone(tree.find(f'.//*[@data-key="0,{col}"]//*[@data-control="{name}"]'))
            if name == 'WHEEL':
                self.assertIn('rotate(15', group.attrib['transform'])
                axis, first, second = 'x', 'left', 'right'
            else:
                axis, first, second = 'y', 'up', 'down'
            positions = {t.attrib['data-direction']: float(t.attrib[axis])
                         for t in group.findall('.//*[@data-direction]')}
            self.assertLess(positions[first], 0)
            self.assertGreater(positions[second], 0)
            self.assertEqual(group.findtext(f'.//*[@data-direction="{first}"]'), up)
            self.assertEqual(group.findtext(f'.//*[@data-direction="{second}"]'), down)

    def test_launcher_labels_on_keycaps(self):
        import render
        from keycodes import LAUNCHER
        codes = list(LAUNCHER) + list(range(0x7E00, 0x7E1F))
        template = json.loads(Path('tests/keymap.json').read_text())['keymap'][0]
        positions = [tuple(part[0]) for part in render.LAYOUT['parts'] if part[0]]
        while codes:
            batch = dict(zip(positions, codes))
            del codes[:len(batch)]
            layer = [dict(k, val=batch.get((k['row'], k['col']), 1)) for k in template]
            tree = ET.fromstring(render.generate({'keymap': [layer]})[0])
            for row, col in batch:
                group = tree.find(f'.//*[@data-key="{row},{col}"]')
                assert group is not None
                visible = ''.join(t.text or '' for t in group.findall('{*}text'))
                self.assertTrue(visible.strip())
                self.assertNotIn('0x', visible)

    def test_export(self):
        import render
        data = json.loads(Path('tests/keymap.json').read_text(encoding='utf-8'))
        data['keymap'][0].reverse()
        for key in data['keymap'][0]:
            if (key['row'], key['col']) == (0,1):
                key['val'] = 2823
        data['tapHold'] = [dict(layer=0, row=3, col=4, tap=44, hold=21028)]
        for key in data['keymap'][0]:
            if (key['row'], key['col']) == (0, 0):
                key['val'] = 4
        result = render.generate(data)
        self.assertEqual(len(result), len(data['keymap']))
        for svg in result:
            tree = ET.fromstring(svg)
            self.assertEqual(len(tree.findall('.//*[@data-key]')), 51)
        self.assertIn('>A<', result[0].split('data-key="0,0"')[1].split('</g>')[0])
        self.assertIn('>Cmd+D<', result[0])
        for item in data.get('tapHold', []):
            key = str(item['row']) + ',' + str(item['col'])
            self.assertIn('data-key="' + key + '"', result[item['layer']])