"""Genera dist/MuletillaSans.ttf, .woff2 y dist/index.html a partir de frases/."""
import json
import math

from fontTools import subset
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from lista import RAIZ, cargar, variantes

ROJO = (0.86, 0.12, 0.15, 1.0)
DIST = RAIZ / "dist"


def onda(pluma, ancho, em):
    """Garabato rojo bajo un signo; ciclos enteros para que empalme con el vecino."""
    if ancho <= 0:
        return
    ciclos = max(1, round(ancho / (em * 0.2)))
    pasos = ciclos * 8
    y0, amp, grosor = -em * 0.16, em * 0.042, em * 0.024
    linea = [(ancho * i / pasos, y0 + amp * math.sin(2 * math.pi * ciclos * i / pasos)) for i in range(pasos + 1)]
    arriba = [(round(x), round(y + grosor)) for x, y in linea]
    abajo = [(round(x), round(y - grosor)) for x, y in reversed(linea)]
    pluma.moveTo(arriba[0])
    for p in arriba[1:] + abajo:
        pluma.lineTo(p)
    pluma.closePath()


def main():
    frases = cargar()
    f = TTFont(RAIZ / "fuente" / "Inter-Regular.ttf")
    op = subset.Options(layout_features=["kern", "mark", "mkmk", "ccmp"], name_IDs=["*"], hinting=False, notdef_outline=True, glyph_names=True)
    s = subset.Subsetter(op)
    s.populate(unicodes=[*range(0x20, 0x7F), *range(0xA0, 0x180), *range(0x2010, 0x2027), 0x2030, 0x2039, 0x203A, 0x20AC, 0x2122, 0x2190, 0x2192, 0x2212])
    s.subset(f)

    cmap, em = f.getBestCmap(), f["head"].unitsPerEm
    usados = {v for frase in frases for c in frase for v in variantes(c)} | {"\u00a0"}
    faltan = [c for c in usados if ord(c) not in cmap]
    if faltan:
        raise SystemExit(f"La fuente base no tiene: {faltan}")

    glifos, glyf, hmtx = f.getGlyphSet(), f["glyf"], f["hmtx"]
    orden, capas, nuevos = f.getGlyphOrder()[:], {}, {}
    for g in sorted({cmap[ord(c)] for c in usados}):
        ancho = hmtx[g][0]
        letra = DecomposingRecordingPen(glifos)
        glifos[g].draw(letra)
        solo, junto = TTGlyphPen(None), TTGlyphPen(None)
        onda(solo, ancho, em)
        letra.replay(junto)
        onda(junto, ancho, em)
        nuevos[g + ".onda"] = (solo.glyph(), ancho)
        nuevos[g + ".mul"] = (junto.glyph(), ancho)  # sin soporte de color se ve monocromo
        capas[g + ".mul"] = [(g, 0xFFFF), (g + ".onda", 0)]
    for nombre, (glifo, ancho) in nuevos.items():
        glyf[nombre] = glifo
        glifo.recalcBounds(glyf)
        hmtx[nombre] = (ancho, getattr(glifo, "xMin", 0))
    f.setGlyphOrder(orden + list(nuevos))
    glyf.glyphOrder = f.getGlyphOrder()
    # Todos los signos pasan por la vía de color: si no, macOS los dibuja con otro grosor.
    for g in cmap.values():
        if hmtx[g][0] and glyf[g].numberOfContours:
            capas.setdefault(g, [(g, 0xFFFF)])
    f["COLR"] = buildCOLR(capas, version=0, glyphMap=f.getReverseGlyphMap())
    f["CPAL"] = buildCPAL([[ROJO]])

    letras = sorted({g for c, g in cmap.items() if chr(c).isalnum()})
    reglas = []
    for frase in sorted(frases, key=lambda x: (-len(x), x)):
        clases = []
        for c in frase:
            opciones = [" ", "\u00a0"] if c == " " else variantes(c)
            clases.append("[" + " ".join(cmap[ord(v)] for v in opciones) + "]")
        primera, resto = clases[0], " ".join(clases[1:])
        reglas.append(f"ignore sub @L {primera}' {resto}, {primera}' {resto} @L;")
        reglas.append("sub " + " ".join(f"{k}' lookup MARCA" for k in clases) + ";")
    pares = "\n".join(f"sub {g[:-4]} by {g};" for g in nuevos if g.endswith(".mul"))
    addOpenTypeFeaturesFromString(f, f"""
        languagesystem DFLT dflt; languagesystem latn dflt;
        @L = [{' '.join(letras)}];
        lookup MARCA {{ {pares} }} MARCA;
        feature calt {{ {chr(10).join(reglas)} }} calt;
    """, tables=["GSUB"])

    nombre = f["name"]
    for reg in list(nombre.names):
        if reg.nameID in (16, 17, 21, 22, 25):
            nombre.removeNames(nameID=reg.nameID)
    for i, t in {1: "Muletilla Sans", 2: "Regular", 3: "Muletilla Sans 0.1", 4: "Muletilla Sans",
                 5: "Version 0.1", 6: "MuletillaSans-Regular"}.items():
        nombre.setName(t, i, 3, 1, 0x409)
        nombre.setName(t, i, 1, 0, 0)

    DIST.mkdir(exist_ok=True)
    f.save(DIST / "MuletillaSans.ttf")
    f.flavor = "woff2"
    f.save(DIST / "MuletillaSans.woff2")
    plantilla = (RAIZ / "plantilla.html").read_text("utf-8")
    datos = json.dumps(frases, ensure_ascii=False).replace("<", "\\u003c")
    (DIST / "index.html").write_text(plantilla.replace("/*FRASES*/{}", datos), "utf-8")
    kb = (DIST / "MuletillaSans.woff2").stat().st_size // 1024
    print(f"{len(frases)} frases, {len(nuevos)} glifos nuevos, woff2 de {kb} KB")


if __name__ == "__main__":
    main()
