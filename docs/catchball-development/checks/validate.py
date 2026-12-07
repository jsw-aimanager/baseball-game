"""Document-only QA; stdlib, run from any directory in a complete checkout.
Does not run game builders or edit game/lab. An optional baseline JSON path can
verify both tracked and untracked game/lab bytes before/after this docs task.
"""
from pathlib import Path
import hashlib,json,re,sys,unicodedata
from urllib.parse import urlsplit,unquote
HERE=Path(__file__).resolve().parent;DOC=HERE.parent;REPO=DOC.parent.parent
files=sorted(DOC.glob('[0-9][0-9]-*.md'));errors=[];links=[];external=set()
expected=[f'{i:02}' for i in range(13)]
assert [p.name[:2] for p in files]==expected
text={p.name:p.read_bytes().decode('utf-8',errors='strict') for p in files}
for name,s in text.items():
 if '\ufffd' in s or '\x00' in s:errors.append([name,'replacement/null character'])
 if unicodedata.normalize('NFC',name)!=name:errors.append([name,'filename is not NFC'])
 for raw in re.findall(r'\]\(([^)]+)\)',s):
  u=urlsplit(raw)
  if u.scheme in ('http','https'):external.add(raw);continue
  if u.scheme:errors.append([name,'unexpected link scheme',raw]);continue
  target=(DOC/unquote(u.path)).resolve() if u.path else DOC/name
  exists=target.exists();links.append({'from':name,'href':raw,'exists':exists,'in_docs':target.is_relative_to(DOC)})
  if not exists:errors.append([name,'missing relative link',raw])
 # All table rows in this set use no escaped vertical bars.
 current=None
 for line in s.splitlines():
  if line.startswith('|'):
   count=line.count('|')
   if current is None:current=count
   if count!=current:errors.append([name,'table column mismatch',line[:100]])
  else:current=None
 if not name.startswith('00-') and '(00-절대지침.md)' not in s:errors.append([name,'missing entry backlink'])
common=text['09-공통계약과통합인수.md'];alltext='\n'.join(text.values())
contracts=sorted(set(re.findall(r'\bC-[A-Z]+\b',alltext)))
metrics=sorted(set(re.findall(r'\bM-[A-Z]+\b',alltext)))
for id in contracts+metrics:
 if id not in common:errors.append(['09','undefined shared id',id])
for id in metrics:
 if common.count('| '+id+' |')!=1:errors.append(['09','metric definition must be unique',id])
 for name,s in text.items():
  if not name.startswith('09-') and '| '+id+' |' in s:errors.append([name,'duplicated metric definition',id])
for i in range(1,18):
 if f'| S{i:02} |' not in common:errors.append(['09','missing scenario',f'S{i:02}'])
motion=text['10-상세모션사전.md'];motionids=re.findall(r'^\| ([A-Z]+(?:-[A-Z0-9]+)+)\s',motion,re.M)
if len(set(motionids))!=len(motionids):errors.append(['10','duplicate motion id'])
for id in ['RDY-01','MOV-SL','MOV-SR','MOV-CL','MOV-CR','TRK-UP','TRK-SL','TRK-SR','DIV-L','DIV-R','DIV-F','DIV-LAND','DIV-ROLL','DIV-PROTECT','DIV-FAIL','DIV-GETUP','JMP-1','JMP-2','JMP-LAND','CAT-IMPACT','CAT-HOLD','XTR-01','AVD-01','THR-W','THR-S','THR-P','THR-MF','THR-MB','THR-ML','THR-MR','DEF-READY','DEF-FIRST','DEF-FR','DEF-FH','DEF-BH','DEF-CHG','DEF-DROP','SCP-PRE','SCP-SHORT','PKP-ROLL','PKP-REST']+[f'CAT-{x}{y}' for x in 'LCR' for y in 'HML']:
 if id not in motionids:errors.append(['10','missing requested motion',id])
for name in ['00-절대지침.md','02-사람모션과디자인.md','10-상세모션사전.md']:
 for required in ['오른손 글러브','왼손 송구','홀드','송구 입력']:
  if required not in text[name]:errors.append([name,'missing handedness/hold rule',required])
protected={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for root in ['game','lab'] for p in (REPO/root).rglob('*') if p.is_file()}
unchanged=None
if len(sys.argv)>1:
 baseline=json.loads(Path(sys.argv[1]).read_text());unchanged=protected==baseline
 if not unchanged:errors.append(['protected files','game/lab bytes changed'])
result={'baselineSHA':'953ed9193511ad426e89c57aa8bf0d1865a38f7f','documents':len(files),'utf8':True,'relativeLinks':len(links),'internalDocumentLinks':sum(x['in_docs'] for x in links),'externalURLs':len(external),'sharedContracts':contracts,'sharedMetricDefinitions':metrics,'motionIDs':motionids,'motionCount':len(motionids),'protectedGameLabFiles':len(protected),'gameLabUnchanged':unchanged,'errors':errors,'limitations':['No new game implementation/native playback/real-device performance tested','External sources were manually inspected to the stated depth; inaccessible sources remain identified','First-cycle and full motion/art acceptance remain future work']}
(HERE/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['motionIDs','sharedContracts','sharedMetricDefinitions','limitations']},ensure_ascii=False))
if errors:raise SystemExit(1)
