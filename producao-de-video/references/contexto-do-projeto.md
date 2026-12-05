# Contexto do projeto — produção de vídeo

Esta skill funciona sem editar texto: o que é do seu negócio vem do arquivo de contexto do projeto
(`CONTEXTO-DO-PROJETO.md` na raiz, ou o caminho em `CONTEXTO_PROJETO`) e do `marca.json` (`MARCA_CONFIG`).
Se um campo faltar, o agente pergunta só o que a tarefa atual exige e oferece gravá-lo. Nunca inventa valor.

## Campos que a skill usa

| Campo | Para que serve | Exemplo neutro | Obrigatório? |
| --- | --- | --- | --- |
| `marca.nome` | nome no crachá, no cartão final e nas legendas de assinatura | Empresa Exemplo | sim, para vídeo de marca |
| `marca.site` | URL no cartão final | https://exemplo.com | não |
| `marca.tom_de_voz` | tom da locução e dos textos na tela (lido com `references/tom-audiovisual.md`) | direto e próximo | não |
| `marca.config_visual` | caminho do `marca.json` (paleta, fontes, logo) | `./marca.json` | sim, para identidade própria |
| `mercado.idioma` | idioma da fala, da legenda e da transcrição (`IDIOMA_FALA`) | pt-PT | sim |
| `mercado.paises` | decide plataformas, limites de anúncio, direito de citação e rótulo de IA | Portugal; México | não |
| `canais.ativos` | onde o vídeo será publicado (define formato, zonas e CTA) | YouTube, Reels, LinkedIn | sim, para formato |
| `operacao.repositorio_ativos` | pasta de mídia (`ATIVOS_DIR`) | `./ativos` | não |
| `operacao.regras_do_projeto` | regras de gasto, dado externo, aprovação e publicação | `REGRAS.md` | não |
| `video.registro_visual` | documento de regras visuais do vídeo (cores, componentes, zonas), copiado como `frame.md` | `docs/visual-video.md` | não |
| `video.sons_por_uso` | pasta `SFX Padrão/` com `sons-por-uso.json` (`AUDIO_DIR`) | `ativos/audio/SFX Padrão` | não |
| `video.biblioteca_efeitos` | pasta de efeitos com `Aprovados/` e `Em avaliação/` (`EFEITOS_DIR`) | `ativos/efeitos` | não |
| `video.habilidades_criativas` | documento de direção, continuidade e avaliação criativa | `docs/criativas.md` | não |
| `video.ficha_gravacao` | configuração do set e do software de gravação (cenas, perfis, medidas do layout) | `docs/gravacao.md` | não |
| `video.apresentador` | nome, cargo e @ de quem aparece (crachá e voz) | Nome Sobrenome · Cargo · @perfil | não |

**Sem o campo:** `marca.config_visual` ausente = paleta e fonte neutras do contrato (aviso no stderr, o vídeo
renderiza e a conferência de marca fica pendente); `video.sons_por_uso` ausente = cada efeito cai no som sintetizado
de sempre; `video.biblioteca_efeitos` ausente = só os componentes de `modelos/`, e efeito novo é teste, não peça
publicada; `operacao.regras_do_projeto` ausente = pergunte antes de gastar, baixar ou publicar qualquer coisa.

## Variáveis de ambiente dos scripts

