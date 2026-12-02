from decimal import ROUND_HALF_UP, Decimal, InvalidOperation


DOS_DECIMALES = Decimal('0.01')
PESO_MAXIMO_KG = Decimal('2000')


def leer_peso(valor):
    try:
        peso = Decimal(valor.replace(',', '.'))
    except (AttributeError, InvalidOperation):
        return None
    if not peso.is_finite() or peso <= 0 or peso > PESO_MAXIMO_KG:
        return None
    return peso


def calcular_dosis(medicamento, peso_kg):
    mg_kg = medicamento['dosis_mg_kg']
    concentracion = medicamento['concentracion_mg_ml']
    if mg_kg is None or concentracion is None:
        return None
    mg_totales = peso_kg * mg_kg
    return {
        'mg': mg_totales.quantize(DOS_DECIMALES, rounding=ROUND_HALF_UP),
        'ml': (mg_totales / concentracion).quantize(DOS_DECIMALES, rounding=ROUND_HALF_UP),
        'mg_kg': mg_kg,
        'concentracion': concentracion,
    }


def formatear_numero(valor):
    return str(valor).replace('.', ',')
