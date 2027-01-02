"""券種×条件の回収率を1年分の公式データで調べる。前半で選び後半で確かめる（後づけの当たりを避ける）。
usage: python3 -I venues/bet_type_check.py [検証の開始日 YYYYMMDD データのフォルダ/]   （/tmp/mbrace/out_all が必要。直前オッズは無いので「6倍未満を買わない」は再現できない）"""
import pandas as pd, numpy as np, itertools, os
import sys
P=sys.argv[2] if len(sys.argv)>2 else '/tmp/mbrace/out_all/'
B=pd.read_csv(P+'boats.csv',low_memory=False);RC=pd.read_csv(P+'races.csv',low_memory=False,dtype=str)
K=['date','jcd','race']
for d in(B,RC):
    for k in K:d[k]=pd.to_numeric(d[k])
B=B[B.jcd.isin([1,4,12,15,24])];RC=RC[RC.jcd.isin([1,4,12,15,24])]
here=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
st=pd.read_csv(here+'/live/racer_style.csv')
B['ex_time']=pd.to_numeric(B.ex_time,errors='coerce');B['exr']=B.groupby(K).ex_time.rank(method='min')
g=B.sort_values('ex_time').groupby(K).ex_time
B=B.merge((g.nth(1).values-g.nth(0).values if False else B.groupby(K).ex_time.apply(lambda t:np.diff(np.sort(t.dropna().values))[0] if t.notna().sum()>1 else np.nan)).rename('gap').reset_index(),on=K)
b1=B[B.waku==1].merge(st[['登番','c1_1着']],left_on='racer',right_on='登番',how='left')
W=b1[K+['cls','motor_2','exr','gap','c1_1着','nat_win']].rename(columns={'c1_1着':'c1'})
W['nA']=W.merge(B.assign(a=B.cls.astype(str).str[0]=='A').groupby(K).a.sum().reset_index(),on=K).a.values
o=B[B.waku>1].groupby(K).nat_win.max().rename('omax').reset_index();W=W.merge(o,on=K,how='left')
D=RC.merge(W,on=K);D['wind']=pd.to_numeric(D.wind,errors='coerce')
def tab(col,pay):
    out=[]
    for c,p in zip(D[col].fillna(''),D[pay].fillna('')):
        d={}
        for a,b in zip(str(c).split('|'),str(p).split('|')):
            try:d['-'.join(a.replace('=','-').split('-'))]=float(b)
            except:pass
        out.append(d)
    return out
