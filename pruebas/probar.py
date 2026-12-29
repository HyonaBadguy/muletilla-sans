"""Comprueba con HarfBuzz que la fuente subraya lo mismo que revisar.py.

Uso: python pruebas/probar.py [texto_humano.txt ...]
Con archivos, cuenta además cuántas frases salta la lista en ellos.
"""
import sys
from collections import Counter
from pathlib import Path

import uharfbuzz as hb

sys.path.insert(0, str(Path(__file__).parent.parent))
from lista import RAIZ, cargar, expresion  # noqa: E402

fuente = hb.Font(hb.Face(hb.Blob.from_file_path(str(RAIZ / "dist" / "MuletillaSans.ttf"))))


def subrayado(texto):
    b = hb.Buffer()
    b.add_str(texto)
    b.guess_segment_properties()
    hb.shape(fuente, b)
    marcas = {i.cluster for i in b.glyph_infos if fuente.glyph_to_string(i.codepoint).endswith(".mul")}
    return "".join(c if n in marcas else "·" for n, c in enumerate(texto))


def main(rutas):
    frases, fallos = cargar(), []
    regex = expresion(frases)
    for f in frases:
        for v in (f, f.capitalize(), f.upper()):
            texto = f"Bien, {v}, dijo."
            if subrayado(texto) != "·" * 6 + v + "·" * 7:
                fallos.append(("no subraya entera", v))
        for v in ("x" + f, f + "x"):  # pegada a otra letra no es la misma frase
            if f[0].isalnum() and f[-1].isalnum() and subrayado(v) == v:
                fallos.append(("subraya dentro de otra palabra", v))
    limpios = (RAIZ / "pruebas" / "limpio.txt").read_text("utf-8").splitlines()
    for linea in filter(None, limpios):
        if set(subrayado(linea)) - {"·"} or regex.search(linea):
            fallos.append(("falso positivo", linea))
    for fallo in fallos[:20]:
        print(*fallo, sep=": ")
    print(f"{len(frases)} frases, {len(fallos)} fallos")
    for ruta in rutas:
        texto = Path(ruta).read_text("utf-8")
        c = Counter(" ".join(m.group().lower().split()) for m in regex.finditer(texto))
        n = len(texto.split())
        print(f"{ruta}: {sum(c.values())} en {n} palabras ({sum(c.values()) / n * 1e4:.1f} por 10.000)", c.most_common(8))
    return bool(fallos)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
