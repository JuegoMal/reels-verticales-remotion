#!/usr/bin/env python3
"""Ojos: Gemini ve y oye el video completo, en movimiento, y devuelve hallazgos con el segundo exacto.

  python3 ojos.py VIDEO.mp4 [--guion ID] [--comparar OTRO.mp4] [--pregunta "…"] [--fps 5] [--modelo M] [--salida F.json]

Necesita GEMINI_API_KEY en el entorno. El video se envía a Google: usar solo material publicable.
Lo que responde es una opinión: cada hallazgo se confirma con cuadros antes de cambiar código.
"""
import argparse, base64, json, os, pathlib, subprocess, sys, tempfile, time, urllib.error, urllib.request

RAIZ = next((d for d in [pathlib.Path.cwd(), *pathlib.Path.cwd().parents] if (d / 'package.json').exists()), pathlib.Path.cwd())  # proyecto de Remotion
p = argparse.ArgumentParser(); p.add_argument('video'); p.add_argument('--comparar'); p.add_argument('--guion'); p.add_argument('--pregunta', default='')
p.add_argument('--fps', type=float, default=5); p.add_argument('--modelo', default='gemini-flash-latest'); p.add_argument('--salida'); p.add_argument('--contexto', default='una empresa'); p.add_argument('--estilo', default='mezcla de 3D, 2D, foto y gráficos, nada infantil', help='estilo elegido del catálogo')
a = p.parse_args()
clave = os.environ.get('GEMINI_API_KEY') or sys.exit('Falta GEMINI_API_KEY en el entorno.')

def parte(ruta):
    ruta = pathlib.Path(ruta)
    if not ruta.is_file(): sys.exit(f'No existe {ruta}')
    with tempfile.TemporaryDirectory() as d:
        if ruta.stat().st_size > 6e6:  # la petición completa no debe pasar de 20 MB
            chico = pathlib.Path(d) / 'v.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ruta), '-vf', 'scale=540:-2', '-c:v', 'libx264', '-crf', '25', '-maxrate', '2M', '-bufsize', '4M', '-c:a', 'aac', '-b:a', '128k', str(chico)], check=True)
            ruta = chico
        return {'inlineData': {'mimeType': 'video/mp4', 'data': base64.b64encode(ruta.read_bytes()).decode()}, 'videoMetadata': {'fps': a.fps}}

