"""Export the demo models to ONNX (float32) for the in-browser mobile version.

    python movil/exportar_onnx.py

Writes to docs/modelos/:
    yamnet_float32.onnx    log-Mel patch (N, 96, 64) -> embedding (N, 1024)
    bigru_float32.onnx     segment sequence (1, T, 1024), T <= 10 real segments -> genre probabilities (1, 10)
    densa_float32.onnx     segment embedding (N, 1024) -> genre probabilities (N, 10)
    mel_257x64.bin         float32 matrix that turns |STFT| (257 bins) into 64 Mel bands

The graphs are written by hand with onnx.helper from the real weights (tf2onnx does not
support Keras 3). YAMNet's BatchNorm layers are folded into the convolutions, which is exact
in inference. Every exported model is checked against Keras at the end.
"""

import os
import urllib.request

import h5py
import keras
import numpy as np
import onnx
import onnxruntime as ort
import tensorflow as tf
from onnx import TensorProto, helper, numpy_helper

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "docs", "modelos")
CACHE = os.path.join(RAIZ, "movil", "cache")
URL_H5 = "https://storage.googleapis.com/audioset/yamnet.h5"
OPSET, IR = 17, 8  # IR 8 keeps the files readable by older onnxruntime-web builds

# (type, stride, filters) of YAMNet's 14 layers (tensorflow/models/research/audioset/yamnet/yamnet.py)
CAPAS_YAMNET = [("conv", 2, 32), ("sep", 1, 64), ("sep", 2, 128), ("sep", 1, 128), ("sep", 2, 256),
                ("sep", 1, 256), ("sep", 2, 512), ("sep", 1, 512), ("sep", 1, 512), ("sep", 1, 512),
                ("sep", 1, 512), ("sep", 1, 512), ("sep", 2, 1024), ("sep", 1, 1024)]
EPS_BN = 1e-4


def guardar(grafo, nombre):
    modelo = helper.make_model(grafo, opset_imports=[helper.make_opsetid("", OPSET)],
                               producer_name="aa3-genero-musical")
    modelo.ir_version = IR
    onnx.checker.check_model(modelo)
    ruta = os.path.join(SALIDA, nombre)
    onnx.save(modelo, ruta)
    print(f"  {nombre}: {os.path.getsize(ruta) / 1e6:.2f} MB")
    return ruta


# ---------------------------------------------------------------- YAMNet
def pesos_yamnet():
    os.makedirs(CACHE, exist_ok=True)
    ruta = os.path.join(CACHE, "yamnet.h5")
    if not os.path.exists(ruta):
        urllib.request.urlretrieve(URL_H5, ruta)
    pesos = {}
    with h5py.File(ruta, "r") as f:
        f.visititems(lambda n, o: pesos.__setitem__(n, o[()]) if isinstance(o, h5py.Dataset) else None)
    return pesos


def plegar_bn(kernel_oihw, pesos, capa):
    """Fold BatchNorm (center=True, scale=False) into the convolution: returns (W, b)."""
    beta, media, var = (pesos[f"{capa}/{capa}/{k}:0"] for k in ("beta", "moving_mean", "moving_variance"))
    escala = 1.0 / np.sqrt(var + EPS_BN)
    return (kernel_oihw * escala[:, None, None, None]).astype(np.float32), (beta - media * escala).astype(np.float32)


