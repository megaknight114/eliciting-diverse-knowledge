"""Post-hoc regrouping. No model or network required. Each input answer is used once per partition."""
from judge import *
from functools import reduce
import operator
def read_rows(d):
 lines=[l.split() for l in d['out'].splitlines() if l.strip() and not l.strip().startswith(chr(96)*3)][:8]
 assert [r for r in lines if valid(r)]==parse(d['out'])
 return [r if valid(r) else [] for r in lines]+[[]]*(8-len(lines))
def run_group(name,arm,group):
 rows=[read_rows(d) for d in group]
 n=len(rows);k=8
 def mask(row):
  ok=run(row)
  return sum(1<<i for i,f in enumerate(faults) if run(row,f)!=ok)
 x=[[mask(row) for row in suite] for suite in rows]
 union=lambda ss:reduce(operator.or_,ss,0)
 y=[union(ss) for ss in x]
 assert [m.bit_count() for m in y]==[evaluate(parse(d['out']))['hits'] for d in group]
 orig=sum(m.bit_count() for m in y)
 obs=orig/n;free=pos=0
 for i,f in enumerate(faults):
  hits=[sum((m>>i)&1 for m in col) for col in zip(*x)]
  free+=1-math.comb(n*k-sum(hits),k)/math.comb(n*k,k)
  pos+=1-math.prod((n-c)/n for c in hits)
  byfault.append(dict(model=name,arm=arm,fault=f,slot_hits=' '.join(map(str,hits)),observed=sum((m>>i)&1 for m in y)/n,position=1-math.prod((n-c)/n for c in hits),free=1-math.comb(n*k-sum(hits),k)/math.comb(n*k,k)))
 # Keep empty rows in place and randomize only complete traces, respecting each original suite's number of valid rows.
 sizes=[sum(bool(r) for r in ss) for ss in rows]
 count=sum(sizes)
 keep_n=keep_n_pos=0
 if count:
  for i,f in enumerate(faults):
   cols=[sum((m>>i)&1 for m in col) for col in zip(*x)]
   ncols=[sum(bool(m) for m in col) for col in zip(*rows)]
   keep_n+=sum(1-math.comb(count-sum(cols),s)/math.comb(count,s) for s in sizes)/n
   keep_n_pos+=sum(1-math.prod(1-cols[j]/ncols[j] for j in range(8) if r[j]) for r in rows)/n
 # Exact joint null: keep one column fixed since relabeling the entire set of suites preserves the statistic.
 tail=None
 if n==3:
  states=collections.Counter({tuple(row[0] for row in x):1})
  for col in list(zip(*x))[1:]:
   nex=collections.Counter()
   for (a,b,c),num in states.items():
    for u,v,w in itertools.permutations(col):nex[a|u,b|v,c|w]+=num
   states=nex
  hist=collections.Counter()
  for state,num in states.items(): hist[sum(s.bit_count() for s in state)]+=num
  assert sum(hist.values())==6**7
  assert abs(sum(h*m for h,m in hist.items())/6**7/n-pos)<1e-9
  tail=sum(m for h,m in hist.items() if h>=orig)/6**7
  for h,m in sorted(hist.items()):null.append(dict(arm=arm,total=h,patterns=m))
 def rnd(z):return round(z,5)
 result=dict(model=name,arm=arm,n=n,valid=sum(sizes),actual=rnd(obs),random=rnd(free),position=rnd(pos),gap=rnd(obs-free),slot_gain=rnd(pos-free),residual=rnd(obs-pos),random_keep_valid=rnd(keep_n),position_keep_valid=rnd(keep_n_pos),upper_tail=tail)
 print(result);summary.append(result)
summary=[];byfault=[];null=[]
for name,paths in [('Kimi',sorted(Path('.').glob('kimi[123][WHS].jsonl'))),('Qwen-off',[Path('trial00.jsonl')]),('Qwen-on',[Path('trial01.jsonl')])]:
 ds=[d for p in paths for d in map(json.loads,p.open())]
 for a in 'WHS':
  group=sorted((d for d in ds if d['arm']==a),key=lambda d:d['i'])
  assert len(group)==(3 if name=='Kimi' else 5)
  run_group(name,a,group)
save(summary,'regroup');save(byfault,'faults');save(null,'null')
