import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {build,ROOT} from '../tools/build.mjs';
import {loadPosts,parsePost} from '../tools/markdown.mjs';
const mdPath=path.join(ROOT,'content/posts/share-your-ai-workflow.md');
const templatePath=path.join(ROOT,'public/downloads/ai-dev-workspace-template-v1.0.md');
const md=fs.readFileSync(mdPath,'utf8');
const template=fs.readFileSync(templatePath,'utf8');
const post=parsePost(md,'share-your-ai-workflow.md');
test('workflow post is factual and keeps downloadable template separate',()=>{
 assert.equal(post.draft,false);assert.equal(post.date,'2026-12-24');
 assert.match(md,/Zone-Harness-Grid/);assert.match(md,/公开仓库当前未附带开源许可证/);
 assert.match(md,/目前没有配置投稿表单或新的收件地址/);
 assert.match(md,/api\\? key|API key|token/i);assert.ok(template.includes('# AI 开发工作区冷启动模板 v1.0'));
 assert.ok(!md.includes(template.slice(0,120)),'template body must not be embedded in post');
 assert.match(md,/\]\(\/downloads\/ai-dev-workspace-template-v1\.0\.md\)/);
});
test('build exposes the public post and template download in all generated routes',()=>{
  const out=path.join(ROOT,'.test-output','workflow-post');const result=build({out});assert.equal(result.posts,loadPosts(path.join(ROOT,'content/posts')).length);
  assert.ok(fs.existsSync(path.join(out,'downloads/ai-dev-workspace-template-v1.0.md')));
  assert.ok(fs.existsSync(path.join(out,'posts/share-your-ai-workflow/index.html')));
  const index=fs.readFileSync(path.join(out,'index.html'),'utf8');assert.ok(index.includes('posts/share-your-ai-workflow/'));
  const detail=fs.readFileSync(path.join(out,'posts/index.html'),'utf8');assert.ok(detail.includes('posts/share-your-ai-workflow/'));
  assert.ok(fs.readFileSync(path.join(out,'sitemap.xml'),'utf8').includes('posts/share-your-ai-workflow/'));
  assert.ok(fs.readFileSync(path.join(out,'rss.xml'),'utf8').includes('posts/share-your-ai-workflow/'));
   const generated=fs.readFileSync(path.join(out,'posts/share-your-ai-workflow/index.html'),'utf8');assert.ok(generated.includes('/downloads/ai-dev-workspace-template-v1.0.md'));
 fs.rmSync(out,{recursive:true,force:true});
});
test('built public post and download are reachable in Edge on desktop and mobile widths',{skip:Boolean(process.env.CI)},()=>{
 const py=String.raw`from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
import hashlib,json,sys
root=Path(sys.argv[1])/'dist'
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw): super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a): pass
s=ThreadingHTTPServer(('127.0.0.1',0),H);th=Thread(target=s.serve_forever,daemon=True);th.start();errors=[];checks=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='msedge',args=['--disable-background-networking']);page=b.new_page(accept_downloads=True);page.on('pageerror',lambda e:errors.append(str(e)))
  for w in [1440,390,320]:
   page.set_viewport_size({'width':w,'height':960});url=f'http://127.0.0.1:{s.server_address[1]}/posts/share-your-ai-workflow/';r=page.goto(url);assert r.status==200
   assert page.locator('h1').inner_text().find('分享你的 AI 开发工作流')>=0;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   link=page.locator('a[href="/downloads/ai-dev-workspace-template-v1.0.md"]');assert link.count()==1
   response=page.request.get(f'http://127.0.0.1:{s.server_address[1]}/downloads/ai-dev-workspace-template-v1.0.md');assert response.status==200
   out=response.body();expected=(root/'downloads/ai-dev-workspace-template-v1.0.md').read_bytes();assert hashlib.sha256(out).digest()==hashlib.sha256(expected).digest()
   checks.append({'width':w,'postStatus':r.status,'downloadStatus':response.status,'downloadBytes':len(out),'overflow':False})
  assert not errors,errors;print(json.dumps({'result':'PASS','checks':checks,'errors':errors}));b.close()
finally:s.shutdown();s.server_close();th.join()`;
 const run=spawnSync('py',['-3.11','-c',py,ROOT],{encoding:'utf8',stdio:'pipe'});assert.equal(run.status,0,run.stderr||run.stdout);
});
