# Estilos de motion por contexto e por custo de produção

Use este guia para escolher **qual estilo** serve a cada peça da sua marca e **o que é preciso para produzi-lo**, gastando o mínimo. Ele vem de 233 estilos vistos quadro a quadro numa galeria de referências de motion (uma página filtrável por produção, uso e padrão, mais um `notas.json` com o campo `classe`). A galeria é do projeto de origem e não vem nesta skill: monte a sua (ou use estas tabelas como ponto de partida) e confira o movimento no original antes de copiar uma técnica fina. A classificação foi feita a partir do texto das fichas.

## A identidade não muda; o movimento se adapta

Para Reels 9:16 que partem de fala de apresentador, use o [fluxo específico e seu catálogo de 12 estilos](reels-com-apresentador.md), que considera a disponibilidade de mídia e a área livre em torno do rosto.

Fundo escuro ou claro, cor primária da marca, fonte da marca, pills de contorno, anéis, malha na cor da marca, linhas de ligação, faixas ancoradas na borda e o mascote só em peça de marca, se a marca tiver um (`marca.json` e o registro visual de vídeo do projeto). De cada referência a gente aproveita **o movimento e o que ele significa**: um diagrama que se monta vira "o sistema se conectando"; um ponto que costura cenas vira "conectando"; uma moldura que rompe vira "sair do silo". A paleta, a fonte e as formas da referência saem; as da sua marca entram.

## Os quatro níveis de produção (do mais barato ao mais caro)

| Nível | O que é | Ferramenta | Custo em dinheiro | Na galeria |
| --- | --- | --- | --- | --- |
| **Local** | só código: HTML/CSS/SVG/GSAP, canvas, Three.js, shader, renderizado pelo HyperFrames | esta skill | zero | 178 de 233 |
| **+ Imagens** | código local + imagens estáticas (ilustração, objeto, textura, foto) | geração de imagem do Codex por destino (`acervo-de-midia/scripts/gerar_imagem_codex.py --destino story\|feed\|video\|reels-fundo\|camada`; `camada` devolve objeto recortado para parallax 2.5D) ou o acervo de imagens do projeto | baixo (assinatura do Codex) | 46 |
| **Gravação** | precisa de imagem real nossa: webcam, aula, tela, B-roll filmado | gravações do projeto, captura de tela | zero, depende de gravar | 4 |
| **Vídeo pago** | live-action, personagem realista em movimento, fluido ou fogo fotorreal | só API paga: Higgsfield (agrega Kling, Veo e outros), Runway, Veo, Kling, Sora. O Codex **não** gera vídeo | por crédito, a cada geração | 5 (todos com potencial baixo) |

**Conclusão prática:** dos 85 estilos com potencial 4 ou 5 para uma marca de serviços e conteúdo, 77 são locais, 6 pedem imagens e 2 pedem gravação. **Nenhum estilo com potencial alto exige vídeo pago.** Gasto com API de vídeo só com pedido do responsável (regras do projeto), e sempre depois de testar a alternativa barata da tabela final.

## Como gastar menos token (medido em testes)

Cada teste de 35–40 s com crítica independente custou **~315 mil a ~420 mil tokens de subagente** (motion sem fala ~315 mil; testes com fala e 3 rodadas de crítica ~360–420 mil). O que mais pesa é refazer: cada volta de render, folha e crítica custa caro. Por isso:

1. **Escolha pelo guia, não por exploração.** Pegue um estilo da tabela do contexto; não gere 3 variantes de direção num teste.
2. **Prefira esforço baixo ou médio** (coluna "Esforço"). Esforço alto é cena 3D, muitos elementos ou sincronia fina com a fala.
3. **Reaproveite o que já existe:** os modelos (`modelos/apresentador-mista`, `edicao-de-aula`, `shorts-reels`), a biblioteca de efeitos aprovados e o trecho base já cortado. Mídia montada uma vez serve a vários vídeos.
4. **Amostra antes do render** (etapa 5.5) e snapshots pontuais (`npx hyperframes snapshot --at`) em vez de render inteiro a cada ajuste.
5. **Classificação, triagem e leitura de fichas** com modelo mais leve; produção e crítica com o modelo principal.
6. **Pare na 3ª volta** (regra da skill): se ainda falta nota, o problema é de direção, e a decisão volta ao responsável.

