// Mobile version of the genre classifier: the same pipeline as app.py, run inside the browser
// with onnxruntime-web. Nothing is uploaded to a server.
"use strict";

const $ = (id) => document.getElementById(id);
const MAX_SEG = 10, SEG_DUR = 3, MIN_SEG_VENTANA = 3, SUAVIZADO = 3, LOTE = 32;
const COLOR = { blues: "#4EA8DE", classical: "#C3B1E1", country: "#F2C14E", disco: "#F78FB3", hiphop: "#FF9F1C",
  jazz: "#A3E635", metal: "#E4572E", pop: "#17BEBB", reggae: "#2DD4BF", rock: "#8B5CF6" };

let CFG = null, MEL = null, MODELO = null;  // MODELO = { version, yamnet, bigru, densa, mb, msCarga }
const MEDIDAS = {};                          // version name -> row of the comparison table

const ms = (t0) => performance.now() - t0;
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const espera = () => new Promise((r) => setTimeout(r, 0));  // lets the page repaint between steps

(async () => {
  ort.env.wasm.numThreads = 1;  // GitHub Pages is not cross-origin isolated, so no WASM threads
  CFG = await (await fetch("modelos/config.json")).json();
  MEL = new Float32Array(await (await fetch("modelos/mel_257x64.bin")).arrayBuffer());
  CFG.versiones.forEach((v, i) => $("selVersion").add(new Option(`${v.nombre} · ${v.mb.toFixed(1)} MB`, i)));
  $("maxMin").textContent = CFG.max_minutos;
  $("dispositivo").textContent = describirDispositivo();
  $("btnCargar").disabled = false;
})();

function describirDispositivo() {
  const ua = navigator.userAgent;
  const so = /iPhone|iPad/.test(ua) ? "iOS" : /Android/.test(ua) ? "Android" : /Windows/.test(ua) ? "Windows"
    : /Mac/.test(ua) ? "macOS" : "Linux";
  const nav = /Edg\//.test(ua) ? "Edge" : /OPR\//.test(ua) ? "Opera" : /Chrome\//.test(ua) ? "Chrome"
    : /Safari\//.test(ua) ? "Safari" : /Firefox\//.test(ua) ? "Firefox" : "navegador";
  return `${so} · ${nav} · ${navigator.hardwareConcurrency || "?"} núcleos · onnxruntime-web ${ort.env.versions?.web || ""}`;
}

// ---------------------------------------------------------------- 01 · load a version
async function descargar(ruta, intentos = 3) {
  // retries help on unstable mobile connections
  for (let i = 1; ; i++) {
    try {
      const r = await fetch(ruta);
      if (!r.ok) throw new Error(`HTTP ${r.status} en ${ruta}`);
      return await r.arrayBuffer();
    } catch (e) {
      if (i >= intentos) throw e;
      await new Promise((res) => setTimeout(res, 800 * i));
    }
  }
}

async function crearSesion(ruta) {
  const datos = await descargar(ruta);
  return { sesion: await ort.InferenceSession.create(datos, { executionProviders: ["wasm"] }), bytes: datos.byteLength };
}

$("btnCargar").onclick = async () => {
  const v = CFG.versiones[$("selVersion").value];
  $("btnCargar").disabled = $("btnAnalizar").disabled = $("btnMedir").disabled = true;
  $("estadoModelo").textContent = `Descargando ${v.nombre}…`;
  try {
    const t0 = performance.now();
    // one at a time: lower memory peak on phones, and the user sees the progress
    $("estadoModelo").textContent = `Descargando ${v.nombre} · YAMNet (1/3)…`;
    const y = await crearSesion(v.yamnet);
    $("estadoModelo").textContent = `Descargando ${v.nombre} · BiGRU (2/3)…`;
    const g = await crearSesion(v.bigru);
    $("estadoModelo").textContent = `Descargando ${v.nombre} · red densa (3/3)…`;
    const d = await crearSesion(v.densa);
    MODELO = { version: v.nombre, yamnet: y.sesion, bigru: g.sesion, densa: d.sesion,
      mb: (y.bytes + g.bytes + d.bytes) / 1e6, msCarga: ms(t0) };
    $("estadoModelo").innerHTML = `<b>✔ ${v.nombre}</b> · ${MODELO.mb.toFixed(1)} MB · listo en ${(MODELO.msCarga / 1000).toFixed(1)} s`;
    $("btnAnalizar").disabled = !$("archivo").files.length;
    $("btnMedir").disabled = false;
  } catch (e) {
    $("estadoModelo").textContent = "Error: " + e.message;
  }
  $("btnCargar").disabled = false;
};

