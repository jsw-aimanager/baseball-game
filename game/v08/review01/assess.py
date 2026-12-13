"""Acceptance checks for an isolated migration of partner aim; retain negative results."""
import json,math
def read(name):return json.load(open(('exact/' if name.endswith('-next') else '')+name+'.json'))
def same(a,b):
 return all(a['release'][k]==b['release'][k] for k in ['p','v','w','q'])
def last(r):return r['aims'][-1]
def cmp(x,y):return math.dist(x,y)<1e-8
def difference(x,y):return [a-b for a,b in zip(x,y)]
for tag in ['base','next']:
 runs=read('authority-'+tag)
 for mode in ['standing','pre']:
  a,b,c=[r for r in runs if r['mode']==mode]
  assert [r['node'] for r in [a,b,c]]==['control','legacy','skin']
  moved,fixed=(b,c) if tag=='base' else (c,b)
  frame='old' if tag=='base' else 'spine2'
  assert cmp(last(a)['target'],last(fixed)['target']) and same(a,fixed)
  assert not same(a,moved)
  assert cmp(difference(last(moved)['target'],last(a)['target']),difference(last(moved)[frame],last(a)[frame]))
  print(tag,mode,'reads',frame,'y',round(last(a)['target'][1],4))
for file,n in [('chest',9),('preflight',36)]:
 old,new=[read(file+'-'+tag) for tag in ['base','next']]
 assert len(old)==len(new)==n
 for a,b in zip(old,new):
  for k in ['distance','mode','speed','down']:assert a.get(k)==b.get(k)
  if a['mode']=='pre':
   assert last(b)['low']>.95 and not same(a,b)
   assert math.dist(last(b)['spine2'],last(b)['target'])<.025
   assert b['release']['w']==a['release']['w'] or b['release']['params']==a['release']['params']
  else:
   assert same(a,b) and a['owner']==b['owner']
   assert [(s['ms'],s['p']) for s in a['samples']]==[(s['ms'],s['p']) for s in b['samples']]
 for tag,rows in [('base',old),('next',new)]:
  print(file,tag,'caught',[(r['distance'],r['mode'],r.get('speed',60),r.get('down')) for r in rows if r['owner']=='player'])
for tag in ['base','next']:
 failures=[r['kind'] for r in read('rear-'+tag) if not r['pass']]
 print(tag,'known failures',failures)
 if failures!=['rear-deeper']:raise ValueError('Unexpected change to contact results')
print('Partner aim checks complete. Separate rear-deeper failure remains.')