## Lições de 6 testes (mesmo trecho de aula, estilos diferentes)

- **Fechou com nota ≥ 8:** motion sem fala "Sair do silo" (moldura que rompe) e "ponto que conecta" (galeria). Os dois têm um **ator ou gesto único** que conduz o vídeo inteiro.
- **Ficou em 7:** `processo-montado` (mapa de 11 nós fica pequeno no 9:16 no recuo final), `fala-construida` (texto duplicado por 1 quadro nas trocas; pausas de 0,4 s leram como intenção) e `apresentador-mista` no 9:16 (terço inferior sem uso, rótulos pequenos). O modelo atual foi desenhado para 16:9; no 9:16 ele pede composição própria, não adaptação.
- **Faixa decorativa** precisa estar ancorada de ponta a ponta ou num canto (regra 7 de composição).

## Por contexto de uso — os mais indicados

Ordem: potencial para uma marca de serviços e conteúdo, depois produção mais barata, depois menor esforço.

### Aula editada

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Aula de física em quadro branco animado | Diagramas e fluxos | local | medio | 5 | Quadro branco com traço na cor da marca desenhando o conceito passo a passo; reforça aula e verbete e liga cada ideia por linhas. |
| Linha do tempo da história da IA | Diagramas e fluxos | local | medio | 5 | Capítulos numerados em pills de contorno com linhas de ligação desenhadas entre conceitos; o movimento de organizar letras passa a significar montar… |
| Plataforma de agentes em fluxo limpo | Diagramas e fluxos | local | medio | 5 | Ciclo planejar, executar, medir desenhado por linhas de ligação e pills conectadas por setas; barras enchem em da cor da marca. |
| Explicativo neo-brutalista sobre posse de tarefas entre máquinas | Diagramas e fluxos | local | medio | 5 | Substituir a paleta pela da marca (fundo escuro ou claro, cor primária e fonte da marca), mantendo caixas como pills de contorno e linhas de ligação tracejadas; o carimbo… |
| Simulação didática de limitador de requisições | Diagramas e fluxos | local | medio | 5 | Balde de fichas e requisições recusadas explicam conceito técnico; trocar por pills e barras na cor da marca em canvas, pronto para verbete ou aula. |

### Reels de trecho de aula

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Pôster suíço que rompe a própria moldura | Tipografia cinética | local | medio | 5 | Moldura em pill de contorno que se entorta e se rompe com letras a fonte da marca escapando; a ruptura da caixa significa sair do silo e virar operador de… |
| Filme de lançamento de app de impressão de fotos | Interface e produto | local | medio | 5 | Fluxo da ferramenta do primeiro clique ao resultado em pills de contorno na cor da marca, formato quadrado; cursor conduz cada mudança de estado. |
| Reel vertical de app de lugares com dados e ilustração | Gráficos e dados | local | alto | 5 | Esfera de pontos que vira malha da cor da marca com linhas de ligação; o número da marca (itens do catálogo, ferramentas) conta sobre fundo preto, e o espalhar dos… |
| Anúncio de transcrição de vídeos do YouTube | Interface e produto | local | baixo | 4 | Input, processamento e resultado em pills da cor da marca e linhas de ligação; ideal para ferramenta gratuita do site. |
| Autorretrato tipográfico em frases curtas | Tipografia cinética | local | baixo | 4 | Frases curtas em autorretrato tipográfico servem para manifesto da marca; usar a fonte da marca, ponto na cor da marca e fundo chapado. |

### Explicador de conceito

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Uma forma que vira vários componentes de interface | Interface e produto | local | baixo | 5 | Uma pill de contorno na cor da marca se transforma em cada componente do sistema: a mesma peça muda de função conforme a ferramenta conecta, ideia de operador… |
| Fluxo de produto em cartões minimalistas | Interface e produto | local | baixo | 5 | Cursor digita uma entrada e cartões surgem encadeados por linhas: ótimo para demonstrar ferramentas da marca. |
| Aula de física em quadro branco animado | Diagramas e fluxos | local | medio | 5 | Quadro branco com traço na cor da marca desenhando o conceito passo a passo; reforça aula e verbete e liga cada ideia por linhas. |
| Linha do tempo da história da IA | Diagramas e fluxos | local | medio | 5 | Capítulos numerados em pills de contorno com linhas de ligação desenhadas entre conceitos; o movimento de organizar letras passa a significar montar… |
| Nuvem de partículas como mapa da conversa | Gráficos e dados | local | medio | 5 | Nuvem de partículas da cor da marca que escoa em campo vetorial e assenta como gráfico de barras; o volume de menções vira insight. |

