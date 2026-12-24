import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import vm from 'node:vm';
import {build,ROOT} from '../tools/build.mjs';
import {parsePost,markdown,loadPosts} from '../tools/markdown.mjs';
const work=path.join(ROOT,'.test-output'),out=path.join(work,'root'),prefixed=path.join(work,'project'),content=path.join(work,'posts');
fs.mkdirSync(work,{recursive:true});
const text=p=>fs.readFileSync(path.join(out,p),'utf8');const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const original=JSON.parse(fs.readFileSync(path.join(ROOT,'preservation/manifest.json'))),published=loadPosts(path.join(ROOT,'content/posts'));
const synthetic=`---
title: "Isolated Fixture Title"
date: "2026-11-21"
summary: "Actual fixture summary"
tags: ["fixture"]
draft: false
kind: "自动测试夹具"
---

# Fixture Heading

Unique markdown body **strong**.
`;
build({out});build({out:prefixed,base:'/project/'});
test('38 original blobs intact; exactly three generated return banners strip to original bytes',()=>{assert.equal(original.files.length,38);const m=JSON.parse(text('personal-manifest.json'));assert.deepEqual(m.legacyAdaptations,['studio/index.html','studio/services.html','services.html']);const verify=(generated,f)=>{let bytes=fs.readFileSync(path.join(out,generated));if(m.legacyAdaptations.includes(generated)){const banner=Buffer.from(m.legacyBanner);const at=bytes.indexOf(banner);assert.ok(at>=0);assert.equal(bytes.indexOf(banner,at+banner.length),-1);bytes=Buffer.concat([bytes.subarray(0,at),bytes.subarray(at+banner.length)]);}assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),f.sha256,generated);};for(const f of original.files){assert.equal(sha(path.join(ROOT,'preservation/snapshot',f.path)),f.sha256);assert.equal(sha(path.join(ROOT,'public/legacy',f.path)),f.sha256);verify('studio/'+f.path,f);if(f.path!=='index.html')verify(f.path,f);}});
test('real catalog retains 25 unique products, 15 services and 10 websites, six templates',()=>{const sandbox={window:{}};vm.runInNewContext(fs.readFileSync(path.join(out,'catalog.js'),'utf8'),sandbox);const cat=sandbox.window.MARKET_CATALOG;assert.ok(cat);assert.equal(cat.products.length,25);assert.equal(new Set(cat.products.map(p=>p.id)).size,25);const ids=['A03','A11','A12','B14','W01','W02','W03','W04','W05','W06'];assert.equal(cat.products.filter(p=>ids.includes(p.id)).length,10);assert.equal(cat.products.filter(p=>!ids.includes(p.id)).length,15);assert.equal(cat.products.filter(p=>p.id.startsWith('W')).length,6);});
test('public personal pages contain only the real post collection and no legacy scripts',()=>{assert.deepEqual(published.map(p=>p.slug),['share-your-ai-workflow','who-am-i']);for(const f of ['index.html','posts/index.html',...published.map(p=>'posts/'+p.slug+'/index.html')]){const h=text(f);assert.match(h,/lang="zh-CN"/);assert.match(h,/rel="canonical"/);assert.match(h,/id="main"/);assert.ok(!/src="(?:app|catalog|core)\.js/.test(h));assert.ok(!/预留位置|准备中|代理原创|建站示例|演示性质|暂无内容请等待/.test(h));}for(const removed of ['works/index.html','friends/index.html','about/index.html','posts/a-place-for-updates/index.html','posts/writing-with-markdown/index.html'])assert.ok(!fs.existsSync(path.join(out,removed)),removed);assert.match(text('rss.xml'),/<rss version/);assert.ok(text('sitemap.xml').includes('posts/who-am-i/'));assert.ok(text('sitemap.xml').includes('posts/share-your-ai-workflow/'));assert.ok(!/works\/|friends\/|about\//.test(text('sitemap.xml')));});
test('base path reflected in canonical assets links RSS sitemap and 404, even with zero posts',()=>{for(const f of ['index.html','posts/index.html','404.html']){const h=fs.readFileSync(path.join(prefixed,f),'utf8');assert.ok(h.includes('href="/project/personal/site.css"'));assert.ok(h.includes('https://ram-bugourp.github.io/project/'));for(const section of ['posts','works','friends','about','studio'])assert.ok(!h.includes('href="/'+section+'/'));}for(const f of ['rss.xml','sitemap.xml'])assert.ok(fs.readFileSync(path.join(prefixed,f),'utf8').includes('https://ram-bugourp.github.io/project/'));});
test('new Markdown renders against dynamic baseline; drafts excluded; repeat/deletion never leaves fixtures',()=>{
 // Remove only this exact owned test input directory, not product content.
 assert.equal(content,path.join(ROOT,'.test-output','posts'));fs.rmSync(content,{recursive:true,force:true});fs.mkdirSync(content,{recursive:true});fs.cpSync(path.join(ROOT,'content/posts'),content,{recursive:true});
 let slug='isolated-publish-probe';while(fs.existsSync(path.join(content,slug+'.md')))slug+='-x';
 const draftSlug=slug+'-draft';fs.writeFileSync(path.join(content,slug+'.md'),synthetic);fs.writeFileSync(path.join(content,draftSlug+'.md'),synthetic.replace('draft: false','draft: true'));
 const fixtureOut=path.join(work,'fixture');const result=build({out:fixtureOut,content});assert.equal(result.posts,published.length+1);
 for(const f of ['posts/index.html','rss.xml','sitemap.xml']){const h=fs.readFileSync(path.join(fixtureOut,f),'utf8');assert.ok(h.includes('posts/'+slug+'/'));assert.ok(!h.includes('posts/'+draftSlug+'/'));}
 const generatedOrder=loadPosts(content).slice(0,3).map(p=>p.slug);const home=fs.readFileSync(path.join(fixtureOut,'index.html'),'utf8');for(const visible of generatedOrder)assert.ok(home.includes('posts/'+visible+'/'));if(!generatedOrder.includes(slug))assert.ok(!home.includes('posts/'+slug+'/'));
 const detail=fs.readFileSync(path.join(fixtureOut,'posts',slug,'index.html'),'utf8');assert.ok(detail.includes('<h2>Fixture Heading</h2>'));assert.ok(detail.includes('<strong>strong</strong>'));assert.ok(!fs.existsSync(path.join(fixtureOut,'posts',draftSlug)));
 assert.equal(build({out:fixtureOut,content}).posts,published.length+1);fs.unlinkSync(path.join(content,slug+'.md'));assert.equal(build({out:fixtureOut,content}).posts,published.length);assert.ok(!fs.existsSync(path.join(fixtureOut,'posts',slug)));assert.ok(!fs.existsSync(path.join(ROOT,'content/posts',slug+'.md')));assert.ok(!text('posts/index.html').includes('Isolated Fixture Title'));
});
test('empty, all-draft, renamed and deleted sample-independent collections all build reliably',()=>{
 const dir=path.join(work,'edge-input'),target=path.join(work,'edge-output');fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 assert.equal(build({out:target,content:dir}).posts,0);assert.ok(fs.readFileSync(path.join(target,'index.html'),'utf8').includes('还没有公开帖子'));assert.ok(!fs.readFileSync(path.join(target,'rss.xml'),'utf8').includes('<item>'));
 fs.writeFileSync(path.join(dir,'only-draft.md'),synthetic.replace('draft: false','draft: true'));assert.equal(build({out:target,content:dir}).posts,0);assert.ok(!fs.existsSync(path.join(target,'posts/only-draft')));
 fs.writeFileSync(path.join(dir,'fresh-name.md'),synthetic);assert.equal(build({out:target,content:dir}).posts,1);fs.renameSync(path.join(dir,'fresh-name.md'),path.join(dir,'renamed.md'));assert.equal(build({out:target,content:dir}).posts,1);assert.ok(!fs.existsSync(path.join(target,'posts/fresh-name')));assert.ok(fs.existsSync(path.join(target,'posts/renamed/index.html')));
 fs.unlinkSync(path.join(dir,'renamed.md'));assert.equal(build({out:target,content:dir}).posts,0);assert.ok(!fs.existsSync(path.join(target,'posts/renamed')));
});
test('unsafe HTML and schemes escaped, local images rendered, malformed metadata and slug rejected',()=>{const h=markdown('<script>alert(1)</script>\n\n[x](javascript:alert)\n\n[ok](https://example.com)\n\n![screen](/post-images/screen.jpg)\n\n![bad](javascript:alert)');assert.ok(!h.includes('<script>'));assert.match(h,/&lt;script&gt;/);assert.match(h,/href="#unsafe-link"/);assert.ok(h.includes('href="https://example.com"'));assert.ok(h.includes('<img src="/post-images/screen.jpg" alt="screen">'));assert.ok(h.includes('<img src="#unsafe-link" alt="bad">'));assert.throws(()=>parsePost(synthetic,'../bad.md'));assert.throws(()=>parsePost(synthetic.replace('draft: false','draft: "false"'),'valid.md'));assert.throws(()=>parsePost(synthetic.replace('2026-11-21','2026-02-30'),'valid.md'));assert.throws(()=>parsePost(synthetic.replace('title:','unapproved:'),'valid.md'));assert.throws(()=>markdown('```js\nx'));});
test('bridge exact signals, same-document hashchange, preserved query and no studio loop',()=>{
 const code=fs.readFileSync(path.join(ROOT,'site/bridge.js'),'utf8');
 const env=(search,hash)=>{let result=null;const handlers={};const location={search,hash,origin:'https://example.com',replace:s=>result=s};vm.runInNewContext(code,{URL,URLSearchParams,window:{addEventListener:(event,fn)=>handlers[event]=fn},document:{currentScript:{dataset:{base:'/project/'}}},location});return {get:()=>result,location,handlers};};
 const run=(search,hash)=>env(search,hash).get();for(const hash of ['catalog','contact','brief','share','samples','showcases','process','transparency']){assert.equal(run('', '#'+hash),'https://example.com/project/studio/index.html#'+hash);const e=env('','#main');assert.equal(e.get(),null);e.location.hash='#'+hash;e.handlers.hashchange();assert.equal(e.get(),'https://example.com/project/studio/index.html#'+hash);}
 for(const group of ['website','technical','creative','templates'])assert.equal(run('?group='+group+'&note=a%20b','#unknown'),'https://example.com/project/studio/index.html?group='+group+'&note=a%20b#unknown');assert.equal(run('?group=unknown','#top'),null);assert.equal(run('?group=websiteevil','#main'),null);assert.equal(run('?group=unknown&group=website','#top'),null);assert.ok(!fs.readFileSync(path.join(out,'studio/index.html'),'utf8').includes('bridge.js'));
});
test('dist static-only contains no internal paths dependencies credentials or isolated fixtures',()=>{const files=[];const walk=d=>{for(const e of fs.readdirSync(d,{withFileTypes:true})){const f=path.join(d,e.name);if(e.isDirectory()){assert.notEqual(e.name,'node_modules');assert.notEqual(e.name,'.git');walk(f);}else files.push(f);}};walk(out);for(const f of files){const rel=path.relative(out,f).replaceAll('\\','/');assert.ok(!/\.(?:py|mjs|sqlite3|env)$/.test(f),f);assert.ok(!/\.md$/i.test(f)||rel==='downloads/ai-dev-workspace-template-v1.0.md',f);if(/\.(?:html|js|css|json|xml|txt|svg|md)$/.test(f)){const t=fs.readFileSync(f,'utf8');assert.ok(!/C:\\(?:Users|c\\Users)|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|BEGIN (?:RSA |OPENSSH )?PRIVATE KEY|Isolated Fixture Title/.test(t),f);}}assert.ok(fs.statSync(path.join(out,'personal/site.css')).size+fs.statSync(path.join(out,'personal/site.js')).size<70000);assert.ok(fs.statSync(path.join(out,'index.html')).size<100000);});
