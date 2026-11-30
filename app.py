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
    audio -> mono 16 kHz -> central 30 s -> YAMNet (frozen) -> 1024-d embeddings
    every 0.48 s -> average over 10 segments of 3 s -> BiGRU -> genre.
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

print("Loading YAMNet and the trained models...")
yamnet = hub.load(YAMNET_URL)
bigru = keras.models.load_model(os.path.join(MODELOS_DIR, "yamnet_bigru.keras"))
densa = keras.models.load_model(os.path.join(MODELOS_DIR, "yamnet_densa_segmento.keras"))
print("Ready. Genres:", GENRES)


def cargar_fragmento(ruta):
    """Load the central 30 s of the audio (usually more representative than the intro)."""
    total = librosa.get_duration(path=ruta)
    inicio = max(0.0, (total - DURACION) / 2)
    wav, _ = librosa.load(ruta, sr=SR, mono=True, offset=inicio, duration=DURACION)
    return wav.astype(np.float32), inicio


def secuencia(wav):
    """YAMNet embeddings -> sequence (10, 1024) of per-segment averages; unused steps are zero padding."""
    _, emb, _ = yamnet(wav)
    emb = emb.numpy()
    seg_id = np.minimum((np.arange(len(emb)) * HOP // SEG_DUR).astype(int), MAX_SEG - 1)
    n_seg = int(seg_id.max()) + 1
    seq = np.zeros((MAX_SEG, EMB_DIM), dtype=np.float32)
    for s in range(n_seg):
        seq[s] = emb[seg_id == s].mean(axis=0)
    return seq, n_seg


def predecir(ruta):
    if ruta is None:
        return {}, None
    wav, inicio = cargar_fragmento(ruta)
    if len(wav) < SR:  # YAMNet needs at least ~1 s of audio
        raise gr.Error("El audio es demasiado corto; usa al menos unos segundos.")
    seq, n_seg = secuencia(wav)

    p_gru = bigru.predict(seq[None], verbose=0)[0]
    p_seg = densa.predict(seq[:n_seg], verbose=0)  # (segments, 10)

    top3 = np.argsort(p_gru)[::-1][:3]
    t = inicio + np.arange(n_seg) * SEG_DUR + SEG_DUR / 2
    fig, ax = plt.subplots(figsize=(8, 3.5))
    for g in top3:
        ax.plot(t, p_seg[:, g], marker="o", linewidth=2, label=GENRES[g])
    ax.set_ylim(0, 1)
    ax.set_xlabel("Tiempo en la canción (s)")
    ax.set_ylabel("Probabilidad por segmento")
    ax.set_title("Cómo cambia el género a lo largo del fragmento analizado")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return {GENRES[i]: float(p_gru[i]) for i in range(len(GENRES))}, fig


demo = gr.Interface(
    fn=predecir,
    inputs=gr.Audio(type="filepath", label="Canción (wav o mp3)"),
    outputs=[
        gr.Label(num_top_classes=3, label="Género (BiGRU)"),
        gr.Plot(label="Probabilidad por segmento de 3 s"),
    ],
    title="Clasificador de género musical · YAMNet + BiGRU",
    description=(
        "Proyecto integrador AA3 · IN1042 Aprendizaje Automático III. "
        "Sube un audio: se analizan sus 30 s centrales y se predice uno de 10 géneros "
        "(blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock)."
    ),
    flagging_mode="never",
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Demo of the music genre classifier")
    parser.add_argument("--share", action="store_true", help="create a temporary public Gradio link")
    args = parser.parse_args()
    demo.launch(share=args.share)
