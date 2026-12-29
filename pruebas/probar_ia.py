"""Prueba revisar.py --json y el servidor MCP. Uso: python3 pruebas/probar_ia.py"""
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).parent.parent
SUCIO = "Primera línea.\nCabe destacar que esto falla."


def correr(args, entrada):
    return subprocess.run([sys.executable, *args], input=entrada.encode("utf-8"), capture_output=True, cwd=RAIZ)


r = correr(["revisar.py", "--json", "-"], SUCIO)
d = json.loads(r.stdout)
assert r.returncode == 1 and d["total"] == 1, d
assert (d["muletillas"][0]["linea"], d["muletillas"][0]["columna"]) == (2, 1), d
assert correr(["revisar.py", "-"], "El gato duerme.").returncode == 0
assert correr(["revisar.py", "no-existe.txt"], "").returncode == 2

pedidos = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
     "params": {"name": "revisar_muletillas", "arguments": {"texto": SUCIO}}},
    {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "revisar_muletillas", "arguments": {}}},
]
r = correr(["servidor_mcp.py"], "".join(json.dumps(p) + "\n" for p in pedidos))
salidas = [json.loads(x) for x in r.stdout.splitlines()]
assert [s["id"] for s in salidas] == [1, 2, 3, 4], salidas
assert salidas[1]["result"]["tools"][0]["name"] == "revisar_muletillas"
assert json.loads(salidas[2]["result"]["content"][0]["text"])["total"] == 1
assert salidas[3]["result"]["isError"]
print("IA: todo bien")
