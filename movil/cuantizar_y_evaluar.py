"""Quantize the ONNX models to INT8 and compare them with float32 on the GTZAN test songs.

    python movil/exportar_onnx.py          # first: float32 models
    python movil/cuantizar_y_evaluar.py    # then: INT8 models + evaluation

Needs:
    * GTZAN (downloaded with kagglehub, as in the notebooks).
    * movil/split_canciones.json: the split of notebooks 02 and 04 (AA3_Proyecto_P2/split_canciones.json
      in Google Drive). It cannot be rebuilt here because glob() returned the files in another order in Colab.

Two INT8 variants are evaluated:
    * "int8" (the one the page uses): weight-only quantization. Every Conv/MatMul/GRU weight is stored
      as int8 with one scale per output channel and dequantized at run time (DequantizeLinear).
      The download is ~4x smaller and activations stay in float32.
    * "int8_completa" (only evaluated, not published): static QDQ quantization of weights *and*
      activations (onnxruntime.quantization.quantize_static), calibrated with training songs.
      It is kept to document why it was not used: YAMNet's activations are very sparse (most are 0
      after ReLU) and 8 bits per layer lose the small values, so the error builds up layer after layer.

The pipeline is the page's one in Python (librosa at 16 kHz, the same log-Mel as docs/audio.js,
30 s windows -> BiGRU), so accuracy here is what the page gets, except for small differences from
the browser's resampler.

Writes docs/modelos/*_int8.onnx, docs/modelos/config.json and movil/resultados_movil.csv.
"""

import json
import os
import time

import librosa
import numpy as np
import onnx
import onnxruntime as ort
import pandas as pd
from onnx import helper, numpy_helper
from onnxruntime.quantization import CalibrationDataReader, QuantFormat, QuantType, quantize_static
from onnxruntime.quantization.shape_inference import quant_pre_process
from sklearn.metrics import accuracy_score, f1_score

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELOS = os.path.join(RAIZ, "docs", "modelos")
CACHE = os.path.join(RAIZ, "movil", "cache")
SPLIT = os.path.join(RAIZ, "movil", "split_canciones.json")
GENEROS = ["blues", "classical", "country", "disco", "hiphop", "jazz", "metal", "pop", "reggae", "rock"]
N_CALIBRACION = 60  # training songs used to calibrate the "int8_completa" variant
MEL = np.fromfile(os.path.join(MODELOS, "mel_257x64.bin"), "<f4").reshape(257, 64)


def ruta_gtzan():
    try:
        import truststore  # uses the Windows certificate store (needed behind some proxies/antivirus)
        truststore.inject_into_ssl()
    except ImportError:
        pass
    import kagglehub
    return os.path.join(kagglehub.dataset_download("andradaolteanu/gtzan-dataset-music-genre-classification"),
                        "Data", "genres_original")


def log_mel(wav):
    """Same computation as docs/audio.js (and YAMNet's features.py)."""
    minimo, salto = 15600, 7680
    n = max(len(wav), minimo)
    extra = int(np.ceil((n - minimo) / salto)) * salto - (n - minimo)
    wav = np.pad(wav.astype(np.float32), (0, n - len(wav) + extra))
    nf = 1 + (len(wav) - 400) // 160
    hann = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(400) / 400)).astype(np.float32)
    marcos = np.lib.stride_tricks.sliding_window_view(wav, 400)[::160][:nf] * hann
    lm = np.log(np.abs(np.fft.rfft(marcos, n=512)).astype(np.float32) @ MEL + 0.001)
    npat = 1 + (nf - 96) // 48
    return np.stack([lm[i * 48:i * 48 + 96] for i in range(npat)]).astype(np.float32)


def segmentos(emb):
    sid = np.arange(len(emb)) * 4 // 25  # = floor(i * 0.48 / 3), exact in integers
    return np.stack([emb[sid == s].mean(axis=0) for s in range(sid.max() + 1)]).astype(np.float32)


def ventanas(segs):
    out = []
    for i in range(0, len(segs), 10):
        w = segs[i:i + 10]
        if len(w) < 3 and out:
            break
        out.append(w)
    return out


# ---------------------------------------------------------------- weight-only INT8 (published)
# input index of the weight and axis of its output channels, per operator
EJE_SALIDA = {"Conv": (1, 0), "MatMul": (1, 1), "GRU": (1, 1)}


