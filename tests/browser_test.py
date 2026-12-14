"""Optional dev-only local WebRTC browser test. Requires Chromium and Playwright.
Serves project files through Playwright request interception at a virtual HTTPS origin.
"""
from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import os
BASE=Path(__file__).resolve().parent.parent
URL='https://impostor.test/'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 ctx=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1)
 import mimetypes
 def serve(route):
  rel=route.request.url.split('impostor.test/',1)[1].split('?',1)[0] or 'index.html'
  path=BASE/rel
  if path.is_file(): route.fulfill(path=str(path),content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')
  else: route.fulfill(status=404,body='Not found')
 ctx.route('https://impostor.test/**',serve)
 ctx.route('**/peerjs@1.5.5/dist/peerjs.min.js',lambda r:r.fulfill(path=str(BASE/'tests/local-rtc-harness.js'),content_type='text/javascript'))
 pages=[]; errors=[]
 for name in ['Gokul','Guna','Sathish','Vikram']:
  page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(URL);page.evaluate('localStorage.clear()');page.reload();page.locator('#name').fill(name);page.get_by_role('button',name='Enter game').click();pages.append(page)
 host=pages[0];host.screenshot(path='/mnt/data/impostor-home.png',full_page=True)
 host.get_by_role('button',name='Create game').click();host.locator('.code').wait_for();code=host.locator('.code').inner_text()
 for page in pages[1:]:
  page.get_by_role('button',name='Join game').click();page.locator('#room').fill(code);page.get_by_role('button',name='Join room').click();page.get_by_text('Game lobby',exact=True).wait_for(timeout=20000)
 for page in pages:expect(page.locator('header .tag')).to_have_text('4/12 connected')
 host.screenshot(path='/mnt/data/impostor-lobby.png',full_page=True)
 host.get_by_role('button',name='Room settings').click();host.locator('input[name=category][value="01"]').check();host.get_by_role('button',name='Save settings').click();host.get_by_role('button',name='Start game').click()
 for page in pages:page.get_by_text('Ready check',exact=False).wait_for();
 impostors=[page for page in pages if page.get_by_text('YOU ARE THE IMPOSTOR',exact=True).count()];assert len(impostors)==1
 normal=next(page for page in pages if page not in impostors);normal.get_by_role('button',name='Show word').click();expect(normal.locator('.secret img')).to_be_visible();normal.screenshot(path='/mnt/data/impostor-role.png',full_page=True);normal.get_by_role('button',name='Hide word').click();expect(normal.locator('.secret img')).to_have_count(0)
 for page in pages:page.get_by_role('button',name='I’m ready').click()
 speakers=[]
 for _ in range(4):
  expect(host.locator('.speaker')).to_be_visible();speaker=host.locator('.speaker h1').inner_text();speakers.append(speaker);page=pages[['Gokul','Guna','Sathish','Vikram'].index(speaker)];page.get_by_role('button',name='Done speaking').click();host.wait_for_timeout(250)
 assert len(set(speakers))==4,speakers
 host.screenshot(path='/mnt/data/impostor-voting.png',full_page=True)
 imp_name=['Gokul','Guna','Sathish','Vikram'][pages.index(impostors[0])]
 for i,page in enumerate(pages):
  target=imp_name if page not in impostors else next(n for n in ['Gokul','Guna','Sathish','Vikram'] if n!=imp_name)
  page.locator('.vote-card').filter(has_text=target).click();page.get_by_role('button',name='Confirm vote').click();host.wait_for_timeout(150)
 for page in pages:expect(page.get_by_text('IMPOSTOR CAUGHT!',exact=True)).to_be_visible();assert sorted([int(x) for x in page.locator('.scoreline .total').all_text_contents()])==[0,100,100,100]
 host.screenshot(path='/mnt/data/impostor-results.png',full_page=True)
 host.get_by_role('button',name='Next round').click();expect(host.get_by_text('Round 2',exact=True)).to_be_visible();host.get_by_role('button',name='Menu',exact=True).click();host.get_by_role('button',name='End game',exact=True).click();host.get_by_role('button',name='End game',exact=True).click();
 for page in pages:expect(page.get_by_text('Game over',exact=True)).to_be_visible();assert sorted([int(x) for x in page.locator('.scoreline .total').all_text_contents()])==[0,100,100,100]
 for width in [320,360,390,768,1280]:
  host.set_viewport_size({'width':width,'height':844});assert host.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
 assert not errors,errors
 print('PASS: 4 Chromium pages; actual local WebRTC data channels via test-only signaling; named lobby, private roles, reveal/hide, all speaking turns, automatic voting result, scorecard, next round, end match, 320–1280px overflow check. No page errors.')
 browser.close()
