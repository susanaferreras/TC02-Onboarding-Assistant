"""Benchmark: cada caso × cada modelo (dueño: D)."""


import json

from datetime import datetime, timezone
from config import DATA_DIR, MODELS, TEMPERATURE
from gemini_client import llamar_llm

def cargar_preguntas() -> list[dict]:
    with (DATA_DIR / "preguntas_benchmark.json").open(encoding="utf-8") as f:
        return json.load(f)

def ejecutar_benchmark() -> list[dict]:
    """Ejecuta data/preguntas_benchmark.json con cada modelo de MODELS.

    Devuelve una fila por caso y modelo (latencia, tokens, respuesta, error).
    TODO (D, D3–D7): implementar y guardar CSV e informe en output/ (report.py).
    """
    #print("  [stub] Benchmark pendiente: data/preguntas_benchmark.json × MODELS")

    preguntas = cargar_preguntas()

    filas = []

    for p in preguntas:

        # Cargamos los datos de la pregunta
        pid = p["id"]
        prompt = p["prompt"]

        # Lanzamos la pregunta por cada modelo y devolvemos sus estadísticas
        for modelo in MODELS:
            ts = datetime.now(timezone.utc).isoformat()

            try:
                texto, metricas = llamar_llm(prompt, model=modelo, temperature=TEMPERATURE, json_mode = True)

                FilaBenchmark = {
                                "timestamp": ts,
                                "pregunta_id": pid,
                                "modelo": modelo,
                                "elapsed_ms": metricas["elapsed_ms"] ,
                                "prompt_tokens": metricas["prompt_tokens"],
                                "output_tokens": metricas["output_tokens"],
                                "total_tokens": metricas["total_tokens"],
                                "respuesta": texto,
                                "error": None,
                }

                filas.append(FilaBenchmark)

                print(f"OK  {pid} × {modelo} ({metricas["elapsed_ms"]} ms)")

            except Exception as exc:  
                FilaBenchmark = {
                                    "timestamp": ts,
                                    "pregunta_id": pid,
                                    "modelo": modelo,
                                    "elapsed_ms": 0 ,
                                    "prompt_tokens": None,
                                    "output_tokens": None,
                                    "total_tokens": None,
                                    "respuesta": "",
                                    "error": str(exc),
                                }

                filas.append(FilaBenchmark)

                print(f"ERR {pid} × {modelo}: {exc}")

    return filas