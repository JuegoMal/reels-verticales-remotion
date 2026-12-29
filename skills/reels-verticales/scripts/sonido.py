#!/usr/bin/env python3
"""Un solo comando para el sonido; une add-sound (mezcla), real-sfx (búsqueda) y earshot (crear y escuchar).

  (ejecutar desde el proyecto de Remotion)

  sonido.py montar ID              coloca la toma de voz en la duración del video → public/audio/ID.wav y ID.json
  sonido.py mezclar ID             voz + música + efectos a -14 LUFS → public/audio/ID-mezcla.wav, y créditos
  sonido.py escuchar ID [VIDEO]    earshot: qué suena, cuándo y si coincide con los momentos de la hoja
  sonido.py buscar [opciones]      real-sfx sobre la biblioteca CC0: --says "dark heavy" --max-dur 1 --query metal
  sonido.py crear "WORDS" -o F     earshot make (en inglés), solo si la biblioteca no tiene el sonido
  sonido.py indexar                vuelve a leer la biblioteca tras añadir sonidos

La hoja es guiones/hojas-de-sonido/ID.json (formato en referencias/sonido.md).
"""
import array, json, math, os, pathlib, re, subprocess, sys, tempfile, wave

R = next((d for d in [pathlib.Path.cwd(), *pathlib.Path.cwd().parents] if (d / 'package.json').exists()), pathlib.Path.cwd())  # proyecto de Remotion
A = pathlib.Path(os.environ.get('REEL_AUDIO', R / 'public/audio')); SK = pathlib.Path.home() / '.claude/skills'
BIB = pathlib.Path.home() / 'Music/ClaudeSoundLibrary'; SR, DUR = 44100, 15  # DUR se ajusta con "duracion" de la hoja
def corre(*c, **k): return subprocess.run([str(x) for x in c], check=True, **k)
def hoja(i):
    f = R / f'guiones/hojas-de-sonido/{i}.json'
    global DUR
    if not f.exists(): sys.exit(f'Falta la hoja {f}')
    h = json.loads(f.read_text()); DUR = h.get('duracion', 15); return h

