# FICHA — dollz dress-up (formato de prueba, v3)

Juego de vestir interactivo para AO3, sin JavaScript. Es un formato de prueba para después usarlo en un fanfic de verdad. El texto que ve el lector está en **inglés británico**; los comentarios del CSS están en español (son para mí y AO3 los borra al guardar).

## Qué se pega en AO3
1. **Work Skin** (Dashboard → Skins → My Work Skins → Create Work Skin): todo `workskin.css`.
2. **Música para dolly.cd:** AO3 no guarda audio, así que la música siempre tiene que estar subida en otro sitio. Lo más fácil es usar el código de **Insertar/Embed** de un sitio que AO3 permita en `<iframe>`. Según su código, esos sitios son YouTube, Spotify, SoundCloud, Vimeo, archive.org, audio.com, Bilibili, podfic.com, 4shared y vidders.net.
   - **Canción actual:** *ciel waltz (slow)* en SoundCloud — https://soundcloud.com/nicolas-romanovz/ciel_waltz_slow (ya está puesta en `chapter.html`).
   - **Para cambiarla:** el código de Insertar de SoundCloud, Spotify o YouTube.
   - **Dónde va:** en `chapter.html` hay que reemplazar el `<iframe class="cd-player" …>` (dentro de `<div class="reproductor">`) por el código copiado. En el iframe AO3 deja `src`, `width`, `height`, `frameborder`, `title`, `class` y `allowfullscreen`. O cambiar `REPRODUCTOR` en `construir.py` y regenerar.
   - **Alternativa:** `<audio controls loop src="https://…mp3">` con el mp3 en Dropbox (`dl.dropboxusercontent.com/…?rlkey=…`, sin `&dl=0`) o en GitHub (link Raw). AO3 le agrega `crossorigin="anonymous"`, así que el sitio tiene que permitir CORS. Google Drive no sirve.
3. **New Work** (pestaña HTML del texto del capítulo): todo `chapter.html`. En Associations → Select Work Skin hay que elegir el skin.

## Qué hace el lector
- **Ponerse ropa:** click en una prenda del inventario. La prenda vuela hasta la muñeca, se agranda y suelta una explosión de estrellitas ✦✧♡.
- **Combinar libremente:** no hay bloqueos. Si hay dos cosas en el mismo lugar, una capa decide cuál va arriba (el tapado sobre el vestido, las medias sobre las panties, la capota sobre la vincha).
- **Sacarse algo:** click en la prenda sobre la muñeca, y vuelve volando a su casillero.
- **Las 3 muñecas de porcelana** (marfil, verde y bordó, como en las fotos) van en lugares distintos: se pueden llevar las tres juntas.
- **Tocarle la cara:** la muñeca cierra los ojos (^ ^), se sonroja y dice "hehe, that tickles! ♡".
- **Look completo** (cualquier sombrero + vestido + piernas + zapatos): aparece **OUTFIT COMPLETE!**. Si es uno de los 3 looks de las fotos, también su nombre: *sugar snow*, *woodland walk* o *little red*.
- **↺ new doll:** recarga el capítulo y vuelve a la muñeca (`#dolly`), ya desvestida. Es la única forma de cerrar todos los `<details>` sin JavaScript.
- **dolly.cd:** el lector toca el CD tornasolado, que empieza a girar (100 vueltas en 5 minutos) y abre el reproductor. Tocarlo de nuevo lo frena y lo esconde. La barra de estado dice "♪ dolly.cd is spinning".

## Límites de AO3 (comprobados en su código)
- **Sonido al elegir cada prenda: imposible.** AO3 le agrega `controls` a todo `<audio>` y borra `autoplay`. Sin JavaScript, un click no puede disparar un sonido. Por eso la música va en dolly.cd (se aprieta play una vez) y la "magia" de cada prenda es visual (estrellitas).
- **Reinicio:** el link es relativo (`?dollz=new#dolly`). Funciona viendo el capítulo suelto. Si el lector usa "Entire Work", hay que cambiar `REINICIO_URL` en `construir.py` por el link completo del capítulo publicado.
- **Prohibido en work skins:** variables (`--x`, `var()`), `position: fixed`, `animation`/`@keyframes`, `clip-path`, `mix-blend-mode`, `calc()`, `gap`, `image-rendering`, `@font-face`. `@media` no sirve.
- **HTML:** sin `id`, sin `style`, sin `<input>`/`<button>`/`<svg>`. Sí: `class`, `title`, `<details open>`, `<a href name>` y `<audio controls loop preload src>`.
- **Párrafos:** AO3 mete `<p>` alrededor de los `<span>` y el texto sueltos dentro de un `<div>` (dentro de `<summary>` no). El diseño usa `div` y anula esos `<p>`.

