import csv,re,collections
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8'),delimiter='\t'))
R='/mnt/md0/projects/sindia/submissions-2027/exp-acl-anachronism-pilot/'
L=[r for r in rd(R+'labels/labels_senses_v2_silver.tsv') if r['set']=='late_qing' and r['word'] in('經濟','交通')]
ECO=re.compile('商|貿易|銀|幣|稅|礦|工業|農|資本|財|貨|利權|公司|鐵路|市');GOV=re.compile('治國|政治|人才|人材|學問|道德|文章|忠|科舉|特科|聖|賢|士大夫|名臣|功業|策論|經史')
TR=re.compile('鐵路|鐵道|輪船|汽船|汽車|火車|電報|電線|電信|航|郵|運輸|車|船|舟|道路|貿易|通商|商');DE=re.compile('邦交|公法|使臣|和約|條約|勾|私|匪|賊|外夷|情誼|交涉|兵|敵')
c=collections.Counter();show=[]
for r in L:
    t=r['left']+r['right'];a,b=(ECO,GOV) if r['word']=='經濟' else (TR,DE); m,o=len(a.findall(t)),len(b.findall(t));k='modern-topic' if m>o else 'old-topic' if o>m else 'mixed'
    c[r['word'],r['sense_era'],k]+=1
    if (r['sense_era'],k) in(('old','modern-topic'),('modern','old-topic')): show.append((r['word'],r['sense_era'],r['ctx_id'],r['work'],r['left'][-34:]+'['+r['word']+']'+r['right'][:34]))
for k in sorted(c): print(*k,c[k])
have={r['word']+r['left'][-10:]+r['right'][:10] for r in L}
N=[r for r in rd('ctx.tsv') if r['word'] in('經濟','交通') and r['word']+r['left'][-10:]+r['right'][:10] not in have]
print('not yet labelled',collections.Counter((r['word'],r['work']) for r in N))
for x in show: print(*x,sep='|')
print('--- new')
for r in N:
    if r['word']=='交通' and TR.search(r['left']+r['right']) or r['word']=='經濟' and len(ECO.findall(r['left']+r['right']))>=2: print(r['word'],r['work'],r['left'][-30:]+'['+r['word']+']'+r['right'][:30],sep='|')
