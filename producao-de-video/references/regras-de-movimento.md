# Regras de movimento: peso por tipo de elemento, curvas, entradas, saídas e golpe

Regras de movimento para GSAP/HyperFrames. Texto e código desta skill. A ideia central: a curva se escolhe pelo **tipo do elemento** e pelo **gráfico de velocidade**, não pelo gosto de cada cena.

## Peso por tipo de elemento

| Elemento | Curva GSAP | Duração | Rebote |
| --- | --- | --- | --- |
| pill, botão, marcador, check, nó | `back.out(1.4–1.7)` | 0,30–0,40 s | leve (o único lugar com rebote visível) |
| cartão, painel, janela, rosto (câmera) | `power3.out` / `power3.inOut` | 0,45–0,60 s | nenhum |
| **título, palavra grande, logo** | `power3.out` ou `expo.out` | 0,50–0,70 s | **nenhum**: título não quica |
| mascote, ícone lúdico | `back.out(2.5)` ou `elastic` | livre | visível |

Quando quiser uma mola com peso físico, use a fórmula fechada como `ease`. Ela é função pura do progresso e continua determinística no render:

```js
// mola subamortecida (z < 1) ou crítica (z = 1); resp = período em s; d = duração do tween em s
const mola = (resp = 0.4, z = 0.86, d = 0.6) => (p) => {
  const t = p * d, w = 2 * Math.PI / resp;
  if (z >= 1) return 1 - Math.exp(-w * t) * (1 + w * t);
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t));
};
// cartão: mola(0.4, 0.86, 0.6) · título/logo: mola(0.5, 1, 0.7) · pill: mola(0.22, 0.8, 0.35)
```

Com `d` curto a mola não chega a 1 no fim; use `d` ≥ 1,5 × `resp`.

## Curva pelo gráfico de velocidade

Duas medidas dão o caráter de uma curva: **quanto o pico passa da velocidade média** (mais alto = mais estalo) e **em que ponto do tempo ele cai** (no começo, a peça chega andando; no meio, é uma passagem; no fim, sai acelerando).

| Curva | `cubic-bezier` | Pico ÷ média | Pico em | Uso no vídeo |
| --- | --- | --- | --- | --- |
| **Pouso longo** | `0.3, 0, 0.05, 1` | 3,5× | 19 % | objeto **parado na tela** que muda de lugar e pousa devagar (cartão que reorganiza, câmera que assenta) |
| **Passagem** | `0.8, 0, 0.2, 1` | 5,0× | 50 % | caminho entre dois repousos: empurrão de câmera, zoom, troca de cena; corte no quadro mais rápido |
| **Passagem suave** | `0.65, 0, 0.35, 1` | 2,9× | 50 % | deslocamento calmo de algo que já está na tela; troca de layout |
| **Saída tardia** | `0.95, 0, 0.7, 1` | 3,5× | 81 % | saída, objeto empurrado ou engolido, zoom que atravessa |
| **Respiro** | `0.4, 0, 0.4, 1` | 2,0× | 39 % | empurrão lento de 1,00 → 1,05 num plano parado |

Para comparação: `power3.out` e `expo.out` têm o pico em 0 % (já chegam andando), por isso servem a entrada por máscara ou de fora do quadro; `expo.out` é a mais estalada e serve ao título e ao golpe que precisam ler em 3–4 quadros.

**Como escolher:**
- **De onde parte define o começo da curva.** Peça que entra por máscara ou de fora do quadro começa **no pico**; por isso o golpe lê no som. Peça **parada na tela** que muda de lugar começa **em zero** (Pouso longo, Passagem suave); se começar no pico, ela dá um tranco no primeiro quadro.
- **Saída tem o pico no fim**; a entrada dura 30–50 % mais que a saída.
- **Emenda de corte:** pico no meio dos dois lados e corte no quadro mais rápido (ver as regras de corte da skill `hyperframes`).
- **Pico alto pede caminho curto ou desfoque.** Velocidade no pico, em px por quadro = pico ÷ média × distância ÷ duração ÷ fps. Exemplo: a Passagem cruzando 1080 px em 3 s a 30 fps chega a 60 px por quadro no meio. Acima de ~50 px por quadro, use desfoque de movimento no trecho do pico ou corte nele (limiar provisório, sem medição própria).
- **Uma curva de assinatura em cerca de 80 % do vídeo**, declarada na ficha do roteiro. Trocar de curva a cada cena faz a média virar "padrão sem graça".
- Em `cubic-bezier(a, 0, 1−a, 1)`, a razão pico ÷ média é 1/(1−a).

As composições carregam só o `gsap.min.js`, sem plugin de curva. Use a curva como função pura:

