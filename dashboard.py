from ports import MATRIX, BRIDGE, DASHBOARD
import json, os, secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from routing import Router

ROOT=Path(__file__).resolve().parent
TOKEN=secrets.token_urlsafe(32)

class Dashboard(BaseHTTPRequestHandler):
    def allowed(self):
        host='127.0.0.1:'+str(self.server.server_port)
        return self.headers.get('Host')==host and self.headers.get('Origin','http://'+host)=='http://'+host

    def respond(self,body,code=200,html=False):
        out=body.encode() if html else json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type',('text/html' if html else 'application/json')+'; charset=utf-8')
        self.send_header('Content-Length',str(len(out)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'unsafe-inline'; script-src 'nonce-"+TOKEN+"'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args):
        pass

class LiveDashboard(Dashboard):
    def do_GET(self):
        if not self.allowed():return self.send_error(403)
        if self.path=='/':
            return self.respond((ROOT/'live.html').read_text().replace('__TOKEN__',TOKEN),html=True)
        if self.path=='/live':
            if self.headers.get('X-Session')!=TOKEN:return self.send_error(403)
            return self.respond(self.server.router.status())
        self.send_error(404)
    def do_POST(self):
        if not self.allowed() or self.headers.get('X-Session')!=TOKEN or self.path!='/control':
            return self.send_error(403)
        n=int(self.headers.get('Content-Length',0))
        if not 0<n<128:return self.send_error(400)
        op=self.rfile.read(n).decode()
        w=self.server.router
        with w.db:
            if op in ['pause','resume']:w.set('paused',op=='pause')
            elif op in ['receive','both']:w.set('replies',op=='both')
            elif op=='unlock':w.set('lock',None)
            elif op!='cancel':return self.send_error(400)
            import time
            w.set('switch',time.time())
            w.set('pending',None)
        self.respond(w.status())

if __name__=='__main__':
    os.umask(0o077)
    with HTTPServer(('127.0.0.1',DASHBOARD),LiveDashboard) as server:
        server.router=Router()
        server.serve_forever()
