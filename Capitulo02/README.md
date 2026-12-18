# Práctica 2. Integración y normalización de evidencias del cambio

## Metadatos

| Atributo | Detalle |
| :--- | :--- |
| **Duración** | **102 minutos** (listas 20, biblioteca 7, lectura y normalización 20, integración 25, resumen y archivo 15, pruebas 15). |
| **Complejidad** | Intermedia. |
| **Nivel Taxonómico de Bloom** | **Aplicar (nivel 3)**: integrar y normalizar datos de dos fuentes con reglas comprobables. |
| **Licencia Requerida** | Microsoft 365 con SharePoint Online y Power Automate (conectores estándar). |
| **Plataformas Principales** | SharePoint Online (listas y biblioteca), Power Automate. |

---

## Descripción General

La información del cambio **CHG-2405** vive en dos listas que mantienen equipos distintos. **ORION_Requerimientos** usa identificadores como `RQ-101`; **ORION_ResultadosQA** registra los casos de prueba con referencias escritas a mano (`rq-102`, `RQ 102`, `RQ103`) y resultados en inglés (`Passed`, `Failed`, `Blocked`). Además hay un caso registrado dos veces, resultados que se contradicen, un requerimiento sin prueba, un requerimiento retirado y una prueba que no corresponde a ningún requerimiento.

En esta práctica construirá un flujo que lee ambas listas, **normaliza** identificadores y estados, las **integra en un JSON común** con datos de **procedencia**, clasifica cada requerimiento y guarda el resultado en una biblioteca de SharePoint con metadatos. Ese archivo es la base de las prácticas 3 a 7.

---

## Objetivos de Aprendizaje

Al finalizar este laboratorio, será capaz de:

- [ ] **Normalizar identificadores y estados** de fuentes con formatos distintos mediante expresiones.
- [ ] **Integrar dos fuentes** en una estructura JSON común validada con un esquema.
- [ ] **Detectar duplicados, contradicciones, ausencias y casos huérfanos** de forma automática.
- [ ] **Conservar la procedencia** de cada dato y guardar el resultado con metadatos en SharePoint.

---

## Prerrequisitos

### Conocimientos Previos

- Haber completado la [Práctica 1](../Capitulo01/README.md): solución `ORION_Expediente` creada.
- Usar `Filter array`, `Select` y `Apply to each` en Power Automate.

### Requisitos de Acceso y Entorno

