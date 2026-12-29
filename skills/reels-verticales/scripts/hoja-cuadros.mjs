// Hoja de revisión: node <skill>/scripts/hoja-cuadros.mjs <composición> <salida.png> [escala=0.4] cuadro cuadro …
import {createRequire} from 'node:module';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

// Remotion se toma del proyecto desde el que se ejecuta, no de la carpeta de la skill
const pide = createRequire(path.resolve('package.json'));
const {bundle} = pide('@remotion/bundler');
const {openBrowser, renderStill, selectComposition} = pide('@remotion/renderer');

const [id, salida, ...r] = process.argv.slice(2);
const escala = r[0].includes('.') ? Number(r.shift()) : 0.4;
const t0 = Date.now();
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'hoja-'));
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true, rspack: true, outDir: path.join(tmp, 'b')});
console.log('bundle', (Date.now() - t0) / 1000);
const chromiumOptions = {gl: 'swangle'};
const cola = [...r];
const imagenes = r.map((f) => path.join(tmp, `${f}.png`));
await Promise.all([0, 1].map(async () => {
  const puppeteerInstance = await openBrowser('chrome', {chromiumOptions});
  const comun = {serveUrl, puppeteerInstance, chromiumOptions, logLevel: 'error'};
  const composition = await selectComposition({...comun, id});
  for (let f = cola.shift(); f !== undefined; f = cola.shift()) await renderStill({...comun, composition, frame: Number(f), scale: escala, output: path.join(tmp, `${f}.png`)});
  await puppeteerInstance.close({silent: true});
}));
const col = Math.min(5, r.length);
const entradas = imagenes.flatMap((i) => ['-i', i]);
const filtro = r.length === 1 ? 'null' : `${r.map((_, i) => `[${i}]`).join('')}xstack=inputs=${r.length}:fill=black:layout=${r.map((_, i) => `${i % col ? Array(i % col).fill('w0').join('+') : 0}_${Math.floor(i / col) ? Array(Math.floor(i / col)).fill('h0').join('+') : 0}`).join('|')}`;
execFileSync('ffmpeg', ['-v', 'error', '-y', ...entradas, '-filter_complex', filtro, '-frames:v', '1', salida]);
fs.rmSync(tmp, {recursive: true});
console.log('total', (Date.now() - t0) / 1000);
process.exit(0);