PAY={k:tab(k+'_combo',k+'_pay') for k in('tan','exa','qui','tri','trio')}
valid=np.array([len(x)>0 for x in PAY['tri']])
def ret(kind,combos):return np.array([sum(d.get(c,0) for c in combos)/100 for d in PAY[kind]])
perm=lambda s,t:[f'1-{a}-{b}' for a in s for b in t if a!=b]
BET={'単勝1':('tan',['1']),'2連単1-2':('exa',['1-2']),'2連単1-3':('exa',['1-3']),'2連単1-2,1-3':('exa',['1-2','1-3']),'2連単1-2,3,4':('exa',['1-2','1-3','1-4']),
'2連複1=2':('qui',['1-2']),'3連複123':('trio',['1-2-3']),'3連複123,124':('trio',['1-2-3','1-2-4']),'3連複1入り234':('trio',['1-2-3','1-2-4','1-3-4']),
'3連単1-2-3':('tri',['1-2-3']),'3連単1-23-23':('tri',perm('23','23')),'3連単1-234-234(今)':('tri',perm('234','234')),'3連単1-23-23456':('tri',perm('23','23456')),
'3連単1-234-56':('tri',perm('234','56')),'3連単1-56-全':('tri',perm('56','23456')),
'単勝2':('tan',['2']),'単勝3':('tan',['3']),'単勝4':('tan',['4']),'単勝5':('tan',['5']),'単勝6':('tan',['6']),'2連単2-1':('exa',['2-1']),'2連単3-1':('exa',['3-1']),'2連単4-1':('exa',['4-1'])}
R={k:(ret(*v),len(v[1])) for k,v in BET.items()}
A=D.cls.astype(str).str[0]=='A'
C={'全レース':D.race>0,'1号艇A級・展示1〜2位・イン苦手でない(今の中間)':A&(D.exr<=2)&~(D.c1<=-5),
'1号艇A1・展示1位・差0.05+(今の固い)':(D.cls=='A1')&(D.exr==1)&(D.gap>=.0499)&(D.wind<5),
'1号艇A1・他艇の勝率が全員下':(D.cls=='A1')&(D.nat_win>D.omax),'1号艇A1・勝率差1以上':(D.cls=='A1')&(D.nat_win>D.omax+1),
'1号艇A1・イン得意・展示1〜2位':(D.cls=='A1')&(D.c1>=5)&(D.exr<=2),'1号艇B級':~A,'1号艇B級・展示1位':~A&(D.exr==1),
'1号艇B級・展示5〜6位':~A&(D.exr>=5),'1号艇A級・展示5〜6位':A&(D.exr>=5),'イン苦手':D.c1<=-5,'風5m以上':D.wind>=5}
import sys
if len(sys.argv)>1:   # 検証: 指定日以降だけを、選んだ組み合わせで見る + 実際に買ったレースで券種だけ替えたら
    import glob,re,csv
    s0=int(sys.argv[1]);H=(D.date>=s0).values&valid
    print('検証期間',s0,D.date.max(),'R',H.sum())
    def line(nm,m,bs):
        for bn in bs:
            r,n=R[bn];z=r[m];
            if len(z)<5:continue
            print(f'{nm:30s} {bn:18s} R={len(z):5d} 的中{(z>0).mean()*100:5.1f}% 回収{z.mean()/n*100:6.1f}% ±{196*z.std()/n/np.sqrt(len(z)):5.1f} 1R1000円換算の損益 {(z.mean()/n-1)*1000:+.0f}円')
    bs=['単勝1','2連単1-2','2連単1-2,1-3','3連複123','3連単1-2-3','3連単1-23-23','3連単1-234-234(今)']
    for c in['全レース','1号艇A級・展示1〜2位・イン苦手でない(今の中間)','1号艇A1・勝率差1以上','1号艇A1・イン得意・展示1〜2位','1号艇A1・展示1位・差0.05+(今の固い)']:
        line(c,C[c].fillna(False).values&H,bs)
    V={'桐生':1,'平和島':4,'住之江':12,'丸亀':15,'大村':24};buy=set();inv=pay=0;ks=set(zip(D.date,D.jcd,D.race))
    for f in glob.glob(here+'/notes/picks/*.tsv'):
        if '_user' in os.path.basename(f):continue
        for r in csv.DictReader(open(f,encoding='utf-8'),delimiter='\t'):
            try:i=int(float((r.get('投資')or'0').replace(',','')));k=(int(os.path.basename(f)[:8]),V[r['場']],int(r['R']))
            except Exception:continue
            if i>0 and k in ks:buy.add(k);inv+=i;pay+=int(float((r.get('払戻')or'0').replace(',','')or 0))
    m=np.array([k in buy for k in zip(D.date,D.jcd,D.race)])&valid
    print('実際に買ったレース',m.sum(),'実際の回収',round(pay/inv*100,1) if inv else '-')
    line('実際に買ったレース(全部)',m,bs);line(' うち1号艇A級・展示1-2位',m&(A&(D.exr<=2)).values,bs)
    line(' うちイン得意・展示1-2位',m&C['1号艇A1・イン得意・展示1〜2位'].fillna(False).values,bs)
    sys.exit()
ds=np.sort(D.date.unique());cut=ds[len(ds)//2];F=(D.date<cut).values&valid;L=(D.date>=cut).values&valid
print('R',len(D),'期間',ds[0],ds[-1],'分割',cut)
rows=[]
for cn,m in C.items():
    m=m.fillna(False).values
    for bn,(r,n) in R.items():
        a,b,z=r[m&F],r[m&L],r[m&valid]
        if len(a)<40:continue
        se=z.std()/n/np.sqrt(len(z))
        rows.append((cn,bn,len(z),(z>0).mean()*100,a.mean()/n*100,b.mean()/n*100,z.mean()/n*100,1.96*se*100))
T=pd.DataFrame(rows,columns=['条件','券種','R','的中','前半','後半','全体','±']).round(1)
pd.set_option('display.width',200,'display.max_rows',500,'display.unicode.east_asian_width',True)
for c in list(C)[:6]:print('\n##',c);print(T[T['条件']==c].iloc[:15,1:].to_string(index=False))
print('\n## 前半の上位15 → 後半');t=T.sort_values('前半',ascending=False).head(15);print(t.to_string(index=False));print('上位15の平均 前半',t['前半'].mean(),'後半',t['後半'].mean())
print('\n前半後半とも95以上');print(T[(T['前半']>=95)&(T['後半']>=95)].to_string(index=False))
