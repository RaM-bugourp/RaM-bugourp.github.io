import datetime,hashlib,json,pathlib,subprocess,threading,traceback,urllib.parse
from playwright.sync_api import sync_playwright
from preview import ROOT,create_server
STAMP=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
E=ROOT/'evidence'/('browser-'+STAMP);E.mkdir(parents=True,exist_ok=True)
report={'started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':[],'pageErrors':[],'httpErrors':[],'failures':[],'screenshots':[],'limitations':['Desktop Edge emulated viewports, not physical devices or human visual approval.','Local static HTTP, not deployed GitHub Pages.']}
def check(name,**details):report['checks'].append({'name':name,**details})
def overflow(page):
 bad=page.evaluate('document.documentElement.scrollWidth > innerWidth')
 assert not bad, page.url+' overflow'
def shot(page,name):
 p=E/(name+'.png');page.screenshot(path=str(p),full_page=True);report['screenshots'].append(p.name)
def errors(page):
 page.on('pageerror',lambda e:report['pageErrors'].append(str(e)))
 page.on('response',lambda r:report['httpErrors'].append({'status':r.status,'url':r.url}) if r.status>=400 and 'missing-test-page' not in r.url else None)
servers=[]
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge');report['browser']=browser.version
  for prefix,label in [('/','root'),('/project/','project')]:
   directory=ROOT/'dist' if prefix=='/' else ROOT/'.browser-build'
   if prefix!='/':subprocess.run(['node','--input-type=module','-e',"import {build} from './tools/build.mjs'; build({out:'.browser-build',base:'/project/'})"],cwd=ROOT,check=True)
   server=create_server(directory,prefix);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();servers.append((server,thread))
   origin=f'http://127.0.0.1:{server.server_port}';base=origin+prefix
   for width in [320,390,1440]:
    ctx=browser.new_context(viewport={'width':width,'height':900 if width==1440 else 844},reduced_motion='reduce');page=ctx.new_page();errors(page)
    manifest=json.loads((directory/'personal-manifest.json').read_text(encoding='utf8'));post_count=len(manifest['posts'])
    assert page.goto(base).status==200;page.wait_for_load_state('networkidle');assert page.title().endswith('· RaM');assert page.locator('.post-card').count()==min(post_count,3);overflow(page);shot(page,f'{label}-{width}-home')
    assert page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches');assert page.evaluate('getComputedStyle(document.documentElement).scrollBehavior')=='auto'
    page.keyboard.press('Tab');assert page.evaluate('document.activeElement.classList.contains("skip")');page.keyboard.press('Enter');assert page.evaluate('document.activeElement.id')=='main'
    page.locator('.mast a',has_text='帖子').click();assert page.url==base+'posts/';search=page.get_by_label('找一篇文字');initial_cards=page.locator('[data-post]').count();assert initial_cards==post_count
    if post_count:
     keyword=page.locator('[data-post] h3 a').first.inner_text().replace('↗','').strip();search.fill(keyword);assert page.locator('[data-post]:visible').count()>=1
     first_tags=json.loads(page.locator('[data-post]').first.get_attribute('data-tags'));page.get_by_role('button',name=first_tags[0],exact=True).click();assert page.locator('[data-post]:visible').count()>=1
    search.fill('no-such-post-9527');assert page.locator('[data-empty]').is_visible();assert page.locator('[data-post]:visible').count()==0;shot(page,f'{label}-{width}-empty')
    page.get_by_role('button',name='重新看全部').click();assert page.locator('[data-post]:visible').count()==post_count;assert search.evaluate('e=>document.activeElement===e');overflow(page)
    if post_count:
     page.locator('[data-post] h3 a').first.click();assert page.locator('.prose').inner_text();assert page.locator('article h1').count()==1;overflow(page);shot(page,f'{label}-{width}-article');assert page.goto(page.url).status==200
    page.locator('.mast a',has_text='作品').click();assert page.locator('.work-card').count()==2;assert page.locator('.art-admin img').evaluate('i=>i.complete&&i.naturalWidth>0');overflow(page);shot(page,f'{label}-{width}-works')
    page.locator('.work-card').first.click();assert 'templates/portfolio/' in page.url;assert page.locator('h1').is_visible();overflow(page);page.go_back();page.locator('.mast a',has_text='友链').click();assert '暂时没有已确认的友链' in page.locator('main').inner_text();overflow(page);shot(page,f'{label}-{width}-friends')
    page.goto(base);page.locator('.mast .studio-nav').click();assert page.url==base+'studio/';page.wait_for_function('document.querySelectorAll(".product-card").length===6');overflow(page)
    # all original SKUs and dialog keyboard focus
    page.get_by_role('tab',name='全部目录',exact=True).click();assert page.locator('.product-card').count()==25
    page.locator('.product-card button').first.click();assert page.locator('#product-dialog').is_visible();page.keyboard.press('Escape');assert not page.locator('#product-dialog').is_visible()
    page.locator('header a',has_text='其他服务').click();assert page.url==base+'studio/services.html';page.wait_for_function('document.querySelectorAll(".product-card").length===15');overflow(page)
    page.goto(base+'services.html');page.wait_for_function('document.querySelectorAll(".product-card").length===15');page.locator('a[href="index.html?group=website#catalog"]').first.click();page.wait_for_url('**/studio/index.html?group=website#catalog');page.wait_for_function('document.querySelectorAll(".product-card").length===10');overflow(page)
    page.goto(base+'studio/#contact');img=page.locator('#contact img');img.scroll_into_view_if_needed();assert img.evaluate('i=>i.complete&&i.naturalWidth>0');assert '不是收款码' in page.locator('#contact').inner_text();shot(page,f'{label}-{width}-studio-contact')
    page.locator('#share summary').click();assert page.locator('#share img').count()==2
    for i in page.locator('#share img').all():i.scroll_into_view_if_needed();assert i.evaluate('e=>e.complete&&e.naturalWidth>0')
    page.get_by_role('link',name='← 返回 RaM 个人首页',exact=True).click();assert page.url==base;assert page.locator('.wordmark').is_visible();overflow(page)
    for legacy_entry in ['services.html','studio/services.html']:
     page.goto(base+legacy_entry);page.get_by_role('link',name='← 返回 RaM 个人首页',exact=True).click();assert page.url==base
    for old in ['catalog','contact','brief','share','samples','showcases','process','transparency']:
     page.goto(base+'#'+old);page.wait_for_url('**/studio/index.html#'+old);assert page.locator('#'+old).count()==1
    for group,count in [('website',10),('technical',12),('creative',7),('templates',6)]:
     page.goto(base+f'index.html?group={group}&note=a%20b#catalog');page.wait_for_url('**/studio/index.html?group='+group+'&note=a%20b#catalog');page.wait_for_function('(n)=>document.querySelectorAll(".product-card").length===n',arg=count)
    page.goto(base+'?group=unknown#main');assert '/studio/' not in page.url
    page.goto(base+'?group=websiteevil#top');assert '/studio/' not in page.url
    page.goto(base+'?group=website#unknown');page.wait_for_url('**/studio/index.html?group=website#unknown');page.wait_for_timeout(100);assert page.url==base+'studio/index.html?group=website#unknown'
    # Same-document personal anchors stay here; old anchors route even with unknown group.
    page.goto(base);page.evaluate("location.hash='main'");assert '/studio/' not in page.url;page.evaluate("location.hash='top'");assert '/studio/' not in page.url
    page.goto(base+'?group=unknown');page.evaluate("location.hash='contact'");page.wait_for_url('**/studio/index.html?group=unknown#contact');page.evaluate("location.hash='brief'");assert page.url==base+'studio/index.html?group=unknown#brief'
    page.goto(base+'posts/');page.goto(base+'#catalog');page.wait_for_url('**/studio/index.html#catalog');page.go_back();assert page.url==base+'posts/';page.go_forward();assert page.url==base+'studio/index.html#catalog'
    assert page.goto(base+'missing-test-page').status==404;assert page.locator('h1').inner_text()=='翻到了一页空白。';page.get_by_role('link',name='回到首页').click();assert page.url==base
    check('full interaction matrix',prefix=prefix,width=width,postFilter=True,detail=True,works=True,friendsEmpty=True,legacy25=True,services15=True,website10=True,qrLoaded=True,oldHashCount=8,groupCounts=[10,12,7,6],keyboardSkip=True,reducedMotion=True,noOverflow=True)
    ctx.close()
   nojs=browser.new_context(java_script_enabled=False,viewport={'width':320,'height':844});p=nojs.new_page();errors(p)
   p.goto(base+'#catalog');assert p.locator('.studio-nav').is_visible();assert '没有启用 JavaScript' in p.locator('main').inner_text();p.goto(base+'posts/');assert p.locator('[data-post]').count()==post_count
   if post_count:
    p.locator('[data-post] h3 a').first.click();assert p.locator('.prose').inner_text();overflow(p)
   p.goto(base+'studio/');p.get_by_role('link',name='← 返回 RaM 个人首页',exact=True).click();assert p.url==base;check('no JavaScript article content and legacy manual entry',prefix=prefix);nojs.close()
   server.shutdown();server.server_close();thread.join();servers.pop()
  browser.close()
 assert not report['pageErrors'],report['pageErrors'];assert not report['httpErrors'],report['httpErrors'];report['result']='PASS'
except Exception:
 report['result']='FAIL';report['failures'].append(traceback.format_exc());raise
finally:
 for s,t in servers:s.shutdown();s.server_close();t.join()
 report['serversClosed']=True;report['finished']=datetime.datetime.now(datetime.timezone.utc).isoformat();(E/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'result':report.get('result'),'checks':len(report['checks']),'evidence':str(E),'failures':report['failures']},ensure_ascii=False))
