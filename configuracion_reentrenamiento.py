"""Configuración independiente para fine-tuning. No modifica datos históricos."""
from pathlib import Path
from datetime import date
import csv
from configuracion_desembocaduras import obtener_configuracion

FECHA_INICIO = "2021-01-01"
FECHA_FIN = "2023-10-22"
MAX_IMAGENES = 100
# Muestras históricas cerradas: no modificar sin revisión metodológica documentada.
MUESTRAS_TEST = {'aconcagua': ('2023-11-29',
               '2023-12-09',
               '2023-12-29',
               '2024-02-12',
               '2024-05-12',
               '2024-05-17',
               '2024-07-01',
               '2024-07-06',
               '2024-08-10',
               '2024-09-14',
               '2024-09-24',
               '2024-10-24',
               '2024-11-28',
               '2025-01-17',
               '2025-01-27',
               '2025-06-01',
               '2025-07-11',
               '2025-07-28',
               '2025-08-10',
               '2025-10-06',
               '2025-12-25',
               '2026-01-17',
               '2026-02-11',
               '2026-02-21',
               '2026-04-22',
               '2026-04-27',
               '2026-05-07'),
 'itata': ('2023-11-19',
           '2023-11-29',
           '2023-12-04',
           '2024-01-18',
           '2024-02-02',
           '2024-03-13',
           '2024-05-12',
           '2024-07-11',
           '2024-08-15',
           '2024-10-14',
           '2024-11-13',
           '2025-01-22',
           '2025-02-06',
           '2025-03-23',
           '2025-04-12',
           '2025-05-27',
           '2025-06-18',
           '2025-07-11',
           '2025-09-29',
           '2025-10-19',
           '2025-11-18',
           '2025-12-03',
           '2026-01-22',
           '2026-02-06',
           '2026-03-03',
           '2026-04-07'),
 'constitucion': ('2023-11-04',
                  '2023-11-29',
                  '2023-12-14',
                  '2024-01-18',
                  '2024-02-17',
                  '2024-03-08',
                  '2024-04-17',
                  '2024-05-17',
                  '2024-07-06',
                  '2024-11-13',
                  '2024-11-28',
                  '2024-12-23',
                  '2025-02-06',
                  '2025-02-11',
                  '2025-02-26',
                  '2025-03-08',
                  '2025-03-18',
                  '2025-04-12',
                  '2025-06-26',
                  '2025-07-01',
                  '2025-08-25',
                  '2025-09-09',
                  '2025-11-18',
                  '2026-03-03',
                  '2026-03-28',
                  '2026-04-07')}

# Ausencias confirmadas de la muestra independiente (no de reentrenamiento).
NEGATIVAS_TEST = {'aconcagua': ('2024-05-17', '2025-07-11', '2025-10-06', '2025-12-25', '2026-01-17', '2026-02-11'),
 'itata': ('2023-11-29',),
 'constitucion': ('2024-12-23', '2025-02-11', '2025-11-18')}

# Fechas seleccionadas para ajuste; las etiquetas se recuperan del inventario R02.
MUESTRAS_REENTRENAMIENTO = {'aconcagua': ('2023-08-26',
               '2023-08-31',
               '2021-08-26',
               '2021-08-31',
               '2021-06-02',
               '2021-07-02',
               '2021-06-07',
               '2022-07-07',
               '2022-07-12',
               '2022-06-27',
               '2021-09-20',
               '2021-03-19',
               '2021-04-08',
               '2022-04-13',
               '2023-04-13',
               '2023-09-25',
               '2022-05-13',
               '2022-06-17',
               '2023-05-18',
               '2021-10-25'),
 'itata': ('2021-07-27',
           '2021-09-15',
           '2022-04-28',
           '2022-07-07',
           '2023-05-03',
           '2023-06-12',
           '2023-08-26',
           '2021-06-07',
           '2021-07-12',
           '2021-09-20',
           '2022-05-13',
           '2022-05-28',
           '2022-08-21',
           '2023-04-23',
           '2023-10-15',
           '2022-12-04',
           '2022-01-13',
           '2021-09-30',
           '2022-01-23',
           '2023-04-03'),
 'constitucion': ('2021-09-15',
                  '2022-04-28',
                  '2022-06-07',
                  '2022-06-27',
                  '2022-08-11',
                  '2022-08-21',
                  '2023-08-11',
                  '2023-10-05',
                  '2021-08-01',
                  '2021-08-31',
                  '2022-06-02',
                  '2022-12-04',
                  '2023-02-17',
                  '2023-05-08',
                  '2022-01-13',
                  '2022-01-23',
                  '2022-02-27',
                  '2023-03-14',
                  '2022-02-17',
                  '2023-02-02')}

