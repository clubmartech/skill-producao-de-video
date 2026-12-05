# Biblioteca de cenas — o que cada tipo pede, variações e caminhos

Ficha por tipo de cena do contrato [`tabela-de-cenas.md`](tabela-de-cenas.md). A tabela diz **qual**
tipo usar em cada linha. Esta biblioteca diz **como montar** a cena: o que precisa estar nela,
variações por custo, o que a pessoa faz em quadro, o que costuma dar errado e que efeito
editorial cabe. No fim estão as sequências prontas por formato (§3), para escolher o caminho
antes de detalhar.

Abra quando: estiver preenchendo `Visual`, `Humano` e `Caminho B`; escolhendo variação por
orçamento; ou montando a sequência de um formato novo.

**Custo** (níveis de `estilos-por-contexto.md`): `L` local (só código) · `I` + imagens (geradas ou
do acervo) · `G` gravação nossa (câmera, tela, b-roll) · `P` vídeo pago (só com pedido do responsável).
**Efeitos** citados por número são do [`catalogo-efeitos-editoriais.md`](catalogo-efeitos-editoriais.md);
os efeitos já aprovados do projeto, por tipo, estão em `contexto-do-projeto.md`.

## 1. Fichas por tipo

### `camera` — câmera cheia, limpa

- **Quando:** gancho, opinião, tese, conclusão, respiro depois de cena densa.
- **Deve conter:** enquadramento (close, médio, aberto) · para onde olha · um gesto ou ação ·
  motivo de não haver nada por cima.
- **Variações:**
  - V1 `G` plano médio fixo, push-in lento 1,00 → 1,04.
  - V2 `G` dois ângulos alternando no corte de assunto.
  - V3 `G` plano aberto com cenário que carrega significado (quadro, tela ao fundo, objeto).
- **Humano:** olhar na lente para tese e CTA; fora da lente para lembrança ou dúvida. Mão que conta
  ("um", "dois") ajuda a lista sem precisar de texto.
- **Erros comuns:** câmera limpa por preguiça em trecho que pedia dado; mais de ~8 s sem nada novo
  em short.
- **Efeitos:** 5 zoom digital.
- **Caminho B:** sem gravação → `camera-espaco` com foto estática e tipografia.

### `camera-enfase` — punch-in na frase

- **Quando:** frase-chave, pergunta retórica, revelação, punchline de `quebra`.
- **Deve conter:** a frase exata · escala alvo (até ~1,12) · duração (2–3 s) · se volta ou corta.
- **Variações:**
  - V1 `G` punch-in seco no início da palavra.
  - V2 `G` push-in lento ao longo da frase inteira.
  - V3 `G` corte no zoom para outro ângulo (efeito 9).
- **Humano:** pausa curta antes da palavra; reação contida (sobrancelha, meio sorriso) vale mais
  que gesto grande.
- **Erros comuns:** ênfase em toda frase (perde valor); zoom que corta queixo ou mão do gesto.
- **Caminho B:** gravação em baixa resolução → `camera-espaco` com a frase em tipografia.

### `camera-motion` — humano + um elemento

- **Quando:** reforçar termo, número curto, nome de ferramenta, sigla.
- **Deve conter:** **o único** elemento · posição fora do rosto · palavra que o dispara · saída.
- **Variações:**
  - V1 `L` chip/pílula com o termo.
  - V2 `L` número com contador curto.
  - V3 `I` logo ou ícone real da ferramenta citada (de biblioteca pública ou asset oficial).
  - V4 `L` traço que sublinha ou aponta (efeito 14 rabisco vivo).
- **Humano:** pode apontar para o lado do elemento; o elemento obedece ao gesto, não o contrário.
- **Erros comuns:** dois elementos ao mesmo tempo; texto entrando antes da palavra; elemento
  sobre a boca.
- **Caminho B:** sem espaço livre no quadro → `camera-espaco`.

### `camera-espaco` — câmera deslocada, texto grande

- **Quando:** pergunta, frase-tese, título de capítulo, dado central.
- **Deve conter:** lado da câmera · escala (1,15–1,25) · texto exato · tempo de leitura.
- **Variações:**
  - V1 `L` frase inteira em tipografia grande.
  - V2 `L` palavra por palavra no ritmo da fala.
  - V3 `L` lista que empilha (cada item na sua palavra).
- **Humano:** olha para o texto no início e volta para a lente na conclusão.
- **Erros comuns:** texto que repete a fala inteira; mais de duas linhas no 9:16.

### `aula` — conteúdo ~70% + câmera ~30%

- **Quando:** conceito em etapas, fluxo, comparação, framework, lista explicada.
- **Deve conter:** divisão e lado · cada elemento ligado ao passo falado · estado final legível.
- **Variações:**
  - V1 `L` fluxo que se monta caixa a caixa (efeito 11 revelação).
  - V2 `L` comparação dois lados que se revelam alternados.
  - V3 `L` checklist que marca depois da evidência (efeito 7).
  - V4 `L` gráfico com eixos fixos (efeito 10).
  - V5 `I` diagrama com ilustrações por etapa.
