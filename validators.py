"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""
from config import MAX_INPUT_CHARS, PATRONES_INYECCION, KEYWORDS_SENSIBLES, KEYWORDS_FUERA_DOMINIO
from utilidades import normalizar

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