### Dados e métricas

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Lançamento SaaS de links com dashboard e rede de parceiros | Interface e produto | local | medio | 5 | Painel de UTM em fundo preto, gráfico de linha da cor da marca e globo de pontos virando malha de conexões; o painel que se endireita mostra o dado ganhando… |
| Nuvem de partículas como mapa da conversa | Gráficos e dados | local | medio | 5 | Nuvem de partículas da cor da marca que escoa em campo vetorial e assenta como gráfico de barras; o volume de menções vira insight. |
| Reel de produto analítico em azul-noite | Gráficos e dados | local | medio | 5 | Substituir a paleta pela da marca (fundo escuro ou claro, cor primária e fonte da marca), com distribuição de pontos em malha da cor da marca e radar em linhas finas; os números… |
| Reel vertical de app de lugares com dados e ilustração | Gráficos e dados | local | alto | 5 | Esfera de pontos que vira malha da cor da marca com linhas de ligação; o número da marca (itens do catálogo, ferramentas) conta sobre fundo preto, e o espalhar dos… |
| Promo quadrado de painel de investimentos | Gráficos e dados | local | baixo | 4 | Capítulos numerados com rosca, linhas e dispersão em da cor da marca sobre preto: molde direto para relatório de métricas. |

### Verbete ou definição curta

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Aula de física em quadro branco animado | Diagramas e fluxos | local | medio | 5 | Quadro branco com traço na cor da marca desenhando o conceito passo a passo; reforça aula e verbete e liga cada ideia por linhas. |
| Explicativo neo-brutalista sobre posse de tarefas entre máquinas | Diagramas e fluxos | local | medio | 5 | Substituir a paleta pela da marca (fundo escuro ou claro, cor primária e fonte da marca), mantendo caixas como pills de contorno e linhas de ligação tracejadas; o carimbo… |
| Simulação didática de limitador de requisições | Diagramas e fluxos | local | medio | 5 | Balde de fichas e requisições recusadas explicam conceito técnico; trocar por pills e barras na cor da marca em canvas, pronto para verbete ou aula. |
| Tutorial editorial sobre erros ao conversar com IA | Diagramas e fluxos | local | baixo | 4 | Troque o creme por fundo branco, mantendo a grade numerada em a fonte da marca e faixas listradas; diagramas usuário-sistema viram pills ligadas por linhas. |
| Explicativo editorial de app de leitura em idiomas | Interface e produto | local | baixo | 4 | Compare texto bruto e versão tratada com destaques na cor da marca sobre branco, mostrando antes e depois do sistema; fácil de produzir em lote. |

### Ferramenta web

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Uma forma que vira vários componentes de interface | Interface e produto | local | baixo | 5 | Uma pill de contorno na cor da marca se transforma em cada componente do sistema: a mesma peça muda de função conforme a ferramenta conecta, ideia de operador… |
| Fluxo de produto em cartões minimalistas | Interface e produto | local | baixo | 5 | Cursor digita uma entrada e cartões surgem encadeados por linhas: ótimo para demonstrar ferramentas da marca. |
| Lançamento SaaS de links com dashboard e rede de parceiros | Interface e produto | local | medio | 5 | Painel de UTM em fundo preto, gráfico de linha da cor da marca e globo de pontos virando malha de conexões; o painel que se endireita mostra o dado ganhando… |
| Filme de lançamento de app de impressão de fotos | Interface e produto | local | medio | 5 | Fluxo da ferramenta do primeiro clique ao resultado em pills de contorno na cor da marca, formato quadrado; cursor conduz cada mudança de estado. |
| Lançamento de assistente de tarefas com cartões flutuantes | Interface e produto | local | medio | 5 | Cartões flutuantes viram etapas de automação ligadas por linhas da cor da marca; o fluxo mostra a operação como sistema. |

