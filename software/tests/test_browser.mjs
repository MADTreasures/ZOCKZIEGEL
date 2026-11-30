// Automatischer Browsertest fuer Menue, Server und Beispielspiele.
// Laeuft am PC im Headless-Chromium (Playwright) – NICHT auf dem Raspberry Pi.
// Die 3D-Bildraten hier stammen vom Software-Renderer des Testrechners und
// sagen nichts ueber die Leistung des ZOCKZIEGEL aus.
//
// Aufruf:  node software/tests/test_browser.mjs [Breite Hoehe]
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import http from 'node:http';

const here = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(import.meta.url)('playwright');   // npm i -D playwright (oder global installiert)
const PORT = 8097;
const W = Number(process.argv[2]) || 480, H = Number(process.argv[3]) || 320;
const shots = process.env.ZZ_SHOTS || '';
const results = [];
let failed = 0;
function check(name, cond, detail = '') {
  results.push(`${cond ? 'OK  ' : 'FAIL'} ${name}${detail ? ' – ' + detail : ''}`);
  if (!cond) failed++;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function raw(method, urlPath, headers = {}, body = null) {
  return new Promise((resolve, reject) => {
    const req = http.request({ host: '127.0.0.1', port: PORT, method, path: urlPath, headers }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, body: Buffer.concat(chunks) }));
    });
    req.on('error', reject);
    if (body) req.write(body);
    req.end();
  });
}

const server = spawn('python3', [path.join(here, '..', 'zockziegel', 'server.py'), '--port', String(PORT), '--fake-system'],
  { stdio: ['ignore', 'inherit', 'inherit'] });
await sleep(1200);

