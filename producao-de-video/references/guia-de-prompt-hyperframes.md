# Guia de prompt e catálogo de blocos da HyperFrames — destilado para uso com qualquer marca

Fontes: a documentação oficial de prompts do HyperFrames, a página de exemplos e o catálogo do registry (`npx hyperframes catalog --json`). Resumo próprio; literal só nomes de bloco, comandos e números. **Use este arquivo na etapa 2 (plano) e na 5 (composição) da skill.**

## 0. Fórmula (o que pedir, em ordem)

A fórmula pública é "duração + tipo + tema + elementos visuais + estilo de animação + cores + áudio/texto". Ela funciona para o primeiro rascunho; para peça da marca, escreva o prompt (ou o plano) com as **seis partes** da §1 e com os valores da marca já preenchidos:

```text
/hyperframes [tipo]: [N]-second [1080x1920 | 1920x1080] video, fundo escuro (--marca-fundo-video) com brilho da cor primária da marca, fonte da marca (assets/), minúsculas.
Beat 1 (0-Xs): [elemento] [movimento] [onde] [estilo] [quando] — objeto já em voo no 1º quadro.
Beat 2 (X-Ys): … then settles into a gentle ambient idle (1–2% breathing scale, slow drift).
Copy: "[texto exato / segunda linha]" (≤ 6 palavras por vez).
Adapt the `[bloco]` registry block; hand-author the rest. Spectacle beat: [o único exagero, onde e quando].
Sound: [trilha_sintetizada.py preset] + kit SFX nos pousos; −14 LUFS. No image or media files except [lista].
End card: logo claro, frase de assinatura, botão escuro "saiba mais", exemplo.com.
```

Os prompts de exemplo da HeyGen (título cinematográfico dourado, problema→solução vermelho/verde, mapa com pinos, barras azul/verde) **servem de estrutura, não de paleta**: troque as cores pela marca (`marca.json`) e mantenha um acento por peça.

## Blocos do catálogo que encaixam nos nossos modelos

Busque **sempre em inglês** e antes de desenhar à mão: `npx hyperframes catalog --query "<o movimento, em inglês>"` → `npx hyperframes add <nome>`. Bloco é ponto de partida: troque cor, fonte e texto pela marca.

| Modelo / uso | Blocos |
| --- | --- |
| 01 cosmos | `spiral-galaxy` (galáxia com rotação diferencial), `cosmic-orb` (planeta iridescente), `constellation-hub` (nós acendendo na ordem da fala), `particle-text-dissolve`, `locked-nucleus-orbit` |
| 02 cidade do futuro | `gallery-tunnel` (corredor infinito de painéis), `camera-dolly-zoom`, `zoom-through-transition`, `parallax-zoom` |
| 03 objetos | `three-orbiting-cards`, `orbit-card`, `cuboid-carousel`, `icon-morph-beat` |
| 04 prompt | `typed-prompt` (digitação em cadência humana com cursor), `code-typing`, `code-terminal-run`, `typing-indicator`, `ui-focus-zoom` |
| 05 manifesto | `light-leak`, `organic-light-leak-overlay`, `cinematic-zoom`, `flash-through-white` |
| número e dado (aulas, glossário, ferramentas) | `count-up`, `number-wheel`, `mk-progress-stat`, `chart-story`, `data-chart`, `bar-chart-race`, `mk-line-graph`, `flowchart` / `flowchart-vertical` |
| mapa | `world-map`, `nyc-paris-flight` (rota com avião; troque as cidades). Não há mapa genérico do Brasil: desenhe em SVG |
| legenda | `caption-parallax-layers` (texto atrás de quem fala), `caption-particle-burst` + skill externa `camera-3d-captions` |
| fim | `logo-outro` (montagem peça a peça) — só com o logo do kit da marca |

Modelos de projeto (`npx hyperframes init nome --example <x>`): `swiss-grid` (técnico/corporativo), `kinetic-type` (tipografia), `decision-tree` (tutorial), `nyt-graph` (dado editorial), `play-mode` (social), `vignelli` (anúncio vertical).

**Outros sites vistos e o veredito:** galerias de terceiros que reproduzem blocos do mesmo catálogo e apps de presets para outras bibliotecas de vídeo por código são só catálogo de ideias; não entram no fluxo.


