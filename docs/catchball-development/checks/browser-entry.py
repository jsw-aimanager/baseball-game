from pathlib import Path
from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright
from urllib.parse import unquote,urlsplit,quote
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import functools,json,tempfile,os
root=Path(__file__).resolve().parents[3];docs=root/'docs/catchball-development';temp=Path(tempfile.mkdtemp(prefix='catchball-doc-preview-'));temp.mkdir(exist_ok=True)
md=MarkdownIt('commonmark').enable('table');files=sorted(docs.glob('[0-9][0-9]-*.md'))
for f in files:
 tokens=md.parse(f.read_text())
 for t in tokens:
  for c in t.children or []:
   if c.type!='link_open':continue
   href=c.attrGet('href');u=urlsplit(href)
   if u.scheme:continue
   target=(docs/unquote(u.path)).resolve()
   if target.parent==docs and target.suffix=='.md':href=quote(target.with_suffix('.html').name)
   else:href='https://github.com/jsw-aimanager/baseball-game/blob/953ed9193511ad426e89c57aa8bf0d1865a38f7f/'+quote(str(target.relative_to(root)))
   c.attrSet('href',href)
 html=md.renderer.render(tokens,md.options,{})
 (temp/f.with_suffix('.html').name).write_text('<!doctype html><meta charset="utf-8"><style>body{font:17px sans-serif;max-width:1100px;margin:30px auto;line-height:1.65}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:8px}a{color:#1761a8}</style>'+html)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(temp)));Thread(target=srv.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(srv.server_port)+'/'
result={'entry':'00-절대지침.md','renderer':'markdown-it-py 4.3.0 commonmark+table, temporary HTML','scope':'document entry/navigation only; not game playback','pages':[],'errors':[]}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1360,'height':900});page.on('pageerror',lambda e:result['errors'].append(str(e)))
 for f in files[1:]:
  page.goto(base+quote(files[0].with_suffix('.html').name));page.locator('a[href="'+quote(f.with_suffix('.html').name)+'"]').first.click();h=page.locator('h1').inner_text();assert h.startswith(f.name[:2]),h;assert page.locator('table').count()>0 if '\n| ' in f.read_text() else True;result['pages'].append({'id':f.name[:2],'h1':h,'bodyCharacters':len(page.locator('body').inner_text()),'tables':page.locator('table').count()});page.locator('a[href="'+quote(files[0].with_suffix('.html').name)+'"]').first.click();assert page.locator('h1').inner_text().startswith('00')
 b.close()
srv.shutdown();assert not result['errors'];(docs/'checks/browser-entry.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
