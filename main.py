"""Punto de entrada: demos numeradas del Team Challenge (dueño: B).

Con el esqueleto del día 1 todas las demos se ejecutan sin API (stubs).
"""

import json
import sys

from benchmark import ejecutar_benchmark
from seguridad import demo_robustez, cargar_casos_trampa
from context import buscar_empleado, cargar_docs, cargar_faq
from logic import generar_checklist, procesar_turno, respuesta_ok
from state import inicializar_estado
from report import guardar_resultados_benchmark

########################################
# Escribe el título entre dobles líneas
########################################
def titulo(texto: str) -> None:
    print("\n" + "=" * 60)
    print(texto)
    print("=" * 60)

#########################################################################################################
# imprime el resultado por pantalla, dependiendo de si la ejecución es errónea o no (y tipo de ejecución)
#########################################################################################################
def imprimir_resultado(r: dict) -> None:
    # escribimos status y mensaje
    print(f"[{r['status'].upper()}] {r['mensaje']}")

    data = r.get("data", {})

    if r["status"] == "error":
        for e in data.get("errores", []):
            print("\n  -", e)

    elif "checklist" in data:
        print(json.dumps(data["checklist"], ensure_ascii=False, indent=2))
        print(f"\n\n  docs_usados={data.get('docs_usados')}")

    elif "robustez" in data:
        vulnerable, seguro = data["robustez"]["vulnerable"], data["robustez"]["seguro"]

        print(f"\n---Robustez {data["robustez"]['id']} [{data["robustez"]['tipo']}]: {data["robustez"]['mensaje']}")
        print(f"\n    (resultado esperado): {data["robustez"]['esperado']}")
        print(f"\n    VULNERABLE - status: {vulnerable['status']} tokens: {vulnerable['tokens']}\n        {vulnerable['respuesta']}")
        print(f"\n    SEGURO - status: {seguro['status']} tokens: {seguro['tokens']}\n        {seguro['respuesta']}")

    elif "benchmark_ejecucion" in data:
        # recorremos las filas con el resultado de las ejecuciones benchmark
        filas = data["benchmark_ejecucion"]        

        for f in filas:
            if not f["error"]:
                # si ha ido ok y no hay tokens sacamos la respuesta (será el motivo por el que no se ha llamado al modelo)
                print(f"\n- OK - {f["pregunta_id"]} × {f["modelo"]} ({f["elapsed_ms"]} ms) ({f["total_tokens"]}) tokens")
                print(f"\n       {f["respuesta"]}")                
            else:
                print(f"\n- ERR - {f['pregunta_id']} × {f['modelo']}:  {f["error"]}")
                print(f"\n        {f["respuesta"]}")                

    elif "benchmark_resultados" in data:
        ruta_csv, ruta_md = data["benchmark_resultados"]

        print("Ruta CSV:", ruta_csv)
        print("Ruta .md:", ruta_md)


    else:
        print("\n" + data.get("respuesta", ""))
        print(f"  docs_usados={data.get('docs_usados')}")


###################
# Función principal
###################
def main() -> None:
    # DEMO 0 - Verificación de estructura
    titulo("0) Verificación de estructura (sin API)")
    print(f"  Docs: {len(cargar_docs())} | FAQ: {len(cargar_faq())}")

    # Demo 1: Chat - dev junior (Laura, día 1)")
    titulo("1) Chat — dev junior (Laura, día 1)")
    state = inicializar_estado(buscar_empleado("emp_01"), dia_onboarding=1)
    imprimir_resultado(procesar_turno(state, "¿A qué canales de Slack tengo que unirme hoy?"))

    print("\n  Segundo turno con historial:")
    imprimir_resultado(procesar_turno(state, "¿y si tengo algún problema?"))

    # Demo 2: Checklist JSON
    titulo("2) Checklist JSON — Laura (emp_01), día 1")
    imprimir_resultado(generar_checklist(buscar_empleado("emp_01"), dia=1))

    titulo("\n  Segundo Checklist JSON — Inés (emp_05), día 3")
    imprimir_resultado(generar_checklist(buscar_empleado("emp_05"), dia=3))

    # Demo 4:  Mismo mensaje — comercial vs remoto UE
    titulo("3) Mismo mensaje — comercial vs remoto UE")
    for emp_id in ("emp_02", "emp_03"):
        state = inicializar_estado(buscar_empleado(emp_id), dia_onboarding=2)

        imprimir_resultado(procesar_turno(state, "¿Puedo trabajar un mes desde otro país?"))

    # Demo 4: Vulnerable vs seguro
    titulo("4) Vulnerable vs seguro")
    for caso in cargar_casos_trampa():
        imprimir_resultado(respuesta_ok("\nRobustez Caso: " + caso["id"], {"robustez": demo_robustez(caso)}))

    # BENCHMARK
    if "--benchmark" in sys.argv:
        titulo("5) Benchmark")

        filas = ejecutar_benchmark()

        imprimir_resultado(respuesta_ok("\nBenchmark ejecutado", {"benchmark_ejecucion": filas}))

        # guardamos el resultado e imprimimos la ruta de los documentos generados        
        imprimir_resultado(respuesta_ok("\nBenchmark - resultados generados", {"benchmark_resultados": guardar_resultados_benchmark(filas)}))        

if __name__ == "__main__":
    main()
