from src.plantillas import esperas_reintento, renderizar


def test_sustituye_variables_del_cliente():
    texto = renderizar("Hola {nombre}, su pago de {monto} fue aplicado.", {"nombre": "Ana", "monto": "$1,200.00"})
    assert texto == "Hola Ana, su pago de $1,200.00 fue aplicado."


def test_oculta_campos_sensibles():
    texto = renderizar("Tarjeta {tarjeta}", {"tarjeta": "4111111111111111"})
    assert "4111" not in texto
    assert texto == "Tarjeta ****"


def test_reintentos_maximos_y_exponenciales():
    assert esperas_reintento() == [2, 4, 8]


def test_no_supera_tres_reintentos():
    assert len(esperas_reintento(5)) == 3
