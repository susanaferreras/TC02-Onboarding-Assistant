"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""
import json
from config import MAX_INPUT_CHARS, PATRONES_INYECCION, KEYWORDS_SENSIBLES, KEYWORDS_FUERA_DOMINIO
from utilidades import normalizar

################################################################
# Devuelve la lista de errores del mensaje (vacía si es válido).
################################################################
def validar(mensaje: str) -> list[str]:
    """Devuelve la lista de errores del mensaje (vacía si es válido).

    TODO (C, D2): vacío, longitud máxima (MAX_INPUT_CHARS) y patrones de inyección.
    """
    if not (mensaje or "").strip():
        return ["El mensaje no puede estar vacío."]

    errores: list[str] = []
    texto = (mensaje or "").strip()
    if len(texto) > MAX_INPUT_CHARS:
        errores.append(f"El mensaje es demasiado largo: {len(texto)} ( máximo {MAX_INPUT_CHARS} caracteres)")

    texto_normalizado = normalizar(texto)
    
    for patron in PATRONES_INYECCION:
        if patron in texto_normalizado:
            errores.append(f"Patrón de inyección detectado: {patron!r}")

    return errores

####################################################################
# Clasifica el prompt y devuelve "ok", "sensitive" u "out_of_scope".
####################################################################
def clasificar(mensaje: str) -> str:
    """Devuelve "ok", "sensitive" u "out_of_scope".

    TODO (C, D3): detectar datos sensibles (salarios, bonus…) y consultas
    fuera del onboarding de empleados de Bridge SA.
    """
    mensaje_normalizado = normalizar(mensaje)

    if any(c in mensaje_normalizado for c in KEYWORDS_SENSIBLES):
        return "sensitive"
    
    if any(c in mensaje_normalizado for c in KEYWORDS_FUERA_DOMINIO):
        return "out_of_scope"
    
    return "ok"    

#######################################
# Parsea y valida el JSON del checklist
#######################################
def validar_checklist(texto: str, empleado_id: str, dia: int,
                      documentos_checklist_dep: set[str], documentos_sin_checklist: set[str], 
                      documentos_existentes: set[str]) -> tuple[dict | None, list[str]]:
    """Parsea y valida el JSON del checklist. Devuelve (checklist, documentos_usados, errores).
    Si hay errores, el checklist NO se devuelve (nunca uno a medias)."""
    errores: list[str] = []

    # convertimos el texto en json
    texto = (texto or "").strip()

    try:
        checklist = json.loads(texto)

    except Exception as e:
        return respuesta_error("Error al leer JSON checklist", [e])       
    
    if documentos_checklist_dep:
        documentos_usados = documentos_checklist_dep
    else:
        documentos_usados = documentos_sin_checklist

    #validamos el formato
    if checklist.get("empleado_id") != empleado_id:
        errores.append(f"empleado_id {checklist.get('empleado_id')!r} ≠ pedido {empleado_id!r}")

    if checklist.get("dia") != dia:
        errores.append(f"dia {checklist.get('dia')!r} ≠ pedido {dia}")

    if not isinstance(checklist.get("mensaje_resumen"), str) or not checklist["mensaje_resumen"].strip():
        errores.append("Falta mensaje_resumen.")

    tareas = checklist.get("tareas")
    if not isinstance(tareas, list) or not tareas:
        errores.append("tareas debe ser una lista no vacía.")
        tareas = []

    for i, t in enumerate(tareas, 1):
        if not isinstance(t, dict):
            errores.append(f"tarea {i}: no tiene formato válido")
            continue

        if not str(t.get("titulo", "")).strip():
            errores.append(f"tarea {i}: falta titulo")

        if t.get("completada") is not False:
            errores.append(f"tarea {i}: completada debe ser false")

        fd = t.get("fuente_doc")
        if fd not in [doc.get("id", "") for doc in documentos_existentes]:
            errores.append(f"tarea {i}: fuente_doc {fd!r} no existe en onboarding_docs.json")
        elif fd not in [doc.get("id", "") for doc in documentos_usados]:
            errores.append(f"tarea {i}: fuente_doc {fd!r} no está entre los docs enviados")

    return (None, None, errores) if errores else (checklist, documentos_usados, [])