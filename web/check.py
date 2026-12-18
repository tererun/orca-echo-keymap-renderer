"""Run with Playwright installed: python check.py [Launcher JSON path]."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import threading, sys, json, zipfile, struct
sys.path.insert(0, str(Path('../scripts').resolve()))
from render import generate
source = Path(sys.argv[1] if len(sys.argv)>1 else '../tests/keymap.json')
expected = generate(json.loads(source.read_text()))
assert Path('dist/index.html').is_file(), 'Run npm run build first'
class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server=ThreadingHTTPServer(('127.0.0.1',0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    p=browser.new_page(viewport={'width':1180,'height':900})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.on('console',lambda msg: print(msg.text[:200]) if msg.type=='error' else None)
    p.on('request',lambda req: errors.append(req.url) if req.url.startswith(('http:', 'https:')) and not req.url.startswith(f'http://127.0.0.1:{server.server_port}/') else None)
    p.goto(f'http://127.0.0.1:{server.server_port}/dist/')
    p.set_default_timeout(15000)
    field=p.locator('input[type=file]')
    field.set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{}'})
    p.locator('[role=alert]').wait_for()
    field.set_input_files(str(source.resolve()))
    p.locator('#filename').get_by_text(source.name,exact=True).wait_for()
    p.locator('#layer0').click()
    p.screenshot(path='desktop.png',full_page=True)
    def download(id):
        with p.expect_download() as event:p.locator('#'+id).click()
        return event.value.path()
    assert download('svg').read_text()==expected[0]
    p.locator('#layer'+str(len(expected)-1)).click()
    assert struct.unpack('>II',download('png').read_bytes()[16:24])==(1470,656)
    with zipfile.ZipFile(download('all')) as z:
        assert len(z.namelist())==2*len(expected) and z.testzip() is None
        for i,svg in enumerate(expected):
            assert z.read(f'layer-{i}.svg').decode()==svg
            assert z.read(f'layer-{i}.png').startswith(b'\x89PNG')
    p.set_viewport_size({'width':390,'height':844})
    p.locator('#layer0').click()
    p.wait_for_function("document.querySelector('#layer0').getAttribute('aria-pressed')==='true' && [...document.querySelectorAll('.halves img')].every(i=>i.naturalWidth===720)")
    p.wait_for_timeout(300)
    p.screenshot(path='mobile.png',full_page=True)
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    print('PASS',len(expected),'layers; SVG parity, PNG, ZIP, invalid input, mobile, local-only')
    browser.close()
server.shutdown()
