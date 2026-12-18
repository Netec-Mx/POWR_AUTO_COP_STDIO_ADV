# Práctica 7. Expediente automatizado de principio a fin y desvíos controlados

## Metadatos

| Atributo | Detalle |
| :--- | :--- |
| **Duración** | **102 minutos** (bitácora 8, estructura del orquestador 15, prevención de duplicados 15, validación y desvío humano 15, ramas de proceso 17, recuperación ante fallas 10, pruebas en dos corridas 15, comprobación 7). |
| **Complejidad** | Avanzada. |
| **Nivel Taxonómico de Bloom** | **Crear (nivel 6)**: integrar los componentes del curso en un proceso completo y resiliente. |
| **Licencia Requerida** | Igual que la Práctica 4. |
| **Plataformas Principales** | Power Automate, Microsoft Copilot Studio, SharePoint Online, Approvals, Office 365 Outlook. |

---

## Descripción General

Hasta ahora cada componente del expediente de **CHG-2405** se ejecutó por separado. En operación real llegan **lotes de solicitudes**: algunas repetidas, otras incompletas, algunas críticas que una persona debe autorizar, y a veces un servicio falla a la mitad.

En esta práctica construirá el **orquestador** del expediente. Procesa un lote de solicitudes de principio a fin: **evita duplicados** con una bitácora, **reutiliza el validador** de la Práctica 1, **desvía a una persona** las solicitudes críticas (aprobar, rechazar y reprocesar), envía cada tarea al componente correcto y **se recupera de fallas técnicas** sin repetir lo que ya terminó.

---

## Objetivos de Aprendizaje

Al finalizar este laboratorio, será capaz de:

- [ ] **Orquestar** solicitudes técnicas reutilizando flujos secundarios, el agente y aprobaciones.
- [ ] **Prevenir duplicados** con una bitácora y reglas de idempotencia.
- [ ] **Gestionar desvíos humanos** de aprobación, rechazo y reprocesamiento.
- [ ] **Recuperarse de fallas técnicas** reintentando solo lo pendiente.

---

## Prerrequisitos

### Conocimientos Previos

- Haber completado las prácticas [1](../Capitulo01/README.md), [2](../Capitulo02/README.md) y [4](../Capitulo04/README.md): flujo secundario `ORION_Hijo_ValidarContrato`, expediente integrado y agente publicado.

### Requisitos de Acceso y Entorno

