"""公式サイト（boatrace.jp）からデータを取る。kyoteibiyori が落ちている時の代わり。
周回タイムは公式に無いので出せない（RULES.md の「kyoteibiyori が落ちた日」を見る）。
usage:
  python3 -I live/official.py schedule YYYYMMDD [jcd ...]   締切と節の日（schedule.js と同じ形）
  python3 -I live/official.py card JCD R YYYYMMDD           出走表（級別・勝率・モーター・平均ST・選手の色）
  python3 -I live/official.py pre JCD R YYYYMMDD [組番 ...]  展示タイムと順位・進入・ST展示・風・3連単オッズ
  python3 -I live/official.py res JCD YYYYMMDD              12R分の結果（res_day.js と同じ形）
"""
import sys, re, time, csv, os, urllib.request, warnings
warnings.filterwarnings('ignore')
import bs4

BASE = 'https://www.boatrace.jp/owpc/pc/race/'
Z = str.maketrans('０１２３４５６７８９', '0123456789')


def get(page, **q):
    url = BASE + page + '?' + '&'.join(f'{k}={v}' for k, v in q.items())
    for i in range(3):
        try:
            h = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode('utf-8', 'replace')
            time.sleep(1)  # 公式サイトに負担をかけない
            return bs4.BeautifulSoup(h, 'lxml')
        except Exception as e:
            err = e; time.sleep(3)
    sys.exit(f'取得失敗 {url} {err}')


def text(el):
    for t in el.select('script,style'):
        t.decompose()
    return ' '.join(el.get_text(' ').split()).translate(Z)


def schedule(hd, jcds):
    for j in jcds or ['4', '1', '24', '15', '12']:
        s = get('raceindex', jcd=j, hd=hd)
        x = text(s)
        rs = re.findall(r'(\d{1,2})R (\d{1,2}:\d{2}) ', x)
        if not rs:
            print(j, 'none'); continue
        for r, t in rs[:12]:
            print(j, r, t)
        days = re.findall(r'(\d{1,2})月(\d{1,2})日 (初日|\d日目|最終日)', x)
        m, d = int(hd[4:6]), int(hd[6:8])
        lab = next((l for mm, dd, l in days if int(mm) == m and int(dd) == d), '?')
        n = next((k + 1 for k, (mm, dd, l) in enumerate(days) if int(mm) == m and int(dd) == d), '?')
        print(j, 'day', lab, f'{n}/{len(days) or "?"}')


def style():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'racer_style.csv')
    return {r['登番']: r for r in csv.DictReader(open(p, encoding='utf-8'))}


def card(j, r, hd):
    s = get('racelist', jcd=j, rno=r, hd=hd)
    x = text(s)
    m = re.search(r'締切予定時刻 ((?:\d{1,2}:\d{2} ?){12}) (\S+) (\d+m)', x)
    if m:
        print('レース', m.group(2), m.group(3))
    st = style()
    keys = {1: ('c1_1着', 'イン'), 2: ('c2_1着', '2コース'), 4: ('c4_1着', 'カド'), 5: ('c5_3着内', '5コース3着'), 6: ('c6_3着内', '6コース3着')}
    print('枠 登番 級 名前 年齢 F 平均ST 全国勝率 全国2連 当地勝率 当地2連 モーター2連 ボート2連 | 選手の色')
    for w, tb in enumerate(s.select('tbody.is-fs12')[:6], 1):
        t = text(tb)
        q = re.search(r'(\d{4}) / (A1|A2|B1|B2) (.+?) \S+/\S+ (\d+)歳/[\d.]+kg F(\d) L\d ([\d.-]+) ([\d.]+) ([\d.]+) [\d.]+ ([\d.]+) ([\d.]+) [\d.]+ \d+ ([\d.]+) [\d.]+ \d+ ([\d.]+)', t)
        if not q:
            print(w, '読めず', t[:80]); continue
        reg, cls, name, age, f, ast, nw, n2, lw, l2, m2, b2 = q.groups()
        mk = []
        rr = st.get(reg)
        if rr:
            if float(rr['前付け率']) >= 30: mk.append('前付け' + rr['前付け率'] + '%')
            if float(rr['外に出る率']) >= 10: mk.append('外に出る' + rr['外に出る率'] + '%')
            if w in keys and rr.get(keys[w][0]) not in (None, ''):
                d = float(rr[keys[w][0]])
                if d >= 5: mk.append(keys[w][1] + '得意+%.0f' % d)
                elif d <= -5: mk.append(keys[w][1] + '苦手%.0f' % d)
            if rr.get('平均ST') not in (None, ''):
                if float(rr['平均ST']) <= 0.13: mk.append('ST早い')
                elif float(rr['平均ST']) >= 0.19: mk.append('ST遅い')
        print(w, reg, cls, name.replace(' ', ''), age, f, ast, nw, n2, lw, l2, m2, b2, '|', '/'.join(mk) or ('普通' if rr else '-'))


