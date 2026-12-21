# Recomendación — Employee Onboarding Assistant

## Caso de uso

Asistente para empleados nuevos de Bridge SA en sus primeros días: 

Responde dudas citando la documentación interna (`onboarding_docs.json` + `faq_onboarding.json`), adapta tono y contenido al perfil (dev junior, comercial, remoto UE) y al día de onboarding (1–5), y genera el checklist del día en JSON validado.

**No** da salarios ni datos de otros empleados, **no** atiende a participantes externos de los programas
formativos y **no** inventa políticas: deriva a IT, RRHH, People o onboarding@bridgesa.example.

## ¿Por qué un LLM de texto y no otra familia de modelo?

La entrada es lenguaje natural libre para que el usuario se pueda expresar con libertad y la salida es texto redactado o un JSON estructurado.

La documentación base del conocimiento cambia y no hay datos etiquetados, así que un clasificador no es viable y un modelo de embeddings solo recuperaría documentos sin redactar la respuesta ni adaptar el tono. No hay imagen ni voz.

Varias partes se resuelven **sin modelo**:
 - la validación de entrada, 
 - el rechazo de inyecciones / datos sensibles / fuera de dominio , 
 - la selección de contexto (puntuación por keywords).

## Modelo recomendado para producción

**`gemini-3.5-flash-lite`** a tempratura 0.2

## Modelo alternativo (opcional)

**`gemini-3.5-flash-lite`** a tempratura 0.2. No usamos nignún otro.

## Trade-off principal

Los dos modelos revisados son similares. Con la elección ganamos tiempo y ahorro de tokens.

## ¿Qué pasaría si duplicáramos el tráfico?

Duplicar el tráfico duplica tokens y peticiones; como el prompt de entrada pesa ~5× más que la respuesta, el punto de control principal es el contexto: un doc más por turno encarecería todo el volumen.

Lo que **no** se duplica son los rechazos antes de llamar al modelo (0 tokens) y lo que podemos obtener de nuestro sistema (FAQ frecuentes y checklists, que son deterministas por departamento + día y se pueden pregenerar).

El problema llegaría antes por sobrecarga del modelo que por coste:
con el doble de tráfico habría que pasar a un plan de pago, añadir colas/reintentos y repartir carga entre diferentes modelos.

## Riesgo o condición

Validar antes de desplegaqr: 
(1) revisar que la documentación esté al día. 
(2) ampliar las listas de patrones de inyección y keywords sensibles con casos reales.
(3) un benchmark con más casos por perfil y revisión humana. 

## Bonus (opcional) · Resumen del historial

TODO: si la conversación supera los 4 turnos, ¿resumiríais los turnos antiguos con el propio LLM en lugar de descartarlos? Explicad qué ganáis (contexto largo con pocos tokens) y qué arriesgáis (coste de una llamada extra, pérdida de detalle, datos sensibles en el resumen). Si lo implementáis, enseñad un ejemplo.
