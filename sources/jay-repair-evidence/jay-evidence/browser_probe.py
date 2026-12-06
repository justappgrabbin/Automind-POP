from playwright.sync_api import sync_playwright
from pathlib import Path
import threading,http.server,functools,json,sys
root=Path('/mnt/data/jay-work/cynthia')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1280,'height':900}); errors=[]; blocked=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 def route(r):
  if r.request.url.startswith('file://'):r.continue_()
  else: blocked.append(r.request.url);r.abort()
 page.route('**/*',route)
 page.goto((root/'synthia-server/Index.html').as_uri(),wait_until='domcontentloaded'); page.wait_for_timeout(500)
 print('TITLE',page.title()); print('FUNCTIONS',page.evaluate('({switchView:typeof switchView,setBackend:typeof setBackend,forceMorphRandom:typeof forceMorphRandom})'))
 page.screenshot(path=f'/mnt/data/jay-evidence/{sys.argv[1]}-dashboard.png');
 page.locator('[data-view="address"]').click();page.wait_for_timeout(250)
 print('ADDRESS',page.evaluate('Array.from(document.querySelectorAll(".nav-item.active")).map(x=>x.dataset.view)'))
 print('ERRORS',errors); print('EXTERNAL BLOCKED',len(blocked));page.screenshot(path=f'/mnt/data/jay-evidence/{sys.argv[1]}-address.png');b.close()
server.shutdown()
