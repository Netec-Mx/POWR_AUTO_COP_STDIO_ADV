# Práctica 1. Arquitectura y esqueleto del expediente técnico

## Metadatos

| Atributo | Detalle |
| :--- | :--- |
| **Duración** | **102 minutos** (solución 10, contratos 8, flujo secundario 27, flujo principal 20, control humano 12, pruebas 20, cierre 5). |
| **Complejidad** | Intermedia. |
| **Nivel Taxonómico de Bloom** | **Aplicar (nivel 3)**: construir y comprobar contratos, expresiones y flujos reutilizables. |
| **Licencia Requerida** | Microsoft 365 con Power Automate (conectores estándar) y entorno Power Platform con Dataverse para Approvals. |
| **Plataformas Principales** | Power Automate (cloud), soluciones de Power Platform, Approvals y Office 365 Outlook. |

---

## Descripción General

El equipo de la plataforma **ORION** prepara el cambio **CHG-2405** (servicio de notificaciones 3.0). Cada tarea técnica del cambio llega como una **solicitud JSON** y hoy se revisa a mano: algunas vienen incompletas, otras mal escritas y nadie sabe si la debe resolver un flujo, un agente o una persona.

En esta práctica construirá el **esqueleto del expediente técnico**: una solución de Power Platform, un **flujo secundario reutilizable** que valida la solicitud contra un **contrato de entrada**, y un **flujo principal** que decide la asignación (flujo, agente o humano) y detiene el proceso en un **punto de control humano** cuando corresponde. Las siguientes prácticas reutilizan esta solución y estos contratos.

---

## Objetivos de Aprendizaje

Al finalizar este laboratorio, será capaz de:

- [ ] **Definir contratos JSON** de entrada, salida y error para tareas técnicas.
- [ ] **Construir un flujo secundario reutilizable** que valide una solicitud con `Parse JSON`, ámbitos y expresiones.
- [ ] **Asignar responsabilidades** entre flujo, agente y revisión humana con reglas explícitas.
- [ ] **Incorporar un punto de control humano** con Approvals antes de continuar.

---

## Prerrequisitos

### Conocimientos Previos

- Crear flujos de nube, usar contenido dinámico y escribir expresiones básicas en Power Automate.
- Leer un documento JSON (objetos, arreglos, propiedades obligatorias).

### Requisitos de Acceso y Entorno