### Lançamento de produto ou oferta

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Fluxo de produto em cartões minimalistas | Interface e produto | local | baixo | 5 | Cursor digita uma entrada e cartões surgem encadeados por linhas: ótimo para demonstrar ferramentas da marca. |
| Lançamento SaaS de links com dashboard e rede de parceiros | Interface e produto | local | medio | 5 | Painel de UTM em fundo preto, gráfico de linha da cor da marca e globo de pontos virando malha de conexões; o painel que se endireita mostra o dado ganhando… |
| Pôster suíço que rompe a própria moldura | Tipografia cinética | local | medio | 5 | Moldura em pill de contorno que se entorta e se rompe com letras a fonte da marca escapando; a ruptura da caixa significa sair do silo e virar operador de… |
| Filme de lançamento de app de impressão de fotos | Interface e produto | local | medio | 5 | Fluxo da ferramenta do primeiro clique ao resultado em pills de contorno na cor da marca, formato quadrado; cursor conduz cada mudança de estado. |
| Lançamento de assistente de tarefas com cartões flutuantes | Interface e produto | local | medio | 5 | Cartões flutuantes viram etapas de automação ligadas por linhas da cor da marca; o fluxo mostra a operação como sistema. |

### Manifesto de marca

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Ponto laranja que costura todas as cenas | Logo e vinheta | local | medio | 5 | Trocar o ponto laranja por um ponto na cor da marca que atravessa as cenas ligando conceitos; anéis concêntricos e malha reforçam que tudo está conectado. |
| Pôster suíço que rompe a própria moldura | Tipografia cinética | local | medio | 5 | Moldura em pill de contorno que se entorta e se rompe com letras a fonte da marca escapando; a ruptura da caixa significa sair do silo e virar operador de… |
| Sequência de figuras numeradas do ponto ao mundo | 3D e partículas | local | alto | 5 | Ponto que cresce em anel concêntrico e vira bando de partículas da cor da marca formando malha; narra executor de ferramenta virando operador de sistema. |
| Autoapresentação com linha contínua e adjetivos | Tipografia cinética | local | baixo | 4 | Linha da cor da marca que se desenha ligando palavras-chave da marca, como conexão e sistema; nome passa de blur a nítido. |
| Autorretrato tipográfico em frases curtas | Tipografia cinética | local | baixo | 4 | Frases curtas em autorretrato tipográfico servem para manifesto da marca; usar a fonte da marca, ponto na cor da marca e fundo chapado. |

### Notícias e resumo

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Promo quadrado de painel de investimentos | Gráficos e dados | local | baixo | 4 | Capítulos numerados com rosca, linhas e dispersão em da cor da marca sobre preto: molde direto para relatório de métricas. |
| Promo minimalista de auditoria de backlinks | Gráficos e dados | local | baixo | 4 | Substituir a paleta pela da marca (fundo escuro ou claro, cor primária e fonte da marca), com grade de pontos em malha da cor da marca e o percentual em destaque; vira um dado… |
| Monólogo vertical de IA em tipografia | Tipografia cinética | local | baixo | 4 | Monólogo vertical em tipografia pura serve para reels de trecho de aula e opiniões; fundo preto, cor da marca e a mesma fonte. |
| Promo vertical de pagamentos em tipografia suíça | Tipografia cinética | local | baixo | 4 | Frases grandes e números em tipografia suíça servem para reels de dados; fundo chapado preto/branco com cor da marca em destaque. |
| Explicativo de anúncios em chat de IA até receita | Interface e produto | local | medio | 4 | A jornada anúncio a venda vira cadeia de pills ligadas por linhas da cor da marca: cada ponto é uma área da empresa, mostrando que o resultado depende do… |