def verificar_fechas(rio, fechas):
    fechas = [str(f) for f in fechas]
    prohibidas = set(MUESTRAS_TEST[rio])
    conflicto = sorted(set(fechas) & prohibidas)
    if conflicto:
        raise ValueError(f"Escenas de prueba detectadas: {conflicto}")
    fuera = [f for f in fechas if not date.fromisoformat(FECHA_INICIO) <= date.fromisoformat(f) <= date.fromisoformat(FECHA_FIN)]
    if fuera:
        raise ValueError(f"Fechas fuera del periodo nuevo: {fuera}")

def obtener_configuracion_reentrenamiento(rio, raiz_proyecto=None):
    rio = rio.strip().lower()
    H = obtener_configuracion(rio, raiz_proyecto)
    raiz = H["raiz_proyecto"]
    base = raiz / "Reentrenamiento_v1" / "datos_nuevos" / H["nombre_carpeta"]
    resultados = base / "Resultados"
    control = resultados / "control_calidad"
    val = resultados / "validacion_manual"
    if not date.fromisoformat(FECHA_INICIO) <= date.fromisoformat(FECHA_FIN) < date.fromisoformat(H["fecha_inicio"]):
        raise ValueError("El periodo nuevo debe preceder al histórico")
    C = dict(H)
    C.update(fecha_inicio=FECHA_INICIO, fecha_fin=FECHA_FIN, max_imagenes=MAX_IMAGENES,
        base=base, sentinel_raw=base/"sentinel_raw", scl=base/"sentinel_raw"/"SCL",
        sentinel_filtrado=base/"sentinel_raw_filtrado", resultados=resultados,
        control_calidad=control, json_costa=control/H["json_costa"].name,
        mascara_oceano=control/H["mascara_oceano"].name,
        mascara_oceano_historica=H["mascara_oceano"],
        predicciones_originales=resultados/"predicciones_originales", predicciones_filtradas=resultados/"filtrados",
        validacion_manual=val, referencias=val/"mascaras_referencia", evaluacion=resultados/"evaluacion_nueva",
        analisis_final=resultados/"analisis_final_validacion", catalogo=base/f"catalogo_seleccion_{rio}_unificado.csv",
        control_scl=resultados/"control_calidad_nubosidad.csv", control_final=resultados/"control_calidad_final.csv")
    return C



def obtener_muestras_test():
    """Devuelve copias de las fechas y conteos históricos para 04, 05 y 07."""
    return {r: {"fechas": list(fs), "negativas": list(NEGATIVAS_TEST[r]),
                "n_positivas": len(fs) - len(NEGATIVAS_TEST[r]),
                "n_negativas": len(NEGATIVAS_TEST[r])}
            for r, fs in MUESTRAS_TEST.items()}


def obtener_manifiesto_test(raiz_proyecto=None):
    """Localiza y valida el manifiesto principal sin escribir ni cambiar sus bytes.

    Se prioriza reentrenamiento; se mantienen las ubicaciones alternativas
    históricas. Si existen varias copias candidatas, todas deben ser coherentes.
    Las copias de cada ejecución R03/R04/R05/R06 no se tocan.
    """
    raiz = Path(raiz_proyecto).resolve() if raiz_proyecto is not None else Path(__file__).resolve().parent
    candidatos = (raiz / "reentrenamiento" / "manifiesto_79_escenas.csv",
                  raiz / "Reentrenamiento_v1" / "manifiesto_79_escenas.csv",
                  raiz / "Reentrenamiento" / "manifiesto_79_escenas.csv")
    rutas = list(dict.fromkeys(p.resolve() for p in candidatos if p.is_file()))
    if not rutas:
        raise FileNotFoundError("No se encontró manifiesto_79_escenas.csv en: " +
                                ", ".join(str(p) for p in candidatos))
    esperadas = {(r, f, str(int(f in NEGATIVAS_TEST[r])))
                 for r, fs in MUESTRAS_TEST.items() for f in fs}
    for p in rutas:
        with p.open(encoding="utf-8-sig", newline="") as archivo:
            lector = csv.DictReader(archivo)
            if not {"rio", "fecha", "sin_pluma_confirmada"} <= set(lector.fieldnames or []):
                raise ValueError(f"Columnas incompatibles en manifiesto: {p}")
            filas = [(a["rio"], a["fecha"], a["sin_pluma_confirmada"]) for a in lector]
        if len(filas) != len(esperadas) or set(filas) != esperadas:
            raise ValueError(f"Manifiesto incompatible con la muestra histórica: {p}")
    return rutas[0]
