import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import sys
out = sys.argv[1]
fig, ax = plt.subplots(figsize=(16.5, 5.8), dpi=200)
ax.set_xlim(0, 16.5); ax.set_ylim(0, 5.8); ax.axis('off')

C_IN, C_PRE, C_YAM, C_AGG, C_MOD, C_OUT, C_UI = '#E8EEF7', '#E8EEF7', '#FDEBD3', '#E8EEF7', '#DCF0E3', '#F3E5F5', '#EEEEEE'
EDGE = '#37474F'

def box(x, y, w, h, title, body, color, bold_edge=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12',
                       fc=color, ec=EDGE, lw=2.2 if bold_edge else 1.3)
    ax.add_patch(p)
    ax.text(x + w/2, y + h - 0.28, title, ha='center', va='top', fontsize=10, weight='bold', color='#212121')
    ax.text(x + w/2, y + h - 0.72, body, ha='center', va='top', fontsize=8.6, color='#333333', linespacing=1.35)

def arrow(x1, y1, x2, y2, label=None, ly=0.18):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=16, lw=1.6, color=EDGE)
    ax.add_patch(a)
    if label:
        ax.text((x1+x2)/2, (y1+y2)/2 + ly, label, ha='center', va='bottom', fontsize=7.8, color='#455A64', style='italic')

y, h, w = 2.65, 2.15, 2.3
xs = [0.15 + i*(w+0.47) for i in range(6)]
box(xs[0], y, w, h, 'Entrada', 'Archivo de audio\n(wav / mp3)\nde cualquier\nduración', C_IN)
box(xs[1], y, w, h, 'Preprocesamiento', 'Mono, 16 kHz\n(librosa)\ncanción completa\n(hasta 15 min)', C_PRE)
box(xs[2], y, w, h, 'YAMNet (congelado)', 'MobileNet v1\npreentrenada en\nAudioSet (log-Mel 64)\n1 embedding 1,024-d\ncada 0.48 s', C_YAM, True)
box(xs[3], y, w, h, 'Agregación temporal', 'Promedio por\nsegmento de 3 s;\nventanas de 30 s\n→ secuencias\n10 × 1,024', C_AGG)
box(xs[4], y, w, h, 'BiGRU (entrenada)', 'Masking · Dropout 0.3\nDense 128 por paso\nGRU bidireccional\n64 + 64 · Dropout 0.3\nSoftmax 10 · 206,986 par.', C_MOD, True)
box(xs[5], y, w, h, 'Salida', 'Promedio de las\nventanas (ponderado\npor duración):\ntop-3 + género\nde cada ventana', C_OUT)

mid = y + h/2
for i in range(5):
    arrow(xs[i]+w, mid, xs[i+1], mid)


# rama inferior: densa por segmento
bx, by, bw, bh = xs[3]+0.9, 0.25, 2.9, 1.6
box(bx, by, bw, bh, 'Densa por segmento', 'Dense 256 · Softmax 10\nprobabilidad de cada\nsegmento de 3 s', C_MOD)
arrow(xs[3]+w/2, y, xs[3]+w/2+0.5, by+bh)
ux, uw = xs[5], w
box(ux, by, uw, bh, 'Interfaz', 'Gradio (local) o página\nmóvil (ONNX en el\nnavegador): top-3,\ntabla y curva', C_UI)
arrow(bx+bw, by+bh/2, ux, by+bh/2, 'curva temporal', ly=0.08)
arrow(xs[5]+w/2, y, ux+uw/2, by+bh)

ax.text(8.25, 5.65, 'Arquitectura del sistema de clasificación de género musical', ha='center', va='top', fontsize=13, weight='bold')
ax.text(0.2, 0.95, 'Bordes gruesos: módulos principales.\nYAMNet no se reentrena; solo la BiGRU\ny la densa se entrenan con GTZAN.', fontsize=8, color='#546E7A', va='top')
fig.savefig(out, bbox_inches='tight', facecolor='white')
print('ok', out)
