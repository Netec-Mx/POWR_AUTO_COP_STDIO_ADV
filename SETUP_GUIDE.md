# Setup Guide General

![Imagen 1](images/setup_guide/imagen01.png)

**DESARROLLO ESTÁNDAR**

**Automatización avanzada de procesos técnicos con Power Automate y Copilot Studio**

**[POWR_AUTO_COP_STDIO_ADV]**

## Objetivo

Preparar y validar el ambiente de capacitación para las siete prácticas del expediente técnico del cambio CHG-2405 de la plataforma ORION (714 minutos de laboratorio). Cada participante necesita una cuenta de Microsoft 365, un entorno de Power Platform con Dataverse, un sitio SharePoint de prácticas, un agente de Copilot Studio que se pueda **publicar** y acceso **Basic** a un proyecto de Azure DevOps.

Todos los servicios se usan desde el navegador: el equipo o la máquina virtual (VM) solo requiere navegador, conectividad e identidad autorizada. La preparación debe habilitar las prácticas sin adelantar la creación de listas, flujos, agentes ni repositorios que corresponde construir a los participantes.

## Requisitos de Hardware

Los valores siguientes son recomendaciones para la estación local o VM de capacitación. Los servicios se ejecutan en la nube de Microsoft.

| Componente | Preparación recomendada |
|---|---|
| Procesador y memoria | 2 vCPU o núcleos y 8 GB de RAM para varias pestañas de navegador (Power Automate, Copilot Studio, SharePoint, Outlook y Azure DevOps). |
| Almacenamiento local | 1 GB libre para descargar los recursos del repositorio (JSON, CSV, XLSX y código de ejemplo). |
| Pantalla y conectividad | 1920 x 1080 recomendado (mínimo 1366 x 768); conexión HTTPS estable. El diseñador de flujos y las expresiones largas se trabajan mejor en pantalla amplia. |
| Equipo o VM por participante | Sesión individual con navegador y cuenta organizacional; MFA, ventanas emergentes de Microsoft y descargas habilitadas. |

## Sistemas Operativos Compatibles

Las prácticas se ejecutan desde navegador en Windows 11 o Windows 10 actualizado (equipo o VM). También puede utilizarse macOS con Edge o Chrome actualizados. No se instala Power Automate Desktop, Git, Python, IDE ni ningún SDK en el equipo: el código de la Práctica 6 se carga desde el navegador y se ejecuta en Azure Pipelines.

### Configuración local del equipo o máquina virtual

1. Iniciar sesión en el equipo o VM y abrir Microsoft Edge o Google Chrome actualizado.

2. Comprobar acceso HTTPS a Microsoft 365, SharePoint, Power Automate, Copilot Studio y Azure DevOps desde la red real del aula, incluido el inicio de sesión con MFA.

3. Confirmar que el navegador permite descargar y cargar archivos, abrir ventanas emergentes de Microsoft y usar el portapapeles. No almacenar contraseñas ni datos corporativos reales en la VM.

4. Descargar o clonar el repositorio del curso con los recursos de cada capítulo (carpetas `CapituloNN/recursos`).

## Software Requerido

| Componente | Disponibilidad requerida |
|---|---|
| Edge o Chrome | Navegador estable actualizado, con MFA y carga/descarga de archivos habilitadas. |
| Microsoft 365 | Cuenta laboral con SharePoint Online, Exchange Online (Outlook) y Excel para la Web. Teams es opcional (también muestra las aprobaciones). |
| Power Automate | Licencia incluida en Microsoft 365 para flujos de nube con conectores **estándar**. Todos los conectores del curso son estándar: SharePoint, Office 365 Outlook, Approvals y Microsoft Copilot Studio. No se requiere Power Automate Premium. |
| Microsoft Copilot Studio | Capacidad para **crear y publicar** agentes del **harness estándar**: licencia de usuario de Copilot Studio con Copilot Credits asignados al entorno, facturación de pago por uso habilitada o licencia Microsoft 365 Copilot. **La prueba gratuita de Copilot Studio permite crear y probar, pero no publicar**, y el agente debe estar publicado para llamarlo desde Power Automate (prácticas 4 a 7). |
| Azure DevOps Services | Organización conectada al mismo tenant de Microsoft Entra ID, con nivel de acceso **Basic** para cada participante (Stakeholder no permite crear ni editar pipelines). |

## Herramientas y Dependencias

