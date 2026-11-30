"""Demo app: music genre classifier (YAMNet + BiGRU, trained on GTZAN).

Usage:
    pip install -r requirements.txt
    python app.py              # opens http://127.0.0.1:7860
    python app.py --share      # also creates a temporary public link

The app looks for these files in ./modelos (or in the folder named by the
MODELOS_DIR environment variable):
    yamnet_bigru.keras, yamnet_densa_segmento.keras, config_demo.json
They are produced by section 7 of notebooks/02_yamnet_bigru.ipynb.

Pipeline (the same as the notebook):
    audio -> mono 16 kHz -> YAMNet (frozen) -> 1024-d embeddings every 0.48 s
    -> average over consecutive 3 s segments -> BiGRU -> genre.

Two modes:
    * Full song (default): the song is split into consecutive 30 s windows
      (10 segments, the length the BiGRU was trained on). The BiGRU classifies
      each window and the song probability is the average of the windows,
      weighted by how many segments each one has.
    * Central 30 s: the original behaviour, a single window from the middle.
The plot uses the per-segment dense network to show how the probability
changes over the course of the song.
"""

import argparse
import inspect
import json
import os

import gradio as gr
import keras
import librosa
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tensorflow_hub as hub

MODELOS_DIR = os.environ.get(
    "MODELOS_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelos")
)
YAMNET_URL = "https://tfhub.dev/google/yamnet/1"

with open(os.path.join(MODELOS_DIR, "config_demo.json"), encoding="utf-8") as f:
    cfg = json.load(f)
GENRES = cfg["GENRES"]
SR = cfg["SR_YAMNET"]
HOP = cfg["HOP_YAMNET"]
SEG_DUR = cfg["SEG_DUR"]
MAX_SEG = cfg["MAX_SEG"]
EMB_DIM = cfg["EMB_DIM"]
DURACION = MAX_SEG * SEG_DUR  # 30 s, the same length the model saw during training
MAX_MINUTOS = 15  # full-song mode analyses at most the first 15 minutes
MIN_SEG_VENTANA = 3  # a final window shorter than 9 s is dropped (unless it is the only one)
SUAVIZADO = 3  # the plot's curves are a moving average over 3 segments (9 s)

# Colours shared by the page and the plot (same palette as the team's exam page)
TEMA = {"fondo": "#070B14", "panel": "#0E1524", "panel2": "#131C2F", "monitor": "#050810", "borde": "#1F2A42",
        "texto": "#E8EEF8", "tenue": "#8A97B1", "acento": "#17BEBB", "alerta": "#E4572E"}
COLOR_GENERO = {"blues": "#4EA8DE", "classical": "#C3B1E1", "country": "#F2C14E", "disco": "#F78FB3",
                "hiphop": "#FF9F1C", "jazz": "#A3E635", "metal": "#E4572E", "pop": "#17BEBB",
                "reggae": "#2DD4BF", "rock": "#8B5CF6"}

print("Loading YAMNet and the trained models...")
yamnet = hub.load(YAMNET_URL)
bigru = keras.models.load_model(os.path.join(MODELOS_DIR, "yamnet_bigru.keras"))
densa = keras.models.load_model(os.path.join(MODELOS_DIR, "yamnet_densa_segmento.keras"))
print("Ready. Genres:", GENRES)


def cargar_audio(ruta, completa):
    """Load the whole song (up to MAX_MINUTOS) or only its central 30 s."""
    total = librosa.get_duration(path=ruta)
    if completa:
        inicio, duracion = 0.0, min(total, MAX_MINUTOS * 60)
    else:
        inicio, duracion = max(0.0, (total - DURACION) / 2), DURACION
    wav, _ = librosa.load(ruta, sr=SR, mono=True, offset=inicio, duration=duracion)
    return wav.astype(np.float32), inicio, total


