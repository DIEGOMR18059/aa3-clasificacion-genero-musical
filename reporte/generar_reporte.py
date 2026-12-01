"""Generate the technical report (Word) from the project's results.

Usage:  python reporte/generar_reporte.py
Output: reporte/AA3_Proyecto_Final_Equipo_LuisFranMares.docx

Text marked [[...]] is highlighted in yellow: it must be completed by the team
(demo screenshot) before exporting the PDF.
"""
import os
import sys

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_helpers import INK, Report, add_runs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figuras")
OUT = os.path.join(ROOT, "reporte", "AA3_Proyecto_Final_Equipo_LuisFranMares.docx")
REPO = "https://github.com/DIEGOMR18059/aa3-clasificacion-genero-musical"

R = Report()
d = R.doc

# =====================================================================
# PORTADA
# =====================================================================
for _ in range(2):
    d.add_paragraph()
R.p("**Universidad Iberoamericana León**", align="center", size=14, space_after=2)
R.p("Departamento de Ingenierías", align="center", size=11, space_after=30)
R.p("**Clasificación automática de género musical con YAMNet y una red recurrente bidireccional "
    "(BiGRU) sobre el conjunto GTZAN**", align="center", size=20, space_after=14, color=INK)
R.p("Reporte técnico · Proyecto integrador final", align="center", size=13, space_after=40)
R.p("**Equipo LuisFranMares**", align="center", size=12, space_after=6)
for name in ("Francisco Marín Castillo", "Diego Mares Rodríguez", "Luis Pablo López Iracheta"):
    R.p(name, align="center", size=12, space_after=2)
d.add_paragraph()
d.add_paragraph()
R.p("IN1042 Aprendizaje Automático III · Grupo A7", align="center", size=11, space_after=2)
R.p("Profesor: Dr. Arturo Navarro Saucedo", align="center", size=11, space_after=2)
R.p("León, Guanajuato, México · 1 de diciembre de 2026", align="center", size=11, space_after=24)
R.p(f"Repositorio: {REPO}", align="center", size=10)
R.page_break()

# =====================================================================
# RESUMEN
# =====================================================================
R.p("**Resumen**", align="center", size=14, space_after=8)
R.p("El volumen de música que se publica en plataformas digitales hace inviable catalogarla a mano: en 2024 se "
    "subieron en promedio unas 99,000 pistas nuevas por día a los servicios de streaming (Luminate, 2025). Este "
    "trabajo presenta un sistema que clasifica automáticamente una pista de audio en uno de diez géneros musicales "
    "y lo pone a disposición mediante una aplicación web. El sistema usa YAMNet, una red convolucional preentrenada "
    "en AudioSet, como extractor congelado de representaciones de audio, y una red recurrente bidireccional con "
    "unidades GRU (BiGRU) que procesa la secuencia de diez embeddings de 3 s que resume cada canción. Se entrenó y "
    "evaluó en GTZAN (999 pistas de 30 s) con una partición 70/15/15 hecha por canción, de modo que ningún "
    "fragmento de una canción de prueba se usó para entrenar. Sobre 150 canciones de prueba, evaluadas una sola "
    "vez, la BiGRU alcanzó una exactitud de 85.47 % ± 0.65 y un F1-macro de 85.64 % ± 0.67 (media de cinco "
    "semillas), frente a 77.33 % del mejor modelo basado en ImageNet (VGG16) y 72.00 % de YAMNet sin "
    "entrenamiento adicional. Sin embargo, no superó de forma significativa a las líneas base que ignoran el orden "
    "de los segmentos: la votación suave por segmento obtuvo 85.20 % y la regresión logística sobre el embedding "
    "promedio 86.00 % (prueba exacta de McNemar, p = 0.344). Se concluye que el cambio de un extractor visual a "
    "uno entrenado con audio explica la mayor parte de la mejora y que, en fragmentos de 30 s de GTZAN, el género "
    "depende más del timbre que de la estructura temporal. La BiGRU aporta, en cambio, una menor variación entre "
    "entrenamientos. Se evaluaron además cuatro extensiones. Ajustar las dos últimas capas de YAMNet no mejoró de "
    "forma significativa al extractor congelado (86.67 % frente a 86.44 %; McNemar, p = 0.727). En FMA, con 8,000 "
    "pistas y una partición por artista, los modelos alcanzaron entre 62.8 % y 64.1 % en ocho géneros. La aplicación "
    "ahora analiza la canción completa en ventanas de 30 s, y una versión web exportada a ONNX corre en el "
    "navegador del celular: con los pesos cuantizados a INT8 ocupa 3.8 MB en lugar de 14.7 MB y obtuvo 86.00 % de "
    "exactitud en las mismas 150 canciones de prueba.")
R.p("**Palabras clave:** clasificación de género musical; YAMNet; redes neuronales recurrentes; aprendizaje por "
    "transferencia; GTZAN; FMA; ONNX; cuantización.", align="left")
R.page_break()

# =====================================================================
# ÍNDICE
# =====================================================================
R.p("**Índice**", align="center", size=14, space_after=8)
R.toc()
R.page_break()

# =====================================================================
# 1. INTRODUCCIÓN
# =====================================================================
R.h1("1. Introducción")
R.h2("1.1 Problemática y contexto")
R.p("La industria musical se ha desplazado casi por completo al consumo digital. En 2025, los ingresos globales "
    "por música grabada crecieron 6.4 % hasta 31,700 millones de dólares, el undécimo año consecutivo de "
    "crecimiento, impulsados por 837 millones de cuentas de suscripción de pago a servicios de streaming (IFPI, "
    "2026). Esa oferta crece todavía más rápido que su consumo: durante 2024 se subieron en promedio unas 99,000 "
    "pistas nuevas por día a las plataformas de streaming, y al cierre de ese año había alrededor de 202 millones "
    "de pistas disponibles (Luminate, 2025).")
R.p("Para que ese catálogo sea útil, cada pista necesita metadatos que permitan buscarla, organizarla y "
    "recomendarla, y el género musical es uno de los más usados. Etiquetarlo a mano es lento, costoso y poco "
    "consistente: las fronteras entre géneros son difusas y distintas personas asignan etiquetas diferentes a una "
    "misma canción. Este problema afecta sobre todo a quienes manejan catálogos grandes con poco personal, como "
    "estaciones de radio, sellos independientes, archivos sonoros y plataformas que reciben música de artistas "
    "independientes sin una etiqueta confiable.")
R.p("La clasificación automática de género a partir del audio es una tarea clásica de la recuperación de "
    "información musical desde el trabajo de Tzanetakis y Cook (2002), que además publicaron GTZAN, el conjunto "
    "de referencia más usado en el área. Los enfoques actuales aprenden representaciones a partir de "
    "espectrogramas con redes convolucionales y, en muchos casos, modelan su evolución temporal con redes "
    "recurrentes (Ashraf et al., 2023; Gan, 2021).")

R.h2("1.2 Pregunta y objetivos")
R.p("La pregunta que guía el trabajo es la siguiente: *¿modelar el orden de los segmentos de una canción con una "
    "red recurrente bidireccional, sobre representaciones de un extractor preentrenado en audio, mejora la "
    "clasificación de género respecto a agregar esos segmentos sin considerar su orden?*")
R.p("**Objetivo general.** Desarrollar y evaluar con rigor un sistema que clasifique automáticamente una pista de "
    "audio en uno de diez géneros musicales a nivel canción, y ponerlo a disposición de un usuario final mediante "
    "una aplicación con interfaz gráfica.")
R.p("**Objetivos específicos:**", keep_next=True)
R.numbered([
    "Construir una partición de entrenamiento, validación y prueba hecha por canción, libre de fuga de "
    "información entre segmentos de una misma pista.",
    "Comparar un extractor convolucional preentrenado en imágenes (ImageNet) con uno preentrenado en audio "
    "(YAMNet), con la misma estrategia de agregación por canción.",
    "Evaluar si una BiGRU sobre la secuencia de segmentos supera a líneas base que ignoran el orden temporal, "
    "con las mismas métricas, sobre el mismo conjunto de prueba y con una prueba estadística de significancia.",
    "Analizar los errores del sistema con ejemplos concretos para identificar sus límites.",
    "Desarrollar una aplicación de demostración que use el modelo entrenado.",
    "Evaluar cuatro extensiones del sistema: el ajuste fino de las últimas capas de YAMNet, un conjunto de datos "
    "más grande con partición por artista (FMA), el análisis de la canción completa y una versión cuantizada que "
    "corra en un dispositivo móvil.",
])

R.h2("1.3 Propuesta de solución")
R.p("El sistema propuesto convierte el audio a 16 kHz y lo procesa con YAMNet (Plakal & Ellis, 2020), una red "
    "MobileNet v1 preentrenada en AudioSet que se usa congelada. YAMNet produce un embedding de 1,024 dimensiones "
    "cada 0.48 s; esos embeddings se promedian en segmentos de 3 s, y cada ventana de diez segmentos (30 s) forma "
    "una secuencia de 10 × 1,024 que alimenta una BiGRU entrenada con GTZAN. El género de la canción completa es el "
    "promedio de las predicciones de sus ventanas. Una red densa por segmento complementa la salida con una curva "
    "que muestra cómo cambia la probabilidad de cada género a lo largo de la canción. El sistema se ofrece de dos "
    "formas: una aplicación web hecha con Gradio, que corre en una computadora, y una página que ejecuta los mismos "
    "modelos, exportados a ONNX, dentro del navegador de un celular.")

R.h2("1.4 Organización del documento")
R.p("La sección 2 revisa los trabajos relacionados y los compara con la propuesta. La sección 3 explica las "
    "técnicas utilizadas. La sección 4 describe el producto, su arquitectura, su interfaz y su versión móvil. La "
    "sección 5 detalla los datos, los modelos, el entrenamiento, el protocolo de evaluación y el de las "
    "extensiones. La sección 6 presenta los resultados, el análisis de errores y los resultados de las "
    "extensiones, y la sección 7 los discute frente a la literatura. La sección 8 expone las "
    "limitaciones, los riesgos y las consideraciones éticas, y la sección 9 cierra con las conclusiones y el "
    "trabajo futuro. El Anexo A contiene la infografía del proyecto.")

# =====================================================================
# 2. ESTADO DEL ARTE
# =====================================================================
R.h1("2. Estado del arte y trabajos relacionados")
R.p("Se revisaron cinco trabajos que atacan el mismo problema, la clasificación automática de género musical a "
    "partir del audio, y que usan GTZAN como conjunto de referencia. Se complementan con los artículos originales "
    "de las técnicas en que se basa la propuesta: AudioSet (Gemmeke et al., 2017), las arquitecturas "
    "convolucionales para clasificación de audio a gran escala (Hershey et al., 2017), MobileNet (Howard et al., "
    "2017), las unidades GRU (Cho et al., 2014) y las redes recurrentes bidireccionales (Schuster & Paliwal, 1997).")

