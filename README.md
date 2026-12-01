# Clasificación de género musical con YAMNet + BiGRU (GTZAN)

Proyecto integrador · IN1042 Aprendizaje Automático III · Universidad Iberoamericana León · Otoño 2026
**Equipo LuisFranMares:** Francisco Marín Castillo, Diego Mares Rodríguez y Luis Pablo López Iracheta
**Profesor:** Dr. Arturo Navarro Saucedo

## Qué hace el producto

El sistema recibe un archivo de audio (wav o mp3) y predice su género musical entre 10 clases: blues, classical, country, disco, hiphop, jazz, metal, pop, reggae y rock. También muestra cómo cambia la probabilidad de cada género a lo largo de la canción.

Está pensado para catalogar automáticamente bibliotecas musicales (por ejemplo, en estaciones de radio, sellos independientes o archivos sonoros), donde etiquetar a mano miles de pistas es lento y poco consistente.

![Arquitectura del sistema](figuras/arquitectura.png)

**Funcionamiento:** el audio se convierte a mono a 16 kHz y se toman sus 30 s centrales. **YAMNet** (una MobileNet v1 preentrenada en AudioSet, congelada) extrae un embedding de 1,024 dimensiones cada 0.48 s. Esos embeddings se promedian en 10 segmentos de 3 s. Una **BiGRU** entrenada sobre esa secuencia de 10 × 1,024 predice el género. Por separado, una red densa por segmento genera la curva de probabilidad en el tiempo que se muestra en la interfaz.

## Resultados principales

La evaluación es a nivel canción, sobre **150 canciones de prueba** que ningún modelo vio durante el entrenamiento ni el ajuste. La partición 70/15/15 se hizo por canción, antes de segmentar, para evitar fuga de información. En los modelos entrenados con 5 semillas se reporta media ± desviación estándar.

| Modelo | Accuracy (%) | F1-macro (%) | Parámetros |
|---|---|---|---|
| YAMNet zero-shot (sin entrenar) | 72.00 | 70.64 | 0 |
| CNN propia sobre log-Mel (Avance 1) | 74.00 | 73.43 | 94,858 |
| VGG16 fine-tuning (Avance 1) | 77.33 | 77.46 | 14,719,818 |
| YAMNet + densa por segmento + soft voting | 85.20 ± 1.81 | 85.22 ± 1.78 | 264,970 |
| Promedio de embeddings + regresión logística | 86.00 | 86.11 | 10,250 |
| **YAMNet + BiGRU sobre 10 segmentos (propuesta)** | **85.47 ± 0.65** | **85.64 ± 0.67** | 206,986 |
| YAMNet + BiGRU sobre ~63 cuadros (variante) | 82.53 ± 1.65 | 82.49 ± 1.70 | 206,986 |

Cambiar el extractor de ImageNet (VGG16) a uno de audio (YAMNet) subió la exactitud de 77 % a ~85 %. La BiGRU empata con las líneas base que no usan el orden temporal: McNemar exacta frente al soft voting, p = 0.344. Su ventaja es la estabilidad, con unas tres veces menos variación entre semillas. El análisis completo está en el reporte técnico y en [notebooks/02_yamnet_bigru.ipynb](notebooks/02_yamnet_bigru.ipynb).

### Extensiones evaluadas

| Extensión | Resultado |
|---|---|
| Ajuste fino de las 2 últimas capas de YAMNet ([04](notebooks/04_ajuste_fino_yamnet.ipynb)) | 86.67 ± 0.94 % frente a 86.44 ± 0.63 % del YAMNet congelado (McNemar p = 0.727): no mejora y sobreajusta |
| FMA *small* con partición por artista ([05](notebooks/05_fma_particion_artista.ipynb)) | 62.8 a 64.1 % en 8 géneros con artistas nunca vistos; la BiGRU no supera al promedio + regresión logística |
| Canción completa (`app.py`) | Ventanas de 30 s promediadas por duración; con un clip de 30 s da el mismo resultado que antes |
| Versión móvil ([docs/](docs/), [movil/](movil/)) | ONNX en el navegador; INT8 de pesos: 3.8 MB en lugar de 14.7 MB y 86.00 % de exactitud |

## Estructura del repositorio

