// Borrador en movimiento para los ojos (no es la entrega): 10 cuadros por segundo, tamaño reducido y con sonido.
//   node <skill>/scripts/borrador.mjs <Composición> [salida.mp4] [escala=0.35] [cada=3]
import {createRequire} from 'node:module';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

// Remotion se toma del proyecto desde el que se ejecuta, no de la carpeta de la skill
const pide = createRequire(path.resolve('package.json'));
const {bundle} = pide('@remotion/bundler');
const {renderFrames, selectComposition} = pide('@remotion/renderer');

const [id, salida = `out/borradores/${id}.mp4`, escala = '0.35', cada = '3'] = process.argv.slice(2);
if (!id) throw new Error('Falta el id de la composición');
const t0 = Date.now();
fs.mkdirSync('out/borradores', {recursive: true});
fs.mkdirSync(path.dirname(salida), {recursive: true});
const tmp = fs.mkdtempSync(path.resolve('out/borradores/.tmp-')); // fuera de /tmp: el servidor lo borra al reiniciar
try {
  const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true, rspack: true, outDir: path.join(tmp, 'b')});
  const comun = {serveUrl, chromiumOptions: {gl: 'swangle'}, logLevel: 'error'};
  const composition = await selectComposition({...comun, id});
  let n = 0;
  await renderFrames({...comun, composition, inputProps: composition.props, outputDir: path.join(tmp, 'f'), imageFormat: 'jpeg', jpegQuality: 88, scale: Number(escala), everyNthFrame: Number(cada), concurrency: 2, muted: true, onStart: () => {}, onFrameUpdate: () => {
    if (++n % 30 === 0) console.log(`${n} cuadros · ${Math.round((Date.now() - t0) / 1000)} s`);
  }});
  const cuadros = fs.readdirSync(path.join(tmp, 'f')).filter((x) => x.endsWith('.jpeg')).sort((a, b) => a.localeCompare(b, 'en', {numeric: true}));
  cuadros.forEach((x, i) => fs.renameSync(path.join(tmp, 'f', x), path.join(tmp, `${String(i).padStart(5, '0')}.jpeg`)));
  const voz = composition.props.voz ? ['-i', path.join('public', composition.props.voz)] : [];
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(composition.fps / Number(cada)), '-i', path.join(tmp, '%05d.jpeg'), ...voz, '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', ...(voz.length ? ['-c:a', 'aac', '-b:a', '160k'] : []), '-t', String(composition.durationInFrames / composition.fps), salida]);
  console.log(`${salida} · ${cuadros.length} cuadros · ${voz.length ? 'con sonido' : 'SIN sonido'} · ${Math.round((Date.now() - t0) / 1000)} s`);
} finally {
  fs.rmSync(tmp, {recursive: true, force: true});
}
process.exit(0);
