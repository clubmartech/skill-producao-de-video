# producao-de-video

> Skill para agentes de IA (Claude Code, Codex, Antigravity e outros que leem `SKILL.md`) · grupo **Vídeo**
> Autor: **Dionatha Rodrigues - Club Martech** · licença MIT

Produzir um vídeo de ponta a ponta, do roteiro ao MP4 conferido: a IA escreve o código que desenha cada quadro (HyperFrames), renderiza no navegador, se confere por medição e por olhar os quadros, corrige e só então entrega — com mídia do acervo, voz, trilha e efeitos.

**Quando usar.** Use para "faz o vídeo", "produz o vídeo do roteiro", "do roteiro ao MP4", "copia o estilo desse vídeo", "vídeo em reels e horizontal", "o vídeo ficou com defeito, corrige", "edita a aula", "faz um short/reels da aula", "dubla". Conduz o fluxo e usa `hyperframes` como executor.

**Quando não usar.** NÃO use para só o roteiro (`roteiro-motion-design`), mídia ou som avulso (`acervo-de-midia`) nem ajuste num projeto já pronto (`hyperframes`).

Funciona para qualquer empresa, nicho, mercado e país: o que é do seu negócio vem da configuração abaixo,
não do texto da skill.

## Como usar

1. Instale o HyperFrames, o ffmpeg e o Node, e abra o agente na raiz do projeto (onde estão o CONTEXTO-DO-PROJETO.md e o marca.json com paleta, fontes e logo).
2. Entregue o roteiro aprovado em tabela de cenas, com a duração e o canal de destino, e informe a mídia disponível (gravação, imagens, trilha).
3. Peça o vídeo; a skill planeja, compõe, renderiza, mede com o verificador e olha a folha de contato quadro a quadro, aplicando o checklist de cromo de página, antes de entregar.
4. Revise o laudo (números medidos, quadros olhados, o que ninguém ouviu) e assista ao MP4 antes de publicar.

## Exemplo

**Pedido ao agente:**

> Produz o vídeo vertical de 30 s do roteiro da cafeteria artesanal de Lisboa que explica como a torra muda o sabor, com a gravação do barista, a trilha e as legendas.

**O que você recebe:**

MP4 1080x1920 de 30 s, com plano de edição e tabela de mídia; laudo da etapa 6 com a saída do verificador (resolução, ritmo, fim parado, sincronia dos golpes a ±45 ms), uma frase por quadro da folha de contato, checklist de cromo de página sem nenhum 'sim', crítica com nota por um agente que não fez o vídeo (todas as notas a partir de 8) e a lista do que não foi ouvido.

**Script da skill, para conferir instalação e opções** — rode dentro da pasta da skill (`producao-de-video/` neste repositório ou `~/.claude/skills/producao-de-video/` depois de instalar):

```bash
python3 scripts/verificar_video.py --help
```

## O que vem no repositório

```
SKILL.md
modelos/
  apresentador-mista/
  apresentador-mista-9x16/
  edicao-de-aula/
  shorts-reels/
references/
  biblioteca-de-cenas.md
  camadas-de-direcao.md
  catalogo-efeitos-editoriais.md
  catalogo-prompts.md
  componentes-edicao-reels.md
  contexto-do-projeto.md
  critica-com-nota.md
  direcao-editorial.md
  direcao-filmes-elaborados.md
  direcao-por-termo-e-numero.md
  dublagem-e-legenda-em-outro-idioma.md
  edicao-youtube-longo.md
  estilo-de-referencia.md
  estilos-por-contexto.md
  estilos-reels-apresentador.json
  grade-de-cor.md
  gravacao-e-cenario.md
  guia-de-prompt-hyperframes.md
  interface.md
  matriz-formato-objetivo.md
  portao-anti-slop.md
  publicacao-youtube-shorts.md
  reels-com-apresentador.md
  referencias-de-motion.md
  regras-de-movimento.md
  roteiro-por-canal.md
  tabela-de-cenas.md
  tom-audiovisual.md
  tom-de-pele-referencia.json
scripts/
  analisar_referencia.py
  aplicar_marca.py
  conferir_exportacao.py
… e mais 16 itens
```

## Configuração

## Contexto do projeto

A skill se adapta ao seu negócio, mercado e país pelo arquivo `CONTEXTO-DO-PROJETO.md` na raiz do projeto
(ou o caminho em `CONTEXTO_PROJETO`). O modelo completo vem neste repositório
(`CONTEXTO-DO-PROJETO.modelo.md`); a skill lê só os campos abaixo. Se faltar algum, o agente pergunta só o que
a tarefa precisa e oferece gravar — nunca inventa.

