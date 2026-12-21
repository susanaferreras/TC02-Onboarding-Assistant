"""Orquestación: turno de chat y checklist (dueño: B).

STUB del día 1: el flujo completo ya funciona con los stubs de los demás
módulos. Mantened las firmas de procesar_turno y generar_checklist.
"""
from config import MODEL
from context import seleccionar_contexto, seleccionar_contexto_checklist
from gemini_client import llamar_llm
from validators import clasificar, validar, validar_checklist
from state import anadir_turno, historial_reciente
from prompts import construir_prompt, construir_prompt_checklist

####################
# saca mensaje de ok
####################
def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}

######################
# saca menaje de error
######################
def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}

############################
# Procesa el turno del chat
############################
def procesar_turno(state: dict, mensaje: str, model: str = MODEL) -> dict:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo.

    TODO (B, D3): prompt con <empleado>, <docs>, <historial> y <pregunta>,
    tono según el perfil y día de onboarding; historial acotado a 4 turnos.
    """
    errores = validar(mensaje)
    if errores:
        return respuesta_error("Input rechazado", errores)

    categoria = clasificar(mensaje)
    if categoria != "ok":
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": f"Rechazado sin llamar al modelo por: {categoria}",
                "docs_usados": [],
                "metricas": None,
            },
        )

    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    docs, faqs = seleccionar_contexto(mensaje, empleado, dia)
    historial = historial_reciente(state)

    #prompt = f"TODO: prompt real con {len(docs)} docs y {len(faq)} FAQ\n\n{mensaje}"
    prompt = construir_prompt(empleado, dia, docs, faqs, historial, mensaje)

    try:
        texto, metricas = llamar_llm(prompt, model = model)

    except Exception as e: 
        return respuesta_error("Error al llamar al modelo", [e])

    anadir_turno(state, mensaje, texto)

    return respuesta_ok("Turno completado", {
        "respuesta": texto,
        "docs_usados": [d["id"] for d in docs],
        "faq_usadas": [f["id"] for f in faqs],
        "metricas": metricas, "categoria": "ok", "llamo_modelo": True,
    })

######################################
# genera la checklist del empleado/día
######################################
def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1–5).

    TODO (B, D4): pedir el JSON al modelo (json_mode=True), parsearlo y validarlo.
    STUB: checklist fijo con el formato del enunciado.
    """
    """
    checklist = {
        "empleado_id": empleado.get("id"),
        "dia": dia,
        "tareas": [
            {
                "id": "t01",
                "titulo": "[stub] Unirse a los canales obligatorios de Slack",
                "completada": False,
                "fuente_doc": "doc_it_02",
            }
        ],
        "mensaje_resumen": "[stub] Checklist de prueba",
    }
    """

    # Seleccionamos el contexto del checklist
    if not 1 <= int(dia) <= 5:
        return respuesta_error("Día fuera de rango", [f"dia={dia}: debe estar entre 1 y 5"])
    
    documentos_checklist_dep, documentos_sin_checklist, documentos_todos = seleccionar_contexto_checklist(empleado, dia)

    # Construimos el prompt del checklist
    prompt = construir_prompt_checklist(empleado, dia, documentos_checklist_dep, documentos_sin_checklist)

    try:
        texto, metricas = llamar_llm(prompt, json_mode=True)

    except Exception as e:  
        return respuesta_error("Error al llamar al modelo", [e])        

    # Validamos el checklist recibido
    checklist, documentos_usados, errores = validar_checklist(texto, empleado["id"], dia, 
                                                              documentos_checklist_dep, documentos_sin_checklist,
                                                              documentos_todos)
    if errores:
        return respuesta_error("Checklist inválido: no se devuelve", errores)
    
    return respuesta_ok("Checklist generado y validado",
                        {"checklist": checklist, 
                         "docs_usados": sorted(doc["id"] for doc in documentos_usados), 
                         "metricas": metricas})