```
├── app.py                         # Aplicación de demostración (Gradio), corre local
├── requirements.txt
├── modelos/                       # Modelos entrenados que usa la demo
│   ├── config_demo.json
│   ├── yamnet_bigru.keras
│   └── yamnet_densa_segmento.keras
├── notebooks/                     # Cuadernos ejecutados, con sus salidas
│   ├── 01_modulo_vision_cnn_transfer.ipynb
│   ├── 02_yamnet_bigru.ipynb
│   ├── 03_demo_gradio.ipynb
│   ├── 04_ajuste_fino_yamnet.ipynb     # mejora 1: ajuste de las últimas capas de YAMNet
│   └── 05_fma_particion_artista.ipynb  # mejora 2: FMA con partición por artista
├── docs/                          # Versión móvil: página web (GitHub Pages) que corre en el celular
│   └── modelos/                   # YAMNet, BiGRU y red densa en ONNX (float32 e INT8)
├── movil/                         # Scripts que exportan a ONNX, cuantizan y evalúan la versión móvil
├── figuras/                       # Figuras del reporte (extraídas de los cuadernos) y diagrama
├── capturas/                      # Capturas de la demo (demo.png) y de la versión móvil (movil.png)
└── estado_arte/                   # Documento del estado del arte y artículos de referencia
```

## Datos

Se usa **GTZAN** (Tzanetakis & Cook, 2002): 1,000 pistas de 30 s, 10 géneros y 100 pistas por género. La pista `jazz.00054` está corrupta y se descarta, así que quedan 999.

No hay que descargarlo a mano: los cuadernos lo obtienen de Kaggle con `kagglehub`:

```python
import kagglehub
path = kagglehub.dataset_download("andradaolteanu/gtzan-dataset-music-genre-classification")
# los audios quedan en <path>/Data/genres_original/<género>/<género>.000NN.wav
```

Página del dataset: https://www.kaggle.com/datasets/andradaolteanu/gtzan-dataset-music-genre-classification

## Instalación

Se requiere Python 3.10 o superior.