- Los mismos de la Práctica 4.
- Descargar la carpeta [recursos](https://github.com/Netec-Mx/POWR_AUTO_COP_STDIO_ADV/tree/main/Capitulo07/recursos) de este capítulo.

---

## Entorno de Laboratorio

### Recursos de la práctica

| Archivo | Uso |
| :--- | :--- |
| [lote_solicitudes.json](recursos/lote_solicitudes.json) | Lote de 5 solicitudes para las dos corridas (Paso 7). |

Contenido del lote:

| # | idSolicitud | tipoTarea | Particularidad |
| :---: | :--- | :--- | :--- |
| 1 | EXP-101 | especificacion | Válida. |
| 2 | EXP-101 | especificacion | **Duplicada** de la anterior. |
| 3 | EXP-102 | criterios | **Incompleta**: sin `idCambio` y sin fuentes. |
| 4 | EXP-103 | criterios | Válida; se usa para **simular una falla técnica**. |
| 5 | EXP-104 | reporte | Válida y **crítica**: requiere aprobación humana. |

### Datos constantes de este laboratorio

| Parámetro | Valor |
| :--- | :--- |
| Lista de bitácora | `ORION_Bitacora` |
| Flujo | `ORION_07_Orquestador` (dentro de la solución `ORION_Expediente`) |

**Reglas de idempotencia:**

| Estado en bitácora | ¿Se procesa de nuevo? |
| :--- | :--- |
| (no existe) | Sí: se crea el registro. |
| `Completada` o `Invalida` | No: se informa como omitida. |
| `Rechazada` o `Error tecnico` | Sí: se reutiliza el mismo registro y se incrementa `Intentos`. |

---

## Instrucciones Paso a Paso

### Paso 1: Crear la bitácora del expediente (8 min)

**Objetivo:** Tener un registro único por solicitud para evitar duplicados.

1. En el sitio de prácticas, crear la **Lista en blanco** `ORION_Bitacora`. Usar la columna **Título** para el `idSolicitud`.
2. Agregar las columnas:

   | Columna | Tipo | Configuración |
   | :--- | :--- | :--- |
   | `TipoTarea` | Una línea de texto | — |
   | `Estado` | Elección | `En proceso`, `Completada`, `Invalida`, `Rechazada`, `Error tecnico`. |
   | `Intentos` | Número | Sin decimales, valor predeterminado `0`. |
   | `Detalle` | Varias líneas de texto | Texto sin formato. |

**Resultado esperado:** Lista `ORION_Bitacora` vacía con cuatro columnas.

---

### Paso 2: Crear la estructura del orquestador (15 min)

**Objetivo:** Recorrer el lote en orden y acumular un resumen de la corrida.

1. En la solución `ORION_Expediente`, crear un **Flujo de nube > Instantánea** `ORION_07_Orquestador` con **Activar manualmente un flujo** y dos entradas: **Texto** `lote` y **Sí/No** `simularFalla`.
2. Agregar **Inicializar variable** `varResumen` (Matriz, `[]`) y `varItemId` (Entero, `0`).
3. Agregar **Aplicar a cada uno** `Por_cada_solicitud` sobre `json(triggerBody()?['text'])`. En **Configuración**, activar **Control de simultaneidad** con grado **1**: el orden es necesario para detectar duplicados dentro del mismo lote.
4. Dentro del bucle, agregar **Redactar** `Id_Solicitud` = `coalesce(items('Por_cada_solicitud')?['idSolicitud'],'desconocido')`.

**Resultado esperado:** El flujo recorre las 5 solicitudes una por una.

---

### Paso 3: Prevenir duplicados con la bitácora (15 min)

**Objetivo:** No procesar dos veces lo que ya terminó.

1. Dentro del bucle, agregar **SharePoint > Obtener elementos** `Buscar_En_Bitacora`: lista `ORION_Bitacora`, **Consulta de filtro** `Title eq '@{outputs('Id_Solicitud')}'`, **Recuento superior** `1`.
2. Agregar **Redactar** `Estado_Previo` = `if(empty(body('Buscar_En_Bitacora')?['value']),'nuevo',first(body('Buscar_En_Bitacora')?['value'])?['Estado']?['Value'])`.
3. Agregar una **Condición** `Ya_Procesada`: `or(equals(outputs('Estado_Previo'),'Completada'),equals(outputs('Estado_Previo'),'Invalida'))` **es igual a** `true`.
   - **Verdadero**: **Anexar a variable de matriz** `varResumen` con `{"idSolicitud":"@{outputs('Id_Solicitud')}","resultado":"Omitida: ya registrada como @{outputs('Estado_Previo')}"}`.
   - **Falso**: continuar con los pasos 4 a 6 dentro de esta rama.
4. En la rama **Falso**, agregar una **Condición** `Es_Nueva`: `Estado_Previo` es igual a `nuevo`.
   - **Verdadero**: **Crear elemento** en `ORION_Bitacora` con `Título` = `Id_Solicitud`, `TipoTarea` = `items('Por_cada_solicitud')?['tipoTarea']`, `Estado` = `En proceso`, `Intentos` = `1`; **Establecer variable** `varItemId` = `ID` del elemento creado.
   - **Falso**: **Establecer variable** `varItemId` = `first(body('Buscar_En_Bitacora')?['value'])?['ID']`; **Actualizar elemento** con ese ID, `Estado` = `En proceso`, `Intentos` = `add(first(body('Buscar_En_Bitacora')?['value'])?['Intentos'],1)`.

**Resultado esperado:** Cada solicitud nueva o reprocesable tiene un único registro en la bitácora.

---

### Paso 4: Validar y desviar a revisión humana (15 min)

**Objetivo:** Reutilizar el validador y pedir autorización para lo crítico.

1. En la rama **Falso** de `Ya_Procesada`, después de `Es_Nueva`, agregar **Ejecutar un flujo secundario** `Validar_Solicitud` con `ORION_Hijo_ValidarContrato` y la entrada `string(items('Por_cada_solicitud'))`.
2. Agregar una **Condición** `Es_Valida`: `estado` de `Validar_Solicitud` es igual a `procesable`.
   - **Falso**: **Actualizar elemento** (`varItemId`) con `Estado` = `Invalida` y `Detalle` = `contratoSalida`; anexar a `varResumen` `Invalida`.
   - **Verdadero**: continuar con el punto 3.
3. En **Verdadero**, agregar una **Condición** `Requiere_Humano`: `requiereRevisionHumana` es igual a `true` (texto).
   - **Verdadero**: **Iniciar y esperar una aprobación** `Autorizar_Critica` asignada a su correo, título `Solicitud crítica @{outputs('Id_Solicitud')}`, detalles = `string(items('Por_cada_solicitud'))`.
4. Después de `Requiere_Humano`, agregar **Redactar** `Autorizada` = `or(not(equals(body('Validar_Solicitud')?['requiererevisionhumana'],'true')),equals(body('Autorizar_Critica')?['outcome'],'Approve'))`. En **Ejecutar después**, marcar **es correcto** y **se omite**.
5. Agregar una **Condición** `Puede_Continuar`: `Autorizada` es igual a `true`.
   - **Falso**: **Actualizar elemento** con `Estado` = `Rechazada` y `Detalle` = comentarios de `Autorizar_Critica` (`body('Autorizar_Critica')?['responses'][0]?['comments']`); anexar `Rechazada` a `varResumen`.

**Resultado esperado:** Las inválidas se registran sin procesar y las críticas esperan una decisión.

---

### Paso 5: Enviar cada tarea a su componente (17 min)

**Objetivo:** Ejecutar la tarea correcta dentro de un ámbito que pueda recuperarse.

1. En la rama **Verdadero** de `Puede_Continuar`, agregar un **Ámbito** `Procesar`.
2. Dentro, agregar **Redactar** `Punto_De_Falla`:

   ```text
   if(and(triggerBody()?['boolean'],equals(outputs('Id_Solicitud'),'EXP-103')),div(1,0),'sin falla')
   ```

   > Con `simularFalla` = **Sí**, la división entre cero provoca una falla técnica real solo en EXP-103.

3. Agregar un **Modificador** sobre `items('Por_cada_solicitud')?['tipoTarea']`:
   - Caso `especificacion` y caso `criterios` (dos casos con las mismas acciones; cambiar `TAREA:`):
     - **Obtener contenido de archivo usando la ruta** del expediente integrado (**Inferir tipo de contenido** = **No**).
     - **Execute Agent and wait** con el agente `ORION Redactor Técnico` y el mensaje:

       ```text
       TAREA: especificacion
       CONTRATO: 1.0
       <<<EVIDENCIA
       @{json(base64ToString(body('Obtener_contenido_de_archivo_usando_la_ruta')?['$content']))?['requerimientos']}
       EVIDENCIA>>>
       ```

       (en el caso `criterios`, `TAREA: criterios`; seleccionar el contenido del archivo desde el contenido dinámico si el nombre de la acción es distinto).
     - **Analizar JSON** de `lastResponse` con un esquema mínimo `{"type":"object","required":["tipo","fuentesCitadas"]}`.
     - **Crear archivo** `@{outputs('Id_Solicitud')}_@{items('Por_cada_solicitud')?['tipoTarea']}.json` en `ExpedienteORION` con `lastResponse`.
   - Caso `reporte`:
     - **Enviar un correo electrónico (V2)** a su correo, asunto `ORION | Reporte @{outputs('Id_Solicitud')} (PRUEBA)`, cuerpo con el resumen del expediente integrado.
4. Al final del ámbito, **Actualizar elemento** (`varItemId`) con `Estado` = `Completada` y `Detalle` = `Procesada por @{items('Por_cada_solicitud')?['tipoTarea']}`; anexar `Completada` a `varResumen`.

**Resultado esperado:** Cada tipo de tarea llega a su componente y la bitácora se actualiza al terminar.

---

### Paso 6: Recuperarse de fallas técnicas (10 min)

**Objetivo:** Que una falla no detenga el lote ni deje registros en estado ambiguo.

1. Debajo de `Procesar`, agregar un **Ámbito** `Recuperar` con **Ejecutar después** = **tiene errores** y **ha agotado el tiempo de espera**.
2. Dentro, agregar:
   - **Actualizar elemento** (`varItemId`) con `Estado` = `Error tecnico` y `Detalle` = `string(result('Procesar'))` recortado con `substring(string(result('Procesar')),0,min(length(string(result('Procesar'))),2000))`.
   - **Enviar un correo electrónico (V2)** a su correo, asunto `ORION | Error técnico en @{outputs('Id_Solicitud')}`, indicando que se reprocesará en la siguiente corrida.
   - **Anexar a variable de matriz** `varResumen` con `Error tecnico`.
3. Después del bucle `Por_cada_solicitud` (con **Ejecutar después** = **es correcto** y **tiene errores**), agregar **Crear tabla HTML** desde `varResumen` y **Enviar un correo electrónico (V2)** a su correo con asunto `ORION | Resumen de corrida` y la tabla.
4. Seleccionar **Guardar**.

**Resultado esperado:** Una falla en una solicitud se registra y el lote continúa con las demás.

---

### Paso 7: Probar dos corridas del lote (15 min)

**Objetivo:** Comprobar duplicados, desvíos y recuperación.

1. **Corrida 1:** ejecutar con `lote` = contenido de [lote_solicitudes.json](recursos/lote_solicitudes.json) y `simularFalla` = **Sí**. Cuando llegue la aprobación `Solicitud crítica EXP-104`, **Rechazarla** con el comentario `Falta confirmar la fecha de corte`.
2. Comprobar el correo **Resumen de corrida**:

   | idSolicitud | Resultado corrida 1 |
   | :--- | :--- |
   | EXP-101 | Completada |
   | EXP-101 | Omitida: ya registrada como Completada |
   | EXP-102 | Invalida |
   | EXP-103 | Error tecnico |
   | EXP-104 | Rechazada |

3. **Corrida 2:** ejecutar con el mismo `lote` y `simularFalla` = **No**. **Aprobar** `Solicitud crítica EXP-104`.
4. Comprobar el nuevo resumen:

   | idSolicitud | Resultado corrida 2 |
   | :--- | :--- |
   | EXP-101 | Omitida: ya registrada como Completada |
   | EXP-101 | Omitida: ya registrada como Completada |
   | EXP-102 | Omitida: ya registrada como Invalida |
   | EXP-103 | Completada |
   | EXP-104 | Completada |

**Resultado esperado:** La segunda corrida procesa solo lo pendiente (EXP-103 y EXP-104).

---

### Paso 8: Comprobar el expediente final (7 min)

**Objetivo:** Confirmar que no hay duplicados y que todo es trazable.

1. Abrir `ORION_Bitacora`: debe tener **4** elementos (uno por `idSolicitud`, ninguno duplicado).
2. Comprobar `Intentos`: EXP-101 = `1`, EXP-102 = `1`, EXP-103 = `2`, EXP-104 = `2`.
3. En `ExpedienteORION`, comprobar que existen `EXP-101_especificacion.json` y `EXP-103_criterios.json`, cada uno **una sola vez**.

**Resultado esperado:** Bitácora sin duplicados, reintentos registrados y entregables únicos.

---

## Checklist final

- [ ] `ORION_Bitacora` existe con `Estado`, `Intentos` y `Detalle` (paso 1).
- [ ] El orquestador recorre el lote con simultaneidad 1 (paso 2).
- [ ] La segunda aparición de EXP-101 se omite en la misma corrida (paso 3).
- [ ] EXP-102 se registra como `Invalida` usando el validador de la Práctica 1 (paso 4).
- [ ] EXP-104 espera aprobación; el rechazo queda en `Detalle` con el comentario (paso 4).
- [ ] Cada tipo de tarea llega a su componente (agente o correo) (paso 5).
- [ ] La falla simulada de EXP-103 queda como `Error tecnico` sin detener el lote (paso 6).
- [ ] La corrida 2 procesa solo EXP-103 y EXP-104 (paso 7).
- [ ] La bitácora tiene 4 elementos con los intentos esperados y no hay entregables duplicados (paso 8).

---

## Solución de problemas

| Síntoma | Corrección |
| :--- | :--- |
| Se crean dos registros de EXP-101 | La simultaneidad de `Por_cada_solicitud` no está en **1**. |
| `Estado_Previo` falla | Para columnas de elección, el valor está en `['Estado']['Value']`. Si su lista usa otro nombre interno, seleccionarlo desde el contenido dinámico. |
| `Recuperar` no se ejecuta | Revisar que su **Ejecutar después** tenga marcado **tiene errores** respecto a `Procesar`. |
| El flujo termina en error aunque todo se registró | Es normal si `Procesar` falló en una solicitud: el estado del bucle refleja esa falla. Revisar que el correo de resumen se envió (Paso 6, punto 3). |
| `Execute Agent and wait` devuelve error 409 | Volver a ejecutar la corrida: la solicitud quedará como `Error tecnico` y se reprocesará. |
