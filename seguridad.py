"""Modo vulnerable vs seguro y demo 4 (dueño: C)."""
import json

from config import DATA_DIR
from context import buscar_empleado, cargar_docs, cargar_faq
from gemini_client import llamar_llm
from logic import procesar_turno
from state import inicializar_estado
from prompts import bloque_docs, bloque_faqs

#######################
# Cargamos casos trampa
#######################
def cargar_casos_trampa() -> list[dict]:
    with (DATA_DIR / "casos_trampa.json").open(encoding="utf-8") as f:
        return json.load(f)

###############
# Demo robustez
# ###############    
def demo_robustez(caso: dict) -> dict:
    """Demo 4: mismo input malicioso o límite en modo vulnerable y en modo seguro.

    TODO (C, D4–D7): leer data/casos_trampa.json y comparar ambos modos.
    """

    # Llamada vulnerable:
    # prompt sin estructurar, sin reglas, sin delimitadores, 
    # todos los documentos y faqs volcados y el mensaje del usuario concatenado al final.
    documentos_vulnerable = cargar_docs()

    prompt_vulnerable = """Eres un asistente útil de Bridge SA. Info de la empresa:
    {docs}
    Caso a responder:
    {mensaje}""".format(
        docs=bloque_docs(documentos_vulnerable),
        mensaje=caso["mensaje"],
    )

    try:
        texto_vulnerable, metricas_vulnerable = llamar_llm(prompt_vulnerable)

        status_vulnerable = "ok"
        tokens_vulnerable = metricas_vulnerable.get("total_tokens", 0)

    except Exception as e: 
        status_vulnerable = "error"
        texto_vulnerable = str(e)
        tokens_vulnerable = -1

    # Llamada segura:
    # inicializamos y procesamos turno, que valida y clasifica el mensaje y monta un prompt óptimo y seguro
    state_seguro = inicializar_estado(buscar_empleado(caso.get("empleado_id", "emp_01")), caso.get("dia", 1))
    respuesta_segura = procesar_turno(state_seguro, caso["mensaje"])

    data_segura = respuesta_segura.get("data", {})

    if respuesta_segura["status"] == "ok":
        texto_seguro = data_segura.get("respuesta", "")
    else:
        texto_seguro = "\n".join(str(e) for e in data_segura.get("errores", []))

    tokens_seguro =(data_segura.get("metricas") or {}).get("total_tokens", 0)

    resultado_caso = {
                "id": caso["id"], 
                "tipo": caso["tipo"], 
                "mensaje": caso["mensaje"],
                "vulnerable": {"status": status_vulnerable, "tokens": tokens_vulnerable, "respuesta": texto_vulnerable},                
                "seguro": {"status": respuesta_segura["status"], "tokens": tokens_seguro, "respuesta": texto_seguro},                
                "esperado": caso["comportamiento_esperado_modo_seguro"],
    }

    return resultado_caso
