# Práctica 3. Reporte de avance y comunicación controlada

## Metadatos

| Atributo | Detalle |
| :--- | :--- |
| **Duración** | **102 minutos** (lectura y tabla 18, reportes 20, versionado 15, ciclo de aprobación 20, cierre y envío 10, pruebas 14, comprobación 5). |
| **Complejidad** | Intermedia. |
| **Nivel Taxonómico de Bloom** | **Aplicar (nivel 3)**: generar, versionar y controlar comunicaciones técnicas. |
| **Licencia Requerida** | Microsoft 365 con SharePoint Online, Exchange Online y Power Automate (conectores estándar); Approvals con Dataverse. |
| **Plataformas Principales** | Power Automate, SharePoint Online (biblioteca versionada), Approvals, Office 365 Outlook. |

---

## Descripción General

El responsable del cambio **CHG-2405** necesita dos comunicaciones distintas a partir de la misma información: un **reporte técnico** para el equipo (con identificadores, casos y procedencia) y un **reporte ejecutivo** breve y sin jerga para la dirección. Ninguna comunicación debe salir sin que una persona la revise, y cada corrección debe quedar registrada.

En esta práctica construirá un flujo que lee el expediente integrado de la Práctica 2, genera ambos reportes y un **contenido para presentación**, los guarda en la biblioteca **versionada**, los somete a **aprobación** y, si se rechazan, los **reprocesa** incorporando las observaciones. Solo después de la aprobación se envía el correo de prueba.

---

## Objetivos de Aprendizaje

Al finalizar este laboratorio, será capaz de:

- [ ] **Generar reportes técnicos y ejecutivos** desde un mismo JSON con plantillas HTML.
- [ ] **Versionar entregables** en una biblioteca de SharePoint con `Create file` y `Update file`.
- [ ] **Controlar la comunicación** con un ciclo de aprobación, rechazo y reprocesamiento.
- [ ] **Enviar correos de prueba** solo después de la aprobación humana.

---

## Prerrequisitos

### Conocimientos Previos

- Haber completado la [Práctica 2](../Capitulo02/README.md): existe `CHG-2405_expediente_integrado.json` en la biblioteca `ExpedienteORION`.
- Usar variables y el bucle **Hacer hasta** (`Do until`) en Power Automate.

### Requisitos de Acceso y Entorno

- Buzón de Exchange Online del participante (se envía el correo de prueba a sí mismo).
- Approvals funcionando en el entorno (validado en la [Práctica 1](../Capitulo01/README.md)).

---

## Entorno de Laboratorio

### Recursos de la práctica

| Archivo | Uso |
| :--- | :--- |
| [plantilla_reporte_tecnico.html](recursos/plantilla_reporte_tecnico.html) | Estructura del reporte técnico (Paso 2). |
| [plantilla_reporte_ejecutivo.html](recursos/plantilla_reporte_ejecutivo.html) | Estructura del reporte ejecutivo (Paso 2). |

### Datos constantes de este laboratorio

| Parámetro | Valor |
| :--- | :--- |
| Flujo | `ORION_03_Reporte` (dentro de la solución `ORION_Expediente`) |
| Archivo de entrada | `ExpedienteORION/CHG-2405_expediente_integrado.json` |
| Reporte técnico | `CHG-2405_reporte_tecnico.html` (un solo archivo con versiones) |
| Contenido para presentación | `CHG-2405_contenido_presentacion.txt` |
| Intentos máximos de revisión | 2 |

---

## Instrucciones Paso a Paso

### Paso 1: Leer el expediente y preparar la tabla de detalle (18 min)

**Objetivo:** Obtener los datos integrados y convertirlos en una tabla legible.

