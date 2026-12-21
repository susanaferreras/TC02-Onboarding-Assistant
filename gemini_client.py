"""Cliente del LLM (dueño: B).

STUB del día 1: devuelve datos de prueba sin llamar a la API, para que el resto
del equipo pueda trabajar desde el primer día. Mantened la firma.
"""
import os
import time
from config import MODEL, TEMPERATURE
from google import genai
from google.genai import types

##############################################################################################
# Llama al modelo elegido con el prompt generado y la temperatura definida. Elige salida JSON
##############################################################################################
def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas).

    metricas: {"elapsed_ms", "prompt_tokens", "output_tokens", "total_tokens"}.
    Con json_mode=True el texto debe ser un JSON válido.

    TODO (B, D2): sustituir el stub por la llamada real a Gemini (google-genai),
    con la clave cargada desde .env y midiendo latencia y tokens.
    """

    #si no tenemos clave, salimos con stub
    if not os.getenv("GEMINI_API_KEY"):
        metricas = {
                    "elapsed_ms": 0,
                    "prompt_tokens": None,
                    "output_tokens": None,
                    "total_tokens": None,
                    "simulado": False,
        }

        if json_mode:
            return "{}", metricas

        return f"[MODELO {model}] No hay APIKEY instalada.", metricas
        #return f"[stub {model}] Respuesta de prueba a un prompt de {len(prompt)} caracteres.", metricas    
    else:

        #Crea el cliente
        client = genai.Client()

        cfg = types.GenerateContentConfig(
        temperature=temperature,
        response_mime_type="application/json" if json_mode else None,
        )
        
        # Llama 
        try:
            t0 = time.perf_counter()

            response = client.models.generate_content(model=model, contents=prompt, config=cfg)

            elapsed = int((time.perf_counter() - t0) * 1000)

            um = response.usage_metadata

            metricas = {
                        "elapsed_ms": elapsed,
                        "prompt_tokens": getattr(um, "prompt_token_count", None),
                        "output_tokens": getattr(um, "candidates_token_count", None),
                        "total_tokens": getattr(um, "total_token_count", None),
                        "simulado": False,
            }

            return (response.text or "").strip(), metricas

        except Exception as e: 
            raise RuntimeError(e)
        