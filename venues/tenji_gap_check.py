"""1号艇A級・展示1〜2位のレースを、展示タイムの2位との差で分けて1号艇1着率と回収率を見る（展示代用の基準の検証）。
usage: python3 -I venues/tenji_gap_check.py データのフォルダ [フォルダ…]   （venues/parse.py の出力。回収率は確定配当、オッズの除外なし）"""
import sys, os, numpy as np, pandas as pd
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = ['date', 'jcd', 'race']
B = pd.concat([pd.read_csv(os.path.join(d, 'boats.csv'), low_memory=False) for d in sys.argv[1:]])
R = pd.concat([pd.read_csv(os.path.join(d, 'races.csv'), low_memory=False, dtype=str) for d in sys.argv[1:]])
for d in (B, R):
    for k in K: d[k] = pd.to_numeric(d[k])
B = B.drop_duplicates(K + ['waku']); R = R.drop_duplicates(K)
B['t'] = pd.to_numeric(B.ex_time, errors='coerce')
w = B.pivot_table(index=K, columns='waku', values='t')
w = w[w.notna().sum(axis=1) == 6]
o = w[[2, 3, 4, 5, 6]]
lead = (o.min(axis=1) - w[1]).round(2)            # 正=1号艇が単独1位、0=タイ、負=1位でない
rank = 1 + o.lt(w[1], axis=0).sum(axis=1)
D = pd.DataFrame({'lead': lead, 'rank': rank}).reset_index()
b1 = B[B.waku == 1][K + ['cls', 'racer']].merge(pd.read_csv(here + '/live/racer_style.csv')[['登番', 'c1_1着']], left_on='racer', right_on='登番', how='left')
D = D.merge(b1, on=K).merge(R[K + ['tri_combo', 'tri_pay']], on=K)
D['combo'] = D.tri_combo.astype(str).str.replace('=', '-'); D['pay'] = pd.to_numeric(D.tri_pay, errors='coerce')
D = D[D.pay.notna()]
six = [f'1-{a}-{b}' for a in '234' for b in '234' if a != b]
D['win'] = D.combo.str[0] == '1'; D['ret'] = np.where(D.combo.isin(six), D.pay, 0) / 600
A = D[D.cls.astype(str).str[0].eq('A') & (D['rank'] <= 2) & ~(D['c1_1着'] <= -5)]
print('期間', D.date.min(), D.date.max(), '全', len(D), 'R  対象', len(A), 'R')
def show(n, x):
    if len(x): print(f"{n:26s} R={len(x):5d} 1号艇1着 {x.win.mean():5.1%} 6点の的中 {(x.ret > 0).mean():5.1%} 6点の回収 {x.ret.mean():4.0%} ±{1.96 * x.ret.std() / len(x) ** .5:4.0%}")
show('1号艇全体（条件なし）', D)
G = [('2位（1位でない）', lambda x: x.lead < 0), ('1位タイ', lambda x: x.lead == 0), ('1位 差0.01〜0.02', lambda x: x.lead.between(.01, .025)),
     ('1位 差0.03〜0.04', lambda x: x.lead.between(.026, .045)), ('1位 差0.05〜0.07', lambda x: x.lead.between(.046, .075)), ('1位 差0.08〜', lambda x: x.lead > .075)]
for v, n in ((0, '5場'), (12, '住之江'), (15, '丸亀'), (24, '大村')):
    x = A if v == 0 else A[A.jcd == v]
    print('##', n); show('対象ぜんぶ', x)
    for g, f in G: show(g, x[f(x)])
print('## 級別（5場）')
for c in ('A1', 'A2'):
    x = A[A.cls == c]; show(c + ' 差0.05未満', x[x.lead < .046]); show(c + ' 差0.05以上', x[x.lead >= .046])