const browser = await chromium.launch({
  // dieselben fuer das Verhalten wichtigen Schalter wie in system/kiosk-session.sh
  args: ['--autoplay-policy=no-user-gesture-required', '--disable-site-isolation-trials',
    '--disable-features=OverscrollHistoryNavigation,Translate',
    '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist',
    ...(process.env.ZZ_CHROMIUM_ARGS || '').split(' ').filter(Boolean)],
});
try {
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  const consoleLines = [];
  const errors = [];
  page.on('console', (m) => { consoleLines.push(m.text()); if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
  const shot = async (name) => { if (shots) await page.screenshot({ path: path.join(shots, `${name}_${W}x${H}.png`) }); };
  const gameFrame = () => page.frames().find((f) => f !== page.mainFrame() && f.url().startsWith('http'));
  const overlayOpen = () => page.evaluate(() => !document.getElementById('overlay').hidden);
  const selLabel = () => page.evaluate(() => document.querySelector('#overlay-items .sel span')?.textContent);

  // ---- HTTP-Ebene --------------------------------------------------------
  let r = await raw('GET', '/api/games', { Host: `localhost:${PORT}` });
  const games = JSON.parse(r.body).games;
  check('API listet 4 Beispielspiele', games.length === 4, games.map((g) => g.id).join(','));
  check('Spiel-URL hat eigene Herkunft', games[0].url === `http://ziegelbrecher.localhost:${PORT}/index.html`, games[0].url);
  r = await raw('GET', '/games/../zockziegel/server.py', { Host: `localhost:${PORT}` });
  check('Pfadausbruch /games/../ wird abgewiesen', r.status === 404, 'HTTP ' + r.status);
  r = await raw('GET', '/..%2f..%2fzockziegel/server.py', { Host: `localhost:${PORT}` });
  check('Pfadausbruch mit %2f wird abgewiesen', r.status === 404, 'HTTP ' + r.status);
  r = await raw('GET', '/index.html', { Host: `gibt-es-nicht.localhost:${PORT}` });
  check('Unbekannte Spiel-Herkunft liefert 404', r.status === 404, 'HTTP ' + r.status);
  r = await raw('GET', '/api/games', { Host: `ziegelbrecher.localhost:${PORT}` });
  check('API ist ueber Spiel-Herkunft nicht erreichbar', r.status === 404 || r.status === 403, 'HTTP ' + r.status);
  r = await raw('POST', '/api/power', { Host: `localhost:${PORT}`, 'Content-Type': 'text/plain', 'Content-Length': 21 }, '{"action":"poweroff"}');
  check('POST ohne X-Zockziegel-Kopf wird abgewiesen', r.status === 403, 'HTTP ' + r.status);
  r = await raw('POST', '/api/power', { Host: `localhost:${PORT}`, 'X-Zockziegel': '1', Origin: `http://ziegelbrecher.localhost:${PORT}`, 'Content-Type': 'application/json', 'Content-Length': 21 }, '{"action":"poweroff"}');
  check('POST mit fremder Herkunft wird abgewiesen', r.status === 403, 'HTTP ' + r.status);
  r = await raw('GET', '/games/ziegelflug/three.module.min.js', { Host: `localhost:${PORT}`, Range: 'bytes=0-99' });
  check('Teilabruf (Range) funktioniert', r.status === 206 && r.body.length === 100 && r.headers['content-range']?.startsWith('bytes 0-99/'), `HTTP ${r.status}, ${r.body.length} Bytes`);
  check('JavaScript-MIME-Typ korrekt', String(r.headers['content-type']).startsWith('text/javascript'), r.headers['content-type']);

  // ---- Menue -------------------------------------------------------------
  await page.goto(`http://localhost:${PORT}/`);
  await page.waitForSelector('.game');
  check('Menue zeigt 4 Eintraege', (await page.locator('.game').count()) === 4);
  const fits = await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight);
  check('Menue passt ohne Rollbalken auf das Display', fits);
  await shot('01_menue');
  const first = await page.locator('.game.sel .title').textContent();
  await page.keyboard.press('ArrowDown');
  const second = await page.locator('.game.sel .title').textContent();
  check('Steuerkreuz unten waehlt naechstes Spiel', first !== second, `${first} -> ${second}`);
  await page.keyboard.press('ArrowUp');

  await page.keyboard.press('Enter');                 // START -> Einstellungen
  check('START oeffnet Einstellungen', await overlayOpen());
  const v0 = (await (await fetch(`http://localhost:${PORT}/api/status`)).json()).volume;
  await page.keyboard.press('ArrowRight');
  await sleep(300);
  const v1 = (await (await fetch(`http://localhost:${PORT}/api/status`)).json()).volume;
  check('Steuerkreuz rechts erhoeht Lautstaerke', v1 === v0 + 6, `${v0} -> ${v1}`);
  await shot('02_einstellungen');
  await page.keyboard.press('ArrowLeft');
  await page.keyboard.press('KeyZ');                  // B -> zurueck
  check('B schliesst Einstellungen', !(await overlayOpen()));

  // ---- 2D-Spiel starten, spielen, Pausenmenue, zurueck ---------------------
  await page.keyboard.press('Space');                 // A -> Spiel starten
  await page.waitForFunction(() => !document.getElementById('stage').hidden);
  await sleep(1500);
  let frame = gameFrame();
  check('Spiel laeuft im iframe mit eigener Herkunft', !!frame && frame.url().startsWith(`http://ziegelbrecher.localhost:${PORT}/`), frame?.url());
  check('Spiel hat den Tastaturfokus', await frame.evaluate(() => document.hasFocus()));
  await page.keyboard.press('Space');                 // A: Titel -> Aufschlag
  await page.keyboard.press('Space');                 // A: Ball starten
  await sleep(300);
  check('Tasten kommen im Spiel an (Modus "play")', (await frame.evaluate(() => window.__zz.mode)) === 'play');
  const x0 = await frame.evaluate(() => window.__zz.paddle.x);
  await page.keyboard.down('ArrowRight'); await sleep(350); await page.keyboard.up('ArrowRight');
  const x1 = await frame.evaluate(() => window.__zz.paddle.x);
  check('Schlaeger bewegt sich bei gehaltenem Steuerkreuz', x1 > x0 + 20, `${x0.toFixed(0)} -> ${x1.toFixed(0)}`);
  await shot('03_ziegelbrecher');
  await frame.evaluate(() => localStorage.setItem('ziegelbrecher.best', '4711'));
  check('Spielstand liegt NICHT in der Herkunft des Menues', (await page.evaluate(() => localStorage.getItem('ziegelbrecher.best'))) === null);
  const blocked = await frame.evaluate(async (port) => {
    try {
      const res = await fetch(`http://localhost:${port}/api/power`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Zockziegel': '1' }, body: '{"action":"poweroff"}' });
      return 'HTTP ' + res.status;
    } catch (e) { return 'blockiert'; }
  }, PORT);
  check('Spiel kann die System-API nicht aufrufen', blocked === 'blockiert', blocked);
  const topNav = await frame.evaluate(() => { try { window.top.location.href = 'about:blank'; return 'erlaubt'; } catch (e) { return 'blockiert'; } });
  await sleep(300);
  check('Spiel kann das Menue nicht wegnavigieren', page.url().startsWith(`http://localhost:${PORT}/`), topNav);

  await raw('POST', '/api/debug/menu', { Host: `localhost:${PORT}`, 'X-Zockziegel': '1', 'Content-Type': 'application/json', 'Content-Length': 2 }, '{}');
  await sleep(500);
  check('MENU-Ereignis (SSE) oeffnet das Pausenmenue', await overlayOpen());
  check('Spiel pausiert, wenn das Pausenmenue offen ist', (await frame.evaluate(() => window.__zz.mode)) === 'pause');
  await shot('04_pausenmenue');
  await page.keyboard.press('ArrowDown');
  check('Tasten steuern jetzt das Pausenmenue', (await selLabel()) === 'Lautstärke', await selLabel());
  await page.keyboard.press('ArrowUp');
  await page.keyboard.press('Space');                 // Weiter spielen
  await sleep(200);
  check('"Weiter spielen" gibt dem Spiel den Fokus zurueck', !(await overlayOpen()) && await frame.evaluate(() => document.hasFocus()));
  await raw('POST', '/api/debug/menu', { Host: `localhost:${PORT}`, 'X-Zockziegel': '1', 'Content-Type': 'application/json', 'Content-Length': 2 }, '{}');
  await sleep(400);
  for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowDown');
  check('Eintrag "Zurück zum Menü" erreichbar', (await selLabel()) === 'Zurück zum Menü', await selLabel());
  await page.keyboard.press('Space');
  await sleep(400);
  check('Rueckkehr zum Spielemenue', await page.evaluate(() => !document.getElementById('menu').hidden && document.getElementById('stage').hidden));
  check('Zuletzt gespieltes Spiel bleibt ausgewaehlt', (await page.locator('.game.sel .title').textContent()) === 'Ziegelbrecher');

  // Spielstand ueberlebt Neustart des Spiels
  await page.keyboard.press('Space');
  await sleep(1200);
  frame = gameFrame();
  check('Bestwert ist nach erneutem Start noch da', (await frame.evaluate(() => window.__zz.best)) === 4711);
  await page.evaluate(() => window.zzMenuButton());
  for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Space');
  await sleep(300);

  // ---- Tastentest: gleichzeitig gedrueckte Tasten ---------------------------
  await page.keyboard.press('ArrowDown'); await page.keyboard.press('ArrowDown');
  check('Tastentest ausgewaehlt', (await page.locator('.game.sel .title').textContent()) === 'Tasten- und Soundtest');
  await page.keyboard.press('Space');
  await sleep(1000);
  frame = gameFrame();
  for (const k of ['ArrowLeft', 'ArrowUp', 'Space', 'KeyZ', 'KeyX']) await page.keyboard.down(k);
  await sleep(200);
  const tt = await frame.evaluate(() => ({ max: window.__zz.maxDown, audio: window.__zz.audio && window.__zz.audio.state }));
  check('5 gleichzeitig gedrueckte Tasten werden erkannt', tt.max === 5, 'max ' + tt.max);
  check('Ton startet ohne Mausklick (AudioContext laeuft)', tt.audio === 'running', String(tt.audio));
  await shot('05_tastentest');
  for (const k of ['ArrowLeft', 'ArrowUp', 'Space', 'KeyZ', 'KeyX']) await page.keyboard.up(k);
  await page.evaluate(() => window.zzMenuButton());
  for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Space');
  await sleep(300);

  // ---- 3D ------------------------------------------------------------------
  const p3 = await browser.newPage({ viewport: { width: W, height: H } });
  const lines3 = [];
  p3.on('console', (m) => lines3.push(m.text()));
  p3.on('pageerror', (e) => errors.push('3D pageerror: ' + e.message));
  await p3.goto(`http://dreid-test.localhost:${PORT}/index.html?auto=1&level=2&seconds=5`);
  await p3.waitForFunction(() => window.__zz && window.__zz.result && !window.__zz.bench, null, { timeout: 60000 });
  const res3 = await p3.evaluate(() => ({ info: window.__zz.info, result: window.__zz.result }));
  check('3D-Test: WebGL-1-Kontext vorhanden', res3.info.ok, res3.info.renderer);
  check('3D-Test: Referenzszene hat 4992 Dreiecke in 26 Aufrufen', res3.result.triangles === 4992 && res3.result.draw_calls === 26);
  check('3D-Test: Software-Renderer wird als solcher erkannt', res3.info.software === /swiftshader|llvmpipe/i.test(res3.info.renderer), res3.info.renderer);
  if (shots) await p3.screenshot({ path: path.join(shots, `06_dreid-test_${W}x${H}.png`) });
  results.push(`INFO 3D-Test auf dem TESTRECHNER (Software-Renderer, nicht der Pi): ${res3.result.avg_fps} B/s Mittel, ${res3.result.low1_fps} B/s schlechtestes 1 %`);

  await p3.goto(`http://ziegelflug.localhost:${PORT}/index.html?bench=1&seconds=5`);
  await p3.waitForFunction(() => window.__zz && window.__zz.result, null, { timeout: 60000 });
  const zf = await p3.evaluate(() => window.__zz.result);
  check('Ziegelflug: three.js r162 rendert mit WebGL 1', zf.webgl2 === false && zf.frames > 5, `${zf.frames} Bilder`);
  check('Ziegelflug: Szene innerhalb des Budgets (<= 5000 Dreiecke, <= 20 Aufrufe)', zf.triangles <= 5000 && zf.triangles >= 3000 && zf.draw_calls <= 20, `${zf.triangles} Dreiecke, ${zf.draw_calls} Aufrufe`);
  results.push(`INFO Ziegelflug auf dem TESTRECHNER (Software-Renderer): ${zf.avg_fps} B/s Mittel, ${zf.triangles} Dreiecke, ${zf.draw_calls} Aufrufe`);
  await p3.goto(`http://ziegelflug.localhost:${PORT}/index.html`);
  await sleep(800);
  await p3.keyboard.press('Space');
  await sleep(1500);
  if (shots) await p3.screenshot({ path: path.join(shots, `07_ziegelflug_${W}x${H}.png`) });
  check('Ziegelflug: Spiel startet mit A', (await p3.evaluate(() => window.__zz.state.mode)) === 'play');
  await p3.close();

  // ---- Ausschalten -----------------------------------------------------------
  await page.keyboard.press('Enter');
  for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowDown');
  check('Eintrag "Ausschalten" erreichbar', (await selLabel()) === 'Ausschalten', await selLabel());
  await page.keyboard.press('Space');
  check('Sicherheitsabfrage steht zuerst auf "Nein"', (await selLabel()) === 'Nein, zurück', await selLabel());
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Space');
  await sleep(400);
  check('Ausschalt-Hinweis wird angezeigt', await page.evaluate(() => !document.getElementById('notice').hidden));
  await shot('08_ausschalten');
  // Die drei absichtlich provozierten Sperren (CORS, Sandbox) sind erwartete Meldungen.
  const unexpected = errors.filter((e) => !/CORS policy|net::ERR_FAILED|Unsafe attempt to initiate navigation/.test(e));
  check('Keine unerwarteten JavaScript-Fehler im Menue/Spiel', unexpected.length === 0, unexpected.join(' | '));
} catch (e) {
  check('Testlauf ohne Ausnahme', false, e.stack || String(e));
} finally {
  await browser.close();
  server.kill();
}
console.log(results.join('\n'));
console.log(failed ? `\n${failed} Pruefung(en) FEHLGESCHLAGEN` : `\nAlle ${results.filter((l) => l.startsWith('OK')).length} Pruefungen bestanden (${W}x${H})`);
process.exit(failed ? 1 : 0);