def cuantizar_pesos(nombre):
    """Store every Conv/MatMul/GRU weight as int8 (symmetric, one scale per output channel)."""
    modelo = onnx.load(os.path.join(MODELOS, f"{nombre}_float32.onnx"))
    g = modelo.graph
    inits = {i.name: i for i in g.initializer}
    nuevos, nodos_dq = [], []
    for nodo in g.node:
        if nodo.op_type not in EJE_SALIDA:
            continue
        indice, eje = EJE_SALIDA[nodo.op_type]
        nombre_w = nodo.input[indice]
        W = numpy_helper.to_array(inits[nombre_w])
        if nodo.op_type == "GRU":
            # W (2, 3H, in) and R (2, 3H, H): output channels on axis 1; quantize them as (2*3H, ...)
            for k, n in ((1, nodo.input[1]), (2, nodo.input[2])):
                A = numpy_helper.to_array(inits[n])
                plano = A.reshape(-1, A.shape[-1])
                esc = np.abs(plano).max(axis=1) / 127
                esc[esc == 0] = 1
                q = np.round(plano / esc[:, None]).astype(np.int8).reshape(A.shape)
                nuevos += [numpy_helper.from_array(q, f"{n}_q"),
                           numpy_helper.from_array(esc.reshape(A.shape[0], -1)[:, :, None].astype(np.float32), f"{n}_s")]
                # DequantizeLinear with a per-axis scale only takes 1-D scales, so dequantize with Mul instead
                nodos_dq += [helper.make_node("Cast", [f"{n}_q"], [f"{n}_f"], to=onnx.TensorProto.FLOAT),
                             helper.make_node("Mul", [f"{n}_f", f"{n}_s"], [f"{n}_dq"])]
                g.initializer.remove(inits[n])
                nodo.input[k] = f"{n}_dq"
            continue
        ejes = tuple(i for i in range(W.ndim) if i != eje)
        esc = (np.abs(W).max(axis=ejes) / 127).astype(np.float32)
        esc[esc == 0] = 1
        forma = [1] * W.ndim
        forma[eje] = -1
        q = np.round(W / esc.reshape(forma)).astype(np.int8)
        nuevos += [numpy_helper.from_array(q, f"{nombre_w}_q"), numpy_helper.from_array(esc, f"{nombre_w}_s"),
                   numpy_helper.from_array(np.zeros_like(esc, dtype=np.int8), f"{nombre_w}_z")]
        nodos_dq.append(helper.make_node("DequantizeLinear", [f"{nombre_w}_q", f"{nombre_w}_s", f"{nombre_w}_z"],
                                         [f"{nombre_w}_dq"], axis=eje))
        g.initializer.remove(inits[nombre_w])
        nodo.input[indice] = f"{nombre_w}_dq"
    g.initializer.extend(nuevos)
    # dequantization nodes go first so the graph stays topologically sorted
    todos = nodos_dq + list(g.node)
    del g.node[:]
    g.node.extend(todos)
    onnx.checker.check_model(modelo)
    ruta = os.path.join(MODELOS, f"{nombre}_int8.onnx")
    onnx.save(modelo, ruta)
    print(f"  {nombre}: {os.path.getsize(os.path.join(MODELOS, f'{nombre}_float32.onnx')) / 1e6:.2f} MB -> "
          f"{os.path.getsize(ruta) / 1e6:.2f} MB")


# ---------------------------------------------------------------- full static INT8 (documented only)
class Lector(CalibrationDataReader):
    def __init__(self, nombre_entrada, lotes):
        self.datos = iter([{nombre_entrada: x} for x in lotes])

    def get_next(self):
        return next(self.datos, None)


def cuantizar_completo(nombre, entrada, lotes):
    pre = os.path.join(CACHE, f"{nombre}_pre.onnx")
    quant_pre_process(os.path.join(MODELOS, f"{nombre}_float32.onnx"), pre, skip_symbolic_shape=True)
    quantize_static(pre, os.path.join(CACHE, f"{nombre}_int8_completa.onnx"), Lector(entrada, lotes),
                    quant_format=QuantFormat.QDQ, per_channel=True, activation_type=QuantType.QUInt8,
                    weight_type=QuantType.QInt8, op_types_to_quantize=["Conv", "MatMul", "Gemm"])


# ---------------------------------------------------------------- evaluation
def sesiones(version):
    opc = ort.SessionOptions()
    opc.intra_op_num_threads = 1  # like the page (no WASM threads on GitHub Pages)
    carpeta = CACHE if version == "int8_completa" else MODELOS
    return {m: ort.InferenceSession(os.path.join(carpeta, f"{m}_{version}.onnx"), opc,
                                    providers=["CPUExecutionProvider"]) for m in ("yamnet", "bigru", "densa")}


