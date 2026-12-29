"""Dibuja docs/portada.svg. Uso: python3 docs/pixelart.py"""
from pathlib import Path

LETRAS = {  # 5 x 7
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10101 10011 10001 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
}
LAPIZ = """
....kkkk....
...kppppk...
...kppppk...
...kmmmmk...
...kggggk...
...krrrrk...
..krrrrrrk..
..krwkrwkk..
..krwkrwkk..
..krrrrrrk..
..krkrrkrk..
..krrkkrrk..
..krrrrrrk..
...krrrrk...
...kttttk...
....kttk....
....kttk....
.....kk.....
.....rr.....
"""
COLOR = {"k": "#1d1b26", "p": "#f4a6b8", "m": "#b9bdc9", "g": "#7d8294",
         "r": "#dc1f26", "w": "#ffffff", "t": "#e8b77a"}
PAPEL, TINTA, ROJO, RAYA = "#fbf5e6", "#1d1b26", "#dc1f26", "#cfe0f0"
P = 10  # lado del píxel


def cuadro(x, y, color, ancho=1, alto=1):
    return f'<rect x="{x * P}" y="{y * P}" width="{ancho * P}" height="{alto * P}" fill="{color}"/>'


def palabra(texto, x, y):
    out = []
    for letra in texto:
        for f, fila in enumerate(LETRAS[letra].split()):
            for c, v in enumerate(fila):
                if v == "1":
                    out.append(cuadro(x + c + .35, y + f + .35, "#d9cfb4"))
                    out.append(cuadro(x + c, y + f, TINTA))
        x += 6
    return out


def onda(x, y, largo):
    alturas = (1, 0, 0, 1, 2, 2)
    return [cuadro(x + i, y + alturas[i % 6], ROJO) for i in range(largo)]


def main():
    ancho, alto = 92, 34
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho * P} {alto * P}" '
         f'width="{ancho * P}" height="{alto * P}" shape-rendering="crispEdges" role="img" '
         'aria-label="Muletilla Sans, en pixel art, con un lápiz rojo">',
         "<style>.o{animation:o .9s steps(6) infinite}@keyframes o{to{transform:translateX(-60px)}}"
         ".l{animation:l 1.2s steps(2) infinite}@keyframes l{50%{transform:translateY(10px)}}"
         "@media (prefers-reduced-motion:reduce){.o,.l{animation:none}}</style>",
         cuadro(1, 0, PAPEL, ancho - 2, alto), cuadro(0, 1, PAPEL, ancho, alto - 2)]
    s += [cuadro(2, y, RAYA, ancho - 4, .2) for y in (6, 12, 18, 24, 30)]
    s += palabra("MULETILLA", 6, 5) + palabra("SANS", 18, 19)
    s.append('<defs><clipPath id="c">' + cuadro(6, 13, "#000", 53, 3) + cuadro(18, 27, "#000", 23, 3) + "</clipPath></defs>")
    s.append('<g clip-path="url(#c)"><g class="o">' + "".join(onda(6, 13, 60) + onda(18, 27, 30)) + "</g></g>")
    s.append('<g class="l">')
    for f, fila in enumerate(LAPIZ.split()):
        s += [cuadro(70 + c, 6 + f, COLOR[v]) for c, v in enumerate(fila) if v != "."]
    s.append("</g></svg>")
    Path(__file__).with_name("portada.svg").write_text("\n".join(s), "utf-8")


if __name__ == "__main__":
    main()
