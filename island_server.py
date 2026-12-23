"""Optional development server for a trusted LAN. Python 3.9+."""
import argparse,json,math,re,time,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
root=Path(__file__).resolve().parent
rooms={}
lock=threading.Lock()
class Server(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def respond(self,body,kind='application/json',status=200):
  self.send_response(status)
  self.send_header('Content-Type',kind)
  self.send_header('Content-Length',str(len(body)))
  self.send_header('Cache-Control','no-store')
  self.end_headers()
  self.wfile.write(body)
 def do_GET(self):
  if self.path=='/':
   self.send_response(302);self.send_header('Location','/index.html?room=plaza');self.end_headers();return
  file=urlsplit(self.path).path
  if file not in ('/index.html','/orbit-cache.js'):return self.send_error(404)
  self.respond((root/file[1:]).read_bytes(),'text/html; charset=utf-8' if file.endswith('html') else 'application/javascript')
 def do_POST(self):
  if self.path!='/presence':return self.send_error(404)
  if self.headers.get_content_type()!='application/json':return self.send_error(415)
  try:
   n=int(self.headers['Content-Length'])
   if not 0<n<=1024:raise ValueError()
   v=json.loads(self.rfile.read(n))
   room=v['room'];pid=v['id']
   if not re.fullmatch('[A-Za-z0-9_-]{1,32}',room) or not re.fullmatch('[0-9-]{1,40}',pid):raise ValueError()
   out={k:float(v[k]) for k in ('x','z','yaw')}
   if not all(abs(z)<=24 for z in out.values()):raise ValueError()
   out.update(id=pid,model={k:v['model'].get(k) for k in ('look','tints','ht','skin','sex','iris')})
   json.dumps(out,allow_nan=False)
  except Exception:return self.send_error(400)
  with lock:
   now=time.monotonic()
   for key in list(rooms):
    users=rooms[key]
    for uid in list(users):
     if now-users[uid][0]>3:del users[uid]
    if not users:del rooms[key]
   if room not in rooms and len(rooms)>=24:return self.send_error(503)
   users=rooms.setdefault(room,{})
   if pid not in users and len(users)>=16:return self.send_error(503)
   users[pid]=(now,out)
   body=json.dumps([u[1] for k,u in users.items() if k!=pid]).encode()
  self.respond(body)
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--bind',default='127.0.0.1')
 parser.add_argument('--port',type=int,default=8080)
 args=parser.parse_args()
 ThreadingHTTPServer((args.bind,args.port),Server).serve_forever()
