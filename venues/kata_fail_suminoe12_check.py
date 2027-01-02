"""住之江 12/13 12R（固い→2-3-1）の確認。土台（1号艇A1・風5m未満・枠なり）に
1号艇モーター30%未満・展示1位だが2位と0.02秒以内・2号艇2コース苦手(-5以下) を重ねた時の
1号艇1着率・2号艇1着率（公式1年分、5場と住之江）。usage: python3 -I venues/kata_fail_suminoe12_check.py"""
import pandas as pd
S = pd.read_pickle('/tmp/mbrace/manshu.pkl')
B = pd.read_csv('/tmp/mbrace/out_all/boats.csv', low_memory=False, usecols=['date','jcd','race','waku','racer','ex_time'])
k = ['date','jcd','race']
gap = B.groupby(k).ex_time.apply(lambda t: t.nsmallest(2).diff().iloc[-1] if t.notna().sum() >= 2 else None).rename('exgap').reset_index()
st = pd.read_csv('live/racer_style.csv')
b2 = B[B.waku == 2].merge(st[['登番','c2_1着']], left_on='racer', right_on='登番', how='left')[k + ['c2_1着']]
S = S.merge(gap, on=k, how='left').merge(b2, on=k, how='left')
A = S[(S.b1cls == 'A1') & (S.wind < 5) & S.wakunari.fillna(True).astype(bool)]
def show(n, m, d0):
    d = d0[m]
    print(f'{n:44s} R={len(d):5d} 1号艇1着 {(d.win.str[0]=="1").mean()*100:5.1f}%  2号艇1着 {(d.win.str[0]=="2").mean()*100:5.1f}%  万舟 {d.man.mean()*100:5.1f}%')
for name, d0 in (('5場', A), ('住之江', A[A.jcd == 12])):
    print(f'--- {name}')
    show('土台', d0.index == d0.index, d0)
    show('  + 1号艇展示1位', d0.b1exr == 1, d0)
    show('  + 1号艇展示1位・2位と0.02秒以内', (d0.b1exr == 1) & (d0.exgap <= 0.02), d0)
    show('  + 1号艇展示1位・2位と0.03秒以上', (d0.b1exr == 1) & (d0.exgap >= 0.03), d0)
    show('  + モーター30%未満', d0.b1mot < 30, d0)
    show('  + モーター30%未満 & 展示1位', (d0.b1mot < 30) & (d0.b1exr == 1), d0)
    show('  + モーター30%未満 & 展示1位・0.02秒以内', (d0.b1mot < 30) & (d0.b1exr == 1) & (d0.exgap <= 0.02), d0)
    show('  + 2号艇2コース苦手(-5以下)', d0.c2_1着 <= -5, d0)
    show('  + 2号艇2コース得意(+5以上)', d0.c2_1着 >= 5, d0)
