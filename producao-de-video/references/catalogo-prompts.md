# Catálogo de prompts — avaliação para esta skill

Abra somente quando a tarefa for avaliar continuidade de assets, movimento por camada e referência de vídeo.

Fonte: avaliação interna de skills criativas (seção "Vídeo e motion"). O método distingue evidência, proposta e método ainda não testado.

Preserve as regras desta skill e o contexto vigente. A referência não autoriza instalar ferramentas, trocar fornecedor, publicar nem apresentar um preview como resultado verificado.

## Técnicas cinematográficas — do plano escrito à amostra conferida

**Quando abrir:** ao detalhar o plano de uma cena, decidir geração versus composição ou validar a passagem entre assets. Um catálogo público de técnicas cinematográficas (melies.co) é fonte de gramática visual. A ficha por plano é um complemento à [tabela de cenas](tabela-de-cenas.md), não uma substituição do roteiro ou do executor.

**Ficha curta:** `cena · prova ou função narrativa · quadro inicial → ação → quadro final · plano/ângulo · câmera (trajetória, velocidade, foco) · luz (fonte e direção) · invariantes · texto/dado/áudio em pós · origem e direitos · critério de aceite`. Se for imagem, descreva o instante final, sem prometer movimento. Se for imagem→vídeo, nomeie a única mudança solicitada e registre o que fica fixo. Se B-roll gerativo for autorizado, respeite o escopo previsto pelo projeto: sem rosto nem logo, com revisão, licença arquivada e identificação quando aplicável. Não enviar mídia ou iniciar gasto por causa desta referência.