- Haber completado la [Setup Guide](../SETUP_GUIDE.md): entorno de capacitación con Dataverse, permisos para crear soluciones y Approvals aprovisionado.
- Acceso a [Power Automate](https://make.powerautomate.com/) y a [Outlook](https://outlook.office.com/) con la cuenta del curso.
- Descargar la carpeta [recursos](https://github.com/Netec-Mx/POWR_AUTO_COP_STDIO_ADV/tree/main/Capitulo01/recursos) de este capítulo.

---

## Entorno de Laboratorio

### Especificaciones de Software y Servicios Cloud

| Herramienta / Servicio | Versión / Release | Enlace Oficial | Uso en la práctica |
| :--- | :--- | :--- | :--- |
| Power Automate | Servicio cloud vigente (diseñador nuevo). | [Portal](https://make.powerautomate.com/) | Solución, flujo secundario y flujo principal. |
| Approvals | Conector estándar vigente. | [Documentación](https://learn.microsoft.com/en-us/power-automate/get-started-approvals) | Punto de control humano. |
| Office 365 Outlook | Conector `Send an email (V2)`. | [Conector](https://learn.microsoft.com/en-us/connectors/office365/) | Aviso de solicitudes rechazadas. |

### Recursos de la práctica

| Archivo | Uso |
| :--- | :--- |
| [contrato_entrada.schema.json](recursos/contrato_entrada.schema.json) | Esquema que valida la solicitud (Paso 3). |
| [contrato_salida.schema.json](recursos/contrato_salida.schema.json) | Forma de la respuesta del flujo secundario (Paso 3). |
| [contrato_error.schema.json](recursos/contrato_error.schema.json) | Forma del error controlado (Paso 3). |
| [entrada_01_valida.json](recursos/entrada_01_valida.json) | Prueba: solicitud correcta asignada al agente. |
| [entrada_02_incompleta.json](recursos/entrada_02_incompleta.json) | Prueba: faltan datos obligatorios. |
| [entrada_03_malformada.txt](recursos/entrada_03_malformada.txt) | Prueba: texto que no es JSON. |
| [entrada_04_reporte.json](recursos/entrada_04_reporte.json) | Prueba: solicitud correcta asignada al flujo. |

### Datos constantes de este laboratorio

| Parámetro | Valor |
| :--- | :--- |
| Solución | `ORION_Expediente` (nombre para mostrar: `ORION - Expediente técnico`) |
| Flujo secundario | `ORION_Hijo_ValidarContrato` |
| Flujo principal | `ORION_01_Recepcion` |
| Versión de contrato | `1.0` |

**Reglas de asignación** (se implementan en el Paso 3):

| Condición | estado | asignacion | requiereRevisionHumana |
| :--- | :--- | :--- | :--- |
| El texto no es JSON | `invalida` | `ninguna` | `false` (se devuelve error `E-JSON-01`) |
| No cumple el contrato de entrada | `incompleta` | `humano` | `true` |
| `tipoTarea` = `reporte` | `procesable` | `flujo` | `false` |
| `tipoTarea` = `especificacion`, `criterios` o `pipeline` | `procesable` | `agente` | `false` |
| `prioridad` = `critica` (en cualquier tarea válida) | `procesable` | la que corresponda | `true` |

---

## Instrucciones Paso a Paso

### Paso 1: Crear la solución del expediente (10 min)

**Objetivo:** Agrupar todos los flujos del curso en una solución para poder usar flujos secundarios y moverlos entre entornos.

1. Abrir [Power Automate](https://make.powerautomate.com/) y seleccionar, arriba a la derecha, el **entorno de capacitación** asignado (no el entorno predeterminado de producción).
2. Seleccionar **Soluciones > + Nueva solución**.
3. Escribir el nombre para mostrar `ORION - Expediente técnico`; comprobar que el nombre se completa como `ORION_Expediente` (si no, escribirlo así).
4. Elegir el **publicador** indicado por el instructor (o el predeterminado del entorno), dejar la versión `1.0.0.0` y seleccionar **Crear**.
5. Abrir la solución. Todos los flujos del curso se crearán **desde dentro de esta solución** con **+ Nuevo > Automatización > Flujo de nube**.

> **Nota técnica:** Un flujo secundario solo se puede llamar con `Run a Child Flow` si ambos flujos están en una solución. Un flujo creado fuera de la solución no aparece en la lista del flujo principal.

**Resultado esperado:** La solución `ORION_Expediente` está abierta y vacía.

---

### Paso 2: Revisar los contratos JSON (8 min)

**Objetivo:** Entender qué recibe y qué devuelve cada componente antes de construirlo.

1. Abrir [contrato_entrada.schema.json](recursos/contrato_entrada.schema.json). Identificar las seis propiedades obligatorias (`required`) y las reglas: `idSolicitud` con formato `EXP-000`, `idCambio` con formato `CHG-0000`, `tipoTarea` limitado a cuatro valores y `fuentes` con al menos un elemento.
2. Abrir [contrato_salida.schema.json](recursos/contrato_salida.schema.json) y [contrato_error.schema.json](recursos/contrato_error.schema.json). Observar que la salida **siempre** incluye `estado`, `asignacion`, `requiereRevisionHumana` y `errores`, aunque la solicitud sea inválida.
3. Abrir [entrada_02_incompleta.json](recursos/entrada_02_incompleta.json) y anotar qué incumple: falta `idCambio` y `fuentes` está vacío.

**Resultado esperado:** Puede explicar por qué `entrada_02` debe ir a revisión humana y por qué `entrada_03` produce un error controlado.

---

### Paso 3: Construir el flujo secundario de validación (27 min)

**Objetivo:** Crear un componente reutilizable que valide cualquier solicitud y devuelva siempre el contrato de salida.

1. Dentro de la solución, seleccionar **+ Nuevo > Automatización > Flujo de nube > Instantánea**. Nombre: `ORION_Hijo_ValidarContrato`. Disparador: **Activar manualmente un flujo** (`Manually trigger a flow`). Seleccionar **Crear**.
2. En el disparador, agregar una entrada de tipo **Texto** llamada `solicitudJson`.
3. Agregar **Inicializar variable** (`Initialize variable`): nombre `varErrores`, tipo **Matriz**, valor `[]`. Agregar otra: nombre `varEstado`, tipo **Cadena**, valor `procesable`.
4. Agregar un **Ámbito** (`Scope`) y renombrarlo `Leer_JSON`. Dentro, agregar **Redactar** (`Compose`) renombrado `JSON_Solicitud` con la expresión:

   ```text
   json(triggerBody()?['text'])
   ```

   > Si el nombre interno de la entrada no es `text`, seleccionar el contenido dinámico `solicitudJson` en lugar de escribir la referencia.

5. Debajo del ámbito, agregar un **Ámbito** `Error_JSON`. En sus **Configuración > Ejecutar después** (`Configure run after`), marcar solo **tiene errores** (`has failed`). Dentro, agregar:
   - **Redactar** `Contrato_Error_JSON` con:

     ```json
     {
       "versionContrato": "1.0",
       "idSolicitud": "desconocido",
       "codigo": "E-JSON-01",
       "mensaje": "La solicitud no es un JSON válido",
       "origen": "ORION_Hijo_ValidarContrato",
       "generadoEn": "@{utcNow()}"
     }
     ```

   - **Responder a una aplicación de Power o un flujo** (`Respond to a Power App or flow`) con cuatro salidas de texto: `estado` = `invalida`, `asignacion` = `ninguna`, `requiereRevisionHumana` = `false`, `contratoSalida` = salida de `Contrato_Error_JSON`.
   - **Finalizar** (`Terminate`) con estado **Correcto**.
6. Debajo de `Error_JSON` (con **Ejecutar después** en **se omite** (`is skipped`), es decir, cuando el JSON sí se leyó), agregar un **Ámbito** `Validar_Contrato`. Dentro, agregar **Analizar JSON** (`Parse JSON`): contenido = salida de `JSON_Solicitud`; esquema = pegar el contenido completo de [contrato_entrada.schema.json](recursos/contrato_entrada.schema.json).
7. Debajo, agregar un **Ámbito** `Contrato_Incumplido` con **Ejecutar después** en **tiene errores**. Dentro:
   - **Establecer variable** `varEstado` = `incompleta`.
   - **Anexar a variable de matriz** `varErrores` con la expresión `string(coalesce(body('Analizar_JSON')?['errors'], actions('Analizar_JSON')?['error']?['message']))` (errores de validación que devuelve `Parse JSON`).
8. Debajo, agregar **Redactar** `Asignacion` con **Ejecutar después** en **es correcto** y **se omite** (ambos marcados) y la expresión:

   ```text
   if(equals(variables('varEstado'),'incompleta'),'humano',if(equals(outputs('JSON_Solicitud')?['tipoTarea'],'reporte'),'flujo','agente'))
   ```

9. Agregar **Redactar** `Revision_Humana`:

   ```text
   or(equals(variables('varEstado'),'incompleta'),equals(outputs('JSON_Solicitud')?['prioridad'],'critica'))
   ```

10. Agregar **Redactar** `Contrato_Salida`:

    ```json
    {
      "versionContrato": "1.0",
      "idSolicitud": "@{coalesce(outputs('JSON_Solicitud')?['idSolicitud'],'desconocido')}",
      "estado": "@{variables('varEstado')}",
      "asignacion": "@{outputs('Asignacion')}",
      "requiereRevisionHumana": @{if(outputs('Revision_Humana'),'true','false')},
      "errores": @{variables('varErrores')},
      "generadoEn": "@{utcNow()}"
    }
    ```

   > `Contrato_Salida` se guarda como texto con forma JSON; el flujo principal lo convierte con `json()`.

11. Agregar **Responder a una aplicación de Power o un flujo** con las mismas cuatro salidas del punto 5, ahora con `estado` = `varEstado`, `asignacion` = `Asignacion`, `requiereRevisionHumana` = expresión `if(outputs('Revision_Humana'),'true','false')` y `contratoSalida` = `Contrato_Salida`.
12. Seleccionar **Guardar**. Comprobar que el comprobador de flujo no muestra errores.

> **Nota técnica:** El flujo secundario solo usa acciones integradas, por lo que no necesita conexiones propias. Si en el futuro agrega conectores (SharePoint, Outlook), deberá configurar en su página de detalles **Run only users > Use this connection** para que el flujo principal pueda llamarlo.

**Resultado esperado:** El flujo secundario se guarda sin errores y tiene dos caminos de respuesta: error controlado y contrato de salida.

---

### Paso 4: Construir el flujo principal (20 min)

**Objetivo:** Recibir solicitudes, reutilizar el validador y enrutar según la asignación.

1. Dentro de la solución, crear un **Flujo de nube > Instantánea** llamado `ORION_01_Recepcion` con el disparador **Activar manualmente un flujo** y una entrada de **Texto** `solicitudJson`.
2. Agregar **Ejecutar un flujo secundario** (`Run a Child Flow`), renombrarlo `Validar_Solicitud`, seleccionar `ORION_Hijo_ValidarContrato` y enviar la entrada `solicitudJson`.
3. Agregar **Redactar** `Salida_Validador` con la expresión `json(body('Validar_Solicitud')?['contratosalida'])`.

   > Los nombres de salida del flujo secundario llegan en minúsculas. Si la referencia falla, seleccionar `contratoSalida` desde el contenido dinámico y envolverlo en `json( )`.

4. Agregar un **Modificador** (`Switch`) sobre `asignacion` del flujo secundario, con tres casos:
   - `flujo`: **Redactar** `Ruta` = `Ruta automática: se procesará con Power Automate`.
   - `agente`: **Redactar** `Ruta` = `Ruta agente: se enviará al agente de Copilot Studio (Práctica 4)`.
   - `humano`: **Redactar** `Ruta` = `Ruta humana: requiere corrección del solicitante`.
   - **Predeterminado**: **Redactar** `Ruta` = `Sin asignación: solicitud inválida`.

**Resultado esperado:** El flujo principal llama al secundario y elige una ruta por solicitud.

---

### Paso 5: Agregar el punto de control humano (12 min)

**Objetivo:** Detener el proceso cuando una persona debe decidir.

1. Después del **Modificador**, agregar una **Condición**: `requiereRevisionHumana` (salida de texto del flujo secundario) **es igual a** `true` (texto).
2. En la rama **Verdadero**, agregar **Iniciar y esperar una aprobación** (`Start and wait for an approval`):
   - Tipo: **Aprobar/Rechazar: primero en responder**.
   - Título: `Revisión humana @{outputs('Salida_Validador')?['idSolicitud']}`.
   - Asignada a: **su propio correo** del curso.
   - Detalles: salida `contratoSalida` del flujo secundario.
3. Debajo de la aprobación, agregar una **Condición**: `Resultado` (`Outcome`) es igual a `Approve`.
   - **Verdadero**: **Redactar** `Decision` = `Aprobada por revisión humana`.
   - **Falso**: **Enviar un correo electrónico (V2)** a su propio correo, asunto `ORION | Solicitud @{outputs('Salida_Validador')?['idSolicitud']} rechazada`, cuerpo con los **Comentarios** de la aprobación y el `contratoSalida`.
4. Seleccionar **Guardar**.

> **Nota técnica:** La primera aprobación de un entorno puede tardar varios minutos porque Dataverse aprovisiona las tablas de Approvals. Si falla, revisar la sección de Approvals de la Setup Guide.

**Resultado esperado:** Las solicitudes incompletas o críticas esperan la decisión de una persona.

---

### Paso 6: Probar los cuatro escenarios (20 min)

**Objetivo:** Comprobar que cada tipo de solicitud produce el contrato y la ruta correctos.

1. En `ORION_01_Recepcion`, seleccionar **Probar > Manualmente > Probar > Ejecutar flujo** y pegar el contenido de [entrada_01_valida.json](recursos/entrada_01_valida.json) en `solicitudJson`.
2. Repetir con [entrada_04_reporte.json](recursos/entrada_04_reporte.json), [entrada_02_incompleta.json](recursos/entrada_02_incompleta.json) y [entrada_03_malformada.txt](recursos/entrada_03_malformada.txt).
3. Con `entrada_02`, abrir la aprobación desde **Power Automate > Aprobaciones** (o desde Outlook o Teams), **Rechazar** con el comentario `Falta idCambio y fuentes` y comprobar el correo recibido.
4. Abrir el **Historial de ejecuciones** de cada prueba y completar la tabla:

   | Prueba | estado | asignacion | requiereRevisionHumana | Ruta |
   | :--- | :--- | :--- | :--- | :--- |
   | entrada_01 | `procesable` | `agente` | `false` | Ruta agente |
   | entrada_04 | `procesable` | `flujo` | `false` | Ruta automática |
   | entrada_02 | `incompleta` | `humano` | `true` | Ruta humana + aprobación |
   | entrada_03 | `invalida` | `ninguna` | `false` | Sin asignación (error `E-JSON-01`) |

> **Nota técnica:** Si `entrada_03` hace fallar todo el flujo, revisar que el ámbito `Error_JSON` tenga marcado **tiene errores** en **Ejecutar después** y que termine con **Finalizar > Correcto**.

**Resultado esperado:** Las cuatro ejecuciones terminan en **Correcto** y los valores coinciden con la tabla.

---

### Paso 7: Documentar el esqueleto (5 min)

**Objetivo:** Dejar registrado el diseño para las siguientes prácticas.

1. En la solución, confirmar que aparecen `ORION_Hijo_ValidarContrato` y `ORION_01_Recepcion`.
2. Agregar en la descripción de cada flujo (**Detalles > Editar**) una línea con su función y la versión de contrato `1.0`.
3. No eliminar estos flujos: la Práctica 7 reutiliza el flujo secundario.

**Resultado esperado:** Solución documentada con dos flujos activos.

---

## Checklist final

- [ ] La solución `ORION_Expediente` existe en el entorno de capacitación (paso 1).
- [ ] Puede explicar las propiedades obligatorias del contrato de entrada y por qué `entrada_02` lo incumple (paso 2).
- [ ] `ORION_Hijo_ValidarContrato` devuelve un error controlado `E-JSON-01` cuando el texto no es JSON (paso 3).
- [ ] `ORION_Hijo_ValidarContrato` devuelve `incompleta` con la lista de errores cuando el JSON no cumple el contrato (paso 3).
- [ ] `ORION_01_Recepcion` llama al flujo secundario y enruta a flujo, agente o humano (paso 4).
- [ ] La aprobación se crea solo cuando `requiereRevisionHumana` es `true` y el rechazo envía un correo con los comentarios (paso 5).
- [ ] Las cuatro pruebas terminan en **Correcto** y coinciden con la tabla de resultados (paso 6).
- [ ] Ambos flujos tienen descripción y permanecen en la solución (paso 7).

---

## Solución de problemas

| Síntoma | Corrección |
| :--- | :--- |
| `Run a Child Flow` no muestra el flujo secundario | Ambos flujos deben estar en la misma solución y el secundario debe estar guardado y activado. |
| `Parse JSON` rechaza el esquema | Pegar el archivo completo sin modificar; no usar **Generar a partir de ejemplo**, porque pierde las reglas `required`, `enum` y `pattern`. |
| La aprobación no llega | Revisar la bandeja de **Aprobaciones** de Power Automate; la primera aprobación del entorno puede tardar mientras se aprovisiona Dataverse. |
| `requiereRevisionHumana` siempre es `false` | La salida del flujo secundario es texto: la condición debe comparar con el texto `true` y el flujo secundario debe devolver `if(outputs('Revision_Humana'),'true','false')`. |
