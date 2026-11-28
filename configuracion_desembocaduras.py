"""Configuración central para unificar los notebooks Sentinel-2 / U-Net.

Colocar este archivo en la raíz del proyecto 'ProyectoIAX_PLUMA_MAIPO'.
Este módulo define rutas y parámetros, pero NO cambia los notebooks históricos.

Uso, una vez que los notebooks comunes importen esta configuración:
    from configuracion_desembocaduras import obtener_configuracion
    C = obtener_configuracion('aconcagua')
    # Para estudiar otro río, cambiar únicamente el nombre.
"""

from pathlib import Path

# Parámetros metodológicos compartidos; NO variarlos entre ríos sin documentarlo.
COMUN = {
    "ancho": 512,
    "alto": 512,
    "max_nubes": 20,
    "max_imagenes": 100,
    "percentil_normalizacion": 2,
    "tamano_parche": 128,
    "stride": 64,
    "sigma_probabilidad": 8,
    "umbral_probabilidad": 0.5,
    "sigma_mascara": 6,
    "umbral_mascara": 0.3,
    "radio_boca_px": 45,
    "umbral_nubosidad_oceano_pct": 15.0,
    "umbral_nubosidad_boca_pct": 10.0,
    "umbral_sin_datos_pct": 5.0,
    "clases_scl_afectadas": (3, 8, 9, 10),
    "clases_scl_sin_datos": (0, 1),
    "crs": "EPSG:4326",
}

# Parámetros geográficos específicos y periodos REALMENTE usados en el notebook 00.
# Para una comparación temporal controlada, seleccionar explícitamente el mismo
# intervalo de fechas para ambos sitios (no cambiarlo inadvertidamente).
RIOS = {
    "aconcagua": {
        "nombre_carpeta": "Aconcagua",
        "bbox": (-71.66, -33.00, -71.46, -32.82),
        "fecha_inicio": "2023-10-23",
        "fecha_fin": "2026-05-07",
        "boca_fila": 285,
        "boca_columna": 385,
    },
    "constitucion": {
        "nombre_carpeta": "Constitucion",
        "bbox": (-72.58, -35.42, -72.35, -35.22),
        "fecha_inicio": "2023-10-23",
        "fecha_fin": "2026-11-09",
        "boca_fila": 255,
        "boca_columna": 365,
    },
    "itata": {
        "nombre_carpeta": "Itata",
        # BBOX preliminar WGS84: revisar RGB de prueba antes de descargar todo.
        # Orden: lon_min, lat_min, lon_max, lat_max.
        "bbox": (-73.015, -36.48, -72.815, -36.30),
        # Periodo de Aconcagua para facilitar una comparacion temporal.
        "fecha_inicio": "2023-10-23",
        "fecha_fin": "2026-05-07",
        # Centro aproximado de la boca, en pixeles de imagen 512x512.
        # Ajustar luego de inspeccion visual del RGB.
        "boca_fila": 244,
        "boca_columna": 375,
    },
}


def obtener_configuracion(rio: str, raiz_proyecto: str | Path | None = None) -> dict:
    """Devuelve parámetros y rutas aisladas para un río.

    raiz_proyecto: carpeta que contiene 'Otras_Desembocaduras' y 'entrega3'.
    Si se omite, se usa la carpeta donde se guardó este archivo.
    No se requiere conexión a internet ni instalar dependencias.
    """
    identificador = rio.strip().lower()
    if identificador not in RIOS:
        raise ValueError(
            f"Río '{rio}' no configurado. Disponibles: {', '.join(RIOS)}"
        )

    raiz = (Path(raiz_proyecto).expanduser() if raiz_proyecto else Path(__file__).parent).resolve()
    variables = {**COMUN, **RIOS[identificador]}
    base = raiz / "Otras_Desembocaduras" / variables["nombre_carpeta"]
    resultados = base / "Resultados"
    control = resultados / "control_calidad"
    val = resultados / "validacion_manual"

    variables.update({
        "rio": identificador,
        "raiz_proyecto": raiz,
        "base": base,
        "modelo": raiz / "entrega3" / "Data" / "modelos" / "unet_maipo_final.keras",
        "sentinel_raw": base / "sentinel_raw",
        "scl": base / "sentinel_raw" / "SCL",
        "sentinel_filtrado": base / "sentinel_raw_filtrado",
        "resultados": resultados,
        "control_calidad": control,
        "json_costa": control / f"{identificador}_referencia_costa.json",
        "mascara_oceano": control / f"mascara_oceano_{identificador}.png",
        "predicciones_originales": resultados / "predicciones_originales",
        "predicciones_filtradas": resultados / "filtrados",
        "validacion_manual": val,
        "referencias": val / "mascaras_referencia",
        "evaluacion": resultados / "evaluacion_nueva",
        "analisis_final": resultados / "analisis_final_validacion",
        "catalogo": base / f"catalogo_seleccion_{identificador}.csv",
        "control_scl": resultados / "control_calidad_nubosidad.csv",
        # Nombre de salida a usar en notebooks NUEVOS, sin alterar archivos anteriores.
        "control_final": resultados / "control_calidad_final.csv",
    })

    x1, y1, x2, y2 = variables["bbox"]
    if not (x1 < x2 and y1 < y2):
        raise ValueError("BBOX inválido: se espera lon_min, lat_min, lon_max, lat_max")
    if not (0 <= variables["boca_fila"] < variables["alto"] and
            0 <= variables["boca_columna"] < variables["ancho"]):
        raise ValueError("Centro de la desembocadura fuera de la grilla")
    return variables


if __name__ == "__main__":
    for rio in RIOS:
        c = obtener_configuracion(rio)
        print(rio.upper(), "| BBOX:", c["bbox"], "| Base:", c["base"])
