"""Run the real local API and browser against a fake Chat Completions provider."""
import json
import os
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import URLError
from walkthrough import ROOT, FAKE_SR, sync_playwright

calls = []
class Provider(BaseHTTPRequestHandler):
    def do_POST(self):
        assert self.path == '/v1/chat/completions'
        assert self.headers['Authorization'] == 'Bearer test-secret'
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        calls.append(json.loads(body['messages'][1]['content']))
        ingredients = ['potatoes', 'butter', 'dill']
        if len(calls) == 1:
            ingredients.append('salmon')
        recipe = dict(name='Dill potatoes', mins=25, lvl=1, serves=1,
                      ings=[dict(name=n, qty='1') for n in ingredients],
                      steps=[dict(b='Wash potatoes.'), dict(b='Chop the dill.')])
        data = json.dumps(dict(choices=[dict(message=dict(content=json.dumps(recipe)))]))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(data.encode())

with ThreadingHTTPServer(('127.0.0.1',0),Provider) as mock:
    threading.Thread(target=mock.serve_forever,daemon=True).start()
    url = 'http://127.0.0.1:18761'
    env = dict(os.environ,PORT='18761',LLM_API_KEY='test-secret',
               LLM_BASE_URL=f'http://127.0.0.1:{mock.server_port}/v1')
    server = subprocess.Popen(['node','server.mjs'],cwd=ROOT,env=env)
    try:
        for _ in range(50):
            try:
                assert json.load(urlopen(url+'/api/recipe')) == {'enabled': True}
                break
            except URLError:
                time.sleep(.1)
        assert server.poll() is None
        with sync_playwright() as p:
            b = p.chromium.launch(channel=os.getenv('BROWSER_CHANNEL'))
            page = b.new_page()
            page.set_default_timeout(6000)
            page.route('**/fonts.googleapis.com/**',lambda r:r.abort())
            page.add_init_script(FAKE_SR)
            page.goto(url)
            page.wait_for_selector('#tAI b:text("On")')
            page.click('#tVoice')
            page.click('[data-c="0"]')
            for food in ('potato','rice','butter','dill'):
                page.click(f'[data-cat="{food}"]')
            assert page.locator('#ch').get_by_text('Suggest a recipe now').is_visible()
            page.locator('#ch button').filter(has_text="Set time and difficulty").click()
            assert page.evaluate('__cheffy.S.state') == 'time' and not calls
            page.click('[data-c="2"]')
            page.click('[data-c="1"]')
            page.wait_for_selector('text=No matching recipe yet')
            assert page.locator('[data-pick]').count()==0
            assert calls == [dict(ingredients=['potatoes','rice','butter','dill'],minutes=45,level=2)]
            assert page.locator('#ch').get_by_text('Try AI recipe').is_visible()
            page.click('text=Change time or level')
            page.click('[data-c="2"]')
            page.click('[data-c="1"]')
            page.wait_for_selector('[data-pick="ai"]')
            assert page.locator('[data-pick]').count()==1
            page.click('#mic')
            page.wait_for_function('__sr.listening()')
            page.evaluate("__voice('the first one')")
            page.wait_for_function("__cheffy.S.state==='preview'")
            assert 'Dill potatoes' in page.inner_text('#body')
            assert 'Not reviewed' in page.inner_text('#body')
            assert 'test-secret' not in page.content()
            page.click('#reset')
            page.click('[data-c="0"]')
            for food in ('potato','rice','butter','dill'):
                page.click(f'[data-cat="{food}"]')
            page.locator('#ch button').filter(has_text='Suggest a recipe now').click()
            page.wait_for_function("__cheffy.S.state==='preview'")
            assert calls[-1] == dict(ingredients=['potatoes','rice','butter','dill'],minutes=999,level=1)
            assert 'Dill potatoes' in page.inner_text('#body')
            b.close()
            print('PASS: ingredient filtering, API, tap and speak, AI preview')
    finally:
        server.terminate()
        server.wait()
        mock.shutdown()