R.h2("2.1 Trabajos sobre el mismo problema")
R.p("**Modelos híbridos convolucional-recurrentes.** Ashraf et al. (2023) dividen cada pista de GTZAN en "
    "segmentos de 3 s con 50 % de traslape, calculan espectrogramas de Mel y MFCC, y comparan cinco bloques "
    "convolucionales seguidos de tres capas recurrentes de distintos tipos (LSTM, Bi-LSTM, GRU y Bi-GRU). La "
    "combinación CNN + Bi-GRU sobre espectrogramas de Mel obtuvo la mejor exactitud, 89.3 %, con una división "
    "8:1:1. Gan (2021) combina capas convolucionales, una red recurrente bidireccional y un mecanismo de atención "
    "que pondera cada instante antes de clasificar; reporta 93.1 % en GTZAN y muestra que las variantes "
    "bidireccionales superan a las unidireccionales, aunque no detalla la partición de datos. Feng et al. (2017), "
    "en un preprint de arXiv, procesan el espectrograma con un bloque CNN y un bloque Bi-GRU en paralelo y "
    "fusionan sus salidas; alcanzan 90.2 % en GTZAN y observan que agregar el bloque recurrente mejoró todas las "
    "CNN probadas.")
R.p("**Redes convolucionales como extractor.** Elbir y Aydin (2020) entrenan MusicRecNet, una CNN de tres capas "
    "sobre espectrogramas de Mel de segmentos de 5 s, y usan su capa densa como vector de características para "
    "clasificadores clásicos. La red sola obtuvo 81.8 % y su combinación con una máquina de soporte vectorial "
    "97.6 %.")
R.p("**Enfoque clásico.** Chaudhury et al. (2022) extraen 60 características estadísticas por fragmento de 3 s "
    "(MFCC, croma, centroide espectral, tasa de cruces por cero, tempo, entre otras) y las clasifican con un "
    "Random Forest en Apache Spark, con 90.0 % de exactitud sobre una división aleatoria 80/20 de los fragmentos.")

R.h2("2.2 Técnicas en que se basa la propuesta")
R.p("Gemmeke et al. (2017) publicaron AudioSet, una ontología de 632 clases de eventos sonoros y más de dos "
    "millones de clips de 10 s de YouTube etiquetados por personas, entre ellos varios géneros musicales. Hershey "
    "et al. (2017) mostraron que arquitecturas convolucionales diseñadas para imágenes, entrenadas sobre "
    "espectrogramas log-Mel de millones de videos, producen representaciones de audio útiles para otras tareas. "
    "YAMNet aplica esa idea con la arquitectura MobileNet v1 (Howard et al., 2017) entrenada en AudioSet (Plakal & "
    "Ellis, 2020). Las unidades GRU (Cho et al., 2014) simplifican a la LSTM con dos compuertas, y las redes "
    "bidireccionales (Schuster & Paliwal, 1997) procesan la secuencia en ambos sentidos.")

R.h2("2.3 Tabla comparativa")
R.p("La Tabla 1 resume los cinco trabajos con el formato solicitado y la última fila describe la propuesta de "
    "este trabajo.")
R.table(
    "Trabajos relacionados y comparación con la propuesta",
    ["Trabajo", "Problema y datos", "Método", "Resultados reportados", "En qué se parece o difiere de "
     "nuestro trabajo"],
    [
        ["Ashraf et al. (2023)", "Género musical; GTZAN, segmentos de 3 s con 50 % de traslape",
         "Espectrograma de Mel o MFCC; 5 bloques CNN + 3 capas recurrentes (LSTM, Bi-LSTM, GRU, Bi-GRU)",
         "Exactitud 89.3 % (CNN + Bi-GRU, Mel); 76.4 % con MFCC",
         "Muy cercano: también usa Bi-GRU. Difiere en que entrena la CNN con GTZAN, recorre cuadros de 3 s y "
         "divide por segmento sin aclarar si una canción queda en un solo conjunto"],
        ["Chaudhury et al. (2022)", "Género musical; GTZAN de Kaggle, 10,990 fragmentos de 3 s",
         "60 características estadísticas; Random Forest en Apache Spark",
         "Exactitud 90.0 % (F1 0.91)",
         "Enfoque clásico sin aprendizaje profundo. División aleatoria de fragmentos, no de canciones"],
        ["Elbir y Aydin (2020)", "Género y recomendación; GTZAN, segmentos de 5 s",
         "MusicRecNet (CNN de 3 capas) como extractor + SVM",
         "Exactitud 81.8 % (CNN sola); 97.6 % (CNN + SVM)",
         "Usa una CNN como extractor, como nosotros, pero la entrena con GTZAN; nosotros usamos YAMNet "
         "congelado"],
        ["Gan (2021)", "Género y etiquetado; GTZAN y MagnaTagATune",
         "CNN + RNN bidireccional (BGRU o BLSTM) + atención",
         "Exactitud 93.1 % (GTZAN); AUC 92.3 % (MagnaTagATune)",
         "Comparte la RNN bidireccional. Sin atención en nuestro caso; no detalla la partición"],
        ["Feng et al. (2017), preprint", "Género; GTZAN y Extended Ballroom",
         "CNN y Bi-GRU en paralelo sobre el espectrograma STFT",
         "Exactitud 90.2 % (GTZAN)",
         "Híbrido CNN + Bi-GRU como el nuestro; ahí la recurrencia mejoró a la CNN y aquí no fue significativa"],
        ["**Este trabajo**", "Género; GTZAN, 999 pistas, partición 70/15/15 por canción",
         "YAMNet congelado + BiGRU sobre 10 segmentos de 3 s",
         "Exactitud 85.47 % ± 0.65; F1-macro 85.64 % ± 0.67 (150 canciones)",
         "Extractor preentrenado en audio, decisión por canción, partición sin fuga y prueba de McNemar"],
    ],
    widths_cm=[2.6, 3.0, 3.5, 2.9, 4.5], font_pt=8.5,
    note="Elaboración propia a partir de los artículos citados. Las exactitudes de la literatura no son "
         "directamente comparables con las de este trabajo porque sus particiones y protocolos difieren.",
)

R.h2("2.4 Síntesis")
R.p("Los cinco trabajos reportan exactitudes entre 81.8 % y 97.6 % en GTZAN. Cuatro aprenden características a "
    "partir de representaciones tiempo-frecuencia con redes convolucionales, y tres combinan convoluciones con "
    "capas recurrentes para modelar la secuencia temporal (Ashraf et al., 2023; Feng et al., 2017; Gan, 2021). La "
    "propuesta sigue esa misma idea y es especialmente cercana a la variante CNN + Bi-GRU de Ashraf et al. (2023).")
R.p("Se diferencia en tres aspectos. Primero, el extractor no se entrena con GTZAN: se usa YAMNet congelado, "
    "preentrenado con audio general. Segundo, la red recurrente no recorre los cuadros de un espectrograma de "
    "pocos segundos, sino la secuencia de diez segmentos que representa la canción, y la decisión se toma por "
    "canción. Tercero, la partición se hace por canción antes de segmentar. En cambio, cuatro de los cinco "
    "trabajos dividen las pistas en segmentos sin aclarar si los segmentos de una misma canción quedan en un solo "
    "conjunto. Como GTZAN además contiene repeticiones y errores de etiquetado documentados (Sturm, 2013), sus "
    "cifras pueden estar sobreestimadas y no son directamente comparables con las de este trabajo. Por último, "
    "mientras esos trabajos reportan que la parte recurrente mejora los resultados, aquí la BiGRU no superó de "
    "forma significativa a las líneas base sin orden, como se discute en la sección 7.")

# =====================================================================
# 3. MARCO TEÓRICO
# =====================================================================
R.h1("3. Marco teórico")
R.h2("3.1 Representación del audio: espectrograma log-Mel")
R.p("Una señal de audio digital es una secuencia de muestras de amplitud. Para analizar su contenido frecuencial "
    "se aplica la transformada de Fourier de tiempo corto (STFT): la señal se divide en ventanas breves y "
    "traslapadas, y en cada una se calcula la energía por frecuencia. El resultado es un espectrograma, una matriz "
    "de tiempo por frecuencia. Como el oído humano distingue mejor las diferencias en frecuencias bajas que en "
    "altas, las frecuencias se agrupan en bandas equiespaciadas en la escala de Mel:")
R.equation("*m* = 2595 · log~{10}(1 + *f* / 700)")
R.p("donde *f* es la frecuencia en hercios y *m* su valor en mels. Finalmente se aplica un logaritmo a la energía, "
    "lo que comprime su rango dinámico de forma similar a la percepción de la intensidad sonora. El espectrograma "
    "log-Mel resultante se puede tratar como una imagen de un canal, lo que permite usar redes convolucionales.")

R.h2("3.2 Redes convolucionales y aprendizaje por transferencia")
R.p("Una red neuronal convolucional (CNN) aplica filtros pequeños que se desplazan sobre la entrada y detectan "
    "patrones locales; las capas sucesivas combinan esos patrones en otros más abstractos, y las capas de "
    "*pooling* reducen la resolución. En un espectrograma, los primeros filtros detectan ataques, armónicos y "
    "texturas, y las capas profundas responden a combinaciones como la instrumentación o el ritmo. MobileNet "
    "(Howard et al., 2017) reemplaza cada convolución estándar por una convolución separable en profundidad "
    "(*depthwise separable*): primero un filtro por canal y luego una convolución de 1 × 1 que mezcla canales. Con "
    "filtros de 3 × 3, esto reduce el costo de cómputo entre ocho y nueve veces con una pérdida pequeña de "
    "exactitud.")
R.p("El aprendizaje por transferencia reutiliza una red entrenada en un problema grande para otro con pocos "
    "datos. En la modalidad de extracción de características, la red preentrenada se congela y solo se entrena un "
    "clasificador sobre sus salidas; en el ajuste fino (*fine-tuning*), además se reentrenan algunas de sus capas "
    "con una tasa de aprendizaje pequeña.")

R.h2("3.3 YAMNet y AudioSet")
R.p("YAMNet es una MobileNet v1 entrenada para reconocer las 521 clases de eventos sonoros de AudioSet (Gemmeke et "
    "al., 2017; Plakal & Ellis, 2020). Recibe audio mono a 16 kHz, calcula internamente un espectrograma log-Mel de "
    "64 bandas y lo recorre en cuadros de 0.96 s con un salto de 0.48 s. Por cada cuadro entrega dos salidas: las "
    "puntuaciones de las 521 clases y un embedding de 1,024 dimensiones, que es la representación de la penúltima "
    "capa. Como AudioSet incluye clases de género musical, YAMNet puede usarse directamente para clasificar "
    "género sin entrenamiento adicional (*zero-shot*), o como extractor de embeddings para entrenar un clasificador "
    "propio.")

R.h2("3.4 Redes recurrentes: GRU y BiGRU")
R.p("Una red recurrente procesa una secuencia *x*₁, …, *x*ₜ paso a paso y mantiene un estado oculto *h*ₜ que "
    "resume lo visto hasta ese momento. La unidad recurrente con compuertas (GRU) de Cho et al. (2014) controla "
    "cuánta información conservar con dos compuertas, la de actualización *z*ₜ y la de reinicio *r*ₜ:")
