# orion-notificaciones

Código de ejemplo del servicio de notificaciones 3.0 del cambio CHG-2405. Se usa en la Práctica 6 para versionar y validar el pipeline generado.

```text
src/plantillas.py         render de plantillas y política de reintentos
tests/test_plantillas.py  4 pruebas unitarias con pytest
requirements.txt          dependencia de pruebas (pytest 8.3.4)
```

Comando de pruebas que debe usar el pipeline:

```text
python -m pytest tests --junitxml=test-results/resultados.xml
```