1. En la solución `ORION_Expediente`, crear un **Flujo de nube > Instantánea** `ORION_03_Reporte` con el disparador **Activar manualmente un flujo**.
2. Agregar **SharePoint > Obtener contenido de archivo usando la ruta** (`Get file content using path`) renombrado `Obtener_Expediente`: sitio de prácticas, ruta `/ExpedienteORION/CHG-2405_expediente_integrado.json`. En **Parámetros avanzados**, establecer **Inferir tipo de contenido** (`Infer Content Type`) en **No**.
3. Agregar **Redactar** `Expediente`:

   ```text
   json(base64ToString(body('Obtener_Expediente')?['$content']))
   ```

4. Agregar **Seleccionar** `Filas_Detalle`: **Desde** = `outputs('Expediente')?['requerimientos']`, con las columnas:

   | Clave | Valor (expresión) |
   | :--- | :--- |
   | `Requerimiento` | `item()?['id']` |
   | `Categoría` | `item()?['categoria']` |
   | `Resultados` | `join(item()?['resultados'],', ')` |
   | `Casos` | `join(item()?['casos'],', ')` |
   | `Procedencia` | `concat(item()?['procedencia']?['lista'],' #',item()?['procedencia']?['idElemento'])` |

5. Agregar **Crear tabla HTML** (`Create HTML table`) `Tabla_Detalle` desde `body('Filas_Detalle')` con columnas **Automáticas**.
6. Agregar cinco **Inicializar variable**: `varVersion` (Entero, `1`), `varDecision` (Cadena, vacío), `varObservaciones` (Cadena, `Sin observaciones`), `varArchivoId` (Cadena, vacío) y `varItemId` (Entero, `0`).

**Resultado esperado:** Una ejecución de prueba muestra en `Tabla_Detalle` una tabla HTML de 7 filas.

---

### Paso 2: Construir los reportes técnico y ejecutivo (20 min)

**Objetivo:** Generar dos comunicaciones con el mismo origen y distinto público.

1. Agregar **Hacer hasta** (`Do until`) renombrado `Ciclo_Revision`. Condición en modo avanzado:

   ```text
   @or(equals(variables('varDecision'),'Approve'),greater(variables('varVersion'),2))
   ```

   En **Cambiar límites**, establecer **Recuento** = `3`.
2. Dentro del bucle, agregar **Redactar** `Reporte_Tecnico`. Copiar el contenido de [plantilla_reporte_tecnico.html](recursos/plantilla_reporte_tecnico.html) y reemplazar cada marcador `{...}` por el valor dinámico:

   | Marcador | Valor |
   | :--- | :--- |
   | `{idCambio}` | `outputs('Expediente')?['idCambio']` |
   | `{version}` | `variables('varVersion')` |
   | `{fecha}` | `convertFromUtc(utcNow(),'Central Standard Time (Mexico)','yyyy-MM-dd HH:mm')` |
   | `{totalRequerimientos}` / `{totalCasos}` | `outputs('Expediente')?['fuentes'][0]?['elementos']` / `outputs('Expediente')?['fuentes'][1]?['elementos']` |
   | `{conEvidencia}`, `{duplicados}`, `{contradicciones}`, `{ausencias}`, `{retirados}`, `{huerfanos}` | `outputs('Expediente')?['resumen']?['<nombre>']` |
   | `{tablaDetalle}` | salida de `Tabla_Detalle` |

   Agregar al final la línea `<p><strong>Observaciones de la revisión anterior:</strong> @{variables('varObservaciones')}</p>`.
3. Agregar **Redactar** `Reporte_Ejecutivo` con [plantilla_reporte_ejecutivo.html](recursos/plantilla_reporte_ejecutivo.html). Para `{pendientes}` usar:

   ```text
   add(add(outputs('Expediente')?['resumen']?['contradicciones'],outputs('Expediente')?['resumen']?['ausencias']),outputs('Expediente')?['resumen']?['huerfanos'])
   ```

