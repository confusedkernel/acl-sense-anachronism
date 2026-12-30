import re,glob,csv,sys,os,time,collections
from multiprocessing import Pool
X='/mnt/md0/projects/sindia/corpus/xml/'
W='經濟 革命 民主 自由 文化 發明 交通 階級 社會'.split()
pat=re.compile('|'.join(W)); meta=re.compile(r'<metadata name="(\w+)">([^<]*)<')
VER=re.compile('的|了|們|這|那|麼|是|在|就|都|很|沒|呢|嗎'); CLA=re.compile('之|也|矣|焉|乎|者|其|於|而|以|則|曰|耳|哉|乃')
def do(f):
    t=open(f,encoding='utf-8').read(); h=t.find('</teiHeader>'); m=dict(meta.findall(t[:h]))
    src='ctext' if '/ctext/' in f else 'fgs' if 'foguang' in f else 'cbeta'
    if src=='ctext' and m.get('dynasty')!='清' or src=='cbeta' and m.get('dynasty')!='民國': return None
    b=re.sub('[^㐀-鿿豈-﫿]','',re.sub('<[^>]*>','',t[h+12:]))
    out=[]
    for x in pat.finditer(b):
        a,z=b[max(0,x.start()-64):x.start()],b[x.end():x.end()+64]
        if x[0]=='民主' and a.endswith('三') and z.startswith('義'): continue
        out.append((src,m.get('post_id') or os.path.basename(f),m.get('title',''),m.get('author',''),x[0],len(VER.findall(a+z)),len(CLA.findall(a+z)),a,z))
    return src,len(b),out
if __name__=='__main__':
    t=time.time()
    fs=glob.glob(X+'ctext/*/*.xml')+glob.glob(X+'cbeta/*.xml')+[X+'foguangshan/all.xml']
    fs.sort(key=os.path.getsize,reverse=True)
    n=collections.Counter();c=collections.Counter()
    with open(sys.argv[1],'w') as o, Pool(12) as p:
        for r in p.imap_unordered(do,fs,4):
            if r:
                n[r[0]]+=r[1];c[r[0],'files']+=1
                for y in r[2]: o.write('\t'.join(map(str,y))+'\n')
    print(n,c,time.time()-t)
