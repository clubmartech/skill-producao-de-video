const clamp = x => Math.max(0, Math.min(1, x));

export function estado(tipo, progresso, texto = "") {
  if (!Number.isFinite(progresso)) throw new TypeError("Progresso inválido");
  const p = clamp(progresso);
  const caracteres = Array.from(texto);
  if (tipo === "prompt") return { texto: caracteres.slice(0, Math.floor(p * caracteres.length)).join("") };
  if (tipo === "repositorio") return { opacidade: p, deslocamento: (1 - p) * 16 };
  if (tipo === "slider") return { divisor: p * 100 };
  throw new TypeError("Efeito desconhecido");
}

// Segundos na linha do efeito → segundos na mídia de origem.
export function tempoReplay(t, origem, rodar, pausa) {
  if (![t, origem, rodar, pausa].every(v => Number.isFinite(v) && v >= 0))
    throw new TypeError("Tempos de replay inválidos");
  return origem + Math.min(t, rodar) + Math.max(0, t - rodar - pausa);
}

export function timecode(t, fps = 30) {
  if (!Number.isFinite(t) || t < 0 || !Number.isSafeInteger(fps) || fps < 1)
    throw new TypeError("Timecode inválido");
  const n = Math.floor(t * fps + 1e-8);
  const pad = v => String(v).padStart(2, "0");
  return [Math.floor(n / fps / 60), Math.floor(n / fps) % 60, n % fps].map(pad).join(":");
}

function obrigatorio(el, seletor) {
  const item = el.querySelector(seletor);
  if (!item) throw new Error("Elemento ausente: " + seletor);
  return item;
}

// Anexa a uma timeline pausada já registrada no HyperFrames. Sem relógio próprio.
export function anexarEfeito(tl, el, { tipo, inicio, duracao, texto = "", origem, rodar, pausa, fps = 30 }) {
  if (!Number.isFinite(inicio) || inicio < 0 || !Number.isFinite(duracao) || duracao <= 0)
    throw new TypeError("Intervalo inválido");
  const cursor = { p: 0 };
  let pintar;
  if (tipo === "prompt") {
    const campo = obrigatorio(el, "[data-prompt]");
    pintar = p => { campo.textContent = estado(tipo, p, texto).texto; };
  } else if (tipo === "repositorio") {
    pintar = p => {
      const s = estado(tipo, p);
      el.style.opacity = s.opacidade;
      el.style.transform = `translateY(${s.deslocamento}px)`;
    };
  } else if (tipo === "slider") {
    const depois = obrigatorio(el, "[data-depois]");
    const linha = obrigatorio(el, "[data-divisor]");
    pintar = p => {
      const x = estado(tipo, p).divisor;
      depois.style.clipPath = `inset(0 ${100 - x}% 0 0)`;
      linha.style.left = x + "%";
    };
  } else if (tipo === "replay") {
    const relogio = obrigatorio(el, "[data-timecode]");
    if (rodar + pausa >= duracao || rodar <= 0 || pausa <= 0)
      throw new TypeError("Replay exige trecho antes, pausa e trecho depois");
    pintar = p => { relogio.textContent = timecode(tempoReplay(p * duracao, origem, rodar, pausa), fps); };
  } else {
    throw new TypeError("Efeito desconhecido");
  }
  pintar(0);
  tl.fromTo(cursor, { p: 0 }, {
    p: 1, duration: duracao, ease: "none", immediateRender: false,
    onUpdate: () => pintar(cursor.p),
  }, inicio);
}
