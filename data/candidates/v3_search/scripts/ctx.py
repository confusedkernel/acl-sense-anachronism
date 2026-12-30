import re,os,csv,random,collections
X='/mnt/md0/projects/sindia/corpus/xml/ctext/wiki/ctext_'
CORE='2469 2089 1887 2016 2012 1503 2443 1875 1993 2591 1833 1943 2604 2220 2022 1869 1689'.split(); EXTRA='2017 1610 2674 2734 1733 2544 2387 1720 2344 2552 2355 2168 1540 2601'.split()
W='總統 內閣 選舉 獨立 物理 機關 運動 文學 文明 經理 衛生 影響 生產 組織 代表 世界 經濟 交通'.split()
han=lambda t:re.sub('[^㐀-鿿豈-﫿]','',t); out=[];seen=set()
for i in CORE+EXTRA:
    import glob; f=glob.glob(f'/mnt/md0/projects/sindia/corpus/xml/ctext/*/ctext_{i}.xml')[0]
    t=open(f,encoding='utf-8').read();h=t.find('</teiHeader>');ti=re.search('name="title">([^<]*)<',t)[1];b=han(re.sub('<[^>]*>','',t[h+12:]))
    for w in W:
        for m in re.finditer(w,b):
            a,z=b[max(0,m.start()-64):m.start()],b[m.end():m.end()+64];k=(w,a[-12:]+z[:12])
            if k in seen or len(a)<20 or len(z)<20: continue
            seen.add(k);out.append(dict(word=w,src='core' if i in CORE else 'extra',work=ti,file=i,offset=m.start(),left=a,right=z))
csv.DictWriter(g:=open('ctx.tsv','w',encoding='utf-8'),list(out[0]),delimiter='\t').writeheader();csv.DictWriter(g,list(out[0]),delimiter='\t').writerows(out);g.close()
print(collections.Counter((r['word'],r['src']) for r in out))
r_=random.Random(3)
for w in W[:16]:
    x=[r for r in out if r['word']==w and r['src']=='core'];r_.shuffle(x);print('\n##',w,len(x))
    for r in x[:20]: print(r['left'][-20:]+'['+w+']'+r['right'][:18])
