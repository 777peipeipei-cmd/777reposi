"""住之江 12/01 11R（固い→4-5-1）の確認。固いの土台に 初日・B級0人・4号艇カド得意かつ展示1〜2位 を重ねた時の1号艇1着率・4号艇1着率（公式1年分、5場と住之江）。
周回タイムは公式データに無いので、4号艇の「周回2位」は展示1〜2位で代用。usage: python3 -I venues/kata_fail_suminoe11_check.py"""
import pandas as pd
S = pd.read_pickle('/tmp/mbrace/manshu.pkl')
B = pd.read_csv('/tmp/mbrace/out_all/boats.csv', low_memory=False, usecols=['date','jcd','race','waku','racer','cls','ex_time'])
B['exr'] = B.groupby(['date','jcd','race']).ex_time.rank(method='min')
st = pd.read_csv('live/racer_style.csv')
b4 = B[B.waku == 4].merge(st[['登番', 'c4_1着']], left_on='racer', right_on='登番', how='left')
b4 = b4.rename(columns={'exr': 'b4exr', 'c4_1着': 'b4kado'})[['date','jcd','race','b4exr','b4kado']]
nB = B.groupby(['date','jcd','race']).cls.apply(lambda c: c.astype(str).str.startswith('B').sum()).rename('nB').reset_index()
S = S.merge(b4, on=['date','jcd','race'], how='left').merge(nB, on=['date','jcd','race'], how='left')
A = S[(S.b1cls == 'A1') & (S.wind < 5) & S.wakunari.fillna(True).astype(bool)]
def show(n, m, d0):
    d = d0[m]
    print(f'{n:40s} R={len(d):5d} 1号艇1着 {(d.win.str[0]=="1").mean()*100:5.1f}%  4号艇1着 {(d.win.str[0]=="4").mean()*100:5.1f}%  万舟 {d.man.mean()*100:5.1f}%')
for name, d0 in (('5場', A), ('住之江', A[A.jcd == 12])):
    print(f'--- {name}')
    show('土台（1号艇A1・風5m未満・枠なり）', d0.index == d0.index, d0)
    show('  + 初日', d0.phase == '1初日', d0)
    show('  + B級0人（全員A級）', d0.nB == 0, d0)
    show('  + 初日 & B級0人', (d0.phase == '1初日') & (d0.nB == 0), d0)
    show('  + 4号艇カド得意(+5以上)', d0.b4kado >= 5, d0)
    show('  + 4号艇カド得意 & 展示1〜2位', (d0.b4kado >= 5) & (d0.b4exr <= 2), d0)
    show('  + 4号艇カド得意 & 展示1〜2位 & 1号艇展示1位', (d0.b4kado >= 5) & (d0.b4exr <= 2) & (d0.b1exr == 1), d0)
    show('  + 4号艇展示1〜2位（色を問わず）', d0.b4exr <= 2, d0)

# 12/02 11R の追加確認: 1号艇モーター30%未満・2号艇ST遅い（1年分の平均ST 0.19以上、st_raw から計算）
B2 = pd.read_csv('/tmp/mbrace/out_all/boats.csv', low_memory=False, usecols=['date','jcd','race','waku','racer','st_raw'])
B2['st'] = pd.to_numeric(B2.st_raw, errors='coerce')
B2.loc[(B2.st < 0) | (B2.st > 1), 'st'] = None
avg = B2.groupby('racer').st.mean().rename('avgst')
b2 = B2[B2.waku == 2].join(avg, on='racer')[['date','jcd','race','avgst']]
A2 = A.merge(b2, on=['date','jcd','race'], how='left')
for name, d0 in (('5場', A2), ('住之江', A2[A2.jcd == 12])):
    print(f'--- {name}（12/02 11R の条件）')
    show('  + 1号艇モーター30%未満', d0.b1mot < 30, d0)
    show('  + 2号艇ST遅い(平均0.19以上)', d0.avgst >= 0.19, d0)
    show('  + 1号艇モーター30%未満 & 2号艇ST遅い', (d0.b1mot < 30) & (d0.avgst >= 0.19), d0)
    show('  + 4号艇カド得意 & 1号艇モーター30%未満', (d0.b4kado >= 5) & (d0.b1mot < 30), d0)
    show('  + 4号艇カド得意 & 2号艇ST遅い', (d0.b4kado >= 5) & (d0.avgst >= 0.19), d0)
