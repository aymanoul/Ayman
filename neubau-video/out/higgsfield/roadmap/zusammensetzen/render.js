const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [suffix, out] = process.argv.slice(2);
  let html = fs.readFileSync('roadmap.html', 'utf8');
  const names = ['1_aushub','2_keller','3_erdgeschoss','4_etage1','5_dach_pv','6_fertig'];
  names.forEach((n, i) => { html = html.replace('src="B' + (i + 1) + '"', 'src="bilder/' + n + suffix + '"'); });
  fs.writeFileSync('_tmp.html', html);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1218 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve('_tmp.html')); await p.waitForTimeout(800);
  await p.screenshot({ path: out, type: 'jpeg', quality: 93 }); await b.close();
})();