R.equation("*z*~{t} = σ(*W*~{z}*x*~{t} + *U*~{z}*h*~{t−1} + *b*~{z})")
R.equation("*r*~{t} = σ(*W*~{r}*x*~{t} + *U*~{r}*h*~{t−1} + *b*~{r})")
R.equation("*h̃*~{t} = tanh(*W*~{h}*x*~{t} + *U*~{h}(*r*~{t} ⊙ *h*~{t−1}) + *b*~{h})")
R.equation("*h*~{t} = (1 − *z*~{t}) ⊙ *h*~{t−1} + *z*~{t} ⊙ *h̃*~{t}")
R.p("donde σ es la función sigmoide, ⊙ el producto elemento a elemento y *W*, *U* y *b* los parámetros "
    "aprendidos. La compuerta de reinicio decide cuánto del estado anterior usar para proponer un estado candidato "
    "*h̃*ₜ, y la de actualización mezcla el estado anterior con el candidato. Con dos compuertas en lugar de las tres "
    "de la LSTM, la GRU tiene menos parámetros, lo que conviene cuando los datos son pocos.")
R.p("Una red bidireccional (Schuster & Paliwal, 1997) usa dos GRU: una recorre la secuencia de inicio a fin y "
    "otra de fin a inicio. La representación final concatena los últimos estados de ambas:")
R.equation("*h* = [ *h*^{→}~{T} ; *h*^{←}~{1} ]")
R.p("Esto es posible porque la canción completa está disponible al momento de clasificar, de modo que cada "
    "segmento puede interpretarse con lo que viene antes y después.")

R.h2("3.5 Agregación por canción y clasificación")
R.p("Cuando un modelo clasifica cada segmento por separado, la decisión por canción se obtiene por votación "
    "suave (*soft voting*): se promedian las probabilidades de los *S* segmentos y se elige la clase con mayor "
    "promedio.")
R.equation("*ĉ* = argmax~{c} (1/*S*) Σ~{s=1}^{S} *p*~{s}(*c*)")
R.p("Todos los modelos terminan en una capa *softmax* que convierte las salidas en probabilidades para las diez "
    "clases y se entrenan minimizando la entropía cruzada:")
R.equation("ℒ = − Σ~{c} *y*~{c} log *p*~{c}")
R.p("donde *y*~{c} vale 1 para la clase verdadera y 0 para las demás, y *p*~{c} es la probabilidad predicha. "
    "La regresión logística multinomial usada como línea base aplica esa misma función a una "
    "transformación lineal del embedding promedio de la canción, con regularización L2 controlada por el "
    "parámetro *C*.")

R.h2("3.6 Métricas y prueba de significancia")
R.p("La exactitud (*accuracy*) es la proporción de canciones clasificadas correctamente. Para cada género, la "
    "precisión es la fracción de predicciones de ese género que son correctas, y el *recall* la fracción de "
    "canciones de ese género que se reconocen. El F1 es su media armónica, y el F1-macro promedia el F1 de los "
    "*K* = 10 géneros con el mismo peso, por lo que penaliza que un género se clasifique mal aunque la exactitud "
    "global sea alta:")
R.equation("F1~{k} = 2 · *P*~{k} · *R*~{k} / (*P*~{k} + *R*~{k}),        F1-macro = (1/*K*) Σ~{k} F1~{k}")
R.p("Para comparar dos modelos evaluados sobre las mismas canciones se usa la prueba de McNemar (McNemar, 1947) "
    "en su versión exacta. Solo cuentan las canciones en que los modelos discrepan: *b*, las que solo acierta el "
    "primero, y *c*, las que solo acierta el segundo. Si ambos fueran igual de buenos, cada discrepancia sería "
    "como un volado, y el valor *p* bilateral es")
R.equation("*p* = 2 · Σ~{k = max(b,c)}^{b+c} C(*b*+*c*, *k*) · 0.5^{b+c}")
R.p("Un valor *p* menor que 0.05 indica que la diferencia entre los modelos difícilmente se debe al azar.")

# =====================================================================
# 4. LA SOLUCIÓN
# =====================================================================
R.h1("4. La solución")
R.h2("4.1 Descripción del producto")
R.p("El producto es un asistente de catalogación musical. Está dirigido a personas que administran catálogos "
    "de audio y necesitan asignar géneros a muchas pistas: personal de estaciones de radio, sellos independientes, "
    "archivos y bibliotecas sonoras, y plataformas que reciben música de artistas independientes. No busca "
    "reemplazar a la persona que cataloga, sino darle una sugerencia rápida y una medida de confianza para que "
    "dedique su tiempo a los casos dudosos.")
R.p("El flujo de uso es el siguiente:", keep_next=True)
R.numbered([
    "La persona abre la aplicación en el navegador, en una computadora o en el celular, y sube un archivo de "
    "audio (wav o mp3).",
    "El sistema analiza la canción completa en ventanas de 30 s y devuelve los tres géneros más probables de toda "
    "la pista, junto con el género y la confianza de cada ventana.",
    "Una franja de colores y una gráfica muestran cómo cambia el género a lo largo de la canción, lo que ayuda a "
    "reconocer pistas con secciones de estilos distintos.",
    "La persona acepta la sugerencia o la corrige. Si la probabilidad del primer género es baja o la gráfica "
    "muestra mucha variación, el caso se marca para revisión.",
])

R.h2("4.2 Arquitectura del sistema")
R.p("La Figura 1 muestra la arquitectura completa. La entrada es un archivo de audio de cualquier duración. El "
    "módulo de preprocesamiento lo convierte a mono a 16 kHz con librosa (hasta 15 min). YAMNet, congelado, "
    "produce un embedding de 1,024 dimensiones cada 0.48 s. El módulo de agregación temporal promedia los "
    "embeddings de cada segmento de 3 s y agrupa los segmentos en ventanas consecutivas de diez (30 s), la misma "
    "duración que vio el modelo durante el entrenamiento; si la última ventana tiene menos de tres segmentos, se "
    "descarta, salvo que sea la única. Cada ventana, de hasta 10 × 1,024, entra a la BiGRU, que produce una "
    "distribución de probabilidad sobre los diez géneros. La probabilidad de la canción es el promedio de las "
    "ventanas, ponderado por el número de segmentos de cada una. En paralelo, la red densa produce una distribución "
    "por cada segmento de 3 s. La interfaz muestra la primera como etiqueta y como tabla por ventana, y la segunda "
    "como curva temporal suavizada con un promedio móvil de 9 s. Con un clip de 30 s hay una sola ventana y el "
    "resultado es idéntico al del sistema evaluado en GTZAN.")
R.figure(os.path.join(FIG, "arquitectura.png"), "Arquitectura del sistema de clasificación de género musical",
         width_cm=16.0,
         note="Los bordes gruesos marcan los módulos principales. Solo la BiGRU y la red densa se entrenan con "
              "GTZAN; YAMNet se usa sin modificar sus pesos.")

R.h2("4.3 Interfaz y forma de uso")
R.p("La aplicación de demostración está hecha con Gradio y usa los modelos entrenados que se guardan en la "
    "carpeta `modelos/` del repositorio. Se ejecuta localmente con `python app.py`, que abre la interfaz en "
    "http://127.0.0.1:7860; con la opción `--share` se genera además una liga pública temporal. También puede "
    "correrse en Google Colab con el cuaderno `03_demo_gradio.ipynb`. La interfaz se organiza en cuatro tarjetas "
    "numeradas: (1) subir la canción y elegir si se analiza completa o solo sus 30 s centrales; (2) los tres "
    "géneros más probables de la canción; (3) una tabla con el género y la confianza de cada ventana de 30 s; y "
    "(4) una franja con el género de cada ventana sobre la curva de probabilidad por segmento.")
R.p("La Figura 2 muestra la interfaz con un audio de prueba de 3 min formado por seis fragmentos del conjunto de "
    "prueba de GTZAN, uno por género (classical, jazz, reggae, hiphop, rock y metal). Cada fragmento ocupa "
    "exactamente una ventana, y el sistema asigna a cada una su género correcto con una confianza de 91 % a 100 %. "
    "El ejemplo muestra lo que aporta analizar la canción completa: con solo los 30 s centrales se habría obtenido "
    "una sola etiqueta para una pista que cambia de estilo cinco veces. Como la pista mezcla seis géneros, el "
    "género global (metal, con apenas 17 %) no tiene sentido por sí solo; en una canción real, la tabla y la franja "
    "indican si la pista es homogénea o si conviene revisarla.")
R.figure(os.path.join(ROOT, "capturas", "demo.png"), "Interfaz de la aplicación de demostración en Gradio",
         width_cm=10.5,
         note="Audio de prueba de 3 min formado por seis fragmentos de 30 s del conjunto de prueba de GTZAN "
              "(classical.00094, jazz.00089, reggae.00008, hiphop.00072, rock.00087 y metal.00054). El repositorio "
              "no incluye el audio.")

R.h2("4.4 Versión móvil")
R.p("La versión móvil ejecuta el mismo sistema dentro del navegador del celular, sin enviar la canción a ningún "
    "servidor. Es una página estática publicada con GitHub Pages "
    "(https://diegomr18059.github.io/aa3-clasificacion-genero-musical/) que usa onnxruntime-web (ONNX Runtime "
    "developers, 2021) para correr YAMNet, "
    "la BiGRU y la red densa exportadas al formato ONNX. La página decodifica el audio con la Web Audio API, lo "
    "convierte a mono a 16 kHz, calcula en JavaScript el mismo espectrograma log-Mel que YAMNet y aplica el mismo "
    "análisis por ventanas que la aplicación de Gradio. Permite elegir entre la versión original en float32 "
    "(14.7 MB) y una con los pesos cuantizados a INT8 (3.8 MB), y mide cuánto tarda cada paso en el dispositivo. "
    "La Figura 12, en la sección 6.8, muestra la página con el mismo audio de prueba.")

# =====================================================================
# 5. METODOLOGÍA
# =====================================================================
R.h1("5. Metodología")
R.h2("5.1 Datos")
R.p("**Origen y etiquetado.** Se usó GTZAN (Tzanetakis & Cook, 2002), obtenido de la versión pública de Kaggle "
    "con la biblioteca `kagglehub`. Contiene 1,000 pistas de 30 s en formato WAV, mono, a 22,050 Hz, repartidas "
    "en diez géneros con 100 pistas cada uno: blues, classical, country, disco, hiphop, jazz, metal, pop, reggae y "
    "rock. Cada pista tiene una sola etiqueta, asignada por los autores del conjunto. La pista `jazz.00054` está "
    "corrupta y se descartó, por lo que se trabajó con 999 pistas.")
R.p("**División.** La partición se hizo **por canción, antes de segmentar**, con `train_test_split` de "
    "scikit-learn, estratificada por género y con `random_state = 42`: primero se separó 70 % para entrenamiento y "
    "después el 30 % restante se dividió a la mitad entre validación y prueba. El resultado fue 699 canciones de "
    "entrenamiento, 150 de validación y 150 de prueba, con 15 canciones de cada género en prueba. La lista de "
    "canciones de cada conjunto se guardó en un archivo JSON y el código verifica que ninguna canción aparezca en "
    "dos conjuntos. Así, ningún fragmento de una canción de prueba se usó para entrenar ni para elegir "
    "hiperparámetros, y todos los modelos se compararon sobre las mismas 150 canciones.")
