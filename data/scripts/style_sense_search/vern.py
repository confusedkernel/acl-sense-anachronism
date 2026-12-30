import gzip,csv,re,random,collections,os
D=os.path.abspath(__file__+'/../../..')+'/'
csv.field_size_limit(10**9)
V=re.compile('的|了|們|這|那|麼|沒|很|箇|個|便是|只是|都是|不是|如何|甚|恁|底');C=re.compile('之|也|矣|焉|乎|者|其|於|而|以|則|曰|耳|哉|乃')
W='經濟 革命 民主 自由 文化 發明 交通 階級 社會'.split()
o=collections.defaultdict(list);seen=set()
rd=csv.DictReader(gzip.open(D+'occurrences.tsv.gz','rt',encoding='utf-8'),delimiter='\t');cols=rd.fieldnames
for r in rd:
    if r['word'] not in W or r['period']=='民國': continue
    t=r['left']+r['right'];v,c=len(V.findall(t)),len(C.findall(t))
    if v>=4 and v>c:
        k=r['word']+r['left'][-12:]+r['right'][:12]
        if k in seen: continue
        seen.add(k);r['n_vernacular'],r['n_classical']=v,c;o[r['word']].append(r)
rng=random.Random(5)
with open(D+'candidates/cellB_premodern_vernacular.tsv','x',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,cols+['n_vernacular','n_classical'],delimiter='\t',lineterminator='\n');w.writeheader()
    for x in W:w.writerows(o[x])
for x in W:
    print(x,len(o[x]),'works',len({r['work'] for r in o[x]}),dict(collections.Counter(r['genre'] for r in o[x])),collections.Counter(r['title'] for r in o[x]).most_common(3))
    for r in rng.sample(o[x],min(10,len(o[x]))):print(f"  [{r['title'][:6]}·{r['period']}] {r['left'][-22:]}【{x}】{r['right'][:20]}")