```bash
git clone https://github.com/DIEGOMR18059/aa3-clasificacion-genero-musical.git
cd aa3-clasificacion-genero-musical
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

La primera vez que se ejecuta, YAMNet se descarga automáticamente de TensorFlow Hub, por lo que se necesita conexión a internet.

## Cómo correr la aplicación de demostración

```bash
python app.py            # abre http://127.0.0.1:7860
python app.py --share    # además genera una liga pública temporal de Gradio
```

Se sube una canción y la app devuelve los 3 géneros más probables según la BiGRU, junto con una gráfica de la probabilidad de cada segmento de 3 s.

Por defecto se analiza **la canción completa** (hasta 15 min). La canción se divide en ventanas consecutivas de 30 s, que es la duración con la que se entrenó la BiGRU. La BiGRU clasifica cada ventana, y el género final es el promedio de las ventanas, ponderado por su duración. Una tabla muestra el género de cada ventana. Si se desmarca la casilla, se analizan solo los 30 s centrales, como en el entrenamiento; con un clip de 30 s, los dos modos dan exactamente el mismo resultado. Como GTZAN solo tiene fragmentos de 30 s, no se puede medir con él si analizar la canción completa mejora la exactitud.

![Demo funcionando](capturas/demo.png)

La captura usa un audio de prueba de 3 min formado por seis fragmentos del conjunto de prueba de GTZAN (classical, jazz, reggae, hiphop, rock y metal): cada ventana de 30 s recibe su género correcto.

La demo también puede correrse en Colab con [notebooks/03_demo_gradio.ipynb](notebooks/03_demo_gradio.ipynb), que lee los modelos desde Google Drive.

## Cómo reproducir los resultados

Los cuadernos están pensados para **Google Colab con GPU T4** (Entorno de ejecución → Cambiar tipo de entorno → T4 GPU) y guardan la caché y los modelos en Google Drive. Se corren en este orden:

1. **[01_modulo_vision_cnn_transfer.ipynb](notebooks/01_modulo_vision_cnn_transfer.ipynb)** (Avance 1). Hace la partición por canción, extrae espectrogramas log-Mel en parches de 3 s y entrena la CNN propia y el transfer learning (MobileNetV2, ResNet50V2, EfficientNetB0 y VGG16). Evalúa por segmento y por canción con soft voting, e incluye Grad-CAM. Las celdas marcadas **(SALTAR)** se omiten si ya se tienen los `.keras` en Drive.
2. **[02_yamnet_bigru.ipynb](notebooks/02_yamnet_bigru.ipynb)** (sistema final). Usa la misma partición, extrae los embeddings de YAMNet y entrena y evalúa todas las líneas base y la BiGRU con 5 semillas. Incluye la tabla de resultados, las matrices de confusión, el análisis de errores y la prueba de McNemar. En la sección 7 guarda los modelos de la demo. La primera ejecución tarda unos minutos en extraer los embeddings; después usa la caché de Drive.
3. **[03_demo_gradio.ipynb](notebooks/03_demo_gradio.ipynb)** (opcional). Es la demo en Colab. En local se usa `app.py`.
4. **[04_ajuste_fino_yamnet.ipynb](notebooks/04_ajuste_fino_yamnet.ipynb)** (mejora 1). Reconstruye YAMNet en Keras 3 con los pesos oficiales (`yamnet.h5`) y verifica que da los mismos embeddings que TF Hub. Después ajusta sus últimas K capas en dos etapas (primero la cabeza, luego K capas con una tasa 10 veces menor) y elige K con validación. Lo compara con YAMNet congelado usando la misma cabeza y el mismo split, y vuelve a entrenar la BiGRU sobre los embeddings ajustados.
5. **[05_fma_particion_artista.ipynb](notebooks/05_fma_particion_artista.ipynb)** (mejora 2). Usa FMA `small` (8,000 pistas, 8 géneros, 2,309 artistas) con una partición por artista (`StratifiedGroupKFold`), donde ningún artista aparece en dos particiones. Entrena los mismos modelos del cuaderno 02 con esa partición y con una partición aleatoria por pista, para medir cuánto infla los resultados el efecto del artista. Descarga FMA desde `os.unil.cloud.switch.ch` y guarda la caché de embeddings en Drive.

La semilla de la partición es `random_state=42` y la de los modelos va de [42, 7, 123, 2024, 31415]. El conjunto de prueba se usa una sola vez por modelo. Los hiperparámetros se eligen con el de validación.

## Versión móvil

**Página:** https://diegomr18059.github.io/aa3-clasificacion-genero-musical/

Es el mismo sistema (YAMNet + BiGRU, canción completa en ventanas de 30 s), pero corriendo **dentro del navegador del celular** con [onnxruntime-web](https://onnxruntime.ai/docs/tutorials/web/): la canción no sale a ningún servidor. La página decodifica el audio, lo pasa a 16 kHz, calcula el log-Mel de YAMNet en JavaScript ([docs/audio.js](docs/audio.js)) y corre los tres modelos en ONNX. También mide cuánto tarda cada paso en el dispositivo y permite comparar las dos versiones.

| Versión | Tamaño | Accuracy test (%) | F1-macro test (%) | Mismo género que float32 | En la página |
|---|---|---|---|---|---|
| float32 (original) | 14.7 MB | 85.33 | 85.31 | — | Sí |
| **INT8 (pesos cuantizados)** | **3.8 MB** | **86.00** | **86.06** | 97.3 % (4 de 150 canciones cambian) | Sí |
| INT8 completa (pesos y activaciones) | 4.1 MB | 50.67 | 45.78 | 52.7 % | No |

Evaluado sobre las mismas 150 canciones de prueba de los cuadernos, con el mismo procesamiento de la página ([movil/resultados_movil.csv](movil/resultados_movil.csv)). La versión float32 da exactamente el 85.33 % de la BiGRU con semilla 42 del cuaderno 02, lo que confirma que la exportación a ONNX y el log-Mel en JavaScript reproducen el modelo original.

- **INT8 de pesos:** cada peso se guarda en 8 bits con una escala por canal de salida y se convierte a float al ejecutarse. La descarga es casi **4 veces menor** con la misma exactitud (la diferencia de 0.67 puntos es una canción). No es más rápida: en un iPhone con Safari, YAMNet procesa 30 s de audio en 362 ms con float32 y 359 ms con INT8 ([capturas/movil_iphone.png](capturas/movil_iphone.png)); en Chrome de escritorio, entre 0.5 y 1.5 s con ambas. En CPU con Python, INT8 es más lenta porque convierte los pesos en cada ejecución.
- **INT8 completa:** cuantizar también las activaciones (cuantización estática QDQ, calibrada con 60 canciones de entrenamiento) baja la exactitud a 50.67 %. El 77 % de las activaciones de YAMNet valen 0 después de ReLU y unos pocos valores son grandes: con 8 bits por capa se pierden los valores pequeños y el error se acumula en sus 27 convoluciones. Por eso no se usa en la página.

**Cómo reconstruirla** (en el entorno de la sección de instalación):

```bash
pip install onnx onnxruntime
python movil/exportar_onnx.py          # exporta los modelos a ONNX y los verifica contra Keras
python movil/cuantizar_y_evaluar.py    # cuantiza a INT8 y evalúa en GTZAN (necesita movil/split_canciones.json)
python -m http.server 8000 -d docs     # prueba local en http://127.0.0.1:8000
```

`movil/split_canciones.json` es el split de los cuadernos 02 y 04 (en Drive, `AA3_Proyecto_P2/split_canciones.json`). No se puede recalcular en local porque `glob` devuelve los archivos en otro orden que en Colab.

## Modelos entrenados

- **Sistema final (demo):** `modelos/yamnet_bigru.keras` y `modelos/yamnet_densa_segmento.keras`, en este repositorio (unos 3 MB cada uno).
- **Modelos del Avance 1:** la CNN propia y los modelos de transfer learning (unos 356 MB en total; ResNet50V2 pesa 207 MB) están en esta carpeta pública de Google Drive: https://drive.google.com/drive/folders/1-2cJBH_iBxZY7Lbs-e_Ig846jsB6SYXd?usp=sharing

  | Archivo | Modelo | Exactitud por parche / por canción |
  |---|---|---|
  | `mejor_modelo_cnn_gtzan.keras` | CNN propia | 71.45 % / 74.00 % |
  | `best_MobileNetV2.keras` | MobileNetV2 (ajuste fino) | 67.71 % / 76.67 % |
  | `best_ResNet50V2.keras` | ResNet50V2 (ajuste fino) | 63.64 % / 75.33 % |
  | `best_EfficientNetB0.keras` | EfficientNetB0 (ajuste fino) | 68.51 % / 76.67 % |
  | `best_VGG16.keras` | VGG16 (ajuste fino) | 70.38 % / 77.33 % |

  Para usarlos en `01_modulo_vision_cnn_transfer.ipynb` o en la sección 3.2 de `02_yamnet_bigru.ipynb`, se copian a la raíz de Google Drive (`MyDrive/`).

## Reporte y presentación

- Reporte técnico: [reporte/AA3_Proyecto_Final_Equipo_LuisFranMares.pdf](reporte/AA3_Proyecto_Final_Equipo_LuisFranMares.pdf) (fuente editable: el `.docx` de la misma carpeta)
- Presentación: [reporte/AA3_Presentacion_Final_Equipo_LuisFranMares.pdf](reporte/AA3_Presentacion_Final_Equipo_LuisFranMares.pdf) (fuente editable: el `.pptx` de la misma carpeta)
- Presentación corta para la exposición (12 diapositivas, se enfoca en lo nuevo respecto al Avance 2): [reporte/AA3_Presentacion_Final_Corta.pdf](reporte/AA3_Presentacion_Final_Corta.pdf)
- Infografía: [figuras/infografia.pdf](figuras/infografia.pdf)
- Estado del arte: [estado_arte/](estado_arte/)

Los `.docx` y `.pptx` de [reporte/](reporte/) se generan con `python reporte/generar_reporte.py` y `python reporte/generar_presentacion.py` (requieren `python-docx` y `python-pptx`). `reporte/exportar_pdf.py` actualiza el índice y exporta a PDF con Word (Windows).

## Referencias principales

- Gemmeke, J. F., et al. (2017). Audio Set: An ontology and human-labeled dataset for audio events. *ICASSP 2017*, 776–780. https://doi.org/10.1109/ICASSP.2017.7952261
- Hershey, S., et al. (2017). CNN architectures for large-scale audio classification. *ICASSP 2017*, 131–135. https://doi.org/10.1109/ICASSP.2017.7952132
- Howard, A. G., et al. (2017). MobileNets: Efficient convolutional neural networks for mobile vision applications (arXiv:1704.04861). arXiv. https://doi.org/10.48550/arXiv.1704.04861
- Sturm, B. L. (2013). The GTZAN dataset: Its contents, its faults, their effects on evaluation, and its future use. *arXiv:1306.1461*. https://doi.org/10.48550/arXiv.1306.1461
- Tzanetakis, G., & Cook, P. (2002). Musical genre classification of audio signals. *IEEE Transactions on Speech and Audio Processing, 10*(5), 293–302. https://doi.org/10.1109/TSA.2002.800560
- YAMNet en TensorFlow Hub: https://tfhub.dev/google/yamnet/1

## Uso responsable

El modelo se entrenó con GTZAN, que es pequeño, tiene defectos documentados (pistas repetidas y etiquetas dudosas) y está sesgado hacia música occidental de antes de 2002. Las predicciones deben tomarse como una sugerencia para catalogar, no como una etiqueta definitiva. Usen solo fragmentos de canciones con derechos de autor y no redistribuyan el audio.