| Variável | Descrição | Padrão |
| --- | --- | --- |
| `PROJETO_RAIZ` | raiz do projeto do usuário | diretório atual |
| `ATIVOS_DIR` | pasta de ativos (mídia, logos, sons, fontes, gravações) | `$PROJETO_RAIZ/ativos` |
| `MARCA_CONFIG` | caminho do `marca.json` | `$PROJETO_RAIZ/marca.json`; sem ele, paleta neutra e aviso |
| `CONTEXTO_PROJETO` | caminho do contexto | `$PROJETO_RAIZ/CONTEXTO-DO-PROJETO.md` |
| `AUDIO_DIR` | pasta de áudio com `SFX Padrão/` e `SFX Sintetizados/` | `$ATIVOS_DIR/audio` |
| `EFEITOS_DIR` | biblioteca de efeitos | `$ATIVOS_DIR/efeitos` |
| `GRAVACOES_DIR` | gravações brutas (detectar partes, lote de aulas) | `$ATIVOS_DIR/gravacoes` |
| `SFX_FONTES` / `SFX_PACOTE_V2` / `SFX_COPIA_LOCAL` | pacotes de som baixados / pacote do estilo `aula-v2` / cópia local do padrão | `$ATIVOS_DIR/sfx-fontes` e derivados |
| `ACERVO_MIDIA_SCRIPTS` | pasta de scripts da skill `acervo-de-midia` (gerador de trilha) | `../acervo-de-midia/scripts` |
| `VIDEO_SCRIPTS` | pasta `scripts/` desta skill, quando o mixer roda copiado para o projeto | `../../scripts` a partir do modelo |
| `WHISPER_VENV` | ambiente Python com faster-whisper | `~/.local/share/video-skills/venv-whisper` |
| `IDIOMA_FALA` | idioma falado na transcrição | `pt` |
| `TOM_REF_IMG` | quadro de referência do tom de pele (recorte do rosto) | `$ATIVOS_DIR/tom-de-pele/referencia.png` |
| `TOM_REF` | `R,G,B,C` da referência do equalizador antigo | números de partida |
| `WEBCAM_BOX` | `x,y,w,h` da câmera dentro da gravação | exemplo de OBS 1080p (confira com um quadro seu) |
| `GLOSSARIO_TRANSCRICAO` | JSON de nomes, marcas e cacoetes de fala do seu idioma | `$ATIVOS_DIR/glossario-transcricao.json` |
| `CORES_POR_MODULO` | JSON de cor por módulo e por sigla (aulas em série) | `$ATIVOS_DIR/cores-por-modulo.json` |
| `OCR_BIN` | binário de OCR compilado (macOS/Vision) | `~/.local/share/video-skills/ocr` |

Chave de API, token e senha ficam no gerenciador de segredos do usuário, nunca no contexto, no `marca.json` nem na pasta do projeto.

## O que a skill ensina e onde está

| Ensino | Onde fica |
| --- | --- |
| O modelo escreve código que desenha cada quadro e grava em MP4; não é modelo de vídeo | HyperFrames (HTML + GSAP + render no Chrome); skill `hyperframes` |
| Passos: planejar/roteirizar → código → renderizar no navegador → **conferir e corrigir** → MP4 → voz e música opcionais | tabela de etapas do `SKILL.md`; o passo de conferir é `scripts/verificar_video.py` |
| Esforço **alto** ou acima para o vídeo final | etapa 0 do fluxo; é recomendação por vídeo, não configuração |
| Modelo mais barato serve para triagem; o principal para produção e crítica | escolha do usuário por vídeo |
| O modelo não faz voz natural, música realista nem filmagem; uma extensão ou serviço cobre | ver "Voz, música e vídeo generativo" |

## Voz, música e vídeo generativo

Qualquer serviço pago de terceiro (voz, música, vídeo generativo) envia texto e mídia para fora do projeto e tem
termos comerciais próprios: **gasto e dado externo são decisão do usuário**, com termos lidos e licença arquivada.

| Necessidade | Caminho padrão | Pendência |
| --- | --- | --- |
| Voz de quem apresenta | recorte real da gravação, cortado na pausa natural e tratado | — |
| Voz de locução nova | serviço de TTS escolhido pelo usuário (com licença comercial e o idioma do mercado verificados) ou TTS local da CLI (`npx hyperframes tts`, Kokoro-82M): a lista de vozes e a qualidade **no seu idioma** precisam de teste de uma frase antes de decidir | baixar modelo exige aprovação |
| Legenda com tempo por palavra | `scripts/transcrever.py` (Whisper local, faster-whisper); serviços em nuvem também transcrevem, mas enviam o áudio para fora | preparar a máquina (abaixo) |
| Música | faixas com licença arquivada, busca em acervos livres (Openverse/Commons) e kit de efeitos sintetizados, pela skill `acervo-de-midia` | — |
| Música/som por IA | só com termos comerciais arquivados; pesos de uso não comercial (ex.: AudioCraft) são proibidos em peça publicada | decisão do usuário |
| Vídeo generativo | só b-roll sem rosto nem logo, com revisão humana, licença arquivada e rótulo de IA onde a plataforma ou a lei do mercado exigir | decisão do usuário |

