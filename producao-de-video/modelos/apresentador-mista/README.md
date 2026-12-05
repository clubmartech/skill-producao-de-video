# Modelo `apresentador-mista` — o padrão de vídeo com apresentador falando

Estrutura aprovada em produção para vídeo 16:9 de ~60 s com um apresentador: colagem (brilho de cor da marca, cartões claros, túnel de anéis, B-roll, doca de slides) somada a elementos de kit de marca (faixas laterais, logo no canto oposto, rosto em círculo, barra de transição, pills de contorno). O conteúdo do `index.html` é um **exemplo neutro** ("Empresa Exemplo", áreas A–F): troque textos, tempos e mídia pelos seus.

Identidade: nenhuma cor, fonte ou logo está escrita à mão. O HTML usa variáveis `--marca-*` e `--fonte-*` declaradas no bloco `/*MARCA:BEGIN*/…/*MARCA:END*/`; `python3 <skill>/scripts/aplicar_marca.py <pasta-do-projeto>` reescreve o bloco a partir do `marca.json`, copia logo, símbolo e fonte e gera as faixas em `assets/`. Se o seu projeto tem regras visuais próprias (campo `video.registro_visual`), elas vencem este README.

## Arquivos

| Arquivo | O que é |
| --- | --- |
| `index.html` | a composição aprovada (HyperFrames + GSAP). Copie para a pasta do projeto e troque textos, tempos e mídia |
| `montar_midia.py` | recebe **frases completas** (`FRASES`: início da 1ª palavra, fim da última), **ajusta cada borda ao silêncio real** e avisa quando não há pausa, deixa cada trecho com **quadros inteiros**, **equaliza o tom de cada trecho a uma referência fixa** (calor, luz e contraste medidos no rosto; 2ª passada até ficarem a ≤ 3% entre si), recorta a webcam com a **cor viva**, gera `cam.mp4` e a voz a **−16 LUFS** (ganho calculado) |
| `mixar.py` | voz como régua (−16 LUFS), cama `trilha_sintetizada.py fala` a ~−14 LU sob a voz, efeitos no grupo que abaixa sob a fala, mapa `EV` ancorado no pico; normaliza a −14 LUFS. Com `mix.json` na pasta do projeto, troca `EV`, `DUR`, tipo de som e envelope (usado pelo `apresentador-mista-9x16`); completa a voz com silêncio até `DUR` |
| `medir_cama.py` | mede música × voz por trecho de fala (alvo −12 a −18 LU) |
| `hyperframes.json`, `package.json` | versão fixada da CLI (0.8.106) |
| `componentes/` | blocos prontos (fluxo entre sistemas, glitch que corrige, X de bloqueio) para encaixar no `index.html` |

Mídia que o `index.html` espera em `assets/`: `cam.mp4`, `rosto-cheio.mp4`, `mix.wav` (dos scripts), `galaxia.mp4` (B-roll de fundo, ex.: imagem de domínio público em duotom, via `acervo-de-midia`), `slide1–6.jpg` (diagramas do seu material, ver abaixo), `logo-escuro.svg`, as faixas `faixa-geo-esq/dir.svg` e `faixa-listras-esq/dir.svg` (geradas por `aplicar_marca.py` ou substituídas pelas do seu kit) e a fonte da marca.

## Estrutura (o que torna o modelo reconhecível)