### Newsletter e blog

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Linha do tempo ilustrada da civilização indiana | Diagramas e fluxos | local | medio | 5 | Linha do tempo da história do seu setor em pranchas com anéis concêntricos e marcos; cada época mostra uma peça que passou a se conectar às demais. |
| Promo de newsletter com mascote canguru | Logo e vinheta | + imagens | medio | 5 | O mascote da marca (ou um elemento-guia) salta entre pills de contorno que representam conteúdos e deixa marca-texto cor da marca; o salto liga artigo, ferramenta e glossário em um só sistema. |
| Tutorial editorial sobre erros ao conversar com IA | Diagramas e fluxos | local | baixo | 4 | Troque o creme por fundo branco, mantendo a grade numerada em a fonte da marca e faixas listradas; diagramas usuário-sistema viram pills ligadas por linhas. |
| Explicativo editorial de app de leitura em idiomas | Interface e produto | local | baixo | 4 | Compare texto bruto e versão tratada com destaques na cor da marca sobre branco, mostrando antes e depois do sistema; fácil de produzir em lote. |
| Promo quadrado de painel de investimentos | Gráficos e dados | local | baixo | 4 | Capítulos numerados com rosca, linhas e dispersão em da cor da marca sobre preto: molde direto para relatório de métricas. |

### Comunidade, clientes e marcos

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Linha do tempo ilustrada da civilização indiana | Diagramas e fluxos | local | medio | 5 | Linha do tempo da história do seu setor em pranchas com anéis concêntricos e marcos; cada época mostra uma peça que passou a se conectar às demais. |
| Promo de newsletter com mascote canguru | Logo e vinheta | + imagens | medio | 5 | O mascote da marca (ou um elemento-guia) salta entre pills de contorno que representam conteúdos e deixa marca-texto cor da marca; o salto liga artigo, ferramenta e glossário em um só sistema. |
| Lançamento de página de portfólio para fundadores | Interface e produto | local | baixo | 4 | Pares título + cartão de interface com contadores: molde direto para mostrar resultados de clientes ou alunos. |
| Celebração de marco de 1 milhão de visitantes | Gráficos e dados | local | baixo | 4 | Substituir a paleta pela da marca (fundo escuro ou claro, cor primária e fonte da marca), com contador subindo e miniaturas em pills; marco de clientes, alunos ou visitantes… |
| Lançamento SaaS sobre posts de fórum | Interface e produto | local | medio | 4 | Muro de posts em perspectiva com selo e linha conectando dia 1 a semana 2; estrutura problema-solução reaproveitável. |

### Abertura de módulo ou capítulo de uma série

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Linha do tempo da história da IA | Diagramas e fluxos | local | medio | 5 | Capítulos numerados em pills de contorno com linhas de ligação desenhadas entre conceitos; o movimento de organizar letras passa a significar montar… |
| Ponto laranja que costura todas as cenas | Logo e vinheta | local | medio | 5 | Trocar o ponto laranja por um ponto na cor da marca que atravessa as cenas ligando conceitos; anéis concêntricos e malha reforçam que tudo está conectado. |
| Nuvem de partículas como mapa da conversa | Gráficos e dados | local | medio | 5 | Nuvem de partículas da cor da marca que escoa em campo vetorial e assenta como gráfico de barras; o volume de menções vira insight. |
| Plataforma de agentes em fluxo limpo | Diagramas e fluxos | local | medio | 5 | Ciclo planejar, executar, medir desenhado por linhas de ligação e pills conectadas por setas; barras enchem em da cor da marca. |
| Sequência de figuras numeradas do ponto ao mundo | 3D e partículas | local | alto | 5 | Ponto que cresce em anel concêntrico e vira bando de partículas da cor da marca formando malha; narra executor de ferramenta virando operador de sistema. |

### Transição e efeito

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Uma forma que vira vários componentes de interface | Interface e produto | local | baixo | 5 | Uma pill de contorno na cor da marca se transforma em cada componente do sistema: a mesma peça muda de função conforme a ferramenta conecta, ideia de operador… |
| Vídeo de lançamento de curso em tons de azul | Interface e produto | local | medio | 4 | Trocar o azul pela cor da marca e pelo fundo escuro; a câmera deslizando entre módulos como páginas de um mesmo sistema, com desfoque de profundidade. |
| Cinco seções de site com rolagem animada | Interface e produto | local | medio | 4 | Seções da landing em sequência com rota desenhada por linhas de ligação; scrub vira ritmo de módulos se conectando. |
| Consulta de dia da semana em interface HUD | Tipografia cinética | local | baixo | 3 | Pergunta digitada e interface que trava na resposta: bom para mostrar ferramentas respondendo uma pergunta. |
| Anúncio de automação de leads em verde-limão | Efeitos e transições | local | medio | 3 | Pontos orbitando viram anéis concêntricos da cor da marca em torno de um lead; o sublinhado líquido vira linha de ligação. |