| Campo | O que é / exemplo |
| --- | --- |
| `marca.nome` | Empresa Exemplo |
| `marca.site` | https://exemplo.com |
| `marca.tom_de_voz` | ex.: direto e próximo; técnico e sóbrio; divertido |
| `marca.config_visual` | caminho do `marca.json` (paleta, fontes, logo) |
| `mercado.idioma` | ex.: pt-BR, pt-PT, es-MX, en-US |
| `mercado.paises` | ex.: Brasil; Portugal; México; Estados Unidos |
| `canais.ativos` | site, blog, e-mail, Instagram, LinkedIn, YouTube, WhatsApp, comunidade, mídia paga… |
| `operacao.repositorio_ativos` | onde ficam imagens, vídeos, sons (ver `ATIVOS_DIR`) |
| `operacao.regras_do_projeto` | arquivo de regras/guardrails do projeto, se houver |
| `video.registro_visual (novo)` | ver `references/contexto-do-projeto.md` da skill |
| `video.sons_por_uso (novo)` | ver `references/contexto-do-projeto.md` da skill |
| `video.biblioteca_efeitos (novo)` | ver `references/contexto-do-projeto.md` da skill |
| `video.habilidades_criativas (novo)` | ver `references/contexto-do-projeto.md` da skill |
| `video.ficha_gravacao (novo)` | ver `references/contexto-do-projeto.md` da skill |
| `video.apresentador (novo)` | ver `references/contexto-do-projeto.md` da skill |

Detalhes, exemplos e o que acontece sem cada campo: `references/contexto-do-projeto.md` dentro da skill.

### Variáveis de ambiente

| Variável | Obrigatória | Segredo | Para que serve | Como preencher |
| --- | --- | --- | --- | --- |
| `ACERVO_MIDIA_SCRIPTS` | não | não | pasta scripts/ da skill acervo-de-midia (trilha_sintetizada.py) | padrão: pasta irmã desta skill Ex.: `../acervo-de-midia/scripts`. |
| `ATIVOS_DIR` | não | não | Pasta de ativos (imagens, vídeos, sons, logos). | padrão $PROJETO_RAIZ/ativos |
| `AUDIO_DIR` | não | não | pasta de áudio com SFX Padrão/ e SFX Sintetizados/ | padrão $ATIVOS_DIR/audio |
| `CONTEXTO_PROJETO` | não | não | Caminho do arquivo de contexto do projeto. | padrão $PROJETO_RAIZ/CONTEXTO-DO-PROJETO.md Ex.: `./CONTEXTO-DO-PROJETO.md`. |
| `CORES_POR_MODULO` | não | não | JSON opcional de cor por módulo e por sigla (aulas em série) | Ex.: `$ATIVOS_DIR/cores-por-modulo.json`. |
| `EFEITOS_DIR` | não | não | biblioteca de efeitos (Aprovados/ e Em avaliação/) | padrão $ATIVOS_DIR/efeitos |
| `GLOSSARIO_TRANSCRICAO` | não | não | JSON de nomes/marcas/termos que a transcrição erra e de cacoetes de fala do idioma | Ex.: `$ATIVOS_DIR/glossario-transcricao.json`. |
| `GRAVACOES_DIR` | não | não | pasta das gravações brutas | padrão $ATIVOS_DIR/gravacoes |
| `IDIOMA_FALA` | não | não | idioma falado na transcrição | padrão pt |
| `IGNORAR_PASTAS` | não | não | pastas ignoradas ao procurar gravações (gerar_configs.py) | Ex.: `Antigos,old`. |
| `MARCA_CONFIG` | não | não | Caminho do `marca.json` (paleta, fontes, logo). | padrão $PROJETO_RAIZ/marca.json; sem ele, paleta neutra e aviso no stderr Ex.: `./marca.json`. |
| `MB_POR_MIN` | não | não | MB por minuto médio da gravação (detectar_partes.py) | Ex.: `4.53`. |
| `OCR_BIN` | não | não | binário de OCR compilado de ocr.swift (macOS/Vision) | Ex.: `~/.local/share/video-skills/ocr`. |
| `PROJETO_RAIZ` | não | não | Raiz do seu projeto. | padrão: diretório atual Ex.: `/caminho/do/projeto`. |
| `SFX_COPIA_LOCAL` | não | não | cópia local (fora da nuvem) do SFX Padrão | Ex.: `~/sfx-local`. |
| `SFX_FONTES` | não | não | pacotes de som baixados | padrão $ATIVOS_DIR/sfx-fontes |
| `SFX_PACOTE_V2` | não | não | pacote externo do estilo de som aula-v2 | Ex.: `$SFX_FONTES/pacote-v2`. |
| `TOM_REF` | não | não | R,G,B,C da referência de tom (equalizar_tom.py) | Ex.: `165.2,110.7,97.6,44.2`. |
| `TOM_REF_IMG` | não | não | quadro de referência do tom de pele (recorte do rosto, PNG) | Ex.: `$ATIVOS_DIR/tom-de-pele/referencia.png`. |
| `VIDEO_SCRIPTS` | não | não | pasta scripts/ desta skill quando o mixer roda copiado | Ex.: `./scripts`. |
| `WEBCAM_BOX` | não | não | x,y,w,h da câmera dentro da gravação | Ex.: `1552,325,325,432`. |
| `WHISPER_VENV` | não | não | ambiente Python com faster-whisper | Ex.: `~/.local/share/video-skills/venv-whisper`. |

