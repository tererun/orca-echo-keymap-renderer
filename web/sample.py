"""Build a public example without bundling any uploaded keymaps."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path('../scripts').resolve()))
from render import generate
rows = [
    [20,26,8,21,23,41,42,40,43,28,24,12,18,19],
    [4,22,7,9,10,53,0,0,45,11,13,14,15,51],
    [29,27,6,25,5,47,48,209,210,17,16,54,55,56],
    [225,224,226,227,44,209,0,0,0,40,21025,230,231,229],
]
layer=[dict(row=i,col=j,val=v) for i,row in enumerate(rows) for j,v in enumerate(row)]
knobs=[dict(layer=0,ei=i,left=a,right=b) for i,(a,b) in enumerate([(218,217),(336,335),(218,217)])]
svg=generate(dict(keymap=[layer],knobs=knobs))[0]
Path('public/runtime/sample.svg').write_text(svg)
for side,x in [('left',-30),('right',330)]:
    Path(f'public/runtime/{side}.svg').write_text(svg.replace('viewBox="-38 -68 735 328" width="1470" height="656"',f'viewBox="{x} -27 360 275" width="720" height="550"'))
