# Práctica 5. Controles de calidad y cobertura sustentada del expediente

## Metadatos

| Atributo | Detalle |
| :--- | :--- |
| **Duración** | **102 minutos** (lectura y llamada al agente 20, validación del contrato 10, controles de calidad 15, matriz de trazabilidad 25, indicadores y compuerta 10, guardado 10, pruebas 12). |
| **Complejidad** | Avanzada. |
| **Nivel Taxonómico de Bloom** | **Evaluar (nivel 5)**: verificar criterios y decidir si la cobertura está sustentada. |
| **Licencia Requerida** | Igual que la Práctica 4 (Power Automate y agente de Copilot Studio publicado). |
| **Plataformas Principales** | Power Automate, Microsoft Copilot Studio, SharePoint Online. |

---

## Descripción General

Antes de liberar el cambio **CHG-2405**, el equipo de calidad necesita **criterios de aceptación comprobables** para cada requerimiento y una **matriz de trazabilidad** que muestre, sin interpretación, qué requerimientos tienen **cobertura sustentada** (criterio + prueba aprobada) y cuáles no.

En esta práctica el agente de la Práctica 4 redacta los criterios en formato *Dado / Cuando / Entonces* con condiciones de entrada y salida. El flujo aplica **controles de calidad** (requerimientos sin criterio, criterios ambiguos, criterios sobre requerimientos inexistentes), construye la **matriz automáticamente**, calcula el porcentaje de cobertura sustentada y decide si el expediente puede pasar a revisión.

---

## Objetivos de Aprendizaje

Al finalizar este laboratorio, será capaz de:

- [ ] **Generar criterios de aceptación** con un agente bajo contrato JSON.
- [ ] **Aplicar controles de calidad automáticos** sobre la salida del agente.
- [ ] **Construir una matriz de trazabilidad** requerimiento → criterio → caso → resultado.
- [ ] **Distinguir cobertura sustentada de cobertura aparente** y documentar las brechas.

---

## Prerrequisitos

### Conocimientos Previos

- Haber completado la [Práctica 4](../Capitulo04/README.md): agente `ORION Redactor Técnico` publicado.

### Requisitos de Acceso y Entorno

