---
name: reels-verticales
description: Crea, sonoriza, revisa y exporta videos verticales de 15 s para TikTok, Reels y Shorts en Remotion - guion, voz, animación 3D y 2D, música y efectos CC0, y revisión en movimiento con Gemini, que ve y oye el video completo. Úsala cuando se pida un video vertical, reel, TikTok o serie de una marca, o mejorar, sonorizar, revisar o exportar uno existente.
---

# Reels verticales con Remotion

Trabajar desde la raíz del proyecto de Remotion. `K` = carpeta `scripts` de esta skill. Responder en el idioma de la persona.

## Paradas obligatorias
1. **Guion → esperar aprobación** antes de gastar créditos de voz o animar.
2. **Vista previa → esperar el visto bueno** antes de exportar. El borrador para los ojos no es una exportación.

## Flujo
1. **Marca.** Si no se conocen, preguntar una vez: servicio, contacto, colores, tono, voz y lo que no se debe nombrar.
2. **Guion.** No prometer nada que la fuente no diga. Un mensaje por video, unos 190–205 caracteres de voz. Guardarlo en `guiones/`.
3. **Voz.** Una sola toma con tiempos por palabra (por ejemplo, ElevenLabs). No repetirla para arreglar tiempos: se mueven frases con `tramos`.
4. **Hoja de sonido.** `guiones/hojas-de-sonido/<id>.json` → `python3 $K/sonido.py montar <id>`. Leer `referencias/sonido.md`.
5. **Animación.** Leer `referencias/animacion.md` antes de escribir código. Una metáfora visual distinta por video.
6. **Mezcla.** `sonido.py mezclar <id>` y `sonido.py escuchar <id>`.
7. **Revisión** (abajo) y vista previa en Remotion Studio. Pedir el visto bueno.
8. **Exportar** uno a la vez: `npx remotion render <Composición> salida.mp4` (sin GPU: `--gl=swangle`). Comprobar 450 cuadros, 1080x1920, 15 s, -14 LUFS y pico ≤ -1 dBTP.

## Revisión: cuadros + ojos
- **Cuadros exactos**: `node $K/hoja-cuadros.mjs <Composición> hoja.png 0.3 20 75 …` y abrir la imagen. Incluir las palabras clave y los dos lados de cada corte.
- **Borrador en movimiento**, en segundo plano: `node $K/borrador.mjs <Composición>` → `out/borradores/<Composición>.mp4`.
- **Ojos (Gemini)**: `python3 $K/ojos.py out/borradores/<Composición>.mp4 --guion <id> --contexto "una panadería"`. `--comparar otro.mp4` elige entre dos versiones; `--pregunta "…"` consulta algo concreto.

Los ojos son la opinión de otro modelo y se equivocan: confirmar cada problema con cuadros de ese segundo antes de cambiar código, arreglar lo confirmado y volver a mirar una vez. Nunca aceptar un arreglo que contradiga la marca o el guion aprobado.
El video se envía a Google con `GEMINI_API_KEY`: solo material publicable. No imprimir la clave.

## Al informar
Decir qué se comprobó y cómo: medido, visto en cuadros u opinión de los ojos. Claude no oye: pedir a la persona que escuche antes de aprobar.