```js
// cubic-bezier(x1, y1, x2, y2) como ease do GSAP, sem plugin
const curvaCubica = (x1, y1, x2, y2) => {
  const B = (a, b, s) => 3 * (1 - s) * (1 - s) * s * a + 3 * (1 - s) * s * s * b + s * s * s;
  return (p) => {
    let lo = 0, hi = 1;
    for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (B(x1, x2, m) < p) lo = m; else hi = m; }
    return B(y1, y2, (lo + hi) / 2);
  };
};
const curva = {
  pousoLongo: curvaCubica(0.3, 0, 0.05, 1), passagem: curvaCubica(0.8, 0, 0.2, 1), passagemSuave: curvaCubica(0.65, 0, 0.35, 1),
  saidaTardia: curvaCubica(0.95, 0, 0.7, 1), respiro: curvaCubica(0.4, 0, 0.4, 1),
};
// gsap.to(".cartao", { x: 320, duration: 0.6, ease: curva.pousoLongo })
```

Conferido numericamente: as cinco curvas começam em 0, terminam em 1, nunca recuam, e o pico calculado bate com a tabela.

## Entradas e saídas

- **Entra:** subindo por uma máscara · crescendo de algo (escala 0,85–0,9 → 1, opacidade cheia em até 4 quadros) · digitando · construindo (esqueleto → conteúdo) · cartão que sobe.
- **Sai:** subindo pela máscara · coberto pelo próximo · empurrado pela câmera · encolhendo no que o substitui · corte seco.
- **Fade puro não é entrada nem saída** (o `verificar_video.py --html` conta tweens só de opacidade). Só rótulo e linha pequena podem apenas aparecer.
- **Elemento que entra animado nasce invisível** (CSS `opacity:0`, ou o tween começando no primeiro quadro do clipe); senão ele aparece no lugar por um quadro e depois "pula" para a posição inicial.
- **Trocas em sequência:** o que sai some por inteiro antes do novo pousar (no máximo 1 quadro de sobra, já com 95 % ou mais fora).

## Golpe: a imagem tem de ler no som

Um pop leva 3–4 quadros (~0,1 s) para ficar legível. Nos testes (`verificar_video.py --sfx`), os pops chegavam de 100 a 240 ms depois do som.
- **Elemento que não é fala** (pill solta, nó, carimbo, logo): comece a animação cerca de **0,1 s antes** do instante do efeito.
- **Texto que a voz diz** (regra que vence): continua entrando **na palavra**, nunca antes. Então é o **som** que vai para depois: no `EV` da mix, ponha o efeito em **palavra + 0,1 s**.
- Whoosh, riser e varredura sobem **até** o instante (o pico no pouso); julgue no ouvido.
- Confira: `verificar_video.py video.mp4 --sfx SFX_MAP.json` mostra `Efeitos × imagem: n/m a ±45 ms` (avisa acima de 80 ms e golpe sem nada na tela).

## Ritmo

- Algo novo a cada 2–4 s; plano parado sempre respira (empurrão 1,00 → 1,03–1,08, ou deriva), conforme a linha `Ritmo:` do verificador.
- O primeiro quadro nunca é vazio (vale também para abertura de vitrine ou de título).

## Dados em movimento

Gráfico, contador e painel têm ordem própria: o olho precisa da régua antes do valor.
- **Ordem de montagem:** eixo e rótulos → marcas (a barra sobe da base zero; a linha se desenha por `stroke-dashoffset`) → rótulo do valor, que pousa **depois** que a barra ou a linha assentam.
- **Contador:** um objeto-proxy dirige o número e a barra juntos (`onUpdate`); algarismos `tabular-nums` em largura fixa; termina **exatamente** no valor da fonte e fica parado por 1,5 s ou mais, com **fonte e data na tela**. Número de exemplo leva "ilustrativo" em todo quadro em que aparece.
- **Painel:** os blocos entram escalonados, depois o gráfico se desenha, por último o destaque. **Um dado dominante por cena**; o resto é contexto em tom mais baixo.
- **Dados embutidos no HTML** da composição: nada de buscar dado durante o render (o render deixaria de ser determinístico).
- Sintaxe de pedido para a HyperFrames: `guia-de-prompt-hyperframes.md` §6. Dado estático (peça de feed): skill `infograficos`.

## Lições de render

- **`will-change` é proibido** em elemento que a câmera escala: o navegador rasteriza a camada no tamanho inicial e o texto borra no zoom.
- **Fontes carregadas antes do primeiro quadro** (`document.fonts.ready` antes de liberar a linha do tempo); senão o primeiro quadro sai com a fonte de reserva.
- **Loop:** em peça que repete, `seek(0)` e `seek(fim)` dão o mesmo quadro; confira os dois lado a lado.
- **No hold, algo pequeno continua vivo** (ver Ritmo); **cascata entra uma batida por vez**, nunca tudo no mesmo quadro; ao trocar de estado, um **resíduo** do estado anterior (contorno, posição) pode ficar por 2–4 quadros para o olho ligar um ao outro.

