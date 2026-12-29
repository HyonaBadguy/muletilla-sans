"""Lee frases/*.txt y desarrolla las alternativas entre paréntesis."""
import itertools
import re
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).parent
MAX = 60  # HarfBuzz no compara contextos de más de 64 signos


def desarrollar(patron):
    partes = re.split(r"\(([^()]*)\)", patron)
    opciones = [p.split("/") if i % 2 else [p] for i, p in enumerate(partes)]
    return [" ".join("".join(c).split()) for c in itertools.product(*opciones)]


def cargar(carpeta=RAIZ / "frases"):
    """Devuelve {frase: categoría}, en minúsculas y sin repetir."""
    frases = {}
    for archivo in sorted(Path(carpeta).glob("*.txt")):
        for n, linea in enumerate(archivo.read_text("utf-8").splitlines(), 1):
            linea = unicodedata.normalize("NFC", linea).strip().lower()
            if not linea or linea.startswith("#"):
                continue
            if linea.count("(") != linea.count(")"):
                raise ValueError(f"{archivo.name}:{n}: paréntesis sin cerrar")
            for frase in desarrollar(linea):
                if not 5 <= len(frase) <= MAX:
                    raise ValueError(f"{archivo.name}:{n}: largo no válido: {frase!r}")
                frases.setdefault(frase, archivo.stem)
    return frases


SIN_TILDE = str.maketrans("áéíóúü", "aeiouu")


def variantes(letra):
    """Mayúscula o minúscula; la tilde de la lista es opcional en el texto."""
    return sorted({v for b in (letra, letra.translate(SIN_TILDE)) for v in (b, b.upper())})


def expresion(frases):
    """Expresión regular equivalente a lo que subraya la fuente."""
    def una(f):
        return "".join(r"\s+" if c == " " else "[" + "".join(map(re.escape, variantes(c))) + "]" for c in f)
    cuerpo = "|".join(una(f) for f in sorted(frases, key=lambda f: (-len(f), f)))
    return re.compile(rf"(?<!\w)(?:{cuerpo})(?!\w)")