def predecir(s, parches):
    t0 = time.perf_counter()
    emb = s["yamnet"].run(None, {"parches": parches})[0]
    t_yam = time.perf_counter() - t0
    vent = ventanas(segmentos(emb))
    probs = [s["bigru"].run(None, {"secuencia": w[None]})[0][0] for w in vent]
    pesos = np.array([len(w) for w in vent])[:, None]
    return (np.array(probs) * pesos).sum(axis=0) / pesos.sum(), t_yam


def main():
    if not os.path.exists(SPLIT):
        raise SystemExit(f"Falta {SPLIT}: descárgalo de Drive (AA3_Proyecto_P2/split_canciones.json).")
    with open(SPLIT) as f:
        split = json.load(f)
    base = ruta_gtzan()
    cargar = lambda nombre: librosa.load(os.path.join(base, nombre.split(".")[0], nombre), sr=16000, mono=True)[0]
    os.makedirs(CACHE, exist_ok=True)

    print("INT8 de pesos (la que usa la página):")
    for m in ("yamnet", "bigru", "densa"):
        cuantizar_pesos(m)

    print("INT8 completa (pesos y activaciones), calibrada con canciones de entrenamiento…")
    rng = np.random.default_rng(42)
    yam32 = ort.InferenceSession(os.path.join(MODELOS, "yamnet_float32.onnx"), providers=["CPUExecutionProvider"])
    lotes_yam, lotes_seq, lotes_emb = [], [], []
    for nombre in rng.choice(split["train"], N_CALIBRACION, replace=False):
        P = log_mel(cargar(nombre))
        lotes_yam.append(P[rng.choice(len(P), 16, replace=False)])
        segs = segmentos(yam32.run(None, {"parches": P})[0])
        lotes_seq.append(segs[None, :10])
        lotes_emb.append(segs)
    cuantizar_completo("yamnet", "parches", lotes_yam)
    cuantizar_completo("bigru", "secuencia", lotes_seq)
    cuantizar_completo("densa", "embedding", lotes_emb)

    print("Evaluando en las", len(split["test"]), "canciones de prueba…")
    versiones = ("float32", "int8", "int8_completa")
    S = {v: sesiones(v) for v in versiones}
    y = np.array([GENEROS.index(n.split(".")[0]) for n in split["test"]])
    pred = {v: [] for v in versiones}
    t_yam = {v: [] for v in versiones}
    dif = {v: [] for v in versiones}
    for k, nombre in enumerate(split["test"]):
        P = log_mel(cargar(nombre))
        p = {}
        for v in versiones:
            p[v], t = predecir(S[v], P)
            pred[v].append(p[v].argmax())
            t_yam[v].append(t)
            dif[v].append(np.abs(p[v] - p["float32"]).max())
        if (k + 1) % 50 == 0:
            print(f"  {k + 1}/{len(split['test'])}")

    filas = []
    for v in versiones:
        carpeta = CACHE if v == "int8_completa" else MODELOS
        archivos = [os.path.join(carpeta, f"{m}_{v}.onnx") for m in ("yamnet", "bigru", "densa")]
        filas.append({
            "Versión": v, "Tamaño (MB)": round(sum(map(os.path.getsize, archivos)) / 1e6, 2),
            "Accuracy test (%)": round(accuracy_score(y, pred[v]) * 100, 2),
            "F1-macro test (%)": round(f1_score(y, pred[v], average="macro") * 100, 2),
            "Mismo género que float32 (%)": round(np.mean(np.array(pred[v]) == np.array(pred["float32"])) * 100, 1),
            "Dif. máx. de probabilidad vs float32 (mediana)": round(float(np.median(dif[v])), 4),
            "YAMNet por canción de 30 s (ms, CPU 1 hilo)": round(np.median(t_yam[v]) * 1000, 1),
            "En la página": "Sí" if v != "int8_completa" else "No",
        })
    tabla = pd.DataFrame(filas)
    print(tabla.to_string(index=False))
    tabla.to_csv(os.path.join(RAIZ, "movil", "resultados_movil.csv"), index=False)

    nombres = {"float32": "float32 (original)", "int8": "INT8 (pesos cuantizados)"}
    config = {"generos": GENEROS, "max_minutos": 10, "versiones": [
        {"nombre": nombres[f["Versión"]], "mb": float(f["Tamaño (MB)"]),
         **{m: f"modelos/{m}_{f['Versión']}.onnx" for m in ("yamnet", "bigru", "densa")}}
        for f in filas if f["Versión"] in nombres]}
    with open(os.path.join(MODELOS, "config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=1)
    print("Escrito docs/modelos/config.json y movil/resultados_movil.csv")


if __name__ == "__main__":
    main()
