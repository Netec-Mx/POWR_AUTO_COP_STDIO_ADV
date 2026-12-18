# Práctica 6. Integración y entrega continuas de la solución técnica

## Metadatos

| Atributo | Detalle |
| :--- | :--- |
| **Duración** | **102 minutos** (repositorio 15, fuente del pipeline 7, flujo generador 25, revisión técnica 20, versionado 10, validación o ejecución 15, registro 10). |
| **Complejidad** | Avanzada. |
| **Nivel Taxonómico de Bloom** | **Evaluar (nivel 5)**: revisar un pipeline generado por IA antes de versionarlo y ejecutarlo. |
| **Licencia Requerida** | Igual que la Práctica 4, más Azure DevOps Services con nivel de acceso **Basic** (el nivel Stakeholder no permite crear ni editar pipelines). La ejecución requiere paralelismo hospedado concedido o un agente propio. |
| **Plataformas Principales** | Microsoft Copilot Studio, Power Automate, Azure Repos y Azure Pipelines. |

---

## Descripción General

El cambio **CHG-2405** debe entregarse con un pipeline de integración continua. El equipo quiere aprovechar IA para generarlo, pero una definición YAML incorrecta puede desplegar donde no debe, ocultar pruebas fallidas o exponer secretos. Por eso el pipeline generado **se revisa con reglas explícitas y por una persona** antes de entrar al repositorio.

En esta práctica cargará el código de ejemplo `orion-notificaciones` en **Azure Repos**, pedirá al agente un pipeline basado solo en el documento **FT-01**, aplicará una **revisión automática** (elementos obligatorios y prohibidos) y una **aprobación humana**, versionará el YAML y lo validará en **Azure Pipelines**. Si la organización tiene capacidad de ejecución, ejecutará el pipeline; si no, documentará el resultado como **no ejecutado** con su causa.

---

## Objetivos de Aprendizaje

Al finalizar este laboratorio, será capaz de:

- [ ] **Generar una definición de Azure Pipelines** con un agente a partir de un documento fuente.
- [ ] **Revisar automáticamente** el YAML con elementos obligatorios y prohibidos.
- [ ] **Versionar el pipeline aprobado** en Azure Repos.
- [ ] **Validar y, si existe infraestructura, ejecutar** el pipeline, documentando el resultado real.

---

## Prerrequisitos

### Conocimientos Previos

- Haber completado la [Práctica 4](../Capitulo04/README.md).
- Conceptos básicos de Git (rama, commit) y de YAML.

### Requisitos de Acceso y Entorno

