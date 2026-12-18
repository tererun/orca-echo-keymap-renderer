"""Render the Orca echo export. Layout units are CSS pixels, angles are degrees."""
import argparse
import shutil
import subprocess
import tempfile
import json
from pathlib import Path
from html import escape
from xml.etree import ElementTree as ET

from keycodes import label

LAYOUT = json.loads(Path(__file__).with_name('layout.json').read_text())
START, END = '<!-- keymap:start -->', '<!-- keymap:end -->'


def text(x, y, value, size=10, color='#fafafa', width=40, anchor='middle', direction=''):
    size = min(size, width / max(1, len(value) * .64))
    attr = f' data-direction="{direction}"' if direction else ''
    return (f'<text x="{x}" y="{y + size * .34:g}" fill="{color}" text-anchor="{anchor}"'
            f'{attr} font-size="{size:.2f}">{escape(value)}</text>')


def control(encoders, ei, tilt=0):
    # The wheel rolls left/right. Only the pads map left/right to up/down.
    name = ('WHEEL', 'LEFT PAD', 'RIGHT PAD')[ei]
    knob = next((k for k in encoders if k['ei'] == ei), {})
    out = [f'<g data-control="{name}" transform="rotate({tilt})">']
    if ei == 0:
        out.append('<rect id="roller" x="-9" y="-19" width="18" height="38" rx="4" fill="#303030" stroke="#aaaaaa"/>')
        for x in (-5, -2, 2, 5):
            out.append(f'<path d="M{x} -16v32" stroke="#929292" stroke-width=".85"/>')
    else:
        out.append('<rect data-zone="tap" x="-19.5" y="-13" width="39" height="26" fill="#383838"/>')
    for sign, field, direction in [(-1, 'left', 'up'), (1, 'right', 'down')]:
        code = knob.get(field)
        value = label(code).replace(chr(10), ' ').replace('Wheel ', 'Scr ') if code is not None else 'N/A'
        # Solid chevrons indicate finger movement. Text is the assigned output.
        if ei == 0:
            out.append(f'<path transform="scale({sign} 1)" d="M12 -4L16 0L12 4" '
                       'fill="none" stroke="white" stroke-width="1.7"/>')
            out.append(f'<path transform="scale({sign} 1)" d="M16 5V20L14 26" '
                       'fill="none" stroke="#999999" stroke-width=".8"/>')
            out.append(text(sign*18-4, 33, value, 9.5, '#ffffff', 33, direction=field))
            continue
        shade = '#858585' if code in (0, 1) else '#d4d4d4'
        out.append(text(0, sign*28, value, 9.5, shade, 35, direction=direction))
    out.append('</g>')
    return out


def render(data, index, layer):
    values = {(k['row'], k['col']): k['val'] for k in layer}
    if len(values) != len(layer):
        raise ValueError('Duplicate matrix position')
    taps = {(k['row'], k['col']): k for k in data.get('tapHold', []) if k['layer'] == index}
    encoders = [k for k in data.get('knobs', []) if k['layer'] == index]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-38 -68 735 328" width="1470" height="656" '
           'font-family="JetBrains Mono, SFMono-Regular, Menlo, Consolas, DejaVu Sans Mono, monospace" font-weight="500">',
           f'<title>Orca echo JP · Layer {index}</title>',
           '<rect x="-38" y="-68" width="735" height="328" fill="#101010"/>',
           text(-13, -42, f'LAYER {index:02}', 16, '#ffffff', 130, 'start'),
           text(672, -42, 'ORCA ECHO / JP', 11, '#ababab', 150, 'end')]
    for path in LAYOUT['case']:
        out.append(f'<path d="{path}" fill="#171717" stroke="#626262" stroke-width=".75"/>')
    for pos, x, y, w, h, angle in LAYOUT['parts']:
        cx, cy = x + w/2, y + h/2
        if pos == [3, 5]:
            cx -= 3  # leave clearance for the longer roller
        if pos is None:
            if w > h:
                out.append(f'<g transform="translate({cx} {cy})"><circle r="29" fill="#101010" stroke="#626262"/>'
                           '<circle r="25" fill="#282828" stroke="#888888" stroke-width=".7"/>'
                           '<path d="M-18 -5 A19 19 0 0 1 -5 -18" fill="none" stroke="#a0a0a0"/></g>')
            else:
                out.append(f'<g transform="translate({cx+3} {cy-4})">')
                out.extend(control(encoders, 0, angle+90))
                out.append('</g>')
            continue
        key = tuple(pos)
        val = values[key]
        tap = taps.get(key)
        lines = [label(tap['tap']), label(tap['hold'])] if tap else label(val).splitlines()
        lines = [line.replace(chr(10), ' ') for line in lines]
        if len(lines) == 1:
            if lines[0].startswith('Mouse Btn'):
                lines = lines[0].split()
            elif lines[0].count('+') >= 2:
                mods = lines[0].split('+')
                lines = [m + '+' for m in mods[:-2]] + ['+'.join(mods[-2:])]
            elif '_' in lines[0] and len(lines[0]) > 8:
                words = lines[0].split('_')
                lines = ['']
                for word in words:
                    if len(lines[-1]) + len(word) >= 8 and len(lines) < 3:
                        lines.append('')
                    lines[-1] = (lines[-1] + ' ' + word).strip()
            elif lines[0] == 'Backspace':
                lines = ['Bksp']
        bg, fg, stroke = '#272727', '#fafafa', '#656565'
        if tap or 0x5200 <= val < 0x5300:
            bg, fg, stroke = '#efefef', '#101010', '#efefef'
        elif val in (0, 1):
            bg, fg, stroke = '#191919', '#858585', '#393939'
        if key in ((0, 6), (0, 7)):
            bg, stroke = '#1c1c1c', '#565656'
            fg = '#ffffff' if val not in (0, 1) else '#aaaaaa'
        out.append(f'<g data-key="{pos[0]},{pos[1]}" transform="translate({cx} {cy}) rotate({angle})"><title>r{pos[0]} c{pos[1]} · {val}</title>')
        out.append(f'<rect x="{-w/2+1.5}" y="{-h/2+2}" width="{w-3}" height="{h-4}" rx="3" fill="{bg}" stroke="{stroke}" stroke-width=".65"/>')
        if key in ((0, 6), (0, 7)):
            out.extend(control(encoders, key[1]-5))
        if tap:
            out.append('<path d="M-15 0H15" stroke="#b0b0b0" stroke-width=".6"/>')
        for i, line in enumerate(lines):
            size = 9 if tap and i else 14 if len(line) == 1 else 11
            gap = 19 if tap else 11 if len(lines) > 2 else 15
            out.append(text(0, (i-(len(lines)-1)/2)*gap, line, size, fg, 37))
        out.append('</g>')
    out.append('</svg>')
    return chr(10).join(out) + chr(10)


