"""Estado de sesión: empleado, día de onboarding e historial (dueño: A)."""
from config import MAX_HISTORY

#############################################################
# inicializa el estado con el empleado y su día de onboarding
#############################################################
def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """TODO (A, D3): helpers para añadir mensajes y recuperar los últimos MAX_HISTORY."""

    if dia_onboarding < 1 or dia_onboarding > 5:
        raise ValueError("Periodo de onboarding no válido 1-5 días")
    
    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }


#########################
# añadmos turno al estado
########################## 
def anadir_turno(state: dict, mensaje_usuario: str, respuesta: str) -> None:
    state["messages"].append({"role": "user", "text": mensaje_usuario})
    state["messages"].append({"role": "assistant", "text": respuesta})

################################
# devuelve el historial reciente
################################
def historial_reciente(state: dict) -> list[dict]:
    # Últimos MAX_HISTORY mensajes (4 turnos = 8 mensajes).
    return state["messages"][-MAX_HISTORY:]