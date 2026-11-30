// Erzeugt die Montage- und Explosionsbilder in docs/img/ aus den STL-Dateien
// (cad/stl und cad/check). Hilfswerkzeug – zum Nachbau des Geraets nicht noetig.
//
//   THREE_DIR=/pfad/zu/node_modules/three node cad/tools/render_views.mjs
//
// Benoetigt: Node.js, Playwright (Chromium) und das npm-Paket "three".
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const cad = path.join(here, '..');
const out = path.join(cad, '..', 'docs', 'img');
const THREE_DIR = process.env.THREE_DIR;
if (!THREE_DIR) { console.error('THREE_DIR setzen (Ordner des npm-Pakets three)'); process.exit(1); }
const { chromium } = createRequire(import.meta.url)('playwright');
fs.mkdirSync(out, { recursive: true });

// Farbschema wie in zockziegel.scad (col_front, col_back, col_buttons, col_joints, col_trays)
const C = { shell: '#b24a36', shell2: '#b24a36', btn: '#c9c5b6', joint: '#8f8f86', tray: '#e2b23c', lcd: '#1d1d1f', pi: '#2e7d32', board: '#b58a1a', pico: '#1e6b3a', blue: '#1f5fb4', bat: '#9aa0a6', spk: '#4a4a4a', plug: '#777' };
// [Datei, Farbe, Explosionsversatz in Z, Deckkraft]
const ASM = [
  ['check/asm_front.stl', C.shell, 70, 1], ['render/paint_front.stl', C.joint, 70, 1], ['check/asm_dpad.stl', C.btn, 95, 1], ['check/asm_action_button.stl', C.btn, 95, 1],
  ['check/asm_pill_button.stl', C.btn, 95, 1], ['check/asm_menu_button.stl', C.btn, 95, 1],
  ['check/mock_display.stl', C.lcd, 38, 1], ['check/mock_board.stl', C.board, 38, 1], ['check/mock_speaker.stl', C.spk, 38, 1],
  ['check/asm_spacer.stl', C.tray, 18, 1], ['check/asm_speaker_pad.stl', C.tray, 18, 1], ['check/asm_upper_tray.stl', C.tray, 10, 1],
  ['check/mock_pi.stl', C.pi, -12, 1], ['check/mock_powerboost.stl', C.blue, -12, 1], ['check/mock_pam.stl', C.blue, -12, 1],
  ['check/asm_lower_tray.stl', C.tray, -28, 1], ['check/mock_battery.stl', C.bat, -50, 1], ['check/mock_pico.stl', C.pico, -50, 1],
  ['check/asm_back.stl', C.shell2, -85, 1], ['render/paint_back.stl', C.joint, -85, 1],
];
const VIEWS = [
  { name: 'montage_vorn', files: ASM, explode: 0, dir: [0.55, -0.35, 1], hide: [], w: 900, h: 1200 },
  { name: 'montage_hinten', files: ASM, explode: 0, dir: [-0.55, -0.35, -1], hide: [], w: 900, h: 1200 },
  { name: 'montage_hinten_offen', files: ASM, explode: 0, dir: [-0.5, -0.4, -1], hide: ['asm_back', 'paint_back'], w: 900, h: 1200 },
  { name: 'montage_ohne_traeger', files: ASM, explode: 0, dir: [-0.45, -0.35, -1], hide: ['asm_back', 'paint_back', 'asm_lower_tray', 'asm_upper_tray', 'mock_battery', 'mock_pico', 'mock_powerboost', 'mock_pam', 'mock_pi'], w: 900, h: 1200 },
  { name: 'explosion', files: ASM, explode: 1, dir: [1, -0.25, 0.42], hide: [], w: 1500, h: 1100 },
  { name: 'front_innen', files: [['check/asm_front.stl', C.shell, 0, 1], ['render/paint_front.stl', C.joint, 0, 1]], explode: 0, dir: [-0.35, -0.45, -1], hide: [], w: 900, h: 1200 },
  { name: 'rueck_innen', files: [['check/asm_back.stl', C.shell2, 0, 1], ['render/paint_back.stl', C.joint, 0, 1]], explode: 0, dir: [0.35, -0.45, 1], hide: [], w: 900, h: 1200 },
  { name: 'schnitt_seite', files: ASM, explode: 0, dir: [1, 0, 0.0001], hide: [], clipX: 47.6, w: 1400, h: 500, up: [0, 0, 1] },
];

