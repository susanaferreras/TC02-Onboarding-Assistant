"""Carga y selección de contexto (dueño: A).

STUB del día 1: la carga de datos ya funciona; la selección devuelve los primeros
documentos sin filtrar. Mantened la firma de seleccionar_contexto.
"""

import json

from utilidades import normalizar, tokenizar
from config import DATA_DIR, MAX_DOCS, MAX_FAQ, STOP_WORDS_ES, DOC_CHECKLIST_ONBOARDING

###########################################
# Carga un fechero que recibe por parámetro
###########################################
def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)

############################
# Carga onboarding_docs.json
############################
def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")

###########################
# Carga faq_onboarding.json
###########################
def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")

########################################################################
# Carga empleados_demo.json y valida si existe el recibido por parámetro
########################################################################
def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")

#######################################################
# Puntua documentos y devuelve los de mejor puntuación
# Recibe tokens de la consulta, empleado y día
#######################################################
def seleccionar_documentos(palabras: str, empleado: dict, dia: int) -> list[dict]:

    # normalizamos el departamento del empleado
    departamento_empleado = normalizar(empleado.get("departamento", ""))
    
    if dia <= 5:
        # añadimos a las palabras las específicas de el día
        palabras = palabras | {"buddy", "onboarding", "primeras_semanas", "primer_dia", "bienvenida"}

        # montamos frases del día (los tokens parten demasiado)
        frases_dia = [f"dia {dia}"] + ["primera semana"]

        if dia == 1: frases_dia.append("primer dia")
        elif dia == 2: frases_dia.append("segundo dia")
        elif dia == 3: frases_dia.append("tercer dia")
        elif dia == 4: frases_dia.append("cuarto dia")    
        elif dia == 5: frases_dia.append("quinto dia")

    puntos_documentos = []
    
    for doc in cargar_docs():
        puntos = 0

        # normalizamos los datos del documento
        dep_doc = normalizar(doc.get("departamento", ""))
        tags_doc = {normalizar(tag) for tag in doc.get("tags", [])}

        titulo_norm = normalizar(doc.get("titulo", "")) # para buscar frases, no palabras
        titulo_tokens = tokenizar(titulo_norm) 
        cuerpo_norm = normalizar(doc.get("cuerpo", "")) # para buscar frases, no palabras
        cuerpo_tokens = tokenizar(cuerpo_norm) 

        # Puntuación tokens de la consulta en el documento (departamento, tags, título y cuerpo)
        # - 50 puntos si el departamento del empleado es el mismo que el del documento
        # - 10 puntos si el documento es de los departamentos (people o it)
        # - 25 puntos cada vez que los tokens de la consulta+día aparezca en los tags del documento
        # - 15 puntos cada vez que los tokens de la consulta+día aparezca en el título del documento
        # - 5 puntos cada vez que los tokens de la consulta+día aparezca en el cuerpo del documento        
        if departamento_empleado == dep_doc: puntos += 50 
        puntos += 10 * len({"people", "it"} & {dep_doc})
        puntos += 25 * len(palabras & tags_doc)
        puntos += 15 * len(palabras & titulo_tokens)
        puntos += 5 * len(palabras & cuerpo_tokens)

        # Puntuación frases del día:
        # 2 puntos cada vez que la frase del día aparezca en el cuerpo o el título del documento
        if dia <= 5:
            puntos += 2 * ( sum(1 for frase in frases_dia if frase in cuerpo_norm) + 
                            sum(1 for frase in frases_dia if frase in titulo_norm) )               

        puntos_documentos.append((puntos, doc))

    # ordenamos los documentos por puntuación
    puntos_documentos.sort(key=lambda x: x[0], reverse=True)

    # cargamos los MAX_DOCS documentos con mayor puntuación
    return [doc for _, doc in puntos_documentos[:MAX_DOCS]]

