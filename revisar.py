"""Lista las muletillas de uno o más textos.

Uso: python3 revisar.py [--json] guion.txt [...]
     cat guion.txt | python3 revisar.py [--json] -

Termina en 0 si el texto está limpio, 1 si hay muletillas y 2 si no pudo leerlo.
"""
import json
import sys

from lista import SIN_TILDE, cargar, expresion


def variante_plana(s):
    return " ".join(s.lower().split()).translate(SIN_TILDE)


def buscar(texto, frases=None):
    """Devuelve una lista de {linea, columna, frase, categoria, oracion}."""
    frases = frases or cargar()
    claves = {variante_plana(k): v for k, v in frases.items()}
    lineas = texto.split("\n")
    avisos = []
    for m in expresion(frases).finditer(texto):
        inicio = texto.rfind("\n", 0, m.start()) + 1
        n = texto.count("\n", 0, m.start())
        ultima = texto.count("\n", 0, m.end())
        avisos.append({
            "linea": n + 1,
            "columna": m.start() - inicio + 1,
            "frase": " ".join(m.group().split()),
            "categoria": claves.get(variante_plana(m.group()), "?"),
            "contexto": " ".join(" ".join(lineas[n:ultima + 1]).split()),
        })
    return avisos


def leer(ruta):
    if ruta == "-":
        return sys.stdin.buffer.read().decode("utf-8")
    with open(ruta, encoding="utf-8") as a:
        return a.read()


def main(args):
    en_json = "--json" in args
    rutas = [a for a in args if a != "--json"]
    if not rutas:
        print(__doc__, file=sys.stderr)
        return 2
    frases, avisos = cargar(), []
    for ruta in rutas:
        try:
            texto = leer(ruta)
        except (OSError, UnicodeDecodeError) as e:
            print(f"{ruta}: {e}", file=sys.stderr)
            return 2
        avisos += [dict(archivo=ruta, **a) for a in buscar(texto, frases)]
    if en_json:
        print(json.dumps({"total": len(avisos), "muletillas": avisos}, ensure_ascii=False, indent=2))
    else:
        for a in avisos:
            print(f"{a['archivo']}:{a['linea']}: {a['frase']}  [{a['categoria']}]")
        print(f"{len(avisos)} muletillas")
    return 1 if avisos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