def generate(data):
    return [render(data, i, layer) for i, layer in enumerate(data['keymap'])]


def render_pngs(svgs):
    chrome = next((shutil.which(name) for name in ('google-chrome', 'chromium', 'chromium-browser')
                   if shutil.which(name)), None)
    if not chrome:
        raise RuntimeError('PNG output requires Google Chrome or Chromium on PATH')
    images = []
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp).resolve()
        for i, svg in enumerate(svgs):
            source = folder / f'layer-{i}.svg'
            source.write_text(svg, encoding='utf-8')
            target = source.with_suffix('.png')
            root = ET.fromstring(svg)
            width, height = int(root.attrib['width']), int(root.attrib['height'])
            result = subprocess.run([
                chrome, '--headless', '--disable-gpu', '--hide-scrollbars',
                '--no-first-run', '--disable-background-networking', '--force-device-scale-factor=1',
                f'--user-data-dir={folder / "profile"}', f'--window-size={width},{height}',
                f'--screenshot={target}', source.as_uri()
            ], capture_output=True, timeout=45)
            if result.returncode or not target.exists():
                raise RuntimeError(result.stderr.decode(errors='replace')[-1200:])
            image = target.read_bytes()
            if (not image.startswith(b'\x89PNG\r\n\x1a\n') or
                    image[16:24] != width.to_bytes(4, 'big') + height.to_bytes(4, 'big')):
                raise RuntimeError(f'Invalid PNG for layer {i}')
            images.append(image)
    return images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path, help='Orca echo Launcher JSON')
    parser.add_argument('--format', choices=('svg', 'png', 'both'), default='svg')
    args = parser.parse_args()
    extension = 'png' if args.format == 'png' else 'svg'
    data = json.loads(args.config.read_text(encoding='utf-8'))
    if data.get('id', 875824269) != 875824269:
        parser.error('Unsupported keyboard: expected Orca echo JP (875824269)')
    workspace = Path.cwd()
    svgs = generate(data)
    readme = workspace / 'README.md'
    doc = readme.read_text(encoding='utf-8')
    if not svgs or doc.count(START) != 1 or doc.count(END) != 1 or doc.index(END) < doc.index(START):
        raise ValueError('Check layers and README markers')
    blocks = []
    for i, svg in enumerate(svgs):
        ET.fromstring(svg)
        image = f'![Orca echo Layer {i}](keymap/layer-{i}.{extension})'
        if i and all(k['val'] in (0, 1) for k in data['keymap'][i]) and not any(
                k['layer'] == i and max(k['left'], k['right']) > 1 for k in data.get('knobs', [])):
            image = f'<details><summary>Layer {i}</summary>\n\n{image}\n\n</details>'
        blocks.append(image)
    images = render_pngs(svgs) if args.format != 'svg' else []
    output = workspace / 'keymap'
    output.mkdir(exist_ok=True)
    if args.format != 'png':
        for i, svg in enumerate(svgs):
            (output / f'layer-{i}.svg').write_text(svg, encoding='utf-8')
    for i, image in enumerate(images):
        (output / f'layer-{i}.png').write_bytes(image)
    section = '\n\n'.join([START, *blocks, END])
    readme.write_text(doc.split(START)[0] + section + doc.split(END)[1], encoding='utf-8')


if __name__ == '__main__':
    main()