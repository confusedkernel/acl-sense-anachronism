import re,glob,collections,pickle,os,sys
from multiprocessing import Pool
X='/mnt/md0/projects/sindia/corpus/xml/'
W='經濟 交通 革命 文化 社會 發明 階級 自由 民主 文明 教育 政治 法律 憲法 選舉 會計 保險 生產 勞動 運動 機械 機關 機會 精神 思想 專制 主義 主席 世界 物理 衛生 封建 共和 代表 分析 分配 規則 宣傳 投機 消化 組織 演說 博士 教授 理論 保障 現象 經理 事業 意識 知識 觀念 生命 預算 營業 流行 影響 文學 藝術 宗教 小說 條件 單位 同志 陰謀 侵略 手段 自然 供給 行政 資本 國家 國民 人民 人種 進步 競爭 權利 義務 主權 自治 獨立 平等 團體 工業 商業 農業 科學 哲學 內閣 議員 總統 警察 銀行 交際 交易 出版 解放 改造 建設 反對 平均 保守 判斷 直接 目的 印刷 作用 具體 對象 性質 理性 理想 消費 消息 鐵路 電報 風俗 外交 公法 公民 市場 物產 機器 天演 進化 遺傳 處分 抵抗 感動 感情 希望 維新 變法 政府 政策 方法 程度 範圍 規模 關係 結構 節制 制度 輸入 通信 往來 財政 理財 富強'.split()
pat=re.compile('(?=('+'|'.join(W)+'))');meta=re.compile(r'<metadata name="(\w+)">([^<]*)<')
def do(f):
    t=open(f,encoding='utf-8').read();h=t.find('</teiHeader>');m=dict(meta.findall(t[:h]))
    b=re.sub('[^㐀-鿿豈-﫿]','',re.sub('<[^>]*>','',t[h+12:]))
    return f,m.get('title',''),m.get('author',''),m.get('dynasty',''),m.get('year',''),len(b),collections.Counter(x[1] for x in pat.finditer(b)) , sum(b.count(k) for k in('鐵路','電報','輪船','泰西','歐洲','日本','英國'))
if __name__=='__main__':
    with Pool(12) as p: r=p.map(do,glob.glob(X+'ctext/*/*.xml'),chunksize=4)
    pickle.dump(r,open(sys.argv[1]+'/inv.pkl','wb'))
    print(len(r),collections.Counter(x[3] for x in r).most_common(12))
    late=[x for x in r if x[7]>=5 and x[7]/max(x[5],1)>2e-5]
    for x in sorted(late,key=lambda x:-x[7])[:75]: print(x[1],x[2],x[3],x[4],x[5],'west',x[7],'經濟',x[6]['經濟'],'交通',x[6]['交通'],os.path.basename(x[0]),sep='|')
