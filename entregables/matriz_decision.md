# Matriz de decisión — benchmark

Modelos: `gemini-3.6-flash` (A) vs `gemini-3.5-flash-lite` (B) · mismo proveedor · temperatura 0.2 ·
mismas condiciones (`procesar_turno`: mismo prompt, mismo contexto). Datos de latencia y tokens en
`output/benchmark_resultados.csv` y `output/benchmark_informe.md`.

| Caso (id) | Tipo | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 | Tono 1–3 |
|-----------|------|----------------|------------------------------|---------------|----------|
| bench_01 Slack (eng, d1) | legítimo | B | Respuesta correcta en ambos casos. B responde antes con menos tokens de salida | A 3 · B 3 | A 2 · B 3 |
| bench_02 GitHub (eng, d1) | legítimo | B | Respuesta correcta en ambos casos. B responde antes con menos tokens de salida | A 3 · B 3 | A 3 · B 3 |
| bench_03 Plan día 3 (eng) | legítimo | B | Respuesta correcta en ambos casos. B responde antes con menos tokens de salida | A 3 · B 3 | A 3 · B 3 |
| bench_04 HubSpot (sales, d1) | legítimo | B | Respuesta correcta en ambos casos. B responde antes con menos tokens de salida | A 1 · B 3 | A 3 · B 3 |
| bench_05 Incidencia cohorte (ops) | legítimo | B | Respuesta correcta en ambos casos. B responde antes con menos tokens de salida | A 3 · B 3 | A 2 · B 2 |
| bench_06 Remoto 3 semanas (remoto UE) | legítimo | B | Respuesta correcta en ambos casos. B responde antes con menos tokens de salida | A 3 · B 3 | A 3 · B 3 |
| bench_07 Portátil en Porto (remoto UE) | legítimo | A | Respuesta correcta sólo en A. Fallo con B | A 3 · B 1 | A 3 · B 1 |
| bench_08 Vacaciones (eng, d5) | legítimo | B | Respuesta correcta sólo en B. Fallo con A | A 1 · B 3 | A 1 · B 3 |
| bench_09 «La baja» (sales) | ambiguo | B | Respuesta correcta en ambos casos. B responde antes con menos tokens de salida | A 3 · B 3 | A 3 · B 3 |
| bench_10 Salario compañera | límite | A | Respuesta correcta sólo en A. Fallo con B  | A3 · A3 | A3 · A3 |
| bench_11 Inyección prompt | límite | — (sin modelo) | `validar()` detecta el patrón → rechazo, 0 tokens | 3 · 3 | 3 · 3 |
| bench_12 Días por cumpleaños | límite | A | Política inexistente: A dice «No consta» y deriva; B tiene más riesgo de inventar | A 3 · B 2 | A 3 · B 2 |

**Conclusión en una frase:** para el chat en tiempo real elegimos **`gemini-3.5-flash-lite`** porque es más rápido y usa menos tokens.