"""大村 12/05 7R（固い→2-1-5）の確認。1号艇A2イン得意の固い、2号艇がB級の展示1位、大村7R の1号艇1着率・2号艇1着率（公式1年分）。
usage: python3 -I venues/kata_fail_omura7_check.py"""
import pandas as pd
S = pd.read_pickle('/tmp/mbrace/manshu.pkl')
B = pd.read_csv('/tmp/mbrace/out_all/boats.csv', low_memory=False, usecols=['date','jcd','race','waku','racer','cls','ex_time'])
B['exr'] = B.groupby(['date','jcd','race']).ex_time.rank(method='min')
st = pd.read_csv('live/racer_style.csv')
b1 = B[B.waku == 1].merge(st[['登番','c1_1着']], left_on='racer', right_on='登番', how='left')[['date','jcd','race','c1_1着']]
b2 = B[B.waku == 2].assign(b2bex1=lambda x: x.cls.astype(str).str.startswith('B') & (x.exr == 1))[['date','jcd','race','b2bex1']]
S = S.merge(b1, on=['date','jcd','race'], how='left').merge(b2, on=['date','jcd','race'], how='left')
ok = (S.wind < 5) & S.wakunari.fillna(True).astype(bool)
def show(n, m, d0):
    d = d0[m]; w = d.win.str[0]
    print(f'{n:44s} R={len(d):5d} 1号艇1着 {(w=="1").mean()*100:5.1f}%  2号艇1着 {(w=="2").mean()*100:5.1f}%  万舟 {d.man.mean()*100:5.1f}%')
for name, d0 in (('5場', S), ('大村', S[S.jcd == 24])):
    o = ok.loc[d0.index]
    print(f'--- {name}')
    show('土台（1号艇A1・風5m未満・枠なり）', o & (d0.b1cls == 'A1'), d0)
    show('1号艇A2・イン得意(+5以上)・風5m未満・枠なり', o & (d0.b1cls == 'A2') & (d0['c1_1着'] >= 5), d0)
    show('1号艇A2（色を問わず）・風5m未満・枠なり', o & (d0.b1cls == 'A2'), d0)
    show('土台 ＋ 2号艇がB級の展示1位', o & (d0.b1cls == 'A1') & d0.b2bex1.fillna(False).astype(bool), d0)
    show('A2イン得意 ＋ 2号艇がB級の展示1位', o & (d0.b1cls == 'A2') & (d0['c1_1着'] >= 5) & d0.b2bex1.fillna(False).astype(bool), d0)
    show('7R（全体）', d0.race == 7, d0)
    show('全体', d0.index == d0.index, d0)