R.p("**Preparación para los modelos con espectrogramas (primera etapa).** Cada pista se cargó a 22,050 Hz y se "
    "dividió en diez parches de 3 s sin traslape. Para cada parche se calculó un espectrograma de Mel de 128 bandas "
    "(ventana de 2,048 muestras y salto de 512), se pasó a decibeles, se ajustó a 130 cuadros de tiempo y se "
    "normalizó al rango [0, 1]. Se obtuvieron 6,985 parches de entrenamiento, 1,497 de validación y 1,499 de prueba, "
    "con forma 128 × 130 × 1. La Figura 3 muestra tres ejemplos del conjunto de prueba.")
R.figure(os.path.join(FIG, "a1_ejemplos_espectrogramas.png"),
         "Espectrogramas log-Mel de parches de 3 s del conjunto de prueba", width_cm=16.0,
         note="El título de cada panel indica el género real y la predicción de la CNN propia con su probabilidad; "
              "en rojo, errores y en verde, aciertos.")
R.p("**Preparación para el sistema final.** Cada pista se cargó a 16 kHz y se procesó completa con YAMNet, lo que "
    "produjo entre 62 y 63 embeddings de 1,024 dimensiones por canción. El embedding del cuadro *i* se asignó al "
    "segmento ⌊*i* · 0.48 / 3⌋ (acotado a 9) y se promediaron los embeddings de cada segmento. Cada canción quedó "
    "representada como una secuencia de 10 × 1,024; si una pista tuviera menos de diez segmentos, los faltantes se "
    "rellenan con ceros y se enmascaran, aunque en GTZAN todas las canciones produjeron los diez. Los embeddings "
    "se guardaron en caché para no recalcularlos en cada sesión.")
R.p("Como control de calidad, la Figura 4 proyecta con análisis de componentes principales (PCA) el embedding "
    "promedio de cada canción de entrenamiento. Aunque YAMNet nunca vio GTZAN, géneros como classical, jazz y "
    "metal forman grupos visibles, mientras que rock, country y disco se traslapan con otros. Esto anticipa tanto "
    "la utilidad del extractor como los géneros que serán más difíciles.")
R.figure(os.path.join(FIG, "pca_embeddings_yamnet.png"),
         "Proyección PCA del embedding promedio de YAMNet por canción (entrenamiento)", width_cm=12.5,
         note="Las dos primeras componentes explican 23 % y 12 % de la varianza.")

R.h2("5.2 Modelos")
R.p("Se entrenaron dos familias de modelos. La primera, desarrollada en la etapa inicial del proyecto, clasifica "
    "parches de espectrograma con redes convolucionales. La segunda, que constituye el sistema final, trabaja "
    "sobre los embeddings de YAMNet. La Tabla 2 resume la arquitectura y los hiperparámetros de cada modelo.")
R.table(
    "Arquitectura e hiperparámetros de los modelos evaluados",
    ["Modelo", "Entrada", "Arquitectura", "Entrenamiento", "Parámetros"],
    [
        ["CNN propia", "Parche log-Mel 128 × 130 × 1",
         "3 bloques Conv 3 × 3 (32, 64, 128 filtros) + BatchNorm + ReLU + MaxPool 2 × 2; GAP; Dropout 0.4; "
         "softmax 10", "Adam 1e-3; lote 32; máx. 25 épocas; EarlyStopping (paciencia 7); ReduceLROnPlateau "
         "(0.5, paciencia 3)", "94,858"],
        ["MobileNetV2, ResNet50V2, EfficientNetB0, VGG16", "Parche replicado a 3 canales",
         "Backbone de ImageNet sin capa superior; GAP; Dropout 0.4; softmax 10",
         "Fase 1: backbone congelado, Adam 1e-3. Fase 2: se descongela el último 20 % de capas (30 en "
         "MobileNetV2), Adam 1e-5; EarlyStopping (paciencia 4)", "2.3 M a 23.6 M"],
        ["YAMNet zero-shot", "Puntuaciones de AudioSet",
         "Promedio de las puntuaciones de las 10 clases de género de AudioSet; se elige la mayor",
         "Sin entrenamiento", "0"],
        ["Densa por segmento + soft voting", "Embedding de un segmento (1,024)",
         "Dropout 0.3; Dense 256 ReLU; Dropout 0.3; softmax 10; promedio de los 10 segmentos",
         "Adam 1e-3; lote 32; máx. 100 épocas; EarlyStopping (paciencia 10); ReduceLROnPlateau (0.5, paciencia 4)",
         "264,970"],
        ["Promedio + regresión logística", "Embedding promedio de la canción (1,024)",
         "StandardScaler + regresión logística multinomial (L2)",
         "*C* elegido en validación entre 0.001 y 10: *C* = 0.001", "10,250"],
        ["**BiGRU (propuesta)**", "Secuencia 10 × 1,024",
         "Masking; Dropout 0.3; Dense 128 ReLU por paso; GRU bidireccional 64 + 64; Dropout 0.3; softmax 10",
         "Igual que la densa por segmento", "206,986"],
        ["BiGRU sobre cuadros (variante)", "Secuencia 63 × 1,024",
         "Misma arquitectura que la BiGRU", "Igual que la densa por segmento", "206,986"],
    ],
    widths_cm=[2.9, 2.4, 4.8, 4.3, 2.2], font_pt=8.5, bold_rows=(5,),
    note="GAP: *global average pooling*. Los parámetros de los modelos de transferencia incluyen los del "
         "backbone. Todos los modelos de Keras usan entropía cruzada como función de pérdida.",
)
R.p("**Decisiones de diseño de la BiGRU.** Como solo hay 699 canciones de entrenamiento, se buscó una red "
    "pequeña. La proyección densa a 128 dimensiones antes de la GRU reduce los parámetros recurrentes: una GRU "
    "bidireccional conectada directamente a 1,024 entradas tendría unos 0.4 millones de parámetros solo en la "
    "parte recurrente, frente a 74,496 con la proyección. Se eligió GRU en lugar de LSTM por tener menos "
    "parámetros, y una red bidireccional porque la canción completa está disponible al clasificar. La capa de "
    "enmascaramiento permite procesar pistas con menos de diez segmentos.")
R.p("**Selección de hiperparámetros.** No se hizo una búsqueda exhaustiva. Las arquitecturas se definieron con los "
    "criterios anteriores y valores habituales (Adam con tasa de 0.001, dropout de 0.3 a 0.4), y el número de "
    "épocas se controló con parada temprana sobre la pérdida de validación. El único hiperparámetro elegido por "
    "búsqueda fue la regularización *C* de la regresión logística, con una rejilla de cinco valores evaluada en el "
    "conjunto de validación. En ningún caso se usó el conjunto de prueba para tomar decisiones.")

R.h2("5.3 Entrenamiento")
R.p("Los modelos se entrenaron en Google Colab con una GPU NVIDIA T4, TensorFlow 2.21 y Keras 3.13. La CNN propia "
    "se entrenó hasta 25 épocas y su mejor época en validación fue la 22. Los modelos de transferencia se "
    "entrenaron en dos fases: primero solo la cabeza de clasificación con el backbone congelado y después un "
    "ajuste fino de las últimas capas con una tasa de aprendizaje 100 veces menor, dejando congeladas las capas de "
    "normalización por lotes.")
R.p("Los modelos sobre embeddings de YAMNet se entrenaron con el optimizador Adam (tasa inicial de 0.001), lotes "
    "de 32 y hasta 100 épocas, con parada temprana sobre la pérdida de validación (paciencia de 10 épocas, "
    "restaurando los mejores pesos) y reducción de la tasa de aprendizaje a la mitad tras cuatro épocas sin mejora. "
    "Con solo 150 canciones de prueba, cada canción equivale a 0.67 puntos porcentuales de exactitud, por lo que "
    "una sola corrida puede ganar o perder por azar. Por eso la red densa, la BiGRU y su variante se entrenaron con "
    "cinco semillas (42, 7, 123, 2024 y 31415) y se reporta la media y la desviación estándar. La parada temprana "
    "detuvo la densa por segmento entre las épocas 11 y 13, y la BiGRU entre las 17 y 26.")
R.p("La Figura 5 muestra las curvas de aprendizaje de la semilla 42. En la red densa, la pérdida de validación "
    "alcanza su mínimo en las primeras épocas y luego sube mientras la de entrenamiento sigue bajando, lo que "
    "indica sobreajuste temprano; la parada temprana restaura los pesos de la mejor época. La BiGRU mejora en "
    "validación durante más épocas, con su mínimo alrededor de la época 6, y su exactitud de validación se "
    "estabiliza cerca de 85 %.")
R.figure(os.path.join(FIG, "curvas_densa_bigru.png"),
         "Curvas de aprendizaje de la red densa por segmento y de la BiGRU (semilla 42)", width_cm=16.0,
         note="La exactitud y la pérdida de la red densa se miden por segmento; las de la BiGRU, por canción.")

R.h2("5.4 Protocolo de evaluación")
R.p("Todos los modelos se evaluaron **a nivel canción** sobre las mismas 150 canciones de prueba, con dos "
    "métricas: exactitud y F1-macro. Los modelos que clasifican parches o segmentos se llevaron a nivel canción "
    "por votación suave. Se definieron cuatro líneas base, cada una de las cuales cambia un solo factor respecto a "
    "la propuesta:")
R.bullets([
    "**YAMNet zero-shot:** mide lo que YAMNet ya sabe de géneros sin ver GTZAN.",
    "**CNN propia y VGG16 de la primera etapa:** punto de partida con espectrogramas y backbones de ImageNet. Se "
    "volvieron a evaluar sobre el mismo conjunto de prueba con su preprocesamiento original.",
    "**Densa por segmento + soft voting (línea base principal):** usa los mismos embeddings que la BiGRU, pero "
    "clasifica cada segmento por separado e ignora el orden.",
    "**Promedio de embeddings + regresión logística:** resume la canción en un solo vector, sin orden.",
])
R.p("El conjunto de prueba se usó una sola vez por modelo, después de terminar su entrenamiento y la selección de "
    "hiperparámetros con validación. La comparación entre la BiGRU y la línea base principal se complementó con la "
    "prueba exacta de McNemar sobre las predicciones de la semilla 42. Además se calcularon el reporte por género "
    "y las matrices de confusión, y se analizaron los errores individuales.")

R.h2("5.5 Protocolo de las extensiones")
R.p("Después de evaluar el sistema principal se probaron cuatro extensiones, cada una en su propio cuaderno o "
    "script del repositorio. Las dos primeras buscan mejorar o validar el modelo; las dos últimas, el producto.")
R.p("**Ajuste fino de las últimas capas de YAMNet** (`04_ajuste_fino_yamnet.ipynb`). El YAMNet de TensorFlow Hub "
    "no permite descongelar capas, así que se reconstruyó su arquitectura en Keras 3 con los pesos oficiales y se "
    "verificó que produjera los mismos embeddings (diferencia máxima de 3 × 10⁻⁵). Se entrenó una cabeza densa sobre "
    "cada parche log-Mel de 0.96 s (la misma de la red densa por segmento), con la predicción de la canción como "
    "promedio de sus parches. El entrenamiento fue en dos etapas: primero la cabeza con YAMNet congelado (Adam "
    "1e-3), que sirve como línea base, y después las convoluciones de las últimas *K* capas con una tasa diez veces "
    "menor (1e-4); las capas de normalización por lotes se mantuvieron congeladas. *K* se eligió entre 2 y 4 con la "
    "exactitud de validación de la semilla 42, y la comparación final usó tres semillas y el mismo split de GTZAN. "
    "Con los embeddings del YAMNet ajustado se volvió a entrenar la BiGRU con cinco semillas.")
