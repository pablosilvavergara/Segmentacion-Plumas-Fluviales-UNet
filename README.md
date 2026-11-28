# Segmentación automática de plumas sedimentarias mediante U-Net

Proyecto de memoria de título sobre la transferencia espacial y el ajuste fino de una red neuronal U-Net para delimitar plumas sedimentarias visibles en desembocaduras chilenas mediante imágenes satelitales Sentinel-2 L2A.

## 1. Descripción

El proyecto parte de un modelo U-Net previamente entrenado con imágenes de la desembocadura del río Maipo (M0). Se evalúa su capacidad de segmentación en tres desembocaduras distintas y, posteriormente, se ajustan sus pesos con imágenes adicionales de estos sitios para obtener un modelo adaptado (M1).

El procedimiento permite descargar imágenes satelitales, controlar su calidad, delimitar el dominio oceánico, generar máscaras de pluma, estimar su superficie en km² y comparar las predicciones con referencias manuales. También incluye un notebook de aplicación para procesar nuevas fechas sin repetir el entrenamiento.

### Áreas de estudio

| Río | Área de interés (lon mín., lat mín., lon máx., lat máx.; WGS84) | Escenas de prueba | Escenas adicionales |
|---|---|---:|---:|
| Aconcagua | -71.66, -33.00, -71.46, -32.82 | 27 | 20 |
| Itata | -73.015, -36.48, -72.815, -36.30 | 26 | 20 |
| Maule (Constitución) | -72.58, -35.42, -72.35, -35.22 | 26 | 20 |
| **Total** | | **79** | **60** |

Las 79 escenas de prueba (69 positivas y 10 negativas) se mantienen fijas en ambas evaluaciones. Las 60 escenas adicionales corresponden al período 2021-01-01 a 2023-10-22 y se dividen en 48 de entrenamiento y 12 de validación interna. La separación se realiza por escena completa, considerando agrupaciones temporales, antes de generar los parches.

## 2. Requisitos e instalación

El proyecto fue desarrollado en Python 3.12, con notebooks Jupyter ejecutados en Visual Studio Code y TensorFlow 2.21.0. El entrenamiento documentado se realizó en CPU bajo Windows; una GPU no es indispensable, aunque puede reducir los tiempos si se configura un entorno compatible.

Requisitos:

