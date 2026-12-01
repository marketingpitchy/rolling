// node rendu.js apercu  -> images clés ; node rendu.js video -> toutes les images (30 i/s)
const { chromium } = require('playwright'); const fs = require('fs');
const D = __dirname, mode = process.argv[2] || 'apercu';
(async () => {
	const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
	const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
	const err = []; p.on('pageerror', (e) => err.push(e.message)); p.on('requestfailed', (r) => err.push('échec ' + r.url().slice(-60)));
	await p.goto('file://' + D + '/' + (process.env.PAGE || 'video.html'), { waitUntil: 'load' });
	await p.waitForFunction(() => window.pret === true); await p.evaluate(async () => { await Promise.all([...document.images].map((i) => i.decode().catch(() => {}))); });
	if (err.length) console.log(err.join('\n'));
	if (mode === 'apercu') {
		const ts = (process.argv[3] || '0.4,1.2,2.2,3.6,4.7,5.6,6.6,8.0,9.2,10.2,12.4,14.0,15.0,16.0,17.6').split(',').map(Number);
		fs.mkdirSync(D + '/' + (process.env.APERCU || 'apercu'), { recursive: true });
		for (const t of ts) { await p.evaluate((t) => rendre(t), t); await p.screenshot({ path: D + '/' + (process.env.APERCU || 'apercu') + '/t' + t.toFixed(1) + '.png' }); }
	} else {
		fs.rmSync(D + '/' + (process.env.IMAGES || 'images'), { recursive: true, force: true }); fs.mkdirSync(D + '/' + (process.env.IMAGES || 'images'));
		const n = Math.round(await p.evaluate(() => DUREE) * 30);
		for (let i = 0; i < n; i++) { await p.evaluate((t) => rendre(t), i / 30); await p.screenshot({ path: D + '/' + (process.env.IMAGES || 'images') + '/f' + String(i).padStart(4, '0') + '.png' }); }
		console.log(n, 'images');
	}
	await b.close();
})();