- Los mismos de la Práctica 4.
- Descargar la carpeta [recursos](https://github.com/Netec-Mx/POWR_AUTO_COP_STDIO_ADV/tree/main/Capitulo05/recursos) de este capítulo.

---

## Entorno de Laboratorio

### Recursos de la práctica

| Archivo | Uso |
| :--- | :--- |
| [contrato_criterios.schema.json](recursos/contrato_criterios.schema.json) | Esquema de la respuesta del agente (Paso 2). |

### Datos constantes de este laboratorio

| Parámetro | Valor |
| :--- | :--- |
| Flujo | `ORION_05_Calidad` (dentro de la solución `ORION_Expediente`) |
| Archivos de salida | `CHG-2405_criterios.json` y `CHG-2405_matriz_trazabilidad.csv` |
| Palabras no comprobables | `adecuad`, `rápid`, `correctamente`, `suficiente` |

**Reglas de cobertura** (en este orden):

| Cobertura | Regla |
| :--- | :--- |
| `Sin criterio` | El requerimiento no tiene ningún criterio. |
| `Sin prueba` | Categoría `ausencia`. |
| `Contradictoria` | Categoría `contradiccion`. |
| `Fallida` | Algún resultado es `Fallida`. |
| `Bloqueada` | Algún resultado es `Bloqueada`. |
| `Sustentada` | Tiene criterio y todos sus resultados son `Aprobada`. |

---

## Instrucciones Paso a Paso

### Paso 1: Solicitar los criterios al agente (20 min)

**Objetivo:** Obtener criterios de aceptación a partir de la evidencia vigente.

1. En la solución `ORION_Expediente`, crear un **Flujo de nube > Instantánea** `ORION_05_Calidad` con **Activar manualmente un flujo** y una entrada **Sí/No** `simularCriterioAmbiguo`.
2. Repetir del flujo de la Práctica 4: `Obtener_Expediente`, `Expediente`, `Evidencia` (sin retirados) e `Ids_Evidencia`.
3. Agregar **Redactar** `Mensaje`:

   ```text
   TAREA: criterios
   CONTRATO: 1.0
   <<<EVIDENCIA
   @{body('Evidencia')}
   EVIDENCIA>>>
   ```

4. Agregar **Execute Agent and wait** `Llamar_Agente` con el agente `ORION Redactor Técnico` y el mensaje `Mensaje`.
5. Agregar **Redactar** `Respuesta`:

   ```text
   if(triggerBody()?['boolean'],replace(body('Llamar_Agente')?['lastResponse'],'"entonces":"','"entonces":"El sistema responde de forma adecuada. '),body('Llamar_Agente')?['lastResponse'])
   ```

   > Con `simularCriterioAmbiguo` = **Sí**, todos los criterios reciben una frase no comprobable para probar el control de calidad.

**Resultado esperado:** El agente devuelve un JSON con `tipo` = `criterios`.

---

### Paso 2: Validar el contrato de la respuesta (10 min)

**Objetivo:** No procesar una respuesta que no cumple la estructura pactada.

1. Agregar **Analizar JSON** `Criterios_JSON`: contenido = `json(outputs('Respuesta'))`; esquema = [contrato_criterios.schema.json](recursos/contrato_criterios.schema.json).
2. Debajo, agregar un **Ámbito** `Error_Contrato` con **Ejecutar después** = **tiene errores**. Dentro: **Crear archivo** `CHG-2405_error_criterios.json` en `ExpedienteORION` con el contrato de error `E-AGENTE-02` (mismo formato de la Práctica 4, `origen` = `ORION_05_Calidad`) y **Finalizar** con estado **Con errores** y mensaje `Respuesta del agente fuera de contrato`.

**Resultado esperado:** Solo una respuesta válida continúa al control de calidad.

---

### Paso 3: Aplicar los controles de calidad (15 min)

**Objetivo:** Detectar automáticamente los defectos típicos de criterios generados por IA.

Agregar, con **Ejecutar después** = **se omite** respecto a `Error_Contrato`:

1. **Filtrar matriz** `Sin_Criterio`: **Desde** = `body('Evidencia')`; modo avanzado:

   ```text
   @not(contains(string(body('Criterios_JSON')?['criterios']), concat('"idRequerimiento":"', item()?['id'], '"')))
   ```

2. **Filtrar matriz** `Criterios_Ambiguos`: **Desde** = `body('Criterios_JSON')?['criterios']`; modo avanzado:

   ```text
   @or(contains(toLower(item()?['entonces']),'adecuad'),contains(toLower(item()?['entonces']),'rápid'),contains(toLower(item()?['entonces']),'correctamente'),contains(toLower(item()?['entonces']),'suficiente'))
   ```

3. **Filtrar matriz** `Criterios_Sin_Requerimiento`: **Desde** = `body('Criterios_JSON')?['criterios']`; modo avanzado `@not(contains(body('Ids_Evidencia'), item()?['idRequerimiento']))`.

**Resultado esperado:** Tres listas de hallazgos; en una respuesta correcta las tres están vacías.

---

### Paso 4: Construir la matriz de trazabilidad (25 min)

**Objetivo:** Relacionar requerimiento, criterio, caso y resultado en una sola tabla.

1. Agregar **Inicializar variable** `varMatriz` (Matriz, `[]`) al inicio del flujo.
2. Agregar **Aplicar a cada uno** `Por_cada_requerimiento` sobre `body('Evidencia')`, con simultaneidad **1**. Dentro:
   - **Filtrar matriz** `Criterios_del_req`: **Desde** = `body('Criterios_JSON')?['criterios']`; `@equals(item()?['idRequerimiento'], items('Por_cada_requerimiento')?['id'])`.
   - **Seleccionar** `Ids_Criterios`: valor `item()?['idCriterio']`.
   - **Redactar** `Cobertura`:

     ```text
     if(equals(length(body('Criterios_del_req')),0),'Sin criterio',if(equals(items('Por_cada_requerimiento')?['categoria'],'ausencia'),'Sin prueba',if(equals(items('Por_cada_requerimiento')?['categoria'],'contradiccion'),'Contradictoria',if(contains(items('Por_cada_requerimiento')?['resultados'],'Fallida'),'Fallida',if(contains(items('Por_cada_requerimiento')?['resultados'],'Bloqueada'),'Bloqueada','Sustentada')))))
     ```

   - **Anexar a variable de matriz** `varMatriz`:

     ```json
     {
       "Requerimiento": "@{items('Por_cada_requerimiento')?['id']}",
       "Criterios": "@{join(body('Ids_Criterios'),' ')}",
       "Casos": "@{join(items('Por_cada_requerimiento')?['casos'],' ')}",
       "Resultados": "@{join(items('Por_cada_requerimiento')?['resultados'],' ')}",
       "Cobertura": "@{outputs('Cobertura')}",
       "Brecha": "@{if(equals(outputs('Cobertura'),'Sustentada'),'Ninguna',concat('Resolver: ',outputs('Cobertura')))}"
     }
     ```

3. Después del bucle, agregar **Aplicar a cada uno** `Por_cada_huerfano` sobre `outputs('Expediente')?['huerfanos']` y, dentro, **Anexar a variable de matriz** `varMatriz` con `Requerimiento` = `referencia`, `Criterios` = vacío, `Casos` = `idCaso`, `Resultados` = `resultado`, `Cobertura` = `Caso huérfano`, `Brecha` = `Prueba sin requerimiento registrado`.

**Resultado esperado:** `varMatriz` contiene 7 filas: 6 requerimientos y 1 caso huérfano.

---

### Paso 5: Calcular indicadores y aplicar la compuerta de calidad (10 min)

**Objetivo:** Decidir con reglas explícitas si el expediente puede pasar a revisión.

1. Agregar **Redactar** `Sustentadas`: `sub(length(split(string(variables('varMatriz')),'"Cobertura":"Sustentada"')),1)`.
2. Agregar **Redactar** `Porcentaje`: `div(mul(outputs('Sustentadas'),100),length(body('Evidencia')))`.
3. Agregar **Redactar** `Hallazgos_Calidad`: `add(add(length(body('Sin_Criterio')),length(body('Criterios_Ambiguos'))),length(body('Criterios_Sin_Requerimiento')))`.
4. Agregar **Redactar** `Estado_Compuerta`:

   ```text
   if(greater(outputs('Hallazgos_Calidad'),0),'Rechazado','En revisión')
   ```

   > **Condición de entrada a revisión:** criterios sin hallazgos de calidad. **Condición de salida (liberación):** 100 % de cobertura sustentada. Un expediente puede entrar a revisión aunque aún no cumpla la condición de salida.

**Resultado esperado:** Indicadores calculados y estado de la compuerta definido.

---

### Paso 6: Guardar criterios y matriz (10 min)

**Objetivo:** Dejar los entregables trazables en la biblioteca.

1. Agregar **Crear archivo** `CHG-2405_criterios.json` con `outputs('Respuesta')` y **Actualizar propiedades del archivo**: `Fuente` = `Agente ORION Redactor Técnico`, `EstadoRevision` = `Estado_Compuerta`, `IdCambio` = `CHG-2405`, `VersionContrato` = `1.0`.
2. Agregar **Crear tabla CSV** (`Create CSV table`) `Matriz_CSV` desde `variables('varMatriz')`.
3. Agregar **Crear archivo** `CHG-2405_matriz_trazabilidad.csv` con la salida de `Matriz_CSV` y **Actualizar propiedades del archivo**: `Fuente` = `ORION_05_Calidad`, `EstadoRevision` = `Estado_Compuerta`.
4. Agregar **Responder a una aplicación de Power o un flujo** con las salidas de texto `cobertura` = `concat(outputs('Sustentadas'),' de ',length(body('Evidencia')),' (',outputs('Porcentaje'),' %)')` y `compuerta` = `Estado_Compuerta`.
5. Seleccionar **Guardar**.

**Resultado esperado:** Dos archivos con metadatos y el estado de la compuerta.

---

### Paso 7: Probar y comprobar la cobertura (12 min)

**Objetivo:** Confirmar que la matriz refleja la evidencia real y que la compuerta detecta criterios ambiguos.

1. Ejecutar con `simularCriterioAmbiguo` = **No**. Abrir `CHG-2405_matriz_trazabilidad.csv` y comprobar:

   | Requerimiento | Cobertura |
   | :--- | :--- |
   | RQ-101 | Sustentada |
   | RQ-102 | Sustentada |
   | RQ-103 | Contradictoria |
   | RQ-104 | Fallida |
   | RQ-105 | Sin prueba |
   | RQ-107 | Bloqueada |
   | RQ-109 | Caso huérfano |

2. Comprobar en el historial: `Sustentadas` = `2`, `Porcentaje` = `33`, `Estado_Compuerta` = `En revisión`. Revisar en `CHG-2405_criterios.json` que cada `entonces` contiene un dato observable (cifra, estado o resultado).
3. Eliminar los dos archivos y ejecutar con `simularCriterioAmbiguo` = **Sí**. `Criterios_Ambiguos` debe contener todos los criterios y `Estado_Compuerta` debe ser `Rechazado`.

> **Nota técnica:** Si en la primera ejecución `Sin_Criterio` o `Criterios_Ambiguos` no están vacíos, el control detectó un defecto real del agente: anotar el hallazgo y ajustar las instrucciones del agente si el instructor lo indica.

**Resultado esperado:** La cobertura sustentada es 2 de 6 (33 %) y la compuerta reacciona a criterios no comprobables.

---

## Checklist final

- [ ] El agente devuelve criterios con `tipo` = `criterios` para la evidencia vigente (paso 1).
- [ ] Una respuesta fuera de esquema genera `CHG-2405_error_criterios.json` y detiene el flujo (paso 2).
- [ ] `Sin_Criterio`, `Criterios_Ambiguos` y `Criterios_Sin_Requerimiento` funcionan como controles de calidad (paso 3).
- [ ] La matriz tiene 7 filas, incluido el caso huérfano `TC-08` (paso 4).
- [ ] `Estado_Compuerta` depende de los hallazgos de calidad y la condición de salida exige 100 % de cobertura sustentada (paso 5).
- [ ] `CHG-2405_criterios.json` y `CHG-2405_matriz_trazabilidad.csv` están en `ExpedienteORION` con metadatos (paso 6).
- [ ] La cobertura sustentada es 2 de 6 (33 %) y la prueba con criterios ambiguos produce `Rechazado` (paso 7).

---

## Solución de problemas

| Síntoma | Corrección |
| :--- | :--- |
| Todos los requerimientos salen `Sin criterio` | El agente usó otro formato de `idRequerimiento` (por ejemplo `RQ101`). Revisar la respuesta y reforzar en las instrucciones que use el identificador exacto de la evidencia. |
| `Porcentaje` sale `0` | `div` es división entera: debe multiplicarse por 100 **antes** de dividir. |
| El CSV muestra caracteres extraños al abrirlo en Excel de escritorio | Abrirlo desde SharePoint en Excel para la Web o importarlo como UTF-8. |
