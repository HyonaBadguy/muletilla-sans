"""Servidor MCP (stdio) para que una IA revise texto sola. Solo usa la biblioteca estándar."""
import json
import sys

from revisar import buscar, leer

HERRAMIENTA = {
    "name": "revisar_muletillas",
    "description": (
        "Busca frases hechas en un texto en español. Úsala antes de entregar un texto redactado "
        "y reescribe lo que marque. No detecta quién escribió el texto."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "texto": {"type": "string", "description": "Texto a revisar."},
            "ruta": {"type": "string", "description": "Ruta de un archivo de texto UTF-8, en lugar de texto."},
        },
    },
}


def llamar(args):
    texto, ruta = args.get("texto"), args.get("ruta")
    if isinstance(texto, str) == isinstance(ruta, str) or ruta == "-":
        raise ValueError("Pasa 'texto' o 'ruta', uno de los dos.")
    avisos = buscar(texto if ruta is None else leer(ruta))
    return json.dumps({"total": len(avisos), "muletillas": avisos}, ensure_ascii=False)


def responder(pedido):
    metodo, params = pedido.get("method"), pedido.get("params") or {}
    if metodo == "initialize":
        return {"result": {
            "protocolVersion": params.get("protocolVersion", "2025-06-18"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "muletilla-sans", "version": "0.1.0"},
        }}
    if metodo == "ping":
        return {"result": {}}
    if metodo == "tools/list":
        return {"result": {"tools": [HERRAMIENTA]}}
    if metodo == "tools/call" and params.get("name") == HERRAMIENTA["name"]:
        try:
            salida, error = llamar(params.get("arguments") or {}), False
        except (OSError, UnicodeDecodeError, ValueError) as e:
            salida, error = str(e), True
        return {"result": {"content": [{"type": "text", "text": salida}], "isError": error}}
    return {"error": {"code": -32601, "message": f"Método no disponible: {metodo}"}}


def main():
    for linea in sys.stdin.buffer:
        try:
            pedido = json.loads(linea)
            if "id" not in pedido:  # notificación: no lleva respuesta
                continue
            salida = dict(jsonrpc="2.0", id=pedido["id"], **responder(pedido))
        except (ValueError, TypeError, AttributeError):
            salida = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Pedido ilegible"}}
        sys.stdout.buffer.write((json.dumps(salida, ensure_ascii=False) + "\n").encode("utf-8"))
        sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