T, N = {'type': 'STRING'}, {'type': 'NUMBER'}
def lista(req, **k): return {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': k, 'required': req}}
esquema = {'type': 'OBJECT', 'properties': {
    'que_se_entiende': T, 'voz_oida': T, 'textos_en_pantalla': lista(['seg', 'texto'], seg=N, texto=T),
    'linea_de_tiempo': lista(['seg', 'imagen', 'sonido'], seg=N, imagen=T, sonido=T),
    'problemas': lista(['seg', 'gravedad', 'area', 'que_pasa', 'arreglo'], seg=N, gravedad={'type': 'STRING', 'enum': ['alta', 'media', 'baja']}, area={'type': 'STRING', 'enum': ['movimiento', 'camara', 'legibilidad', 'diseno', 'sincronia', 'voz', 'musica', 'efectos', 'mensaje']}, que_pasa=T, arreglo=T),
    'enganche': {'type': 'OBJECT', 'properties': {'nota_gancho': N, 'nota_diseno': N, 'nota_ritmo': N, 'nota_mensaje': N, 'seg_en_que_se_iria': N, 'por_que': T}, 'required': ['nota_gancho', 'nota_diseno', 'nota_ritmo', 'nota_mensaje', 'seg_en_que_se_iria', 'por_que']},
    'que_falta': {'type': 'ARRAY', 'items': T}, 'que_sobra': {'type': 'ARRAY', 'items': T}, 'recomendaciones': lista(['prioridad', 'cambio', 'efecto'], prioridad=N, cambio=T, efecto=T),
    'lo_mejor': T, 'comparacion': T}, 'required': ['que_se_entiende', 'voz_oida', 'textos_en_pantalla', 'linea_de_tiempo', 'problemas', 'enganche', 'que_falta', 'que_sobra', 'recomendaciones', 'lo_mejor']}
pide = f"""Eres director de animación y sonido. Mira y ESCUCHA el video completo: es un anuncio vertical corto para TikTok de {a.contexto}.
Puede ser un borrador de baja resolución a 10 cuadros por segundo: no critiques la nitidez ni la fluidez de los cuadros.
Estilo buscado: {a.estilo}, profesional y llamativo, poco texto; voz clara, música muy baja, pocos efectos y siempre bajo la voz.
Describe solo lo que ves y oyes; no supongas. En «que_se_entiende» di qué entendería alguien que lo ve por primera vez. Transcribe la voz tal cual.
En «problemas» pon solo fallos reales, con el segundo exacto: cámara brusca o que marea, objeto fuera de cuadro o tapado, saltos, textos que duran poco o se cruzan,
imagen que no coincide con la palabra, efectos molestos o fuera de tiempo, música que tapa la voz, palabras cortadas. Si no hay, deja la lista vacía.
En «enganche» ponte en el lugar de alguien que desliza en TikTok y no conoce la marca: notas de 1 a 10 sin inflarlas (5 = anuncio corriente, 8 = me detendría a verlo, 10 = lo compartiría),
el segundo en que se iría (-1 si lo vería completo) y por qué. Sé exigente y concreto en «que_falta» y «que_sobra». En «recomendaciones» da como mucho 5 cambios realizables, del más al menos importante.
Responde en español."""
partes = [parte(a.video)]
if a.guion:
    h = json.loads((RAIZ / f'guiones/hojas-de-sonido/{a.guion}.json').read_text())
    pide += '\nTexto que debe decir la voz: ' + ' '.join(x[0] for x in h['palabras'])
if a.comparar:
    partes.append(parte(a.comparar)); pide += '\nHay dos versiones. Analiza la PRIMERA y en «comparacion» di cuál es mejor en movimiento, claridad e imagen, y por qué.'
if a.pregunta: pide += '\nAdemás, responde dentro de «problemas» o «comparacion»: ' + a.pregunta
cuerpo = json.dumps({'contents': [{'role': 'user', 'parts': [*partes, {'text': pide}]}], 'generationConfig': {'temperature': 0.2, 'responseMimeType': 'application/json', 'responseSchema': esquema}}).encode()
url = f'https://generativelanguage.googleapis.com/v1beta/models/{a.modelo}:generateContent'
for intento in range(3):
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(url, cuerpo, {'Content-Type': 'application/json', 'x-goog-api-key': clave}), timeout=240)); break
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors='replace')[:600]
        if e.code not in (500, 503) or intento == 2: sys.exit(f'Gemini respondió {e.code}: {msg}')
        time.sleep(8 * (intento + 1))
try:
    d = json.loads(''.join(x.get('text', '') for x in r['candidates'][0]['content']['parts'] if not x.get('thought')))
except (KeyError, IndexError, ValueError):
    sys.exit('Respuesta sin contenido útil: ' + json.dumps(r)[:600])
if a.salida: pathlib.Path(a.salida).write_text(json.dumps(d, ensure_ascii=False, indent=1))
print('modelo:', r.get('modelVersion'), '· tokens:', r.get('usageMetadata', {}).get('totalTokenCount'))
print('SE ENTIENDE:', d['que_se_entiende'], '\nVOZ:', d['voz_oida'], '\nTEXTOS:', ' | '.join(f"{x['seg']:.1f}s {x['texto']}" for x in d['textos_en_pantalla']))
print('TIEMPO:'); [print(f"  {x['seg']:5.1f}s  {x['imagen']}  ♪ {x['sonido']}") for x in d['linea_de_tiempo']]
print('PROBLEMAS:' if d['problemas'] else 'PROBLEMAS: ninguno'); [print(f"  {x['seg']:5.1f}s [{x['gravedad']}/{x['area']}] {x['que_pasa']} → {x['arreglo']}") for x in d['problemas']]
g = d['enganche']; print(f"ENGANCHE: gancho {g['nota_gancho']} · diseño {g['nota_diseno']} · ritmo {g['nota_ritmo']} · mensaje {g['nota_mensaje']} · se iría en {g['seg_en_que_se_iria']} s: {g['por_que']}")
print('FALTA:', ' | '.join(d['que_falta']) or 'nada', '\nSOBRA:', ' | '.join(d['que_sobra']) or 'nada'); print('RECOMIENDA:'); [print(f"  {x['prioridad']}. {x['cambio']} → {x['efecto']}") for x in sorted(d['recomendaciones'], key=lambda x: x['prioridad'])]
print('LO MEJOR:', d['lo_mejor'])
if a.comparar and d.get('comparacion'): print('COMPARACIÓN:', d['comparacion'])
