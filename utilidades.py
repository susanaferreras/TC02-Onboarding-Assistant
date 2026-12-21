import unicodedata
import re

###########################################################
# funciones que se pueden utilizar desde cualquier librería
###########################################################
def normalizar(texto: str) -> str:
   # Quita tildes y pasa a minúsculas
    if not texto:
        return ""
   
    # Convertimos a string de forma segura (ej. 123 -> "123") y quitamos espacios
    texto_str = str(texto).lower().strip()

    t = unicodedata.normalize('NFD', texto_str.lower())

    return "".join(c for c in t if not unicodedata.combining(c))

#########################################################################################
# función para tokenizar: normalizar y estraer palabras limpias sin signos de puntuación.
#########################################################################################
def tokenizar(texto: str) -> set[str]:
    texto_norm = normalizar(texto)
    
    return set(re.findall(r'\w+(?:[-.]\w+)*', texto_norm))