## 1. Anatomia do prompt de uma tacada

Seis partes, cada uma fecha uma decisão que o agente costuma errar na primeira tentativa:

- **Tipo**: comece com `/hyperframes` e diga o tipo na primeira frase (lançamento, explainer, gráfico ou número, clipe vertical, vídeo de música, 3D, personagem). A skill abre o guia do tipo em `references/types/`; vídeo a partir de PR ou de site usa `references/film.md`. As antigas rotas `/motion-graphics`, `/faceless-explainer`, `/product-launch-video`, `/pr-to-video`, `/music-to-video` e `/general-video` foram aposentadas pelo fornecedor.
- **Spec**: duração e resolução logo no início. Padrão: 1920x1080 a 30fps.
- **Beats**: blocos com timestamp (`Beat 2 (4-5s): ...`), incluindo o respiro ("depois segura no cursor piscando"). Sem isso o agente pula o respiro.
- **Copy**: texto de tela entre aspas, `/` para quebra de linha. Copy sem aspas é parafraseada.
- **Técnica**: blocos do registry pelo nome exato. São pontos de partida que o agente adapta, não peças prontas. Fixe a técnica onde a escolha padrão pode falhar.
- **Negativos**: "no narration" não é "silencioso"; para zero som diga "no audio". Evite "no external assets" (runtime via CDN é normal); diga "no image or media files".

Dentro de cada beat, descreva cada elemento com 5 campos em uma frase: **elemento** (o quê),
**movimento** (o que faz), **layout** (onde), **estilo** (como parece), **timing** (quando, dentro do beat).

Modelo preenchível:

```text
/hyperframes [tipo]: [N]-second [LxA] video, [fundo/paleta].
Beat 1 (0-Xs): [elemento] [movimento], [layout], [estilo], [timing].
Beat 2 (X-Ys): ... then settles into a gentle ambient idle (breathing scale, slow drift).
Copy: "[TEXTO EXATO / SEGUNDA LINHA]".
Adapt the `[bloco-1]` and `[bloco-2]` registry blocks; hand-author [o resto].
Spectacle beat: [o único momento exagerado, onde e quando].
No narration, no image or media files.
```

Reescritas que mais aparecem:
- "holds motionless" vira "settles into a gentle ambient idle". O framework segura o último estado; segurar literal = quadro congelado.
- Duração maior que os beats descritos vira cauda morta (caso real: pedido de 12s com ~5s de conteúdo). Encurte ou diga o que a cauda faz.
- Simultaneidade: em vez de "aos 4s X sai e Y entra", escreva "X some por completo até 4.2s; aos 4.2s Y entra".
- Odômetro precisa de colunas fixas: "counts up to $4.2M", nunca "from $0 to $4.2M" (força um "$0.0M").

**Três blocos que fecham o prompt:**
- **Proibidos:** o que esta peça não pode ter (os clichês de `regras-de-movimento.md`, termos proibidos da marca, interface de produto real inventada).
- **Armadilhas:** o que costuma quebrar neste tipo de peça (ex.: odômetro sem coluna fixa, cauda morta, texto antes da palavra).
- **Início:** "liste os insumos e declare o padrão para os que faltarem; mostre o mapa de batidas e 4 quadros-chave antes de escrever o código". É o portão de plano antes do código.

Vocabulário do arquivo, útil para pedir e ler erros: `class="clip"` (seção temporizada; nunca animar
opacity/display do próprio clip), `data-start` / `data-duration` / `data-track-index` (dois clips na
mesma track não podem se sobrepor), `window.__timelines["<id>"]` (uma timeline GSAP pausada por
composição, montada síncrona no load), vídeo com som em `<video playsinline data-has-audio="true">`,
música e voz em `<audio>` separado.

## 2. O dial de especificação

Quanto mais denso, menos a saída se afasta do que você imaginou (não muda se funciona).

| Nível | O que vai | O que compra |
| - | - | - |
| 1. Palavras de humor | "logo sting quente e minimalista" | rápido; o agente decide o visual |
| 2. Tokens de estilo | hex exatos, texturas nomeadas ("halftone-dot", "paper-cut matte", "8-bit pixel"), direção tipográfica | precisão barata, sem custo |
| 3. Spec visual completa | forma + cor + posição + timing de cada elemento | recriar um visual específico |

