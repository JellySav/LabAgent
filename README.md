# LabAgent

> Taller01 - Dia 1 Conociendo Solana Agent - Asistente IA local para laboratorio

Asistente de IA que corre en tu equipo (LM Studio) y consulta Solana Devnet para responder sobre el inventario de un laboratorio de biotecnología. Cada tipo de insumo se representa con un token.

## Taller de origen
**Taller 01 · Día 1: Conociendo Solana Agent** · Solana Engineering Track (WayLearn × Solana Foundation).
Guía del taller: https://waylearn.gitbook.io/solana-engineering-track-advanced/talleres/taller-1-solana-agent-asistente-de-consulta-para-el-registro-de-ventas

## Lo visto en el taller y cómo lo uso aquí
| Visto en el taller | Cómo lo uso en este proyecto | Dónde |
|---|---|---|
| IA agéntica: modelo + herramientas + ciclo de decisión | El ciclo `responder()` decide cuándo usar una herramienta y repite hasta responder | `agent.py` |
| Modelo local con LM Studio (o proveedores como OpenAI/Anthropic) | Cliente OpenAI apuntando a `http://localhost:1234/v1`; cambiar de proveedor es cambiar variables de entorno | `agent.py` |
| RPC de Solana | `_rpc()` hace las llamadas JSON-RPC (`getBalance`, `getTokenAccountsByOwner`) | `tools.py` |
| Consultar saldos, precios y crear tokens | Herramientas `consultar_saldo_sol`, `consultar_insumo`, `precio_sol` y `proponer_token_insumo` (solo propone comandos) | `tools.py` |

## Del taller a la idea
En el taller vimos un agente que consulta el registro de ventas. Aquí lo llevo a mi área: en un laboratorio de biotecnología los insumos se agotan y se pierden. Si cada insumo es un token, el agente puede responder en lenguaje natural cuánto queda. La creación de tokens la dejo como propuesta de comandos para que una persona decida (permisos y liderazgo).

## Requisitos
- Python 3.9+
- [LM Studio](https://lmstudio.ai/) con un modelo cargado y el servidor local activo
- Una dirección pública de Solana Devnet (la del laboratorio)
- Solana CLI y `spl-token` (solo para crear los tokens de insumos)

## Paso a paso
1. **Instalar dependencias**
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Configurar el entorno**
   ```bash
   cp .env.example .env
   # edita LAB_WALLET, LLM_MODEL y (si hace falta) LLM_BASE_URL
   ```
3. **Registrar los insumos**
   ```bash
   cp inventario.example.json inventario.json
   # reemplaza cada <MINT_...> por la dirección real del token
   ```
4. **Iniciar el servidor local en LM Studio**
   ```bash
   # carga un modelo y activa el servidor local (puerto 1234 por defecto)
   ```
5. **Ejecutar el agente**
   ```bash
   python agent.py
   ```
6. **Probar consultas**
   ```bash
   # Ejemplos:
   # ¿Cuántos SOL tiene el laboratorio?
   # ¿Cuántas pipetas quedan?
   # Propón el token para 'guantes'
   ```

## Estructura
```
agent.py                  # ciclo del agente (modelo + herramientas)
tools.py                  # herramientas y su descripción para el modelo
inventario.example.json   # insumo -> mint
.env.example
requirements.txt
```

## Resultado
- Captura o demo: _agrega aquí tu captura_
- Transacciones o direcciones en el explorador (devnet): _agrega aquí los enlaces_
- Qué funcionó: _…_
- Qué sigue: Añadir una herramienta que registre consumos y un reporte semanal; luego, firmar transacciones con confirmación humana.

## Preguntas para revisar (taller ↔ proyecto)
- [ ] ¿Qué pasa si el modelo inventa una cantidad? ¿Dónde lo evito? (`SISTEMA` en agent.py)
- [ ] ¿Por qué `proponer_token_insumo` no ejecuta los comandos?
- [ ] ¿Qué cambiaría para usar OpenAI en lugar de LM Studio?
- [ ] Probado en Devnet de principio a fin

## Notas
- Solo Devnet: no uses claves ni fondos reales. Nunca subas tu `keypair` ni tu `.env` (están en `.gitignore`).
- Las versiones de paquetes y comandos se escribieron a partir del temario del taller; si algo cambió, revisa la guía y ajusta.
- Proyecto de aprendizaje: Python.