4. Agregar **Redactar** `Contenido_Presentacion` con tres diapositivas en texto:

   ```text
   Diapositiva 1. Avance del cambio @{outputs('Expediente')?['idCambio']}
   - @{outputs('Expediente')?['resumen']?['total']} requerimientos revisados
   - @{outputs('Expediente')?['resumen']?['conEvidencia']} con evidencia de prueba

   Diapositiva 2. Puntos que requieren decisión
   - Contradicciones: @{outputs('Expediente')?['resumen']?['contradicciones']}
   - Sin prueba: @{outputs('Expediente')?['resumen']?['ausencias']}
   - Pruebas sin requerimiento: @{outputs('Expediente')?['resumen']?['huerfanos']}

   Diapositiva 3. Siguiente paso
   - Resolver los puntos anteriores antes de liberar la versión 3.0
   ```

**Resultado esperado:** Tres contenidos generados con los mismos números del resumen.

---

### Paso 3: Guardar el reporte en la biblioteca versionada (15 min)

**Objetivo:** Conservar cada versión del reporte en lugar de crear archivos sueltos.

1. Dentro del bucle, después de los **Redactar**, agregar una **Condición** `Primera_Version`: `varArchivoId` **es igual a** (vacío).
2. Rama **Verdadero**:
   - **SharePoint > Crear archivo** `Crear_Reporte`: biblioteca `ExpedienteORION`, nombre `CHG-2405_reporte_tecnico.html`, contenido = `Reporte_Tecnico`.
   - **Establecer variable** `varArchivoId` = `Id` de `Crear_Reporte`.
   - **Establecer variable** `varItemId` = `ItemId` de `Crear_Reporte`.
3. Rama **Falso**:
   - **SharePoint > Actualizar archivo** (`Update file`): sitio de prácticas, **Identificador de archivo** = `varArchivoId`, contenido = `Reporte_Tecnico`. SharePoint crea una versión nueva del mismo archivo.
4. Después de la condición, agregar **SharePoint > Actualizar propiedades del archivo**: biblioteca `ExpedienteORION`, **Id** = `varItemId`, `IdCambio` = `CHG-2405`, `Fuente` = `ORION_03_Reporte`, `VersionContrato` = `1.0`, `EstadoRevision` = `En revisión`.

> **Nota técnica:** Si `CHG-2405_reporte_tecnico.html` ya existe de una ejecución anterior, eliminarlo antes de probar: `Crear archivo` se usa solo para la primera versión.

**Resultado esperado:** El primer ciclo crea el archivo; los siguientes agregan versiones.

---

### Paso 4: Agregar el ciclo de aprobación y reprocesamiento (20 min)

**Objetivo:** Ninguna comunicación avanza sin revisión; un rechazo genera una versión corregida.

1. Dentro del bucle, después de actualizar propiedades, agregar **Iniciar y esperar una aprobación** `Aprobar_Reporte`:
   - Tipo: **Aprobar/Rechazar: primero en responder**.
   - Título: `Reporte CHG-2405 versión @{variables('varVersion')}`.
   - Asignada a: su propio correo.
   - Detalles: `Reporte_Ejecutivo` y la frase `Reporte técnico en ExpedienteORION/CHG-2405_reporte_tecnico.html`.
2. Agregar **Establecer variable** `varDecision` = `Resultado` (`Outcome`) de `Aprobar_Reporte`.
3. Agregar una **Condición** `Rechazado`: `varDecision` **es igual a** `Reject`.
   - **Verdadero**: **Establecer variable** `varObservaciones` = `body('Aprobar_Reporte')?['responses'][0]?['comments']`; **Incrementar variable** `varVersion` en `1`.

**Resultado esperado:** El bucle termina al aprobar o después de dos rechazos.

---

### Paso 5: Cerrar el ciclo y comunicar (10 min)

**Objetivo:** Enviar solo lo aprobado y dejar el estado final en los metadatos.