1. **Abertura com zoom out no rosto** (0–0,9 s): o primeiro quadro é o rosto de perto; ele abre até o cartão 3:4 à esquerda. Logo, faixa e texto entram **depois** do zoom.
2. **Gancho de contradição** com botões das áreas: entram pela lateral, pousam inclinados **sem se cobrir**, tremem no "complexo" e se alinham em grade ligada por linhas — cada um **mantém a cor do seu tema**.
3. **Rosto em tela cheia que encolhe para o cartão**, com etiqueta de nome em botão escuro: "Nome do apresentador · Cargo · @perfil". Cartão claro desliza ao lado.
4. **Janela de interface** (cartão claro com barra de título) + rosto em **círculo** no canto: barras, lacuna, lista que entra item a item na palavra dita. Número ilustrativo leva "Exemplo ilustrativo".
5. **Túnel de anéis** para a virada: rosto ao centro, uma palavra grande na cor da marca (rótulo claro).
6. **B-roll em tela cheia** com frase grande e rosto em círculo no canto; escurece antes do corte.
7. **Mapa que desbloqueia** (o único exagero): nós em cores de apoio, linhas que se desenham, cadeado que abre, clarão curto, cada nó brilha na própria cor.
8. **Doca de slides**: diagramas reais do seu material, **um em destaque por vez (escala 1,9)** em sincronia com a fala, os outros a 50%; o rosto sobe para o destaque não encostar.
9. **Cartão final escuro com feixes de luz** (ver "Efeitos"): os feixes atravessam e acendem o logo; depois a frase de assinatura, o botão de chamada e a URL.

Em todas as cenas: **uma faixa lateral** entra pela borda e sai antes do corte; o **logo** fica no canto oposto à faixa; **nunca duas faixas no mesmo quadro** — nem a barra de transição sobre a faixa da cena, nem faixa do modelo sobre gravação que já traz a sua; **rótulo em pill de contorno** acima do título, com ~84 px de respiro; **nada some cortado** (saída animada de 0,28 s); trocas de frase em sequência.

## Texto
- Maiúscula só na primeira palavra e nas palavras-chave; siglas em caixa alta (ajuste ao guia de estilo do seu projeto). A palavra-chave vai na cor clara da marca (`--marca-clara`); **título na cor da marca → rótulo claro**.
- **Título sempre na cor da marca** (clara no escuro, primária no cartão claro, com rótulo escuro). A cor de apoio vai só em botão, pill, nó, faixa e marcador — nunca no título.
- **Som de efeito sem tom** (sem `conexao`, `sucesso`, `tick` em entrada de slide ou de item): use os de movimento — `entrada-whoosh` para slide/cartão chegando, `pouso-leve` para pill/item, `pouso` para o fecho.
- Uma informação por quadro (o título não repete o que as pills dizem). Itens da mesma lista sempre no mesmo estilo.
- Não cite quantidades (módulos, aulas, clientes) que mudam: use só o que o contexto do projeto traz com fonte.

## Diagramas para a doca
Use páginas do **seu** material (PDF de aula, apresentação) que mostrem funil, arquitetura, fluxo ou ciclo. Extraia com `pdftoppm -r 60` e reduza a 720 px. **Não use página marcada como imagem de terceiros sem licença.** Escolha o diagrama que bate com a palavra dita.

## Sincronia (a regra que reprovou o primeiro teste)
1. Escolha trechos que são **frases inteiras** e que, lidos em sequência, contam a ideia sem buraco.
2. Rode `montar_midia.py`; todo "!!" (borda sem silêncio) obriga a mudar o trecho — comece na palavra seguinte ou junte com o trecho vizinho.
3. **Transcreva a voz montada** (`transcrever.py tmp/voz.wav`) e use **esses** tempos no `index.html` (objeto de tempos por palavra) e no `EV` da mix. Nunca reuse tempos da gravação original somando deslocamento.
4. Texto, botão e título entram **na palavra que os diz** (ou depois), nunca antes; rótulo de cena pode entrar com a frase.
5. No fim, transcreva o áudio do MP4 e leia: é a prova de que nada foi cortado e de que o texto tem nexo.

