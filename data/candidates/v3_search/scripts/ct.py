import pickle,os,collections
r=pickle.load(open('inv.pkl','rb')); core='2469 2089 1887 2016 2012 1503 2443 1875 1993 2591 1833 1943 2604 2220 2022 1869 1689'.split()
C=collections.Counter();Pq=collections.Counter();n=m=0
for x in r:
    i=os.path.basename(x[0])[6:-4]
    if i in core: C+=x[6]; n+=x[5]
    elif x[3]=='清' and x[7]<60: Pq+=x[6]; m+=x[5]
print(n,m)
for w,c in C.most_common():
    if c>=15: print(w,c,Pq[w],f"ratio {c/n/((Pq[w]+1)/m):.1f}",end=' | ')
print()
print([(x[1],x[5],x[6]['經濟'],x[6]['交通']) for x in r if any(k in x[1] for k in('官場','文明小史','老殘','孽海','目睹','新民','飲冰','天演','革命軍','仁學','盛世危言','校邠','庸書','時務'))])
