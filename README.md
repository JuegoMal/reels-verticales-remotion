# reels-verticales

Skill para [Claude Code](https://claude.com/claude-code) que ayuda a crear videos verticales de 15 o 30 segundos con [Remotion](https://www.remotion.dev): guion, voz, animación 3D y 2D, sonido, revisión y exportación.

- **Ojos:** Gemini ve y oye el video completo, en movimiento, y devuelve los problemas con el segundo exacto.
- **Estilos:** catálogo de 10 para elegir: mezcla, solo 2D, solo 3D, caricatura, datos, tipografía y otros. Usa los colores de su marca o una paleta neutra.
- **Sonido:** un solo comando para buscar, mezclar, crear y comprobar. Exige sonidos CC0 y escribe los créditos.
- **Pausas:** espera su aprobación antes de gastar créditos de voz y antes de exportar.

## Instalar

```bash
git clone https://github.com/JuegoMal/reels-verticales-remotion
mkdir -p ~/.claude/skills
cp -r reels-verticales-remotion/skills/reels-verticales ~/.claude/skills/
```

## Requisitos

- Un proyecto de Remotion 4 con `@remotion/bundler` y `@remotion/renderer`; para el 3D, `@remotion/three` y `three`.
- Node 22, Python 3.12 o superior y `ffmpeg`.
- `GEMINI_API_KEY` en el entorno, para los ojos. El video se envía a Google.
- Para el sonido, estas skills de terceros, cada una con su licencia (no se incluyen aquí):
  - [add-sound](https://github.com/Mxx0b10/claude-add-sound-skill): mezcla. Va en `~/.claude/skills/add-sound`.
  - real-sfx, de Clipwing: búsqueda en la biblioteca. Va en `~/.claude/skills/real-sfx`.
  - [earshot](https://github.com/Leonxlnx/earshot): crear y escuchar.

## Uso

En Claude Code: «Hazme un reel de 15 segundos para mi servicio de…, en caricatura». Si no indica un estilo, usa la mezcla; con «muéstrame 3 estilos» enseña un cuadro de cada uno.

También se pueden usar los comandos sueltos, desde la raíz del proyecto de Remotion:

```bash
K=~/.claude/skills/reels-verticales/scripts
node $K/borrador.mjs MiComposicion
python3 $K/ojos.py out/borradores/MiComposicion.mp4 --contexto "una panadería"
python3 $K/sonido.py            # muestra la ayuda
```

## Límites

- `sonido.py` trabaja a 30 cuadros por segundo; la duración se pone en la hoja (15 s si no se indica).
- Lo que dicen los ojos es la opinión de un modelo: confírmelo antes de cambiar el video.

## Licencia

[MIT](LICENSE). Las herramientas de terceros mencionadas arriba tienen sus propias licencias.
