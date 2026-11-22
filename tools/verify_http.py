import datetime,hashlib,json,pathlib,threading,urllib.request,urllib.parse
from html.parser import HTMLParser
from preview import ROOT,create_server
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  for k in ['href','src']:
   if a.get(k):self.links.append(a[k])
E=ROOT/'evidence'/('http-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));E.mkdir(parents=True)
server=create_server();t=threading.Thread(target=server.serve_forever,daemon=True);t.start();origin=f'http://127.0.0.1:{server.server_port}/';report={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'requests':[],'failures':[],'kind':'real-local-http-not-GUI'}
try:
 for file in sorted((ROOT/'dist').rglob('*')):
  if not file.is_file():continue
  rel=file.relative_to(ROOT/'dist').as_posix()
  with urllib.request.urlopen(origin+urllib.parse.quote(rel)) as r:b=r.read();status=r.status
  assert status==200 and hashlib.sha256(b).digest()==hashlib.sha256(file.read_bytes()).digest(),rel
  report['requests'].append({'path':rel,'status':status,'sha256':hashlib.sha256(b).hexdigest()})
  if file.suffix=='.html':
   parser=Links();parser.feed(file.read_text(encoding='utf8'))
   for link in parser.links:
    parsed=urllib.parse.urlsplit(link)
    if parsed.scheme or parsed.netloc or link.startswith('#'):continue
    url=urllib.parse.urljoin(origin+rel,link)
    try:
     with urllib.request.urlopen(url) as r:assert r.status==200
    except Exception as e:report['failures'].append({'from':rel,'link':link,'error':str(e)})
 assert not report['failures'],report['failures'];report['result']='PASS'
finally:
 server.shutdown();server.server_close();t.join();report['serverClosed']=True;(E/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'result':report.get('result','FAIL'),'requests':len(report['requests']),'failures':report['failures'],'evidence':str(E)},ensure_ascii=False))
