# Animación

## Base
- 1080x1920, 30 cuadros/s, 450 cuadros. Remotion + `@remotion/three`. Todo depende de `useCurrentFrame()`: nada de `Math.random()`, relojes ni animaciones de CSS.
- `public/audio/<id>.json` trae cada palabra con `inicioMs` y `finMs`: usarlo para que la imagen caiga en la palabra. Si trae `provisional: true`, no hay voz todavía y el video va sin sonido.
- `calculateMetadata` debe dejar en `props.voz` la ruta de la mezcla dentro de `public/` (por ejemplo `audio/<id>-mezcla.wav`); `borrador.mjs` la usa para poner el sonido.
- Guardar los cuadros clave en una constante y usar los mismos en la hoja de sonido.

## Estructura de 15 s
0–4 s gancho: una pregunta y un objeto que falla · 4–9,4 s la solución, encajando con las palabras · 9,4–15 s cierre: logo, servicio y contacto.

## Movimiento con peso
- **Causa**: cada movimiento lo provoca otro, y el efecto empieza en el mismo cuadro.
- **Anticipación** antes de arrancar y **continuación** al frenar. Metal: sin rebote elástico.
- **Tres capas**: acción principal, reacción (chispas, sombra, luz) y ambiente (motas).
- Entradas desacelerando, salidas acelerando y más cortas; nunca lineal. Un icono importante se dibuja o crece, no solo aparece.
- **Cortes**: el plano que sale y el que entra se mueven en la misma dirección.
- La cámara no debe marear: inclinación máxima de unos 4°, un solo gesto fuerte por escena.
- Un icono o texto a la vez; mínimo 1 s para una frase corta.

## Acabado de cámara
`recursos/lente.tsx` va dentro de `<ThreeCanvas>`: `<Lente foco={7} abre={0.0011} brillo={0.27} />`. Añade profundidad de campo y brillo solo en las luces de color. `foco` es la distancia de la cámara al objeto. Es más lento de procesar. Brillo 0,2–0,3; más se ve «neón».

## Tropiezos conocidos
- Sin GPU: exportar y sacar cuadros con `--gl=swangle`.
- Objetos que se salen en curvas, brillo quemado, iconos superpuestos o piezas tapadas: mirar cuadros cada 10 en esos tramos.
- Un 2D pegado al 3D debe proyectarse con la misma cámara, incluida la inclinación.
