"""固い（展示代用: A1かA2イン得意+5、展示1位0.05差以上、風5m未満、枠なり、平和島除く）で、2着・3着がどう分かれるか。
12/30 住之江7R（1-6-3）・丸亀10R（1-2-5）の検証。usage: python3 -I venues/kata_fail_20261230_check.py フォルダ [フォルダ…]"""
import sys, os, numpy as np, pandas as pd
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = ['date', 'jcd', 'race']
B = pd.concat([pd.read_csv(os.path.join(d, 'boats.csv'), low_memory=False) for d in sys.argv[1:]])
R = pd.concat([pd.read_csv(os.path.join(d, 'races.csv'), low_memory=False, dtype=str) for d in sys.argv[1:]])
for d in (B, R):
    for k in K: d[k] = pd.to_numeric(d[k])
B = B.drop_duplicates(K + ['waku']); R = R.drop_duplicates(K)
for c in ('ex_time', 'loc_win', 'age', 'entry'):
    B[c] = pd.to_numeric(B[c], errors='coerce')
B = B.merge(pd.read_csv(here + '/live/racer_style.csv')[['登番', 'c1_1着', '平均ST']], left_on='racer', right_on='登番', how='left')
P = lambda c: B.pivot(index=K, columns='waku', values=c)
t, cl, e, lw, st, c1, ag = (P(c) for c in ('ex_time', 'cls', 'entry', 'loc_win', '平均ST', 'c1_1着', 'age'))
r = R.set_index(K); wind = pd.to_numeric(r.wind, errors='coerce').reindex(t.index)
combo = r.tri_combo.astype(str).str.replace('=', '-').reindex(t.index); pay = pd.to_numeric(r.tri_pay, errors='coerce').reindex(t.index)
gap = (t[[2, 3, 4, 5, 6]].min(axis=1) - t[1]).round(2); jcd = t.index.get_level_values('jcd')
waku = pd.concat([e[i] == i for i in range(1, 7)], axis=1).all(axis=1)
kata = (gap >= .05) & (wind < 5) & waku & (ag[1] < 50) & (jcd != 4) & (((cl[1] == 'A1') & ~(c1[1] <= -5)) | ((cl[1] == 'A2') & (c1[1] >= 5))) & pay.notna()
def show(n, m):
    c, p = combo[m], pay[m]; N = len(c)
    if N < 15: print(n, N, '少ない'); return
    w = c[c.str[0] == '1']; s2 = w.str[2].value_counts(normalize=True); s3 = w.str[4].value_counts(normalize=True)
    f = lambda s: ' '.join(f'{k}号{s.get(k, 0):4.0%}' for k in '23456')
    print(f'{n} R={N} 1号艇1着{len(w)/N:.0%} 万舟{(p >= 10000).mean():.0%}\n   2着 {f(s2)}\n   3着 {f(s3)}')
    for nm, cs in (('2着2・3（今、8点）', [f'1-{a}-{b}' for a in '23' for b in '23456' if a != b]), ('2着2・3・4（12点）', [f'1-{a}-{b}' for a in '234' for b in '23456' if a != b]), ('2着6号艇（4点）', [f'1-6-{b}' for b in '2345'])):
        x = np.where(c.isin(cs), p, 0) / 100 / len(cs); print(f'   {nm} 的中{(x > 0).mean():.0%} 回収{x.mean():.0%} ±{1.96 * x.std() / N ** .5:.0%}')
print('期間', B.date.min(), B.date.max()); show('固い（4場）', kata); show('固い 住之江', kata & (jcd == 12)); show('固い 丸亀', kata & (jcd == 15))
show('固い・6号艇の当地勝率が1号艇以上', kata & (lw[6] >= lw[1])); show('固い・6号艇の当地勝率が2・3号艇より上', kata & (lw[6] > lw[[2, 3]].max(axis=1)))
show('固い・3号艇の平均ST0.18以上', kata & (st[3] >= .18)); show('固い・2号艇と3号艇がB級', kata & cl[2].str.startswith('B') & cl[3].str.startswith('B'))
