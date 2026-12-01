// Audio -> YAMNet log-Mel patches, in the browser. Mirrors features.py of YAMNet (and app.py):
// mono 16 kHz, STFT of 25 ms every 10 ms (periodic Hann, FFT 512), |STFT| x Mel matrix (64 bands,
// 125-7500 Hz, exported from TensorFlow), log(x + 0.001), patches of 96 frames every 48 frames.
"use strict";

const SR = 16000, VENTANA = 400, SALTO = 160, NFFT = 512, NBINS = 257, NMEL = 64;
const PARCHE = 96, SALTO_PARCHE = 48;

/** Decodes an audio file and returns mono float32 samples at 16 kHz (at most maxSegundos). */
async function decodificar(archivo, maxSegundos) {
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  let audio;
  try {
    audio = await ctx.decodeAudioData(await archivo.arrayBuffer());
  } finally {
    ctx.close();
  }
  const duracionTotal = audio.duration;
  const duracion = Math.min(duracionTotal, maxSegundos);
  // OfflineAudioContext resamples to 16 kHz and mixes down to mono ((L + R) / 2, like librosa)
  const offline = new OfflineAudioContext(1, Math.max(1, Math.ceil(duracion * SR)), SR);
  const fuente = offline.createBufferSource();
  fuente.buffer = audio;
  fuente.connect(offline.destination);
  fuente.start(0, 0, duracion);
  const render = await offline.startRendering();
  return { wav: render.getChannelData(0), duracionTotal };
}

// ---- real FFT of 512 points (iterative radix-2 on a complex buffer) ----
const BITS = (() => {
  const r = new Uint16Array(NFFT), n = Math.log2(NFFT);
  for (let i = 0; i < NFFT; i++) { let x = i, y = 0; for (let b = 0; b < n; b++) { y = (y << 1) | (x & 1); x >>= 1; } r[i] = y; }
  return r;
})();
const COS = new Float64Array(NFFT / 2), SIN = new Float64Array(NFFT / 2);
for (let i = 0; i < NFFT / 2; i++) { COS[i] = Math.cos((2 * Math.PI * i) / NFFT); SIN[i] = -Math.sin((2 * Math.PI * i) / NFFT); }
const HANN = Float64Array.from({ length: VENTANA }, (_, n) => 0.5 - 0.5 * Math.cos((2 * Math.PI * n) / VENTANA));

function magnitudFFT(re, im, salida) {
  for (let i = 0; i < NFFT; i++) { const j = BITS[i]; if (j > i) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; } }
  for (let tam = 2; tam <= NFFT; tam <<= 1) {
    const mitad = tam >> 1, paso = NFFT / tam;
    for (let i = 0; i < NFFT; i += tam) {
      for (let j = 0, k = 0; j < mitad; j++, k += paso) {
        const a = i + j, b = a + mitad;
        const tr = COS[k] * re[b] - SIN[k] * im[b], ti = COS[k] * im[b] + SIN[k] * re[b];
        re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti;
      }
    }
  }
  for (let k = 0; k < NBINS; k++) salida[k] = Math.hypot(re[k], im[k]);
}

/** Returns { parches: Float32Array(n * 96 * 64), n } with YAMNet's padding and framing. */
function parchesLogMel(wav, mel) {
  const minimo = 15600, saltoMuestras = 7680;  // (0.96 + 0.025 - 0.010) s and 0.48 s at 16 kHz
  const n = Math.max(wav.length, minimo);
  const extra = Math.ceil((n - minimo) / saltoMuestras) * saltoMuestras - (n - minimo);
  const largo = n + extra;
  const x = new Float32Array(largo);
  x.set(wav.subarray(0, Math.min(wav.length, largo)));

  const nMarcos = 1 + Math.floor((largo - VENTANA) / SALTO);
  const logMel = new Float32Array(nMarcos * NMEL);
  const re = new Float64Array(NFFT), im = new Float64Array(NFFT), mag = new Float64Array(NBINS);
  for (let f = 0; f < nMarcos; f++) {
    re.fill(0); im.fill(0);
    const ini = f * SALTO;
    for (let i = 0; i < VENTANA; i++) re[i] = x[ini + i] * HANN[i];
    magnitudFFT(re, im, mag);
    for (let m = 0; m < NMEL; m++) {
      let s = 0;
      for (let k = 0; k < NBINS; k++) s += mag[k] * mel[k * NMEL + m];
      logMel[f * NMEL + m] = Math.log(s + 0.001);
    }
  }
  const nParches = 1 + Math.floor((nMarcos - PARCHE) / SALTO_PARCHE);
  const parches = new Float32Array(nParches * PARCHE * NMEL);
  for (let p = 0; p < nParches; p++) {
    parches.set(logMel.subarray(p * SALTO_PARCHE * NMEL, (p * SALTO_PARCHE + PARCHE) * NMEL), p * PARCHE * NMEL);
  }
  return { parches, n: nParches };
}
