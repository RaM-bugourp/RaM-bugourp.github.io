"""Real Edge CDP over TCP. No child stdio pipes; isolated user-data inside evidence."""
import base64,datetime,hashlib,json,os,pathlib,socket,subprocess,threading,time,traceback,urllib.request,urllib.parse
from websockets.sync.client import connect
from preview import ROOT,create_server
STAMP=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');E=ROOT/'evidence'/('cdp-'+STAMP);E.mkdir(parents=True)
report={'started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':[],'pageErrors':[],'httpErrors':[],'screenshots':[],'failures':[],'limitations':['Real desktop Edge with emulated widths, not a physical device or human visual approval.','Local static HTTP, not deployed GitHub Pages.']}
class Page:
 def __init__(self,url):self.ws=connect(url,max_size=None);self.seq=0;self.call('Page.enable');self.call('Runtime.enable');self.call('Network.enable');self.call('Log.enable')
 def call(self,method,params=None):
  self.seq+=1;idx=self.seq;self.ws.send(json.dumps({'id':idx,'method':method,'params':params or {}}))
  while True:
   r=json.loads(self.ws.recv(timeout=30))
   if r.get('method')=='Runtime.exceptionThrown':report['pageErrors'].append(r['params']['exceptionDetails'])
   if r.get('method')=='Network.responseReceived':
    response=r['params']['response']
    if response['status']>=400 and 'missing-test-page' not in response['url']:report['httpErrors'].append({'status':response['status'],'url':response['url']})
   if r.get('id')==idx:
    if 'error' in r:raise RuntimeError(r['error'])
    return r.get('result',{})
 def ev(self,js):
  r=self.call('Runtime.evaluate',{'expression':js,'returnByValue':True,'awaitPromise':True,'userGesture':True})
  if 'exceptionDetails' in r:raise RuntimeError(r['exceptionDetails'])
  return r.get('result',{}).get('value')
 def wait(self,js,seconds=12):
  deadline=time.monotonic()+seconds
  while time.monotonic()<deadline:
   try:
    if self.ev(js):return
   except RuntimeError as e:
    if 'context' not in str(e).lower():raise
   time.sleep(.06)
  raise AssertionError('Timeout '+js+' URL '+str(self.ev('location.href')))
 def goto(self,url):
  self.call('Page.navigate',{'url':url});self.wait('location.href==='+json.dumps(url)+' && document.readyState==="complete"');time.sleep(.08)
 def click_expr(self,expr):
  js=f'(()=>{{const e=({expr});if(!e)throw Error("Missing click target");e.scrollIntoView({{block:"center"}});const r=e.getBoundingClientRect();return {{x:r.x+r.width/2,y:r.y+r.height/2}}}})()'
  box=self.ev(js);self.call('Input.dispatchMouseEvent',{'type':'mousePressed','x':box['x'],'y':box['y'],'button':'left','clickCount':1});self.call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':box['x'],'y':box['y'],'button':'left','clickCount':1});time.sleep(.12)
 def click(self,selector):self.click_expr('document.querySelector('+json.dumps(selector)+')')
 def click_text(self,selector,text):self.click_expr('Array.from(document.querySelectorAll('+json.dumps(selector)+')).find(e=>e.textContent.trim()==='+json.dumps(text)+')')
 def key(self,key,code=None,vkey=None):
  p={'key':key,'code':code or key}
  if vkey:p['windowsVirtualKeyCode']=vkey;p['nativeVirtualKeyCode']=vkey
  self.call('Input.dispatchKeyEvent',{'type':'keyDown',**p});self.call('Input.dispatchKeyEvent',{'type':'keyUp',**p});time.sleep(.06)
 def fill(self,selector,value):
  self.click(selector);self.call('Input.dispatchKeyEvent',{'type':'keyDown','key':'a','code':'KeyA','windowsVirtualKeyCode':65,'modifiers':2});self.call('Input.dispatchKeyEvent',{'type':'keyUp','key':'a','code':'KeyA','windowsVirtualKeyCode':65,'modifiers':2});self.key('Backspace',vkey=8)
  if value:self.call('Input.insertText',{'text':value})
 def shot(self,name):
  self.ev('window.scrollTo(0,0)');metrics=self.call('Page.getLayoutMetrics');size=metrics['cssContentSize'];data=self.call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':True,'clip':{'x':0,'y':0,'width':size['width'],'height':size['height'],'scale':1}})['data'];(E/(name+'.png')).write_bytes(base64.b64decode(data));report['screenshots'].append(name+'.png')
 def nooverflow(self):assert self.ev('document.documentElement.scrollWidth<=innerWidth'),self.ev('location.href')