$("archivo").onchange = () => {
  const f = $("archivo").files[0];
  $("nombreArchivo").textContent = f ? f.name : "Ningún archivo";
  $("btnAnalizar").disabled = !(f && MODELO);
};

// ---------------------------------------------------------------- 02 · analyse a song
async function embeddingsYamnet(parches, n, progreso) {
  const emb = new Float32Array(n * 1024);
  for (let i = 0; i < n; i += LOTE) {
    const m = Math.min(LOTE, n - i);
    const x = new ort.Tensor("float32", parches.subarray(i * 6144, (i + m) * 6144), [m, 96, 64]);
    const r = await MODELO.yamnet.run({ parches: x });
    emb.set(r.embeddings.data, i * 1024);
    progreso((i + m) / n);
  }
  return emb;
}

function segmentos(emb, nCuadros) {
  // frame i (every 0.48 s) -> segment floor(i * 0.48 / 3) = floor(i * 4 / 25), exact in integers
  const nSeg = Math.floor(((nCuadros - 1) * 4) / 25) + 1;
  const segs = new Float32Array(nSeg * 1024), cuenta = new Float32Array(nSeg);
  for (let i = 0; i < nCuadros; i++) {
    const s = Math.floor((i * 4) / 25);
    cuenta[s]++;
    for (let k = 0; k < 1024; k++) segs[s * 1024 + k] += emb[i * 1024 + k];
  }
  for (let s = 0; s < nSeg; s++) for (let k = 0; k < 1024; k++) segs[s * 1024 + k] /= cuenta[s];
  return { segs, nSeg };
}

function ventanas(nSeg) {
  const v = [];
  for (let i = 0; i < nSeg; i += MAX_SEG) {
    const n = Math.min(MAX_SEG, nSeg - i);
    if (n < MIN_SEG_VENTANA && v.length) break;
    v.push({ inicio: i, n });
  }
  return v;
}

function suavizar(p, nSeg, nGen) {
  if (nSeg < SUAVIZADO) return p;
  const r = new Float32Array(p.length), m = Math.floor(SUAVIZADO / 2);
  for (let s = 0; s < nSeg; s++) {
    const a = Math.max(0, s - m), b = Math.min(nSeg - 1, s + m);
    for (let g = 0; g < nGen; g++) {
      let t = 0;
      for (let j = a; j <= b; j++) t += p[j * nGen + g];
      r[s * nGen + g] = t / (b - a + 1);
    }
  }
  return r;
}

$("btnAnalizar").onclick = async () => {
  const archivo = $("archivo").files[0];
  $("btnAnalizar").disabled = $("btnCargar").disabled = true;
  $("resultados").hidden = true;
  const estado = (t) => ($("estadoAnalisis").textContent = t);
  const tiempos = {};
  try {
    let t0 = performance.now();
    estado("Decodificando el audio…"); await espera();
    const { wav, duracionTotal } = await decodificar(archivo, CFG.max_minutos * 60);
    tiempos.decodificar = ms(t0);
    if (wav.length < SR) throw new Error("el audio es demasiado corto; usa al menos unos segundos.");

    t0 = performance.now(); estado("Calculando el espectrograma log-Mel…"); await espera();
    const { parches, n } = parchesLogMel(wav, MEL);
    tiempos.logmel = ms(t0);

    t0 = performance.now();
    const emb = await embeddingsYamnet(parches, n, (f) => estado(`YAMNet: ${Math.round(f * 100)} % de ${n} cuadros…`));
    tiempos.yamnet = ms(t0);

    t0 = performance.now(); estado("Clasificando ventanas…"); await espera();
    const { segs, nSeg } = segmentos(emb, n);
    const G = CFG.generos.length, vent = ventanas(nSeg);
    const pGen = new Float32Array(G);
    let pesos = 0;
    for (const v of vent) {
      const x = new ort.Tensor("float32", segs.subarray(v.inicio * 1024, (v.inicio + v.n) * 1024), [1, v.n, 1024]);
      v.p = Array.from((await MODELO.bigru.run({ secuencia: x })).probabilidades.data);
      v.p.forEach((q, g) => (pGen[g] += q * v.n));
      pesos += v.n;
    }
    pGen.forEach((_, g) => (pGen[g] /= pesos));
    const pSeg = (await MODELO.densa.run({ embedding: new ort.Tensor("float32", segs, [nSeg, 1024]) })).probabilidades.data;
    tiempos.clasificar = ms(t0);

    const audioSeg = wav.length / SR;
    mostrar({ pGen, vent, pSeg: suavizar(pSeg, nSeg, G), nSeg, audioSeg, duracionTotal, tiempos, n });
    estado(duracionTotal > CFG.max_minutos * 60
      ? `Listo. Se analizaron los primeros ${CFG.max_minutos} min de ${mmss(duracionTotal)}.` : "Listo.");
  } catch (e) {
    estado("Error: " + e.message);
  }
  $("btnAnalizar").disabled = $("btnCargar").disabled = false;
};

