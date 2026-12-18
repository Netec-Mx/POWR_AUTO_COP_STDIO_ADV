# Práctica 4. Agente para borradores de especificación técnica

## Metadatos

| Atributo | Detalle |
| :--- | :--- |
| **Duración** | **102 minutos** (agente 20, pruebas del agente 10, publicación 7, preparación del mensaje 15, llamada y validación 25, reprocesamiento 10, guardado 5, pruebas 10). |
| **Complejidad** | Avanzada. |
| **Nivel Taxonómico de Bloom** | **Aplicar (nivel 3)** y **Evaluar (nivel 5)**: integrar un agente y verificar la fidelidad de su respuesta. |
| **Licencia Requerida** | Power Automate (conectores estándar) y Copilot Studio con capacidad para **publicar** agentes (licencia de usuario de Copilot Studio con Copilot Credits o pago por uso). La prueba gratuita de Copilot Studio no permite publicar. |
| **Plataformas Principales** | Microsoft Copilot Studio (harness estándar), Power Automate (conector Microsoft Copilot Studio), SharePoint Online. |

---

## Descripción General

Redactar la especificación técnica del cambio **CHG-2405** a mano toma horas y suele mezclar lo que dicen las pruebas con lo que el redactor supone. En esta práctica un **agente de Copilot Studio** redacta el borrador, pero bajo un **contrato JSON**: solo puede usar la evidencia que le envía el flujo, debe citar los requerimientos y declarar las limitaciones.

El flujo no confía en la respuesta: la **valida** contra un esquema, comprueba que **no cite identificadores inexistentes** y que **declare todos los riesgos** de la evidencia (contradicciones, ausencias, pruebas fallidas o bloqueadas). Si la respuesta no es fiel, la **reprocesa** enviando al agente la corrección; si tampoco la segunda es válida, registra un error controlado.

---

## Objetivos de Aprendizaje

Al finalizar este laboratorio, será capaz de:

- [ ] **Configurar un agente de Copilot Studio** con instrucciones que imponen un contrato de entrada y salida.
- [ ] **Invocar el agente desde Power Automate** con la acción `Execute Agent and wait`.
- [ ] **Validar la fidelidad** de la respuesta contra la evidencia enviada.
- [ ] **Reprocesar y registrar errores** cuando el agente no cumple el contrato.

---

## Prerrequisitos

### Conocimientos Previos

- Haber completado la [Práctica 2](../Capitulo02/README.md) (existe el expediente integrado) y la [Práctica 3](../Capitulo03/README.md) (lectura del JSON desde SharePoint).
- Conocer la creación de agentes en Copilot Studio.

### Requisitos de Acceso y Entorno