- Organización de [Azure DevOps](https://dev.azure.com/) con un proyecto donde pueda crear repositorios y pipelines (ver [Setup Guide](../SETUP_GUIDE.md)).
- Descargar la carpeta [recursos](https://github.com/Netec-Mx/POWR_AUTO_COP_STDIO_ADV/tree/main/Capitulo06/recursos) de este capítulo.

---

## Entorno de Laboratorio

### Especificaciones de Software y Servicios Cloud

| Herramienta / Servicio | Versión / Release | Enlace Oficial | Uso en la práctica |
| :--- | :--- | :--- | :--- |
| Azure Repos | Azure DevOps Services vigente. | [Documentación](https://learn.microsoft.com/en-us/azure/devops/repos/git/) | Repositorio `orion-notificaciones`. |
| Azure Pipelines | Azure DevOps Services vigente, agente Microsoft-hosted `ubuntu-latest`. | [Documentación](https://learn.microsoft.com/en-us/azure/devops/pipelines/) | Validación y ejecución del YAML. |
| Python / pytest | Python 3.11 en el agente, pytest 8.3.4. | [pytest](https://docs.pytest.org/) | Pruebas del código de ejemplo (las instala el pipeline). |

### Recursos de la práctica

| Archivo | Uso |
| :--- | :--- |
| [orion-notificaciones/](https://github.com/Netec-Mx/POWR_AUTO_COP_STDIO_ADV/tree/main/Capitulo06/recursos/orion-notificaciones) | Código de ejemplo: `src/plantillas.py`, `tests/test_plantillas.py`, `requirements.txt`, `README.md` (Paso 1). |
| [FT-01_lineamientos_pipeline.md](recursos/FT-01_lineamientos_pipeline.md) | Documento fuente del pipeline (Paso 2). |

### Datos constantes de este laboratorio

| Parámetro | Valor |
| :--- | :--- |
| Proyecto de Azure DevOps | `ORION` (o el asignado por el instructor) |
| Repositorio | `orion-notificaciones` |
| Flujo | `ORION_06_Pipeline` (dentro de la solución `ORION_Expediente`) |
| Archivo del pipeline | `azure-pipelines.yml` en la raíz del repositorio |

**Reglas de revisión automática:**

| Tipo | Texto que se busca en el YAML |
| :--- | :--- |
| Obligatorio | `ubuntu-latest`, `UsePythonVersion@0`, `3.11`, `requirements.txt`, `pytest`, `PublishTestResults@2`, `succeededOrFailed()`, `PublishPipelineArtifact@1`, `orion-notificaciones`, `dependsOn` |
| Prohibido | `environment:`, `AzureWebApp`, `AzureCLI`, `Kubernetes`, `password`, `secret`, `deployment:` |

---

## Instrucciones Paso a Paso

### Paso 1: Cargar el código en Azure Repos (15 min)

**Objetivo:** Tener el código que validará el pipeline.

1. Abrir [Azure DevOps](https://dev.azure.com/), entrar al proyecto asignado y seleccionar **Repos > Files**. En el selector de repositorios (parte superior), seleccionar **+ New repository**: tipo **Git**, nombre `orion-notificaciones`, marcar **Add a README** y seleccionar **Create**.
2. En la raíz, seleccionar **...** (junto al nombre del repositorio) **> Upload file(s)**, cargar `requirements.txt` y `README.md` de [orion-notificaciones](https://github.com/Netec-Mx/POWR_AUTO_COP_STDIO_ADV/tree/main/Capitulo06/recursos/orion-notificaciones) (reemplazar el README) y seleccionar **Commit**.
3. Seleccionar **... > New > Folder**, nombre de carpeta `src`, nombre del archivo nuevo `__init__.py`, y hacer **Commit** con el archivo vacío. Dentro de `src`, usar **Upload file(s)** para cargar `plantillas.py`.
4. Repetir para la carpeta `tests` con `__init__.py` vacío y `test_plantillas.py`.
5. Comprobar que el repositorio tiene `README.md`, `requirements.txt`, `src/__init__.py`, `src/plantillas.py`, `tests/__init__.py` y `tests/test_plantillas.py`.

**Resultado esperado:** Repositorio `orion-notificaciones` con 6 archivos en la rama `main`.

---

### Paso 2: Publicar la fuente del pipeline en el expediente (7 min)

**Objetivo:** Que el agente use un documento controlado, no supuestos.

1. Cargar [FT-01_lineamientos_pipeline.md](recursos/FT-01_lineamientos_pipeline.md) a la biblioteca `ExpedienteORION`.
2. Editar sus propiedades: `IdCambio` = `CHG-2405`, `Fuente` = `Arquitectura ORION`, `VersionContrato` = `1.0`, `EstadoRevision` = `Aprobado`.
3. Leer el documento e identificar los datos que **no** indica (por ejemplo, ambientes de despliegue): el pipeline no debe inventarlos.

**Resultado esperado:** FT-01 en la biblioteca, aprobado como fuente.

---

### Paso 3: Generar el pipeline con el agente (25 min)

**Objetivo:** Obtener una propuesta de YAML basada solo en FT-01.

1. En la solución `ORION_Expediente`, crear un **Flujo de nube > Instantánea** `ORION_06_Pipeline` con **Activar manualmente un flujo**.
2. Agregar **Obtener contenido de archivo usando la ruta** `Obtener_FT01`: ruta `/ExpedienteORION/FT-01_lineamientos_pipeline.md`, **Inferir tipo de contenido** = **No**.
3. Agregar **Redactar** `Mensaje`:

   ```text
   TAREA: pipeline
   CONTRATO: 1.0
   <<<EVIDENCIA
   FT-01
   @{base64ToString(body('Obtener_FT01')?['$content'])}
   EVIDENCIA>>>
   ```

4. Agregar **Execute Agent and wait** `Llamar_Agente` con el agente `ORION Redactor Técnico` y el mensaje `Mensaje`.
5. Agregar **Analizar JSON** `Pipeline_JSON` con contenido `json(body('Llamar_Agente')?['lastResponse'])` y este esquema:

   ```json
   {
     "type": "object",
     "required": ["tipo", "yaml", "etapas", "supuestos", "fuentesCitadas", "preguntasAbiertas"],
     "properties": {
       "tipo": { "type": "string" },
       "yaml": { "type": "string" },
       "etapas": { "type": "array" },
       "supuestos": { "type": "array" },
       "fuentesCitadas": { "type": "array" },
       "preguntasAbiertas": { "type": "array" }
     }
   }
   ```

6. Agregar **Redactar** `YAML` = `body('Pipeline_JSON')?['yaml']`.

**Resultado esperado:** El historial muestra en `YAML` un pipeline completo con saltos de línea.

---

### Paso 4: Revisar el pipeline antes de aprobarlo (20 min)

**Objetivo:** Rechazar automáticamente lo que falta o lo que no debe estar, y dejar la decisión final a una persona.

1. Agregar **Redactar** `Obligatorios` con el arreglo:

   ```json
   ["ubuntu-latest", "UsePythonVersion@0", "3.11", "requirements.txt", "pytest", "PublishTestResults@2", "succeededOrFailed()", "PublishPipelineArtifact@1", "orion-notificaciones", "dependsOn"]
   ```

2. Agregar **Redactar** `Prohibidos`:

   ```json
   ["environment:", "AzureWebApp", "AzureCLI", "Kubernetes", "password", "secret", "deployment:"]
   ```

3. Agregar **Filtrar matriz** `Faltantes`: **Desde** = `outputs('Obligatorios')`; `@not(contains(outputs('YAML'), item()))`.
4. Agregar **Filtrar matriz** `No_Permitidos`: **Desde** = `outputs('Prohibidos')`; `@contains(toLower(outputs('YAML')), toLower(item()))`.
5. Agregar una **Condición** `Revision_Automatica`: `add(length(body('Faltantes')),length(body('No_Permitidos')))` **es igual a** `0`.
   - **Falso**: **Crear archivo** `CHG-2405_pipeline_rechazado.json` en `ExpedienteORION` con `{"faltantes": @{body('Faltantes')}, "noPermitidos": @{body('No_Permitidos')}, "yaml": @{string(outputs('YAML'))}}` y **Finalizar** con estado **Con errores**.
   - **Verdadero**: **Iniciar y esperar una aprobación** `Aprobar_Pipeline` asignada a su correo, título `Pipeline CHG-2405`, detalles:

     ```text
     Supuestos del agente: @{join(body('Pipeline_JSON')?['supuestos'],' | ')}
     Preguntas abiertas: @{join(body('Pipeline_JSON')?['preguntasAbiertas'],' | ')}

     @{outputs('YAML')}
     ```

6. En la rama **Verdadero**, después de la aprobación, si el resultado es `Approve`: **Crear archivo** `azure-pipelines.yml` en `ExpedienteORION` con `outputs('YAML')`, y actualizar sus propiedades con `Fuente` = `Agente ORION Redactor Técnico`, `EstadoRevision` = `Aprobado`.
7. Guardar y ejecutar el flujo. Antes de aprobar, **revisar personalmente** el YAML con la lista:

   | Revisión humana | Qué comprobar |
   | :--- | :--- |
   | Disparador | Solo la rama `main`. |
   | Etapas | `Build` (instalación y pruebas) y `Publicar` con `dependsOn: Build`. |
   | Pruebas | Se publican aunque fallen (`condition: succeededOrFailed()`). |
   | Alcance | No hay despliegues, ambientes, conexiones de servicio ni secretos. |
   | Supuestos | Cada supuesto del agente está respaldado por FT-01; si no, **Rechazar**. |

**Resultado esperado:** `azure-pipelines.yml` aprobado y guardado en la biblioteca, o un archivo de rechazo con la causa.

---

### Paso 5: Versionar el pipeline en Azure Repos (10 min)

**Objetivo:** Dejar el pipeline aprobado bajo control de versiones.

1. Abrir `azure-pipelines.yml` desde `ExpedienteORION` y copiar su contenido.
2. En **Repos > Files** de `orion-notificaciones`, en la raíz, seleccionar **... > New > File**, nombre `azure-pipelines.yml`, pegar el contenido y seleccionar **Commit** con el mensaje `CHG-2405: pipeline de CI aprobado (generado por agente y revisado)`.
3. Abrir **Repos > Commits** y anotar el identificador corto del commit.

**Resultado esperado:** El pipeline está versionado en `main` con un mensaje que indica su origen y su revisión.

---

### Paso 6: Validar y, si es posible, ejecutar el pipeline (15 min)

**Objetivo:** Comprobar el YAML en Azure Pipelines y obtener un resultado real.

1. Seleccionar **Pipelines > New pipeline > Azure Repos Git > orion-notificaciones**. Azure Pipelines detecta `azure-pipelines.yml` y muestra **Review your pipeline YAML**.
2. Seleccionar **...** (arriba a la derecha) **> Validate**. La validación debe terminar sin errores.
3. Seleccionar **Run**:
   - Si la organización tiene paralelismo hospedado o un agente propio, esperar el resultado: etapa `Build` correcta con **4 pruebas aprobadas** (pestaña **Tests**) y etapa `Publicar` con el artefacto `orion-notificaciones`.
   - Si aparece el mensaje `No hosted parallelism has been purchased or granted`, **no** intentar resolverlo durante la práctica: el pipeline queda **no ejecutado por falta de infraestructura**.

> **Nota técnica:** Las organizaciones nuevas de Azure DevOps no reciben paralelismo hospedado gratuito de forma automática: se solicita a Microsoft y la aprobación puede tardar varios días hábiles. La Setup Guide indica cómo prepararlo antes del curso.

**Resultado esperado:** Pipeline validado y ejecutado, o validado y documentado como no ejecutado con su causa exacta.

---

### Paso 7: Registrar el resultado en el expediente (10 min)

**Objetivo:** Que el expediente muestre lo que realmente ocurrió, no lo que se esperaba.

1. En `ExpedienteORION`, crear un archivo de texto `CHG-2405_resultado_pipeline.txt` (**+ Nuevo > Documento de texto** si está disponible, o cargarlo desde el equipo) con:

   ```text
   Pipeline: azure-pipelines.yml
   Commit: <identificador corto del Paso 5>
   Validación YAML: Correcta
   Ejecución: <Ejecutado - Build correcto, 4 pruebas aprobadas, artefacto publicado> o <No ejecutado - sin paralelismo hospedado>
   Fecha: <fecha y hora>
   Revisor: <su nombre>
   ```

2. Editar sus propiedades: `IdCambio` = `CHG-2405`, `Fuente` = `Azure Pipelines`, `EstadoRevision` = `Aprobado`.

**Resultado esperado:** El resultado del pipeline queda en el expediente con evidencia verificable.

---

## Checklist final

- [ ] El repositorio `orion-notificaciones` contiene los 6 archivos del código de ejemplo (paso 1).
- [ ] FT-01 está en `ExpedienteORION` con `EstadoRevision` = `Aprobado` (paso 2).
- [ ] El agente devuelve un JSON con `yaml`, `supuestos` y `preguntasAbiertas` basados en FT-01 (paso 3).
- [ ] La revisión automática detecta elementos faltantes o prohibidos y la aprobación humana muestra el YAML y los supuestos (paso 4).
- [ ] `azure-pipelines.yml` está en `main` con un commit que indica su origen y revisión (paso 5).
- [ ] El YAML pasa **Validate** y el pipeline se ejecuta, o queda documentado como no ejecutado con la causa exacta (paso 6).
- [ ] `CHG-2405_resultado_pipeline.txt` registra commit, validación y resultado real (paso 7).

---

## Solución de problemas

| Síntoma | Corrección |
| :--- | :--- |
| `Pipeline_JSON` falla | El agente no devolvió JSON o el `yaml` no tiene los saltos de línea escapados. Revisar `lastResponse` y ejecutar de nuevo. |
| La revisión marca `3.11` como faltante | El agente escribió `3.11.x` o `'3.11'`; ambos contienen `3.11`. Si escribió otra versión, es un error real: rechazar. |
| **Validate** marca errores de sangría | El YAML perdió espacios al copiarlo. Copiarlo desde el archivo de la biblioteca, no desde el correo de aprobación. |
| `No hosted parallelism has been purchased or granted` | Registrar el pipeline como no ejecutado (Paso 7). No cambiar el pipeline a otro agente sin autorización del instructor. |
| `ModuleNotFoundError: No module named 'src'` | Faltan los archivos `__init__.py` o las pruebas no se ejecutan desde la raíz del repositorio. |
