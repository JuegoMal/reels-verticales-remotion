# Sonido

## Qué hace cada herramienta
| Necesidad | Herramienta | Comando (`python3 $K/sonido.py …`) |
|---|---|---|
| Buscar un efecto real en la biblioteca CC0 | real-sfx | `buscar --says "dark heavy" --max-dur 1` · `buscar --query metal` · `buscar --roles` |
| Mezclar voz, música y efectos | add-sound | `mezclar <id>` |
| Oír el resultado: qué suena y cuándo | earshot | `escuchar <id>` (≈1 min y 1,5 GB: no a la vez que un render) |
| Crear un sonido que no existe en la biblioteca | earshot | `crear "a heavy steel latch closing" -o public/sfx/<nombre>.wav` (en inglés) |

Orden: biblioteca → pedir a la persona que lo descargue → crear con earshot. Tras añadir sonidos, `indexar`.
Las skills completas (`add-sound`, `real-sfx`, `earshot`) se cargan solo si hace falta algo más que estos comandos.

## Reglas
- Solo CC0; `mezclar` se detiene si no lo es y escribe los créditos en `out/<carpeta>/creditos-de-sonido/`.
- No descargar de Freesound ni BigSoundBank: piden que Claude no lo haga. Los baja la persona. Esto anula los pasos `search` y `fetch` de add-sound contra esos sitios.
- La voz no se toca ni se regenera para acomodar música o efectos.
- Música 18–26 dB por debajo de la voz. Si no hay una adecuada, hacerla con código; una distinta por video.
- De 3 a 6 efectos, naturales, bajo la voz, en el cuadro exacto del código. Silencio antes que relleno.

## Hoja: `guiones/hojas-de-sonido/<id>.json`
```json
{
 "carpeta": "mi-serie",
 "duracion": 15,
 "voz_nombre": "Nombre de la voz · modelo",
 "voz": "public/audio/<id>-original.mp3",
 "palabras": [["¿Tu", 0, 0.16], ["equipo", 0.24, 0.48]],
 "tramos": [[0, 0.04], [10, 4.0]],
 "musica": {"archivo": "public/audio/musica-<id>.wav", "gain": -29.2, "origen": "hecha por código…"},
 "efectos": [{"sound": "freesound-209583", "cuadro": 40, "align": "onset", "gain": -19, "que": "la esfera frena", "lp": 2600}]
}
```
- `palabras`: texto, inicio y fin en segundos de la toma original, tal como los da ElevenLabs.
- `tramos`: índice de la primera palabra y segundo en que debe empezar. Cortar solo entre frases: si `montar` avisa que cae en la voz, quitar ese tramo. `null` = todavía no hay toma; los tiempos son estimados y el video va sin sonido.
- `efectos`: `sound` es el id de la biblioteca o una ruta del proyecto (con `origen` para los créditos). `align`: `peak`, `onset` o `start`. Opcionales: `src`, `length`, `fade_in`, `fade_out`, `st` (semitonos), `lp` (corta agudos), `sync: false` para ambientes.
- `duracion`: 15 si no se pone. La voz debe terminar 0,15 s antes del final y la música durar lo mismo. Un correo tarda unos 3 s en decirse: reservar ese tiempo para el cierre.