- Sitio SharePoint de prácticas con permiso para crear listas y bibliotecas (ver [Setup Guide](../SETUP_GUIDE.md)).
- Descargar la carpeta [recursos](https://github.com/Netec-Mx/POWR_AUTO_COP_STDIO_ADV/tree/main/Capitulo02/recursos) de este capítulo.

---

## Entorno de Laboratorio

### Recursos de la práctica

| Archivo | Uso |
| :--- | :--- |
| [ORION_Requerimientos.xlsx](recursos/ORION_Requerimientos.xlsx) / [.csv](recursos/ORION_Requerimientos.csv) | 7 requerimientos para copiar a la lista (Paso 1). |
| [ORION_ResultadosQA.xlsx](recursos/ORION_ResultadosQA.xlsx) / [.csv](recursos/ORION_ResultadosQA.csv) | 9 resultados de prueba para copiar a la lista (Paso 1). |
| [esquema_expediente_integrado.json](recursos/esquema_expediente_integrado.json) | Esquema que valida el JSON integrado (Paso 5). |

### Datos constantes de este laboratorio

| Parámetro | Valor |
| :--- | :--- |
| Lista de requerimientos | `ORION_Requerimientos` |
| Lista de resultados QA | `ORION_ResultadosQA` |
| Biblioteca del expediente | `ExpedienteORION` |
| Flujo | `ORION_02_Integrar` (dentro de la solución `ORION_Expediente`) |
| Archivo de salida | `CHG-2405_expediente_integrado.json` |

**Reglas de clasificación** (en este orden):

| Categoría | Regla |
| :--- | :--- |
| `retirado` | `EstadoReq` es `Retirado` (se conserva, pero no cuenta para cobertura). |
| `ausencia` | No existe ningún caso de prueba con la misma clave. |
| `contradiccion` | Los casos de la misma clave tienen resultados distintos. |
| `duplicado` | El mismo caso (`idCaso`) aparece más de una vez. |
| `con_evidencia` | Tiene casos sin contradicción ni duplicado. |

La **clave** de un identificador se obtiene quitando espacios y guiones y pasando a mayúsculas: `rq-102`, `RQ 102` y `RQ-102` producen `RQ102`.

---

## Instrucciones Paso a Paso

### Paso 1: Crear las dos listas de origen (20 min)

**Objetivo:** Reproducir las dos fuentes con sus diferencias reales de formato.

1. En el sitio SharePoint de prácticas, seleccionar **+ Nuevo > Lista > Lista en blanco**. Nombre: `ORION_Requerimientos`.
2. Mantener la columna **Título** y agregar, todas como **Una línea de texto**, las columnas: `Descripcion`, `Prioridad`, `EstadoReq`, `Componente`, `Responsable`. Escribir los nombres **sin acentos ni espacios** para que el nombre interno sea igual.
3. Abrir [ORION_Requerimientos.xlsx](recursos/ORION_Requerimientos.xlsx) en Excel, copiar las 7 filas de datos (sin encabezados), en la lista seleccionar **Editar en vista de cuadrícula**, hacer clic en la primera celda de **Título** y pegar. Salir de la vista de cuadrícula.
4. Crear otra **Lista en blanco** llamada `ORION_ResultadosQA` con las columnas de **Una línea de texto**: `ReqRef`, `Resultado`, `Ambiente`, `FechaEjecucion`, `Evidencia`.
5. Copiar y pegar las 9 filas de [ORION_ResultadosQA.xlsx](recursos/ORION_ResultadosQA.xlsx) de la misma forma.
6. Comprobar: `ORION_Requerimientos` tiene **7** elementos y `ORION_ResultadosQA` tiene **9**. No corregir los datos: las inconsistencias son parte del ejercicio.

> **Nota técnica:** Si al pegar se desplazan las columnas, comprobar que el orden de columnas de la vista coincide con el del archivo. Las fechas se guardan como texto para no depender de la configuración regional del sitio.

**Resultado esperado:** Dos listas con 7 y 9 elementos, incluidos los valores irregulares (`rq-102`, `RQ 102`, `RQ103`, `rq 107`).

---

### Paso 2: Crear la biblioteca del expediente con metadatos (7 min)

**Objetivo:** Preparar el destino versionado donde se guardarán todos los entregables del curso.

1. Seleccionar **+ Nuevo > Biblioteca de documentos**. Nombre: `ExpedienteORION`.
2. Agregar las columnas:

   | Columna | Tipo | Configuración |
   | :--- | :--- | :--- |
   | `IdCambio` | Una línea de texto | — |
   | `Fuente` | Una línea de texto | Sistema o componente que generó el archivo. |
   | `VersionContrato` | Una línea de texto | — |
   | `EstadoRevision` | Elección | `Borrador`, `En revisión`, `Aprobado`, `Rechazado`. Valor predeterminado `Borrador`. |

3. Abrir **Configuración (engrane) > Configuración de la biblioteca > Configuración de versiones** y comprobar que **Crear versiones principales** está activo. No modificar el límite de versiones.

**Resultado esperado:** Biblioteca `ExpedienteORION` con cuatro columnas de metadatos y control de versiones activo.

---

### Paso 3: Leer y normalizar los resultados QA (20 min)

**Objetivo:** Convertir los resultados de prueba a un formato común.

1. En la solución `ORION_Expediente`, crear un **Flujo de nube > Instantánea** llamado `ORION_02_Integrar` con el disparador **Activar manualmente un flujo** (sin entradas).
2. Agregar **SharePoint > Obtener elementos** (`Get items`), renombrarlo `Obtener_Requerimientos`, con el sitio de prácticas y la lista `ORION_Requerimientos`.
3. Agregar otro **Obtener elementos** llamado `Obtener_ResultadosQA` con la lista `ORION_ResultadosQA`.
4. Agregar **Seleccionar** (`Select`) llamado `Normalizar_QA`. **Desde:** `value` de `Obtener_ResultadosQA`. Cambiar a modo de texto (icono **T**) y usar las asignaciones:

   | Clave | Valor (expresión) |
   | :--- | :--- |
   | `idCaso` | `item()?['Title']` |
   | `referencia` | `item()?['ReqRef']` |
   | `clave` | `toUpper(replace(replace(trim(item()?['ReqRef']),' ',''),'-',''))` |
   | `resultado` | `if(equals(toUpper(trim(item()?['Resultado'])),'PASSED'),'Aprobada',if(equals(toUpper(trim(item()?['Resultado'])),'FAILED'),'Fallida',if(equals(toUpper(trim(item()?['Resultado'])),'BLOCKED'),'Bloqueada','Desconocido')))` |
   | `evidencia` | `item()?['Evidencia']` |

5. Guardar y ejecutar una prueba. En el historial, abrir `Normalizar_QA` y comprobar que las referencias `rq-102` y `RQ 102` producen la misma clave `RQ102`.

**Resultado esperado:** 9 resultados normalizados con `clave` y `resultado` en español.

---

### Paso 4: Integrar requerimientos y evidencias (25 min)

**Objetivo:** Construir un registro por requerimiento con sus evidencias, categoría y procedencia.

1. Antes de `Obtener_Requerimientos`, agregar **Inicializar variable** `varIntegrados`, tipo **Matriz**, valor `[]`.
2. Después de `Normalizar_QA`, agregar **Aplicar a cada uno** (`Apply to each`) renombrado `Por_cada_requerimiento`, sobre `value` de `Obtener_Requerimientos`. En **Configuración**, activar **Control de simultaneidad** con grado **1**.
3. Dentro del bucle, agregar:
   - **Redactar** `Clave_Req`: `toUpper(replace(replace(trim(items('Por_cada_requerimiento')?['Title']),' ',''),'-',''))`
   - **Filtrar matriz** (`Filter array`) `Casos_del_req`: **Desde** = `body('Normalizar_QA')`; en modo avanzado: `@equals(item()?['clave'], outputs('Clave_Req'))`
   - **Seleccionar** `Lista_resultados`: **Desde** = `body('Casos_del_req')`; en modo texto, valor `item()?['resultado']`.
   - **Seleccionar** `Lista_casos`: mismo origen, valor `item()?['idCaso']`.
   - **Seleccionar** `Lista_evidencias`: mismo origen, valor `item()?['evidencia']`.
   - **Redactar** `Categoria`:

     ```text
     if(equals(items('Por_cada_requerimiento')?['EstadoReq'],'Retirado'),'retirado',if(equals(length(body('Casos_del_req')),0),'ausencia',if(greater(length(union(body('Lista_resultados'),body('Lista_resultados'))),1),'contradiccion',if(less(length(union(body('Lista_casos'),body('Lista_casos'))),length(body('Lista_casos'))),'duplicado','con_evidencia'))))
     ```

     > `union(x, x)` devuelve la lista sin repetidos: si tiene menos elementos que la original, hay duplicados.

   - **Redactar** `Registro` con el valor:

     ```json
     {
       "id": "@{trim(items('Por_cada_requerimiento')?['Title'])}",
       "clave": "@{outputs('Clave_Req')}",
       "descripcion": "@{items('Por_cada_requerimiento')?['Descripcion']}",
       "prioridad": "@{items('Por_cada_requerimiento')?['Prioridad']}",
       "estado": "@{items('Por_cada_requerimiento')?['EstadoReq']}",
       "categoria": "@{outputs('Categoria')}",
       "resultados": @{union(body('Lista_resultados'),body('Lista_resultados'))},
       "casos": @{union(body('Lista_casos'),body('Lista_casos'))},
       "evidencias": @{union(body('Lista_evidencias'),body('Lista_evidencias'))},
       "procedencia": { "lista": "ORION_Requerimientos", "idElemento": @{items('Por_cada_requerimiento')?['ID']} }
     }
     ```

   - **Anexar a variable de matriz** `varIntegrados` con la expresión `json(string(outputs('Registro')))`.

     > `json(string(...))` garantiza que se agregue un objeto y no un texto, aunque el diseñador haya guardado `Registro` como cadena.

4. Fuera del bucle, agregar **Seleccionar** `Claves_requerimientos`: **Desde** = `variables('varIntegrados')`, valor en modo texto `item()?['clave']`.
5. Agregar **Filtrar matriz** `Casos_huerfanos`: **Desde** = `body('Normalizar_QA')`; modo avanzado: `@not(contains(body('Claves_requerimientos'), item()?['clave']))`.
6. Agregar **Seleccionar** `Huerfanos`: **Desde** = `body('Casos_huerfanos')`, con las claves `idCaso`, `referencia`, `clave` y `resultado` (valores `item()?['...']`).

**Resultado esperado:** `varIntegrados` contiene 7 registros y `Huerfanos` contiene 1 caso (`TC-08`, referencia `RQ-109`).

---

### Paso 5: Resumir, validar y guardar con procedencia (15 min)

**Objetivo:** Producir el JSON integrado, validarlo contra su esquema y guardarlo con metadatos.

1. Agregar **Redactar** `Expediente_Integrado`:

   ```json
   {
     "versionContrato": "1.0",
     "idCambio": "CHG-2405",
     "generadoEn": "@{utcNow()}",
     "fuentes": [
       { "sistema": "ORION_Requerimientos", "elementos": @{length(body('Obtener_Requerimientos')?['value'])} },
       { "sistema": "ORION_ResultadosQA", "elementos": @{length(body('Obtener_ResultadosQA')?['value'])} }
     ],
     "requerimientos": @{variables('varIntegrados')},
     "huerfanos": @{body('Huerfanos')},
     "resumen": {
       "total": @{length(variables('varIntegrados'))},
       "conEvidencia": @{sub(length(split(string(variables('varIntegrados')),'"categoria":"con_evidencia"')),1)},
       "duplicados": @{sub(length(split(string(variables('varIntegrados')),'"categoria":"duplicado"')),1)},
       "contradicciones": @{sub(length(split(string(variables('varIntegrados')),'"categoria":"contradiccion"')),1)},
       "ausencias": @{sub(length(split(string(variables('varIntegrados')),'"categoria":"ausencia"')),1)},
       "retirados": @{sub(length(split(string(variables('varIntegrados')),'"categoria":"retirado"')),1)},
       "huerfanos": @{length(body('Huerfanos'))}
     }
   }
   ```

   > El conteo divide el texto del arreglo por la etiqueta de categoría: el número de partes menos uno es el número de apariciones.

2. Agregar **Analizar JSON** `Validar_Expediente`: contenido = `json(string(outputs('Expediente_Integrado')))`; esquema = contenido de [esquema_expediente_integrado.json](recursos/esquema_expediente_integrado.json).
3. Agregar **SharePoint > Crear archivo** (`Create file`) renombrado `Crear_Expediente`: biblioteca `ExpedienteORION` (carpeta raíz), nombre `CHG-2405_expediente_integrado.json`, contenido = `string(body('Validar_Expediente'))`.
4. Agregar **SharePoint > Actualizar propiedades del archivo** (`Update file properties`): biblioteca `ExpedienteORION`, **Id** = `ItemId` de `Crear_Expediente`; `IdCambio` = `CHG-2405`; `Fuente` = `ORION_Requerimientos + ORION_ResultadosQA`; `VersionContrato` = `1.0`; `EstadoRevision` = `Borrador`.
5. Al final, agregar **Responder a una aplicación de Power o un flujo** con la salida de texto `resumen` = `string(body('Validar_Expediente')?['resumen'])`. Esto permite llamar a este flujo como secundario.
6. Seleccionar **Guardar**.

> **Nota técnica:** Si el archivo ya existe porque ejecutó el flujo antes, eliminarlo de la biblioteca antes de la siguiente prueba. La Práctica 3 muestra cómo generar nuevas versiones de un mismo archivo con `Update file`.

**Resultado esperado:** El flujo guarda el archivo JSON con sus cuatro metadatos.

---

### Paso 6: Probar y comprobar el resultado (15 min)

**Objetivo:** Confirmar que cada inconsistencia de los datos de origen se detectó.

1. Ejecutar `ORION_02_Integrar` (**Probar > Manualmente**). La ejecución debe terminar en **Correcto**.
2. Abrir `CHG-2405_expediente_integrado.json` en la biblioteca y comprobar la sección `resumen`:

   | total | conEvidencia | duplicados | contradicciones | ausencias | retirados | huerfanos |
   | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
   | 7 | 3 | 1 | 1 | 1 | 1 | 1 |

3. Comprobar la categoría de cada requerimiento:

   | Requerimiento | Categoría | Motivo |
   | :--- | :--- | :--- |
   | RQ-101 | `con_evidencia` | TC-01 aprobada. |
   | RQ-102 | `duplicado` | TC-02 registrado dos veces (`rq-102` y `RQ 102`). |
   | RQ-103 | `contradiccion` | TC-03 aprobada y TC-04 fallida. |
   | RQ-104 | `con_evidencia` | TC-05 fallida: hay evidencia, aunque negativa. |
   | RQ-105 | `ausencia` | Sin caso de prueba. |
   | RQ-106 | `retirado` | Requerimiento retirado con prueba TC-06. |
   | RQ-107 | `con_evidencia` | TC-07 bloqueada. |

4. Comprobar que cada requerimiento tiene `procedencia.idElemento` igual al **ID** del elemento en la lista y que el archivo muestra los metadatos `IdCambio`, `Fuente`, `VersionContrato` y `EstadoRevision`.

**Resultado esperado:** El resumen y las categorías coinciden con las tablas. Conservar el archivo: lo usan las prácticas 3 a 7.

---

## Checklist final

- [ ] `ORION_Requerimientos` tiene 7 elementos y `ORION_ResultadosQA` tiene 9, sin corregir sus inconsistencias (paso 1).
- [ ] La biblioteca `ExpedienteORION` tiene las columnas `IdCambio`, `Fuente`, `VersionContrato` y `EstadoRevision` y control de versiones activo (paso 2).
- [ ] `Normalizar_QA` produce la misma clave `RQ102` para `rq-102` y `RQ 102` y traduce los resultados a `Aprobada`, `Fallida` o `Bloqueada` (paso 3).
- [ ] `varIntegrados` contiene 7 registros con categoría, resultados sin repetir y procedencia (paso 4).
- [ ] `Huerfanos` contiene solo `TC-08` con referencia `RQ-109` (paso 4).
- [ ] `Validar_Expediente` valida el JSON contra el esquema y el archivo se guarda con sus metadatos (paso 5).
- [ ] El resumen es 7 / 3 / 1 / 1 / 1 / 1 / 1 y cada categoría coincide con la tabla de comprobación (paso 6).

---

## Solución de problemas

| Síntoma | Corrección |
| :--- | :--- |
| `item()?['ReqRef']` devuelve vacío | El nombre interno de la columna no es `ReqRef`. Revisarlo en **Configuración de la lista > columna** (parte final de la URL, `Field=`) y usar ese nombre. |
| Todas las categorías son `ausencia` | La expresión de `Clave_Req` y la de `Normalizar_QA` deben aplicar exactamente las mismas transformaciones. |
| `Validar_Expediente` falla con `Invalid type` | Un valor numérico quedó entre comillas o un arreglo se insertó como texto. Revisar que `resultados`, `casos`, `evidencias` e `idElemento` no estén entre comillas. |
| `Crear archivo` falla porque el archivo existe | Eliminar el archivo anterior de la biblioteca y volver a ejecutar. |
