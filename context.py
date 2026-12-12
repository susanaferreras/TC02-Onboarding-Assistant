"""Carga y selección de contexto (dueño: A).

STUB del día 1: la carga de datos ya funciona; la selección devuelve los primeros
documentos sin filtrar. Mantened la firma de seleccionar_contexto.
"""

import json
import unicodedata
import re

from config import DATA_DIR, MAX_DOCS, MAX_FAQ

STOP_WORDS_ES = { 'a', 'de', 'tengo', 'hoy'
    'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas', 'lo', 'al', 'del',
    'me', 'te', 'se', 'nos', 'os', 'le', 'les', 'mi', 'mis', 'tu', 'tus', 'su', 'sus',
    'nuestro', 'nuestra', 'nuestros', 'nuestras', 'vuestro', 'vuestra',
    'este', 'esta', 'estos', 'estas', 'ese', 'esa', 'esos', 'esas', 'aquel', 'aquella',
    'que', 'quien', 'quienes', 'cual', 'cuales', 'cuyo', 'cuya',
    'y', 'e', 'o', 'u', 'pues', 'como', 'asi', 'tambien', 'ademas',
    'muy', 'mucho', 'mucha', 'muchos', 'muchas', 'poco', 'poca', 'pocos', 'pocas',
    'bastante', 'demasiado', 'tan', 'tanto', 'tanta', 'mas', 'menos',
    'ser', 'es', 'son', 'era', 'eran', 'fue', 'fueron', 'sea', 'sean', 'sido',
    'estar', 'esta', 'estan', 'estaba', 'estaban', 'estuvo', 'estado',
    'haber', 'ha', 'han', 'habia', 'habian', 'hubo', 'hay',
    'tener', 'tiene', 'tienen', 'tenia', 'tuvo', 
    'hacer', 'hace', 'hacen', 'hizo', 'hecho',
    'poder', 'puede', 'pueden', 'podria', 'podrias', 'podrian',
    'hola', 'buenos', 'buenas', 'dias', 'tardes', 'noches', 'favor', 'gracias',
    'explicame', 'dime', 'ayudame', 'quiero', 'necesito', 'quisiera', 'basicamente'
}


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")

def normalizar(texto: str) -> str:
   # Quita tildes y pasa a minúsculas
    if not texto:
        return ""
   
    # Convertimos a string de forma segura (ej. 123 -> "123") y quitamos espacios
    texto_str = str(texto).lower().strip()

    t = unicodedata.normalize('NFD', texto_str.lower())

    return "".join(c for c in t if not unicodedata.combining(c))

def tokenizar(texto: str) -> set[str]:
    #Normaliza y extrae palabras limpias sin signos de puntuación.
    texto_norm = normalizar(texto)
    return set(re.findall(r'\w+(?:[-.]\w+)*', texto_norm))
    
def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta, el empleado y el día.

    TODO (A, D2): filtrar por departamento del empleado, keywords de la consulta
    y día de onboarding; máximo MAX_DOCS docs y MAX_FAQ FAQ.
    """

    # Tokenizamos y limpiamos la consulta en un solo paso
    palabras = tokenizar(consulta) - STOP_WORDS_ES
    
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
    documentos_finales = [doc for _, doc in puntos_documentos[:MAX_DOCS]]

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

    faq_finales = [f for _, f in puntos_faq[:MAX_FAQ]]

    return documentos_finales, faq_finales

    #return cargar_docs()[:MAX_DOCS], cargar_faq()[:MAX_FAQ]
