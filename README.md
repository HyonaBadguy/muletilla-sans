<p align="center">
  <img src="docs/portada.svg" alt="Muletilla Sans: letras en pixel art, subrayado rojo y un lápiz" width="720">
</p>

<p align="center"><b>Una tipografía que subraya frases hechas en español mientras escribes.</b></p>

<p align="center">
  <a href="#instalarla">Instalarla</a> ·
  <a href="#cómo-funciona">Cómo funciona</a> ·
  <a href="#revisión-automática">Revisión automática</a> ·
  <a href="#mejorarla">Mejorarla</a>
</p>

![«cabe destacar que» y «en un mundo donde» aparecen subrayadas en rojo](docs/muestra.png)

La lista vive dentro del archivo de la fuente: instalas la letra y el subrayado aparece, sin extensiones ni programas. Reconoce **442 frases**.

> Subraya frases gastadas; **no detecta quién escribió el texto.** Una persona puede usarlas y una IA puede evitarlas.

## Qué marca

| Categoría | Ejemplo | Archivo |
| --- | --- | --- |
| Aperturas | «en un mundo donde» | [`aperturas.txt`](frases/aperturas.txt) |
| Énfasis | «cabe destacar que» | [`enfasis.txt`](frases/enfasis.txt) |
| Contrastes | «no es solo un» | [`contrastes.txt`](frases/contrastes.txt) |
| Grandilocuencia | «un abanico de posibilidades» | [`grandilocuencia.txt`](frases/grandilocuencia.txt) |
| Cierres | «en conclusión» | [`cierres.txt`](frases/cierres.txt) |
| Restos de chat | «excelente pregunta» | [`chatbot.txt`](frases/chatbot.txt) |

## Instalarla

Descarga [`MuletillaSans.ttf`](dist/MuletillaSans.ttf) y elige tu sistema:

| Sistema | Pasos |
| --- | --- |
| macOS | Abre el archivo y pulsa **Instalar**. |
| Windows | Clic derecho sobre el archivo y **Instalar**. |
| Linux | `mkdir -p ~/.local/share/fonts && cp MuletillaSans.ttf ~/.local/share/fonts/ && fc-cache -f` |

Después elige **Muletilla Sans** en tu editor. La aplicación debe admitir *alternativas contextuales* (`calt`); en algunas hay que activarlas en las opciones de tipografía.

### Sin instalar nada

```bash
git clone https://github.com/HyonaBadguy/muletilla-sans.git
```

Abre `muletilla-sans/dist/index.html` en el navegador. Subraya, cuenta y lista las frases con su categoría. El texto no sale de tu equipo.

### En la terminal

```bash
python3 revisar.py guion.txt
```

```text
guion.txt:1: cabe destacar que  [enfasis]
1 muletillas
```

Con `--json` devuelve línea, columna, frase, categoría y contexto. Con `-` lee la entrada estándar. Termina en `0` si el texto está limpio, `1` si hay avisos y `2` si no pudo leerlo. Solo necesita Python 3.9 o posterior.

## Cómo funciona

### De la lista a la fuente

```mermaid
flowchart LR
    A["frases/*.txt<br/>una frase por línea"] --> B["lista.py<br/>desarrolla (a/b/c)"]
    I["Inter Regular"] --> C["construir.py"]
    B --> C
    C --> D["dist/MuletillaSans.ttf<br/>y .woff2"]
    C --> E["dist/index.html"]
    P["plantilla.html"] --> C
```

`construir.py` hace tres cosas:

1. Por cada letra usada en la lista crea una copia con un **garabato debajo**. Cada tramo tiene ciclos enteros, así que empalma con el de la letra vecina.
2. Pinta el garabato de rojo con las tablas de color de la fuente (`COLR` y `CPAL`). Sin soporte de color se ve en el color del texto.
3. Escribe una regla OpenType por frase: «si aparece esta secuencia, cambia las letras por las subrayadas».

### Mientras escribes

```mermaid
flowchart TD
    T["Escribes una letra"] --> S["El motor de texto aplica calt"]
    S --> Q{"¿La secuencia coincide<br/>con una frase?"}
    Q -- No --> N["Letras normales"]
    Q -- Sí --> W{"¿Está pegada a otra<br/>letra o número?"}
    W -- Sí --> N
    W -- No --> M["Letras con garabato rojo"]
```

No hay código ejecutándose: el trabajo lo hace el motor que ya dibuja el texto. Las frases largas se comparan primero, la mayúscula da igual y la tilde puede faltar.

### Las piezas

| Archivo | Qué hace |
| --- | --- |
| `lista.py` | Lee las frases y arma la expresión regular equivalente a la fuente |
| `construir.py` | Genera la fuente y la página |
| `revisar.py` | Revisa texto en la terminal |
| `servidor_mcp.py` | Ofrece la revisión a asistentes compatibles con MCP |
| `pruebas/` | Comprueba la fuente y los programas |
| `docs/pixelart.py` | Dibuja la portada |

## Revisión automática

Un asistente de escritura puede consultar la lista por su cuenta y corregir antes de entregarte el texto.

```mermaid
sequenceDiagram
    participant Tú
    participant A as Asistente
    participant M as servidor_mcp.py
    Tú->>A: Escribe este texto
    A->>M: revisar_muletillas(texto)
    M-->>A: frases, línea y categoría
    A->>A: reescribe lo marcado
    A-->>Tú: texto revisado
```

**Con MCP.** Añade esto a la configuración de servidores de tu programa, con la ruta donde clonaste el repo:

```json
{
  "mcpServers": {
    "muletillas": {
      "command": "python3",
      "args": ["/ruta/a/muletilla-sans/servidor_mcp.py"]
    }
  }
}
```

**Como instrucciones.** Si tu asistente admite *skills*, copia [`skill/muletillas`](skill/muletillas) a su carpeta y cambia `RUTA_DEL_REPO`.

## Mejorarla

Lo que más falta hace son **frases de distintos países** y avisos de **falsos positivos**. Se agregan en [`frases/`](frases), una por línea, sin programar. Los pasos están en [CONTRIBUTING.md](CONTRIBUTING.md).

Para reconstruir y probar:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python construir.py
.venv/bin/python pruebas/probar.py
python3 pruebas/probar_ia.py
```

Ideas abiertas:

- [ ] Frases regionales: México, España, Río de la Plata, Caribe.
- [ ] Versiones en negrita y cursiva.
- [ ] Medir cuántas frases típicas de textos generados se le escapan.
- [ ] Probar y documentar más editores.
- [ ] Publicar la página de revisión en la web.

## Qué tanto avisa

La lista se pasó por tres libros de Project Gutenberg:

| Libro | Palabras | Avisos |
| --- | ---: | ---: |
| *Don Quijote* | 386.634 | 11 |
| *Fortunata y Jacinta* | 393.108 | 15 |
| *Niebla* | 56.994 | 4 |

Son textos antiguos: el español actual dará más avisos.

## Límites

- Solo reconoce frases exactas.
- Una frase partida entre dos renglones puede perder el subrayado. La página y `revisar.py` sí la encuentran.
- Se comprobó en Chrome y en el motor de texto de macOS. En otras aplicaciones puede verse en un solo color o no activarse.

## Créditos y licencias

La idea viene de [Slop Sans](https://github.com/context-dot-dev/slopsans), que hace esto en inglés. El código y la lista de este repo se escribieron desde cero.

Las letras son de [Inter](https://github.com/rsms/inter). La fuente se distribuye con la [SIL Open Font License](dist/OFL.txt); el código y las frases, con la [licencia MIT](LICENSE).