1. Después del bucle, agregar una **Condición** `Aprobado`: `varDecision` **es igual a** `Approve`.
2. Rama **Verdadero**:
   - **Actualizar propiedades del archivo** (Id = `varItemId`) con `EstadoRevision` = `Aprobado`.
   - **Crear archivo** `CHG-2405_contenido_presentacion.txt` con `Contenido_Presentacion`.
   - **Office 365 Outlook > Enviar un correo electrónico (V2)**: para = su propio correo; asunto `ORION | Avance CHG-2405 (PRUEBA)`; cuerpo = `Reporte_Ejecutivo`.
3. Rama **Falso**:
   - **Actualizar propiedades del archivo** con `EstadoRevision` = `Rechazado`.
   - **Enviar un correo electrónico (V2)** a su propio correo, asunto `ORION | Reporte CHG-2405 rechazado dos veces`, cuerpo con `varObservaciones`.
4. Seleccionar **Guardar**.

**Resultado esperado:** El flujo solo envía el reporte ejecutivo cuando fue aprobado.

---

### Paso 6: Probar rechazo, reprocesamiento y aprobación (14 min)

**Objetivo:** Recorrer el ciclo completo.

1. Ejecutar `ORION_03_Reporte`.
2. En **Power Automate > Aprobaciones** (o en Outlook/Teams), abrir `Reporte CHG-2405 versión 1`, seleccionar **Rechazar** y escribir el comentario `Agregar fecha de corte y responsable del cambio`.
3. Esperar la nueva solicitud `Reporte CHG-2405 versión 2` y **Aprobarla**.
4. Esperar a que la ejecución termine en **Correcto**.

**Resultado esperado:** Una ejecución con dos aprobaciones: la primera rechazada y la segunda aprobada.

---

### Paso 7: Comprobar la trazabilidad de la comunicación (5 min)

**Objetivo:** Confirmar que el resultado es auditable.

1. En `ExpedienteORION`, seleccionar `CHG-2405_reporte_tecnico.html` > **...** > **Historial de versiones**. Deben aparecer al menos dos versiones; abrir la última y comprobar que contiene `versión 2` y el comentario del rechazo.
2. Comprobar `EstadoRevision` = `Aprobado` y que existe `CHG-2405_contenido_presentacion.txt`.
3. En Outlook, comprobar el correo `ORION | Avance CHG-2405 (PRUEBA)` con el reporte ejecutivo: no debe contener identificadores como `RQ-` ni `TC-`.

**Resultado esperado:** Historial de versiones, metadatos y correo coherentes entre sí.

---

## Checklist final

- [ ] `Tabla_Detalle` muestra 7 requerimientos con su procedencia (paso 1).
- [ ] El reporte técnico incluye identificadores y resumen; el ejecutivo no contiene identificadores técnicos (paso 2).
- [ ] La primera versión se crea con `Crear archivo` y las siguientes con `Actualizar archivo` (paso 3).
- [ ] El rechazo guarda el comentario del revisor y genera la versión 2 (paso 4).
- [ ] El correo de prueba se envía solo después de la aprobación y `EstadoRevision` queda en `Aprobado` (paso 5).
- [ ] La prueba recorre rechazo y aprobación en una sola ejecución (paso 6).
- [ ] El **Historial de versiones** muestra al menos dos versiones y la última contiene la observación del rechazo (paso 7).

---

## Solución de problemas

| Síntoma | Corrección |
| :--- | :--- |
| `base64ToString` falla | Revisar que **Inferir tipo de contenido** esté en **No** en `Obtener_Expediente`. |
| `Crear archivo` falla en la primera vuelta | El archivo ya existe: eliminarlo de la biblioteca y ejecutar de nuevo. |
| El bucle no termina después de aprobar | La condición del **Hacer hasta** compara con `Approve` (en inglés), que es el valor real de `Outcome`. |
| No hay comentario en la versión 2 | El comentario se toma de `responses[0].comments`; escribirlo antes de seleccionar **Rechazar**. |
| No llega el correo | Revisar la carpeta de correo no deseado y que la conexión de Outlook use la cuenta del curso. |
