"""
agent.py · Ciclo del agente
Taller01 · Día 1 · Conociendo Solana Agent

Taller: modelo local con LM Studio (servidor compatible con la API de OpenAI)
+ herramientas + ciclo de decisión. Aquí está el ciclo completo:
  1) el modelo recibe la pregunta  2) decide si necesita una herramienta
  3) la ejecutamos  4) el modelo usa el resultado para responder
"""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from tools import TOOLS_SPEC, ejecutar_herramienta

load_dotenv()

# Cambiar de proveedor (LM Studio, OpenAI, etc.) es cambiar estas variables.
llm = OpenAI(
    base_url=os.getenv("LLM_BASE_URL", "http://localhost:1234/v1"),
    api_key=os.getenv("LLM_API_KEY", "lm-studio"),
)
MODELO = os.getenv("LLM_MODEL", "local-model")
MAX_VUELTAS = 5  # límite de seguridad del ciclo

SISTEMA = (
    "Eres LabAgent, asistente de un laboratorio de biotecnología. "
    "Usa las herramientas para consultar datos reales de Solana (devnet); "
    "nunca inventes saldos ni cantidades. "
    "Para crear tokens solo propones comandos: no los ejecutas. "
    "Responde en español, de forma breve."
)


def responder(mensajes: list) -> str:
    for _ in range(MAX_VUELTAS):
        r = llm.chat.completions.create(model=MODELO, messages=mensajes, tools=TOOLS_SPEC)
        msg = r.choices[0].message
        if not msg.tool_calls:  # el modelo ya puede responder
            return msg.content or ""
        mensajes.append(msg)
        for llamada in msg.tool_calls:  # el modelo pidió una herramienta
            args = json.loads(llamada.function.arguments or "{}")
            resultado = ejecutar_herramienta(llamada.function.name, args)
            print(f"  [herramienta] {llamada.function.name}({args}) -> {resultado}")
            mensajes.append({
                "role": "tool",
                "tool_call_id": llamada.id,
                "content": json.dumps(resultado, ensure_ascii=False),
            })
    return "No pude completar la consulta en el límite de pasos."


def main():
    print("LabAgent listo. Escribe 'salir' para terminar.")
    mensajes = [{"role": "system", "content": SISTEMA}]
    while True:
        pregunta = input("\nTú: ").strip()
        if pregunta.lower() in {"salir", "exit"}:
            break
        mensajes.append({"role": "user", "content": pregunta})
        respuesta = responder(mensajes)
        mensajes.append({"role": "assistant", "content": respuesta})
        print(f"\nLabAgent: {respuesta}")


if __name__ == "__main__":
    main()
