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
    "entrenamientos.")
R.p("**Palabras clave:** clasificación de género musical; YAMNet; redes neuronales recurrentes; aprendizaje por "
    "transferencia; GTZAN.", align="left")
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
])

R.h2("1.3 Propuesta de solución")
R.p("El sistema propuesto convierte el audio a 16 kHz, toma sus 30 s centrales y los procesa con YAMNet "
    "(Plakal & Ellis, 2020), una red MobileNet v1 preentrenada en AudioSet que se usa congelada. YAMNet produce "
    "un embedding de 1,024 dimensiones cada 0.48 s; esos embeddings se promedian en diez segmentos de 3 s, y la "
    "secuencia resultante de 10 × 1,024 alimenta una BiGRU entrenada con GTZAN que predice el género. Una red "
    "densa por segmento complementa la salida con una curva que muestra cómo cambia la probabilidad de cada género "
    "a lo largo de la canción. Todo se ofrece en una aplicación web hecha con Gradio.")

R.h2("1.4 Organización del documento")
R.p("La sección 2 revisa los trabajos relacionados y los compara con la propuesta. La sección 3 explica las "
    "técnicas utilizadas. La sección 4 describe el producto, su arquitectura y su interfaz. La sección 5 detalla "
    "los datos, los modelos, el entrenamiento y el protocolo de evaluación. La sección 6 presenta los resultados y "
    "el análisis de errores, y la sección 7 los discute frente a la literatura. La sección 8 expone las "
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
    "La persona abre la aplicación en el navegador y sube un archivo de audio (wav o mp3) o lo graba.",
    "El sistema analiza los 30 s centrales de la pista y devuelve los tres géneros más probables con su "
    "probabilidad.",
    "Una gráfica muestra cómo cambia la probabilidad de esos géneros cada 3 s, lo que ayuda a reconocer pistas "
    "con secciones de estilos distintos.",
    "La persona acepta la sugerencia o la corrige. Si la probabilidad del primer género es baja o la gráfica "
    "muestra mucha variación, el caso se marca para revisión.",
])

R.h2("4.2 Arquitectura del sistema")
R.p("La Figura 1 muestra la arquitectura completa. La entrada es un archivo de audio de cualquier duración. El "
    "módulo de preprocesamiento lo convierte a mono a 16 kHz con librosa y extrae los 30 s centrales, la misma "
    "duración que vio el modelo durante el entrenamiento. YAMNet, congelado, produce cerca de 62 embeddings de "
    "1,024 dimensiones, uno cada 0.48 s. El módulo de agregación temporal los promedia en diez segmentos de 3 s y "
    "forma una secuencia de 10 × 1,024. Esa secuencia entra a dos modelos entrenados: la BiGRU, que produce la "
    "distribución de probabilidad sobre los diez géneros para toda la canción, y la red densa por segmento, que "
    "produce una distribución por cada segmento. La interfaz muestra la primera como etiqueta y la segunda como "
    "curva temporal.")
R.figure(os.path.join(FIG, "arquitectura.png"), "Arquitectura del sistema de clasificación de género musical",
         width_cm=16.0,
         note="Los bordes gruesos marcan los módulos principales. Solo la BiGRU y la red densa se entrenan con "
              "GTZAN; YAMNet se usa sin modificar sus pesos.")

R.h2("4.3 Interfaz y forma de uso")
R.p("La aplicación de demostración está hecha con Gradio y usa los modelos entrenados que se guardan en la "
    "carpeta `modelos/` del repositorio. Se ejecuta localmente con `python app.py`, que abre la interfaz en "
    "http://127.0.0.1:7860; con la opción `--share` se genera además una liga pública temporal. También puede "
    "correrse en Google Colab con el cuaderno `03_demo_gradio.ipynb`. La Figura 2 muestra la interfaz con una "
    "canción de ejemplo: a la izquierda se carga el audio y a la derecha aparecen la etiqueta con los tres "
    "géneros más probables y la gráfica de probabilidad por segmento.")
R.figure_placeholder("Interfaz de la aplicación de demostración en Gradio",
                     "[[INSERTAR AQUÍ LA CAPTURA DE LA DEMO (capturas/demo.png)]]",
                     note="Captura de la aplicación funcionando con una canción de prueba. El repositorio incluye "
                          "además un video corto de su uso en la carpeta `capturas/`.")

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
R.p("**Limitaciones del modelo y de la evaluación.** YAMNet se usó congelado, por lo que no se adaptó a las "
    "particularidades de la música. La aplicación analiza solo los 30 s centrales de cada pista, que pueden no ser "
    "representativos en canciones con secciones muy distintas. La partición por canción evita la fuga entre "
    "segmentos, pero no controla que un mismo artista aparezca en entrenamiento y en prueba, lo que puede "
    "favorecer el reconocimiento del artista. Finalmente, el conjunto de prueba de 150 canciones solo permite "
    "detectar diferencias grandes entre modelos.")
R.p("**Privacidad y derechos de autor.** La aplicación procesa el audio localmente y no almacena los archivos que "
    "se suben. Las canciones de GTZAN y las que se usen para probar la aplicación tienen derechos de autor, por lo "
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
    "extractor congelado con una BiGRU sobre diez segmentos por canción, y se puso a disposición mediante una "
    "aplicación en Gradio. Las conclusiones principales son las siguientes:", keep_next=True)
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
])
R.p("Como trabajo futuro se proponen las siguientes líneas: ajustar las últimas capas de YAMNet con los datos de "
    "música; evaluar con un conjunto más grande y diverso, como FMA (Defferrard et al., 2017), con una partición "
    "que separe también a los artistas; incorporar géneros latinoamericanos y la clasificación multietiqueta; "
    "analizar la canción completa en lugar de 30 s; y llevar el modelo a un dispositivo móvil o de borde con "
    "cuantización, midiendo su tamaño y su latencia.")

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
    "obtienen los tres géneros más probables y la gráfica por segmento.")
R.p("**Reproducción de resultados.** En Google Colab con GPU T4 se ejecutan, en orden, "
    "`01_modulo_vision_cnn_transfer.ipynb` (modelos con espectrogramas), `02_yamnet_bigru.ipynb` (sistema final, "
    "líneas base, análisis de errores y guardado de modelos) y, opcionalmente, `03_demo_gradio.ipynb`. Los datos se "
    "descargan automáticamente de Kaggle. Los modelos del sistema final están en la carpeta `modelos/` y los de la "
    "primera etapa en https://drive.google.com/drive/folders/1-2cJBH_iBxZY7Lbs-e_Ig846jsB6SYXd?usp=sharing.")

R.save(OUT)
print("saved", OUT)
