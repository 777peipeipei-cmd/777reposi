// usage: node live/schedule.js YYYYMMDD [place...]  -> prints "place race deadline name" for each race
// 各場の最後に "place day <初日|N日目|最終日> <何日目>/<節の日数>" も出す
// place: 4=平和島 1=桐生 24=大村 15=丸亀 12=住之江 (default all five)
const { chromium } = require('playwright');
const [hd, ...ps] = process.argv.slice(2);
const places = ps.length ? ps.map(Number) : [4, 1, 24, 15, 12];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  for (const pn of places) {
    await p.goto(`https://kyoteibiyori.com/race_ichiran.php?place_no=${pn}&race_no=1&hiduke=${hd}`, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
    await p.waitForFunction(() => document.body.innerText.includes('締切時刻'), { timeout: 20000 }).catch(() => {});
    await p.waitForTimeout(1500);
    const t = await p.evaluate(() => document.body.innerText);
    const re = /(\d+)R (\S*?)締切時刻：(\d+:\d+)(\S*)/g; let m, n = 0;
    while ((m = re.exec(t))) { console.log(pn, m[1], m[3], m[2] + (m[4] || '')); n++; }
    if (!n) console.log(pn, 'none');
    else {
      // 節の何日目か（例: "初日", "3日目", "最終日"）と節の日数
      const lab = (t.match(/\d{4}\/\d{1,2}\/\d{1,2}[\s\S]{0,5}?/) && t.match(/(初日|\d+日目|最終日)\d{4}\/\d{1,2}\/\d{1,2}/));
      const all = [...t.matchAll(/\d{1,2}\/\d{1,2}\n(初日|\d+日目|最終日)/g)].map(x => x[1]);
      console.log(pn, 'day', lab ? lab[1] : '?', `${lab ? (lab[1] === '初日' ? 1 : lab[1] === '最終日' ? all.length : parseInt(lab[1])) : '?'}/${all.length || '?'}`);
      const stop = [...t.matchAll(/(\d{1,2}\/\d{1,2})\n(中止|順延)/g)].map(x => x[1] + x[2]);
      if (stop.length) console.log(pn, 'stop', stop.join(' '), '（節の日程に中止・順延あり。今日が入っていれば予想しない）');
    }
    await p.waitForTimeout(1500);
  }
  await b.close();
})();