| Dependencia | Condición de preparación |
|---|---|
| Entorno Power Platform | Entorno de capacitación no productivo (sandbox o desarrollador) **con Dataverse**, seleccionado en Power Automate y Copilot Studio. Rol **Environment Maker** o superior para cada participante. |
| Soluciones | Permiso para crear soluciones no administradas y flujos dentro de ellas (los flujos secundarios solo funcionan en soluciones). El participante crea la solución `ORION_Expediente` en la Práctica 1. |
| Approvals | Aprovisionado en el entorno: Soporte debe completar una aprobación de prueba antes del curso, porque la primera aprobación crea las tablas de Dataverse y puede tardar varios minutos. |
| Sitio SharePoint | Sitio de prácticas por participante (o por equipo) con permiso para crear listas, bibliotecas y columnas. |
| Copilot Studio | Mismo entorno que la solución; permiso para crear, publicar y probar agentes; acceso a la experiencia clásica (harness estándar). |
| Azure DevOps | Proyecto `ORION` (o el asignado) con permiso para crear repositorios y pipelines. Capacidad de ejecución: paralelismo hospedado concedido o agente autohospedado (ver siguiente sección). |
| Directivas DLP | SharePoint, Office 365 Outlook, Approvals y Microsoft Copilot Studio en el mismo grupo de datos permitido. |

## Instalación y Configuración

### Preparar cuentas y permisos

1. Asignar a cada participante una cuenta de Microsoft 365 con SharePoint Online, Exchange Online y Power Automate para Microsoft 365.

2. Asignar la capacidad de Copilot Studio que permita **publicar**: licencia de usuario de Copilot Studio (requiere una suscripción de Copilot Credits en el tenant) o habilitar **Copilot Studio pay-as-you-go users** en el centro de administración de Power Platform. Verificar fechas de expiración antes del curso.

3. Conceder el rol **Environment Maker** en el entorno de capacitación. El participante no necesita ser administrador global ni administrador del entorno.

4. Conceder permiso de **Editar** con capacidad de crear listas y bibliotecas en el sitio SharePoint de prácticas. No usar sitios productivos.

5. Agregar a cada participante a la organización de Azure DevOps con nivel de acceso **Basic** y como **Contributor** del proyecto asignado.

### Preparar el entorno Power Platform

