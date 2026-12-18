# FT-01 Lineamientos del pipeline de ORION Notificaciones

Documento fuente para generar el pipeline de integración continua del cambio CHG-2405.

| Dato | Valor |
|---|---|
| Repositorio | orion-notificaciones (Azure Repos, rama main) |
| Disparador | Cambios en la rama main |
| Agente | Microsoft-hosted, imagen ubuntu-latest |
| Versión de Python | 3.11 (tarea UsePythonVersion@0) |
| Instalación | python -m pip install -r requirements.txt |
| Pruebas | python -m pytest tests --junitxml=test-results/resultados.xml |
| Publicación de pruebas | Tarea PublishTestResults@2, formato JUnit, archivo test-results/resultados.xml, aunque fallen las pruebas |
| Artefacto | Carpeta src publicada como artefacto con nombre orion-notificaciones (tarea PublishPipelineArtifact@1) |
| Etapas | Build (instalación y pruebas) y Publicar (artefacto). Publicar depende de Build y solo corre si Build termina bien. |
| Ambientes de despliegue | Fuera de alcance de este documento. No se despliega a ningún ambiente. |
| Secretos | No se requieren. No agregar variables secretas ni conexiones de servicio. |
