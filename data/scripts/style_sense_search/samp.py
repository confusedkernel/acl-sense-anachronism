import sys,random,re,collections
S=sys.argv[1]; R=[l.rstrip('\n').split('\t') for l in open(S+'/hits.tsv')]
seen=set();U=[]
for r in R:
    k=r[4]+r[7][-12:]+'|'+r[8][:12]
    if k not in seen: seen.add(k);U.append(r)
LATE='皇朝經世文新編續集 皇朝經世文新編 皇朝經世文三編 太炎文錄初編 日本國志 三洲日記 弢園文錄外編 桐城吳先生文集 靜庵文集 勸學篇 無邪堂答問 盾墨拾餘 人境廬詩草 庸庵文外編 外交通義 東方兵事紀略 墨經校釋 梨園娛老集'.split()
W='經濟 革命 民主 自由 文化 發明 交通 階級 社會'.split(); rng=random.Random(7)
A=[r for r in U if r[0]=='ctext' and r[2] in LATE and int(r[6])>=3*max(int(r[5]),1)]
A2=[r for r in U if r[0]=='cbeta' and int(r[6])>=3*max(int(r[5]),1)]
V=[r for r in U if r[0]in('cbeta','fgs') and int(r[5])>int(r[6])]
sh=lambda r:print(f"  [{r[2][:9]}] {r[7][-24:]}【{r[4]}】{r[8][:22]}")
part=sys.argv[2]
if part=='A':
    print('unique classical-style, late-Qing works')
    for w in W:
        x=[r for r in A if r[4]==w]; print(w,len(x),dict(collections.Counter(r[2] for r in x).most_common(5)),'| cbeta classical-style',sum(r[4]==w for r in A2))
        [sh(r) for r in rng.sample(x,min(15,len(x)))]
else:
    CUE={'經濟':'經世|經國|濟民','革命':'湯武|順乎天|天命|易經','民主':'尚書|罔與|多方|書經','文化':'人文|化成|武功|文治','社會':'社日|春社|秋社|廟會|香會','階級':'位|次第|菩薩|漸次|修行|石|官','交通':'鬼|神|天地|陰陽|心|往來','發明':'經|論|義|理|心地|心性','自由':'自在|不得|身'}
    for w in W:
        x=[r for r in V if r[4]==w]; q=[r for r in x if re.search(CUE[w],r[7][-30:]+r[8][:30])]
        print(w,'vernacular',len(x),'cue',len(q)); [sh(r) for r in rng.sample(q,min(14,len(q)))]