R.p("**FMA con partición por artista** (`05_fma_particion_artista.ipynb`). GTZAN no identifica al artista de cada "
    "pista, de modo que la partición por canción no impide que un mismo artista aparezca en entrenamiento y en "
    "prueba. Se usó el subconjunto *small* de FMA (Defferrard et al., 2017): 8,000 clips de 30 s de 2,309 artistas "
    "en ocho géneros balanceados (Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, Pop y "
    "Rock). La partición se hizo con `StratifiedGroupKFold`, con el artista como grupo, y se comprobó que ningún "
    "artista quedara en dos conjuntos. Para medir el efecto del artista se construyó además una partición aleatoria "
    "por pista con los mismos tamaños, en la que 82.9 % de las pistas de prueba tienen un artista presente en "
    "entrenamiento. Con YAMNet congelado se entrenaron los mismos tres modelos del sistema principal (densa por "
    "segmento, promedio con regresión logística y BiGRU) en ambas particiones. Se descartaron seis mp3 dañados.")
R.p("**Canción completa.** Se modificó la aplicación para procesar toda la pista en ventanas de 30 s, como se "
    "describe en la sección 4.2. Se verificó que, con un clip de 30 s, el resultado fuera idéntico al del modelo "
    "evaluado, y se probó con audios de 5 s a 3 min 20 s. Como GTZAN solo contiene clips de 30 s, esta extensión no "
    "puede evaluarse con exactitud sobre el conjunto de prueba; se ilustra con el ejemplo de la Figura 2.")
R.p("**Versión móvil cuantizada** (`movil/`). Los tres modelos se exportaron al formato ONNX escribiendo sus grafos "
    "con los pesos reales: en YAMNet, la normalización por lotes se integró en las convoluciones, y la BiGRU se "
    "tradujo al operador GRU bidireccional de ONNX con el mismo orden de compuertas. Cada modelo exportado se comparó "
    "con el original en Keras (diferencia máxima de 7 × 10⁻⁶). Se evaluaron dos formas de cuantización a INT8: solo "
    "los pesos, con una escala por canal de salida, y la cuantización estática completa de pesos y activaciones "
    "(QDQ), calibrada con 60 canciones de entrenamiento. Las tres versiones se evaluaron sobre las mismas 150 "
    "canciones de prueba, con el mismo cálculo del espectrograma que hace la página.")

# =====================================================================
# 6. RESULTADOS
# =====================================================================
R.h1("6. Resultados")
R.h2("6.1 Primera etapa: espectrogramas y redes de ImageNet")
R.p("La Tabla 3 presenta los resultados de los modelos basados en espectrogramas. A nivel de parche de 3 s, la "
    "CNN propia obtuvo la mejor exactitud (71.45 %), por encima de los cuatro modelos de transferencia. Al agregar "
    "los diez parches de cada canción con votación suave, todos los modelos mejoraron, entre 2.5 y 11.7 puntos, y VGG16 "
    "alcanzó la mejor exactitud por canción (77.33 %). La agregación por canción compensa parte de los errores de "
    "los parches individuales.")
R.table(
    "Exactitud de los modelos basados en espectrogramas sobre el conjunto de prueba",
    ["Modelo", "Parámetros", "Exactitud por parche de 3 s (%)", "Exactitud por canción (%)"],
    [
        ["CNN propia", "94,858", "71.45", "74.00"],
        ["MobileNetV2 (ajuste fino)", "2,270,794", "67.71", "76.67"],
        ["ResNet50V2 (ajuste fino)", "23,585,290", "63.64", "75.33"],
        ["EfficientNetB0 (ajuste fino)", "4,062,381", "68.51", "76.67"],
        ["VGG16 (ajuste fino)", "14,719,818", "70.38", "77.33"],
    ],
    widths_cm=[5.0, 3.0, 4.2, 4.2], font_pt=9.5, align="lcrr",
    note="1,499 parches y 150 canciones de prueba. La exactitud por canción se obtiene por votación suave de los "
         "diez parches.",
)
R.p("A nivel de parche, la CNN propia tuvo su peor desempeño en rock (F1 de 0.35, con un *recall* de apenas 27 %), "
    "y el mejor en classical (0.85) y metal (0.82). La matriz de confusión correspondiente y un mapa de activación "
    "Grad-CAM se incluyen en el Anexo B.")

R.h2("6.2 Sistema final: comparación con las líneas base")
R.p("La Tabla 4 reúne todos los modelos evaluados por canción y la Figura 6 los compara gráficamente. Sustituir el "
    "extractor de ImageNet por YAMNet fue el cambio de mayor impacto: con la misma estrategia de votación suave, la "
    "exactitud pasó de 77.33 % (VGG16) a 85.20 % ± 1.81. YAMNet sin entrenar alcanzó 72.00 %, lo que confirma que "
    "trae conocimiento previo de géneros musicales.")
R.table(
    "Resultados por canción sobre las 150 canciones de prueba",
    ["Modelo", "¿Usa el orden?", "Exactitud (%)", "F1-macro (%)", "Corridas", "Parámetros entrenables"],
    [
        ["YAMNet zero-shot", "No", "72.00", "70.64", "1", "0"],
        ["CNN propia (espectrogramas)", "No", "74.00", "73.43", "1", "94,858"],
        ["VGG16 ajuste fino (espectrogramas)", "No", "77.33", "77.46", "1", "14,719,818*"],
        ["YAMNet + densa por segmento + soft voting", "No", "85.20 ± 1.81", "85.22 ± 1.78", "5", "264,970"],
        ["YAMNet + promedio + regresión logística", "No", "86.00", "86.11", "1", "10,250"],
        ["**YAMNet + BiGRU sobre 10 segmentos (propuesta)**", "Sí", "85.47 ± 0.65", "85.64 ± 0.67", "5",
         "206,986"],
        ["YAMNet + BiGRU sobre 63 cuadros (variante)", "Sí", "82.53 ± 1.65", "82.49 ± 1.70", "5", "206,986"],
    ],
    widths_cm=[5.6, 1.8, 2.3, 2.3, 1.5, 2.6], font_pt=9, bold_rows=(5,), align="lcccc" + "r",
    note="Media ± desviación estándar entre cinco semillas cuando aplica. La regresión logística es determinista. "
         "*Parámetros totales del modelo, incluido el backbone. YAMNet se usa congelado y sus parámetros no se "
         "cuentan como entrenables.",
)
R.figure(os.path.join(FIG, "comparativa_modelos.png"),
         "Exactitud y F1-macro por canción de todos los modelos evaluados", width_cm=14.5,
         note="Las barras de error indican la desviación estándar entre cinco semillas.")
R.p("Entre los modelos sobre YAMNet, las diferencias son pequeñas. La BiGRU obtuvo 85.47 % ± 0.65 de exactitud y "
    "85.64 % ± 0.67 de F1-macro, prácticamente lo mismo que la votación suave (85.20 %) y la regresión logística "
    "(86.00 %). Su ventaja está en la estabilidad: su desviación estándar entre semillas es casi tres veces menor "
    "que la de la red densa (0.65 frente a 1.81 puntos). Aumentar la resolución temporal a 63 cuadros de 0.48 s "
    "empeoró el resultado a 82.53 %.")

R.h2("6.3 Resultados por género")
R.p("La Tabla 5 detalla el desempeño de la BiGRU por género y la Figura 7 compara las matrices de confusión de la "
    "votación suave y la BiGRU para la semilla 42. Classical y metal fueron los géneros mejor reconocidos (F1 de "
    "0.93), mientras que rock siguió siendo el más difícil (F1 de 0.69): sus errores se reparten entre country, "
    "disco, metal y blues, géneros con los que comparte instrumentación.")
R.table(
    "Precisión, recall y F1 por género de la BiGRU (semilla 42)",
    ["Género", "Precisión", "Recall", "F1", "Canciones"],
    [
        ["blues", "0.824", "0.933", "0.875", "15"],
        ["classical", "0.933", "0.933", "0.933", "15"],
        ["country", "0.800", "0.800", "0.800", "15"],
        ["disco", "0.867", "0.867", "0.867", "15"],
        ["hiphop", "0.765", "0.867", "0.812", "15"],
        ["jazz", "0.929", "0.867", "0.897", "15"],
        ["metal", "0.933", "0.933", "0.933", "15"],
        ["pop", "0.867", "0.867", "0.867", "15"],
        ["reggae", "0.923", "0.800", "0.857", "15"],
        ["rock", "0.714", "0.667", "0.690", "15"],
        ["**Promedio macro**", "**0.855**", "**0.853**", "**0.853**", "**150**"],
    ],
    widths_cm=[3.6, 2.6, 2.6, 2.6, 2.6], font_pt=9.5, align="lcccc",
    note="La exactitud de esta corrida es 85.33 % (128 de 150 canciones).",
)
R.figure(os.path.join(FIG, "confusion_softvoting_bigru.png"),
         "Matrices de confusión normalizadas de la votación suave y de la BiGRU (semilla 42)", width_cm=16.0,
         note="Cada fila suma 1 y muestra la proporción de canciones de un género real asignadas a cada género "
              "predicho.")

R.h2("6.4 Análisis de errores")
R.p("**¿En qué canciones falla la BiGRU?** En la semilla 42 falló 22 de las 150 canciones de prueba. La Tabla 6 "
    "muestra los diez errores cometidos con mayor confianza. Los dos más seguros, `hiphop.00031` clasificada como "
    "pop y `jazz.00000` como classical, ambos con probabilidad superior a 98 %, son consistentes con los defectos "
    "documentados de GTZAN, que incluyen etiquetas dudosas y pistas cuyo estilo no corresponde con su género "
    "asignado (Sturm, 2013). La mayoría de los errores ocurren entre géneros afines: rock con metal, disco y "
    "country; reggae y pop con hiphop; jazz con blues.")