## Identidade visual (`marca.json`)

Os scripts e modelos visuais leem cores, fontes e logo do `marca.json` (caminho em `MARCA_CONFIG`; padrão
`marca.json` na raiz do projeto). Sem ele, usam uma paleta neutra e avisam. Partida: `marca.exemplo.json`
deste repositório. Para criar a identidade do zero, use a skill
[`identidade-de-marca`](https://github.com/clubmartech/skill-identidade-de-marca).

## Requisitos

**Programas de linha de comando**

- `ffmpeg` — `brew install ffmpeg`
- `ffprobe` — vem com o ffmpeg
- `hyperframes` — `npx hyperframes` (instala sob demanda)
- `node` — Node 20+ (`brew install node`)
- `npx` — vem com o Node
- `yt-dlp` — `brew install yt-dlp`

**Pacotes Python** (Python 3.10+)

```bash
python3 -m pip install faster_whisper numpy pillow
```

## Instalação

```bash
gh repo clone clubmartech/skill-producao-de-video
cd skill-producao-de-video
./instalar.sh                                  # Claude Code, para você (~/.claude/skills)
./instalar.sh claude --projeto ~/meu-projeto   # só num projeto (recomendado: já prepara o contexto)
```

Outros agentes: `./instalar.sh codex` (`~/.agents/skills`), `./instalar.sh antigravity`
(`~/.antigravity/skills`) ou `./instalar.sh todos`. Qualquer agente que leia `SKILL.md` com frontmatter
`name` + `description` funciona: copie a pasta da skill para onde ele procura skills.

Versão já instalada é guardada ao lado como `.<nome>.antes-<data>`; nada é apagado.

Com `--projeto`, o instalador também cria no projeto o `CONTEXTO-DO-PROJETO.md` (a partir do modelo) e o
`marca.json` (a partir do exemplo), **só se ainda não existirem**. Preencha os dois com os dados do seu negócio.

Em terminal interativo, o `instalar.sh` pergunta cada variável do `.env.example` e grava em
`~/.config/skills/skills.env` (permissão 600); as chaves de API que os scripts sabem ler do Keychain do macOS
podem ir para lá. Para carregar as variáveis em todo terminal:

```bash
echo '[ -f "$HOME/.config/skills/skills.env" ] && source "$HOME/.config/skills/skills.env"' >> ~/.zshrc
```

Prefere à mão? `cp .env.example .env`, preencha e rode `set -a; source .env; set +a` antes dos scripts.

Depois, abra uma sessão nova do agente.

## Como conferir

1. Abra uma sessão nova e peça algo que case com "Quando usar".
2. O agente deve carregar a skill `producao-de-video` (no Claude Code, `/skills` lista as instaladas).
3. Rode um script com `--help` para conferir dependências e variáveis antes do uso real.

## Skills relacionadas

Da mesma suíte (cada uma tem repositório próprio e todas estão em [`Skills`](https://github.com/clubmartech/Skills)). Sem elas, esta skill funciona e só não encaminha:

- [`acervo-de-midia`](https://github.com/clubmartech/skill-acervo-de-midia)
- [`componentes-visuais-layout`](https://github.com/clubmartech/skill-componentes-visuais-layout)
- [`cortes-de-video`](https://github.com/clubmartech/skill-cortes-de-video)
- [`ganchos-de-video`](https://github.com/clubmartech/skill-ganchos-de-video)
- [`identidade-de-marca`](https://github.com/clubmartech/skill-identidade-de-marca)
- [`imagens-de-destaque`](https://github.com/clubmartech/skill-imagens-de-destaque)
- [`infograficos`](https://github.com/clubmartech/skill-infograficos)
- [`redacao-editorial`](https://github.com/clubmartech/skill-redacao-editorial)
- [`roteador-de-skills`](https://github.com/clubmartech/skill-roteador-de-skills)
- [`roteiro-motion-design`](https://github.com/clubmartech/skill-roteiro-motion-design)
- [`skills-e-agentes`](https://github.com/clubmartech/skill-skills-e-agentes)
- [`thumbnails-youtube`](https://github.com/clubmartech/skill-thumbnails-youtube)

Complementares de terceiros, opcionais (se instaladas, a skill aproveita): `sfx`, `sound-effects`.

---

**Autor:** Dionatha Rodrigues - Club Martech · [clubmartech.com.br](https://clubmartech.com.br) · Licença [MIT](LICENSE): use, adapte e redistribua mantendo o aviso de copyright.