### Cartão final e CTA

| Estilo | Padrão | Produção | Esforço | Pot. | Como adaptar |
| --- | --- | --- | --- | --- | --- |
| Ponto laranja que costura todas as cenas | Logo e vinheta | local | medio | 5 | Trocar o ponto laranja por um ponto na cor da marca que atravessa as cenas ligando conceitos; anéis concêntricos e malha reforçam que tudo está conectado. |
| Promo de newsletter com mascote canguru | Logo e vinheta | + imagens | medio | 5 | O mascote da marca (ou um elemento-guia) salta entre pills de contorno que representam conteúdos e deixa marca-texto cor da marca; o salto liga artigo, ferramenta e glossário em um só sistema. |
| Explicativo de newsletter em cinco cenas | Diagramas e fluxos | local | baixo | 4 | Cinco cenas de newsletter em pills e linhas; padrão curto que pode ser reutilizado em edição semanal. |
| Autoapresentação com linha contínua e adjetivos | Tipografia cinética | local | baixo | 4 | Linha da cor da marca que se desenha ligando palavras-chave da marca, como conexão e sistema; nome passa de blur a nítido. |
| Celebração de marco de 1 milhão de visitantes | Gráficos e dados | local | baixo | 4 | Substituir a paleta pela da marca (fundo escuro ou claro, cor primária e fonte da marca), com contador subindo e miniaturas em pills; marco de clientes, alunos ou visitantes… |

## Por padrão visual

| Padrão | Estilos | Local | + imagens | Gravação | Vídeo pago | Potencial ≥ 4 |
| --- | --- | --- | --- | --- | --- | --- |
| Interface e produto | 68 | 46 | 20 | 2 | 0 | 30 |
| Tipografia cinética | 54 | 51 | 3 | 0 | 0 | 14 |
| Diagramas e fluxos | 29 | 25 | 4 | 0 | 0 | 23 |
| Ilustração e personagem | 24 | 7 | 14 | 0 | 3 | 1 |
| 3D e partículas | 16 | 14 | 0 | 0 | 2 | 2 |
| Gráficos e dados | 14 | 13 | 1 | 0 | 0 | 11 |
| Efeitos e transições | 13 | 13 | 0 | 0 | 0 | 0 |
| Logo e vinheta | 12 | 9 | 3 | 0 | 0 | 2 |
| Apresentador e câmera | 2 | 0 | 0 | 2 | 0 | 2 |
| Colagem e recorte | 1 | 0 | 1 | 0 | 0 | 0 |

## Os que pedem gravação ou vídeo pago

| Estilo | Produção | Pot. | Por quê | Alternativa mais barata |
| --- | --- | --- | --- | --- |
| Promo vertical de app de legendas automáticas | gravação | 4 | Vídeo real dentro de mockup de celular. | — |
| Edição de talking-head com estilos alternados | gravação | 4 | Precisa de filmagem real de quem apresenta. | — |
| Promo de galeria de vídeos de motion | gravação | 3 | Vídeos em loop nas miniaturas dependem de gravações. | — |
| Showreel editorial de portfólio de desenvolvedor | gravação | 3 | Capturas reais do site em molduras de navegador. | — |
| Curta científico sobre buraco negro e tempo | vídeo pago | 2 | Exige vídeo gerado por IA. | — |
| Curta animado do robô guardião do farol | vídeo pago | 1 | Curta narrativo com personagem e diálogo; fora do escopo de código. | Ilustração em camadas SVG com mascote em parallax, sem diálogo. |
| Demonstração de avião 3D procedural interativo | vídeo pago | 1 | Render 3D procedural gravado em tela; produz pouco valor. | — |
| Clipe musical em massinha com personagem em cenários pop | vídeo pago | 1 | Clipe em massinha gerado por modelo de vídeo. | Colagem 2.5D de personagem recortado no Codex, com parallax simples. |
| Episódio de desenho espacial em 3D | vídeo pago | 1 | Série 3D toon com bloom e câmera; produção pesada. | Cena 2.5D com mascote em camadas e parallax. |
