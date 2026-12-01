"""Generate the one-page infographic (Annex A of the report).

Usage: python figuras/generar_infografia.py  ->  figuras/infografia.png and figuras/infografia.pdf
"""
import os

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = os.path.dirname(os.path.abspath(__file__))

INK = "#1F2A33"
MUTED = "#5B6770"
ACCENT = "#C2410C"      # orange
BLUE = "#1D4ED8"
GREEN = "#15803D"
PANEL = "#F4F6F8"
EDGE = "#CBD2D9"

fig = plt.figure(figsize=(8.5, 11), dpi=220)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 8.5)
ax.set_ylim(0, 11)
ax.axis("off")


def panel(x, y, w, h, color=PANEL, edge=EDGE, lw=1.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                fc=color, ec=edge, lw=lw))


def label(x, y, text, color=ACCENT):
    ax.text(x, y, text.upper(), fontsize=8.5, weight="bold", color=color, va="top")


# ---------- Header ----------
ax.add_patch(FancyBboxPatch((0, 9.75), 8.5, 1.25, boxstyle="square,pad=0", fc=INK, ec="none"))
ax.text(0.45, 10.62, "¿Qué género es esta canción?", fontsize=22, weight="bold", color="white", va="center")
ax.text(0.45, 10.12, "Clasificación automática de género musical con YAMNet + BiGRU",
        fontsize=11.5, color="#D9E2EA", va="center")

# ---------- Problem / Solution ----------
panel(0.35, 7.4, 3.8, 2.1)
label(0.6, 9.3, "El problema")
ax.text(0.6, 8.95, "≈99,000", fontsize=26, weight="bold", color=INK, va="top")
ax.text(0.6, 8.3, "pistas nuevas se suben cada día a las\nplataformas de streaming (Luminate, 2025).\n"
        "Etiquetar su género a mano es lento,\ncaro e inconsistente.", fontsize=9, color=MUTED, va="top",
        linespacing=1.35)

panel(4.35, 7.4, 3.8, 2.1)
label(4.6, 9.3, "La solución")
ax.text(4.6, 9.0, "Un clasificador que escucha la canción\ny sugiere su género entre 10 clases:",
        fontsize=9.5, color=INK, va="top", linespacing=1.35)
ax.text(4.6, 8.45, "blues · classical · country · disco · hiphop\njazz · metal · pop · reggae · rock",
        fontsize=9, color=BLUE, va="top", linespacing=1.4, weight="bold")
ax.text(4.6, 7.95, "Aplicación web (Gradio): subes un audio y ves\nel top-3 y cómo cambia el género en el tiempo.",
        fontsize=8.3, color=MUTED, va="top", linespacing=1.3)

# ---------- How it works ----------
label(0.45, 7.15, "Cómo funciona")
steps = [
    ("Audio", "wav / mp3\nventanas de 30 s", "#E8EEF7"),
    ("YAMNet", "red preentrenada\nen 2 M de sonidos\n(congelada)", "#FDEBD3"),
    ("10 segmentos", "un vector de\n1,024 números\npor cada 3 s", "#E8EEF7"),
    ("BiGRU", "lee la secuencia\nen ambos sentidos\n(entrenada)", "#DCF0E3"),
    ("Género", "top-3 con su\nprobabilidad", "#F3E5F5"),
]
bw, gap, x0, y0, bh = 1.36, 0.2, 0.42, 5.7, 1.2
for i, (t, b, c) in enumerate(steps):
    x = x0 + i * (bw + gap)
    ax.add_patch(FancyBboxPatch((x, y0), bw, bh, boxstyle="round,pad=0,rounding_size=0.1", fc=c, ec="#37474F",
                                lw=1.1))
    ax.text(x + bw / 2, y0 + bh - 0.18, t, ha="center", va="top", fontsize=10, weight="bold", color=INK)
    ax.text(x + bw / 2, y0 + bh - 0.5, b, ha="center", va="top", fontsize=7.6, color=MUTED, linespacing=1.3)
    if i < len(steps) - 1:
        ax.add_patch(FancyArrowPatch((x + bw + 0.02, y0 + bh / 2), (x + bw + gap - 0.02, y0 + bh / 2),
                                     arrowstyle="-|>", mutation_scale=12, lw=1.4, color="#37474F"))
ax.text(4.25, 5.5, "Entrenado y evaluado con GTZAN: 999 canciones de 30 s, ≈100 por género. "
        "Las canciones de prueba nunca se usaron para entrenar.", ha="center", fontsize=7.8, color=MUTED,
        style="italic")

# ---------- Key results ----------
label(0.45, 5.15, "Resultados clave (150 canciones que el modelo nunca vio)")
cards = [
    ("85.5 %", "de exactitud por canción\n(F1-macro 85.6 %, media\nde 5 entrenamientos)", GREEN),
    ("+8 pts", "frente al mejor modelo\nbasado en fotos (VGG16:\n77.3 %): usar una red de\naudio fue la clave", BLUE),
    ("207 mil", "parámetros entrenables:\nbasta una red pequeña\nsobre YAMNet, que se\nusa sin reentrenar", ACCENT),
    ("p = 0.34", "leer el orden de los\nsegmentos no superó a\npromediarlos: el timbre\npesa más que la estructura", INK),
]
cw, cg, cy, ch = 1.8175, 0.13, 3.2, 1.7
for i, (big, small, col) in enumerate(cards):
    x = 0.42 + i * (cw + cg)
    panel(x, cy, cw, ch, color="white", edge=col, lw=1.6)
    ax.text(x + cw / 2, cy + ch - 0.18, big, ha="center", va="top", fontsize=20, weight="bold", color=col)
    ax.text(x + cw / 2, cy + ch - 0.7, small, ha="center", va="top", fontsize=7.7, color=MUTED, linespacing=1.3)

# ---------- Who benefits / limits ----------
panel(0.35, 1.0, 3.8, 1.95)
label(0.6, 2.75, "¿A quién le sirve?")
ax.text(0.6, 2.42, "• Estaciones de radio y sellos independientes\n• Archivos y bibliotecas sonoras\n"
        "• Plataformas que reciben música de artistas\n   independientes y necesitan catalogarla",
        fontsize=8.6, color=INK, va="top", linespacing=1.45)

panel(4.35, 1.0, 3.8, 1.95)
label(4.6, 2.75, "Úsese con cuidado")
ax.text(4.6, 2.42, "• Sugiere etiquetas; una persona confirma\n• GTZAN es pequeño y de música occidental\n"
        "   anterior a 2002 (p. ej., no incluye música\n   regional mexicana)\n• Rock es el género más difícil (F1 0.69)",
        fontsize=8.3, color=INK, va="top", linespacing=1.4)

# ---------- Footer ----------
ax.plot([0.35, 8.15], [0.72, 0.72], color=EDGE, lw=1)
ax.text(0.35, 0.5, "Equipo: Francisco Marín Castillo · Diego Mares Rodríguez · Luis Pablo López Iracheta",
        fontsize=8.6, color=INK, weight="bold", va="center")
ax.text(0.35, 0.25, "IN1042 Aprendizaje Automático III · Universidad Iberoamericana León · Otoño 2026 · "
        "github.com/DIEGOMR18059/aa3-clasificacion-genero-musical", fontsize=7.2, color=MUTED, va="center")

fig.savefig(os.path.join(OUT, "infografia.png"), facecolor="white")
fig.savefig(os.path.join(OUT, "infografia.pdf"), facecolor="white")
print("ok")
