"""Render de plantillas de notificación de ORION (servicio de notificaciones 3.0)."""

CAMPOS_SENSIBLES = {"tarjeta", "cuenta", "rfc", "curp"}
MAX_REINTENTOS = 3


def renderizar(plantilla: str, datos: dict) -> str:
    """Sustituye {campo} por su valor. Los campos sensibles se ocultan (RQ-102)."""
    resultado = plantilla
    for campo, valor in datos.items():
        texto = "****" if campo.lower() in CAMPOS_SENSIBLES else str(valor)
        resultado = resultado.replace("{" + campo + "}", texto)
    return resultado


def esperas_reintento(intentos: int = MAX_REINTENTOS) -> list:
    """Esperas en segundos con crecimiento exponencial: 2, 4, 8 (RQ-103)."""
    return [2 ** n for n in range(1, min(intentos, MAX_REINTENTOS) + 1)]