def montar(i):
    h = hoja(i); W = h['palabras']; tramos = h.get('tramos'); info = {'reel': i, 'voz': h.get('voz_nombre', 'sin especificar')}
    if not tramos:  # sin toma: tiempos estimados y video sin sonido
        P = W; info['provisional'] = True
    else:
        with tempfile.TemporaryDirectory() as d:
            t = f'{d}/v.wav'; corre('ffmpeg', '-v', 'error', '-y', '-i', R / h['voz'], '-ac', 1, '-ar', SR, t)
            with wave.open(t) as w: v = array.array('h', w.readframes(w.getnframes()))
        def rms(s):
            x = v[int(s * SR):int(s * SR) + 660]; return math.sqrt(sum(y * y for y in x) / max(1, len(x)))
        def corte(k):
            a, b = W[k - 1][2] - .1, W[k][1] + .04
            return min((a + j * .004 for j in range(int((b - a) / .004))), key=rms) + .0075
        C = [0] + [corte(k) for k, _ in tramos[1:]] + [len(v) / SR]; P = []; out = array.array('h', [0]) * (DUR * SR)
        for c in C[1:-1]:
            r = rms(c - .0075); print(f'corte {c:.3f} s · nivel {r:.0f}', '← CAE EN LA VOZ: quite ese tramo' if r > 150 else 'en silencio')
        for k, (n, ini) in enumerate(tramos):
            sig = tramos[k + 1][0] if k + 1 < len(tramos) else len(W); d = ini - W[n][1]
            i0, i1, o = int(C[k] * SR), min(len(v), int(C[k + 1] * SR)), int((C[k] + d) * SR)
            for m in range(i0, i1):
                if 0 <= o + m - i0 < len(out): out[o + m - i0] = int(v[m] * min(1, (m - i0 + 1) / 220, (i1 - m) / 400))
            P += [(t, max(a, C[k]) + d, min(b, C[k + 1]) + d) for t, a, b in W[n:sig]]
        for x, y in zip(P, P[1:]):
            if y[1] < x[2] - .02: sys.exit(f'Se pisan «{x[0]}» y «{y[0]}»: separe los tramos')
        with wave.open(str(A / f'{i}.wav'), 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
    if P[-1][2] > DUR - .15: sys.exit(f'La voz termina en {P[-1][2]:.2f} s; el máximo es {DUR - .15:.2f}')
    info['palabras'] = [{'texto': t, 'inicioMs': round(a * 1000), 'finMs': round(b * 1000)} for t, a, b in P]
    (A / f'{i}.json').write_text(json.dumps(info, ensure_ascii=False, indent=1))
    print('cuadro de cada palabra:', ' '.join(f'{t}@{round(a * 30)}' for t, a, _ in P))

def mide(f):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr.rsplit('Summary', 1)[1]
    return float(re.search(r'I:\s+(-?[\d.]+|-inf)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf)', e)[1])

def mezclar(i):
    h = hoja(i); d = json.loads((BIB / 'index.json').read_text()); d = d.get('sounds', d) if isinstance(d, dict) else d; por = d if isinstance(d, dict) else {pathlib.Path(x['file']).stem: x for x in d}
    ev, cred = [], []
    for x in h['efectos']:
        e = {k: v for k, v in x.items() if k not in ('cuadro', 'que')} | {'at': round(x['cuadro'] / 30, 3), 'label': x['que']}; e.setdefault('align', 'peak')
        if '/' in e['sound']:  # sonido propio (earshot o descargado por el usuario): exige declarar el origen
            if not x.get('origen'): sys.exit(f"«{x['que']}»: un archivo propio necesita \"origen\" para los créditos")
            e.pop('origen'); e['sound'] = str(R / e['sound']); cred.append(f"| {x['que']} | {pathlib.Path(x['sound']).name} | {x['origen']} | — |")
        else:
            s = por.get(e['sound']) or sys.exit(f"{e['sound']} no está en la biblioteca")
            if s['license'] != 'cc0': sys.exit(f"{e['sound']} no es CC0: {s['license']}")
            cred.append(f"| {x['que']} | {s['title']} | {s['creator']} · CC0 1.0 | {s['landing_url']} |")
        ev.append(e)
    m = h['musica']; C = pathlib.Path(os.environ.get('REEL_CREDITOS', R / f"out/{h['carpeta']}/creditos-de-sonido")); C.mkdir(parents=True, exist_ok=True)
    cues = {'video': '', 'duration': DUR, 'music_gain_db': 0, 'end_fade': .3, 'events': [
        {'sound': str(A / f'{i}.wav'), 'bus': 'dialog', 'at': 0, 'align': 'start', 'label': 'voz'}, {'sound': str(R / m['archivo']), 'bus': 'music', 'at': 0, 'align': 'start', 'gain': m['gain'], 'label': 'música'}, *ev]}
    f = C / f'{i}-cues.json'; f.write_text(json.dumps(cues, ensure_ascii=False, indent=1))
    with tempfile.TemporaryDirectory() as t:
        crudo = f'{t}/c.wav'; o = corre(SK / 'add-sound/scripts/run', 'mix', f, crudo, capture_output=True, text=True).stdout
        print(o[o.find('timing:'):].strip()); g = -14 - mide(crudo)[0]; sal = A / f'{i}-mezcla.wav'
        for _ in range(3):
            corre('ffmpeg', '-v', 'error', '-y', '-i', crudo, '-af', f'volume={g}dB,aresample=176400,alimiter=limit=0.84:level=0:attack=4:release=60,aresample=44100', '-t', DUR, '-c:a', 'pcm_s16le', sal)
            lufs, pico = mide(sal)
            if abs(lufs + 14) < .15: break
            g += -14 - lufs
    dif = mide(A / f'{i}.wav')[0] - (mide(R / m['archivo'])[0] + m['gain'])
    print(f"final {lufs} LUFS, pico {pico} dBTP · música {dif:.0f} dB bajo la voz", '' if 18 <= dif <= 26 and pico <= -1 else '← FUERA DE RANGO (música 18–26 dB abajo, pico ≤ -1)')
    (C / f'{i}-CREDITOS.md').write_text('\n'.join([f'# Créditos de sonido · {i}', '', f"- Voz: {h.get('voz_nombre', 'sin especificar')}", f"- Música: {m['origen']}", '', '| Momento | Sonido | Autor y licencia | Enlace |', '|---|---|---|---|', *cred]) + '\n')

def escuchar(i, video=None):
    h = hoja(i)
    with tempfile.TemporaryDirectory() as t:
        c = pathlib.Path(t) / 'c.json'; c.write_text(json.dumps({'fps': 30, 'events': [{'f': x['cuadro'], 'kind': 'hit', 'id': x['que']} for x in h['efectos'] if x.get('sync', True)]}, ensure_ascii=False))
        corre('earshot', 'timeline', A / f'{i}-mezcla.wav', '--cues', c, '--detail', 'low', *(['--video', video] if video else []))

if __name__ == '__main__':
    o, r = (sys.argv + [''])[1], sys.argv[2:]
    if o in ('montar', 'mezclar', 'escuchar') and r: {'montar': montar, 'mezclar': mezclar, 'escuchar': escuchar}[o](*r)
    elif o == 'buscar': corre(sys.executable, SK / 'real-sfx/scripts/search.py', *(r or ['--roles']), cwd=SK / 'real-sfx')
    elif o == 'indexar': corre(sys.executable, SK / 'real-sfx/scripts/build_index.py', cwd=SK / 'real-sfx')
    elif o == 'crear' and r: corre('earshot', 'make', *r)
    else: sys.exit(__doc__)