## Cómo funciona
- **La prenda es el `<summary>`:** `position: absolute`. Cerrada está en su casillero y abierta está sobre la muñeca. `left/top/width/height` tienen `transition`, por eso vuela.
- **Capas:** cada prenda tiene su `z-index` cuando está abierta (ver `CATALOGO` en `sprites.py`, el último número).
- **✓ en el casillero vacío:** `details[open]::before`.
- **Estrellitas sin @keyframes:** cerradas tienen `scale(0)` y `transition: none`. Abiertas salen hacia afuera y se desvanecen con retraso, y al final les pongo `visibility: hidden`. Si no, aunque sean invisibles taparían clicks. Este error apareció en las pruebas: tocar la cara le sacaba la vincha.
- **Cartel, nombre del look y mensajes de la barra de estado:** cadenas de `:has()` y `content`.
- **dolly.cd:** idea de *Interactive Record* (AO3 works/95549001). El giro es `transform: rotate(36000deg)` con `transition: transform 300s linear`, sin `@keyframes`. Cerrado tiene `transition: 0s` para que vuelva al instante en vez de girar para atrás. El reproductor tiene `height: 0; opacity: 0` y aparece con `.disquera:has(.cd[open])`.
- **Pixel art:** `box-shadow` (un "píxel" por sombra), todo sobre la grilla de la muñeca (24×57). El contorno se calcula solo.
- **Sin el estilo del autor:** cada prenda trae `<span class="etq">` con su nombre, así que queda una lista legible.

## Archivos fuente
- `herramientas/sprites.py`: dibujos (muñeca con rulos castaños, sin flequillo y en ropa interior con volados; prendas; 3 muñecas de porcelana), el catálogo y los looks con nombre.
- `herramientas/construir.py`: geometría, `REPRODUCTOR` (la canción de SoundCloud), `REINICIO_URL`; genera `workskin.css` + `chapter.html`.
- `fuente/base.css`: ventana, diálogo, item get, guardado, stats, elección, títulos.
- `fuente/chapter-plantilla.html`: texto del capítulo. `{{VESTIDOR}}` es el lugar donde va el juego.
- `herramientas/validar_ao3.py`: revisa el CSS con las reglas de AO3, portadas a Python.

Regenerar: `python3 herramientas/construir.py && python3 herramientas/validar_ao3.py workskin.css`

## Probado (Chrome, clicks reales)
- Combinar dos vestidos a la vez, sin bloqueos.
- Los 3 looks con nombre, las 3 muñecas juntas y la reacción de la cara.
- Reinicio: después de "new doll" quedan 0 prendas puestas y la página vuelve a la ventana.
- dolly.cd: gira, sigue girando, para al tocarlo de nuevo y el reproductor aparece y se esconde (en la vista previa con la cajita de música local).
- Ancho de celular (390 px) sin desborde, también con la simulación de cómo AO3 reescribe los párrafos.
- El validador pasa las 700 declaraciones sin problemas.
- **Todavía no se probó en AO3 real.** Hay que hacer un borrador y mirar el Preview.

## Ideas para el fic de verdad
- Prendas y looks del fandom: cambiar `CATALOGO` y `CONJUNTOS` en `sprites.py`.
- Un vestidor por capítulo. Las clases `x-…` no se repiten dentro de un mismo capítulo.
- Texto que cambia según el look: `#workskin:has(.x-headband[open]) .solo-rojo { display: block }`, con el texto también accesible sin skin.
- Versión con sonido en cada click: solo con JavaScript, en una página aparte (Neocities) y con un link desde AO3.
