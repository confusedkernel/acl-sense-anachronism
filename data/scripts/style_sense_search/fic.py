import re,random,collections,sys,csv,os
D=os.path.abspath(__file__+'/../../..')+'/'
V=re.compile('的|了|們|這|那|麼|沒|很|個|便是|只是|都是|不是|甚');C=re.compile('之|也|矣|焉|乎|者|其|於|而|以|則|曰|耳|哉|乃')
MOD=re.compile('皇朝經世文|太炎|日本國志|靜庵|三洲日記|弢園')
o=collections.defaultdict(list);seen=set()
for l in open(sys.argv[1]+'/hits.tsv'):
    r=l.rstrip('\n').split('\t');t=r[7]+r[8]
    if r[0]!='ctext' or MOD.search(r[2]):continue
    v,c=len(V.findall(t)),len(C.findall(t));k=r[4]+r[7][-12:]+r[8][:12]
    if v>=4 and v>c and k not in seen: seen.add(k);o[r[4]].append(r)
with open(D+'candidates/cellB_qing_vernacular.tsv','x',encoding='utf-8',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow('source post_id title author word n_vernacular n_classical left right'.split())
    for x in o: w.writerows(o[x])
rng=random.Random(2)
for x in '經濟 革命 民主 文化 交通 階級 社會 自由 發明'.split():
    print(x,len(o[x]),collections.Counter(r[2]+'/'+r[3] for r in o[x]).most_common(6))
    for r in rng.sample(o[x],min(8 if x in('經濟','交通','社會','階級') else 3,len(o[x]))):print(f"  [{r[2][:7]}] {r[7][-20:]}【{x}】{r[8][:18]}")