def segmentos(wav):
    """YAMNet embeddings -> (n_segments, 1024): average of the frames in each consecutive 3 s segment."""
    _, emb, _ = yamnet(wav)
    emb = emb.numpy()
    seg_id = (np.arange(len(emb)) * HOP // SEG_DUR).astype(int)
    return np.stack([emb[seg_id == s].mean(axis=0) for s in range(int(seg_id.max()) + 1)])


def ventanas(segs):
    """Split the segments into non-overlapping windows of MAX_SEG segments, zero-padded to (MAX_SEG, 1024).
    Returns the batch of windows, the index of each window's first segment and its number of real segments."""
    X, inicios, largos = [], [], []
    for i in range(0, len(segs), MAX_SEG):
        w = segs[i:i + MAX_SEG]
        if len(w) < MIN_SEG_VENTANA and X:
            break
        x = np.zeros((MAX_SEG, EMB_DIM), dtype=np.float32)
        x[:len(w)] = w
        X.append(x); inicios.append(i); largos.append(len(w))
    return np.stack(X), np.array(inicios), np.array(largos)


def suavizar(p, k=None):
    """Centred moving average over k segments of each column of p (shorter windows at the edges)."""
    k = k or SUAVIZADO
    if len(p) < k:
        return p
    nucleo = np.ones(k)
    suma = np.apply_along_axis(lambda c: np.convolve(c, nucleo, mode="same"), 0, p)
    cuenta = np.convolve(np.ones(len(p)), nucleo, mode="same")[:, None]
    return suma / cuenta


def mmss(segundos):
    return f"{int(segundos // 60)}:{int(segundos % 60):02d}"


def predecir(ruta, completa=True):
    if ruta is None:
        return {}, None, None
    wav, inicio, total = cargar_audio(ruta, completa)
    if len(wav) < SR:  # YAMNet needs at least ~1 s of audio
        raise gr.Error("El audio es demasiado corto; usa al menos unos segundos.")
    segs = segmentos(wav)
    if not completa:
        segs = segs[:MAX_SEG]  # same as the notebook: frames past 30 s go into the last segment's slot
    X, ini_v, n_v = ventanas(segs)

    p_vent = bigru.predict(X, verbose=0)  # (windows, 10)
    p_gru = (p_vent * n_v[:, None]).sum(axis=0) / n_v.sum()
    p_seg = densa.predict(segs, verbose=0)  # (segments, 10)

    # Plot the song's top 3 genres plus any genre that wins a window, so the table and the plot agree
    graficar = list(np.argsort(p_gru)[::-1][:3])
    graficar += [g for g in dict.fromkeys(p_vent.argmax(axis=1)) if g not in graficar]
    t = inicio + np.arange(len(segs)) * SEG_DUR + SEG_DUR / 2
    fin = inicio + len(segs) * SEG_DUR
    fig, (ax_f, ax) = plt.subplots(2, 1, figsize=(10, 4.4), sharex=True,
                                   gridspec_kw={"height_ratios": [1, 7], "hspace": 0.08})
    fig.patch.set_facecolor(TEMA["panel"])

    # Top strip: the genre the BiGRU gives each 30 s window (the same as the table)
    for i, n, p in zip(ini_v, n_v, p_vent):
        x0, ancho, g = inicio + i * SEG_DUR, n * SEG_DUR, GENRES[p.argmax()]
        ax_f.barh(0, ancho, left=x0, height=1, color=COLOR_GENERO[g], edgecolor=TEMA["panel"], linewidth=2)
        if ancho / (fin - inicio) >= 0.07:  # only label blocks wide enough for the text
            ax_f.text(x0 + ancho / 2, 0, g, ha="center", va="center", fontsize=8.5,
                      fontweight="bold", color=TEMA["fondo"])
    ax_f.set_ylim(-0.5, 0.5)
    ax_f.set_yticks([])
    ax_f.set_ylabel("BiGRU", rotation=0, ha="right", va="center", fontsize=8.5, color=TEMA["tenue"])
    ax_f.tick_params(bottom=False)
    for borde in ax_f.spines.values():
        borde.set_visible(False)
    ax_f.set_facecolor(TEMA["panel"])

    # Curves: per-segment probability of the dense network, smoothed with a 9 s moving average
    ax.set_facecolor(TEMA["monitor"])
    p_suave = suavizar(p_seg)
    for g in graficar:
        ax.plot(t, p_suave[:, g], marker="o" if len(segs) <= 40 else None, markersize=4, linewidth=2,
                color=COLOR_GENERO[GENRES[g]], label=GENRES[g])  # fixed colour per genre
    for i in ini_v[1:]:
        ax.axvline(inicio + i * SEG_DUR, color=TEMA["tenue"], alpha=0.45, linestyle=":", linewidth=1)
    ax.set_ylim(0, 1)
    ax.set_xlim(inicio, fin)
    ax.set_xlabel("Tiempo en la canción (s)", color=TEMA["tenue"])
    ax.set_ylabel(f"Probabilidad (media {SUAVIZADO * SEG_DUR:.0f} s)", color=TEMA["tenue"])
    ax.tick_params(colors=TEMA["tenue"], labelsize=9)
    for borde in ax.spines.values():
        borde.set_color(TEMA["borde"])
    ax.grid(color=TEMA["acento"], alpha=0.12)
    leyenda = ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=9, frameon=False)
    for texto in leyenda.get_texts():
        texto.set_color(TEMA["texto"])
    # Fixed margins (tight_layout does not apply to this two-row layout); room on the right for the legend
    fig.subplots_adjust(left=0.08, right=0.86, bottom=0.13, top=0.97, hspace=0.08)

    tabla = [[f"{mmss(inicio + i * SEG_DUR)}-{mmss(min(inicio + (i + n) * SEG_DUR, inicio + len(wav) / SR))}",
              GENRES[p.argmax()], f"{p.max():.0%}"] for i, n, p in zip(ini_v, n_v, p_vent)]
    if completa and total > MAX_MINUTOS * 60:
        gr.Warning(f"Se analizaron los primeros {MAX_MINUTOS} min de {mmss(total)}.")
    return {GENRES[i]: float(p_gru[i]) for i in range(len(GENRES))}, fig, tabla