def check(name,**kw):report['checks'].append({'name':name,**kw})
server=None;browser=None;page=None
try:
 sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
 edge=pathlib.Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');profile=E/'edge-profile'
 log=open(E/'edge.log','wb')
 browser=subprocess.Popen([str(edge),'--headless=new','--no-first-run','--no-default-browser-check',f'--remote-debugging-port={port}','--remote-allow-origins=*',f'--user-data-dir={profile}','about:blank'],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 version=None
 for _ in range(100):
  try:
   with urllib.request.urlopen(f'http://127.0.0.1:{port}/json/version',timeout=1) as r:version=json.load(r)
   break
  except OSError:time.sleep(.1)
 assert version,'Edge debugging readiness failed';report['browser']=version['Browser'];report['protocol']=version['Protocol-Version']
 with urllib.request.urlopen(f'http://127.0.0.1:{port}/json/list') as r:targets=json.load(r)
 page=Page(next(t['webSocketDebuggerUrl'] for t in targets if t['type']=='page'))
 for prefix,label in [('/','root'),('/project/','project')]:
  directory=ROOT/'dist' if prefix=='/' else ROOT/'.browser-build'
  if prefix!='/':subprocess.run(['node','--input-type=module','-e',"import {build} from './tools/build.mjs'; build({out:'.browser-build',base:'/project/'})"],cwd=ROOT,check=True)
  server=create_server(directory,prefix);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}{prefix}'
  for width in [320,390,1440]:
   page.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':900 if width==1440 else 844,'deviceScaleFactor':1,'mobile':False});page.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
   page.goto(base);assert page.ev('document.title.endsWith("· RaM")');assert page.ev('document.querySelectorAll(".post-card").length')==2;page.nooverflow();page.shot(f'{label}-{width}-home')
   assert page.ev('matchMedia("(prefers-reduced-motion: reduce)").matches');assert page.ev('getComputedStyle(document.documentElement).scrollBehavior')=='auto'
   page.ev('document.activeElement.blur();window.scrollTo(0,0)');page.key('Tab',vkey=9);assert page.ev('document.activeElement.classList.contains("skip")');page.key('Enter',vkey=13);assert page.ev('document.activeElement.id')=='main'
   page.click_text('.mast a','帖子');page.wait('location.pathname==='+json.dumps(prefix+'posts/'));page.fill('#post-search','Markdown');assert page.ev('Array.from(document.querySelectorAll("[data-post]")).filter(e=>!e.hidden).length')>=1
   page.click_text('[data-tag]','写作');assert page.ev('Array.from(document.querySelectorAll("[data-post]")).filter(e=>!e.hidden).length')==1
   page.fill('#post-search','no-such-post-9527');assert page.ev('!document.querySelector("[data-empty]").hidden');page.shot(f'{label}-{width}-empty');page.click_text('[data-reset]','重新看全部');assert page.ev('Array.from(document.querySelectorAll("[data-post]")).filter(e=>!e.hidden).length')==2;assert page.ev('document.activeElement.id')=='post-search';page.nooverflow()
   page.click('[data-post] h3 a');page.wait('!!document.querySelector(".prose")');assert page.ev('document.querySelector(".prose").innerText.length')>100;page.nooverflow();page.shot(f'{label}-{width}-article');page.goto(page.ev('location.href'))
   page.click_text('.mast a','作品');page.wait('!!document.querySelector(".works-page")');assert page.ev('document.querySelectorAll(".work-card").length')==2;page.wait('document.querySelector(".art-admin img").complete&&document.querySelector(".art-admin img").naturalWidth>0');page.nooverflow();page.shot(f'{label}-{width}-works')
   page.click('.work-card');page.wait('location.pathname.includes("templates/portfolio/")');assert page.ev('!!document.querySelector("h1")');page.nooverflow();page.goto(base+'friends/');assert '暂时没有已确认的友链' in page.ev('document.querySelector("main").innerText');page.nooverflow();page.shot(f'{label}-{width}-friends')
   page.goto(base);page.click('.studio-nav');page.wait('document.querySelectorAll(".product-card").length===6');page.nooverflow();page.click_text('[data-group]','全部目录');assert page.ev('document.querySelectorAll(".product-card").length')==25
   page.click('.product-card button');page.wait('document.querySelector("#product-dialog").open');page.key('Escape',vkey=27);assert not page.ev('document.querySelector("#product-dialog").open')
   page.click_text('header a','其他服务');page.wait('document.querySelectorAll(".product-card").length===15');page.nooverflow()
   page.goto(base+'services.html');page.wait('document.querySelectorAll(".product-card").length===15');page.click('a[href="index.html?group=website#catalog"]');page.wait('location.pathname==='+json.dumps(prefix+'studio/index.html')+'&&location.search==="?group=website"&&location.hash==="#catalog"');page.wait('document.querySelectorAll(".product-card").length===10');page.nooverflow()
   page.goto(base+'studio/#contact');page.wait('document.querySelector("#contact img").complete&&document.querySelector("#contact img").naturalWidth>0');assert '不是收款码' in page.ev('document.querySelector("#contact").innerText');page.shot(f'{label}-{width}-studio')
   page.click('#share summary');page.wait('Array.from(document.querySelectorAll("#share img")).every(e=>e.complete&&e.naturalWidth>0)')
   page.click_text('nav[aria-label="工作室分区导航"] a','← 返回 RaM 个人首页');page.wait('location.href==='+json.dumps(base));assert page.ev('!!document.querySelector(".wordmark")')
   for entry in ['services.html','studio/services.html']:
    page.goto(base+entry);page.click_text('nav[aria-label="工作室分区导航"] a','← 返回 RaM 个人首页');page.wait('location.href==='+json.dumps(base))
   for old in ['catalog','contact','brief','share','samples','showcases','process','transparency']:
    page.call('Page.navigate',{'url':base+'#'+old});page.wait('location.pathname==='+json.dumps(prefix+'studio/index.html')+'&&location.hash==='+json.dumps('#'+old));assert page.ev('!!document.querySelector('+json.dumps('#'+old)+')')
   for group,count in [('website',10),('technical',12),('creative',7),('templates',6)]:
    query=f'?group={group}&note=a%20b';page.call('Page.navigate',{'url':base+'index.html'+query+'#catalog'});page.wait('location.pathname==='+json.dumps(prefix+'studio/index.html')+'&&location.search==='+json.dumps(query));page.wait('document.querySelectorAll(".product-card").length==='+str(count))
   page.goto(base+'?group=unknown#main');assert '/studio/' not in page.ev('location.href');page.goto(base+'?group=websiteevil#top');assert '/studio/' not in page.ev('location.href')
   page.call('Page.navigate',{'url':base+'?group=website#unknown'});page.wait('location.pathname==='+json.dumps(prefix+'studio/index.html')+'&&location.hash==="#unknown"');page.wait('document.readyState==="complete"');assert page.ev('location.search')=='?group=website'
   page.goto(base+'missing-test-page');assert page.ev('document.querySelector("h1").innerText')=='翻到了一页空白。';page.click_text('a','回到首页 ↗');page.wait('location.href==='+json.dumps(base))
   check('root/project full interaction matrix',prefix=prefix,width=width,postFilter=True,detail=True,works=True,friendsEmpty=True,legacy25=True,services15=True,website10=True,returnLinks=3,qrLoaded=True,oldHashes=8,groups=[10,12,7,6],noOverflow=True,keyboardSkip=True,reducedMotion=True)
  page.call('Emulation.setScriptExecutionDisabled',{'value':True});page.goto(base+'#catalog');assert page.ev('!!document.querySelector(".studio-nav")');assert '没有启用 JavaScript' in page.ev('document.querySelector("main").innerText');page.goto(base+'posts/');assert page.ev('document.querySelectorAll("[data-post]").length')==2;page.click('[data-post] h3 a');page.wait('!!document.querySelector(".prose")');page.nooverflow();page.goto(base+'studio/');page.click('nav[aria-label="工作室分区导航"] a');page.wait('location.href==='+json.dumps(base));check('no JS readable posts and manual legacy navigation',prefix=prefix);page.call('Emulation.setScriptExecutionDisabled',{'value':False})
  server.shutdown();server.server_close();thread.join();server=None
 assert not report['pageErrors'],report['pageErrors'];assert not report['httpErrors'],report['httpErrors'];report['result']='PASS'
except Exception:
 report['result']='FAIL';report['failures'].append(traceback.format_exc());raise
finally:
 if server:server.shutdown();server.server_close();thread.join()
 if page:
  try:page.call('Browser.close')
  except Exception:pass
  page.ws.close()
 if browser:
  try:browser.wait(timeout=10)
  except subprocess.TimeoutExpired:browser.terminate();browser.wait(timeout=5)
  log.close()
 report['serversClosed']=True;report['browserClosed']=browser is None or browser.poll() is not None;report['finished']=datetime.datetime.now(datetime.timezone.utc).isoformat();(E/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'result':report.get('result'),'checks':len(report['checks']),'evidence':str(E),'failures':report['failures']},ensure_ascii=False))
