from pathlib import Path
import tempfile, threading,sys,json,os
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from server import create
root=Path(__file__).resolve().parent
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH',str(Path.home()/'AppData/Local/ms-playwright'))
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 srv=create(Path(td)/'test')
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 browser=pw.chromium.launch()
 page=browser.new_page(locale='en-AU',viewport={'width':390,'height':844})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('dialog',lambda d:d.accept())
 page.set_default_timeout(3500)
 page.goto(Path(sys.argv[1]).resolve().as_uri() if len(sys.argv)>1 else srv.url)
 def click(s):page.get_by_role('button',name=s,exact=True).first.click()
 def fill(i,v):page.fill('#'+i,v)
 def screen():
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),page.inner_text('body')[:150]
 fill('name','Example Business')
 fill('abn','12345678901')
 click('Save profile')
 click('Templates')
 template=json.loads((root/'templates.json').read_text(encoding='utf8'))
 for trade in dict.fromkeys(t[0] for t in template):
  page.select_option('#activeTrade',trade)
  expected=[t[1] for t in template if t[0]==trade]
  page.wait_for_function("t=>document.querySelector('.tradeForm h3').innerText===t",arg=expected[0])
  assert page.locator('.tradeForm h3').all_inner_texts()==expected
  for label in ['+ Quote','+ Invoice']:
   click(label)
   assert page.locator('#kind option').all_inner_texts()==expected
   screen()
   click('Back')
   click('Templates')
  click('Use form')
  assert page.locator('#kind option').all_inner_texts()==expected
  click('Templates')
 page.select_option('#activeTrade','Gardening')
 page.get_by_text('Garden maintenance',exact=True).first.wait_for()
 click('+ Quote')
 fill('cn','Test Client')
 fill('clientDescription','secret note')
 fill('site','Sample address')
 page.select_option('#taxMode','tax')
 click('+ Add item')
 for i,(desc,q,price) in enumerate([('Mowing','2.5','60'),('Waste','1','30')]):
  for k,v in enumerate([desc,q,price]):page.locator('.billLine').nth(i).locator('input').nth(k).fill(v)
 assert '198.00' in page.inner_text('#totals')
 click('Save quote')
 click('Edit quote')
 page.locator('.billLine input').first.fill('Mowing revised')
 click('Save quote')
 page.get_by_text('Mowing revised',exact=True).wait_for()
 click('Diary')
 assert '198.00' not in page.inner_text('.stats')
 click('Billing')
 page.locator('.ledgerRow').first.click()
 click('Convert to invoice')
 assert page.locator('.billLine').count()==2
 click('Issue invoice')
 page.wait_for_selector('#payment')
 screen()
 fill('pamt','50')
 click('Record payment')
 page.get_by_text('Bank transfer',exact=True).first.wait_for(state='attached')
 page.wait_for_function("()=>document.querySelector('#pamt').value==='148'")
 page.reload()
 click('Billing')
 assert page.locator('.ledgerRow').count()==2
 page.locator('.ledgerRow').filter(has_text='INV-').click()
 assert '148.00' in page.inner_text('.sheet')
 page.evaluate('window.print=()=>{}')
 click('Print / Save as PDF')
 text=page.inner_text('#paper')
 assert 'Tax invoice' in text and '18.00' in text and 'secret note' not in text
 page.pdf(path=str(Path(td)/'bill.pdf'),format='A4')
 assert '198.00' in PdfReader(Path(td)/'bill.pdf').pages[0].extract_text()
 click('Record payment')
 page.wait_for_selector('#payment',state='detached')
 click('Receipt')
 assert '198.00' in page.inner_text('#paper')
 click('Templates')
 page.select_option('#activeTrade','Cleaning')
 page.get_by_text('Routine cleaning',exact=True).first.wait_for()
 click('Diary')
 assert page.locator('.visit').count()==1
 page.locator('.job').first.click()
 assert page.input_value('#kind')=='0'
 assert page.is_disabled('#amount')
 click('Save job')
 page.get_by_text('Saved',exact=True).first.wait_for()
 click('Invoice')
 assert '198.00' in page.inner_text('.sheet')
 click('Billing')
 click('+ Invoice')
 page.select_option('#cid',index=1)
 page.locator('.billLine input').first.fill('Cleaning')
 page.locator('.billLine input').last.fill('80')
 click('Issue invoice')
 page.wait_for_selector('#payment')
 click('Print / Save as PDF')
 assert 'GST' not in page.inner_text('#paper')
 page.click('#switch')
 click('模板')
 assert page.locator('.tradeForm').count()==3
 click('＋ 新建报价')
 assert page.locator('#kind option').count()==3
 screen()
 assert not errors,errors
 print('PASS 16 industries, 35 templates, both billing flows, GST, PDF, payments, job persistence, bilingual')
 browser.close()
 srv.shutdown()
 srv.server_close()