R.table(
    "Los diez errores de la BiGRU con mayor confianza (semilla 42)",
    ["Archivo", "Género real", "Predicción BiGRU", "Confianza", "Predicción soft voting"],
    [
        ["hiphop.00031", "hiphop", "pop", "0.994", "pop"],
        ["jazz.00000", "jazz", "classical", "0.987", "classical"],
        ["rock.00071", "rock", "disco", "0.922", "disco"],
        ["jazz.00050", "jazz", "blues", "0.814", "blues"],
        ["classical.00093", "classical", "jazz", "0.781", "jazz"],
        ["pop.00069", "pop", "hiphop", "0.708", "hiphop"],
        ["reggae.00079", "reggae", "hiphop", "0.675", "hiphop"],
        ["country.00039", "country", "blues", "0.673", "blues"],
        ["rock.00025", "rock", "metal", "0.657", "metal"],
        ["blues.00048", "blues", "rock", "0.636", "rock"],
    ],
    widths_cm=[3.6, 2.8, 3.2, 2.4, 3.6], font_pt=9.5, align="lcccc",
    note="Los diez casos también los falla la votación suave con la misma predicción.",
)
R.p("**¿Qué aporta el orden?** La Tabla 7 cruza los aciertos de ambos modelos. Los dos aciertan 121 canciones y "
    "fallan las mismas 19; es decir, 19 de los 22 errores de la BiGRU también los comete la votación suave, lo que "
    "indica que la dificultad está en las canciones y no en el modelo. Solo discrepan en 10 canciones: la BiGRU "
    "corrige 7 (`reggae.00080`, `pop.00079`, `blues.00065`, `country.00066`, `pop.00098`, `pop.00093` y "
    "`pop.00081`) y empeora 3 (`rock.00060`, `rock.00010` y `hiphop.00043`). La prueba exacta de McNemar da "
    "*p* = 0.344, por lo que con este conjunto de prueba no puede afirmarse que un modelo sea mejor que el otro.")
R.table(
    "Tabla de contingencia de aciertos entre la votación suave y la BiGRU (semilla 42)",
    ["", "BiGRU acierta", "BiGRU falla", "Total"],
    [
        ["Soft voting acierta", "121", "3", "124"],
        ["Soft voting falla", "7", "19", "26"],
        ["Total", "128", "22", "150"],
    ],
    widths_cm=[4.5, 3.2, 3.2, 2.4], font_pt=9.5, align="lccc",
    note="Las celdas fuera de la diagonal (3 y 7) son las discrepancias que usa la prueba de McNemar.",
)
R.p("**¿Cómo se ven los casos en que discrepan?** La Figura 8 muestra la probabilidad que la red densa asigna a "
    "cada segmento en cuatro de esas canciones. En `reggae.00080`, la mayoría de los segmentos se parecen a hiphop "
    "y la votación suave se equivoca, pero el primer segmento y el penúltimo son claramente reggae; la BiGRU, que ve "
    "la secuencia completa, acierta. En `rock.00060` ocurre lo contrario: los primeros segmentos son rock con "
    "claridad, la segunda mitad alterna con country, y la BiGRU termina eligiendo country. El orden ayuda en pistas "
    "heterogéneas, pero también puede dar demasiado peso a una sección.")
R.figure(os.path.join(FIG, "probabilidad_por_segmento.png"),
         "Probabilidad por segmento de 3 s en canciones donde la votación suave y la BiGRU discrepan",
         width_cm=13.0,
         note="Probabilidades de la red densa por segmento para el género real y los géneros predichos.")

R.h2("6.5 Extensión 1: ajuste fino de las últimas capas de YAMNet")
R.p("En validación, ajustar las dos últimas capas (*K* = 2) empató con YAMNet congelado (87.33 % por canción en "
    "ambos casos) y ajustar cuatro (*K* = 4) bajó a 84.67 %, por lo que se eligió *K* = 2, que entrena "
    "1,586,688 pesos convolucionales. La Tabla 8 resume los resultados en prueba. La mejora del ajuste fino es "
    "menor que la variación entre semillas: con votación suave, la exactitud pasó de 86.44 % ± 0.63 a "
    "86.67 % ± 0.94; el ajuste ganó con una semilla, empató con otra y perdió con la tercera. Con la semilla 42 "
    "corrigió 5 canciones y empeoró 3 (McNemar, *p* = 0.727). La BiGRU sobre los embeddings ajustados subió de "
    "85.47 % a 86.13 %, pero con el doble de variación entre semillas (McNemar, *p* = 0.289). La BiGRU sobre los "
    "embeddings congelados reprodujo exactamente el resultado de la Tabla 4.")
R.table(
    "Resultados del ajuste fino de YAMNet sobre las 150 canciones de prueba",
    ["Modelo", "Exactitud (%)", "F1-macro (%)", "Corridas", "Pesos entrenables"],
    [
        ["YAMNet congelado + cabeza densa por parche", "86.44 ± 0.63", "86.20 ± 0.73", "3", "264,970"],
        ["YAMNet ajustado (*K* = 2) + cabeza densa por parche", "86.67 ± 0.94", "86.45 ± 1.07", "3", "1,851,658"],
        ["BiGRU sobre embeddings congelados", "85.47 ± 0.65", "85.64 ± 0.69", "5", "206,986"],
        ["BiGRU sobre embeddings ajustados (*K* = 2)", "86.13 ± 1.36", "86.15 ± 1.37", "5", "206,986 + capas ajustadas"],
    ],
    widths_cm=[6.4, 2.6, 2.6, 1.7, 3.3], font_pt=9, align="lcccr",
    note="La cabeza densa por parche clasifica cada parche log-Mel de 0.96 s y promedia los parches de la canción. "
         "Las cinco BiGRU sobre embeddings ajustados usan el mismo YAMNet ajustado (semilla 42), así que su "
         "desviación no incluye la variación del ajuste fino.",
)
R.p("La Figura 9 explica por qué el ajuste no ayudó: al descongelar las capas, la exactitud por parche en "
    "entrenamiento subió de 75 % a 87 %, mientras que en validación se quedó en 72-73 % y la pérdida de validación "
    "aumentó de 0.88 a 1.07. Con 699 canciones de entrenamiento, 1.6 millones de pesos adicionales sobreajustan "
    "desde las primeras épocas. Por género, el cambio más visible fue rock (*recall* de 0.60 a 0.80 con la semilla "
    "42), aunque con 15 canciones por género son solo tres canciones.")
R.figure(os.path.join(FIG, "ajuste_fino_curvas.png"),
         "Curvas de aprendizaje por parche antes y después de descongelar las dos últimas capas de YAMNet",
         width_cm=15.5,
         note="Semilla 42. La línea punteada marca el inicio de la segunda etapa (*K* = 2).")

R.h2("6.6 Extensión 2: FMA con partición por artista")
R.p("La Tabla 9 compara los tres modelos en FMA *small* con las dos particiones. Con artistas nunca vistos, los "
    "tres quedaron entre 62.8 % y 64.1 % de exactitud en ocho géneros, frente a 12.5 % del azar. Estas cifras no "
    "son comparables con el 85 % de GTZAN, porque cambian los géneros, el número de clases y los datos. Como en "
    "GTZAN, la BiGRU no superó a los modelos sin orden: la regresión logística sobre el promedio obtuvo la mayor "
    "exactitud (64.07 %), y la BiGRU fue la que más varió entre semillas (de 59.9 % a 64.8 %).")
R.table(
    "Resultados en FMA small con partición por artista y por pista",
    ["Modelo", "Exactitud por artista (%)", "F1-macro por artista (%)", "Exactitud por pista (%)",
     "Diferencia (puntos)"],
    [
        ["Densa por segmento + soft voting", "63.20 ± 0.84", "61.42 ± 0.72", "64.07 ± 0.44", "+0.87"],
        ["Promedio + regresión logística", "64.07", "62.47", "63.09", "−0.98"],
        ["BiGRU sobre 10 segmentos", "62.81 ± 2.20", "61.29 ± 1.43", "63.42 ± 0.41", "+0.62"],
    ],
    widths_cm=[5.0, 2.9, 2.9, 2.9, 2.4], font_pt=9, align="lcccc",
    note="5,686 pistas de entrenamiento, 975 de validación y 1,333 de prueba en ambas particiones. Media ± "
         "desviación estándar de cinco semillas; la regresión logística es determinista. La diferencia es la "
         "exactitud por pista menos la exactitud por artista.",
)
R.p("Contra lo esperado, no se observó una inflación clara por el efecto del artista: aunque en la partición por "
    "pista 82.9 % de las pistas de prueba son de un artista visto en entrenamiento, las diferencias fueron de "
    "−0.98 a +0.87 puntos, con signo mixto (Figura 10). Este resultado no demuestra que el efecto no exista. Cada "
    "partición tiene un conjunto de prueba distinto, se probó una sola partición de cada tipo y la desviación "
    "reportada solo mide la variación entre semillas. Además, al agrupar por artista las proporciones de género "
    "quedan desiguales; por ejemplo, Instrumental, el género con mejor F1, es 5.4 % de validación y 22.0 % de "
    "prueba.")
R.figure(os.path.join(FIG, "fma_artista_vs_pista.png"),
         "Exactitud en FMA small con partición por artista y por pista", width_cm=13.0,
         note="Las barras de error indican la desviación estándar entre cinco semillas.")
R.p("La Figura 11 muestra la matriz de confusión de la BiGRU con partición por artista. Pop fue el género más "
    "difícil (F1 de 0.34, *recall* de 0.30): sus errores se reparten entre Hip-Hop, Electronic y Folk. Le sigue "
    "Experimental (F1 de 0.52), un género que por definición agrupa estilos muy distintos. Los mejores fueron "
    "Instrumental (0.77) y Hip-Hop (0.72).")
R.figure(os.path.join(FIG, "fma_confusion_bigru.png"),
         "Matriz de confusión normalizada de la BiGRU en FMA small con partición por artista", width_cm=12.0,
         note="Semilla 42; 1,333 pistas de prueba.")

R.h2("6.7 Extensión 3: análisis de la canción completa")
R.p("El análisis por ventanas reproduce exactamente el resultado anterior con clips de 30 s (diferencia de "
    "probabilidad de 0 en las pruebas) y procesa audios de cualquier duración: un audio de 3 min 20 s se dividió en "
    "siete ventanas, la última de 20 s. En la Figura 2, cada uno de los seis fragmentos de GTZAN recibió su género "
    "correcto en su ventana, con una confianza de 91 % a 100 %. Con una canción real, \"Bohemian Rhapsody\" de "
    "Queen, la tabla por ventana siguió su estructura: pop y country en la balada inicial, rock en el solo de "
    "guitarra, metal con 93 % en la sección de hard rock y classical en el cierre con piano. La sección de ópera "
    "recibió rock y disco con confianza baja (19 % y 41 %), porque ese estilo no está entre los diez géneros de "
    "GTZAN. Ese ejemplo sirve solo como ilustración: sin un conjunto etiquetado de canciones completas, la mejora "
    "en exactitud no pudo medirse.")

R.h2("6.8 Extensión 4: versión móvil cuantizada")
R.p("La Tabla 10 compara las versiones en ONNX sobre las 150 canciones de prueba. La versión float32 obtuvo "
    "exactamente 85.33 %, la misma exactitud de la BiGRU con semilla 42 de la Tabla 5, lo que confirma que la "
    "exportación y el cálculo del espectrograma en la página reproducen el modelo original. Cuantizar solo los pesos "
    "a INT8 redujo el tamaño de 14.7 MB a 3.8 MB sin perder exactitud: 86.00 %, con el mismo género que float32 en "
    "97.3 % de las canciones (cuatro cambian, y la diferencia neta es de una canción).")