def pads_same(alto, ancho, stride, k=3):
    """TensorFlow 'same' padding (the extra pixel goes at the end), as ONNX pads [h0, w0, h1, w1]."""
    pads = []
    for n in (alto, ancho):
        total = max((-(-n // stride) - 1) * stride + k - n, 0)
        pads.append((total // 2, total - total // 2))
    return [pads[0][0], pads[1][0], pads[0][1], pads[1][1]], -(-alto // stride), -(-ancho // stride)


def exportar_yamnet(pesos):
    nodos, inits = [], [numpy_helper.from_array(np.array([1], np.int64), "eje1")]
    nodos.append(helper.make_node("Unsqueeze", ["parches", "eje1"], ["x0"]))  # (N, 1, 96, 64)
    x, alto, ancho = "x0", 96, 64

    def conv(nombre, W, b, stride, grupo, pads):
        nonlocal x
        inits.extend([numpy_helper.from_array(W, f"{nombre}_W"), numpy_helper.from_array(b, f"{nombre}_b")])
        nodos.append(helper.make_node("Conv", [x, f"{nombre}_W", f"{nombre}_b"], [f"{nombre}_c"],
                                      kernel_shape=list(W.shape[2:]), strides=[stride, stride],
                                      pads=pads, group=grupo))
        nodos.append(helper.make_node("Relu", [f"{nombre}_c"], [f"{nombre}_r"]))
        x = f"{nombre}_r"

    for i, (tipo, stride, filtros) in enumerate(CAPAS_YAMNET, start=1):
        p = f"layer{i}"
        pads, alto2, ancho2 = pads_same(alto, ancho, stride)
        if tipo == "conv":
            k = pesos[f"{p}/conv/{p}/conv/kernel:0"].transpose(3, 2, 0, 1)  # HWIO -> OIHW
            conv(f"{p}_conv", *plegar_bn(k, pesos, f"{p}/conv/bn"), stride, 1, pads)
        else:
            dw = pesos[f"{p}/depthwise_conv/{p}/depthwise_conv/depthwise_kernel:0"].transpose(2, 3, 0, 1)
            conv(f"{p}_dw", *plegar_bn(dw, pesos, f"{p}/depthwise_conv/bn"), stride, dw.shape[0], pads)
            pw = pesos[f"{p}/pointwise_conv/{p}/pointwise_conv/kernel:0"].transpose(3, 2, 0, 1)
            conv(f"{p}_pw", *plegar_bn(pw, pesos, f"{p}/pointwise_conv/bn"), 1, 1, [0, 0, 0, 0])
        alto, ancho = alto2, ancho2
    nodos.append(helper.make_node("GlobalAveragePool", [x], ["gap"]))
    nodos.append(helper.make_node("Flatten", ["gap"], ["embeddings"], axis=1))

    grafo = helper.make_graph(
        nodos, "yamnet",
        [helper.make_tensor_value_info("parches", TensorProto.FLOAT, ["N", 96, 64])],
        [helper.make_tensor_value_info("embeddings", TensorProto.FLOAT, ["N", 1024])], inits)
    return guardar(grafo, "yamnet_float32.onnx")


def yamnet_keras(pesos):
    """The same YAMNet in Keras (as in notebook 04), used only to check the ONNX export."""
    from keras import layers
    w = lambda capa, n: pesos[f"{capa}/{capa}/{n}:0"]
    bn_w = lambda capa: [w(capa, k) for k in ("beta", "moving_mean", "moving_variance")]
    bn = lambda x: layers.BatchNormalization(center=True, scale=False, epsilon=EPS_BN)(x)
    ent = keras.Input(shape=(96, 64))
    x = layers.Reshape((96, 64, 1))(ent)
    asignar = []
    for i, (tipo, stride, filtros) in enumerate(CAPAS_YAMNET, start=1):
        p = f"layer{i}"
        if tipo == "conv":
            c = layers.Conv2D(filtros, 3, strides=stride, padding="same", use_bias=False)
            b = layers.BatchNormalization(center=True, scale=False, epsilon=EPS_BN)
            x = layers.ReLU()(b(c(x)))
            asignar += [(c, [w(f"{p}/conv", "kernel")]), (b, bn_w(f"{p}/conv/bn"))]
        else:
            d = layers.DepthwiseConv2D(3, strides=stride, padding="same", use_bias=False)
            b1 = layers.BatchNormalization(center=True, scale=False, epsilon=EPS_BN)
            c = layers.Conv2D(filtros, 1, padding="same", use_bias=False)
            b2 = layers.BatchNormalization(center=True, scale=False, epsilon=EPS_BN)
            x = layers.ReLU()(b2(c(layers.ReLU()(b1(d(x))))))
            asignar += [(d, [w(f"{p}/depthwise_conv", "depthwise_kernel")]), (b1, bn_w(f"{p}/depthwise_conv/bn")),
                        (c, [w(f"{p}/pointwise_conv", "kernel")]), (b2, bn_w(f"{p}/pointwise_conv/bn"))]
    m = keras.Model(ent, layers.GlobalAveragePooling2D()(x))
    for capa, arrays in asignar:
        capa.set_weights(arrays)
    return m


# ---------------------------------------------------------------- BiGRU and dense network
def dense(nodos, inits, x, nombre, W, b, activacion):
    inits.extend([numpy_helper.from_array(W.astype(np.float32), f"{nombre}_W"),
                  numpy_helper.from_array(b.astype(np.float32), f"{nombre}_b")])
    nodos.append(helper.make_node("MatMul", [x, f"{nombre}_W"], [f"{nombre}_m"]))
    nodos.append(helper.make_node("Add", [f"{nombre}_m", f"{nombre}_b"], [f"{nombre}_a"]))
    salida = f"{nombre}_out"
    if activacion == "relu":
        nodos.append(helper.make_node("Relu", [f"{nombre}_a"], [salida]))
    else:
        nodos.append(helper.make_node("Softmax", [f"{nombre}_a"], [salida], axis=-1))
    return salida


def exportar_bigru(m):
    """Masking is not needed: the page feeds only the real segments of each window (T <= 10)."""
    nodos, inits = [], []
    Wp, bp = m.get_layer("proyeccion").get_weights()
    x = dense(nodos, inits, "secuencia", "proy", Wp, bp, "relu")             # (1, T, 128)
    nodos.append(helper.make_node("Transpose", [x], ["seq_tbf"], perm=[1, 0, 2]))  # (T, 1, 128)

    # Keras and ONNX use the same gate order (z, r, h); reset_after=True <-> linear_before_reset=1
    kf, rf, bf, kb, rb, bb = m.get_layer("bigru").get_weights()
    W = np.stack([kf.T, kb.T]).astype(np.float32)                                 # (2, 192, 128)
    R = np.stack([rf.T, rb.T]).astype(np.float32)                                 # (2, 192, 64)
    B = np.stack([np.concatenate([bf[0], bf[1]]), np.concatenate([bb[0], bb[1]])]).astype(np.float32)
    inits += [numpy_helper.from_array(W, "gru_W"), numpy_helper.from_array(R, "gru_R"),
              numpy_helper.from_array(B, "gru_B")]
    nodos.append(helper.make_node("GRU", ["seq_tbf", "gru_W", "gru_R", "gru_B"], ["gru_Y", "gru_Yh"],
                                  hidden_size=64, direction="bidirectional", linear_before_reset=1))
    # Y_h (2, 1, 64) -> (1, 128): forward state first, then backward (Keras merge_mode='concat')
    nodos.append(helper.make_node("Transpose", ["gru_Yh"], ["yh_b"], perm=[1, 0, 2]))
    inits.append(numpy_helper.from_array(np.array([-1, 128], np.int64), "forma"))
    nodos.append(helper.make_node("Reshape", ["yh_b", "forma"], ["h"]))
    Wg, bg = m.get_layer("genero").get_weights()
    salida = dense(nodos, inits, "h", "genero", Wg, bg, "softmax")
    nodos.append(helper.make_node("Identity", [salida], ["probabilidades"]))
    grafo = helper.make_graph(
        nodos, "bigru",
        [helper.make_tensor_value_info("secuencia", TensorProto.FLOAT, [1, "T", 1024])],
        [helper.make_tensor_value_info("probabilidades", TensorProto.FLOAT, [1, 10])], inits)
    return guardar(grafo, "bigru_float32.onnx")


def exportar_densa(m):
    nodos, inits = [], []
    capas = [l for l in m.layers if l.get_weights()]
    x = dense(nodos, inits, "embedding", "oculta", *capas[0].get_weights(), "relu")
    salida = dense(nodos, inits, x, "genero", *capas[1].get_weights(), "softmax")
    nodos.append(helper.make_node("Identity", [salida], ["probabilidades"]))
    grafo = helper.make_graph(
        nodos, "densa",
        [helper.make_tensor_value_info("embedding", TensorProto.FLOAT, ["N", 1024])],
        [helper.make_tensor_value_info("probabilidades", TensorProto.FLOAT, ["N", 10])], inits)
    return guardar(grafo, "densa_float32.onnx")


def exportar_mel():
    mel = tf.signal.linear_to_mel_weight_matrix(num_mel_bins=64, num_spectrogram_bins=257, sample_rate=16000,
                                                lower_edge_hertz=125.0, upper_edge_hertz=7500.0).numpy()
    ruta = os.path.join(SALIDA, "mel_257x64.bin")
    mel.astype("<f4").tofile(ruta)
    print(f"  mel_257x64.bin: {os.path.getsize(ruta) / 1e3:.0f} KB")


# ---------------------------------------------------------------- checks
def comparar(nombre, ruta, entradas, esperado):
    sesion = ort.InferenceSession(ruta, providers=["CPUExecutionProvider"])
    obtenido = sesion.run(None, entradas)[0]
    dif = np.abs(obtenido - esperado).max()
    print(f"  {nombre}: diferencia máxima con Keras {dif:.2e}")
    assert dif < 1e-3, f"{nombre} no coincide con Keras"


def main():
    os.makedirs(SALIDA, exist_ok=True)
    rng = np.random.default_rng(0)
    print("Exportando a", SALIDA)
    pesos = pesos_yamnet()
    r_yam = exportar_yamnet(pesos)
    bigru = keras.models.load_model(os.path.join(RAIZ, "modelos", "yamnet_bigru.keras"))
    densa = keras.models.load_model(os.path.join(RAIZ, "modelos", "yamnet_densa_segmento.keras"))
    r_gru, r_den = exportar_bigru(bigru), exportar_densa(densa)
    exportar_mel()

    print("Verificación contra Keras:")
    parches = rng.normal(-4, 2, (8, 96, 64)).astype(np.float32)  # log-Mel values are roughly in [-10, 3]
    comparar("YAMNet", r_yam, {"parches": parches}, yamnet_keras(pesos).predict(parches, verbose=0))
    emb = np.abs(rng.normal(0, 0.5, (10, 1024))).astype(np.float32)  # YAMNet embeddings are >= 0 (ReLU + mean)
    comparar("Densa", r_den, {"embedding": emb}, densa.predict(emb, verbose=0))
    for T in (10, 7, 1):  # a full window, a partial final window and a single segment
        relleno = np.zeros((1, 10, 1024), np.float32)
        relleno[0, :T] = emb[:T]
        comparar(f"BiGRU (T={T})", r_gru, {"secuencia": emb[None, :T]}, bigru.predict(relleno, verbose=0))


if __name__ == "__main__":
    main()
