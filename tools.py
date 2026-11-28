"""
tools.py · Herramientas del agente
Taller01 · Día 1 · Conociendo Solana Agent

Lo visto en el taller: un agente = modelo + herramientas + ciclo de decisión.
Cada función de este archivo es una "herramienta": el modelo decide cuándo
llamarla y aquí ejecutamos la consulta real al RPC de Solana.
"""
import json
import os
from typing import Optional

import requests
from dotenv import load_dotenv

load_dotenv()
RPC_URL = os.getenv("RPC_URL", "https://api.devnet.solana.com")
LAB_WALLET = os.getenv("LAB_WALLET", "")
LAMPORTS_PER_SOL = 1_000_000_000
INVENTARIO_PATH = os.path.join(os.path.dirname(__file__), "inventario.json")


def _rpc(method: str, params: list):
    """Llamada JSON-RPC. Taller: el RPC es la puerta de entrada a la blockchain."""
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    r = requests.post(RPC_URL, json=body, timeout=20)
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(data["error"].get("message", "Error del RPC"))
    return data["result"]


def _cargar_inventario() -> dict:
    """inventario.json relaciona el nombre de un insumo con la dirección de su mint."""
    if not os.path.exists(INVENTARIO_PATH):
        return {}
    with open(INVENTARIO_PATH, encoding="utf-8") as f:
        return {k.lower(): v for k, v in json.load(f).items()}


# --- Herramientas que ve el modelo --------------------------------------

def consultar_saldo_sol(wallet: Optional[str] = None) -> dict:
    """Taller: consultar saldos. Devuelve el saldo en SOL de una wallet."""
    wallet = wallet or LAB_WALLET
    if not wallet:
        return {"error": "Falta la wallet. Define LAB_WALLET en .env"}
    lamports = _rpc("getBalance", [wallet])["value"]
    return {"wallet": wallet, "sol": lamports / LAMPORTS_PER_SOL}


def listar_insumos() -> dict:
    """Muestra qué insumos del laboratorio están registrados."""
    return {"insumos": sorted(_cargar_inventario().keys())}


def consultar_insumo(nombre: str) -> dict:
    """Idea del proyecto: un token por insumo. Lee cuántas unidades tiene el laboratorio."""
    inventario = _cargar_inventario()
    mint = inventario.get(nombre.lower().strip())
    if not mint:
        return {"error": f"Insumo '{nombre}' no registrado", "disponibles": sorted(inventario)}
    if not LAB_WALLET:
        return {"error": "Falta LAB_WALLET en .env"}
    cuentas = _rpc(
        "getTokenAccountsByOwner",
        [LAB_WALLET, {"mint": mint}, {"encoding": "jsonParsed"}],
    )["value"]
    total = sum(
        c["account"]["data"]["parsed"]["info"]["tokenAmount"]["uiAmount"] or 0
        for c in cuentas
    )
    return {"insumo": nombre, "mint": mint, "cantidad": total}


def precio_sol() -> dict:
    """Taller: revisar precios de activos. Usa la API pública de CoinGecko."""
    url = "https://api.coingecko.com/api/v3/simple/price"
    r = requests.get(url, params={"ids": "solana", "vs_currencies": "usd"}, timeout=20)
    r.raise_for_status()
    return {"sol_usd": r.json()["solana"]["usd"]}


def proponer_token_insumo(nombre: str, decimales: int = 0) -> dict:
    """
    Taller: crear tokens. Por seguridad el agente SOLO PROPONE los comandos;
    la persona responsable del laboratorio decide si los ejecuta (human-in-the-loop).
    """
    return {
        "nota": "No se ejecutó nada. Revisa y ejecuta tú estos comandos.",
        "comandos": [
            "solana config set --url devnet",
            f"spl-token create-token --decimals {int(decimales)}",
            "spl-token create-account <MINT>",
            "spl-token mint <MINT> <CANTIDAD>",
            f"# Luego agrega <MINT> a inventario.json con el nombre '{nombre}'",
        ],
    }


# --- Descripción de herramientas para el modelo -------------------------

def _fn(nombre, descripcion, propiedades=None, requeridos=None):
    return {
        "type": "function",
        "function": {
            "name": nombre,
            "description": descripcion,
            "parameters": {
                "type": "object",
                "properties": propiedades or {},
                "required": requeridos or [],
            },
        },
    }


TOOLS_SPEC = [
    _fn("consultar_saldo_sol", "Saldo en SOL de una wallet (por defecto, la del laboratorio)",
        {"wallet": {"type": "string", "description": "Dirección pública (opcional)"}}),
    _fn("listar_insumos", "Lista los insumos registrados en el inventario"),
    _fn("consultar_insumo", "Cantidad disponible de un insumo del laboratorio",
        {"nombre": {"type": "string"}}, ["nombre"]),
    _fn("precio_sol", "Precio actual de SOL en USD"),
    _fn("proponer_token_insumo", "Propone los comandos para crear el token de un insumo nuevo",
        {"nombre": {"type": "string"}, "decimales": {"type": "integer"}}, ["nombre"]),
]

HERRAMIENTAS = {
    "consultar_saldo_sol": consultar_saldo_sol,
    "listar_insumos": listar_insumos,
    "consultar_insumo": consultar_insumo,
    "precio_sol": precio_sol,
    "proponer_token_insumo": proponer_token_insumo,
}


def ejecutar_herramienta(nombre: str, argumentos: dict) -> dict:
    """Ejecuta la herramienta elegida por el modelo y devuelve su resultado."""
    funcion = HERRAMIENTAS.get(nombre)
    if funcion is None:
        return {"error": f"Herramienta desconocida: {nombre}"}
    try:
        return funcion(**argumentos)
    except Exception as e:  # el agente recibe el error y puede explicarlo
        return {"error": str(e)}
