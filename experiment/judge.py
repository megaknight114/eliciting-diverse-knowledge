from design import *
import itertools,collections,random,math,statistics as st,re,json,csv
from pathlib import Path
assert len(set(faults))==30
# With a hidden clock, static_time and immortal are observationally identical.
faults=[f for f in faults if f!='static_time']
def run(row,f='ok'):
 d=collections.OrderedDict()
 t=0; y=[]
 def drop():
  if d:d.popitem(last=f=='mru')
 for i,op in enumerate(row,1):
  a,k=op[:2]
  expired=[b for b,(_,e,_) in d.items() if e+(f=='late')-(f=='early')<=t]
  if f=='evict_before_expire' and a=='P' and k not in d and len(d)==3:drop()
  if f=='clear_on_expiry' and expired:d.clear()
  if f!='immortal':
   for b in expired:
    if not (f=='lazy_overwrite' and a=='P' and b==k):d.pop(b,None)
  if a=='T':
   t={'unit_time':t+1,'static_time':t,'reset_time':int(k)}.get(f,t+int(k));continue
  if a=='D':
   if f=='del_all':d.clear()
   elif f=='del_oldest':drop()
   elif f!='no_del':d.pop(k,None)
   continue
  if a=='G':
   if k not in d:
    y.append(-1)
    if f=='clear_on_miss':d.clear()
   else:
    v,e,x=d[k];y.append(v)
    if f not in ('fifo','no_get_touch'):d.move_to_end(k)
    if f=='refresh':d[k]=(v,t+x,x)
    if f=='consume':d.pop(k)
   continue
  x=int(op[2]);e=t+x;v=i
  if f=='absolute':e=x
  if f=='ttl_one':e=t+1
  cap=2 if f=='cap2' else 4 if f=='cap4' else 3
  if len(d)>=cap and (k not in d or f=='evict_on_update'):
   if f=='second_lru':d.pop(list(d)[1])
   else:drop()
  if k in d:
   ov,oe,ox=d[k]
   if f=='ignore_update':continue
   if f=='old_value':v=ov
   if f=='old_ttl':e=oe
   if f=='add_ttl':e=oe+x
   if f=='max_ttl':e=max(e,oe)
   if f=='lazy_overwrite' and oe<=t:del d[k];continue
   if f not in ('fifo','no_put_touch'):d.move_to_end(k)
  d[k]=v,e,x
 return tuple(y)
def valid(row):
 return 6<=len(row)<=12 and all(re.fullmatch('P[a-e][1-4]|[GD][a-e]|T[1-4]',o) for o in row) and row[-1][0]=='G' and sum(o[0]=='G' for o in row)>=2
def parse(y):
 lines=[x.strip().split() for x in y.splitlines() if x.strip() and not x.strip().startswith(chr(96)*3)][:8]
 return [x for x in lines if valid(x)]
def evaluate(rows):
 res=[tuple(run(row,f) for row in rows) for f in ['ok']+faults]
 hits=[f for f,r in zip(faults,res[1:]) if r!=res[0]]
 return dict(ops=sum(map(len,rows)),valid=len(rows),hits=len(hits),distinct=len(set(res))-1,detected=' '.join(hits))
def randrow(r):
 def key():return r.choice('abcde')
 def x():return str(r.randrange(1,5))
 while True:
  row=[r.choice(['P'+key()+x(),'P'+key()+x(),'G'+key(),'G'+key(),'T'+x(),'D'+key()]) for _ in range(11)]+['G'+key()]
  if valid(row):return row
def check():
 assert len(set(faults))==29
 for row,ans in [('Pa2 T1 Ga T1 Ga',(1,-1)),('Pa1 Pb2 Pc3 Ga Pd2 Gb Ga',(1,-1,1)),('Pa1 T1 Pa2 Ga Da Ga',(3,-1)),('Pa2 Pb1 Pc1 Pa4 Pd2 Ga Gb',(4,-1))]:
  assert run(row.split())==ans
 r=random.Random(401)
 witnesses={}
 for i in range(20000):
  row=randrow(r)
  assert run(row,'immortal')==run(row,'static_time')
  for f in faults:
   if f not in witnesses and run(row,f)!=run(row):witnesses[f]=row
  if len(witnesses)>=len(faults):
   if i%5==0:
    if evaluate(witnesses.values())['distinct']==29:break
    witnesses['extra_'+str(i)]=row
 print(i,evaluate(witnesses.values()))
 assert evaluate(witnesses.values())['distinct']==29
 Path('witnesses.json').write_text(json.dumps(witnesses,indent=1))
def save(data,p):
 with open(p+'.csv','w') as fh:
  w=csv.DictWriter(fh,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def analyse(prefix='trial'):
 data=[d for p in sorted(Path('.').glob(prefix+'*.jsonl')) for d in map(json.loads,p.open())]
 results=[{**{k:v for k,v in d.items() if k!='out'},**evaluate(parse(d['out']))} for d in data]
 save(results,prefix+'_individual')
 summary=[]
 for think in sorted(set(d['think'] for d in data)):
  for arm in extra:
   sub=[d for d in results if (d['think'],d['arm'])==(think,arm)]
   if not sub:continue
   rows=[r for d in data if (d['think'],d['arm'])==(think,arm) for r in parse(d['out'])]
   entry=dict(think=think,arm=arm,n=len(sub),**{k:round(st.mean(d[k] for d in sub),3) for k in ('ops','valid','hits','distinct','forced','nt','length') if k in sub[0]},union=evaluate(rows)['hits'])
   for m in (1,4,8):
    if len(rows)<m:continue
    counts=collections.Counter(f for row in rows for f in evaluate([row])['detected'].split())
    entry['matched'+str(m)]=round(sum(1-math.comb(len(rows)-v,m)/math.comb(len(rows),m) for v in counts.values()),3)
   print(entry,[z['hits'] for z in sub])
   summary.append(entry)
 if summary:
  fields=dict.fromkeys(k for d in summary for k in d)
  save([{**fields,**d} for d in summary],prefix+'_summary')
if __name__=='__main__':
 import sys
 if 'check' in sys.argv:check()
 else:analyse(sys.argv[1] if len(sys.argv)>1 else 'trial')
