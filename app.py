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
    colores = plt.get_cmap("tab10")
    t = inicio + np.arange(len(segs)) * SEG_DUR + SEG_DUR / 2
    fig, ax = plt.subplots(figsize=(10, 3.8))
    for g in graficar:
        ax.plot(t, p_seg[:, g], marker="o" if len(segs) <= 40 else None, linewidth=2,
                color=colores(g), label=GENRES[g])  # fixed colour per genre
    for i in ini_v[1:]:
        ax.axvline(inicio + i * SEG_DUR, color="gray", linestyle=":", linewidth=1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Tiempo en la canción (s)")
    ax.set_ylabel("Probabilidad por segmento")
    # Right-aligned so Gradio's plot label (top-left corner) does not cover it
    ax.set_title("Cómo cambia el género a lo largo de la canción" if completa
                 else "Cómo cambia el género a lo largo del fragmento analizado", loc="right")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=9)
    fig.tight_layout()

    tabla = [[f"{mmss(inicio + i * SEG_DUR)}-{mmss(min(inicio + (i + n) * SEG_DUR, inicio + len(wav) / SR))}",
              GENRES[p.argmax()], f"{p.max():.0%}"] for i, n, p in zip(ini_v, n_v, p_vent)]
    if completa and total > MAX_MINUTOS * 60:
        gr.Warning(f"Se analizaron los primeros {MAX_MINUTOS} min de {mmss(total)}.")
    return {GENRES[i]: float(p_gru[i]) for i in range(len(GENRES))}, fig, tabla


demo = gr.Interface(
    fn=predecir,
    inputs=[
        gr.Audio(type="filepath", label="Canción (wav o mp3)"),
        gr.Checkbox(value=True, label="Analizar la canción completa (si se desmarca, solo los 30 s centrales)"),
    ],
    outputs=[
        gr.Label(num_top_classes=3, label="Género (BiGRU, promedio de las ventanas de 30 s)"),
        gr.Plot(label="Probabilidad por segmento de 3 s"),
        gr.Dataframe(headers=["Ventana", "Género", "Confianza"], label="Género por ventana de 30 s"),
    ],
    title="Clasificador de género musical · YAMNet + BiGRU",
    description=(
        "Proyecto integrador AA3 · IN1042 Aprendizaje Automático III. "
        "Sube un audio: se divide en ventanas de 30 s, se clasifica cada una y se promedian "
        "para predecir uno de 10 géneros "
        "(blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock)."
    ),
    flagging_mode="never",
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Demo of the music genre classifier")
    parser.add_argument("--share", action="store_true", help="create a temporary public Gradio link")
    args = parser.parse_args()
    demo.launch(share=args.share)