##################################################################
# Puntua faqs y devuelve las de mejor puntuación
# Recibe los tokens de la consulta y los documentos seleccionados 
##################################################################
def seleccionar_faqs(palabras: str, documentos_finales: list[dict]) -> list[dict]:

    doc_id_finales = {normalizar(d["id"]) for d in documentos_finales}

    # Puntuamos las preguntas
    puntos_faq = []
    
    for faq in cargar_faq():
        puntos = 0        

        # normalizamos los datos de la faq
        pregunta_faq = normalizar(faq.get("pregunta", ""))
        pregunta_tokens = tokenizar(pregunta_faq) 

        respuesta_faq = normalizar(faq.get("respuesta", ""))
        respuesta_tokens = tokenizar(respuesta_faq)

        tags_faq = {normalizar(tag) for tag in faq.get("tags", [])}

        # Puntuación de faq
        # 50 puntos cada vez que los id de los documentos seleccionados estén en el doc_id de la faq
        # 25 puntos cada vez que los id de los documentos seleccionados estén en los tags de la faq
        # 5 puntos cada vez que los tokens de la consulta+día aparezca en la pretunta o respuesta de la faq      
        if normalizar(faq["doc_id"]) in doc_id_finales: puntos += 50
        puntos += 25 * len(doc_id_finales & tags_faq)  

        puntos += 5 * ( len(palabras & pregunta_tokens) + len(palabras & respuesta_tokens) )

        puntos_faq.append((puntos, faq))

    puntos_faq.sort(key=lambda x: x[0], reverse=True)

    return [f for _, f in puntos_faq[:MAX_FAQ]]

###################################################################
# Selecciona el contexto de la consulta
# Devuelve docs y faqs relevantes para la consulta, empleado y día
###################################################################
def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta, el empleado y el día.

    TODO (A, D2): filtrar por departamento del empleado, keywords de la consulta
    y día de onboarding; máximo MAX_DOCS docs y MAX_FAQ FAQ.
    """

    # Tokenizamos y limpiamos la consulta en un solo paso
    palabras = tokenizar(consulta) - STOP_WORDS_ES

    # cargamos los MAX_DOCS documentos con mayor puntuación
    documentos_finales = seleccionar_documentos(palabras, empleado, dia)
    
    faq_finales = seleccionar_faqs(palabras, documentos_finales)

    return documentos_finales, faq_finales

    #return cargar_docs()[:MAX_DOCS], cargar_faq()[:MAX_FAQ]

###################################################
# Selecciona el contexto de un checklist
# Devuelve docs que corresponden al empleado y día
###################################################
def seleccionar_contexto_checklist(empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Docs para el checklist de un día: plan del departamento + docs propios del día.

    Día 1: plan + bienvenida + Slack (+ GitHub si es Engineering, portátil si no).
    Días 2–5: plan + programa buddy + un doc transversal útil según día/perfil.
    """
    departamento_empleado = empleado.get("departamento")

    # obtenemos los nombres id de los documentos según departamento
    doc_plan_departamento = DOC_CHECKLIST_ONBOARDING.get(departamento_empleado)

    if not doc_plan_departamento:
        # obtenemos los documentos complementarios        
        ids_documentos_complementarios: list[str] = []    
        if dia == 1:
            ids_documentos_complementarios += [ "doc_bienvenida_01", 
                                                "doc_it_02",
                                                "doc_it_03" if departamento_empleado == "engineering" else "doc_it_01"]
        else:
            ids_documentos_complementarios.append("doc_people_01")

            if empleado.get("perfil") == "remoto_eu":
                ids_documentos_complementarios.append("doc_rrhh_02")

            elif dia >= 4:
                ids_documentos_complementarios.append("doc_rrhh_01")

            else:
                ids_documentos_complementarios.append("doc_cultura_01")

        ids_documentos_complementarios = list(set(ids_documentos_complementarios))

    documentos_checklist_dep: list[dict] = []
    documentos_sin_checklist: list[dict] = []
    documentos_todos = cargar_docs()

    for doc in documentos_todos:
        if doc_plan_departamento:
            if doc["id"] == doc_plan_departamento:
                documentos_checklist_dep.append(doc)
        else:
            if doc["id"] in ids_documentos_complementarios:
                documentos_sin_checklist.append(doc)                

    return documentos_checklist_dep, documentos_sin_checklist, documentos_todos