function mostrar({ pGen, vent, pSeg, nSeg, audioSeg, tiempos, n }) {
  const G = CFG.generos;
  const orden = [...pGen.keys()].sort((a, b) => pGen[b] - pGen[a]);
  $("generoGanador").textContent = G[orden[0]];
  $("generoGanador").style.color = COLOR[G[orden[0]]];
  $("barras").innerHTML = orden.slice(0, 3).map((g) => `
    <div class="barra"><span>${G[g]}</span><span>${(pGen[g] * 100).toFixed(0)} %</span>
      <i style="width:${(pGen[g] * 100).toFixed(1)}%;background:${COLOR[G[g]]}"></i></div>`).join("");

  $("tablaVentanas").innerHTML = "<tr><th>Ventana</th><th>Género</th><th>Confianza</th></tr>" + vent.map((v) => {
    const g = v.p.indexOf(Math.max(...v.p));
    const fin = Math.min((v.inicio + v.n) * SEG_DUR, audioSeg);
    return `<tr><td>${mmss(v.inicio * SEG_DUR)}-${mmss(fin)}</td>
      <td><span class="chip" style="background:${COLOR[G[g]]}"></span>${G[g]}</td><td>${(v.p[g] * 100).toFixed(0)} %</td></tr>`;
  }).join("");

  const total = tiempos.decodificar + tiempos.logmel + tiempos.yamnet + tiempos.clasificar;
  $("tiempos").innerHTML = `
    <div><dt>Decodificar</dt><dd>${(tiempos.decodificar / 1000).toFixed(1)}<span> s</span></dd></div>
    <div><dt>Log-Mel</dt><dd>${(tiempos.logmel / 1000).toFixed(1)}<span> s</span></dd></div>
    <div><dt>YAMNet</dt><dd>${(tiempos.yamnet / 1000).toFixed(1)}<span> s</span></dd></div>
    <div><dt>BiGRU + densa</dt><dd>${tiempos.clasificar.toFixed(0)}<span> ms</span></dd></div>
    <div><dt>Total</dt><dd>${(total / 1000).toFixed(1)}<span> s</span></dd></div>
    <div><dt>Vs. tiempo real</dt><dd>${(audioSeg / (total / 1000)).toFixed(0)}<span>× más rápido</span></dd></div>`;
  $("notaTiempos").textContent = `${MODELO.version} · ${mmss(audioSeg)} de audio · ${n} cuadros de YAMNet`;

  // genres to draw: top 3 of the song plus any genre that wins a window (as in app.py)
  const dibujar = orden.slice(0, 3);
  vent.forEach((v) => { const g = v.p.indexOf(Math.max(...v.p)); if (!dibujar.includes(g)) dibujar.push(g); });
  $("leyenda").innerHTML = dibujar.map((g) => `<span><i style="background:${COLOR[G[g]]}"></i>${G[g]}</span>`).join("");
  $("resultados").hidden = false;
  graficar(vent, pSeg, nSeg, dibujar);
}

