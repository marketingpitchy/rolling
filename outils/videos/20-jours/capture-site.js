const { chromium } = require('playwright');
(async () => {
	const b = await chromium.launch();
	const p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1.5 });
	await p.goto('https://agence-rolling.fr/', { waitUntil: 'networkidle', timeout: 60000 });
	await p.evaluate(() => { document.documentElement.classList.add('rl-intro-vu'); document.querySelectorAll('.rl-intro').forEach((e) => e.remove()); });
	await p.getByRole('button', { name: 'Refuser' }).first().click({ timeout: 8000 }).catch(() => console.log('pas de bandeau'));
	await p.waitForTimeout(6000);
	await p.evaluate(() => { document.querySelectorAll('body *').forEach((e) => { const cs = getComputedStyle(e); if (cs.position === 'fixed') { const r = e.getBoundingClientRect(); if (r.width < 160 && r.height < 160 && r.left > 1200) e.style.display = 'none'; } }); });
		await p.screenshot({ path: __dirname + '/site-hero.png' });
	// Quelques autres vues : réalisations, guides.
	for (const [nom, url] of [['realisations', 'https://agence-rolling.fr/realisations/'], ['guides', 'https://agence-rolling.fr/guides/'], ['agence', 'https://agence-rolling.fr/agence/']]) {
		await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
		await p.evaluate(() => { document.querySelectorAll('.rl-intro').forEach((e) => e.remove()); });
		await p.waitForTimeout(3000);
		await p.evaluate(() => { document.querySelectorAll('body *').forEach((e) => { const cs = getComputedStyle(e); if (cs.position === 'fixed') { const r = e.getBoundingClientRect(); if (r.width < 160 && r.height < 160 && r.left > 1200) e.style.display = 'none'; } }); });
		await p.screenshot({ path: __dirname + '/site-' + nom + '.png' });
	}
	await b.close();
})();
