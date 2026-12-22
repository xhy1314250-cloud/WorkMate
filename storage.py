"""Local WorkMate store. Only serve through the loopback application."""
from pathlib import Path
from datetime import datetime,date
from contextlib import closing
import base64, hashlib, io, json, os, re, secrets, sqlite3, tempfile, threading
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

PREFIX='data:image/jpeg;base64,'
def dump(x):
    return json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
def sha(data):
    return hashlib.sha256(data).hexdigest()
def check(ok,msg='Invalid data / 数据格式错误'):
    if not ok: raise ValueError(msg)
def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as t:
        tmp=Path(t.name)
        try:
            t.write(data)
            t.flush()
            os.fsync(t.fileno())
        except Exception:
            t.close()
            tmp.unlink(missing_ok=True)
            raise
    try: os.replace(tmp,path)
    finally: tmp.unlink(missing_ok=True)
def seal(key,name,data):
    nonce=secrets.token_bytes(12)
    return nonce+key.encrypt(nonce,data,name.encode())
def unseal(key,name,data):
    return key.decrypt(data[:12],data[12:],name.encode())
def stamp():
    return datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+secrets.token_hex(3)
def valid_id(s):
    return isinstance(s,str) and re.fullmatch('[0-9a-f-]{36}',s)
def valid_hash(s):
    return isinstance(s,str) and re.fullmatch('[0-9a-f]{64}',s)
def pics(d):
    for j in d['jobs']: yield from j['pics']
def validate(d):
    check(d['version']==1 and isinstance(d['company'],dict))
    check(all(isinstance(x,str) for x in d['company'].values()))
    cs,js=set(),set()
    for c in d['clients']:
        check(valid_id(c['id']) and c['id'] not in cs and c['name'] and all(isinstance(v,str) for v in c.values()))
        cs.add(c['id'])
    for j in d['jobs']:
        check(valid_id(j['id']) and j['id'] not in js and j['cid'] in cs)
        js.add(j['id'])
        check(type(j['t'])==int and 0<=j['t']<35)
        check(j['status'] in ('Scheduled','Quoted','In progress','Completed'))
        check(all(type(j[k])==int and 0<=j[k]<=9007199254740991 for k in ('amount','paid','cost')) and j['paid']<=j['amount'])
        check(isinstance(j['time'],str) and isinstance(j['pics'],list) and isinstance(j['answers'],list))
        check(all(isinstance(v,str) for v in j['answers']))
        date.fromisoformat(j['date'])
        for k in ['finished','paydate']:
            if j.get(k):date.fromisoformat(j[k])
    for p in pics(d):
        check(isinstance(p['src'],str) and p['tag'] in ('Before','During','After') and isinstance(p['caption'],str))

def photoid(p):
    s=p['src']
    check(s.startswith('photo/') and valid_hash(s[6:]))
    return s[6:]

