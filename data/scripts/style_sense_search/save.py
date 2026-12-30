import re,runpy,sys,csv
sys.argv=['samp.py',sys.argv[1],'A']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(__file__.replace('save.py','samp.py'))
import os
D=os.path.abspath(__file__+'/../../..')+'/'
H='source post_id title author word n_vernacular n_classical left right'.split()
A2=[r for r in g['A2']]
CB={'發明','自由','交通','階級','革命'}
OLD=re.compile('湯武|應天順|順乎天|發明心|心地|去來|來去|出入|自在|天人|鬼|感應|女人|十信|十地|次第|攀|地位的|印證|此心|經')
B=[r for r in g['V'] if r[4] in CB and OLD.search(r[7][-30:]+r[8][:30])]
for n,x in(('cellA_late_qing',g['A']),('cellA_cbeta_classical_style',A2),('cellB_vernacular_old_sense',B)):
    with open(D+f'candidates/{n}.tsv','x',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(H);w.writerows(x)
    print(n,len(x))
import random
rng=random.Random(3)
print('--CBETA classical-style')
for w in g['W']:
    x=[r for r in A2 if r[4]==w]
    for r in rng.sample(x,5): g['sh'](r)
print('--B')
for w in('自由','階級','交通','發明','革命'):
    x=[r for r in B if r[4]==w]; print(w,len(x))
    for r in rng.sample(x,min(12,len(x))): g['sh'](r)