- Acceso a [Copilot Studio](https://copilotstudio.microsoft.com/) en el **mismo entorno** que la solución `ORION_Expediente`, con permiso para **publicar** (ver [Setup Guide](../SETUP_GUIDE.md)).
- Descargar la carpeta [recursos](https://github.com/Netec-Mx/POWR_AUTO_COP_STDIO_ADV/tree/main/Capitulo04/recursos) de este capítulo.

---

## Entorno de Laboratorio

### Especificaciones de Software y Servicios Cloud

| Herramienta / Servicio | Versión / Release | Enlace Oficial | Uso en la práctica |
| :--- | :--- | :--- | :--- |
| Microsoft Copilot Studio | Servicio vigente, agente con **harness estándar**. | [Portal](https://copilotstudio.microsoft.com/) | Agente redactor. |
| Conector Microsoft Copilot Studio | Acción `Execute Agent and wait` (V2). | [Documentación](https://learn.microsoft.com/en-us/power-automate/call-copilot-studio-agent) | Llamada desde el flujo. |
| Power Automate | Servicio cloud vigente. | [Portal](https://make.powerautomate.com/) | Validación y reprocesamiento. |

### Recursos de la práctica

| Archivo | Uso |
| :--- | :--- |
| [instrucciones_agente_ORION.md](recursos/instrucciones_agente_ORION.md) | Instrucciones del agente (Paso 1). |
| [contrato_especificacion.schema.json](recursos/contrato_especificacion.schema.json) | Esquema de la respuesta del agente (Paso 5). |
| [ejemplo_respuesta_conforme.json](recursos/ejemplo_respuesta_conforme.json) | Ejemplo de respuesta que cumple el contrato (referencia). |

### Datos constantes de este laboratorio

| Parámetro | Valor |
| :--- | :--- |
| Agente | `ORION Redactor Técnico` |
| Flujo | `ORION_04_Especificacion` (dentro de la solución `ORION_Expediente`) |
| Intentos máximos | 2 |
| Archivo de salida | `CHG-2405_especificacion.json` o `CHG-2405_error_especificacion.json` |

> **Importante:** El conector de Power Automate solo puede llamar agentes del **harness estándar** que estén **publicados**. Los agentes creados con el **Microsoft Copilot harness** no se pueden llamar con `Execute Agent and wait`.

---

## Instrucciones Paso a Paso

### Paso 1: Crear el agente redactor (20 min)

**Objetivo:** Crear un agente que trabaje solo con la evidencia que recibe.

1. Abrir [Copilot Studio](https://copilotstudio.microsoft.com/) y seleccionar arriba a la derecha el **mismo entorno** de la solución `ORION_Expediente`.
2. Abrir la experiencia del **harness estándar**: en la barra lateral, seleccionar **...** y luego **Open classic experience** (abrir experiencia clásica). Si su tenant ya muestra la experiencia clásica, continuar.
3. Seleccionar **+ Crear > Nuevo agente** y, en lugar de describirlo por conversación, seleccionar **Configurar** (o **Skip to configure**).
4. Nombre: `ORION Redactor Técnico`. Descripción: `Redacta borradores técnicos del expediente ORION solo con la evidencia recibida, en formato JSON.`
5. En **Instrucciones**, pegar el contenido completo de [instrucciones_agente_ORION.md](recursos/instrucciones_agente_ORION.md). Seleccionar **Crear**.
6. En la página **Información general** (`Overview`) del agente, en la sección **Conocimiento** (`Knowledge`), desactivar **Búsqueda web** (`Web Search`). No agregar orígenes de conocimiento: el agente solo debe usar lo que llega en el mensaje.
7. Dejar la autenticación en su valor predeterminado (**Autenticar con Microsoft**).

> **Nota técnica:** No desactivar **Permitir respuestas no fundamentadas** (`Allow ungrounded responses`): como el agente no tiene orígenes de conocimiento, ese ajuste haría que todas las respuestas cayeran en el tema de reserva.

**Resultado esperado:** Agente `ORION Redactor Técnico` creado con las instrucciones del contrato y sin búsqueda web.

---

### Paso 2: Probar el agente en el panel de prueba (10 min)

**Objetivo:** Confirmar que el agente respeta el contrato antes de conectarlo.

1. Abrir **Probar** (`Test`) y enviar el mensaje `Hola, redacta la especificación del cambio`. La respuesta debe ser exactamente `{"error":"E-AGENTE-01","mensaje":"Entrada fuera de contrato"}`.
2. Seleccionar **Actualizar** (icono de reinicio del panel) y enviar este mensaje:

   ```text
   TAREA: especificacion
   CONTRATO: 1.0
   <<<EVIDENCIA
   [{"id":"RQ-101","descripcion":"El servicio de notificaciones 3.0 envía avisos de pago en menos de 5 segundos (p95)","categoria":"con_evidencia","resultados":["Aprobada"],"casos":["TC-01"],"evidencias":["EV-01 latencia p95 de 3.2 s en 500 envíos"]}]
   EVIDENCIA>>>
   ```

3. Comprobar que la respuesta es un JSON (sin texto adicional ni bloque de código) con `tipo` = `especificacion`, las cuatro secciones y `fuentesCitadas` = `["RQ-101"]`.

> **Nota técnica:** Si el agente agrega texto antes del JSON o un bloque markdown, reforzar en las instrucciones la regla `Responde solo con un objeto JSON válido` y probar de nuevo.

**Resultado esperado:** El agente rechaza entradas fuera de contrato y responde JSON con citas solo de la evidencia.

---

### Paso 3: Publicar el agente (7 min)

**Objetivo:** Hacer disponible el agente para Power Automate.

1. Seleccionar **Publicar** (`Publish`) en la parte superior y confirmar con **Publicar**.
2. Esperar el mensaje de confirmación. La publicación puede tardar unos minutos.

**Resultado esperado:** El agente aparece como publicado.

---

### Paso 4: Preparar la evidencia y el mensaje del flujo (15 min)

**Objetivo:** Enviar al agente solo la evidencia vigente y en el formato del contrato.

1. En la solución `ORION_Expediente`, crear un **Flujo de nube > Instantánea** `ORION_04_Especificacion` con **Activar manualmente un flujo** y una entrada **Sí/No** llamada `simularCitaInventada`.
2. Agregar **Obtener contenido de archivo usando la ruta** `Obtener_Expediente` (ruta `/ExpedienteORION/CHG-2405_expediente_integrado.json`, **Inferir tipo de contenido** = **No**) y **Redactar** `Expediente` = `json(base64ToString(body('Obtener_Expediente')?['$content']))`, como en la Práctica 3.
3. Agregar **Filtrar matriz** `Evidencia`: **Desde** = `outputs('Expediente')?['requerimientos']`; modo avanzado `@not(equals(item()?['categoria'],'retirado'))`.
4. Agregar **Seleccionar** `Ids_Evidencia`: **Desde** = `body('Evidencia')`, valor en modo texto `item()?['id']`.
5. Agregar **Filtrar matriz** `Riesgos`: **Desde** = `body('Evidencia')`; modo avanzado:

   ```text
   @or(equals(item()?['categoria'],'contradiccion'),equals(item()?['categoria'],'ausencia'),contains(item()?['resultados'],'Fallida'),contains(item()?['resultados'],'Bloqueada'))
   ```

6. Agregar **Redactar** `Mensaje` (respetar los saltos de línea):

   ```text
   TAREA: especificacion
   CONTRATO: 1.0
   <<<EVIDENCIA
   @{body('Evidencia')}
   EVIDENCIA>>>
   ```

7. Agregar las variables: `varIntento` (Entero, `1`), `varValido` (Booleano, `false`), `varCorreccion` (Cadena, vacío), `varRespuesta` (Cadena, vacío).

**Resultado esperado:** `Evidencia` contiene 6 requerimientos (sin RQ-106) y `Riesgos` contiene RQ-103, RQ-104, RQ-105 y RQ-107.

---

### Paso 5: Llamar al agente y validar la fidelidad (25 min)

**Objetivo:** Aceptar la respuesta solo si cumple el esquema y es fiel a la evidencia.

1. Agregar **Hacer hasta** `Ciclo_Agente` con la condición `@or(variables('varValido'),greater(variables('varIntento'),2))` y **Recuento** = `3`.
2. Dentro, agregar **Microsoft Copilot Studio > Execute Agent and wait** renombrado `Llamar_Agente`. Si se solicita, iniciar sesión para crear la conexión. **Agente** = `ORION Redactor Técnico`; **Mensaje** = `concat(outputs('Mensaje'), variables('varCorreccion'))`.
3. Agregar **Establecer variable** `varRespuesta`:

   ```text
   if(and(triggerBody()?['boolean'],equals(variables('varIntento'),1)),replace(body('Llamar_Agente')?['lastResponse'],'RQ-101','RQ-999'),body('Llamar_Agente')?['lastResponse'])
   ```

   > Cuando `simularCitaInventada` es **Sí**, la primera respuesta se altera para citar un requerimiento inexistente (`RQ-999`) y probar el control de fidelidad.

4. Agregar un **Ámbito** `Validar_Respuesta` con:
   - **Analizar JSON** `Respuesta_JSON`: contenido = `json(variables('varRespuesta'))`; esquema = [contrato_especificacion.schema.json](recursos/contrato_especificacion.schema.json).
   - **Filtrar matriz** `Citas_Inventadas`: **Desde** = `body('Respuesta_JSON')?['fuentesCitadas']`; modo avanzado `@not(contains(body('Ids_Evidencia'), item()))`.
   - **Filtrar matriz** `Riesgos_Omitidos`: **Desde** = `body('Riesgos')`; modo avanzado `@not(contains(string(body('Respuesta_JSON')?['limitaciones']), item()?['id']))`.
   - **Seleccionar** `Ids_Omitidos`: **Desde** = `body('Riesgos_Omitidos')`, valor `item()?['id']`.
   - **Condición** `Es_Fiel`: expresión `and(equals(length(body('Citas_Inventadas')),0),equals(length(body('Riesgos_Omitidos')),0))` **es igual a** `true`.
     - **Verdadero**: **Establecer variable** `varValido` = `true`.
     - **Falso**: **Establecer variable** `varCorreccion`:

       ```text
       concat(decodeUriComponent('%0A%0A'),'CORRECCION: tu respuesta anterior no fue fiel a la evidencia. Citas que no existen en la evidencia: ',join(body('Citas_Inventadas'),', '),'. Riesgos que faltan en limitaciones: ',join(body('Ids_Omitidos'),', '),'. Responde de nuevo con el JSON completo.')
       ```

**Resultado esperado:** El ámbito marca como válida una respuesta que cumple el esquema, no inventa citas y declara los cuatro riesgos.

---

### Paso 6: Reprocesar respuestas fuera de contrato (10 min)

**Objetivo:** Dar al agente una segunda oportunidad con instrucciones precisas.

1. Debajo de `Validar_Respuesta`, agregar un **Ámbito** `Fuera_De_Contrato` con **Ejecutar después** = **tiene errores**. Dentro, **Establecer variable** `varCorreccion`:

   ```text
   concat(decodeUriComponent('%0A%0A'),'CORRECCION: tu respuesta anterior no era un JSON válido con el formato pedido. Responde solo con el objeto JSON.')
   ```

2. Debajo, agregar **Incrementar variable** `varIntento` en `1`, con **Ejecutar después** = **es correcto** y **se omite**.

**Resultado esperado:** Cada vuelta del bucle incrementa el intento, haya fallado o no la validación.

---

### Paso 7: Guardar el borrador o el error controlado (5 min)

**Objetivo:** Dejar un único resultado trazable en la biblioteca.

1. Después del bucle, agregar una **Condición** `Respuesta_Valida`: `varValido` es igual a `true`. En **Ejecutar después** de esta condición, marcar **es correcto** y **tiene errores** (el bucle puede terminar con estado de error si una validación falló).
2. **Verdadero**: **Crear archivo** `CHG-2405_especificacion.json` con `varRespuesta` en `ExpedienteORION` y **Actualizar propiedades del archivo** con `IdCambio` = `CHG-2405`, `Fuente` = `Agente ORION Redactor Técnico (intentos: @{sub(variables('varIntento'),1)})`, `VersionContrato` = `1.0`, `EstadoRevision` = `Borrador`.
3. **Falso**: **Crear archivo** `CHG-2405_error_especificacion.json` con:

   ```json
   {
     "versionContrato": "1.0",
     "idSolicitud": "EXP-001",
     "codigo": "E-AGENTE-02",
     "mensaje": "El agente no produjo una respuesta fiel en 2 intentos",
     "campos": ["fuentesCitadas", "limitaciones"],
     "origen": "ORION_04_Especificacion",
     "generadoEn": "@{utcNow()}"
   }
   ```

4. Al final (fuera de la condición), agregar **Responder a una aplicación de Power o un flujo** con la salida de texto `resultado` = `if(variables('varValido'),'especificacion_generada','error_controlado')`.
5. Seleccionar **Guardar**.

**Resultado esperado:** El flujo siempre deja un archivo: el borrador o el error controlado.

---

### Paso 8: Probar fidelidad y reprocesamiento (10 min)

**Objetivo:** Comprobar el camino directo y el camino con reprocesamiento.

1. Ejecutar el flujo con `simularCitaInventada` = **No**. En el historial, `Ciclo_Agente` debe tener **1** vuelta y debe crearse `CHG-2405_especificacion.json`.
2. Eliminar el archivo creado y ejecutar con `simularCitaInventada` = **Sí**. En la vuelta 1, `Citas_Inventadas` debe contener `RQ-999`; la vuelta 2 debe validar correctamente. `Fuente` debe indicar `intentos: 2`.
3. Abrir el archivo y comprobar: `limitaciones` menciona RQ-103, RQ-104, RQ-105 y RQ-107; `fuentesCitadas` no contiene RQ-106 ni identificadores inexistentes; `comunicacion.ejecutiva` no contiene identificadores.

> **Nota técnica:** Si la primera ejecución sin simulación necesita 2 vueltas, revisar en `Riesgos_Omitidos` qué requerimiento omitió el agente: es un hallazgo real de fidelidad que el control detectó.

**Resultado esperado:** Ambos caminos terminan con una especificación fiel guardada.

---

## Checklist final

- [ ] El agente `ORION Redactor Técnico` tiene las instrucciones del contrato y la búsqueda web desactivada (paso 1).
- [ ] En el panel de prueba, un mensaje sin `TAREA` produce `E-AGENTE-01` y uno con evidencia produce JSON con `fuentesCitadas` (paso 2).
- [ ] El agente está publicado en el mismo entorno de la solución (paso 3).
- [ ] `Evidencia` excluye RQ-106 y `Riesgos` contiene RQ-103, RQ-104, RQ-105 y RQ-107 (paso 4).
- [ ] `Validar_Respuesta` rechaza citas inexistentes y riesgos omitidos (paso 5).
- [ ] Una respuesta no JSON o no fiel genera una corrección y un segundo intento (paso 6).
- [ ] El flujo guarda la especificación con metadatos o el error `E-AGENTE-02` (paso 7).
- [ ] La prueba con `simularCitaInventada` = **Sí** se resuelve en el intento 2 (paso 8).

---

## Solución de problemas

| Síntoma | Corrección |
| :--- | :--- |
| El agente no aparece en `Execute Agent and wait` | Comprobar que está **publicado**, que es del **harness estándar** y que está en el mismo entorno del flujo. |
| No se puede publicar | La prueba gratuita de Copilot Studio no permite publicar; se requiere la licencia o capacidad indicada en la Setup Guide. |
| `Respuesta_JSON` falla siempre | Revisar en el historial `varRespuesta`: si el agente envuelve el JSON en un bloque de código markdown, reforzar las instrucciones del Paso 1. |
| La acción tarda o devuelve error 409 | Volver a ejecutar; el conector limita 300 llamadas por minuto por conexión. |
| `triggerBody()?['boolean']` no existe | Seleccionar la entrada `simularCitaInventada` desde el contenido dinámico en lugar de escribirla. |