1. En el [centro de administración de Power Platform](https://admin.powerplatform.microsoft.com/), crear o seleccionar un entorno de capacitación con base de datos Dataverse. Registrar su nombre.

2. Comprobar con una cuenta de participante que el entorno aparece en [Power Automate](https://make.powerautomate.com/) y en [Copilot Studio](https://copilotstudio.microsoft.com/), y que permite **Soluciones > + Nueva solución**.

3. Revisar las directivas DLP del entorno: los cuatro conectores del curso deben poder combinarse en un mismo flujo. No desactivar controles corporativos para resolver bloqueos; solicitar el ajuste al administrador.

4. Ejecutar una aprobación de prueba (flujo temporal con **Iniciar y esperar una aprobación**) para aprovisionar Approvals. Eliminar el flujo al terminar.

### Preparar Copilot Studio

1. Con una cuenta de participante, abrir Copilot Studio en el entorno de capacitación y comprobar que existe la opción **Open classic experience** (experiencia del harness estándar) en el menú **...** de la barra lateral.

2. Crear un agente temporal con el harness estándar, publicarlo con **Publicar** y comprobar que la publicación termina sin errores. Si aparece un aviso de prueba o de capacidad, la licencia asignada no permite publicar.

3. Crear un flujo temporal con la acción **Microsoft Copilot Studio > Execute Agent and wait**, seleccionar el agente temporal y enviar el mensaje `Hola`. Comprobar que devuelve `lastResponse`. Eliminar el flujo y el agente temporales.

> Los agentes del **Microsoft Copilot harness** no se pueden llamar con el conector de Power Automate; el curso usa el harness estándar.

### Preparar Azure DevOps y la capacidad de ejecución

1. Crear o seleccionar una organización en [Azure DevOps](https://dev.azure.com/) conectada al tenant del curso y crear el proyecto `ORION` (privado, Git).

2. Revisar **Organization settings > Pipelines > Parallel jobs**. Para ejecutar el pipeline de la Práctica 6 se necesita una de estas opciones:
   - **Paralelismo hospedado gratuito**: en organizaciones nuevas no se concede automáticamente; se solicita en el formulario de Microsoft y la respuesta puede tardar **varios días hábiles**. Solicitarlo con anticipación.
   - **Paralelismo hospedado de pago**: comprar un trabajo paralelo Microsoft-hosted.
   - **Agente autohospedado**: registrar un agente Linux o Windows con Python 3.11 en un grupo de agentes del proyecto e indicar a los participantes que cambien `pool` solo si el instructor lo autoriza.

3. Si ninguna opción está disponible, la Práctica 6 se completa igualmente: el pipeline se valida con **Validate** y se documenta como **no ejecutado** con la causa. Informarlo al instructor antes del curso.

4. No crear el repositorio `orion-notificaciones` ni pipelines: los crea el participante en la Práctica 6.

## Servicios Externos Requeridos

| Servicio | Acceso que debe funcionar |
|---|---|
| Inicio de sesión Entra ID | https://login.microsoftonline.com |
| Power Automate | https://make.powerautomate.com |
| Copilot Studio | https://copilotstudio.microsoft.com |
| SharePoint Online | https://[tenant].sharepoint.com/sites/[sitio de prácticas] |
| Outlook para la web | https://outlook.office.com |
| Azure DevOps | https://dev.azure.com/[organización] |
| Administración Power Platform | https://admin.powerplatform.microsoft.com (perfil administrador) |

La red debe permitir DNS y tráfico HTTPS saliente (TCP 443) hacia Microsoft 365, Power Platform y Azure DevOps. No se requieren puertos entrantes.

## Configuración Base para los Laboratorios

### Registrar parámetros comunes

| Parámetro | Valor base o dato por registrar |
|---|---|
| Tenant y usuario | Subdominio real del tenant y UPN del participante. |
| Entorno Power Platform | Nombre del entorno de capacitación con Dataverse. |
| Solución | `ORION_Expediente` (la crea el participante en la Práctica 1). |
| Sitio SharePoint | URL real del sitio de prácticas. |
| Listas y biblioteca | `ORION_Requerimientos`, `ORION_ResultadosQA`, `ExpedienteORION` (Práctica 2) y `ORION_Bitacora` (Práctica 7). Las crea el participante. |
| Agente | `ORION Redactor Técnico` (lo crea y publica el participante en la Práctica 4). |
| Azure DevOps | Organización, proyecto `ORION` y repositorio `orion-notificaciones` (este último lo crea el participante). |
| Correo de prueba | Buzón del propio participante: todos los correos y aprobaciones del curso se envían a sí mismo. |

### Aislar los recursos de cada participante

Preferir un sitio SharePoint por participante. Si se comparte un sitio, agregar a los nombres de listas y bibliotecas un sufijo con las iniciales del participante (por ejemplo `ORION_Bitacora_JPG`) y ajustar las rutas en los flujos. En Azure DevOps, cada participante puede crear su repositorio con el mismo sufijo dentro del proyecto común.

### Recursos del repositorio

| Capítulo | Recursos |
|---|---|
| Capitulo01 | Contratos de entrada, salida y error; cuatro solicitudes de prueba. |
| Capitulo02 | `ORION_Requerimientos` (7 filas) y `ORION_ResultadosQA` (9 filas) en CSV y XLSX; esquema del expediente integrado. |
| Capitulo03 | Plantillas HTML de reporte técnico y ejecutivo. |
| Capitulo04 | Instrucciones del agente, esquema de especificación y ejemplo de respuesta conforme. |
| Capitulo05 | Esquema de criterios de aceptación. |
| Capitulo06 | Código de ejemplo `orion-notificaciones` (4 pruebas pytest) y documento FT-01. |
| Capitulo07 | Lote de 5 solicitudes. |
| referencia | Resultado esperado de la Práctica 2 y pipeline de referencia de la Práctica 6 (uso del instructor). |

## Validación del Entorno

Realizar estas comprobaciones con una cuenta de participante, en el mismo equipo o VM y red de la clase. Si falla un requisito, no liberar el ambiente.

| Validación | Resultado esperado |
|---|---|
| Identidad y navegador | Inicio de sesión con MFA en Power Automate, Copilot Studio, SharePoint, Outlook y Azure DevOps. |
| Entorno y soluciones | El entorno de capacitación tiene Dataverse y el participante puede crear una solución. |
| Approvals | Una aprobación de prueba se crea, se responde y devuelve el resultado al flujo. |
| SharePoint | El participante puede crear una lista, una biblioteca y columnas de elección y número en el sitio de prácticas. |
| Copilot Studio | Un agente temporal del harness estándar se publica y responde a **Execute Agent and wait**. |
| Azure DevOps | El participante tiene acceso Basic, puede crear un repositorio y la página **Pipelines** permite crear un pipeline. |
| Ejecución de pipelines | Paralelismo hospedado concedido o agente autohospedado disponible; si no, el instructor está informado de que la Práctica 6 terminará en "no ejecutado". |
| DLP | Un flujo con SharePoint, Outlook, Approvals y Copilot Studio se guarda sin advertencias de directiva. |

## Comandos de Verificación

En Windows, abrir PowerShell y ejecutar este comando nativo (sin módulos adicionales). No contiene credenciales.

```powershell
@('login.microsoftonline.com','make.powerautomate.com','copilotstudio.microsoft.com','outlook.office.com','dev.azure.com') | ForEach-Object { Test-NetConnection -ComputerName $_ -Port 443 | Select-Object ComputerName,TcpTestSucceeded }
```

Esperado: `TcpTestSucceeded = True` para cada host. Un proxy corporativo puede afectar la prueba aunque el navegador funcione; confirmar después el inicio de sesión real en cada portal.

## Troubleshooting

| Síntoma | Corrección de preparación |
|---|---|
| No se puede crear una solución | El entorno no tiene Dataverse o el usuario no tiene el rol Environment Maker. |
| La primera aprobación falla o tarda | Approvals se está aprovisionando; completar una aprobación de prueba como administrador antes del curso. |
| El agente no se puede publicar | La cuenta solo tiene la prueba de Copilot Studio o el entorno no tiene Copilot Credits; asignar licencia o habilitar pago por uso. |
| El agente no aparece en **Execute Agent and wait** | No está publicado, pertenece a otro entorno o se creó con el Microsoft Copilot harness. |
| Conector bloqueado por DLP | Solicitar a TI que agrupe los cuatro conectores del curso como datos empresariales; no deshabilitar DLP. |
| `No hosted parallelism has been purchased or granted` | Solicitar el paralelismo gratuito con anticipación, comprar un trabajo paralelo o registrar un agente autohospedado. |
| El participante no ve **Repos** o no puede crear pipelines | Cambiar su nivel de acceso de Stakeholder a **Basic**. |

## Checklist Final

- [ ] Cada participante inicia sesión con MFA en Power Automate, Copilot Studio, SharePoint, Outlook y Azure DevOps desde el equipo o VM de clase.
- [ ] El entorno de capacitación tiene Dataverse, el rol Environment Maker asignado y permite crear soluciones.
- [ ] Approvals está aprovisionado: una aprobación de prueba se completó y su flujo temporal se eliminó.
- [ ] El sitio SharePoint permite crear listas, bibliotecas y columnas de elección y número.
- [ ] Un agente temporal del harness estándar se publicó y respondió a **Execute Agent and wait**; después se eliminó.
- [ ] Las directivas DLP permiten combinar SharePoint, Office 365 Outlook, Approvals y Microsoft Copilot Studio.
- [ ] Cada participante tiene acceso Basic y rol Contributor en el proyecto de Azure DevOps.
- [ ] Existe capacidad para ejecutar pipelines, o el instructor sabe que la Práctica 6 se documentará como "no ejecutado".
- [ ] Los recursos de los siete capítulos se pueden descargar desde el repositorio.

## Resumen

El ambiente queda habilitado cuando cada participante dispone de Microsoft 365 con SharePoint y Outlook, un entorno de Power Platform con Dataverse y Approvals, Copilot Studio con capacidad de **publicar** agentes del harness estándar y acceso Basic a Azure DevOps. El equipo o VM solo necesita navegador, conectividad y autenticación.

Los participantes construirán el esqueleto del expediente (Práctica 1), la integración de evidencias (Práctica 2), los reportes controlados (Práctica 3), el agente de especificaciones (Práctica 4), los controles de calidad (Práctica 5), el pipeline de CI (Práctica 6) y el orquestador de principio a fin (Práctica 7); cada práctica dura 102 minutos.

### Registro de validación técnica

| Campo | Registro por completar antes de la impartición |
|---|---|
| Responsable y fecha | ____________________________________________ |
| Tenant / entorno Power Platform | ____________________________________________ |
| Licencia Copilot Studio (publicación verificada) | ____________________________________________ |
| Sitio SharePoint | ____________________________________________ |
| Organización / proyecto Azure DevOps | ____________________________________________ |
| Capacidad de pipelines (hospedado / autohospedado / ninguna) | ____________________________________________ |
| Resultado del checklist | Conforme / Con pendientes |
| Pendientes y responsable | ____________________________________________ |

### Fuentes de preparación

[[1] Microsoft Learn \| Crear y administrar entornos Power Platform](https://learn.microsoft.com/en-us/power-platform/admin/create-environment)

[[2] Microsoft Learn \| Crear flujos secundarios](https://learn.microsoft.com/en-us/power-automate/create-child-flows)

[[3] Microsoft Learn \| Introducción a las aprobaciones](https://learn.microsoft.com/en-us/power-automate/get-started-approvals)

[[4] Microsoft Learn \| Llamar agentes de Copilot Studio desde Power Automate](https://learn.microsoft.com/en-us/power-automate/call-copilot-studio-agent)

[[5] Microsoft Learn \| Harnesses de agentes de Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)

[[6] Microsoft Learn \| Licencias de Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)

[[7] Microsoft Learn \| Trabajos paralelos de Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs)

[[8] Microsoft Learn \| Niveles de acceso de Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels)