R.table(
    "Versiones del modelo en ONNX evaluadas sobre las 150 canciones de prueba",
    ["Versión", "Tamaño (MB)", "Exactitud (%)", "F1-macro (%)", "Mismo género que float32", "En la página"],
    [
        ["float32 (original)", "14.7", "85.33", "85.31", "—", "Sí"],
        ["**INT8, solo pesos**", "**3.8**", "**86.00**", "**86.06**", "97.3 %", "Sí"],
        ["INT8 completa (pesos y activaciones)", "4.1", "50.67", "45.78", "52.7 %", "No"],
    ],
    widths_cm=[5.0, 2.1, 2.2, 2.2, 2.8, 2.0], font_pt=9, bold_rows=(1,), align="lccccc",
    note="Tamaño total de YAMNet, la BiGRU y la red densa. El procesamiento es el de la página: audio a 16 kHz, "
         "espectrograma log-Mel calculado igual que en JavaScript y ventanas de 30 s.",
)
R.p("La cuantización completa, que también lleva las activaciones a 8 bits, bajó la exactitud a 50.67 %. La causa "
    "está en YAMNet: después de cada ReLU, alrededor de 77 % de las activaciones valen cero y unos pocos valores "
    "son grandes, de modo que una sola escala de 8 bits por capa pierde los valores pequeños y el error se acumula a "
    "lo largo de sus 27 convoluciones. En cambio, cuantizar solo los pesos con una escala por canal conserva una "
    "correlación de 0.998 con los embeddings originales. Por eso la página usa la versión de pesos INT8. Su ventaja "
    "es la descarga, no la velocidad: los pesos se convierten a float al ejecutarse, así que ambas versiones tardan "
    "lo mismo en analizar.")
R.p("La Figura 12 muestra la página con el mismo audio de la Figura 2, en una ventana del tamaño de un celular. "
    "Clasificó las seis ventanas igual que la aplicación de Gradio. En Chrome de escritorio, YAMNet tardó entre 0.5 "
    "y 1.5 s por cada 30 s de audio, según la carga del equipo, y desde el sitio publicado la versión INT8 quedó "
    "lista en 0.5 s, frente a 2.8 s de float32. En un iPhone con Safari (iOS, 4 núcleos), desde el sitio "
    "publicado, YAMNet procesó 30 s de audio en 362 ms con float32 y en 359 ms con INT8, es decir, unas 80 veces "
    "más rápido que el tiempo real y con la misma velocidad en ambas versiones, como se esperaba de una "
    "cuantización solo de pesos. Los tiempos de carga en el teléfono (0.1 s para float32 y 1.3 s para INT8) no son "
    "comparables entre sí, porque la versión float32 ya estaba en la caché del navegador. La captura está en "
    "`capturas/movil_iphone.png`.")
R.figure(os.path.join(FIG, "version_movil.png"), "Versión móvil ejecutándose en el navegador", width_cm=15.0,
         note="Página de la carpeta `docs/` (la que se publica con GitHub Pages), capturada en Chrome con una "
              "ventana de 390 px de ancho (tamaño de celular) y la versión INT8. Izquierda: elección de la versión; centro: análisis del audio de prueba; "
              "derecha: comparación de float32 e INT8 en el mismo dispositivo.")

# =====================================================================
# 7. DISCUSIÓN
# =====================================================================
R.h1("7. Discusión")
R.p("**Qué significan los resultados.** El hallazgo principal es que la representación importa más que el "
    "clasificador. Con la misma estrategia de votación suave, cambiar un extractor entrenado con fotografías "
    "(VGG16 sobre ImageNet) por uno entrenado con audio (YAMNet sobre AudioSet) subió la exactitud por canción "
    "de 77.33 % a 85.20 %. En cambio, sobre los embeddings de YAMNet, tres clasificadores de complejidad muy "
    "distinta, desde una regresión logística con 10,250 parámetros hasta la BiGRU con 206,986, quedaron dentro de "
    "un punto porcentual entre sí.")
R.p("Respecto a la pregunta de investigación, la respuesta es negativa para este conjunto de datos: modelar el "
    "orden de los segmentos con una BiGRU no mejoró de forma significativa la clasificación respecto a agregarlos "
    "sin orden. Hay tres explicaciones compatibles con la evidencia. Primero, en GTZAN el género parece depender "
    "sobre todo del timbre, que ya queda capturado en el promedio de los embeddings; la regresión logística sobre "
    "ese promedio fue, de hecho, el modelo con mayor exactitud. Segundo, un fragmento de 30 s contiene poca "
    "estructura musical (una estrofa o un estribillo), de modo que hay poco orden que aprovechar. Tercero, con 150 "
    "canciones de prueba solo pueden detectarse diferencias grandes: la BiGRU y la votación suave discreparon en 10 "
    "canciones, demasiado pocas para que una diferencia de 4 canciones sea significativa. Lo que sí aportó la BiGRU "
    "fue estabilidad, con una variación entre semillas casi tres veces menor, y la capacidad de corregir pistas "
    "heterogéneas como `reggae.00080`.")
R.p("**Comparación con la literatura.** Los trabajos revisados reportan exactitudes de 89.3 % a 97.6 % en GTZAN "
    "(Ashraf et al., 2023; Chaudhury et al., 2022; Elbir & Aydin, 2020; Feng et al., 2017; Gan, 2021), por encima "
    "del 85.47 % de este trabajo. Esa comparación debe hacerse con cuidado. Cuatro de esos trabajos dividen las "
    "pistas en segmentos sin aclarar si los segmentos de una misma canción quedan en un solo conjunto, y "
    "Chaudhury et al. (2022) dividen explícitamente los fragmentos al azar. Si fragmentos de una misma canción "
    "aparecen en entrenamiento y en prueba, el modelo puede reconocer la canción en lugar del género, y la cifra "
    "se infla. La propia evidencia de este proyecto ilustra la sensibilidad de las métricas al protocolo: la misma "
    "CNN pasa de 71.45 % por parche a 74.00 % por canción. Además, GTZAN contiene pistas repetidas, versiones "
    "distorsionadas y etiquetas dudosas que afectan la evaluación (Sturm, 2013). Por eso las cifras de este "
    "trabajo, obtenidas con una partición por canción y una prueba usada una sola vez, no son directamente "
    "comparables con las de la literatura y probablemente son una estimación más conservadora.")
R.p("También difiere la conclusión sobre la recurrencia. Ashraf et al. (2023), Feng et al. (2017) y Gan (2021) "
    "reportan que agregar capas recurrentes o hacerlas bidireccionales mejora sus resultados. En esos trabajos, "
    "sin embargo, la CNN se entrena desde cero con GTZAN y la recurrencia recorre los cuadros de un espectrograma "
    "corto, donde puede compensar las limitaciones de una CNN pequeña. Aquí el extractor ya es fuerte y la "
    "recurrencia opera sobre segmentos de 3 s, lo que deja menos margen de mejora.")
R.p("**Qué dicen las extensiones.** Las dos extensiones de modelado refuerzan la conclusión principal. Ajustar "
    "las últimas capas de YAMNet no mejoró de forma demostrable al extractor congelado y sobreajustó desde las "
    "primeras épocas: con 699 canciones, el conocimiento de AudioSet es difícil de mejorar. En FMA, con ocho veces "
    "más pistas y artistas nunca vistos, la BiGRU tampoco superó a la regresión logística sobre el promedio, así que "
    "la ventaja de los modelos sin orden no es una particularidad de GTZAN. Que la partición por artista no "
    "redujera claramente la exactitud sugiere que, al menos en FMA *small*, donde la mitad de los artistas tiene una "
    "sola pista, el efecto del artista es pequeño frente a la dificultad propia de géneros como Pop o Experimental; "
    "confirmarlo requiere varias particiones. Las dos extensiones de producto, en cambio, sí cumplieron su objetivo: "
    "el análisis por ventanas muestra cómo cambia el género dentro de una canción, y la versión móvil lleva el "
    "sistema completo al celular con una descarga de 3.8 MB y la misma exactitud. El experimento de cuantización "
    "deja una lección práctica: en redes con activaciones ReLU muy dispersas como YAMNet, cuantizar las "
    "activaciones sin reentrenar puede destruir el modelo, aunque cuantizar los pesos sea casi gratuito.")
R.p("**Qué aporta la solución.** El trabajo no pretende superar el estado del arte, sino ofrecer una estimación "
    "honesta y un producto utilizable. Sus aportes son un protocolo de evaluación sin fuga y con prueba de "
    "significancia, la evidencia de que un extractor de audio preentrenado y congelado basta para alcanzar "
    "alrededor de 85 % con un clasificador de pocos parámetros, y una aplicación que entrega la predicción junto "
    "con su evolución temporal, información útil para que una persona decida si confía en ella.")

# =====================================================================
# 8. LIMITACIONES, RIESGOS Y ÉTICA
# =====================================================================
R.h1("8. Limitaciones, riesgos y ética")
R.p("**Sesgos y limitaciones de los datos.** GTZAN es pequeño (999 pistas) y tiene defectos conocidos: pistas "
    "repetidas, fragmentos del mismo artista en un mismo género, distorsiones y etiquetas discutibles (Sturm, 2013). "
    "Su música es mayoritariamente occidental y anterior a 2002, y sus diez géneros no incluyen estilos relevantes "
    "para el contexto de este proyecto, como la música regional mexicana, el reguetón o la cumbia. Un sistema "
    "entrenado con estos datos asignará esas pistas a alguno de los diez géneros conocidos, con una confianza que "
    "puede ser alta aunque la etiqueta sea incorrecta. Además, cada pista tiene una sola etiqueta, mientras que "
    "muchas canciones reales combinan géneros.")
R.p("**Limitaciones del modelo y de la evaluación.** El ajuste fino de YAMNet se probó solo con GTZAN, donde 699 "
    "canciones no bastan para adaptar 1.6 millones de pesos; no se probó con FMA. En GTZAN, la partición por "
    "canción no controla que un mismo artista aparezca en entrenamiento y en prueba; en FMA sí se controló, pero con "
    "una sola partición de cada tipo. El análisis de la canción completa no pudo evaluarse con exactitud, porque no "
    "se contó con canciones completas etiquetadas. La versión móvil se midió en Chrome de escritorio con una "
    "ventana de tamaño de celular y en un solo teléfono (un iPhone con Safari); los tiempos en otros teléfonos "
    "dependen del modelo y del navegador, y en celulares con poca memoria las canciones largas pueden no caber "
    "(la página analiza hasta 10 min). Finalmente, "
    "el conjunto de prueba de 150 canciones solo permite detectar diferencias grandes entre modelos.")
R.p("**Privacidad y derechos de autor.** La aplicación procesa el audio localmente y no almacena los archivos que "
    "se suben; la versión móvil corre por completo en el navegador, así que la canción no sale del teléfono. Las canciones de GTZAN y las que se usen para probar la aplicación tienen derechos de autor, por lo "
    "que el repositorio no redistribuye audio y se recomienda usar solo fragmentos cortos con fines de "
    "demostración.")
R.p("**Decisiones que no deben depender solo del modelo.** El sistema está pensado como una sugerencia para "
    "catalogar, con una persona que confirma la etiqueta. No debería usarse por sí solo para decisiones con "
    "consecuencias para las personas, como clasificar obras para el reparto de regalías, decidir qué artistas se "
    "promueven o se incluyen en listas editoriales, retirar contenido de una plataforma o evaluar la originalidad "
    "de una obra. En esos casos, un error del modelo, que es más probable en géneros subrepresentados, perjudicaría "
    "directamente a los artistas.")

