"""大村の2節（11/19〜25、11/27・29・30）の実戦記録の集計。usage: python3 -I venues/omura_2setsu_check.py（リポジトリ直下で）"""
import csv, glob, re
D1 = ['20261119','20261120','20261121','20261122','20261123','20261124','20261125']
D2 = ['20261127','20261129','20261130']
def load(ds):
    R=[]
    for d in ds:
        for f in glob.glob(f'notes/picks/{d}_omura.tsv'):
            for r in csv.DictReader(open(f,encoding='utf-8'),delimiter='\t'):
                if r.get('場')!='大村': continue
                try: inv=int(float(r.get('投資') or 0)); ret=int(float(r.get('払戻') or 0)); pay=int(float((r.get('3連単配当') or '0').replace(',','') or 0))
                except ValueError: continue
                res=r.get('1着-2着-3着','')
                if not re.match(r'^[1-6]-[1-6]-[1-6]$',res): continue
                m=re.match(r'(\d+)',r.get('荒れ要素数','') or '')
                cls=r.get('分類','')
                R.append(dict(d=d,R=int(r['R']),inv=inv,ret=ret,pay=pay,res=res,el=int(m.group(1)) if m else None,
                  cls='固い' if '固い' in cls else ('荒れそう' if '荒れそう' in cls else ('見送り' if inv==0 else '中間')),
                  inweak='イン苦手' in cls, day=r.get('節の日','')))
    return R
def agg(rs, name):
    b=[r for r in rs if r['inv']>0]
    n=len(rs); inv=sum(r['inv'] for r in b); ret=sum(r['ret'] for r in b)
    hit=sum(r['ret']>0 for r in b); man=sum(r['pay']>=10000 for r in rs); w1=sum(r['res'][0]=='1' for r in rs)
    print(f'| {name} | {n} | {len(b)} | {hit} | {inv:,} | {ret:,} | {ret-inv:+,} | {ret/inv*100 if inv else 0:.0f}% | {man} ({man/n*100 if n else 0:.0f}%) | {w1/n*100 if n else 0:.0f}% |')
H='| 区分 | 成立R | 購入R | 的中 | 投資 | 払戻 | 収支 | 回収率 | 万舟 | 1号艇1着 |\n|---|---|---|---|---|---|---|---|---|---|'
A1=load(D1); A2=load(D2); A=A1+A2
print('## 節ごと'); print(H); agg(A1,'1節目 11/19〜25'); agg(A2,'2節目 11/27・29・30'); agg(A,'合計')
print('\n## 分類ごと'); print(H)
for c in ['固い','中間','荒れそう','見送り']: agg([r for r in A if r['cls']==c], c)
print('\n## 荒れ要素の数ごと（万舟率を見る）'); print(H)
for k in [0,1,2,3,4]: agg([r for r in A if r['el']==k], f'要素{k}')
agg([r for r in A if r['el'] is not None and r['el']>=5], '要素5以上')
print('\n## 1号艇イン苦手（11/26以降、分類に記載）'); print(H)
agg([r for r in A if r['inweak']], 'イン苦手'); agg([r for r in A2 if not r['inweak']], '2節目のそれ以外')
print('\n## 節の日ごと'); print(H)
def ph(day):
    if '初日' in day: return '1初日'
    if '最終' in day: return '4最終日'
    if '準優' in day: return '3準優日'
    return '2中日・2日目'
for p in ['1初日','2中日・2日目','3準優日','4最終日']: agg([r for r in A if ph(r['day'])==p], p)
print('\n## 1号艇が逃げた時の2着・3着（艇番の回数）')
esc=[r for r in A if r['res'][0]=='1']
from collections import Counter
print('2着', sorted(Counter(r['res'][2] for r in esc).items())); print('3着', sorted(Counter(r['res'][4] for r in esc).items()))
print('逃げて外れた', sum(1 for r in esc if r['inv']>0 and r['ret']==0), '/', sum(1 for r in esc if r['inv']>0))
print('\n## 固いのレース')
for r in A:
    if r['cls']=='固い': print(r['d'], r['R'], r['res'], r['pay'], '○' if r['ret']>0 else '×')
print('\n## 逃げた時、2・3着がともに2〜4号艇', sum(1 for r in esc if r['res'][2] in '234' and r['res'][4] in '234'), '/', len(esc))
print('逃げた時、2着2〜4・3着2〜5', sum(1 for r in esc if r['res'][2] in '234' and r['res'][4] in '2345'), '/', len(esc))
b=[r for r in esc if r['res'][2] in '234' and r['res'][4] in '234']
import statistics
print('その配当の中央値', statistics.median(r['pay'] for r in b), ' 6倍(600円)未満の割合', sum(r['pay']<600 for r in b)/len(b))
