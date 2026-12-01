"""
construir.py — genera workskin.css y chapter.html a partir de sprites.py (v3).

Uso:  python3 herramientas/construir.py
Después: python3 herramientas/validar_ao3.py workskin.css
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from sprites import (U, CATALOGO, CONJUNTOS, muneca, cara_feliz, contorno, bbox, box_shadow)

RAIZ = os.path.join(os.path.dirname(__file__), '..')

# ---------------- ajustes ----------------
# Reproductor de dolly.cd. AO3 no guarda audio: la música tiene que estar en
# SoundCloud, Spotify, YouTube, audio.com, Vimeo o archive.org (los únicos
# <iframe> que AO3 deja). Pegá acá el código de "Insertar"/"Embed" de ese sitio.
# AO3 deja en el iframe: src, width, height, frameborder, title, class, allowfullscreen.
REPRODUCTOR = ('<iframe class="cd-player" width="100%" height="166" frameborder="0" title="ciel waltz (slow)" '
               'src="https://w.soundcloud.com/player/?url=https%3A//soundcloud.com/nicolas-romanovz/ciel_waltz_slow'
               '&amp;color=%23ff6fa6&amp;auto_play=false&amp;hide_related=true&amp;show_comments=false'
               '&amp;show_user=true&amp;show_reposts=false&amp;show_teaser=false&amp;visual=false"></iframe>')
# Link para "↺ new doll". Recargar la página es la única forma de cerrar todos los
# <details> sin JavaScript. Relativo ("?…") recarga el mismo capítulo; si el lector
# usa "Entire Work", poné acá el link completo del capítulo publicado.
REINICIO_URL = '?dollz=new#dolly'

# ---------------- geometría (px) ----------------
SLOT, PASO, COLS = 40, 46, 3
INV_X, INV_Y = 8, 8
LIENZO_X, LIENZO_Y, LIENZO_W, LIENZO_H = 150, 8, 194, 324
DX = LIENZO_X + (LIENZO_W - 24 * U) // 2
DY = LIENZO_Y + 32
ICONO = 32
VUELO = '.45s'
CATEGORIAS = ['hat', 'dress', 'legs', 'shoes']           # las que cuentan para "completo"
NOMBRE_CAT = {'hat': 'hat', 'dress': 'dress', 'legs': 'legwear', 'shoes': 'shoes', 'friend': 'doll'}
# estrellitas de la explosión mágica: (dx, dy, giro, símbolo)
CHISPAS = [(-34, -26, 40, '✦'), (32, -30, -30, '✧'), (-38, 14, 70, '✧'), (36, 18, -60, '✦'), (0, -40, 20, '♡'), (2, 36, -20, '✦')]

def slot_xy(i):
    return INV_X + (i % COLS) * PASO, INV_Y + (i // COLS) * PASO

COMPLETO = ''.join(f':has(.c-{c}[open])' for c in CATEGORIAS)

css = []
w = css.append
w(f'''/* =====================================================================
   4. EL VESTIDOR — interactivo, sin JavaScript (v3)
   ---------------------------------------------------------------------
   Cada prenda es un <details> que solo tiene su <summary>, y el summary
   ES la prenda (position: absolute):
     · cerrado → en su casillero, chiquito
     · abierto → sobre la muñeca, a tamaño real
   left/top/width/height tienen transition: la prenda VUELA. Tocarla sobre
   la muñeca es tocar el mismo summary: se cierra y vuelve al casillero.
   Se puede combinar todo: si hay dos cosas en el mismo lugar, z-index
   decide cuál va arriba (tapado sobre vestido, medias sobre panties...).
   ===================================================================== */
#workskin .vestidor {{ position: relative; height: 340px; background-color: #fde7f1; border-top: 1px solid #e3b0c6; overflow: hidden; }}
#workskin .vestidor .etq {{ display: none; }}

#workskin .lienzo {{ position: absolute; top: {LIENZO_Y}px; left: {LIENZO_X}px; width: {LIENZO_W}px; height: {LIENZO_H}px; background-color: #ffffff;
  background-image: radial-gradient(circle, #ffd6e8 1px, rgba(255, 255, 255, 0) 2px); background-size: 14px 14px;
  box-shadow: 2px 2px 0 rgba(150, 60, 110, .25); }}
#workskin .lienzo .ayuda {{ position: absolute; top: 6px; left: 0; width: 100%; font-size: 10px; text-align: center; color: #b07a95; }}
#workskin .lienzo .brillo {{ position: absolute; color: #ffb3d1; font-size: 16px; text-shadow: 0 0 3px #ffffff, 0 0 6px #ff9cc4; }}
#workskin .lienzo .b1 {{ top: 30px; left: 8px; }} #workskin .lienzo .b2 {{ top: 150px; left: 174px; }}
#workskin .lienzo .b3 {{ top: 290px; left: 170px; font-size: 11px; }} #workskin .lienzo .b4 {{ top: 22px; left: 168px; font-size: 11px; }}

/* marcos del inventario (decorado detrás de las prendas) */
#workskin .marcos {{ position: absolute; top: {INV_Y}px; left: {INV_X}px; width: {PASO * COLS}px; display: flex; flex-wrap: wrap; }}
#workskin .marcos div {{ width: {SLOT}px; height: {SLOT}px; margin: 0 {PASO - SLOT}px {PASO - SLOT}px 0; border: 2px solid #cdbdf0; border-radius: 10px;
  background-color: #e6dcfa; box-shadow: inset 0 -3px 0 rgba(130, 100, 200, .18); box-sizing: border-box; }}

/* botón "↺ new doll" (es un link que recarga el capítulo) */
#workskin .reiniciar {{ position: absolute; left: {INV_X}px; top: {INV_Y + 5 * PASO + 8}px; width: {PASO * COLS - 6}px; padding: 5px 0;
  border: 2px solid #ffffff; border-radius: 14px; background-image: linear-gradient(#ffffff 0%, #ffe3ef 50%, #ffd0e3 51%, #ffc2da 100%);
  box-shadow: 0 0 0 2px #f1a9c8; color: #c2477a; font-size: 12px; font-weight: bold; text-align: center; text-decoration: none; border-bottom: 2px solid #ffffff; }}
#workskin .reiniciar:hover {{ background-image: linear-gradient(#ffffff, #ffb3d1); color: #a0305e; }}
#workskin .reiniciar-txt {{ position: absolute; left: {INV_X}px; top: {INV_Y + 5 * PASO + 40}px; width: {PASO * COLS - 6}px; font-size: 9px; text-align: center; color: #b07a95; }}

/* sprites: elemento de 4x4 px con el dibujo en box-shadow */
#workskin .px {{ position: absolute; display: block; width: 4px; height: 4px; transform-origin: 0 0; }}

/* ---- la prenda (summary) ---- */
#workskin .armario details {{ margin: 0; padding: 0; }}
#workskin .armario summary {{
  position: absolute; display: block; z-index: 2; margin: 0; padding: 0; list-style: none; cursor: pointer;
  transition: left {VUELO} ease, top {VUELO} ease, width {VUELO} ease, height {VUELO} ease, transform .15s ease;
}}
#workskin .armario summary::-webkit-details-marker {{ display: none; }}
#workskin .armario summary::marker {{ content: ""; }}
#workskin .armario summary .px {{ transition: left {VUELO} ease, top {VUELO} ease, transform {VUELO} ease; }}
#workskin .armario summary:hover {{ transform: translate(0, -2px) scale(1.06); }}
#workskin .armario details[open] > summary:hover {{ transform: translate(0, -2px); }}
#workskin .armario details[open] > summary .px {{ left: -4px; top: -4px; transform: scale(1); }}

/* ✓ en el casillero que quedó vacío */
#workskin .armario details[open]::before {{ content: "✓"; position: absolute; width: 16px; height: 16px; border: 2px solid #ffffff; border-radius: 50%;
  background-color: #ff6fa6; color: #ffffff; font-size: 10px; font-weight: bold; line-height: 16px; text-align: center; z-index: 3; }}

/* ---- explosión de estrellitas mágicas al ponerse una prenda ----
   Sin @keyframes: cerrado = escala 0 y sin transición (vuelve al instante).
   Abierto = sale volando hacia afuera y se desvanece, con retraso para que
   pase cuando la prenda ya llegó a la muñeca. Al final, visibility: hidden
   (con retraso) para que las estrellitas invisibles no tapen clicks. */
#workskin .chispa {{ position: absolute; left: 50%; top: 50%; z-index: 5; display: block; width: 20px; margin: -10px 0 0 -10px;
  color: #ffffff; font-size: 18px; line-height: 20px; text-align: center; text-shadow: 0 0 4px #ff6fa6, 0 0 8px #ffb3d1;
  transform: scale(0); opacity: 1; transition: none; }}
#workskin .armario details[open] > summary .chispa {{ opacity: 0; visibility: hidden; transition: transform .55s ease-out .4s, opacity .35s ease-in .7s, visibility 0s linear 1.1s; }}''')
for k, (dx, dy, giro, _) in enumerate(CHISPAS):
    w(f'#workskin .armario details[open] > summary .k{k} {{ transform: translate({dx}px, {dy}px) rotate({giro}deg) scale(1); }}')

# ---- la muñeca ----
g = muneca(); x0, y0, *_ = bbox(g)
w('\n/* ---- la muñeca y su cara feliz ---- */')
w(f'#workskin .cuerpo {{ left: {DX + (x0 - 1) * U}px; top: {DY + (y0 - 1) * U}px; z-index: 1; box-shadow: {box_shadow(g, x0, y0)}; }}')
f = cara_feliz(); fx0, fy0, *_ = bbox(f)
w(f'#workskin .cara {{ left: {DX + (fx0 - 1) * U}px; top: {DY + (fy0 - 1) * U}px; z-index: 2; box-shadow: {box_shadow(f, fx0, fy0)}; }}')
w(f'''#workskin .mimos {{ margin: 0; padding: 0; }}
#workskin .mimos > summary {{ position: absolute; left: {DX + 6 * U}px; top: {DY + 9 * U}px; width: {12 * U}px; height: {10 * U}px;
  z-index: 2; display: block; list-style: none; cursor: pointer; border-radius: 50%; }}
#workskin .mimos > summary::-webkit-details-marker {{ display: none; }}
#workskin .mimos > summary::marker {{ content: ""; }}
#workskin .globo {{ position: absolute; left: {LIENZO_X + 8}px; top: {DY + 96}px; z-index: 40; padding: 4px 8px; border: 2px solid #f1a9c8;
  border-radius: 12px; background-color: #ffffff; color: #d9607e; font-size: 11px; font-weight: bold; white-space: nowrap;
  box-shadow: 2px 2px 0 rgba(150, 60, 110, .2); transform: rotate(-3deg); }}
#workskin .corazones {{ position: absolute; left: {DX + 72}px; top: {DY - 8}px; z-index: 40; color: #ff6fa6; font-size: 14px; letter-spacing: 4px; }}''')

# ---- cada prenda ----
w('\n/* ---- cada prenda: dibujo, casillero (cerrada) y lugar en la muñeca (abierta) ---- */')
for i, (pid, cat, nombre, dib, capa) in enumerate(CATALOGO):
    x0, y0, x1, y1 = bbox(dib)
    ancho, alto = (x1 - x0 + 1) * U, (y1 - y0 + 1) * U
    sx, sy = slot_xy(i)
    s = min(ICONO / ancho, ICONO / alto, 1)
    il, it = round((SLOT - ancho * s) / 2 - U * s, 1), round((SLOT - alto * s) / 2 - U * s, 1)
    w(f'/* {nombre} */')
    w(f'#workskin .x-{pid} > summary {{ left: {sx}px; top: {sy}px; width: {SLOT}px; height: {SLOT}px; }}')
    w(f'#workskin .x-{pid} > summary .px {{ left: {il}px; top: {it}px; transform: scale({round(s, 3)}); box-shadow: {box_shadow(dib, x0, y0)}; }}')
    w(f'#workskin .x-{pid}[open] > summary {{ left: {DX + x0 * U}px; top: {DY + y0 * U}px; width: {ancho}px; height: {alto}px; z-index: {10 + capa}; }}')
    w(f'#workskin .x-{pid}::before {{ left: {sx + SLOT - 13}px; top: {sy - 5}px; }}')

# ---- final ----
w(f'''
/* ---- cartel final: sombrero + vestido + piernas + zapatos (cualquier combinación) ---- */
#workskin .completo {{ display: none; position: absolute; top: 286px; left: {LIENZO_X + 4}px; z-index: 60; padding: 5px 10px;
  border: 3px solid #ffffff; border-radius: 10px; background-image: linear-gradient(#ff9cc4, #ff6fa6);
  box-shadow: 0 3px 0 #e0558e, 0 6px 12px rgba(160, 40, 90, .3); color: #ffffff; font-family: "Courier New", monospace;
  font-size: 15px; font-weight: bold; text-align: center; text-shadow: 1px 1px 0 #e0558e; transform: rotate(-4deg); white-space: nowrap; }}
#workskin .completo .conjunto {{ display: none; font-size: 11px; letter-spacing: 1px; }}
#workskin .vestidor{COMPLETO} .completo {{ display: block; }}''')
for nombre, ids in CONJUNTOS.items():
    cond = ''.join(f':has(.x-{i}[open])' for i in ids)
    w(f'#workskin .vestidor{cond} .n-{nombre.replace(" ", "-")} {{ display: block; }}')

# retrato (carita de la muñeca, para la caja de diálogo)
r = {(x - 4, y - 2): c for (x, y), c in g.items() if 4 <= x <= 19 and 2 <= y <= 19}
rx0, ry0, rx1, ry1 = bbox(r); rw, rh = (rx1 - rx0 + 1) * U, (ry1 - ry0 + 1) * U; rs = min(58 / rw, 58 / rh)
c = {}
for y, fila in enumerate(['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...']):
    for x, ch in enumerate(fila):
        if ch == '#':
            c[(x, y)] = '#ff7fb0'
c[(1, 1)] = '#ffffff'; contorno(c); cx0, cy0, *_ = bbox(c)
w(f'''
/* ---- la barra de estado "habla" (el texto vive en content) ---- */
#workskin .ventana .estado .msg::after {{ content: "For Help, click Help Topics on the Help Menu."; }}
#workskin .ventana:has(.armario details[open]) .estado .msg::after {{ content: "Tap the doll to take clothes off."; }}
#workskin .ventana:has(.mimos[open]) .estado .msg::after {{ content: "Dolly is giggling. Tap her face again."; }}
#workskin .ventana{COMPLETO} .estado .msg::after {{ content: "Outfit saved to dolly.bmp"; }}
#workskin .ventana .estado .msg .etq {{ display: none; }}

/* ---- dolly.cd: el CD gira al apretarlo y aparece el reproductor ----
   Idea de "Interactive Record" (AO3 works/95549001): sin @keyframes, el giro es
   una transition MUY larga (100 vueltas en 5 minutos). Cerrado: transition 0s,
   así vuelve a su lugar al instante en vez de girar para atrás. */
#workskin .disquera {{ padding: 6px 8px 8px; border-top: 1px solid #e3b0c6; }}
#workskin .cd-fila {{ display: flex; align-items: center; }}
#workskin .cd {{ width: 64px; height: 64px; margin: 0 10px 0 0; padding: 0; flex-shrink: 0; }}
#workskin .cd > summary {{ position: relative; display: block; width: 64px; height: 64px; list-style: none; cursor: pointer;
  border-radius: 50%; border: 2px solid #ffffff; box-sizing: border-box;
  background-image: radial-gradient(circle, #ffffff 0 12%, #f1a9c8 13% 15%, #ffe3ef 16% 30%, rgba(255, 255, 255, 0) 31%),
    conic-gradient(from 20deg, #ffd1e6, #e6dcfa, #d4f1ff, #fff6d6, #ffd1e6, #f0c8ff, #ccf2e4, #ffd1e6);
  box-shadow: 0 0 0 2px #f1a9c8, 2px 3px 0 rgba(150, 60, 110, .25), inset 0 0 0 6px rgba(255, 255, 255, .35);
  transform: rotate(0deg); transition: transform 0s; }}
#workskin .cd > summary::-webkit-details-marker {{ display: none; }}
#workskin .cd > summary::marker {{ content: ""; }}
#workskin .cd > summary::after {{ content: "▶"; position: absolute; left: 0; top: 0; width: 60px; line-height: 60px; text-align: center;
  color: #ff6fa6; font-size: 11px; }}
#workskin .cd > summary:hover {{ box-shadow: 0 0 0 2px #ff6fa6, 0 0 10px #ffb3d1, inset 0 0 0 6px rgba(255, 255, 255, .35); }}
#workskin .disquera:has(.cd[open]) .cd > summary {{ transform: rotate(36000deg); transition: transform 300s linear; }}
#workskin .disquera:has(.cd[open]) .cd > summary::after {{ content: "♡"; }}
#workskin .cd-texto {{ font-size: 11px; color: #9a6a86; line-height: 1.4; }}
#workskin .cd-texto .cd-nombre {{ font-family: "Courier New", monospace; font-size: 14px; font-weight: bold; color: #ff6fa6; }}
#workskin .cd-texto .cd-estado::after {{ content: "press the disc to play ♪"; }}
#workskin .disquera:has(.cd[open]) .cd-texto .cd-estado::after {{ content: "now spinning… press again to stop ♡"; }}
#workskin .disquera .etq {{ display: none; }}
/* el reproductor está escondido (alto 0) y aparece cuando el CD está abierto */
#workskin .reproductor {{ height: 0; overflow: hidden; opacity: 0; transition: opacity .8s ease-in; }}
#workskin .disquera:has(.cd[open]) .reproductor {{ height: auto; margin-top: 8px; opacity: 1; }}
#workskin .reproductor iframe, #workskin .reproductor audio {{ display: block; width: 100%; border: 0; border-radius: 10px; }}
#workskin .ventana:has(.cd[open]) .estado .msg::after {{ content: "♪ dolly.cd is spinning"; }}

/* ---- retrato y corazoncito (generados) ---- */
#workskin .retrato {{ left: {round((64 - rw * rs) / 2 - U * rs, 1)}px; top: {round((64 - rh * rs) / 2 - U * rs + 2, 1)}px; transform: scale({round(rs, 3)}); box-shadow: {box_shadow(r, rx0, ry0)}; }}
#workskin .corazon {{ position: relative; display: inline-block; width: 4px; height: 4px; margin: 0 16px 14px 0; vertical-align: middle; transform: scale(.75); box-shadow: {box_shadow(c, cx0, cy0)}; }}
''')

base = open(os.path.join(RAIZ, 'fuente', 'base.css')).read()
comentado = base.replace('/* (sección 4, el vestidor, la escribe herramientas/construir.py) */', '\n'.join(css))
open(os.path.join(RAIZ, 'workskin-comentado.css'), 'w').write(comentado)
limpio = re.sub(r'\n\s*\n+', '\n', re.sub(r'/\*.*?\*/', '', comentado, flags=re.S)).strip() + '\n'
open(os.path.join(RAIZ, 'workskin.css'), 'w').write(limpio)

# ---------------- HTML ----------------
chispas = ''.join(f'<span class="chispa k{k}">{sim}</span>' for k, (*_, sim) in enumerate(CHISPAS))
prendas = '\n'.join(
    f'<details class="x-{pid} c-{cat}"><summary title="{nombre}"><span class="px"></span>{chispas}'
    f'<span class="etq">{nombre} ({NOMBRE_CAT[cat]})</span></summary></details>'
    for pid, cat, nombre, _, _ in CATALOGO)
conjuntos = ''.join(f'<div class="conjunto n-{n.replace(" ", "-")}">♡ {n} ♡</div>' for n in CONJUNTOS)
VESTIDOR = f'''<p><a name="dolly"></a></p>
<div class="ventana">
<div class="titulo"><div class="nombre">♡ dolly.bmp - Paint</div><div class="boton">_</div><div class="boton">□</div><div class="boton cerrar">✕</div></div>
<div class="menu">File Edit View Image Colours Help</div>
<div class="vestidor">
<div class="lienzo"><div class="ayuda">click the clothes to dress me up ♡</div><div class="brillo b1">✦</div><div class="brillo b2">✦</div><div class="brillo b3">✧</div><div class="brillo b4">✧</div></div>
<div class="marcos">{''.join('<div></div>' for _ in CATALOGO)}</div>
<div class="px cuerpo"></div>
<details class="mimos"><summary title="boop!"><span class="etq">Tap Dolly’s face</span></summary><div class="px cara"></div><div class="globo">hehe, that tickles! ♡</div><div class="corazones">♥ ♡</div></details>
<div class="armario">
{prendas}
</div>
<div class="reiniciar-caja"><a class="reiniciar" href="{REINICIO_URL}">↺ new doll</a><div class="reiniciar-txt">(reloads the page)</div></div>
<div class="completo">OUTFIT COMPLETE!{conjuntos}</div>
</div>
<div class="paleta"><div class="c1"></div><div class="c2"></div><div class="c3"></div><div class="c4"></div><div class="c5"></div><div class="c6"></div><div class="c7"></div><div class="c8"></div><div class="c9"></div><div class="c10"></div><div class="c11"></div><div class="c12"></div><div class="c13"></div><div class="c14"></div></div>
<div class="disquera">
<div class="cd-fila"><details class="cd"><summary title="play dolly.cd"><span class="etq">♪ open the music player</span></summary></details><div class="cd-texto"><div class="cd-nombre">dolly.cd</div><div class="cd-estado"><span class="etq">Music for dressing up.</span></div></div></div>
<div class="reproductor">{REPRODUCTOR}</div>
</div>
<div class="estado"><div class="msg"><span class="etq">Click a garment to put it on; click it on the doll to take it off.</span></div><div>{len(CATALOGO)} items</div></div>
</div>'''

plantilla = open(os.path.join(RAIZ, 'fuente', 'chapter-plantilla.html')).read()
open(os.path.join(RAIZ, 'chapter.html'), 'w').write(plantilla.replace('{{VESTIDOR}}', VESTIDOR))
print('ok · workskin.css', len(limpio), 'caracteres · chapter.html')