# =====================================================================
# 9. CONCLUSIONES Y TRABAJO FUTURO
# =====================================================================
R.h1("9. Conclusiones y trabajo futuro")
R.p("Se desarrolló y evaluó un sistema de clasificación automática de género musical que combina YAMNet como "
    "extractor congelado con una BiGRU sobre ventanas de diez segmentos, y se puso a disposición mediante una "
    "aplicación en Gradio y una versión que corre en el navegador del celular. Las conclusiones principales son las "
    "siguientes:", keep_next=True)
R.numbered([
    "Un extractor preentrenado en audio representa el problema mucho mejor que uno preentrenado en imágenes: con "
    "la misma agregación por canción, YAMNet superó a VGG16 por cerca de 8 puntos de exactitud (85.20 % frente a "
    "77.33 %).",
    "La BiGRU propuesta alcanzó 85.47 % ± 0.65 de exactitud y 85.64 % ± 0.67 de F1-macro sobre 150 canciones no "
    "vistas, pero no superó de forma significativa a las líneas base que ignoran el orden (McNemar, *p* = 0.344). "
    "En fragmentos de 30 s de GTZAN, el timbre explica la mayor parte del género.",
    "La BiGRU fue casi tres veces más estable entre entrenamientos que la red densa por segmento y corrigió "
    "pistas heterogéneas, aunque también empeoró algunas.",
    "La mayoría de los errores se concentran en géneros afines y en canciones que ambos modelos fallan, varias de "
    "ellas consistentes con los defectos conocidos de GTZAN. Rock es el género más difícil (F1 de 0.69).",
    "Las exactitudes reportadas en la literatura no son directamente comparables con las de este trabajo, porque "
    "dependen de cómo se dividen los segmentos de cada canción.",
    "Ajustar las dos últimas capas de YAMNet con GTZAN no mejoró de forma significativa al extractor congelado "
    "(86.67 % frente a 86.44 %; McNemar, *p* = 0.727) y sobreajustó desde las primeras épocas.",
    "En FMA *small*, con artistas nunca vistos, los modelos alcanzaron de 62.8 % a 64.1 % en ocho géneros; la "
    "BiGRU tampoco superó a la regresión logística, y con una partición de cada tipo no se observó una inflación "
    "clara por el efecto del artista.",
    "La aplicación analiza ahora la canción completa en ventanas de 30 s, y la versión móvil corre el sistema en el "
    "navegador con 3.8 MB de modelos INT8 y la misma exactitud (86.00 %). Cuantizar también las activaciones bajó "
    "la exactitud a 50.67 %.",
])
R.p("Como trabajo futuro se proponen las siguientes líneas: incorporar géneros latinoamericanos, como la música "
    "regional mexicana, el reguetón y la cumbia, y pasar a una clasificación multietiqueta; ajustar YAMNet con los "
    "datos de FMA, donde hay ocho veces más pistas; repetir la comparación por artista con varias particiones; "
    "evaluar el análisis por ventanas con canciones completas etiquetadas; y obtener una versión INT8 que también "
    "sea más rápida, mediante entrenamiento consciente de la cuantización o cuantizando solo las capas menos "
    "sensibles.")

# =====================================================================
# REFERENCIAS
# =====================================================================
R.page_break()
R.h1("Referencias")
refs = [
    "Ashraf, M., Abid, F., Din, I. U., Rasheed, J., Yesiltepe, M., Yeo, S. F., & Ersoy, M. T. (2023). A hybrid CNN "
    "and RNN variant model for music classification. *Applied Sciences, 13*(3), 1476. "
    "https://doi.org/10.3390/app13031476",
    "Chaudhury, M., Karami, A., & Ghazanfar, M. A. (2022). Large-scale music genre analysis and classification "
    "using machine learning with Apache Spark. *Electronics, 11*(16), 2567. "
    "https://doi.org/10.3390/electronics11162567",
    "Cho, K., van Merriënboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., & Bengio, Y. (2014). "
    "Learning phrase representations using RNN encoder–decoder for statistical machine translation. En *Proceedings "
    "of the 2014 Conference on Empirical Methods in Natural Language Processing (EMNLP)* (pp. 1724–1734). "
    "Association for Computational Linguistics. https://doi.org/10.3115/v1/D14-1179",
    "Defferrard, M., Benzi, K., Vandergheynst, P., & Bresson, X. (2017). FMA: A dataset for music analysis. En "
    "*Proceedings of the 18th International Society for Music Information Retrieval Conference* (pp. 316–323). "
    "https://doi.org/10.48550/arXiv.1612.01840",
    "Elbir, A., & Aydin, N. (2020). Music genre classification and music recommendation by using deep learning. "
    "*Electronics Letters, 56*(12), 627–629. https://doi.org/10.1049/el.2019.4202",
    "Feng, L., Liu, S., & Yao, J. (2017). *Music genre classification with paralleling recurrent convolutional "
    "neural network* (arXiv:1712.08370) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1712.08370",
    "Gan, J. (2021). Music feature classification based on recurrent neural networks with channel attention "
    "mechanism. *Mobile Information Systems, 2021*, 7629994. https://doi.org/10.1155/2021/7629994",
    "Gemmeke, J. F., Ellis, D. P. W., Freedman, D., Jansen, A., Lawrence, W., Moore, R. C., Plakal, M., & Ritter, M. "
    "(2017). Audio Set: An ontology and human-labeled dataset for audio events. En *2017 IEEE International "
    "Conference on Acoustics, Speech and Signal Processing (ICASSP)* (pp. 776–780). IEEE. "
    "https://doi.org/10.1109/ICASSP.2017.7952261",
    "Hershey, S., Chaudhuri, S., Ellis, D. P. W., Gemmeke, J. F., Jansen, A., Moore, R. C., Plakal, M., Platt, D., "
    "Saurous, R. A., Seybold, B., Slaney, M., Weiss, R. J., & Wilson, K. (2017). CNN architectures for large-scale "
    "audio classification. En *2017 IEEE International Conference on Acoustics, Speech and Signal Processing "
    "(ICASSP)* (pp. 131–135). IEEE. https://doi.org/10.1109/ICASSP.2017.7952132",
    "Howard, A. G., Zhu, M., Chen, B., Kalenichenko, D., Wang, W., Weyand, T., Andreetto, M., & Adam, H. (2017). "
    "*MobileNets: Efficient convolutional neural networks for mobile vision applications* (arXiv:1704.04861) "
    "[Preprint]. arXiv. https://doi.org/10.48550/arXiv.1704.04861",
    "IFPI. (2026, 18 de marzo). *Global Music Report 2026: Global recorded music revenues grow 6.4% as record "
    "companies drive innovation* [Comunicado de prensa]. https://www.ifpi.org/global-music-report-2026-global-"
    "recorded-music-revenues-grow-6-4-as-record-companies-drive-innovation/",
    "Luminate. (2025). *2024 year-end music report*. https://luminatedata.com/reports/yearend-music-industry-"
    "report-2024/",
    "Marín Castillo, F., Mares Rodríguez, D., & López Iracheta, L. P. (2026). *aa3-clasificacion-genero-musical* "
    f"[Repositorio de software]. GitHub. {REPO}",
    "McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or "
    "percentages. *Psychometrika, 12*(2), 153–157. https://doi.org/10.1007/BF02295996",
    "ONNX Runtime developers. (2021). *ONNX Runtime* [Software]. https://onnxruntime.ai/",
    "Plakal, M., & Ellis, D. (2020). *YAMNet* [Software]. GitHub. "
    "https://github.com/tensorflow/models/tree/master/research/audioset/yamnet",
    "Schuster, M., & Paliwal, K. K. (1997). Bidirectional recurrent neural networks. *IEEE Transactions on Signal "
    "Processing, 45*(11), 2673–2681. https://doi.org/10.1109/78.650093",
    "Sturm, B. L. (2013). *The GTZAN dataset: Its contents, its faults, their effects on evaluation, and its future "
    "use* (arXiv:1306.1461) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1306.1461",
    "Tzanetakis, G., & Cook, P. (2002). Musical genre classification of audio signals. *IEEE Transactions on Speech "
    "and Audio Processing, 10*(5), 293–302. https://doi.org/10.1109/TSA.2002.800560",
]
for ref in refs:
    R.reference(ref)

# =====================================================================
# ANEXOS
# =====================================================================
R.page_break()
R.h1("Anexo A. Infografía")
par = d.add_paragraph()
par.alignment = WD_ALIGN_PARAGRAPH.CENTER
par.add_run().add_picture(os.path.join(FIG, "infografia.png"), height=Cm(21.0))

R.page_break()
R.h1("Anexo B. Resultados adicionales de la primera etapa")
R.figure(os.path.join(FIG, "a1_curvas_cnn.png"), "Curvas de aprendizaje de la CNN propia sobre parches de 3 s",
         width_cm=15.5)
R.figure(os.path.join(FIG, "a1_confusion_cnn.png"),
         "Matriz de confusión normalizada de la CNN propia por parche de 3 s", width_cm=11.5,
         note="1,499 parches de prueba. Rock es el género con menor recall (0.27).")
R.figure(os.path.join(FIG, "a1_gradcam.png"), "Mapa Grad-CAM de la CNN propia sobre un parche de rock",
         width_cm=14.0,
         note="Las zonas cálidas indican las regiones del espectrograma que más influyeron en la predicción.")

R.h1("Anexo C. Manual breve de uso y reproducción")
R.p("**Instalación.** Con Python 3.10 o superior: `git clone` del repositorio, crear un entorno virtual y ejecutar "
    "`pip install -r requirements.txt`.")
R.p("**Aplicación.** `python app.py` abre la interfaz en http://127.0.0.1:7860. Se sube un audio wav o mp3 y se "
    "obtienen los tres géneros más probables, el género de cada ventana de 30 s y la gráfica por segmento.")
R.p("**Versión móvil.** Se abre https://diegomr18059.github.io/aa3-clasificacion-genero-musical/ en el navegador "
    "del celular, se carga una versión (float32 o INT8) y se analiza una canción. Los modelos ONNX se reconstruyen "
    "con `python movil/exportar_onnx.py` y se cuantizan y evalúan con `python movil/cuantizar_y_evaluar.py`.")
R.p("**Reproducción de resultados.** En Google Colab con GPU T4 se ejecutan, en orden, "
    "`01_modulo_vision_cnn_transfer.ipynb` (modelos con espectrogramas), `02_yamnet_bigru.ipynb` (sistema final, "
    "líneas base, análisis de errores y guardado de modelos), opcionalmente `03_demo_gradio.ipynb`, y las "
    "extensiones `04_ajuste_fino_yamnet.ipynb` y `05_fma_particion_artista.ipynb`. Los datos se "
    "descargan automáticamente de Kaggle y de FMA. Los modelos del sistema final están en la carpeta `modelos/` y los de la "
    "primera etapa en https://drive.google.com/drive/folders/1-2cJBH_iBxZY7Lbs-e_Ig846jsB6SYXd?usp=sharing.")

R.save(OUT)
print("saved", OUT)