## Estrutura de pasta de um projeto de vídeo

```
<projeto>/
  roteiro.md               # saída do roteiro-motion-design
  frame.md                 # cópia do registro visual de vídeo do projeto (video.registro_visual)
  index.html               # composição (um palco 1920x1080 escalado para os dois formatos)
  assets/                  # mídia resolvida (slides PNG, webcam graduada, B-roll, logo, fonte, mix de áudio)
  renders/                 # saída; comprimir antes de mover para a nuvem
  verificacao/             # folha de contato e relatório da etapa 6
```

Se a pasta do projeto é sincronizada com a nuvem, `node_modules` e renders brutos não devem ir para ela: construa
em pasta temporária e copie só o MP4 final e o código-fonte.

## Lições técnicas medidas (valem para qualquer vídeo)

- Elemento criado por JS sem `position:absolute` cai no fluxo da página e aparece no canto (o helper `el()` já põe).
- `fromTo` do GSAP desenha o estado inicial **na criação**: anéis de pulso apareciam desde 0 s — use `immediateRender: false` em tudo que começa tarde.
- Caixa de cartela visível antes do texto (o fade estava só nas palavras): esconda o contêiner até o tempo dela.
- `verificar_video.py` acusa "arco de energia plano" e silêncio: resolva com envelope de volume da música por cena e um riser curto no buraco.
- Cartela pequena sobre preto puro é lida como **quadro preto** pelo detector: ponha um brilho da cor da marca no fundo.
- Elemento que entra depois do início da cena nasce com `opacity:0` no CSS: com `immediateRender:false`, o estado antes do tween é o do CSS.
- Imagem de domínio público em duotom sob texto fica escura demais: `filter: blur(0.8px) brightness(1.9) contrast(1.15)` no `<video>`; o desfoque também tira o pico de bitrate que o verificador acusa.
- **Num vídeo falado, golpe só pousa com buraco:** a música cai a 0,12 nos ~0,46 s antes do desbloqueio e o impacto sobe a −4 dB com sub-drop (+5,5 LU). Os acentos sob a fala (pills, cartão) ficam baixos de propósito; o aviso de "não pousa" neles é aceito.
- Gravação cuja câmera troca para tela cheia por uma fusão do próprio gravador: **congele o último quadro bom** (`tpad=stop_mode=clone`) durante o movimento e retome a fala sincronizada.
- Montagem da fala: trechos cortados por palavra (`transcrever.py`), cada um com fade de 8 ms/30 ms, colocados com `adelay`; o vídeo do rosto de cada trecho vai até o início do próximo (sem preto entre cortes).
- Referência no navegador sem baixar: abrir o vídeo, `video.currentTime` + `drawImage` em canvas a cada 2 s (e a cada 0,25 s nas transições) e montar a grade numa camada sobre a página; o mosaico de storyboard de um vídeo longo tem 1 quadro a cada 10 s e não serve.
- Slide como prova visual: `pdftotext` página a página nos PDFs do material, filtrando páginas de pouco texto com funil, fluxo, jornada, arquitetura, integração, stack; **descarte páginas de imagem extraída de terceiros**. Destaque: escala 1,9, origem embaixo, `zIndex` acima dos vizinhos, os outros a 50%; a doca precisa caber fora da área do rosto.
- Tradução de uma referência para a marca: troque papel, serifa e traço da referência pelos equivalentes da marca; copie a linguagem de gesto (ex.: rosto em tela cheia que **encolhe para cartão** enquanto outro cartão desliza), não a aparência.
- Kit de vídeo de uma marca (quando existir): tela escura chapada, **uma faixa lateral de ~124 px** por tela, **logo no canto oposto à faixa**, câmera em círculo ou retângulo 3:4; uma faixa por cena entrando pela borda (0,45 s) e saindo antes do corte. Com fundo chapado o vídeo comprime pouco e o aviso de bitrate relativo é aceito.