class Store:
    def __init__(self,root):
        self.root=Path(root).resolve()
        self.root.mkdir(parents=True,exist_ok=True)
        self.db=self.root/'workmate.sqlite3'
        self.local=self.root/'History'
        self.photos=self.root/'Photos'
        self.settings=self.root/'backup-folder.txt'
        self.lock=threading.RLock()
        self.remote=self.key=None
        self.warning=''
        with closing(sqlite3.connect(self.db)) as c,c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS profile(id INTEGER PRIMARY KEY, rev INTEGER, payload BLOB);
            CREATE TABLE IF NOT EXISTS clients(id TEXT PRIMARY KEY, payload BLOB);
            CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, client_id TEXT REFERENCES clients(id), day TEXT, payload BLOB);
            CREATE INDEX IF NOT EXISTS visits ON jobs(day);
            """)
            c.execute("INSERT OR IGNORE INTO profile VALUES(1,0,?)",(dump({'trade':'Gardening'}),))
    def read(self):
        with closing(sqlite3.connect(self.db)) as c:
            c.execute('BEGIN')
            rev,co=c.execute('SELECT rev,payload FROM profile').fetchone()
            d={'version':1,'company':json.loads(co)}
            for t in ['clients','jobs']:
                d[t]=[json.loads(r[0]) for r in c.execute('SELECT payload FROM '+t+' ORDER BY rowid')]
            return rev,d
    def photo(self,h,small=False):
        check(valid_hash(h))
        return self.root/('Thumbs' if small else 'Photos')/(h+'.jpg')
    def put(self,raw):
        h=sha(raw)
        with Image.open(io.BytesIO(raw)) as im:
            check(im.format=='JPEG' and im.width*im.height<=18000000)
            im.load()
            im.thumbnail((360,360))
            buf=io.BytesIO()
            im.convert('RGB').save(buf,'JPEG',quality=80)
        for small,b in [(False,raw),(True,buf.getvalue())]:
            f=self.photo(h,small)
            if not f.exists() or sha(f.read_bytes())!=sha(b): atomic(f,b)
        return h
    def export(self):
        _,d=self.read()
        for p in pics(d):
            h=photoid(p)
            raw=self.photo(h).read_bytes()
            check(sha(raw)==h,'Photo damaged / 照片损坏')
            p['src']=PREFIX+base64.b64encode(raw).decode()
        return d
    def save(self,d,rev,replace=False):
        validate(d)
        current,old=self.read()
        check(current==rev,'Reload first / 数据已在其他窗口更新，请刷新')
        for p in pics(d):
            if p['src'].startswith(PREFIX):
                p['src']='photo/'+self.put(base64.b64decode(p['src'][len(PREFIX):],validate=True))
            else: check(self.photo(photoid(p)).is_file(),'Missing photo / 缺少照片')
        if replace and current:
            self.snapshot(old,False)
        with closing(sqlite3.connect(self.db)) as c,c:
            c.execute('PRAGMA foreign_keys=ON')
            c.execute('BEGIN IMMEDIATE')
            check(c.execute('UPDATE profile SET rev=rev+1,payload=? WHERE id=1 AND rev=?',(dump(d['company']),rev)).rowcount==1,'Stale window / 请刷新页面')
            if replace:
                c.execute('DELETE FROM jobs')
                c.execute('DELETE FROM clients')
            else:
                for table in ('clients','jobs'):
                    check({r['id'] for r in old[table]}<={r['id'] for r in d[table]})
            c.executemany('INSERT INTO clients VALUES(?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload WHERE payload!=excluded.payload',[(r['id'],dump(r)) for r in d['clients']])
            c.executemany('INSERT INTO jobs VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET client_id=excluded.client_id,day=excluded.day,payload=excluded.payload WHERE payload!=excluded.payload',[(r['id'],r['cid'],r['date'],dump(r)) for r in d['jobs']])
        self.backup(d)
    def folder(self):
        return self.settings.read_text(encoding='utf8') if self.settings.is_file() else ''
    def unlock(self,folder,password,create=False):
        check(len(password)>=10,'Use 10+ characters / 密码至少 10 位')
        check(folder and not folder.startswith(('\\\\','//')) and Path(folder).is_absolute())
        parent=Path(folder).resolve()
        check(parent.is_dir(),'Folder unavailable / 文件夹不可用')
        path=parent/'WorkMate-Vault'
        check(not path.resolve().is_relative_to(self.root),'Choose a different folder / 请选其他目录')
        header=path/'vault.json'
        if not header.exists():
            check(create and not path.exists(),'Vault not found / 未找到备份库')
            path.mkdir()
            salt=os.urandom(16)
        else:
            salt=bytes.fromhex(json.loads(header.read_bytes())['salt'])
        key=AESGCM(Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(password.encode()))
        if header.exists():
            check(unseal(key,'header',bytes.fromhex(json.loads(header.read_bytes())['check']))==b'WorkMate04')
        else:
            atomic(header,dump({'version':1,'salt':salt.hex(),'check':seal(key,'header',b'WorkMate04').hex()}))
        atomic(self.settings,str(parent).encode())
        self.remote=path
        self.key=key
        self.header=sha(header.read_bytes())
        self.warning=''
    def verified_remote(self):
        check(self.key and sha((self.remote/'vault.json').read_bytes())==self.header,'Unlock vault / 请重新解锁')
        return self.remote
    def history(self,external):
        folder=(self.verified_remote()/'History') if external else self.local
        return sorted([f.name for f in folder.glob('*.wm') if re.fullmatch(r'\d{8}-\d{6}-\d{6}-[a-f0-9]{6}\.wm',f.name)],reverse=True)
    def snapshot(self,d,external):
        folder=self.local
        name=stamp()+'.wm'
        if external:
            dest=self.verified_remote()
            folder=dest/'History'
            for h in {photoid(p) for p in pics(d)}:
                f=dest/'Photos'/(h+'.bin')
                if f.is_file():continue
                raw=self.photo(h).read_bytes()
                check(sha(raw)==h)
                atomic(f,seal(self.key,h,raw))
                check(sha(unseal(self.key,h,f.read_bytes()))==h)
        data=dump(d)
        packet=dump({'sha256':sha(data),'data':d})
        if external: packet=seal(self.key,name,packet)
        atomic(folder/name,packet)
        check((folder/name).read_bytes()==packet)
        if not external:
            # Retain the most recent 30 saves, then last per day, week and month.
            days,weeks,months=set(),set(),set()
            for i,n in enumerate(self.history(False)):
                day=datetime.strptime(n[:8],'%Y%m%d').date()
                keep=i<30
                for seen,k,limit in [(days,day,7),(weeks,day.isocalendar()[:2],4),(months,n[:6],12)]:
                    if k not in seen and len(seen)<limit:
                        seen.add(k)
                        keep=True
                if not keep:(folder/n).unlink()
    def backup(self,d):
        self.warning=''
        for ext in ([False,True] if self.key else [False]):
            try:self.snapshot(d,ext)
            except Exception:
                self.warning+=('External backup failed / 外部备份失败 ' if ext else 'Local backup failed / 本机备份失败 ')
    def inspect(self,name,external,install=False):
        check(name in self.history(external))
        folder=self.remote/'History' if external else self.local
        raw=(folder/name).read_bytes()
        packet=json.loads(unseal(self.key,name,raw) if external else raw)
        d=packet['data']
        check(sha(dump(d))==packet['sha256'])
        validate(d)
        for h in {photoid(p) for p in pics(d)}:
            raw=unseal(self.key,h,(self.remote/'Photos'/(h+'.bin')).read_bytes()) if external else self.photo(h).read_bytes()
            check(sha(raw)==h,'Photo verification failed / 照片校验失败')
            if install:self.put(raw)
        return d

