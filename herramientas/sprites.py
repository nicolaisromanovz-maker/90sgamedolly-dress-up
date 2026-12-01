"""
sprites.py — todo el pixel art del vestidor, dibujado con código (v3).

Todo se dibuja sobre la MISMA grilla que la muñeca (24 x 57 "píxeles"),
así cada prenda ya cae en su lugar. El contorno se agrega solo.
Las x pueden ser negativas o mayores que 23 (las muñequitas van al costado).
"""
U = 4                 # 1 píxel del dibujo = 4 px en pantalla
OUT = '#5e3448'       # color de contorno
PIEL, PIEL2 = '#ffe0cf', '#f5c6b0'
PELO, PELO_LUZ, PELO_SOMBRA = '#8e5432', '#b0703f', '#6a3b22'


# ---------------- herramientas de dibujo ----------------
def rect(g, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g[(x, y)] = c

def elipse(g, cx, cy, rx, ry, c):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                g[(x, y)] = c

def dentro(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1

def pix(g, pts, c):
    for p in pts:
        g[p] = c

def contorno(g, color=OUT):
    borde = {}
    for (x, y) in g:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in g:
                borde[(x + dx, y + dy)] = color
    g.update(borde)
    return g


# ======================= LA MUÑECA (la chica) =======================
def muneca():
    m = {}
    # --- pelo largo con rulos, por detrás ---
    elipse(m, 11.5, 10.5, 7.7, 7.7, PELO)
    for y in range(11, 37):                       # largo hasta la cadera, borde ondulado
        onda = 1 if (y // 3) % 2 else 0
        izq, der = 4 - onda, 19 + onda
        if y > 31:                                # las puntas se van cerrando en rulos
            izq, der = izq + (y - 31) // 2, der - (y - 31) // 2
        rect(m, izq, y, der, y, PELO)
    for (x, y) in list(m):                        # textura de rulos: diagonales claras y oscuras
        if m[(x, y)] == PELO:
            if (x + y) % 4 == 0:
                m[(x, y)] = PELO_LUZ
            elif (x - y) % 5 == 0:
                m[(x, y)] = PELO_SOMBRA
    for y, x in ((37, 5), (37, 18), (38, 6), (38, 17)):     # puntas en rulito
        m[(x, y)] = PELO
    # --- cara (sin flequillo: frente despejada) ---
    elipse(m, 11.5, 12.6, 5.3, 5.7, PIEL)
    pix(m, [(11, 4), (12, 4), (11, 5), (12, 5), (11, 6)], PELO_SOMBRA)   # raya al medio
    pix(m, [(6, 8), (7, 7), (6, 9), (17, 8), (16, 7), (17, 9)], PELO)   # mechones enmarcando la cara
    pix(m, [(8, 10), (9, 10), (14, 10), (15, 10)], PELO_SOMBRA)          # cejitas
    pix(m, [(8, 12), (9, 12), (8, 13), (9, 13), (14, 12), (15, 12), (14, 13), (15, 13)], '#4a2a22')  # ojos
    pix(m, [(8, 12), (14, 12)], '#ffffff')                               # brillito
    pix(m, [(7, 14), (16, 14)], '#ff9db8')                               # cachetes
    pix(m, [(11, 15), (12, 15)], '#c8324a')                              # labios rojos
    # --- cuello, brazos, piernas ---
    rect(m, 10, 18, 13, 19, PIEL)
    rect(m, 5, 20, 6, 33, PIEL); rect(m, 17, 20, 18, 33, PIEL)
    pix(m, [(5, 33), (18, 33)], PIEL2)
    rect(m, 8, 37, 10, 51, PIEL); rect(m, 13, 37, 15, 51, PIEL)
    rect(m, 7, 52, 10, 53, PIEL); rect(m, 13, 52, 16, 53, PIEL)
    # --- ropa interior con volados: camisola + bombachudos ---
    BLANCO, ENCAJE, ROSA = '#fffafc', '#ffe0ec', '#ff9cc0'
    rect(m, 8, 20, 15, 30, BLANCO)
    pix(m, [(8, 20), (15, 20)], ENCAJE)                                  # tiritas
    pix(m, [(11, 21), (12, 21), (10, 21), (13, 21)], ROSA)               # moñito
    for x in range(7, 17):                                               # puntilla de la camisola
        m[(x, 31)] = ENCAJE if x % 2 else BLANCO
    rect(m, 7, 32, 16, 34, BLANCO)                                       # bombachudo
    rect(m, 7, 35, 10, 35, BLANCO); rect(m, 13, 35, 16, 35, BLANCO)
    for x in list(range(6, 11)) + list(range(13, 18)):                   # volado de las piernas
        m[(x, 36)] = ENCAJE if x % 2 else BLANCO
    pix(m, [(8, 35), (15, 35)], ROSA)                                    # cintitas
    return contorno(m)


def cara_feliz():
    """Encima de la cara: ojos ^ ^, más rubor, boca abierta. Sin contorno."""
    f = {}
    pix(f, [(8, 12), (9, 12), (8, 13), (9, 13), (14, 12), (15, 12), (14, 13), (15, 13)], PIEL)
    pix(f, [(7, 13), (8, 12), (9, 12), (10, 13), (13, 13), (14, 12), (15, 12), (16, 13)], '#4a2a22')
    pix(f, [(7, 14), (8, 14), (15, 14), (16, 14)], '#ff8fb0')
    pix(f, [(11, 15), (12, 15)], '#c8324a'); pix(f, [(11, 16), (12, 16)], '#ff9db8')
    return f


# ======================= SOMBREROS =======================
def capota(base, sombra, volado, volado2, cinta, mono=False):
    """Capota con volado alrededor de la cara (la blanca y la verde de las fotos)."""
    c = {}
    elipse(c, 11.5, 9.6, 8.9, 7.6, base)
    for (x, y) in list(c):
        if dentro(x, y, 11.5, 12.7, 6.2, 6.7):          # hueco para la cara
            del c[(x, y)]
        elif dentro(x, y, 11.5, 12.7, 7.3, 7.7):        # volado festoneado
            c[(x, y)] = volado if (x + y) % 2 else volado2
        elif y <= 4:
            c[(x, y)] = sombra
    if mono:                                            # moño grande bajo el mentón
        pix(c, [(6, 17), (7, 18), (17, 17), (16, 18)], cinta)
        pix(c, [(9, 19), (10, 19), (13, 19), (14, 19), (9, 20), (10, 20), (11, 20), (12, 20), (13, 20), (14, 20),
                (11, 21), (12, 21), (10, 22), (13, 22), (10, 23), (13, 23)], cinta)
    else:                                               # tiritas finas
        pix(c, [(6, 17), (6, 18), (7, 19), (7, 20), (17, 17), (17, 18), (16, 19), (16, 20)], cinta)
    return contorno(c)

def vincha(base, punto):
    v = {}
    for x in range(4, 20):
        for y in range(2, 10):
            if dentro(x, y, 11.5, 10.5, 7.2, 7.2) and not dentro(x, y, 11.5, 10.5, 6.2, 6.2):
                v[(x, y)] = punto if (x % 2 == 0 and y < 5) else base
    return contorno(v)


# ======================= VESTIDOS =======================
def vestido_blanco():
    """Vestido largo blanco con mangas abullonadas, solapas y bandas de encaje."""
    B, S, E, D = '#ffffff', '#efe7ec', '#f4ece2', '#e6d6c4'
    v = {}
    elipse(v, 5.5, 21.6, 2.8, 2.6, B); elipse(v, 17.5, 21.6, 2.8, 2.6, B)
    rect(v, 7, 20, 16, 27, B)
    pix(v, [(8, 20), (9, 21), (10, 22), (15, 20), (14, 21), (13, 22)], E)   # solapas
    pix(v, [(11, 24)], '#e8c98a')                                             # botón
    for y in range(28, 47):
        w = 5 + (y - 28) // 3
        rect(v, 12 - w, y, 11 + w, y, B)
        if y in (33, 39, 45):                                                 # bandas de encaje
            for x in range(12 - w, 12 + w):
                v[(x, y)] = D if x % 2 else E
        elif y < 31 and (12 - w + y) % 3 == 0:
            pass
    for y in range(29, 33):                                                   # alforzas
        for x in range(8, 16, 2):
            v[(x, y)] = S
    return contorno(v)

def tapado_cuadrille():
    """Tapado marrón a cuadritos con bolsillos verde oscuro, cinturón y moño verde."""
    BASE, CLARO, OSC = '#5d4a33', '#a89466', '#2f3d27'
    VERDE, MONO = '#244031', '#5c8a3e'
    t = {}
    rect(t, 4, 20, 6, 34, BASE); rect(t, 17, 20, 19, 34, BASE)               # mangas
    for y in range(20, 44):
        w = 4 + max(0, y - 29) // 3
        rect(t, 12 - w, y, 11 + w, y, BASE)
    for (x, y), c in list(t.items()):                                         # cuadrillé
        if x % 3 == 0:
            t[(x, y)] = OSC
        elif y % 3 == 0:
            t[(x, y)] = CLARO
    rect(t, 6, 34, 9, 38, VERDE); rect(t, 14, 34, 17, 38, VERDE)             # bolsillos
    rect(t, 7, 29, 16, 29, '#2a2620')                                         # cinturón
    pix(t, [(13, 30), (13, 31), (14, 32)], '#2a2620')
    pix(t, [(9, 20), (10, 20), (13, 20), (14, 20), (10, 21), (11, 21), (12, 21), (13, 21),
            (11, 22), (12, 22), (10, 23), (13, 23)], MONO)                    # moño verde
    pix(t, [(11, 25), (11, 27), (11, 32)], '#161616')                         # botones
    pix(t, [(8, 40), (9, 40), (15, 41), (16, 41)], '#151515')                 # moñitos negros
    return contorno(t)

def jumper_escoces():
    """Jumper rojo escocés sin mangas sobre una remera de tul color malva."""
    TUL, TUL2 = '#bea6aa', '#a18a8f'
    ROJO, OSC, CREMA = '#b8283d', '#7a1626', '#ecc6ba'
    v = {}
    rect(v, 4, 20, 6, 34, TUL); rect(v, 17, 20, 19, 34, TUL)
    pix(v, [(4, 34), (19, 34), (6, 26), (17, 26)], TUL2)
    rect(v, 8, 20, 15, 21, TUL)                                               # cuello redondo
    for y in range(22, 42):
        w = 4 + max(0, y - 27) // 3
        rect(v, 12 - w, y, 11 + w, y, ROJO)
    for (x, y), c in list(v.items()):
        if c != ROJO:
            continue
        if x % 8 == 5 or y % 8 == 5:
            v[(x, y)] = CREMA
        elif x % 4 == 1 or y % 4 == 1:
            v[(x, y)] = OSC
    pix(v, [(11, 24), (12, 27)], '#5a1020')
    return contorno(v)


# ======================= PIERNAS =======================
def panties(base, sombra):
    p = {}
    rect(p, 8, 37, 10, 51, base); rect(p, 13, 37, 15, 51, base)
    rect(p, 7, 52, 10, 53, base); rect(p, 13, 52, 16, 53, base)
    pix(p, [(10, 40), (13, 40), (10, 47), (13, 47)], sombra)
    return contorno(p)

def medias_volado():
    m = {}
    rect(m, 8, 47, 10, 51, '#ffffff'); rect(m, 13, 47, 15, 51, '#ffffff')
    rect(m, 7, 52, 10, 53, '#ffffff'); rect(m, 13, 52, 16, 53, '#ffffff')
    for x in list(range(7, 12)) + list(range(12, 17)):                       # puntilla
        m[(x, 46)] = '#ffe3ec' if x % 2 else '#ffffff'
    pix(m, [(9, 49), (14, 49)], '#eee6ea')
    return contorno(m)


# ======================= ZAPATOS =======================
def guillermina(capellada, brillo, suela, suela2, hebilla):
    """Mary Jane con tira en T y suela gruesa (las caramelo y las negras de las fotos)."""
    z = {}
    rect(z, 6, 52, 10, 54, capellada); rect(z, 13, 52, 17, 54, capellada)
    rect(z, 6, 55, 10, 56, suela); rect(z, 13, 55, 17, 56, suela)
    pix(z, [(6, 56), (8, 56), (10, 56), (13, 56), (15, 56), (17, 56)], suela2)
    rect(z, 7, 51, 10, 51, capellada); rect(z, 13, 51, 16, 51, capellada)      # tira
    pix(z, [(9, 52), (14, 52)], suela2)                                          # la T
    pix(z, [(10, 51), (16, 51)], hebilla)
    pix(z, [(7, 53), (14, 53)], brillo)
    return contorno(z)

def borcegos():
    """Borcegos bordó charolados con cordones y suela gruesa."""
    BASE, BRILLO, SUELA = '#6c1428', '#a83a54', '#2a1a1c'
    b = {}
    rect(b, 7, 45, 10, 54, BASE); rect(b, 13, 45, 16, 54, BASE)
    rect(b, 6, 52, 10, 54, BASE); rect(b, 13, 52, 17, 54, BASE)
    rect(b, 6, 55, 10, 56, SUELA); rect(b, 13, 55, 17, 56, SUELA)
    for x in (6, 8, 10, 13, 15, 17):
        b[(x, 55)] = '#c9a24a'                                                  # costura amarilla
    for y in (46, 48, 50, 52):
        pix(b, [(9, y), (14, y)], '#2a0a12')                                    # cordones
    pix(b, [(8, 47), (15, 49), (7, 53), (16, 53)], BRILLO)
    return contorno(b)


# ======================= MUÑECAS DE PORCELANA =======================
def porcelana(ox, oy, pelo, pelo_luz, cuerpo, falda, puntilla, capota=None, cinta=None, falda_fn=None):
    """Muñequita de 10 x 19 con cara, rulos, vestido con mangas y zapatitos."""
    d = {}
    P = '#fbeae0'
    if capota:
        elipse(d, ox + 4.5, oy + 4, 5.2, 4.2, capota[0])
        for (x, y) in list(d):
            if dentro(x, y, ox + 4.5, oy + 5.6, 3.3, 3.6):
                del d[(x, y)]
            elif dentro(x, y, ox + 4.5, oy + 5.6, 4.2, 4.4):
                d[(x, y)] = capota[1]
    for y in range(oy + 4, oy + 12):                                   # rulos a los costados
        for x in (ox, ox + 1, ox + 8, ox + 9):
            d[(x, y)] = pelo_luz if (x + y) % 2 else pelo
    if not capota:                                                     # pelo arriba si no hay capota
        elipse(d, ox + 4.5, oy + 4.2, 4.6, 3.8, pelo)
        for (x, y) in list(d):
            if d[(x, y)] == pelo and (x + y) % 3 == 0:
                d[(x, y)] = pelo_luz
    elipse(d, ox + 4.5, oy + 6, 2.8, 3.1, P)                           # cara
    pix(d, [(ox + 3, oy + 6), (ox + 6, oy + 6)], '#3a2420')            # ojos
    pix(d, [(ox + 2, oy + 7), (ox + 7, oy + 7)], '#ffb0c4')            # cachetes
    pix(d, [(ox + 4, oy + 8), (ox + 5, oy + 8)], '#c8324a')            # boquita
    if cinta:
        pix(d, [(ox + 3, oy + 10), (ox + 4, oy + 10), (ox + 5, oy + 10), (ox + 6, oy + 10), (ox + 4, oy + 11), (ox + 5, oy + 11)], cinta)
    rect(d, ox + 3, oy + 11, ox + 6, oy + 13, cuerpo)                  # torso
    elipse(d, ox + 1.6, oy + 11.6, 1.4, 1.3, cuerpo); elipse(d, ox + 7.4, oy + 11.6, 1.4, 1.3, cuerpo)   # mangas
    pix(d, [(ox + 1, oy + 13), (ox + 8, oy + 13)], P)                  # manitos
    for i, y in enumerate(range(oy + 14, oy + 18)):                    # falda
        rect(d, ox + 2 - i // 2, y, ox + 7 + i // 2, y, falda)
    if falda_fn:
        for (x, y), c in list(d.items()):
            if c == falda:
                d[(x, y)] = falda_fn(x, y)
    for x in range(ox + 1, ox + 9):
        d[(x, oy + 18)] = puntilla
    pix(d, [(ox + 3, oy + 19), (ox + 6, oy + 19)], '#3a2a2a')          # zapatitos
    return contorno(d)


# ======================= CATÁLOGO =======================
# (id, categoría, nombre que ve el lector, dibujo, capa)
# La capa decide qué tapa a qué si hay dos cosas puestas a la vez
# (el tapado va encima del vestido, las medias encima de las panties...).
CATALOGO = [
    # fila 1: en la cabeza
    ('bonnet-white', 'hat', 'white lace bonnet',
        capota('#fbf7f1', '#ece3d8', '#ffffff', '#efe6dc', '#f3ece4'), 9),
    ('bonnet-green', 'hat', 'green velvet bonnet',
        capota('#1f3a2a', '#142a1e', '#2f5a3e', '#163222', '#5c8a3e', mono=True), 9),
    ('headband', 'hat', 'jewelled headband', vincha('#1d1a1c', '#d9b46a'), 8),
    # fila 2: vestidos
    ('dress-white', 'dress', 'white lace dress', vestido_blanco(), 6),
    ('coat-check', 'dress', 'checked wool coat', tapado_cuadrille(), 7),
    ('pinafore-red', 'dress', 'red tartan pinafore', jumper_escoces(), 6),
    # fila 3: piernas
    ('tights-white', 'legs', 'white tights', panties('#f7f2f5', '#e4dbe1'), 3),
    ('socks-frilly', 'legs', 'frilly ankle socks', medias_volado(), 4),
    ('tights-wine', 'legs', 'burgundy tights', panties('#7a1d3a', '#5a1129'), 3),
    # fila 4: zapatos
    ('mj-caramel', 'shoes', 'caramel Mary Janes', guillermina('#c08457', '#dca57a', '#6e4127', '#4a2a18', '#e2cd96'), 5),
    ('mj-black', 'shoes', 'black Mary Janes', guillermina('#1e1b1c', '#4a4446', '#2a2627', '#121011', '#d8c08a'), 5),
    ('boots-wine', 'shoes', 'burgundy boots', borcegos(), 5),
    # fila 5: muñecas de porcelana (cada una en su lugar, se pueden llevar las tres)
    ('doll-ivory', 'friend', 'ivory porcelain doll',
        porcelana(-10, 14, '#3d2418', '#5a3826', '#f4ecdc', '#f4ecdc', '#c9a85a', capota=('#efe3c8', '#fffaf0')), 10),
    ('doll-green', 'friend', 'green velvet doll',
        porcelana(17, 26, '#d9b46a', '#f0d48e', '#1f3a2a', '#f2f2f2', '#2f5a3e', capota=('#1f3a2a', '#2f5a3e'),
                  cinta='#7aa35a', falda_fn=lambda x, y: '#f2f2f2' if (x + y) % 2 else '#3a3a3a'), 11),
    ('doll-wine', 'friend', 'burgundy velvet doll',
        porcelana(-10, 37, '#9a6a3a', '#c08a52', '#7a1a2a', '#8a4a3a', '#c9a85a',
                  falda_fn=lambda x, y: '#c9a074' if x % 3 == 0 or y % 3 == 0 else '#8a4a3a'), 10),
]

# Looks con nombre (los de las fotos). Cuentan sombrero, vestido, piernas y zapatos.
CONJUNTOS = {
    'sugar snow':    ['bonnet-white', 'dress-white', 'tights-white', 'mj-caramel'],
    'woodland walk': ['bonnet-green', 'coat-check', 'socks-frilly', 'mj-black'],
    'little red':    ['headband', 'pinafore-red', 'tights-wine', 'boots-wine'],
}


def bbox(g):
    xs = [p[0] for p in g]; ys = [p[1] for p in g]
    return min(xs), min(ys), max(xs), max(ys)

def box_shadow(g, ox, oy):
    """'x y color' por píxel. +1 porque el píxel (0,0) lo taparía el propio elemento."""
    return ', '.join(f"{(x - ox + 1) * U}px {(y - oy + 1) * U}px {c}"
                     for (x, y), c in sorted(g.items(), key=lambda t: (t[0][1], t[0][0])))