## Retemporizar sem refazer as cenas

Método a provar no primeiro uso. Premissa: toda cena lê o tempo por **uma função de relógio** (`T(seg)`), e nenhuma posição da linha do tempo é escrita como segundo solto. Mudar o ritmo do vídeo é trocar a função, não reescrever as cenas.
- **Versão acelerada (1,25× ou 1,5×) do mesmo vídeo:** o relógio da cena vira `T(seg) = seg ÷ velocidade`. A voz é acelerada à parte com `atempo` do ffmpeg, que mantém o tom. Os efeitos sonoros mudam de lugar (`instante ÷ velocidade`) mas tocam na velocidade natural. Renderize cada velocidade como composição própria e confira o golpe com `verificar_video.py --sfx`.
- **Trocar a locução (voz nova, pausas cortadas, outro locutor):** transcreva as duas vozes com tempo por palavra (`transcrever.py`) e monte a tabela palavra a palavra: início na voz nova → início na voz antiga. As cenas continuam escritas no tempo antigo, e o relógio converte o tempo do vídeo novo no antigo por interpolação linear entre as palavras vizinhas. Palavra que só existe numa das vozes fica fora da tabela; trecho novo sem par vira cena nova.
- **Efeito sonoro passa pelo mesmo mapa da imagem**, senão o som descola do golpe. Depois do mapa, refaça a conferência de golpe e de pouso.
- Diferença para `cortes_de_fala.py`: lá o mapa só remove pausas de uma mesma gravação; aqui ele reaproveita cenas prontas para outra voz ou outra velocidade.

## Tempos num arquivo só, em quadros

Método a provar no primeiro uso. Complementa o relógio: o relógio converte o tempo; este bloco guarda **todos os instantes** do vídeo num lugar só. Animação de IA costuma errar mais no tempo do que no desenho, e um atraso de 4 quadros corrigido dentro do código da cena desloca outras três batidas.
- **Um bloco no topo do `index.html`**, `<script type="application/json" id="tempos">`, lido antes de montar a linha do tempo. Nada de buscar arquivo durante o render. Cada batida tem um `id` estável (`b01`, `b02`…, ou o ID da cena com sufixo, como `C03-titulo`), o **quadro de início**, a **duração em quadros**, a **curva** (pela tabela de peso por tipo) e, quando houver, o **quadro de impacto** (pouso, batida no chão, golpe).
- **Quadros, não segundos**, na taxa do projeto (30 por padrão): `segundos = quadro ÷ 30`, passado pelo relógio `T()`. Quadro inteiro não acumula deriva e é a unidade em que a crítica aponta o erro.
- **A cena não escreve instante nem duração soltos.** Todo `tl.to(…, {duration, ease}, posição)` lê do bloco pelo `id`. Achatar no impacto, rastro e resíduo de estado também partem do quadro de impacto, para irem junto quando o pouso mudar de lugar.
- **Efeito sonoro do mesmo bloco.** O `SFX_MAP.json` e o `--em` do verificador saem dos quadros de impacto, gerados por script. Retemporizou, o golpe acompanha.
- **Retemporizar é mudar um número.** A crítica diz "b04 pousa 4 quadros tarde"; muda-se só o início de `b04` no bloco, sem tocar no componente. A conferência é da batida: `npx hyperframes snapshot --at` nos quadros dela e a tira de movimento a 10 quadros/s só dessa janela (`critica-com-nota.md`, "Como apertar a rodada"). O render completo fica para o fim da volta.
- **A devolutiva cita o `id`** ("b04: entra 4 quadros depois"), e o diário das rodadas registra o valor antes e depois. A tabela de cenas continua sendo o contrato do roteiro; o bloco de tempos é a tradução dela em quadros para a produção, e diferença entre os dois é defeito.

## Clichês a evitar, e o que a marca mantém

Evite: crossfade entre cenas, tudo entrando por fade, partícula genérica, giro, glitch decorativo, vazamento de luz, brilho em interface. **Glitch só com história** (falha → correção de um dado ou de um mito): componente `modelos/apresentador-mista/componentes/glitch-que-corrige.html`, no máximo 3 clarões por segundo. **Exceções aprovadas pela marca** (não são clichê aqui): cartão final centralizado com brilho na cor da marca; brilho de cada nó na cor do tema no desbloqueio do mapa (golpe-assinatura, uma vez por vídeo).