## Passo a passo para um vídeo novo
1. Roteiro (`roteiro-motion-design`) com a fala real: transcreva a gravação (`scripts/transcrever.py`) e escolha os trechos por palavra.
2. Preencha `SEG` em `montar_midia.py` (saída, início e fim na gravação) e rode. Confira o recorte da webcam da gravação nova (x, y, tamanho) e se há câmera em tela cheia no começo.
3. Rode `mixar.py` de dentro da pasta do projeto (a pasta de áudio vem de `AUDIO_DIR` ou `$ATIVOS_DIR/audio`). Preencha `EV` com os instantes visuais (o script ancora pelo pico) e rode; `medir_cama.py` deve dar a música entre −12 e −18 LU sob a voz.
4. Ajuste o `index.html`: textos, tempos (`HL` da doca, trocas `troca(...)`, `faixa(...)`, posições `P` do rosto), cores de apoio do vídeo (variáveis `--marca-apoio-N`, ajustáveis no `marca.json` em `cores.apoio`). Antes, rode `aplicar_marca.py`.
5. `npx hyperframes lint` · `check` (**sem sobreposição de texto**) · `snapshot` nas trocas · render · `verificar_video.py --folha folha.jpg --html index.html` (sincronia, susto e anti-slides) · olhar cada quadro.

- **Som:** `mixar.py` usa o padrão de sons do tipo `video` (`SFX Padrão/`, `sons_padrao.py`) e grava `instante_original` no `SFX_MAP.json`. Depois do render: `sincronizar_efeitos.py video.mp4 proj/SFX_MAP.json --aplicar` → remixar → remontar o MP4.

## Efeitos
Exceções ao "glitch e vazamento de luz são clichê" de `references/regras-de-movimento.md`, valendo só do jeito descrito aqui.

| Efeito | Onde está | Quando usar | Mídia em `assets/` (origem: seu kit de marca) |
| --- | --- | --- | --- |
| **Cartão final com feixes de luz com dispersão**  | já no `index.html` (`#fim`) | sempre — é o cartão final do modelo | só `logo-escuro.svg` (do `marca.json`) |
| **Fluxo entre sistemas**  | `componentes/fluxo-entre-sistemas.html` | a fala une ou integra sistemas (CRM ↔ ERP, dado indo do GA4 para a automação); no lugar do slide da doca nesse trecho | ícones do seu kit (um por sistema) como `icone-*.svg` e um `no-infinito.svg` limpo (comando no componente) |
| **Glitch que corrige**  | `componentes/glitch-que-corrige.html` | **só quando conta uma história**: algo errado que se corrige (crença → fato, "inconsistentes" → "confiáveis"); uma vez por vídeo | nenhuma (a fonte da marca já está em `assets/`) |

- **Cartão final:** feixes na cor da marca, uma de apoio, um quente (destaque) e um núcleo branco, desfocados e somados em `screen`, cruzam o logo em ~0,8 s; o logo começa em relevo escuro e uma máscara que segue o feixe o acende e o deixa aceso. Texto entra depois do feixe (F + 1,0 / 1,3 / 1,6). Vivo até o fim: feixe largo e suave + brilho da marca respirando + pulso do botão. Logo sem rebote (empurrão 0,96 → 1 na duração toda). Um clarão só (os 5 feixes passam em 0,14 s). Só CSS + GSAP: nada de canvas, rAF ou transição CSS. Som: `whoosh-longo` com o pico em F + 0,8 (feixe no logo) e `pouso-leve` em F + 1,4 (botão) — já no `mixar.py`. Duração mantida (4,6 s).
- **Componentes com canvas** pintam no `onUpdate` da **própria timeline** (bloco `PINTORES`, uma vez por composição; no `onUpdate` de um tween-âncora o quadro sai atrasado — lição de produção), como função pura do tempo. Coloque o `#fluxo` como **primeiro filho da cena** (canvas transparente na frente do título faz o `check` acusar texto coberto).
- **Fluxo:** nós de 236 px com ícone de 204 px e rótulo de 40 px (tamanhos menores foram criticados como pequenos); pacotes saem na palavra (no máx. 3 com `zap`), os outros só mantêm a cena viva.
- **Glitch:** até 3 golpes de 0,18 s, ≥ 0,35 s entre eles (≤ 3 clarões/s); o último troca a frase e é o mais forte; `glitch.wav` no pico (golpe + 0,08 s). Cores de apoio só no clarão.
