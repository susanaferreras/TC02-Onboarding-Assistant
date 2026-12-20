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

def titulo(texto: str) -> None:
    print("\n" + "=" * 60)
    print(texto)
    print("=" * 60)


def imprimir_resultado(r: dict) -> None:
    print(f"[{r['status'].upper()}] {r['mensaje']}")
    data = r.get("data", {})
    if r["status"] == "error":
        for e in data.get("errores", []):
            print("  -", e)

    elif "checklist" in data:
        print(json.dumps(data["checklist"], ensure_ascii=False, indent=2))
        print(f"\n\n  docs_usados={data.get('docs_usados')}")

    elif "robustez" in data:
        vulnerable, seguro = data["robustez"]["vulnerable"], data["robustez"]["seguro"]

        print(f"\n---Robustez {data["robustez"]['id']} [{data["robustez"]['tipo']}]: {data["robustez"]['mensaje']}")
        print(f"\n    (resultado esperado): {data["robustez"]['esperado']}")
        print(f"\n    VULNERABLE - status: {vulnerable['status']} tokens: {vulnerable['tokens']}\n        {vulnerable['respuesta']}")
        print(f"\n        SEGURO - status: {seguro['status']} tokens: {seguro['tokens']}\n        {seguro['respuesta']}")

    else:
        print(data.get("respuesta", ""))
        print(f"  docs_usados={data.get('docs_usados')}")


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
        #print(f"  Filas: {len(filas)}")
        ruta_csv, ruta_md = guardar_resultados_benchmark(filas)

        print("Ruta CSV:", ruta_csv)
        print("Ruta .md:", ruta_md)


if __name__ == "__main__":
    main()