- **Humano:** card da câmera reage — olha para o painel no passo novo, volta à lente na síntese.
- **Erros comuns:** painel inteiro aparece de uma vez; card cobre o elemento que está sendo
  explicado; no 9:16, painel ilegível (vira em cima/embaixo).
- **Caminho B:** sem câmera → `cena:diagrama` com a mesma montagem.

### `demo` — tela real dominante

- **Quando:** ferramenta, tutorial, notícia, pesquisa, documento, prova.
- **Deve conter:** tela ou print **real** · região que prova a fala · marca-texto exato · canto do card.
- **Variações:**
  - V1 `G` print estático com zoom lento e marca-texto.
  - V2 `G` gravação de tela com cursor e zoom no campo (efeito 3 dentro do app).
  - V3 `G` mural de fontes que converge para uma (efeito 8).
  - V4 `G` mockup de celular para app mobile (efeito 6).
- **Humano:** card pequeno, muda de canto para não cobrir o campo; olha para a tela quando aponta.
- **Erros comuns:** interface recriada sem asset; print cortado sem a data ou fonte; dado de
  cliente visível.
- **Caminho B:** sem acesso à ferramenta → `cena:diagrama` do fluxo, rotulado como esquema.

### `cena` — conteúdo em tela cheia, sem pessoa

- **Subtipos:** `diagrama` · `tipografia` · `print` · `dado` · `objeto` (objeto 3D ou foto recortada).
- **Quando:** fluxo complexo, documento que precisa ser lido, clímax, motion explainer inteiro.
- **Deve conter:** subtipo · o que se monta e em que ordem · ponto de atenção final · tempo de leitura.
- **Variações:**
  - V1 `L` diagrama que se constrói com a fala.
  - V2 `L` tipografia cinética (palavra-golpe, decodificação).
  - V3 `L` contador, barra ou comparação numérica.
  - V4 `I` objeto-metáfora em 2.5D (camadas recortadas com parallax).
- **Humano:** `—`. A voz carrega a presença; se a cena passar de ~10 s em vídeo com apresentador,
  volte à câmera ou use `motion-humano`.
- **Erros comuns:** cara de slide (só opacidade, sem construção); três níveis de texto disputando.

### `broll` — imagem em tela cheia, fala por baixo

- **Origem:** `filmado` · `banco` (licença registrada) · `gerado` (imagem estática animada).
- **Quando:** metáfora, virada, abertura de bloco, respiro visual.
- **Deve conter:** origem e licença · o que a imagem **significa** na fala · movimento (pan, zoom, parallax).
- **Variações:**
  - V1 `G` b-roll filmado do cotidiano de trabalho (mesa, tela, reunião).
  - V2 `I` imagem gerada como metáfora física concreta, com parallax 2.5D.
  - V3 `I` colagem de papel recortado (efeito 13).
  - V4 `P` vídeo gerado em movimento — só com pedido do responsável e depois de testar V2.
- **Humano:** `—`, ou a mão/silhueta da própria pessoa em ação (b-roll de si).
- **Erros comuns:** b-roll genérico de banco ("gente sorrindo no notebook"); texto dentro da
  imagem gerada; metáfora que precisa de legenda para ser entendida.

### `transformacao` — mudança que carrega significado

- **Quando:** antes → depois, caos → ordem, silo → sistema, card → tela cheia.
- **Deve conter:** estado inicial · estado final · o que a mudança significa · duração (0,9–1,2 s).
- **Variações:**
  - V1 `L` elemento cresce até virar tela cheia.
  - V2 `L` câmera encolhe até virar card dentro do diagrama.
  - V3 `L` peças dispersas se encaixam (efeito 1 órbita, ou montagem).
  - V4 `L` dado errado corrigido na tela (glitch que corrige).
- **Erros comuns:** transformação decorativa em cena sem mudança de ideia; mais de uma por minuto.

### `ilustracao` — figura desenhada que explica

- **Estilos:** traço (linha única, sem palavras na figura) · colagem · isométrico · personagem/mascote.
- **Quando:** conceito abstrato, processo invisível, analogia, humor visual.
- **Deve conter:** estilo · o que a figura explica · estado inicial → ação → final · onde o texto
  entra (fora da figura).
- **Variações:**
  - V1 `L` traço que se desenha acompanhando a fala.
  - V2 `I` ilustração gerada animada em camadas.
  - V3 `I` personagem/mascote reagindo à fala (surpresa, ajuste, aponta) — apoio, nunca narrador.
  - V4 `L` isométrico que monta o sistema peça por peça.
- **Humano:** `—`, ou em card reagindo ao desenho.
- **Erros comuns:** ilustração fofa demais para o tema; mascote explicando o óbvio; texto
  desenhado dentro da figura.

### `motion-humano` — a pessoa dentro da animação