def cancelled(s):
    return any('レース中止' in h.get_text() for h in s.select('h3'))


def pre(j, r, hd, combos):
    s = get('beforeinfo', jcd=j, rno=r, hd=hd)
    ex = []
    for w, tb in enumerate(s.select('tbody.is-fs12')[:6], 1):
        t = text(tb)
        q = re.search(r'^\d (.+?) ([\d.]+)kg ([\d.]+)? ?(-?[\d.]+)', t)
        ex.append((w, q.group(1).replace(' ', '') if q else '?', float(q.group(3)) if q and q.group(3) else None, q.group(4) if q else '?'))
    ts = sorted(e[2] for e in ex if e[2])
    if not ts:
        if cancelled(get('raceresult', jcd=j, rno=r, hd=hd)):
            print('レース中止'); return
        print('展示 まだ', '（締切が変更されている。schedule を取り直す）' if '締切予定時刻が変更' in text(s) else ''); return
    print('枠 名前 展示 順位 2位との差 チルト')
    for w, n, t, tl in ex:
        rank = (ts.index(t) + 1) if t else '-'
        print(w, n, t, rank, '%.2f' % (ts[1] - t if rank == 1 else t - ts[0]) if t else '-', tl)
    print('展示1位タイ' if len(ts) > 1 and ts[0] == ts[1] else '', end='')
    order = [b.get_text(strip=True) for b in s.select('.table1_boatImage1Number')]
    stt = [b.get_text(strip=True) for b in s.select('.table1_boatImage1Time')]
    if order:
        print('\n進入順の枠番:', ' '.join(order), '（枠なり）' if order == ['1', '2', '3', '4', '5', '6'] else '（枠なりでない）')
        print('ST展示（進入順）:', ' '.join(stt))
    wd = [c for el in s.select('[class*=is-wind]') for c in el.get('class') if re.match(r'is-wind\d+$', c)]
    w = [x.get_text(strip=True) for x in s.select('.weather1_bodyUnitLabelData')]
    print('気象 気温/風速/水温/波高', ' '.join(w), '風向', wd[0] if wd else '?')
    o = get('odds3t', jcd=j, rno=r, hd=hd)
    pts = [t.get_text(strip=True) for t in o.select('td.oddsPoint')]
    if len(pts) != 120:
        print('3連単オッズ まだ'); return
    odds = {}
    for i, v in enumerate(pts):
        row, col = divmod(i, 6)
        a = col + 1
        sec = [k for k in range(1, 7) if k != a][row // 4]
        thi = [k for k in range(1, 7) if k not in (a, sec)][row % 4]
        odds[f'{a}{sec}{thi}'] = v
    for c in [c.replace('-', '') for c in combos] or sorted(odds, key=lambda k: float(odds[k]) if odds[k].replace('.', '').isdigit() else 9e9)[:20]:
        print('-'.join(c), odds.get(c, '?'))


def res(j, hd):
    for r in range(1, 13):
        s = get('raceresult', jcd=j, rno=r, hd=hd)
        x = text(s)
        m = re.search(r'3連単 (\d) - (\d) - (\d) ¥([\d,]+) (\d+)', x)
        if not m and cancelled(s):
            print(r, 'レース中止'); continue
        if not m:
            print(r, '未確定'); break
        q = re.search(r'3連複 (\d) = (\d) = (\d) ¥([\d,]+)', x)
        k = re.search(r'決まり手 (\S+)', x)
        print(r, f'{m[1]}-{m[2]}-{m[3]}', f'{m[4]}円 {m[5]}番人気', k[1] if k else '', f'3連複{q[1]}={q[2]}={q[3]} {q[4]}円' if q else '')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'schedule': schedule(a[1], a[2:])
    elif a[0] == 'card': card(a[1], a[2], a[3])
    elif a[0] == 'pre': pre(a[1], a[2], a[3], a[4:])
    elif a[0] == 'res': res(a[1], a[2])
    else: sys.exit(__doc__)
