from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from storage import Store,dump,check,pics
import os, json, secrets, re, webbrowser,sys
from cryptography.exceptions import InvalidTag

def create(root,port=0):
    store=Store(root)
    token=secrets.token_urlsafe(32)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def send(self,data,kind='application/json',code=200):
            self.send_response(code)
            self.send_header('Content-Type',kind)
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('X-Frame-Options','DENY')
            self.end_headers()
            self.wfile.write(data)
        def allowed(self):
            return self.headers.get('Host')==host and self.path.startswith('/'+token+'/')
        def do_GET(self):
            if not self.allowed():return self.send_error(404)
            route=self.path[len(token)+2:]
            if not route:return self.send(Path(__file__).with_name('WorkMate.html').read_bytes(),'text/html; charset=utf-8')
            m=re.fullmatch('(photo|thumb)/([a-f0-9]{64})',route)
            if m:
                f=store.photo(m[2],m[1]=='thumb')
                if f.is_file():return self.send(f.read_bytes(),'image/jpeg')
            self.send_error(404)
        def do_POST(self):
            if not self.allowed() or self.headers.get('Origin')!='http://'+host or self.headers.get('Content-Type')!='application/json':
                return self.send_error(403)
            try:
                n=int(self.headers['Content-Length'])
                check(0<n<=256*1024*1024,'Max upload 256 MiB / 单次上限 256 MiB')
                x=json.loads(self.rfile.read(n))
                with store.lock: result=run(self.path[len(token)+2:],x)
                data=dump(result)
            except InvalidTag:
                return self.send(dump({'error':'Wrong password or damaged backup / 密码不正确或备份损坏'}),code=400)
            except Exception as e:
                msg=str(e) if isinstance(e,ValueError) and ' / ' in str(e) else 'Check files, format and disk space / 请检查文件、格式及磁盘空间'
                return self.send(dump({'error':msg}),code=400)
            self.send(data)
    def run(route,x):
        if route=='export':return store.export()
        if route=='save':store.save(x['data'],x['rev'],x.get('replace') is True)
        elif route=='unlock':
            store.unlock(x['folder'].strip(),x['password'],x['create'])
            if x['create']:store.backup(store.read()[1])
        elif route=='lock':store.key=store.remote=None
        elif route=='backup':store.backup(store.read()[1])
        elif route in ('verify','restore'):
            data=store.inspect(x['name'],x['external'],route=='restore')
            if route=='verify':return {'clients':len(data['clients']),'jobs':len(data['jobs']),'photos':sum(1 for p in pics(data))}
            store.save(data,x['rev'],True)
        elif route!='load': raise ValueError()
        rev,d=store.read()
        remote=[]
        warning=store.warning
        if store.key:
            try: remote=store.history(True)
            except Exception: warning+=' External folder offline / 外部目录离线'
        return dict(rev=rev,data=d,local=store.history(False),remote=remote,folder=store.folder(),unlocked=bool(store.key),warning=warning,root=str(store.root))
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    host='127.0.0.1:'+str(server.server_port)
    server.url='http://'+host+'/'+token+'/'
    return server

if __name__=='__main__':
    root=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'LocalVault'/'WorkMate'
    try:srv=create(root,8876)
    except OSError:
        sys.exit('Port 8876 busy. Close the previous WorkMate server before restarting.')
    print('WorkMate 0.5 | Close this window to stop the local server. Keep this session URL private.')
    print(srv.url)
    webbrowser.open(srv.url)
    try:srv.serve_forever()
    except KeyboardInterrupt:pass
    finally:srv.server_close()