# ---------------------------------------------------------------------------
# Interface: dark theme shared with the team's exam page (navy, teal and coral)
# ---------------------------------------------------------------------------
N_PARAMS_BIGRU = bigru.count_params()
BARRAS = "".join(f'<i style="--d:{(i * 37) % 100 / 100:.2f}s;--h:{30 + (i * 53) % 70}%"></i>' for i in range(48))

ENCABEZADO = f"""
<header class="cabecera">
  <div class="marca">
    <span class="logo" aria-hidden="true">
      <svg viewBox="0 0 24 24"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>
    </span>
    <span class="marca-txt">GéneroMusical<small>YAMNet + BiGRU</small></span>
    <span class="pildora"><span class="punto"></span>corre en local</span>
  </div>
  <div class="ecualizador" aria-hidden="true">{BARRAS}</div>
  <p class="etq">IN1042 · Aprendizaje Automático III · Equipo LuisFranMares</p>
  <h1>¿Qué género es esta canción?</h1>
  <p class="sub">Sube una canción: <b>YAMNet</b> la escucha cada 0.48 s, una <b>BiGRU</b> clasifica cada
  ventana de 30 s y se promedian para dar el género. También ves cómo cambia a lo largo de la canción.</p>
  <dl class="cifras">
    <div><dt>Géneros</dt><dd>{len(GENRES)}</dd></div>
    <div><dt>Exactitud GTZAN</dt><dd>85.5<span> %</span></dd></div>
    <div><dt>Ventana</dt><dd>{int(DURACION)}<span> s</span></dd></div>
  </dl>
</header>
"""


def titulo(paso, texto, ayuda=""):
    extra = f'<p class="ayuda">{ayuda}</p>' if ayuda else ""
    return f'<div class="tarjeta-tit"><span class="paso">{paso}</span><h2>{texto}</h2></div>{extra}'


PIE = f"""
<footer class="aviso">
  <p><b>Uso responsable:</b> el modelo se entrenó con GTZAN (999 pistas de 30 s, música occidental anterior a 2002)
  y solo conoce 10 géneros: {", ".join(GENRES)}. Tómalo como una sugerencia para catalogar, no como una etiqueta definitiva.</p>
  <p class="nota">BiGRU: {N_PARAMS_BIGRU:,} parámetros · YAMNet congelado (AudioSet) · se analizan hasta {MAX_MINUTOS} min</p>
</footer>
"""

