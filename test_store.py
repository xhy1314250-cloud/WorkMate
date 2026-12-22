from storage import Store,photoid
from cryptography.exceptions import InvalidTag
from pathlib import Path
import tempfile, json, base64,io
from PIL import Image
def run():
    with tempfile.TemporaryDirectory() as temp:
        a=Path(temp)
        data=Store(a/'PC1')
        cloud=a/'External'
        cloud.mkdir()
        b=io.BytesIO()
        Image.new('RGB',(600,400),'green').save(b,'JPEG')
        src='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
        cid='f'*36
        doc={'version':1,'company':{'name':'Demo'},'clients':[{'id':cid,'name':'Client'}],'jobs':[dict(id='a'*36,cid=cid,t=0,date='2026-12-18',time='14:00',amount=300,paid=0,cost=0,status='Completed',answers=[],pics=[dict(src=src,tag='After',caption='garden')]*2)]}
        doc=json.loads(json.dumps(doc))
        data.save(doc,0,True)
        assert len(list(data.photos.glob('*.jpg')))==1
        h=photoid(doc['jobs'][0]['pics'][0])
        assert Image.open(data.photo(h,True)).width==360
        assert data.export()['jobs'][0]['pics'][0]['src']==src
        data.unlock(str(cloud),'demo-password',True)
        doc['company']['name']='New'
        data.save(doc,1)
        snap=data.history(True)[0]
        old=data.history(False)[-1]
        assert data.inspect(old,False)['company']['name']=='Demo'
        try:data.save(doc,1)
        except ValueError:pass
        else:raise AssertionError()
        other=Store(a/'PC2')
        try:other.unlock(str(cloud),'wrong-password')
        except InvalidTag:pass
        else:raise AssertionError()
        other.unlock(str(cloud),'demo-password')
        other.save(other.inspect(snap,True,True),0,True)
        assert other.export()==data.export()
        f=cloud/'WorkMate-Vault'/'Photos'/(h+'.bin')
        f.write_bytes(f.read_bytes()[:-8])
        try:other.inspect(snap,True)
        except InvalidTag:pass
        else:raise AssertionError()
        cloud.rename(a/'Unavailable')
        data.save(doc,2)
        assert data.warning and data.read()[0]==3
        for i in range(31):data.save(doc,i+3)
        assert len(data.history(False))==30
        print('PASS: dedup, thumbnail, JSON, local history, conflict, password, second PC, corruption, offline, retention')
if __name__=='__main__':run()


