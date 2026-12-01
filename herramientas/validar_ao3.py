"""
validar_ao3.py — revisa un work skin con las MISMAS reglas que AO3.

Port a Python de la lógica de otwarchive (lib/css_cleaner.rb +
app/models/work_skin.rb), revisada en noviembre de 2026. Las listas de
propiedades permitidas están copiadas de config/config.yml.

Uso:  python3 validar_ao3.py workskin.css
Si AO3 cambia sus reglas, este archivo puede quedar desactualizado.
"""
import re, sys

SHORTHAND = ["background", "border", "column", "cue", "flex", "font", "layer-background", "layout-grid",
             "list-style", "margin", "marker", "outline", "overflow", "padding", "page-break", "pause",
             "scrollbar", "text", "transform", "transition"]
PROPIEDADES = """-replace -use-link-source accelerator accent-color align-content align-items align-self
alignment-adjust alignment-baseline appearance aspect-ratio azimuth baseline-shift behavior binding
bookmark-label bookmark-level bookmark-target bottom box-align box-direction box-flex box-flex-group
box-lines box-orient box-pack box-shadow box-sizing caption-side clear clip color color-profile
color-scheme content counter-increment counter-reset crop cue cue-after cue-before cursor direction
display dominant-baseline drop-initial-after-adjust drop-initial-after-align drop-initial-before-adjust
drop-initial-before-align drop-initial-size drop-initial-value elevation empty-cells fill filter fit
fit-position float float-offset font font-effect font-emphasize font-emphasize-position
font-emphasize-style font-family font-size font-size-adjust font-smooth font-stretch font-style
font-variant font-weight grid-columns grid-rows hanging-punctuation height hyphenate-after
hyphenate-before hyphenate-character hyphenate-lines hyphenate-resource hyphens icon
image-orientation image-resolution ime-mode include-source inline-box-align justify-content
layout-flow left letter-spacing line-break line-height line-stacking line-stacking-ruby
line-stacking-shift line-stacking-strategy mark mark-after mark-before marks marquee-direction
marquee-play-count marquee-speed marquee-style max-height max-width min-height min-width move-to
nav-down nav-index nav-left nav-right nav-up opacity order orphans page page-policy phonemes pitch
pitch-range play-during position presentation-level punctuation-trim quotes rendering-intent resize
rest rest-after rest-before richness right rotation rotation-point ruby-align ruby-overhang
ruby-position ruby-span size speak speak-header speak-numeral speak-punctuation speech-rate stress
string-set stroke stroke-width tab-side table-layout target target-name target-new target-position
top unicode-bibi unicode-bidi user-select vertical-align visibility voice-balance voice-duration
voice-family voice-pitch voice-pitch-range voice-rate voice-stress voice-volume volume white-space
white-space-collapse widows width word-break word-spacing word-wrap writing-mode z-index""".split()
KEYWORDS = ["!important", "url"]
URL_EXT = ["jpg", "jpeg", "png", "gif"]

# --- expresiones regulares (mismo orden y contenido que css_cleaner.rb) ---
ALPHA = r"[a-z\-]+"
UNITS = r"(?:deg|cm|em|ex|in|mm|pc|pt|px|s|%)"
NUMBER = r"-?\.?\d{1,3}\.?\d{0,3}"
NUM_UNIT = rf"{NUMBER}\s*{UNITS}?\s*,?\s*"
PAREN_NUM = rf"\(\s*(?:{NUM_UNIT})+\s*\)"
TRANSFORM_F = rf"(?:scalex?y?|translatex?y?|skewx?y?|rotatex?y?|matrix){PAREN_NUM}"
SHAPE_F = rf"rect{PAREN_NUM}"
RGBA = rf"rgba?{PAREN_NUM}"
HSLA = rf"hsla?{PAREN_NUM}"
COLOR = rf"(?:#[0-9a-f]{{3,6}}|{ALPHA}|{RGBA}|{HSLA})"
COLOR_STOP = rf"color-stop\s*\({NUM_UNIT}\s*,?\s*{COLOR}\s*\)"
FILTER_F = rf"(?:blur|brightness|contrast|grayscale|hue-rotate|invert|opacity|saturate|sepia){PAREN_NUM}"
DROP_SHADOW_F = rf"drop-shadow\(\s*(?:{NUM_UNIT}|{COLOR}\s*)+\s*\)"
VAR_F = r"var\(\s*\-\-[0-9a-z\-_]+\s*\)"
DOMAIN = r"https?://\w[\w\-\.]+\.[a-z]{2,}"
URI = rf"(?:/images|{DOMAIN})/[\w\-\./]*[\w\-]\.(?:{'|'.join(URL_EXT)})"
URL_F = rf"url\(\s*(?:{URI}|\"{URI}\"|'{URI}')\s*\)"
VALUE = (rf"(?:{TRANSFORM_F}|{URL_F}|{COLOR_STOP}|{COLOR}|{NUM_UNIT}|{ALPHA}|{SHAPE_F}|"
         rf"{FILTER_F}|{DROP_SHADOW_F}|{VAR_F})")