CSS = """
:root, .dark {
  --fondo: #070B14; --panel: #0E1524; --panel2: #131C2F; --borde: #1F2A42;
  --texto: #E8EEF8; --tenue: #8A97B1; --acento: #17BEBB; --alerta: #E4572E;
  --acento-suave: rgba(23, 190, 187, .14); --alerta-suave: rgba(228, 87, 46, .16);
  --sans: "Space Grotesk", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, Menlo, Consolas, monospace;
}
body, .gradio-container {
  background:
    radial-gradient(120% 60% at 100% 0%, rgba(23, 190, 187, .10), transparent 60%),
    radial-gradient(80% 40% at 0% 100%, rgba(228, 87, 46, .06), transparent 60%),
    var(--fondo) !important;
  background-attachment: fixed !important;
}
.gradio-container { max-width: 960px !important; margin: 0 auto !important; font-family: var(--sans) !important; }

/* Cabecera */
.cabecera { padding: 8px 2px 6px; color: var(--texto); }
.marca { display: flex; align-items: center; gap: 10px; }
.logo { width: 38px; height: 38px; border-radius: 11px; display: grid; place-items: center;
  background: var(--acento-suave); border: 1px solid rgba(23, 190, 187, .35); }
.logo svg { width: 20px; height: 20px; fill: none; stroke: var(--acento); stroke-width: 2.2;
  stroke-linecap: round; stroke-linejoin: round; animation: latir 1.6s ease-in-out infinite; }
.marca-txt { font-weight: 700; font-size: 17px; letter-spacing: -.01em; line-height: 1; }
.marca-txt small { display: block; font-family: var(--mono); font-weight: 500; font-size: 10px; letter-spacing: .14em;
  text-transform: uppercase; color: var(--tenue); margin-top: 4px; }
.pildora { margin-left: auto; display: inline-flex; align-items: center; gap: 7px; font-family: var(--mono);
  font-size: 10.5px; letter-spacing: .06em; text-transform: uppercase; color: var(--acento); padding: 6px 10px;
  border-radius: 999px; background: var(--acento-suave); border: 1px solid rgba(23, 190, 187, .3); white-space: nowrap; }
.punto { width: 7px; height: 7px; border-radius: 50%; background: var(--acento); animation: onda 1.8s infinite; }
.ecualizador { display: flex; align-items: flex-end; gap: 3px; height: 46px; margin: 18px 0 14px; }
.ecualizador i { flex: 1; height: var(--h); border-radius: 2px 2px 0 0; transform-origin: bottom;
  background: linear-gradient(180deg, var(--acento), rgba(23, 190, 187, .25));
  box-shadow: 0 0 8px rgba(23, 190, 187, .35); animation: barra 1.2s ease-in-out var(--d) infinite alternate; }
.etq { font-family: var(--mono); font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--tenue); margin: 0 0 8px; }
.cabecera h1 { font-size: clamp(30px, 6vw, 44px); line-height: 1.04; letter-spacing: -.035em; margin: 0 0 12px;
  font-weight: 700; color: var(--texto); }
.sub { color: var(--tenue); font-size: 15px; line-height: 1.55; margin: 0; max-width: 720px; }
.sub b { color: var(--texto); font-weight: 600; }
.cifras { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 20px 0 0; }
.cifras div { background: var(--panel); border: 1px solid var(--borde); border-radius: 14px; padding: 11px 12px 12px; }
.cifras dt { font-family: var(--mono); font-size: 9.5px; letter-spacing: .08em; text-transform: uppercase;
  color: var(--tenue); margin-bottom: 6px; }
.cifras dd { margin: 0; font-family: var(--mono); font-weight: 700; font-size: 22px; color: var(--texto); }
.cifras dd span { font-size: 11px; font-weight: 500; color: var(--tenue); }

/* Tarjetas */
.tarjeta { background: linear-gradient(180deg, var(--panel2), var(--panel)) !important;
  border: 1px solid var(--borde) !important; border-radius: 18px !important; padding: 16px !important; }
.tarjeta-tit { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
.paso { font-family: var(--mono); font-size: 11px; font-weight: 700; color: var(--fondo); background: var(--acento);
  border-radius: 7px; padding: 4px 7px; letter-spacing: .04em; }
.tarjeta-tit h2 { font-size: 17px; font-weight: 600; letter-spacing: -.01em; margin: 0; color: var(--texto); }
.ayuda { color: var(--tenue); font-size: 14px; line-height: 1.5; margin: 6px 0 0; }
#analizar { min-height: 48px; font-weight: 600; font-size: 15px; box-shadow: 0 6px 20px -8px rgba(23, 190, 187, .7); }

/* Pie */
.aviso { border-radius: 18px; padding: 14px 16px; background: var(--alerta-suave); border: 1px solid rgba(228, 87, 46, .3);
  font-size: 14px; line-height: 1.5; color: var(--texto); }
.aviso p { margin: 0; }
.aviso b { color: #FF9C7E; }
.nota { font-family: var(--mono); font-size: 11px; color: var(--tenue); margin-top: 8px !important; }

@keyframes latir { 0%, 100% { transform: scale(1); } 20% { transform: scale(1.15); } 40% { transform: scale(.97); } }
@keyframes onda { 0% { box-shadow: 0 0 0 0 rgba(23, 190, 187, .6); } 70% { box-shadow: 0 0 0 8px rgba(23, 190, 187, 0); } 100% { box-shadow: 0 0 0 0 rgba(23, 190, 187, 0); } }
@keyframes barra { from { transform: scaleY(.25); } to { transform: scaleY(1); } }
@media (prefers-reduced-motion: reduce) { .logo svg, .punto, .ecualizador i { animation: none; } }
@media (max-width: 480px) { .cifras dd { font-size: 18px; } .pildora { display: none; } }
"""