- **Quando:** quer presença humana **e** explicação visual no mesmo quadro; abertura e fechamento
  de explainer; thumbnail viva.
- **Deve conter:** técnica de integração · camadas (fundo, pessoa, elementos) · o que a pessoa faz
  com o elemento · como sai.
- **Variações:**
  - V1 `G` recorte da pessoa sobre fundo desenhado (efeito 12 chroma, ou recorte).
  - V2 `I` foto da pessoa como adesivo em colagem (borda, sombra, giro), com elementos animados ao redor.
  - V3 `G` pessoa "segura" ou empurra um elemento (gesto gravado pensando no elemento).
  - V4 `G` elemento sai da tela e passa à frente da pessoa (efeito 4 saindo da tela).
  - V5 `G` pessoa sobre diagrama, diagrama reage ao gesto.
- **Humano:** gesto **planejado na gravação** — anotar no roteiro antes de gravar, porque não se
  inventa depois.
- **Erros comuns:** halo e borda cortada no recorte; foto cortada por divisor; rosto deformado
  em imagem gerada; elemento sobre o rosto.
- **Caminho B:** recorte ruim → V2 (foto adesivo), que não depende de máscara perfeita.

## 2. Cena de `quebra` (humor) — mecanismos prontos

Timing, som e o que evitar: [`tom-audiovisual.md`](tom-audiovisual.md) §4.

Toda `quebra` usa um destes mecanismos e reforça a cena vizinha (regras em `tabela-de-cenas.md` §4).

| Mecanismo | Como vira cena | Tipo comum |
| --- | --- | --- |
| Expectativa × realidade | dois quadros lado a lado: o que o processo promete, o que o dashboard mostra | `aula` V2 |
| Literalização do jargão | o termo vira objeto: "funil vazando" como funil pingando dados | `ilustracao` / `broll` V2 |
| Exagero técnico | a falha levada ao limite plausível: 47 abas de UTM abertas | `cena:objeto` |
| Silêncio e reação | pausa, olhar para a câmera, nenhum efeito | `camera-enfase` |
| Prova contra a crença | a crença na tela, o dado real corrigindo por cima | `transformacao` V4 |

## 3. Sequências prontas por formato

Caminhos de partida. Cada linha é `função → tipo`; troque tipos à vontade, mantendo a função.

### Short / Reels 30–45 s (alcance, um critério)

1. `gancho` → `camera-espaco` (pergunta ou contradição em texto grande)
2. `tensao` → `demo` V1 (o print que prova o problema)
3. `quebra` → `camera-enfase` (reação ou punchline curta) — opcional
4. `mecanismo` → `aula` V1 (como funciona, 2–3 passos)
5. `sintese` → `camera-motion` (o critério num chip)
6. `cta` → `camera` (uma ação)

### YouTube longo 8–20 min (ensinar e decidir)

- **Abertura (0–60 s):** `gancho` `camera` → `tensao` `demo` → `contexto` `camera-espaco`
  (promessa do vídeo e mapa dos capítulos).
- **Cada capítulo (2–4 min):** `regancho` `camera-espaco` (pergunta do capítulo) → `mecanismo`
  `aula` → `exemplo` `demo` → `quebra` (1 por capítulo, opcional) → `sintese` `camera`.
- **Fechamento:** `virada` `transformacao` → `sintese` `camera` → `cta` `camera`.
- **Mundo persistente:** escolha um dialeto e um elemento recorrente (o mesmo diagrama que cresce
  capítulo a capítulo) e mantenha até o fim.

### Motion explainer 45–90 s (sem rosto ou com rosto só nas pontas)

1. `gancho` → `motion-humano` V2 ou `cena:tipografia`
2. `contexto` → `cena:diagrama` (o sistema antes)
3. `tensao` → `ilustracao` V1 (onde quebra)
4. `mecanismo` → `cena:diagrama` (como conserta, montando)
5. `prova` → `cena:dado` (número com fonte) ou `demo`
6. `virada` → `transformacao`
7. `cta` → `motion-humano` ou `camera`

### Vídeo de oferta / VSL com apresentador

Arco da `narrativa-de-oferta.md` (`roteiro-motion-design`) sobre estes tipos: `gancho` `camera`
→ `tensao` `broll` → `mecanismo` `aula` → `prova` `demo` (prova real, nunca inventada) → `cta`
`camera-motion` (oferta e prazo reais).

### Corte de aula ou live (recorte de vídeo existente)

Gravação intocada; só composição por cima: `camera` (base) + `camera-motion` nos termos +
`aula` nos trechos de lista + `camera-enfase` na frase-chave. Sem `broll` gerado que mude o sentido.

## 4. Como escolher a variação

1. Escolha a função (tabela-de-cenas §3).
2. Escolha o tipo pela pergunta "a atenção vai para mim, para o conteúdo ou dividida?".
3. Escolha a variação de menor custo que cumpre a função; suba de nível só se a cena não se
   entende sem ele.
4. Anote o `Caminho B` quando a variação depende de asset, gravação ou técnica não testada.
