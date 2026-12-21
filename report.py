"""CSV e informe del benchmark en output/ (dueño: D)."""

import csv
from collections import defaultdict
from datetime import datetime, timezone
from statistics import mean
from pathlib import Path
from config import OUTPUT_DIR, MODELS, TEMPERATURE

#######################
# devuelfe fecha y hora
#######################
def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

################################
# devuelve las medias por modelo
################################
def medias_por_modelo(filas: list[dict]) -> dict[str, dict[str, float]]:
    ok = [f for f in filas if not f["error"]]
    lat: dict[str, list[int]] = defaultdict(list)
    promt_tok: dict[str, list[int]] = defaultdict(list)
    out_tok: dict[str, list[int]] = defaultdict(list)
    tot_tok: dict[str, list[int]] = defaultdict(list)        

    for f in ok:
        lat[f["modelo"]].append(f["elapsed_ms"])
        if f["output_tokens"] is not None:
            out_tok[f["modelo"]].append(f["output_tokens"])

    resumen: dict[str, dict[str, float]] = {}

    for modelo in MODELS:
        resumen[modelo] = {
            "runs_ok": float(len(lat.get(modelo, []))),
            "elapsed_ms_media": mean(lat[modelo]) if lat.get(modelo) else 0.0,
            "prompt_tokens_media": mean(promt_tok[modelo]) if promt_tok.get(modelo) else 0.0,            
            "output_tokens_media": mean(out_tok[modelo]) if out_tok.get(modelo) else 0.0,
            "total_tokens_media": mean(tot_tok[modelo]) if tot_tok.get(modelo) else 0.0,            
        }
    return resumen

###############################
# Genera "benchmark_informe.md"
###############################
def generar_reporte_md(filas: list[dict], csv_path: str) -> str:
    OUTPUT_DIR.mkdir(exist_ok=True)

    path = OUTPUT_DIR / f"benchmark_informe_{_stamp()}.md"

    # Calculamos las medias para poner primero el resumen
    medias = medias_por_modelo(filas)

    errores = [f for f in filas if f["error"]]

    lineas = [
        "# Informe de benchmark — Employee Onboarding Assistant",
        "",
        f"- Generado: {datetime.now(timezone.utc).isoformat()}",
        f"- Temperatura: {TEMPERATURE}",
        f"- Modelos: {', '.join(MODELS)}",
        f"- CSV: `{csv_path.name}`",
        "",
        "## Latencia media (ms)",
        "",
        "| Modelo | Runs OK | ms media | promt tokens media | out tokens media | total tokens media |",
        "|--------|---------|----------|--------------------|------------------|--------------------|",
    ]

    for modelo in MODELS:
        m = medias[modelo]
        lineas.append(
            f"| {modelo} | {int(m['runs_ok'])} | {m['elapsed_ms_media']:.0f} "
            f"| {m['prompt_tokens_media']:.1f} |{m['output_tokens_media']:.1f} |{m['total_tokens_media']:.1f} |"
        )
    
    # Ponemos el bloque de errores
    lineas.extend(["", "## Errores", ""])

    if errores:
        for e in errores:
            lineas.append(f"- `{e["pregunta_id"]}` × `{e["modelo"]}`: {e["error"]}")
            lineas.append(f"   {e["respuesta"]}")            
    else:
        lineas.append("Ninguno.")


    # Añadimos las respuestas
    lineas += ["", "## Respuestas por caso", ""]

    for f in filas:
        if f["error"]:
            resp = "[ERROR] - " + (f["error"] or "").replace("\n", " ")
        else:
            resp = "[OK] - " + (f["respuesta"] or "").replace("\n", " ")

        lineas.append(f"- **{f['pregunta_id']}** · `{f['modelo']}` · {f['elapsed_ms']} ms · {f['total_tokens']} tokens")
        lineas.append(f"  {resp[:1000]}")        

    path.write_text("\n".join(lineas), encoding="utf-8")

    return path

#########################################
# Guarda los resultados benchmark en csv
#########################################
def guardar_csv(filas: list[dict]) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"benchmark_resultados_{_stamp()}.csv"
    if not filas:
        path.write_text("", encoding="utf-8")
        return path

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        writer.writeheader()
        for fila in filas:
            writer.writerow(fila)
    return path

########################################################
# guarda .csv con las FILA_BENCHMARK y genera informe.md
######################################################### 
def guardar_resultados_benchmark(filas: list[dict]) -> tuple[str, str]:

    if not filas:
        return str(csv_path), str(md_path)

    csv_path = guardar_csv(filas)

    md_path = generar_reporte_md(filas, csv_path)

    return str(csv_path), str(md_path)