function graficar(vent, pSeg, nSeg, dibujar) {
  const lienzo = $("lienzo"), dpr = window.devicePixelRatio || 1;
  const W = lienzo.clientWidth, H = 240;
  lienzo.width = W * dpr; lienzo.height = H * dpr;
  const ctx = lienzo.getContext("2d");
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, W, H);
  const izq = 30, der = 8, franja = 26, arriba = franja + 10, abajo = 22;
  const total = nSeg * SEG_DUR, x = (t) => izq + (t / total) * (W - izq - der);
  const y = (p) => arriba + (1 - p) * (H - arriba - abajo);
  const G = CFG.generos, nG = G.length;

  // strip: genre of each 30 s window (BiGRU)
  ctx.font = "600 11px 'Space Grotesk', sans-serif";
  ctx.textAlign = "center"; ctx.textBaseline = "middle";
  for (const v of vent) {
    const g = G[v.p.indexOf(Math.max(...v.p))], x0 = x(v.inicio * SEG_DUR), x1 = x((v.inicio + v.n) * SEG_DUR);
    ctx.fillStyle = COLOR[g];
    ctx.beginPath(); ctx.roundRect(x0 + 1, 0, x1 - x0 - 2, franja, 6); ctx.fill();
    if (x1 - x0 > ctx.measureText(g).width + 8) { ctx.fillStyle = "#070B14"; ctx.fillText(g, (x0 + x1) / 2, franja / 2 + 1); }
  }
  // grid and window separators
  ctx.strokeStyle = "rgba(23, 190, 187, .12)"; ctx.lineWidth = 1;
  ctx.fillStyle = "#8A97B1"; ctx.font = "10px 'JetBrains Mono', monospace"; ctx.textAlign = "right";
  for (const p of [0, 0.5, 1]) { ctx.beginPath(); ctx.moveTo(izq, y(p)); ctx.lineTo(W - der, y(p)); ctx.stroke(); ctx.fillText(p.toFixed(1), izq - 5, y(p)); }
  ctx.setLineDash([2, 4]); ctx.strokeStyle = "rgba(138, 151, 177, .45)";
  for (const v of vent.slice(1)) { ctx.beginPath(); ctx.moveTo(x(v.inicio * SEG_DUR), arriba); ctx.lineTo(x(v.inicio * SEG_DUR), H - abajo); ctx.stroke(); }
  ctx.setLineDash([]);
  ctx.textAlign = "center"; ctx.textBaseline = "top";
  const paso = total > 400 ? 120 : total > 120 ? 60 : 10;
  for (let t = 0; t <= total; t += paso) {
    ctx.textAlign = t === 0 ? "left" : t + paso > total && x(t) > W - der - 20 ? "right" : "center";  // keep edge labels inside
    ctx.fillText(mmss(t), x(t), H - abajo + 6);
  }
  // curves (dense network per 3 s segment, 9 s moving average)
  ctx.lineWidth = 2; ctx.lineJoin = "round";
  for (const g of dibujar) {
    ctx.strokeStyle = COLOR[G[g]]; ctx.beginPath();
    for (let s = 0; s < nSeg; s++) {
      const px = x(s * SEG_DUR + SEG_DUR / 2), py = y(pSeg[s * nG + g]);
      s ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
    }
    ctx.stroke();
  }
}

// ---------------------------------------------------------------- 03 · compare versions
$("btnMedir").onclick = async () => {
  $("btnMedir").disabled = $("btnAnalizar").disabled = $("btnCargar").disabled = true;
  $("estadoMedir").textContent = "Midiendo YAMNet con 30 s de audio (62 cuadros), 5 repeticiones…";
  await espera();
  try {
    const x = new ort.Tensor("float32", new Float32Array(62 * 6144).map(() => Math.random() * 6 - 8), [62, 96, 64]);
    await MODELO.yamnet.run({ parches: x });  // warm-up
    const t = [];
    for (let i = 0; i < 5; i++) { const t0 = performance.now(); await MODELO.yamnet.run({ parches: x }); t.push(ms(t0)); }
    t.sort((a, b) => a - b);
    MEDIDAS[MODELO.version] = { mb: MODELO.mb, carga: MODELO.msCarga, mediana: t[2] };
    $("tablaMedir").innerHTML = "<tr><th>Versión</th><th>Tamaño</th><th>Carga</th><th>30 s audio</th></tr>" +
      Object.entries(MEDIDAS).map(([v, m]) => `<tr><td>${v}</td><td>${m.mb.toFixed(1)} MB</td>
        <td>${(m.carga / 1000).toFixed(1)} s</td><td><b>${m.mediana.toFixed(0)} ms</b></td></tr>`).join("");
    $("estadoMedir").textContent = Object.keys(MEDIDAS).length < CFG.versiones.length
      ? "Carga la otra versión en el paso 01 y vuelve a medir para compararlas." : "Listo: las dos versiones medidas en este dispositivo.";
  } catch (e) {
    $("estadoMedir").textContent = "Error: " + e.message;
  }
  $("btnMedir").disabled = $("btnCargar").disabled = false;
  $("btnAnalizar").disabled = !$("archivo").files.length;
};
