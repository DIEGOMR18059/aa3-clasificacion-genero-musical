"""Generate the presentation (PowerPoint, 16:9) with speaker notes.

Usage:  python reporte/generar_presentacion.py
Output: reporte/AA3_Presentacion_Final_Equipo_LuisFranMares.pptx
"""
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figuras")
OUT = os.path.join(ROOT, "reporte", "AA3_Presentacion_Final_Equipo_LuisFranMares.pptx")

INK = RGBColor(0x1F, 0x2A, 0x33)
MUTED = RGBColor(0x5B, 0x67, 0x70)
ACCENT = RGBColor(0xC2, 0x41, 0x0C)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
GREEN = RGBColor(0x15, 0x80, 0x3D)
LIGHT = RGBColor(0xF4, 0xF6, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
YELLOW = RGBColor(0xFF, 0xF5, 0x9D)
FONT = "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]
TOTAL = 16


def text(slide, x, y, w, h, content, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT, spacing=1.1):
    """content: str or list of str (one paragraph each). '**' prefix makes a paragraph bold."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    items = content if isinstance(content, list) else [content]
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        b = bold
        if item.startswith("**"):
            item, b = item[2:], True
        r = p.add_run()
        r.text = item
        r.font.size = Pt(size)
        r.font.name = FONT
        r.font.bold = b
        r.font.color.rgb = color
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(size * 0.45)
    return tb


def box(slide, x, y, w, h, fill=LIGHT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(2)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    return s


def slide(title, n, notes, kicker=None):
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(1.05))
    bar.fill.solid(); bar.fill.fore_color.rgb = INK; bar.line.fill.background(); bar.shadow.inherit = False
    text(s, Inches(0.55), Inches(0.2), Inches(11.5), Inches(0.75), title, size=30, color=WHITE, bold=True)
    if kicker:
        text(s, Inches(0.55), Inches(1.2), Inches(12.2), Inches(0.6), kicker, size=17, color=ACCENT, bold=True)
    text(s, Inches(11.9), Inches(7.0), Inches(1.2), Inches(0.4), f"{n}/{TOTAL}", size=11, color=MUTED,
         align=PP_ALIGN.RIGHT)
    text(s, Inches(0.55), Inches(7.0), Inches(9), Inches(0.4),
         "Clasificación de género musical · YAMNet + BiGRU · Equipo LuisFranMares", size=11, color=MUTED)
    s.notes_slide.notes_text_frame.text = notes
    return s


def picture(s, path, x, y, w=None, h=None):
    return s.shapes.add_picture(path, x, y, width=w, height=h)


def stat(s, x, y, w, big, small, color):
    box(s, x, y, w, Inches(1.85), fill=WHITE, line=color)
    text(s, x, y + Inches(0.15), w, Inches(0.8), big, size=36, color=color, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + Inches(0.15), y + Inches(0.98), w - Inches(0.3), Inches(0.85), small, size=13, color=MUTED,
         align=PP_ALIGN.CENTER, spacing=1.0)


# 1 ---------------------------------------------------------------- Title
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
bg.fill.solid(); bg.fill.fore_color.rgb = INK; bg.line.fill.background()
text(s, Inches(0.9), Inches(1.6), Inches(11.5), Inches(1.0), "¿Qué género es esta canción?", size=48, color=WHITE,
     bold=True)
text(s, Inches(0.9), Inches(2.75), Inches(11.5), Inches(1.0),
     "Clasificación automática de género musical con YAMNet y una BiGRU sobre GTZAN", size=24,
     color=RGBColor(0xD9, 0xE2, 0xEA))
text(s, Inches(0.9), Inches(4.4), Inches(11.5), Inches(1.6),
     ["**Equipo LuisFranMares: Francisco Marín Castillo · Diego Mares Rodríguez · Luis Pablo López Iracheta",
      "IN1042 Aprendizaje Automático III · Grupo A7 · Dr. Arturo Navarro Saucedo",
      "Universidad Iberoamericana León · 1 de diciembre de 2026"], size=17, color=RGBColor(0xD9, 0xE2, 0xEA))
s.notes_slide.notes_text_frame.text = (
    "FRANCISCO (≈20 s). Buenos días. Somos el equipo LuisFranMares y les presentamos un asistente que escucha una canción y "
    "sugiere su género musical. Les contaremos el problema, qué existe, cómo lo construimos, una demo y qué tan "
    "bien funciona.")

# 2 ---------------------------------------------------------------- Problem
s = slide("El problema: demasiada música para etiquetar a mano", 2,
          "FRANCISCO (≈1:15). Cada día se suben unas 99 mil pistas nuevas a las plataformas (Luminate, 2025) y la "
          "industria sigue creciendo: 31,700 millones de dólares en 2025 (IFPI, 2026). Para buscar, organizar y "
          "recomendar música se necesita el género, pero etiquetarlo a mano es lento, caro e inconsistente porque las "
          "fronteras entre géneros son difusas. Le afecta sobre todo a quien tiene catálogos grandes y poco personal.",
          kicker="El catálogo crece más rápido de lo que alguien puede escucharlo")
stat(s, Inches(0.7), Inches(2.0), Inches(3.8), "≈99,000", "pistas nuevas por día en\nstreaming (Luminate, 2025)", ACCENT)
stat(s, Inches(4.75), Inches(2.0), Inches(3.8), "202 M", "pistas disponibles al cierre\nde 2024 (Luminate, 2025)", BLUE)
stat(s, Inches(8.8), Inches(2.0), Inches(3.8), "US$31.7 mil M", "ingresos por música grabada\nen 2025, +6.4 % (IFPI, 2026)",
     GREEN)
text(s, Inches(0.7), Inches(4.3), Inches(12), Inches(2.4),
     ["**¿A quién le afecta?",
      "• Estaciones de radio y sellos independientes con catálogos grandes y poco personal",
      "• Archivos y bibliotecas sonoras",
      "• Plataformas que reciben música de artistas independientes sin metadatos confiables"], size=19)

# 3 ---------------------------------------------------------------- Goal
s = slide("Objetivo y pregunta", 3,
          "FRANCISCO (≈45 s). Nuestro objetivo fue construir y evaluar con rigor un clasificador de 10 géneros a "
          "nivel canción y entregarlo como una aplicación. La pregunta técnica: si leemos la canción en orden, "
          "segmento por segmento, con una red recurrente, ¿clasificamos mejor que si solo promediamos los segmentos?",
          kicker="Un asistente que escucha la canción y sugiere su género")
box(s, Inches(0.7), Inches(2.0), Inches(12), Inches(1.6), fill=LIGHT)
text(s, Inches(1.0), Inches(2.15), Inches(11.4), Inches(1.4),
     ["**Pregunta",
      "¿Leer los segmentos de una canción en orden con una BiGRU clasifica mejor el género que promediarlos sin "
      "orden?"], size=20)
text(s, Inches(0.7), Inches(3.9), Inches(12), Inches(3.0),
     ["**Objetivos específicos",
      "1. Partición por canción, sin fuga de información entre segmentos",
      "2. Comparar un extractor de imágenes (ImageNet) contra uno de audio (YAMNet)",
      "3. BiGRU frente a líneas base sin orden, con las mismas métricas y prueba de McNemar",
      "4. Analizar los errores y desarrollar una aplicación de demostración"], size=18)

# 4 ---------------------------------------------------------------- Literature
s = slide("Qué existe en la literatura", 4,
          "DIEGO (≈1:15). Revisamos cinco trabajos sobre GTZAN. Tres combinan CNN con redes recurrentes, uno usa una "
          "CNN como extractor y otro un Random Forest. Reportan entre 82 y 98 %. Ojo: casi todos cortan las "
          "canciones en segmentos y no aclaran si los segmentos de una misma canción quedan separados entre "
          "entrenamiento y prueba; si no, el modelo puede reconocer la canción y no el género.",
          kicker="Cinco trabajos sobre GTZAN: 81.8 % a 97.6 % de exactitud reportada")
rows = [
    ("Trabajo", "Método", "Resultado"),
    ("Ashraf et al. (2023)", "CNN + Bi-GRU sobre espectrograma de Mel", "89.3 %"),
    ("Gan (2021)", "CNN + RNN bidireccional + atención", "93.1 %"),
    ("Feng et al. (2017)*", "CNN y Bi-GRU en paralelo", "90.2 %"),
    ("Elbir y Aydin (2020)", "CNN como extractor + SVM", "97.6 %"),
    ("Chaudhury et al. (2022)", "60 características + Random Forest", "90.0 %"),
]
tbl = s.shapes.add_table(len(rows), 3, Inches(0.7), Inches(2.0), Inches(12), Inches(3.6)).table
for ci, wdt in enumerate((3.4, 6.6, 2.0)):
    tbl.columns[ci].width = Inches(wdt)
for ri, row in enumerate(rows):
    for ci, val in enumerate(row):
        c = tbl.cell(ri, ci)
        c.text = val
        p = c.text_frame.paragraphs[0]
        p.runs[0].font.size = Pt(17)
        p.runs[0].font.name = FONT
        p.runs[0].font.bold = ri == 0
        p.runs[0].font.color.rgb = WHITE if ri == 0 else INK
        c.fill.solid()
        c.fill.fore_color.rgb = INK if ri == 0 else (LIGHT if ri % 2 else WHITE)
text(s, Inches(0.7), Inches(5.8), Inches(12), Inches(1.0),
     "Cuatro de cinco segmentan las pistas sin aclarar si una canción queda en un solo conjunto: sus cifras pueden "
     "estar infladas. *Preprint de arXiv.", size=15, color=MUTED)

# 5 ---------------------------------------------------------------- Difference
s = slide("En qué nos parecemos y en qué nos diferenciamos", 5,
          "DIEGO (≈1 min). Nos parecemos a Ashraf et al.: también usamos una Bi-GRU. Nos diferenciamos en tres cosas: "
          "no entrenamos la CNN, usamos YAMNet ya entrenada con 2 millones de sonidos; la recurrencia recorre los 10 "
          "segmentos de la canción y decide por canción; y separamos los conjuntos por canción antes de cortar. Por "
          "eso nuestro número no es directamente comparable con los suyos.",
          kicker="Misma idea (CNN + red recurrente bidireccional), protocolo más estricto")
cols = [
    ("Extractor", "YAMNet preentrenada en AudioSet, congelada.\nEllos entrenan su CNN con GTZAN.", BLUE),
    ("Decisión", "La BiGRU recorre los 10 segmentos de 3 s y\ndecide por canción completa.", GREEN),
    ("Partición", "70/15/15 por canción, antes de segmentar.\nNingún fragmento de prueba se entrena.", ACCENT),
]
for i, (t, b, col) in enumerate(cols):
    x = Inches(0.7 + i * 4.1)
    box(s, x, Inches(2.1), Inches(3.8), Inches(3.0), fill=WHITE, line=col)
    text(s, x + Inches(0.25), Inches(2.3), Inches(3.3), Inches(0.6), t, size=24, color=col, bold=True)
    text(s, x + Inches(0.25), Inches(3.05), Inches(3.3), Inches(2.0), b, size=17)
text(s, Inches(0.7), Inches(5.5), Inches(12), Inches(1.2),
     "Resultado distinto: en la literatura la parte recurrente mejora; en nuestro caso no fue significativa.",
     size=19, bold=True)

# 6 ---------------------------------------------------------------- Architecture
s = slide("Arquitectura del sistema", 6,
          "DIEGO (≈1:15). Entra un audio de cualquier duración y lo pasamos a mono, 16 kHz. YAMNet produce un vector "
          "de 1,024 números cada medio segundo; los promediamos en segmentos de 3 s y los agrupamos en ventanas de "
          "30 s, la duración con la que entrenamos. La BiGRU lee cada ventana en ambos sentidos y da la probabilidad "
          "de cada género; el resultado de la canción es el promedio de sus ventanas. En paralelo, una red densa "
          "clasifica cada segmento para dibujar la curva en el tiempo. Solo entrenamos la BiGRU y la densa.")
picture(s, os.path.join(FIG, "arquitectura.png"), Inches(0.4), Inches(1.45), w=Inches(12.5))

# 7 ---------------------------------------------------------------- Data & protocol
s = slide("Datos y protocolo de evaluación", 7,
          "DIEGO (≈1 min). GTZAN: 999 canciones de 30 s, 10 géneros. Partición por canción: 699, 150 y 150. Todo se "
          "mide por canción con exactitud y F1-macro. Cada línea base cambia una sola cosa. Entrenamos cinco veces "
          "con semillas distintas, porque con 150 canciones cada una vale 0.67 puntos. La prueba se usa una sola vez.",
          kicker="GTZAN · 999 canciones de 30 s · 10 géneros")
text(s, Inches(0.7), Inches(1.9), Inches(6.0), Inches(4.8),
     ["**Datos",
      "• Partición por canción, estratificada: 699 / 150 / 150",
      "• 15 canciones de cada género en prueba",
      "• Se verifica que ninguna canción esté en dos conjuntos",
      "**Métricas",
      "• Exactitud y F1-macro por canción",
      "• Media ± d.e. de 5 semillas",
      "• Prueba exacta de McNemar"], size=18)
text(s, Inches(6.9), Inches(1.9), Inches(5.9), Inches(4.8),
     ["**Líneas base (cada una cambia una cosa)",
      "• YAMNet zero-shot: sin entrenar",
      "• CNN propia y VGG16 sobre espectrogramas",
      "• YAMNet + densa por segmento + soft voting",
      "• YAMNet promedio + regresión logística",
      "**Regla",
      "• Hiperparámetros con validación",
      "• Prueba usada una sola vez por modelo"], size=18)

# 8 ---------------------------------------------------------------- Demo
s = slide("Demostración", 8,
          "LUIS PABLO (≈2 min). [DEMO EN VIVO] Abrimos la app con python app.py y subimos una canción completa, por "
          "ejemplo Bohemian Rhapsody: la tabla y la franja muestran pop y country en la balada, metal en la parte de "
          "hard rock y classical en el cierre con piano. Si algo falla, usar esta captura: un audio de 3 min con seis "
          "fragmentos de prueba de GTZAN, y cada ventana recibe su género correcto.",
          kicker="python app.py  →  http://127.0.0.1:7860 · analiza la canción completa en ventanas de 30 s")
picture(s, os.path.join(FIG, "demo_resultados.png"), Inches(0.5), Inches(1.85), h=Inches(5.0))
text(s, Inches(6.1), Inches(1.95), Inches(6.9), Inches(4.9),
     ["**Cómo se usa",
      "1. Se sube un wav o mp3 de cualquier duración",
      "2. Top-3 de géneros de toda la canción",
      "3. Género y confianza de cada ventana de 30 s",
      "4. Franja por ventana y curva por segmento de 3 s",
      "**En la captura",
      "Audio de prueba de 3 min: seis fragmentos de GTZAN (classical → jazz → reggae → hiphop → rock → metal). "
      "Cada ventana recibe su género correcto (91–100 %)."], size=17)

# 9 ---------------------------------------------------------------- Results
s = slide("Resultados: 150 canciones que el modelo nunca vio", 9,
          "LUIS PABLO (≈1:30). El salto grande vino de cambiar el extractor: de 77 % con VGG16 a 85 % con YAMNet, con "
          "la misma votación. Nuestra BiGRU llegó a 85.5 % de exactitud y 85.6 % de F1-macro, pero empata con las "
          "líneas base sin orden: la votación suave 85.2 % y la regresión logística 86 %. Su ventaja es que es tres "
          "veces más estable entre entrenamientos.",
          kicker="El extractor de audio explica la mejora; la BiGRU empata con las líneas base")
picture(s, os.path.join(FIG, "comparativa_modelos.png"), Inches(0.3), Inches(1.8), w=Inches(8.6))
stat(s, Inches(9.2), Inches(1.9), Inches(3.7), "85.5 %", "exactitud BiGRU\n(F1-macro 85.6 %)", GREEN)
stat(s, Inches(9.2), Inches(3.9), Inches(3.7), "+8 pts", "YAMNet frente a VGG16\n(77.3 % → 85.2 %)", BLUE)
text(s, Inches(9.2), Inches(5.9), Inches(3.8), Inches(0.9), "d.e. entre semillas: 0.65 (BiGRU) vs 1.81 (densa)",
     size=14, color=MUTED)

# 10 --------------------------------------------------------------- Order
s = slide("¿Aporta leer la canción en orden?", 10,
          "LUIS PABLO (≈1:15). Comparando canción por canción: los dos modelos aciertan 121 y fallan las mismas 19. Solo "
          "discrepan en 10: la BiGRU corrige 7 y empeora 3. McNemar da p = 0.344, no significativo. En reggae.00080 la "
          "mayoría de segmentos parecen hiphop, pero el inicio es reggae y la BiGRU lo detecta; en rock.00060 pasa lo "
          "contrario.",
          kicker="McNemar: p = 0.344 → no hay diferencia significativa")
rows = [("", "BiGRU acierta", "BiGRU falla"), ("Soft voting acierta", "121", "3"), ("Soft voting falla", "7", "19")]
tbl = s.shapes.add_table(3, 3, Inches(0.7), Inches(2.0), Inches(5.6), Inches(1.8)).table
for ri, row in enumerate(rows):
    for ci, val in enumerate(row):
        c = tbl.cell(ri, ci)
        c.text = val
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        if p.runs:
            p.runs[0].font.size = Pt(18)
            p.runs[0].font.name = FONT
            p.runs[0].font.bold = ri == 0 or ci == 0
            p.runs[0].font.color.rgb = WHITE if ri == 0 else INK
        c.fill.solid()
        c.fill.fore_color.rgb = INK if ri == 0 else (YELLOW if (ri, ci) in ((1, 2), (2, 1)) else LIGHT)
text(s, Inches(0.7), Inches(4.1), Inches(5.6), Inches(2.7),
     ["Solo discrepan en 10 canciones:",
      "• Corrige 7 (p. ej., reggae.00080)",
      "• Empeora 3 (p. ej., rock.00060)",
      "**19 de los 22 errores los comparten: la dificultad está en las canciones"], size=17)
picture(s, os.path.join(FIG, "probabilidad_por_segmento.png"), Inches(6.7), Inches(1.25), h=Inches(5.65))

# 11 --------------------------------------------------------------- Errors
s = slide("Análisis de errores", 11,
          "LUIS PABLO (≈1 min). Classical y metal son los más fáciles; rock el más difícil, se confunde con country, "
          "disco, metal y blues. Los errores más seguros, hiphop.00031 como pop y jazz.00000 como classical, coinciden "
          "con los defectos documentados de GTZAN (Sturm, 2013).",
          kicker="Rock es el género más difícil (F1 0.69); varios errores vienen de los datos")
picture(s, os.path.join(FIG, "confusion_softvoting_bigru.png"), Inches(0.25), Inches(1.75), w=Inches(8.7))
text(s, Inches(9.1), Inches(1.9), Inches(4.0), Inches(4.9),
     ["**Errores más seguros",
      "• hiphop.00031 → pop (99 %)",
      "• jazz.00000 → classical (99 %)",
      "• rock.00071 → disco (92 %)",
      "Coinciden con defectos conocidos de GTZAN: etiquetas dudosas y repeticiones (Sturm, 2013)",
      "**Por género (F1)",
      "• classical y metal: 0.93",
      "• rock: 0.69"], size=16)

# 12 --------------------------------------------------------------- Model extensions
s = slide("Mejoras al modelo: ajuste fino y FMA", 12,
          "DIEGO (≈1:15). Probamos dos mejoras. Primero, ajustar las dos últimas capas de YAMNet: empató con el "
          "congelado, 86.7 contra 86.4 %, con p = 0.727, y sobreajusta desde las primeras épocas; con 699 canciones "
          "no alcanza para mover 1.6 millones de pesos. Segundo, FMA: 8,000 canciones y 2,309 artistas, separando por "
          "artista. Los modelos quedan en 63-64 % en ocho géneros y otra vez la BiGRU no supera al promedio. "
          "Separar por artista contra por canción casi no cambió el resultado, pero probamos una sola partición de "
          "cada tipo, así que no podemos afirmar que el efecto no exista.",
          kicker="Ninguna mejoró al modelo, y las dos confirman la conclusión principal")
box(s, Inches(0.7), Inches(1.9), Inches(5.9), Inches(4.85), fill=WHITE, line=BLUE)
text(s, Inches(0.95), Inches(2.05), Inches(5.4), Inches(4.6),
     ["**1. Ajustar las 2 últimas capas de YAMNet",
      "• Congelado: 86.44 % ± 0.63",
      "• Ajustado: 86.67 % ± 0.94 (McNemar p = 0.727)",
      "• BiGRU: 85.47 % → 86.13 % ± 1.36",
      "• Sobreajusta: train 75 → 87 %, validación 72-73 %",
      "**Con 699 canciones no alcanza para ajustar 1.6 M de pesos"], size=16, color=INK)
picture(s, os.path.join(FIG, "ajuste_fino_curvas.png"), Inches(0.9), Inches(4.85), w=Inches(5.5))
picture(s, os.path.join(FIG, "fma_artista_vs_pista.png"), Inches(6.85), Inches(1.9), w=Inches(6.1))
text(s, Inches(6.85), Inches(4.45), Inches(6.1), Inches(2.4),
     ["**2. FMA small: 8,000 pistas, 2,309 artistas, 8 géneros",
      "• Por artista: 62.8-64.1 % (azar 12.5 %); la BiGRU no supera al promedio",
      "• Por artista vs. por pista: −1.0 a +0.9 puntos, sin inflación clara (una partición de cada tipo)",
      "• Pop es el género más difícil (F1 0.34)"], size=15, color=INK)

# 13 --------------------------------------------------------------- Product extensions
s = slide("Mejoras al producto: canción completa y versión móvil", 13,
          "LUIS PABLO (≈1:15). La app ahora analiza toda la canción en ventanas de 30 s, como vimos en la demo. Y la "
          "llevamos al celular: exportamos los tres modelos a ONNX y corren dentro del navegador, sin servidor. La "
          "versión float32 da exactamente el 85.33 % del modelo original. Cuantizando solo los pesos a INT8 baja de "
          "14.7 a 3.8 MB con la misma exactitud. Cuantizar también las activaciones la destruye: 50.7 %, porque 77 % "
          "de las activaciones de YAMNet son cero. En un iPhone procesa 30 s de audio en unos 360 ms con las dos "
          "versiones. Pueden abrirla en su celular con la liga.",
          kicker="diegomr18059.github.io/aa3-clasificacion-genero-musical · la canción no sale del teléfono")
picture(s, os.path.join(FIG, "movil_resultados.png"), Inches(0.6), Inches(1.75), h=Inches(5.15))
stat(s, Inches(2.9), Inches(1.95), Inches(3.2), "3.8 MB", "pesos INT8 (antes 14.7 MB):\n4 veces menos descarga", BLUE)
stat(s, Inches(6.3), Inches(1.95), Inches(3.2), "86.0 %", "exactitud INT8 (float32:\n85.3 %), mismas 150 canciones", GREEN)
stat(s, Inches(9.7), Inches(1.95), Inches(3.2), "50.7 %", "si también se cuantizan\nlas activaciones", ACCENT)
text(s, Inches(2.9), Inches(4.1), Inches(10.0), Inches(2.8),
     ["**Cómo funciona",
      "• YAMNet, BiGRU y red densa exportadas a ONNX y verificadas contra Keras (diferencia ≤ 7 × 10⁻⁶)",
      "• onnxruntime-web en el navegador; log-Mel calculado en JavaScript, igual que YAMNet",
      "• En un iPhone (Safari): 30 s de audio en ≈360 ms con las dos versiones; INT8 pesa 4 veces menos",
      "• Canción completa: ventanas de 30 s promediadas por duración; con 30 s da lo mismo que antes"], size=16)

# 14 --------------------------------------------------------------- Limits & ethics
s = slide("Limitaciones, riesgos y ética", 14,
          "FRANCISCO (≈1 min). GTZAN es pequeño, occidental y viejo: no hay música regional mexicana ni reguetón, y el "
          "modelo les pondría una etiqueta equivocada con confianza. Por eso es una sugerencia con una persona que "
          "confirma. No debe decidir regalías, promoción de artistas ni retiro de contenido.",
          kicker="Una sugerencia para catalogar, no una decisión automática")
cols = [
    ("Datos", "999 pistas, occidentales, antes de 2002.\nSin música regional mexicana, reguetón ni "
              "cumbia. Etiquetas dudosas.", ACCENT),
    ("Evaluación", "Prueba de 150 canciones: solo detecta diferencias grandes. FMA con una partición de cada tipo. "
                   "Canción completa sin datos etiquetados para medirla.", BLUE),
    ("Uso responsable", "Una persona confirma. No usarlo solo para regalías, promoción o retiro de contenido. "
                        "No redistribuir audio.", GREEN),
]
for i, (t, b, col) in enumerate(cols):
    x = Inches(0.7 + i * 4.1)
    box(s, x, Inches(2.0), Inches(3.8), Inches(4.4), fill=WHITE, line=col)
    text(s, x + Inches(0.25), Inches(2.2), Inches(3.3), Inches(0.6), t, size=24, color=col, bold=True)
    text(s, x + Inches(0.25), Inches(3.0), Inches(3.3), Inches(3.3), b, size=17)

# 15 --------------------------------------------------------------- Conclusions
s = slide("Conclusiones y siguiente paso", 15,
          "FRANCISCO (≈1 min). Cuatro ideas: la representación importa más que el clasificador; leer en orden no "
          "ayudó, ni en GTZAN ni en FMA; ajustar YAMNet tampoco, porque faltan datos; y el sistema ya funciona con "
          "canciones completas y en el celular, con 3.8 MB. Lo que sigue: géneros latinoamericanos y multietiqueta, "
          "ajustar YAMNet con FMA y una versión INT8 que además sea más rápida.",
          kicker="La representación importa más que el clasificador")
text(s, Inches(0.7), Inches(1.9), Inches(6.4), Inches(5.0),
     ["**Conclusiones",
      "1. Extractor de audio > extractor de imágenes: +8 puntos",
      "2. BiGRU: 85.5 %, igual que las líneas base sin orden (p = 0.344), pero más estable; en FMA tampoco gana",
      "3. Ajustar YAMNet no mejora con 699 canciones (p = 0.727)",
      "4. Canción completa y versión móvil INT8: 3.8 MB, 86.0 %",
      "5. Cifras sin fuga: no comparables directamente con la literatura"], size=17)
text(s, Inches(7.3), Inches(1.9), Inches(5.6), Inches(5.0),
     ["**Siguiente paso",
      "• Géneros latinoamericanos (regional mexicano, reguetón, cumbia) y multietiqueta",
      "• Ajustar YAMNet con FMA (8 veces más datos)",
      "• Varias particiones por artista",
      "• INT8 más rápida: entrenamiento consciente de la cuantización"], size=17)

# 16 --------------------------------------------------------------- Thanks
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
bg.fill.solid(); bg.fill.fore_color.rgb = INK; bg.line.fill.background()
text(s, Inches(0.9), Inches(2.2), Inches(11.5), Inches(1.2), "¡Gracias! ¿Preguntas?", size=48, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.6), Inches(11.5), Inches(1.6),
     ["github.com/DIEGOMR18059/aa3-clasificacion-genero-musical",
      "Francisco Marín Castillo · Diego Mares Rodríguez · Luis Pablo López Iracheta"], size=20,
     color=RGBColor(0xD9, 0xE2, 0xEA))
s.notes_slide.notes_text_frame.text = (
    "TODOS. Preguntas probables: ¿por qué no superan a la literatura? (fuga y protocolo); ¿por qué GRU y no LSTM? "
    "(menos parámetros con 699 canciones); ¿por qué YAMNet congelado? (no vio GTZAN, evita sobreajuste); ¿qué pasa "
    "con géneros que no están? (los asigna a uno de los 10: por eso la persona confirma).")

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