- Python 3.12.
- Visual Studio Code con extensiones Python y Jupyter, o Jupyter Notebook.
- LabelMe para generar las referencias manuales y los polígonos de océano.
- Cuenta en [Copernicus Data Space Ecosystem](https://dataspace.copernicus.eu/) y credenciales OAuth de Sentinel Hub para descargar imágenes.
- Espacio de almacenamiento suficiente para GeoTIFF, máscaras, modelos y parches de entrenamiento.

Abrir una terminal en la raíz del proyecto y crear un entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install tensorflow==2.21.0 numpy pandas rasterio pillow scipy pyproj matplotlib requests shapely jupyter ipykernel labelme
```

En Linux o macOS, la activación equivalente es `source .venv/bin/activate`.

Seleccionar el intérprete `.venv` como kernel de los notebooks. La lista de paquetes se basa en las importaciones del código; no constituye un entorno completamente fijado y verificado para todas las plataformas.

## 3. Estructura del proyecto

Los módulos de configuración deben conservar su nombre exacto y ubicarse en la raíz. Los notebooks pueden mantenerse en `Notebooks_Comunes/` o en la raíz. El siguiente esquema muestra las rutas principales que utiliza el código, incluyendo archivos de entrada y carpetas generadas durante la ejecución.

```text
ProyectoIAX_PLUMA_MAIPO/
├── README.md
├── configuracion_desembocaduras.py
├── configuracion_reentrenamiento.py
├── Notebooks_Comunes/
│   ├── 00_descarga_sentinel.ipynb
│   ├── 00b_mascara_oceanica.ipynb
│   ├── 01_control_calidad.ipynb
│   ├── 02_segmentacion_unet.ipynb
│   ├── 03_catalogo_visual.ipynb
│   ├── 04_referencias_labelme.ipynb
│   ├── 05_validacion_y_analisis.ipynb
│   ├── 06_comparacion_desembocaduras.ipynb
│   ├── R03_preparar_entrenamiento.ipynb
│   ├── R04_reentrenamiento_unet.ipynb
│   ├── R05_evaluacion_independiente.ipynb
│   ├── R06_comparacion_modelos.ipynb
│   └── Z01_aplicacion_modelo_reentrenado.ipynb
├── entrega3/Data/modelos/
│   └── unet_maipo_final.keras
├── Otras_Desembocaduras/
│   ├── Aconcagua/
│   ├── Itata/
│   └── Constitucion/
├── Reentrenamiento_v1/
│   ├── manifiesto_79_escenas.csv
│   ├── datos_nuevos/
│   ├── conjuntos_entrenamiento/dataset_R03_v1/
│   ├── modelos_reentrenados/R04_v1/
│   │   ├── unet_reentrenada_v1.keras
│   │   ├── config_R04.json
│   │   └── estado.json
│   ├── evaluacion_independiente/
│   └── comparacion_modelos/
└── Aplicaciones/
```

Dentro de cada carpeta histórica de río se utilizan `sentinel_raw/` (incluye `SCL/`), `sentinel_raw_filtrado/` y `Resultados/`. En `Resultados/control_calidad/` se conserva el JSON de costa (`<rio>_referencia_costa.json`) y el PNG binario (`mascara_oceano_<rio>.png`). En `Resultados/validacion_manual/` se conservan las anotaciones históricas y `mascaras_referencia/`. Las anotaciones nuevas para el ajuste fino se ubican en `Reentrenamiento_v1/datos_nuevos/<NombreRío>/Etiquetado_R02/`.

**Importante:** descargar únicamente los notebooks y los módulos Python no basta para reproducir las métricas de la memoria. También se requieren los modelos, imágenes, anotaciones, máscaras, decisiones de calidad, catálogos de claridad históricos, manifiestos y metadatos correspondientes. Los notebooks verifican su existencia y, cuando corresponde, su integridad mediante SHA-256. Si estos insumos no están publicados, deben solicitarse a los responsables del proyecto. No sustituirlos por archivos vacíos ni desactivar las verificaciones.

## 4. Orden de ejecución

### Etapa I. Evaluación de la transferencia espacial

Ejecutar los notebooks 00 a 05 para cada río (`aconcagua`, `itata`, `constitucion`), seleccionando `ETAPA = "generalizacion"` en los notebooks que incluyen esa opción. Finalmente, ejecutar 06 una vez para comparar los tres sitios.

| Notebook | Función principal |
|---|---|
| `00_descarga_sentinel.ipynb` | Consulta el catálogo de Copernicus y descarga GeoTIFF RGB + NIR y SCL. |
| `00b_mascara_oceanica.ipynb` | Prepara el RGB de referencia, rasteriza el polígono oceánico trazado en LabelMe y verifica la costa y boca. |
| `01_control_calidad.ipynb` | Evalúa nubosidad, sombras, datos faltantes y consistencia espacial; permite revisar y exportar escenas aptas. |
| `02_segmentacion_unet.ipynb` | Aplica el modelo original M0, reconstruye las predicciones, filtra tierra y calcula superficies geodésicas. |
| `03_catalogo_visual.ipynb` | Clasifica manualmente la presencia y claridad de las plumas, sin utilizar las predicciones como criterio de evaluación. |
| `04_referencias_labelme.ipynb` | Prepara las imágenes para LabelMe, audita los JSON y convierte las anotaciones en máscaras de referencia. |
| `05_validacion_y_analisis.ipynb` | Compara M0 con las referencias manuales y calcula métricas por escena y por río. |
| `06_comparacion_desembocaduras.ipynb` | Consolida la evaluación inicial y compara el desempeño entre desembocaduras y niveles de claridad. |

Los módulos 02, 03 y 04 constituyen entradas para 05. La anotación manual y la clasificación visual deben realizarse de forma independiente de las predicciones. El notebook 05 selecciona catálogos de claridad históricos por nombre de archivo; si se reproducen con nombres nuevos, debe documentarse el cambio y comprobarse que las clasificaciones coincidan con las originales. El notebook 06 permite seleccionar la fuente histórica o unificada de cada río.

### Etapa II. Ajuste fino y comparación de modelos

1. Ejecutar `00_descarga_sentinel.ipynb` y `01_control_calidad.ipynb` con `ETAPA = "reentrenamiento"` para los tres ríos. Se reutiliza la máscara oceánica histórica cuando la geometría coincide.
2. Ejecutar `04_referencias_labelme.ipynb` con `ETAPA = "reentrenamiento"` y preparar las 20 referencias adicionales de cada río. Conservar los inventarios de etiquetado R02 y las confirmaciones de ausencia de pluma cuando corresponda.
3. Verificar que el manifiesto `manifiesto_79_escenas.csv` esté disponible en una ubicación admitida por `obtener_manifiesto_test()` y que coincida con las fechas y negativas fijadas en la configuración.
4. Ejecutar los siguientes notebooks, en orden, para el conjunto de los tres sitios:

| Notebook | Función principal |
|---|---|
| `R03_preparar_entrenamiento.ipynb` | Divide las 60 escenas en entrenamiento y validación, genera parches RGB, etiquetas y máscaras de supervisión. |
| `R04_reentrenamiento_unet.ipynb` | Ajusta los pesos de M0 mediante pérdida BCE + Dice en píxeles válidos y selecciona el mejor modelo según la pérdida de validación. |
| `R05_evaluacion_independiente.ipynb` | Evalúa ambos modelos sobre las mismas 79 escenas con idéntico procesamiento y referencias. |
| `R06_comparacion_modelos.ipynb` | Compara métricas, áreas, claridad, tamaño de pluma, presencia y resultados visuales de M0 y M1. |

La muestra de prueba no se utiliza para actualizar pesos ni seleccionar la época de entrenamiento. No modificar sus fechas para favorecer las métricas.

### Etapa III. Aplicación a nuevas imágenes

Para utilizar el modelo ya reentrenado sin repetir las etapas de investigación, abrir `Z01_aplicacion_modelo_reentrenado.ipynb` (identificado como A01 en su encabezado).

El notebook requiere el modelo M1, su `estado.json` y `config_R04.json` de la corrida R04_v1, la máscara oceánica PNG y su JSON original, al menos un GeoTIFF histórico de referencia para verificar la grilla, ambos módulos de configuración y, para nuevas descargas, acceso a Copernicus.

En el bloque 1, configurar por ejemplo:

```python
RIO = "aconcagua"
FECHA_INICIO = "2026-05-08"
FECHA_FIN = "2026-11-09"
MAX_IMAGENES = 5
MAX_NUBES = 20
ID_APLICACION = "v1"
MODELO = "reentrenado"
DESCARGAR = True
```

El período es ilustrativo y debe ajustarse al estudio. El notebook excluye fechas históricas de prueba y ajuste, además de las imágenes históricas disponibles localmente.

- Ejecutar los bloques 1 a 4 y revisar todas las imágenes de la galería de calidad.
- Registrar excepciones justificadas en `DECISIONES_MANUALES` y activar `REVISION_VISUAL_COMPLETADA` únicamente al terminar la revisión.
- Activar `SEGMENTAR = True` en el bloque 7 y consultar los resultados en el bloque 8.
- Para consultar una corrida existente, mantener `DESCARGAR = False` y `SEGMENTAR = False`, respetando la configuración guardada. Utilizar otro `ID_APLICACION` si se modifican parámetros.

Los productos se guardan de forma independiente en `Aplicaciones/<NombreRío>/<fecha_inicio>_<fecha_fin>_<ID>/Resultados/`. Incluyen máscaras PNG y GeoTIFF, comparaciones visuales, tablas CSV de superficie en km² y una serie temporal. No se calculan IoU ni Dice sin referencias manuales.

## 5. Parámetros metodológicos

| Parámetro | Configuración |
|---|---|
| Imágenes | Sentinel-2 L2A; B04, B03, B02, B08 y SCL |
| Grilla de trabajo | 512 × 512 píxeles; EPSG:4326 |
| Entrada U-Net | RGB (B04, B03, B02); 128 × 128 × 3 |
| Normalización | Percentiles 2 y 98 por banda y escena |
| Parches | 128 × 128; stride 64; 49 ventanas por escena |
| Reconstrucción | Promedio de probabilidades en zonas superpuestas |
| Posprocesamiento | Gaussiano σ=8, umbral >0,5; gaussiano σ=6, umbral >0,3; relleno de huecos y máscara oceánica |
| Control de calidad SCL | 15 % afectación oceánica, 10 % en la boca y 5 % sin datos; revisión visual |
| Cálculo de superficie | Área geodésica por fila de píxeles, elipsoide WGS84 |
| Ajuste fino | Todas las capas entrenables; Adam, tasa 1e-5, lote 8 |
| Función de pérdida | BCE + (1 − Dice suave), sobre píxeles supervisados |
| Entrenamiento | Hasta 50 épocas; paciencia 8; semilla 42 |

La configuración común se encuentra en `configuracion_desembocaduras.py`. Los períodos, fechas reservadas y controles de separación del ajuste se encuentran en `configuracion_reentrenamiento.py`.

La clasificación visual considera contraste, nitidez de bordes y continuidad de la pluma (0 a 2 puntos por criterio). La suma define claridad baja (0–2), media (3–4) o alta (5–6). Las escenas sin pluma discernible no reciben una categoría de claridad positiva.

## 6. Principales resultados de la memoria

| Desembocadura | IoU micro M0 | IoU micro M1 |
|---|---:|---:|
| Aconcagua | 0,5068 | 0,6936 |
| Itata | 0,1838 | 0,6311 |
| Constitución | 0,3603 | 0,7023 |
| **Global** | **0,2842** | **0,6656** |

El Dice micro global aumentó de 0,4426 a 0,7993 y el error absoluto medio de superficie disminuyó de 55,67 a 28,33 km². El modelo adaptado detectó las 69 escenas positivas, frente a 52 del modelo original, pero los falsos positivos de presencia aumentaron de 5 a 7 entre las diez escenas negativas.

El IoU medio por escena positiva después del ajuste fue 0,8154 en claridad alta, 0,6033 en claridad media y 0,5052 en claridad baja. Estos resultados respaldan el uso de una clasificación visual previa como herramienta de control, aunque no prueban que la selección de escenas claras elimine errores ni garantice reproducibilidad entre observadores.

Estos valores corresponden a los resultados documentados en la memoria y a su muestra fija, no a una validación nueva de este repositorio.

## 7. Alcance y aplicaciones

El proyecto proporciona una base para construir series temporales de superficie de plumas visibles y estudiar su relación con caudales, precipitaciones, oleaje, estacionalidad y variabilidad hidroclimática (por ejemplo, El Niño–Oscilación del Sur). También puede apoyar futuras investigaciones sobre cambios de largo plazo asociados al clima.

Las máscaras RGB representan la extensión superficial visible, no mediciones directas de concentración de sedimentos o transporte de masa. Estudiar relaciones causales con el clima exige incorporar variables físicas independientes y controlar el sesgo temporal introducido por la disponibilidad y calidad de imágenes. Las escenas descartadas no deben contabilizarse como área cero.

El ajuste fino se evaluó en nuevas fechas de los tres sitios utilizados para adaptar el modelo. Su transferencia a desembocaduras inéditas requiere validación adicional. La selección dirigida de escenas, la escasez de negativas y la subjetividad de las anotaciones también limitan el alcance de las métricas.

## 8. Reproducibilidad y seguridad

- Abrir el proyecto desde su raíz y ejecutar cada notebook de arriba hacia abajo.
- Revisar las variables de río, etapa, versión y fechas antes de ejecutar.
- Mantener las opciones de descarga, exportación y entrenamiento en `False` durante una auditoría de datos existentes; activarlas únicamente para la operación que se desea realizar. En Z01 revisar especialmente los interruptores `DESCARGAR`, `REVISION_VISUAL_COMPLETADA` y `SEGMENTAR`, que pueden estar activados en la versión guardada.
- Conservar los nombres, rutas y metadatos de las corridas originales. Usar nuevas versiones para nuevos experimentos.
- No publicar contraseñas, tokens OAuth, secretos de cliente, archivos `.env`, carpetas `.venv`, cachés ni salidas de notebooks que contengan información privada. Las descargas solicitan credenciales durante la ejecución.
- Para una publicación completa, comprobar permisos de distribución de los modelos originales, datos y anotaciones, y ofrecer los archivos grandes mediante almacenamiento complementario si fuera necesario.

## 9. Referencias y cita del proyecto

- Ronneberger, O., Fischer, P., & Brox, T. (2015). *U-Net: Convolutional Networks for Biomedical Image Segmentation*. MICCAI. [https://doi.org/10.1007/978-3-319-24574-4_28](https://doi.org/10.1007/978-3-319-24574-4_28).
- [Copernicus Data Space Ecosystem](https://dataspace.copernicus.eu/).
- Memoria de título: *Evaluación de la transferencia espacial y del ajuste fino de una red U-Net para la segmentación de plumas sedimentarias en desembocaduras chilenas*.

Si se utiliza este procedimiento en una investigación, citar la memoria y la versión del repositorio empleada. Completar los datos de autoría, institución, año y enlace definitivo antes de la publicación.

## 10. Licencia

La licencia del código, los modelos y los datos debe definirse de acuerdo con los permisos de sus respectivos autores y titulares. La publicación del repositorio no implica por sí sola autorización para redistribuir todos los insumos.