## Preparar a máquina (o projeto sincroniza; o ambiente não)

| Peça | Como fica pronta | Autorização |
| --- | --- | --- |
| ffmpeg / ffprobe | `brew install ffmpeg` (macOS) ou o gerenciador do seu sistema | instalação local |
| CLI HyperFrames | versão fixada nos `package.json` dos modelos (`hyperframes@0.8.106`, via `npx --yes`) — baixa o pacote | download: decisão do usuário |
| Whisper local | venv Python 3.12 com faster-whisper em `WHISPER_VENV` e modelo em `~/.cache/huggingface` | download de modelo: decisão do usuário |
| Plugin de corte viral (opcional) | só se o usuário já o usa; a seleção de cortes é da skill `cortes-de-video`. Setups desse tipo podem instalar dependências com versões incompatíveis (ex.: PyAV): fixe a versão que a transcrição aceita e nunca copie o código do plugin para o projeto se o repositório não declara licença | instalação por máquina |

O verificador (`scripts/verificar_video.py`) roda só com ffmpeg; lint, check, render e a prova de fala
(`transcrever.py`) precisam do CLI e do Whisper.

## Efeitos por tipo de cena (`biblioteca-de-cenas.md`)

Confira a pasta `Aprovados/` da sua biblioteca antes de usar: a lista muda quando o responsável promove um efeito.
Exemplos de efeito e função que os modelos já trazem: **fluxo entre sistemas** (cena de diagrama, mecanismo) e
**glitch que corrige** (quebra "prova contra a crença"), em `modelos/apresentador-mista/componentes/`; **feixes de
luz com dispersão** (transição de capítulo, revelação, cartão final) no `index.html` do mesmo modelo.

## Regras de produção registradas (as regras completas estão no `SKILL.md`)

- Vídeo que abre com gravação começa com zoom out no rosto de quem fala.
- Fala montada de trechos exige frases completas, corte em silêncio medido, transcrição da voz montada como relógio e prova final por transcrição do MP4 (as 5 regras de montagem).
- Tom de pele de referência por trecho, em vez de cor fixa por cima (a cor fixa errava 6–14 ΔE nas gravações medidas).
- Nunca duas faixas no mesmo quadro.
- Som padrão por tipo de vídeo (aula, vídeo, reels); peça publicada só com efeito aprovado da biblioteca.
- Etapa de componentes (`componentes-visuais-layout`) obrigatória antes da composição gráfica.
- Elemento de borda (faixa, listras, coluna) ancorado de ponta a ponta ou num canto; refeito ao recompor para 9:16.
- Ritmo de aula gravada: um destaque, empurrão ou troca a cada 20–30 s, puxado pela fala (a regra de 2–4 s vale para vídeo curto).
- Pausa deliberada de ~0,4 s antes da virada só no dialeto `fala-construida`, em silêncio real da voz.
- Série com HUD próprio (nome da série, contador, barra de progresso): o HUD é **estilo da série** e fica isento do checklist de cromo, com o motivo no laudo.
- Cartão final: blocos empilhados com respiro de 40 px e alturas fixas; fim que o detector lê como "parado" ganha variação real (brilho que respira, logo que flutua ~12 px) em vez de redesenho.

**Decisões que ficam com o responsável:** zona segura única (os números de zona de interface variam entre as referências: confira a plataforma e o formato do seu canal); legenda de reels em 1 linha de 2–4 palavras ou o padrão atual.