FUENTES = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700'
    '&family=Space+Grotesk:wght@500;600;700&display=swap">'
)

# Always dark, whatever the browser's preference
FORZAR_OSCURO = "() => { document.body.classList.add('dark'); }"

_oscuro = dict(
    body_background_fill=TEMA["fondo"], body_text_color=TEMA["texto"], body_text_color_subdued=TEMA["tenue"],
    background_fill_primary=TEMA["panel"], background_fill_secondary=TEMA["monitor"],
    block_background_fill=TEMA["panel"], block_border_color=TEMA["borde"], block_label_text_color=TEMA["tenue"],
    block_label_background_fill=TEMA["panel2"], block_title_text_color=TEMA["texto"],
    border_color_primary=TEMA["borde"], input_background_fill=TEMA["monitor"],
    color_accent=TEMA["acento"], color_accent_soft="rgba(23, 190, 187, .14)",
    button_primary_background_fill=TEMA["acento"], button_primary_background_fill_hover="#1fd3cf",
    button_primary_text_color=TEMA["fondo"], checkbox_background_color_selected=TEMA["acento"],
    table_even_background_fill=TEMA["panel"], table_odd_background_fill=TEMA["panel2"],
    table_border_color=TEMA["borde"],
)
TEMA_GRADIO = gr.themes.Base(
    primary_hue=gr.themes.colors.teal,
    neutral_hue=gr.themes.colors.slate,
    font=[gr.themes.GoogleFont("Space Grotesk"), gr.themes.LocalFont("system-ui"), gr.themes.LocalFont("sans-serif")],
    font_mono=[gr.themes.GoogleFont("JetBrains Mono"), gr.themes.LocalFont("ui-monospace"), gr.themes.LocalFont("monospace")],
    radius_size=gr.themes.sizes.radius_lg,
)
# Same values for light and dark mode; only variables that have a *_dark variant get one
_admite = inspect.signature(TEMA_GRADIO.set).parameters
TEMA_GRADIO.set(**_oscuro, **{f"{k}_dark": v for k, v in _oscuro.items() if f"{k}_dark" in _admite})

with gr.Blocks(title="Género musical · YAMNet + BiGRU") as demo:
    gr.HTML(ENCABEZADO, padding=False)

    with gr.Column(elem_classes="tarjeta"):
        gr.HTML(titulo("01", "Sube una canción", "wav o mp3. Tarda unos segundos por cada minuto de audio."))
        audio = gr.Audio(type="filepath", label="Canción", sources=["upload", "microphone"])
        completa = gr.Checkbox(value=True, label="Analizar la canción completa (si se desmarca, solo los 30 s centrales)")
        boton = gr.Button("Analizar canción", variant="primary", elem_id="analizar")

    with gr.Row(equal_height=False):
        with gr.Column(elem_classes="tarjeta", scale=1, min_width=280):
            gr.HTML(titulo("02", "Género de la canción", "Promedio de las ventanas de 30 s, ponderado por su duración."))
            etiqueta = gr.Label(num_top_classes=3, show_label=False)
        with gr.Column(elem_classes="tarjeta", scale=1, min_width=280):
            gr.HTML(titulo("03", "Género por ventana de 30 s"))
            tabla = gr.Dataframe(headers=["Ventana", "Género", "Confianza"], show_label=False,
                                 interactive=False, wrap=True)

    with gr.Column(elem_classes="tarjeta"):
        gr.HTML(titulo("04", "Cómo cambia a lo largo de la canción",
                       "Arriba, el género que la BiGRU da a cada ventana de 30 s. Abajo, la probabilidad de cada "
                       "segmento de 3 s según la red densa, suavizada con un promedio móvil de 9 s. "
                       "Las líneas punteadas separan las ventanas."))
        grafica = gr.Plot(show_label=False)

    gr.HTML(PIE, padding=False)

    boton.click(predecir, inputs=[audio, completa], outputs=[etiqueta, grafica, tabla], api_name="predecir")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Demo of the music genre classifier")
    parser.add_argument("--share", action="store_true", help="create a temporary public Gradio link")
    args = parser.parse_args()
    demo.launch(share=args.share, theme=TEMA_GRADIO, css=CSS, head=FUENTES, js=FORZAR_OSCURO)