Densidade nunca atrapalha. Duas coisas para fixar sempre: profundidade/luz/câmera real em 3D →
"Three.js via the adapter" (perspectiva CSS fica chapada); e resolver simultaneidade no texto.

## 3. Vocabulário que muda a saída

| Palavra | Aciona |
| - | - |
| smooth / snappy / bouncy | `power2.out` / `power4.out` / `back.out` |
| springy / dramatic / dreamy | `elastic.out` / `expo.out` / `sine.inOut` |
| fast / medium / slow / very slow | 0.2s energia / 0.4s profissional / 0.6s luxo / 1–2s cinematográfico |
| slow push-in | escala +4–8% na cena, ease suave |
| pull back / pan across | escala diminui (com entradas) / translate horizontal da camada |
| drone orbit / crane up-down | órbita contínua (Three.js) / deriva vertical + mudança de look-at |
| whip to / parallax | slide rápido com blur / camadas em velocidades diferentes |
| near-lens / foreground bokeh | elemento grande, muito desfocado, perto da câmera |
| depth planes / shallow depth of field | 2–3 camadas em velocidades diferentes / sujeito nítido, resto desfocado |
| punchy cuts | 1.5–4s por ideia, corte seco, entradas sobrepostas |
| cinematic holds / breathing room | beats longos com idle / pausa antes do próximo beat |
| beat-synced / ambient idle | cortes na grade de batida / 1–2% de escala respirando + deriva lenta |
| legenda Hype / Corporate | fonte pesada, scale-pop, 72–96px / sans limpa, fade+slide, 56–72px |
| legenda Tutorial / Storytelling / Social | mono, typewriter, 48–64px / serif, fade lento, 44–56px / arredondada, bounce, 56–80px |
| "Karaoke-style word highlighting" | destaque palavra a palavra; também "brand names larger with accent color", "highlight numbers differently" |
| transição Calm / Medium / High | CSS: blur crossfade · push slide · zoom through; shader: cross-warp morph · whip pan · glitch/ridged burn |
| áudio-reativo Bass / Treble / Amplitude / Mids | `scale` (pulso) / `glow` (brilho) / `opacity` (respiração) / `shape` (morph). Texto 3–6%, fundo 10–30% |
| marcadores `highlight` / `circle` / `burst` / `scribble` / `sketchout` | varredura de marca-texto / elipse à mão / linhas radiais / rabisco / contorno retangular |
| voz Product demo / Tutorial / Marketing (Kokoro, local) | `af_heart`, `af_nova` / `am_adam`, `bf_emma` / `af_sky`, `am_michael` |
| render `draft` / `standard` / `high` | iteração / revisão / entrega final |

## 4. Movimento que parece premium

Antes das regras: todo movimento afirma algo. Teste: complete "isto se move porque…". Se a frase não
fecha, corte. Movimento legítimo dirige atenção, carrega continuidade, mostra mudança ou expressa
caráter. Se a cena parece morta, deixe a única coisa que de fato muda carregar o quadro; não aumente
amplitude.

