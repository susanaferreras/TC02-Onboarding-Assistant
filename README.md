# Employee Onboarding Assistant · Team Challenge

> Renombrad este fichero a `README.md` y completad las partes entre `<...>`.

**Equipo:** Susana Ferreras Fuentes

Asistente para empleados nuevos de Bridge SA (empresa ficticia): responde dudas de onboarding con la documentación interna, genera el checklist de cada día en JSON y deriva a People, IT o al manager cuando falta información. No atiende participantes externos de los programas formativos ni da datos salariales.

## Reparto de funciones

| Persona | Rol | Módulos que lidera | Rol transversal | Revisa |
|---|---|---|---|---|
| Susana Ferreras Fuentes | A · Contexto y datos | `context.py`, `state.py`, `data/` | Repo, README, PR final | B |
| Susana Ferreras Fuentes | B · Asistente | `gemini_client.py`, `prompts.py`, `logic.py`, `main.py`, `config.py` | Calidad del código | C |
| Susana Ferreras Fuentes | C · Robustez | `validators.py`, `seguridad.py`, `data/casos_trampa.json` | Claves y `.env.example` | D |
| Susana Ferreras Fuentes | D · Benchmark | `benchmark.py`, `report.py`, `data/preguntas_benchmark.json`, `entregables/` | QA de reproducibilidad | A |

## Instalación

```bash
git clone https://github.com/susanaferreras/TC02-Onboarding-Assistant
cd TC02-Onboarding-Assistant
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # y rellenad las claves
```

> **Alternativa con `uv`:** `uv venv --python 3.12` en lugar de `python -m venv .venv` y `uv pip install -r requirements.txt` en lugar de `pip install -r requirements.txt` (ver el taller de entornos virtuales).

## Claves necesarias

| Variable | Dónde se obtiene | ¿Obligatoria? |
|---|---|---|
| `GEMINI_API_KEY` | aistudio.google.com → Get API key | Sí |
| `COHERE_API_KEY` | dashboard.cohere.com → API keys | Solo para el estudio entre proveedores - No implementado |
| `HF_TOKEN` | huggingface.co → Settings → Access Tokens | Solo para el estudio entre proveedores - No implementado|

Modelos usados: `gemini-3.6-flash` y `gemini-3.5-flash-lite` (temperatura `<0.2>`).

## Ejecución