VALOR_OK = re.compile(rf"^(?:{VALUE},?\s*)+$", re.I)


def propiedad_legal(p):
    return (p in PROPIEDADES
            or re.search(rf"-(?:moz|ms|o|webkit)-(?:{'|'.join(map(re.escape, PROPIEDADES))})", p)
            or re.search("|".join(SHORTHAND), p))   # ojo: AO3 busca la palabra EN CUALQUIER PARTE


def valor_simple(v):
    s = v.lower().replace("!important", "").strip()
    if VALOR_OK.match(s):
        return True
    return all(x.strip() in KEYWORDS for x in s.split(","))


def tokens(valor):
    """Parte el valor como tokenize_and_sanitize_css_value (respeta paréntesis)."""
    out, prof, actual = [], 0, ""
    for ch in valor:
        if ch == "(":
            prof += 1
        if ch == ")":
            prof -= 1
        if prof == 0 and (ch.isspace() or ch == ","):
            if actual:
                out.append(actual)
            actual = ""
        else:
            actual += ch
    if actual:
        out.append(actual)
    return out


def token_ok(t):
    if "gradient" in t:
        m = re.match(r"^([a-z\-]+)\((.*)\)$", t)
        return bool(m) and all(token_ok(x) for x in tokens(m.group(2)))
    return valor_simple(t)


def valor_legal(prop, val):
    if prop == "font-family":
        return all(re.match(r"^('?[a-z0-9\- ]+'?|\"?[a-z0-9\- ]+\"?)$", f.strip())
                   for f in val.lower().replace("!important", "").split(","))
    if prop == "content":
        return bool(re.match(r"^('[^']*'|\"[^\"]*\"|none)$", val)) or bool(re.match(rf"^{URL_F}$", val))
    if re.search(r"\burl\b", val, re.I) and prop not in ("background", "background-image", "border",
                                                       "border-image", "list-style", "list-style-image"):
        return False
    if re.search("|".join(SHORTHAND), prop):
        return all(token_ok(t) for t in tokens(val))
    return valor_simple(val)


def revisar(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    problemas, n = [], 0
    for sel, cuerpo in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = " ".join(sel.split())
        if "@" in sel:
            problemas.append(f"regla @ no soportada: {sel[:60]}")
        decls, prof, actual = [], 0, ""
        for ch in cuerpo:
            prof += ch == "("
            prof -= ch == ")"
            if ch == ";" and prof == 0:
                decls.append(actual); actual = ""
            else:
                actual += ch
        decls.append(actual)
        for d in filter(None, map(str.strip, decls)):
            n += 1
            prop, val = (x.strip() for x in d.split(":", 1))
            prop = prop.lower()
            if prop.startswith("--"):
                motivo = "variables CSS prohibidas en work skins"
            elif re.search(r"\bvar\b", val, re.I):
                motivo = "var() prohibido en work skins"
            elif not propiedad_legal(prop):
                motivo = "propiedad no permitida"
            elif prop == "position" and val == "fixed":
                motivo = "position: fixed prohibido"
            elif not valor_legal(prop, val):
                motivo = "valor rechazado"
            else:
                continue
            problemas.append(f"✗ {motivo} → {prop}: {val[:70]}\n    en {sel[:70]}")
    return n, problemas


if __name__ == "__main__":
    n, probs = revisar(open(sys.argv[1], encoding="utf-8").read())
    print("\n".join(probs))
    print(f"\n{n} declaraciones revisadas · {len(probs)} problemas")
    sys.exit(1 if probs else 0)