1. **Nada para por completo**. Todo hold tem idle: 1–2% de escala respirando, deriva lenta, brilho. No exemplo, uma leitura nova a cada 300ms e heartbeat de 1s no status. Fixe a escala Y do sparkline para não reescalar.
2. **A câmera é ator.** Um movimento contínuo por cena: push-in de 4–8%, órbita lenta ou parallax. Nunca deixe decair até parar no fim; calcule o ease numa janela um pouco maior que o render. Mover o conteúdo e mover a câmera é a mesma transformação. Exemplo: estágios a 640px um do outro em 2.5 larguras de quadro, `ease: none`, fundo distante a 1/5. **Zoom em escala logarítmica** (interpole o log da escala, senão o fim do zoom parece acelerar); nunca aproxime e afaste em seguida no mesmo alvo; o cursor escala junto com a câmera e mira a posição **atual** do botão.
3. **Ação sobreposta.** Nenhum par de elementos começa ou termina junto. O offset deve ser claramente menor que a animação que ele desloca (offset maior = fila). Atrase os coadjuvantes, nunca o foco. Escalone o que *acontece*, não o que já *existe*. Exemplo: 12 regiões, 0.09s de intervalo, ignição de 0.5s.
4. **Propriedades combinadas só se contam a mesma história.** Subir + fade = uma ideia; subir + girar + escalar + desfocar = quatro. Entrada: ease out. Saída: ease in. Movimento em tela: in-out. Impacto (stamp, slam): ease in.
5. **Overshoot e follow-through.** Peso passa do alvo e volta; as partes arrastadas (sombra, carcaça) resolvem 1 quadro depois (0.033s a 30fps). Exemplo: `back.out(5)`, recuo de ~7px, overshoot de 1.51×. Só em transforms: número nunca passa do valor e volta.
6. **Planos de profundidade.** Velocidade por distância. Exemplo medido: fundo 0.20×, conteúdo 1.00×, primeiro plano 6.00× com `blur(22px)`. O sinal mais forte é oclusão: um único elemento desfocado que cruza na frente do conteúdo. Um segundo já vira decoração.
7. **Ritmo por gênero.** Showreel: 1.5–4s por ideia. No exemplo, 1.1s por beat, corte seco, três beats entregues até 3.3s, último em idle vivo.
8. **Imperfeição artesanal reprodutível.** Nada de `Math.random()`. PRNG com semente fixa no início (ex.: mulberry32) e "two-frame hold". Quantize pelo índice do quadro (`Math.floor(Math.round(t * fps) / 2)`), não pelo tempo (`Math.floor(t / 0.0667)` gera holds irregulares). Hold em quadros depende do fps.

Medido: build congelado tem quadros finais idênticos; o com as regras muda todo quadro (211KB vs 2.5MB no encoder).

**Evitar o slideshow** (cenas bem animadas, mas soltas e de energia uniforme). Peça duas propriedades:
algo atravessa a fronteira entre cenas, e a energia varia. Métodos: câmera-mundo contínua com
dwell-and-sweep (parada real de 1.5–2.5s no momento-herói, com o mundo seguindo vivo), match cut,
objeto-herói que fica em tela, moldura persistente (HUD, régua), áudio como espinha, corte travado na
batida, acumulação. Nomeie e proíba o "tell" do slideshow. Para um stat card de 6s, corte seco basta.

Lint de seek-order: tween relativo colidindo com outro escritor, `repeatRefresh` com valor relativo,
vars de tween com função, medição de DOM dentro de callbacks da timeline.

## 5. Transições

Uma transição diz como duas cenas se relacionam (crossfade = continua; whip pan = próximo ponto; burn
= algo mudou). Shader: quando a passagem em si é um momento. CSS: para os 60–70% de trocas comuns.
Use **um primário** e 1–2 acentos (mudança de tema, clímax). Nunca uma diferente por emenda.

| Energia | Shader | CSS | Duração |
| - | - | - | - |
| Calma (wellness, luxo) | `cross-warp-morph`, `thermal-distortion` | `transitions-blur`, `transitions-dissolve` | 0.5–0.8s |
| Média (corporativo, SaaS, explainer) | `whip-pan`, `cinematic-zoom` | `transitions-push`, `transitions-cover` | 0.3–0.5s |
| Alta (promo, música, lançamento) | `ridged-burn`, `glitch`, `chromatic-radial-split` | `transitions-scale`, `transitions-destruction`, `transitions-light` | 0.15–0.3s |

| Humor | Shader | CSS |
| - | - | - |
| Quente | `light-leak`, `thermal-distortion`, `cross-warp-morph` | `transitions-light`, `transitions-blur` |
| Frio / clínico | `gravitational-lens` | `transitions-mechanical`, `transitions-grid` |
| Editorial | `whip-pan` | `transitions-push` |
| Tech / futurista | `glitch`, `chromatic-radial-split` | `transitions-grid` |
| Tenso | `ridged-burn`, `glitch`, `domain-warp-dissolve` | `transitions-distortion` |
| Lúdico | `ripple-waves`, `swirl-vortex` | `transitions-3d`, `transitions-radial` |
| Dramático | `cinematic-zoom`, `gravitational-lens`, `domain-warp-dissolve` | `transitions-scale` |
| Premium | `cross-warp-morph`, `thermal-distortion` | `transitions-blur`, `transitions-dissolve` |
| Retrô | `light-leak` | `transitions-light` |

