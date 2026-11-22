"""Exercise the documented CLI -> publish -> build -> CI tests in an isolated complete repo."""
import datetime,json,pathlib,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
TARGET=ROOT/'.test-output'/'publish-repo';STAMP=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');E=ROOT/'evidence'/('publish-'+STAMP);E.mkdir(parents=True)
assert TARGET.resolve()==ROOT/'.test-output'/'publish-repo'
if TARGET.exists():shutil.rmtree(TARGET)
ignore=shutil.ignore_patterns('.git','node_modules','dist','.test-output','.browser-build','evidence','__pycache__')
shutil.copytree(ROOT,TARGET,ignore=ignore)
report={'started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'target':str(TARGET),'commands':[],'assertions':[]}
def run(args):
 name=f'{len(report["commands"])+1:02d}.log'
 with open(E/name,'wb') as log:p=subprocess.run(args,cwd=TARGET,stdout=log,stderr=subprocess.STDOUT)
 report['commands'].append({'command':args,'exitCode':p.returncode,'log':name});assert p.returncode==0,(args,name)
try:
 initial=len(json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {loadPosts} from './tools/markdown.mjs'; console.log(JSON.stringify(loadPosts('content/posts').map(p=>p.slug)))"],cwd=TARGET)))
 run(['node','tools/new-post.mjs','real-publish-probe','真实发帖闭环测试'])
 file=TARGET/'content/posts/real-publish-probe.md';assert 'draft: true' in file.read_text(encoding='utf8')
 run(['node','tools/build.mjs']);assert 'real-publish-probe' not in json.loads((TARGET/'dist/personal-manifest.json').read_text(encoding='utf8'))['posts']
 file.write_text(file.read_text(encoding='utf8').replace('draft: true','draft: false'),encoding='utf8')
 run(['node','tools/build.mjs']);posts=json.loads((TARGET/'dist/personal-manifest.json').read_text(encoding='utf8'))['posts'];assert len(posts)==initial+1 and 'real-publish-probe' in posts
 assert '真实发帖闭环测试' in (TARGET/'dist/posts/real-publish-probe/index.html').read_text(encoding='utf8')
 for _ in range(2):run(['node','--test','--test-isolation=none','tests/site.test.mjs'])
 report['assertions'].append('new:post default draft hidden -> public list/detail/RSS/sitemap -> tests twice all exit0')
 # Keep only the new real post: deleting every bundled sample must not break CI.
 for p in (TARGET/'content/posts').glob('*.md'):
  if p.name!='real-publish-probe.md':p.unlink()
 file.rename(TARGET/'content/posts/renamed-real-publish.md');run(['node','tools/build.mjs']);run(['node','--test','--test-isolation=none','tests/site.test.mjs']);assert not (TARGET/'dist/posts/real-publish-probe').exists()
 report['assertions'].append('all bundled samples removed; real post renamed; build and CI tests pass, old URL output removed')
 renamed=TARGET/'content/posts/renamed-real-publish.md';renamed.write_text(renamed.read_text(encoding='utf8').replace('draft: false','draft: true'),encoding='utf8');run(['node','tools/build.mjs']);run(['node','--test','--test-isolation=none','tests/site.test.mjs']);assert json.loads((TARGET/'dist/personal-manifest.json').read_text(encoding='utf8'))['posts']==[]
 report['assertions'].append('only draft / zero public posts build and CI tests pass')
 report['result']='PASS'
finally:
 report['finished']=datetime.datetime.now(datetime.timezone.utc).isoformat();(E/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'result':report.get('result','FAIL'),'commands':len(report['commands']),'evidence':str(E)},ensure_ascii=False))
