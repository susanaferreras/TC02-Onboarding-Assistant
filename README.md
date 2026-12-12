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
| `COHERE_API_KEY` | dashboard.cohere.com → API keys | Solo para el estudio entre proveedores |
| `HF_TOKEN` | huggingface.co → Settings → Access Tokens | Solo para el estudio entre proveedores |

Modelos usados: `<modelo del chat>` y `<modelo alternativo>` (temperatura `<0.2>`).

## Ejecución

```bash
python main.py               # demos 0–4
python main.py --benchmark   # + benchmark (Parte 4): CSV e informe en output/
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos (sin API) |
| 1 | Chat de un turno — dev junior |
| 2 | Checklist JSON del día 1 |
| 3 | Mismo mensaje — comercial vs remoto UE |
| 4 | Vulnerable vs seguro con los casos trampa |

## Política de escalado

<Cuándo deriva el asistente a People, a IT, al manager/buddy o a onboarding@bridgesa.example (Parte 1).>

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

**Clasifación de Documentos**

Para la clasificación de los documentos, trabajamos con la consulta tokenizada a la que se añaden claves adicionales si se está en los 5 primeros días (además de trabajar con frases específicas de esos primeros días).  
Las puntuaciones que se dan a los documentos son las siguientes:  
- 50 puntos si el departamento del empleado es el mismo que el del documento  
- 10 puntos si el documento es de los departamentos (people o it)  
- 25 puntos cada vez que los tokens de la consulta+día aparezca en los tags del documento  
- 15 puntos cada vez que los tokens de la consulta+día aparezca en el título del documento  
- 5 puntos cada vez que los tokens de la consulta+día aparezca en el cuerpo del documento      
- 2 puntos cada vez que la frase del día aparezca en el cuerpo o el título del documento  

**Clasificación de FAQ**

Para la clasificación de las faq, trabajamos con los documentos seleccionados anterioremente y con los datos tokenizados de las faq.  
Las puntuaciones que se dan a las faq son las siguientes:
- 50 puntos cada vez que los id de los documentos seleccionados estén en el doc_id de la faq
- 25 puntos cada vez que los id de los documentos seleccionados estén en los tags de la faq
- 5 puntos cada vez que los tokens de la consulta+día aparezca en la pretunta o respuesta de la faq   

## Robustez: vulnerable vs seguro

<Qué valida `validar()`, cómo decide `clasificar()` y qué pasa con cada uno de vuestros 5 casos trampa en modo vulnerable y en modo seguro.>

## Resultados del benchmark

<Modelos comparados, latencia y tokens medios (ver `output/`), modelo elegido y por qué. Enlace a `entregables/matriz_decision.md` y `entregables/recomendacion.md`.>