| Técnica | Quando usar | Como produzir e conferir |
| --- | --- | --- |
| [Dolly In](https://melies.co/cinematic-techniques/camera-movement/dolly-in) / [Slow Zoom In](https://melies.co/cinematic-techniques/camera-movement/slow-zoom-in) | Aproximar por deslocamento no espaço ou por recorte óptico, respectivamente | Dolly muda perspectiva: primeiro plano se desloca em relação ao fundo. Zoom muda escala na mesma estação. Sobre filmagem existente, crop não é dolly. Em composição 2.5D, só declare aproximação com parallax se as camadas realmente se separarem. |
| [Rack Focus](https://melies.co/cinematic-techniques/effects/rack-focus) | Transferir atenção do objeto que causa para a reação que confirma | Câmera fixa, foco muda de A para B no beat escolhido. Se o material não permitir profundidade, destaque a camada em pós ou faça um corte para o detalhe; não finja foco óptico medido. |
| [Graphic Match](https://melies.co/cinematic-techniques/editing/graphic-match) | Comparar estados ou conectar duas épocas com um objeto reconhecível | Produzir A/B separados. Alinhar centro, escala, contorno e orientação nos quadros de corte; revisar lado a lado em sobreposição e tocar o corte. Separar do match on action, que precisa preservar fase e direção do gesto. |
| [J-Cut / L-Cut](https://melies.co/cinematic-techniques/editing/l-cut-visual) | Conduzir a transição pelo áudio sem depender de efeito visual | Editar na timeline: em J-cut, som do ambiente seguinte antecede a troca de imagem; em L-cut, som anterior continua. Ouvir sob narração e manter os gates de volume e sincronização do projeto. |
| [Floating UI](https://melies.co/cinematic-techniques/effects/floating-ui) | Explicar dados ou estados só quando a interface for parte da prova | Aproveitar a gramática de profundidade, mas compor números, estados, texto e logotipo como overlays editáveis. Usar captura real para demonstrar produto; rotular simulados. Não gerar painel ilustrativo como prova. |

**Protótipo narrativo (mundo fictício da marca, se houver):** para mostrar a continuidade entre vestígio analógico e leitura futura, faça um Graphic Match entre um detalhe gravado em madeira, metal ou quartzo e o mesmo motivo no visor de um dispositivo. Consulte a bíblia de lore vigente do projeto (se não houver, trate como exercício de estilo, sem criar fatos da marca). No som, marque um evento principal; o ambiente seguinte pode entrar antes do corte. Apresente os estados A/B, o corte e a audição de ~10 s pelo fluxo existente. Não adicionar glitch ou som de pacote à lista de aprovados sem amostra e procedência.

**Fica em avaliação:** [Object Portal](https://melies.co/cinematic-techniques/effects/object-portal) e [Volumetric Light](https://melies.co/cinematic-techniques/lighting/volumetric-light) para atmosfera do Nexo; [Cinemagraph](https://melies.co/cinematic-techniques/effects/cinemagraph) para fundo em loop com um único movimento; [Datamosh](https://melies.co/cinematic-techniques/effects/datamosh) e [Dolly Zoom](https://melies.co/cinematic-techniques/camera-movement/dolly-zoom) só para beats em que a distorção comunica instabilidade sem comprometer a leitura. Catálogo de som de terceiros é referência de escuta, não autorização de incorporar um arquivo ou redistribuí-lo. A aprovação é sempre por amostra, evento, arquivo e licença, não pela origem do catálogo.

## Pedidos prontos de animação em HTML — avaliados, não incorporados

Um material de divulgação trazia oito pedidos prontos para o Claude criar uma animação em HTML e gravar a tela. **Decisão: não copiar os pedidos.** Cada um já tem equivalente no acervo, com regras que eles não trazem:

| Pedido | Equivalente aqui |
| --- | --- |
| globo girando com cidades · mapa com rota | `world-map`, `nyc-paris-flight` e o [guia de prompt](guia-de-prompt-hyperframes.md) §6; mapa-múndi próprio pelo `mapa_mundi.py` ([mídia interna](../../redacao-editorial/references/midia-interna.md)) |
| contador de seguidores · gráfico crescendo | "Dados em movimento" em [regras de movimento](regras-de-movimento.md) e "Gráfico subindo" no [catálogo de efeitos](catalogo-efeitos-editoriais.md) |
| logo montando | `logo-outro`, só com o logo do kit; título e logo sem rebote |
| texto cinético | skill `kinetic-typography` |
| celular mostrando o app | "Mockup de celular" e "Dentro do app" no catálogo de efeitos |
| antes e depois deslizando | `slider` em [componentes de Reels](componentes-edicao-reels.md) |

Conflitos que impedem usar os pedidos como estão: número de resultado sem o rótulo "ilustrativo"; ícone de terceiro com o degradê original; foto buscada na internet durante a peça; gravação de tela como entrega; "estilo apresentação da Apple" como direção. Entrou só uma ideia, reescrita: a prévia em artefato, abaixo.

### Prévia em artefato — aprovar a direção antes do render

Quando a direção de movimento ainda está em aberto (ritmo, entrada, peso do golpe), é possível montar um **rascunho em HTML com botão de reiniciar**, publicado como artefato privado, para o time comparar duas ou três variações antes de gastar render.

- É **rascunho de direção**, não entrega: a peça final sai pelo executor desta skill, com render determinístico e os verificadores de golpe, ritmo e áudio. Gravação de tela da prévia não vira vídeo publicado.
- Use os tokens e as fontes da marca (`marca.json` e o registro visual de vídeo do projeto), sem mídia buscada na hora: imagem e dado entram embutidos.
- Dado de exemplo leva "ilustrativo" na própria prévia; logo, só o oficial.
- Registre a variação escolhida na tabela de cenas e só então produza. A aprovação da prévia não aprova áudio, sincronia nem exportação.

**Testado** no clímax de um piloto de vídeo explicativo (três versões lado a lado, um relógio só). O que o teste ensinou:

- **Reaproveite o desenho e o tempo do projeto.** Funções de desenho copiadas do `template.html` da própria peça e tempos do `timeline.json`; desenho refeito do zero compara outra coisa.
- **Prove a fidelidade antes de comparar:** extraia do último render os quadros nos mesmos instantes (`ffmpeg -ss <t> -frames:v 1`) e confira que a versão "como está" bate com eles. Sem essa prova, a comparação não vale.
- **Inclua a legenda queimada** com os mesmos blocos e a mesma posição; ela ocupa o centro do quadro e muda a leitura de qualquer variação.
- **Um relógio para todas**, com botões de quadro a quadro e saltos para as palavras-chave; o time compara o mesmo instante, não impressões de cada versão.
- **Achados de cena saem de graça:** a faixa de 80 km aparecia como borda escura da atmosfera também no render v5; isso vai para a tabela de cenas mesmo que nenhuma variação seja escolhida.
- **Acesso:** o artefato é privado e pede login; quem vai decidir só abre depois de compartilhado pelo menu da página. Para conferir no navegador embutido, sirva o arquivo por um servidor local temporário e encerre depois.