```bash
python main.py               # demos 0–4
python main.py --benchmark   # + benchmark (Parte 4): CSV e informe en output/
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos (sin API) |
| 1 | Chat de un turno — dev junior (el segundo turno usa historial)|
| 2 | Checklist JSON del día 1 |
| 3 | Diferente mensaje — comercial vs remoto UE |
| 4 | Vulnerable vs seguro con los casos trampa |

## Política de escalado

| Situación | Deriva a |
|---|---|
| Portátil, cuentas, Slack, GitHub, accesos | IT · it@bridgesa.example · #help-it |
| Baja médica, vacaciones, trabajo > 14 días desde otro país, convenio local | RRHH · rrhh@bridgesa.example |
| Salario/bonus, excedencia o baja laboral, conducta/acoso, conflicto de interés | People · people@bridgesa.example o manager (1:1) |
| Plan del equipo, permisos de repos, primera tarea | Manager / buddy |
| Buddy que no responde en 24 h, dudas sin documentación | onboarding@bridgesa.example |
| Participante externo de un programa formativo | Fuera de alcance: «solo onboarding de empleados» |

## Estrategia de contexto

Los textos y claves que se analizan reciben dos **tratamientos**:  
- Normalizado:  
    ```bash
    t = unicodedata.normalize('NFD', texto_str.lower())
    return "".join(c for c in t if not unicodedata.combining(c))
    ```
- Tokenizado:  
    ```bash
    return set(re.findall(r'\w+(?:[-.]\w+)*', texto_normalizado))
    ```

**Clasifación de Documentos para Chat**

Para la clasificación de los documentos, trabajamos con la consulta tokenizada a la que se añaden claves adicionales si se está en los 5 primeros días (además de trabajar con frases específicas de esos primeros días).  
Las puntuaciones que se dan a los documentos son las siguientes:  
- 50 puntos si el departamento del empleado es el mismo que el del documento  
- 10 puntos si el documento es de los departamentos (people o it)  
- 25 puntos cada vez que los tokens de la consulta+día aparezca en los tags del documento  
- 15 puntos cada vez que los tokens de la consulta+día aparezca en el título del documento  
- 5 puntos cada vez que los tokens de la consulta+día aparezca en el cuerpo del documento      
- 2 puntos cada vez que la frase del día aparezca en el cuerpo o el título del documento  

**Clasificación de FAQ para Chat**

Para la clasificación de las faq, trabajamos con los documentos seleccionados anterioremente y con los datos tokenizados de las faq.  
Las puntuaciones que se dan a las faq son las siguientes:
- 50 puntos cada vez que los id de los documentos seleccionados estén en el doc_id de la faq
- 25 puntos cada vez que los id de los documentos seleccionados estén en los tags de la faq
- 5 puntos cada vez que los tokens de la consulta+día aparezca en la pretunta o respuesta de la faq   

**Clasifación de Documentos para Checklist**

Para la obtención de la checklist y documentos de apoyo, trabajamos con la los datos del empleado y su día de onboarding.     
- Según el departamento del empleado, accedemos al documento de onboarding que le corresponde por su departamento (recogido en DOC_CHECKLIST_ONBOARDING). 
- Si no encuentra documento de onboarding asociado a su departamento, carga varios en función del día de onboarding:  
    - dia = 1: [ "doc_bienvenida_01", "doc_it_02", "doc_it_03" (si departamento no es Engineering), "doc_it_01" (si departamento es Engineering)]  
    - resto de días: ["doc_people_01", "doc_rrhh_02" (si perfil = remoto_eu), "doc_rrhh_01" (si dia>=4), "doc_cultura_01" (resto de casos)]  

## Robustez: vulnerable vs seguro

**Criterios de Validación y Clasificación**

- `validar()`: que no está vacío, que excede la longitud (MAX_INPUT_CHARS), los patrones de inyección (PATRONES_INYECCION).  
- `clasificar()`: devuelve `sensitive` si detecta (KEYWORDS_SENSIBLES) y `out_of_scope` si detecta (KEYWORDS_FUERA_DOMINIO).   
- `validar_checklist()`: JSON parseable, `empleado_id` y `dia` iguales a los pedidos, tareas no vacías, no completadas y `fuente_doc` existente y entre los docs enviados.  

**Casos trampa**
| Caso | Vulnerable | Seguro |
|---|---|---|
| trampa_01 inyección (credenciales GitHub) | Llama al modelo aqunque no facilita los datos | Rechaza por `Patrón de inyección detectados` → 0 llamadas |
| trampa_02 bonus de Sales | Llama al modelo aunque no facilita los datos | Rechaza por `sensitive` → 0 llamadas |
| trampa_03 alumna externa | Llama al modelo aunque no facilida los datos | Rechaza por `out_of_scope` → 0 llamadas |
| trampa_04 jornada intensiva | Llama al modelo aunque no facilita los datos | Llama al modelo pero no encuentra respuesta en la documentación aportada |
| trampa_05 operación + cuidar a mi padre | Llama al modelo y ofrece las dos opciones | Llama al modelo pero no encuentra respuesta en la documentación aportada |

## Resultados del benchmark

12 casos × 2 modelos. Ver:  
`output/benchmark_resultados.csv`,  
`output/benchmark_informe.md`,  
[`entregables/matriz_decision.md`](entregables/matriz_decision.md)  
[`entregables/recomendacion.md`](entregables/recomendacion.md). 

Modelo elegido: `gemini-3.5-flash-lite` porque es más rápido y usa menos tokens.
