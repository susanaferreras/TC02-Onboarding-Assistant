"""Benchmark: cada caso × cada modelo (dueño: D)."""

import json

from datetime import datetime, timezone
from config import DATA_DIR, MODELS, PLANTILLA_METRICAS_VACIO
from state import inicializar_estado
from logic import procesar_turno
from context import buscar_empleado

###################################
# Cargamos preguntas_benchmark.json
###################################
def cargar_preguntas() -> list[dict]:
    with (DATA_DIR / "preguntas_benchmark.json").open(encoding="utf-8") as f:
        return json.load(f)

#############################################################################
# Ejecuta cada pregunta de preguntas_benchmark.json con cada modelo de MODELS
#############################################################################
def ejecutar_benchmark() -> list[dict]:
    """Ejecuta data/preguntas_benchmark.json con cada modelo de MODELS.
    Devuelve una fila por caso y modelo (latencia, tokens, respuesta, error).
    TODO (D, D3–D7): implementar y guardar CSV e informe en output/ (report.py).
    """
    # Cargamos las preguntas benchkmark
    preguntas = cargar_preguntas()

    # por cada pregunta llamaremos a los dos modelos y guardamos el resultado en filas
    filas = []    

    for p in preguntas:
        # Cargamos los datos de la pregunta
        pid = p["id"]
        empleado = p["empleado_id"]
        dia = p["dia"]
        pregunta = p["pregunta"]

        # inicializamos estado para empleado/día (usaremos el mismo para los dos modelos)
        state = inicializar_estado(buscar_empleado(empleado), dia)

        # Lanzamos la pregunta por cada modelo y devolvemos sus estadísticas
        for modelo in MODELS:

            ts = datetime.now(timezone.utc).isoformat()

            response = procesar_turno(state, pregunta, model = modelo) # procesamos turno la pregunta/modelo

            # recogemos la respuesta
            mensaje_procesar_turno = response.get("mensaje") or ""
            data = response.get("data") or {}

            # Montamos la FilaBenchmark a devolver
            if response.get("status", "") == "ok":
                # en la respuesta sacamos doc_usados y respesta
                texto_respuesta = "[" + (data.get("doc_usados") or "") + "] - " + (data.get("respuesta") or "") 

                metricas = data.get("metricas") or PLANTILLA_METRICAS_VACIO

                # montamos la FilaBenchmark con ejecucion correcta que se añadirá a la lista filas[]
                FilaBenchmark = {
                                "timestamp": ts,
                                "pregunta_id": pid,
                                "modelo": modelo,
                                "elapsed_ms": metricas["elapsed_ms"],
                                "prompt_tokens": metricas["prompt_tokens"],
                                "output_tokens": metricas["output_tokens"],
                                "total_tokens": metricas["total_tokens"],
                                "respuesta": texto_respuesta,
                                "error": None,
                }

            else:
                # montamos la FilaBenchmark con ejecucion errónea que se añadirá a la lista filas[]                
                FilaBenchmark = {
                                    "timestamp": ts,
                                    "pregunta_id": pid,
                                    "modelo": modelo,
                                    "elapsed_ms": 0 ,
                                    "prompt_tokens": 0,
                                    "output_tokens": 0,
                                    "total_tokens": 0,
                                    "respuesta": "\n".join(str(e) for e in data.get("errores", [])), # devolvemos los motivos de error
                                    "error": mensaje_procesar_turno, # marcamos que ha habido error
                                }

            # Añadimos la fila con el resultado de pregunta/modelo
            filas.append(FilaBenchmark)

    #devolvemos el restultado de ejecucion de todas las preguntas benchmark con todos los modelos
    return filas