Especiais: `flash-through-white` (corte claro num impacto), `sdf-iris` (abertura em íris para o herói).

Por emenda: nomeie bloco e posição ("`whip-pan` throughout, one `ridged-burn` on the reveal"; "between
beats 2 and 3, `swirl-vortex`; every other seam a plain blur crossfade"; "on phrase changes").
Blur do crossfade: 20–30px calmo, 3–6px alta energia. Presets: `snappy`, `smooth`, `gentle`,
`dramatic`, `instant`, `luxe`. Erros: fade-out e depois fade-in (vira jump cut com mergulho; a
transição *é* a saída), "add some transitions" sem energia quando o tom importa, inventar nome
(`page-curl` não existe). No build o agente usa `@hyperframes/shader-transitions` (`HyperShader.init`);
não precisa pedir.

## 6. Dados e mapas

Dado vai na parte **copy**; nome do bloco na parte **técnica**. Sempre decida: bloco ou "hand-draw
everything — no chart library". Sem decisão, o resultado oscila.

- **`data-chart`**: barras + linha animadas, reveal escalonado, rótulos de valor, tipografia estilo NYT. Passe a série inline (`Python 41, TypeScript 33, ...`) e o sufixo (`%`). CSV é lido no build, sem fetch em render.
- **Hand-draw** (SVG + GSAP): controle total, ex. bar race com ultrapassagem. Diga quais pares ultrapassam e quando, senão o número de cruzamentos muda a cada execução.
- **`apple-money-count`**: contador estilo Apple, rola de $0, flash verde, explosão de notas com som. Para número puro com sua tipografia, desenhe à mão.
- **Mapas, pela pergunta**: `us-map` (estados por cor, 12s), `us-map-bubble` (cidades por tamanho, 12s), `us-map-flow` (arcos origem→destino, 12s), `us-map-hex` (grade hexagonal de peso igual, 10s), `spain-map` (comunidades autônomas, 12s), `world-map` (por país, 14s). Não existe mapa genérico de país.
- Os blocos dos EUA se combinam numa projeção compartilhada ("shade states *and* draw flows").
- **`nyc-paris-flight`**: rota com avião, círculo de origem, pop de pouso e SFX; troque os pontos no prompt. Só o arco, sem avião: `us-map-flow`. Peça para terminar no mapa assentado, não no quadro branco de handoff.
- Mapas buscam geodados em CDN; o agente embute a geometria projetada (determinismo) sozinho.

## 7. Spec visual de alta fidelidade

Uma spec boa lista a cena **de trás para frente** e, para cada elemento, dá forma, cor (hex e
opacidade), tamanho em px, posição (ex.: "centrado a 40% do topo", "terço inferior", "inferior
direito") e o momento de entrada ("a partir de 2s", "aos 3.5s, letra a letra"). Termine com o movimento
de câmera ("push-in de 4% nos 8s inteiros") e os negativos. Tipografia com família, tamanho, tracking
e opacidade (ex.: sans geométrica fina, ~140px, 0.35em, branco a 90%). Movimento com ease nomeado e
valores (`back.out(1.2)` de 0.96→1; stagger de 0.12s subindo 12px com `back.out(1.4)`; `power3.out` com
stagger de 0.05s; contador com `expo.out` em 2.2s; idle de ±1%).

**Contrato de densidade** (peça explicitamente quando sair vazio): um elemento focal em escala de
display, pelo menos dois coadjuvantes em deixas próprias, e chrome persistente. Composição assimétrica
(60/40, nunca um elemento sozinho no centro), tipo de display ~1/10 da largura do quadro, no mínimo três
camadas de profundidade. Tudo presente em t=0 é pôster, não cena.

Limites: ilustração orgânica (personagem, textura pictórica) palavras não determinam; use linguagem
geométrica ("flat rounded-geometric figure, circle head, no facial features") ou gere a arte. Foto e
live-action vêm como arquivo, com caminho explícito. Spec densa pode ser incoerente consigo mesma (o
guia errou ordem de camadas e um brilho de ~300px pequeno demais; corrigido para ~430px): só o render
revela. Renderize, veja o que ficou indefinido, aperte as palavras.

## 8. Gerar arte com modelo de imagem ou desenhar em código

- **Código**: mockup de UI, tipografia, formas geométricas, gráficos, pixel art, 3D via Three.js.
- **Modelo de imagem**: arte de herói ilustrativa (personagens, cenas pictóricas, objetos esculturais). SVG à mão nesses casos fica com cara de clipart.
- **Híbrido**: gere a imagem estática (geração de imagem da skill media-use) como uma camada plana; tudo que se move sozinho (pálpebras, feixes de luz, linhas desenhando) fica em camada de código por cima.
- Três regras: gere sobre fundo sólido contrastante (magenta funciona); recorte arte vetorial com chroma key (`ffmpeg colorkey`), não com `remove-background` (feito para foto e pessoas, falha em arte plana); inclua cláusula de contenção no prompt de geração ("minimal, lots of negative space").
- Truque de marca: gerar em escala de cinza e aplicar duotone por CSS a partir das variáveis da composição, para a arte trocar de pele junto com o resto.

## 9. Preâmbulo de movimento compartilhado e exemplos verificados

Todos os vídeos da galeria saíram do prompt **mais um preâmbulo colado antes dele**. Sem o preâmbulo,
o mesmo prompt gera outro vídeo, porque a gramática de movimento mora nele. O preâmbulo pede:

- o contrato de densidade (um focal em escala de display, coadjuvantes em deixas próprias, chrome permanente);
- três camadas de profundidade com parallax sob uma câmera única, contínua e que não assenta;
- entradas escalonadas com offsets menores que as animações que deslocam;
- overshoot só em transforms;
- idle ambiente em vez de quadro final congelado.

Cada prompt, por sua vez, declara só o seu **spectacle beat**: o único momento exagerado, no lugar em
que a peça o merece. Essa cláusula é obrigatória: explosão não nomeada some (o confete do count-up
caiu até ser escrito).

Três verificados úteis para uma escola de martech:

1. **Stat count-up** (tipo gráfico/número, 6s, 1920x1080, azul-marinho escuro): rótulo "ARR" pequeno no topo (0–1s); número gigante conta até $4.2M com odômetro e ease out (1–4s); "+312% YoY" em verde carimba embaixo e tudo entra em idle (4–6s). Base `apple-money-count`, sem narração. Spectacle: ~60 notas de dinheiro com semente explodem atrás do numeral no pouso aos 4s, assentadas até 5.5s.
2. **Explainer de texto colado** (tipo explainer, ~60s, 1080x1920 vertical): uma ideia por cena, tipografia grande, diagramas em vez de banco de imagem, cor de marca #FF5533 sobre quase-preto, voz TTS masculina calma, legendas embutidas com palavras-chave na cor da marca. Spectacle: a frase-chave do CTA final entra a 1.5× com split cromático que resolve em 0.2s; o resto fica calmo. Com roteiro literal, a duração segue a narração: peça "~60 seconds".
3. **Vertical social hook** (tipo clipe vertical, 9s, 1080x1920, carvão): uma frase digita no centro em branco bold e cada frase seguinte a substitui em corte seco a cada 1.5s, com barras amarelas atrás das palavras-chave e inclinação alternada; a última segura com seta para baixo quicando. Sem áudio. Spectacle: a última frase entra a 1.35× com tremor de três quadros e split cromático rápido.

**Galeria de referência:** se o seu projeto mantém uma galeria de vídeos fichados (layout, paleta, tipografia, movimento, ritmo e prompt de reprodução), comece por ela antes de escrever um prompt do zero.

Outros da galeria que valem adaptar: dashboard de 4 stat tiles em grade 2x2 com sparklines teal (10s);
bar chart race desenhado à mão (10s, líder com pulso de +16px no fim); lançamento a partir de URL
(tipo lançamento, 45s, BGM a -18dB); post social animado (`x-post` + `vfx-liquid-background`,
1080x1350, coração a 1.6× com ~24 partículas).
