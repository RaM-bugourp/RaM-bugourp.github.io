import argparse,functools,http.server,pathlib,urllib.parse
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*args,directory=None,prefix='/',**kw):
  self.prefix=prefix;super().__init__(*args,directory=directory,**kw)
 def do_GET(self):
  request=urllib.parse.urlsplit(self.path)
  if not request.path.startswith(self.prefix):self.send_error(404);return
  self.path='/'+request.path[len(self.prefix):]+('?' + request.query if request.query else '')
  target=pathlib.Path(self.translate_path(self.path)).resolve()
  root=pathlib.Path(self.directory).resolve()
  if not target.is_relative_to(root):self.send_error(403);return
  if not target.exists():
   body=(root/'404.html').read_bytes();self.send_response(404);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
  super().do_GET()
 def log_message(self,format,*args): pass
def create_server(directory=None,prefix='/',port=0):
 return http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Handler,directory=str(directory or ROOT/'dist'),prefix=prefix))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=4173);p.add_argument('--prefix',default='/');a=p.parse_args()
 s=create_server(prefix=a.prefix,port=a.port);print(f'Preview http://127.0.0.1:{s.server_port}{a.prefix}',flush=True)
 try:s.serve_forever()
 except KeyboardInterrupt:pass
 finally:s.server_close()