const mime = { '.html': 'text/html', '.js': 'text/javascript', '.stl': 'model/stl' };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0]);
  const file = url.startsWith('/three/') ? path.join(THREE_DIR, url.slice(7)) : url === '/' ? null : path.join(cad, url);
  if (!file) {
    res.writeHead(200, { 'Content-Type': 'text/html' });
    return res.end(`<!doctype html><body style="margin:0;background:#fff"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
window.renderView = async (v) => {
  document.body.innerHTML = '';
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(v.w, v.h); renderer.setClearColor(0xffffff); renderer.localClippingEnabled = true;
  document.body.append(renderer.domElement);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8a8a, 1.9));
  const loader = new STLLoader(); const box = new THREE.Box3();
  const planes = v.clipX ? [new THREE.Plane(new THREE.Vector3(-1, 0, 0), v.clipX)] : [];
  for (const [file, color, dz, op] of v.files) {
    if (v.hide.some((h) => file.includes(h))) continue;
    const geo = await loader.loadAsync('/' + file); geo.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0.0, transparent: op < 1, opacity: op, clippingPlanes: planes, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(geo, mat); mesh.position.z = v.explode ? dz : 0; scene.add(mesh);
    const edges = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 28), new THREE.LineBasicMaterial({ color: 0x222222, transparent: true, opacity: 0.35, clippingPlanes: planes }));
    edges.position.copy(mesh.position); scene.add(edges);
    box.expandByObject(mesh);
  }
  const c = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3());
  const dir = new THREE.Vector3(...v.dir).normalize();
  const light = new THREE.DirectionalLight(0xffffff, 1.6); light.position.copy(c).addScaledVector(dir, 300).add(new THREE.Vector3(60, 120, 40)); scene.add(light);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 5000);
  cam.up.set(...(v.up || [0, 1, 0])); cam.position.copy(c).addScaledVector(dir, 800); cam.lookAt(c); cam.updateMatrixWorld();
  // Bildausschnitt aus den projizierten Eckpunkten der Huellbox bestimmen
  const inv = cam.matrixWorldInverse; let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
  for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) {
    const p = new THREE.Vector3(x, y, z).applyMatrix4(inv); minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x); minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
  }
  const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2; let hw = (maxX - minX) / 2 * 1.06, hh = (maxY - minY) / 2 * 1.06;
  if (hw / hh > v.w / v.h) hh = hw * v.h / v.w; else hw = hh * v.w / v.h;
  cam.left = cx - hw; cam.right = cx + hw; cam.top = cy + hh; cam.bottom = cy - hh; cam.updateProjectionMatrix();
  renderer.render(scene, cam);
  return true;
};
</script></body>`);
  }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': mime[path.extname(file)] || 'application/octet-stream' }); res.end(data);
  });
}).listen(8099);

const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist'] });
const only = process.argv[2];
for (const v of VIEWS) {
  if (only && v.name !== only) continue;
  const page = await browser.newPage({ viewport: { width: v.w, height: v.h }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error('Fehler:', e.message));
  await page.goto('http://localhost:8099/');
  await page.waitForFunction(() => window.renderView);
  await page.evaluate((view) => window.renderView(view), v);
  await page.screenshot({ path: path.join(out, v.name + '.png') });
  console.log('geschrieben', v.name + '.png');
  await page.close();
}
await browser.close(); server.close();
