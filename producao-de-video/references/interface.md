# Interface — producao-de-video

**Quando entra:** Produzir um vídeo de ponta a ponta, do roteiro ao MP4 conferido: a IA escreve o código que desenha cada quadro (HyperFrames), renderiza no navegador, se confere por medição e por olhar os quadros, corrige e só então entrega — com mídia do acervo, voz, trilha e efeitos. Use para "faz o vídeo", "produz o vídeo do roteiro", "do roteiro ao MP4", "copia o estilo desse vídeo", "vídeo em reels e horizontal", "o vídeo ficou com defeito, corrige", "edita a aula", "faz um short/reels da aula", "dubla". Conduz o fluxo e usa `hyperframes` como executor. NÃO use para só o roteiro (`roteiro-motion-design`), mídia ou som avulso (`acervo-de-midia`) nem ajuste num projeto já pronto (`hyperframes`).

**Recebe:** roteiro-guia e gravação real ou roteiro temporizado, ficha de direção contextual, título/thumbnail, formato, duração, mídia, áudio, fatos e pendências

**Entrega:** vídeo renderizado com inspeção audiovisual e relatório de entrega

**Fronteira:** Aplica o método transferível. Contexto específico vem das referências; uma peça de canal usa a skill de produção do canal, quando houver. Não reabre decisões nem amplia a autorização.

## Componentes de contexto

Os caminhos abaixo são relativos à pasta desta skill (as skills da suíte ficam lado a lado na pasta de skills); se a skill citada não estiver instalada, siga sem ela. Abra somente o componente necessário ao pedido. A instrução atual do usuário e as permissões do ambiente prevalecem sobre estes contratos.

- **Contrato comum** — `../roteador-de-skills/references/interfaces/contrato.md`. Para preservar objetivo, autorização, fontes e passagem de trabalho.
- **Interlocutor** — `../roteador-de-skills/references/interfaces/interlocutor.md`. Ao conversar com o usuário ou distinguir interlocutor de autor da peça.
- **Negócio** — `../roteador-de-skills/references/interfaces/negocio.md`. Quando produto, público, promessa, números ou decisão da empresa importarem.
- **Escrita e linguagem** — `../roteador-de-skills/references/interfaces/linguagem.md`. Quando houver texto destinado a um público ou pessoa que assina.
- **Crenças e princípios documentados** — `../roteador-de-skills/references/interfaces/crencas.md`. Quando uma afirmação representar opinião, convicção, posicionamento ou limite.
- **Narrativa** — `../roteador-de-skills/references/interfaces/narrativa.md`. Quando houver progressão de argumento, história, ensino ou oferta.
- **Imagem e componentes visuais** — `../roteador-de-skills/references/interfaces/imagens.md`. Quando houver capa, fotografia, infográfico, carrossel ou visual de apoio.
- **Vídeo e movimento** — `../roteador-de-skills/references/interfaces/video.md`. Quando houver roteiro, áudio, montagem, animação, legendas ou render.
- **Formatos e documentos** — `../roteador-de-skills/references/interfaces/formatos.md`. Ao escolher o artefato, o canal e o executor de documento ou peça.
- **Evidência de mercado e decisão** — `../roteador-de-skills/references/interfaces/mercado.md`. Quando conteúdo, planejamento, análise ou sistema depender de mercado, comportamento, oferta ou delegação de tarefas; dispensar pesquisa em tarefa simples.

## Relações

- **Se faltar roteiro de animação temporizado → roteiro-motion-design** (`propria:roteiro-motion-design`). Entregue: vídeo renderizado com inspeção audiovisual e relatório de entrega; decisões, fontes, restrições e pendências preservadas. Localização: `../roteiro-motion-design/SKILL.md`.
- **Se for preciso localizar mídia com origem → acervo-de-midia** (`propria:acervo-de-midia`). Entregue: vídeo renderizado com inspeção audiovisual e relatório de entrega; decisões, fontes, restrições e pendências preservadas. Localização: `../acervo-de-midia/SKILL.md`.
- **Obrigatório antes de especificar ou produzir a composição gráfica de imagem ou vídeo → componentes-visuais-layout** (`propria:componentes-visuais-layout`). Entregue: componente, função, referência, formato, estado/tempo e evidência renderizada; exceções justificadas na ficha. Localização: `../componentes-visuais-layout/SKILL.md`.
- **Quando o pedido exigir encontrar e extrair trechos de uma gravação longa antes da composição → cortes-de-video** (`propria:cortes-de-video`). Entregue: fonte, briefing já decidido, escopo autorizado, transcrição disponível e formatos desejados. Localização: `../cortes-de-video/SKILL.md`.
- **Quando precisar sintetizar efeito retrô local → sfx** (`externa:sfx`). Entregue: ação, textura, duração, evento e autorização. Localização: `../sfx/SKILL.md`.
- **Quando precisar gerar efeito realista por API com escopo autorizado → sound-effects** (`externa:sound-effects`). Entregue: ação, textura, duração, evento e autorização. Localização: `../sound-effects/SKILL.md`.
- **Quando a thumbnail de YouTube precisar de direção, geração ou conferência da imagem → thumbnails-youtube** (`propria:thumbnails-youtube`). Entregue: ficha de direção, promessa, título de trabalho, primeira unidade que confirma a promessa, recursos reais e pendências. Localização: `../thumbnails-youtube/SKILL.md`.

## Passagem e verificação

Passe objetivo, fatos com fonte, decisões já tomadas, artefatos, restrições e pendências. Reutilize o briefing; pergunte somente o que ainda muda materialmente a execução. Encaminhamento não é autorização para delegar a outro agente, publicar, enviar, gastar ou alterar outro sistema.

Conferir duração, sincronismo, narrativa, texto na tela, áudio, proporção, quadros representativos e arquivo final.

A skill seguinte preserva a distinção entre fato, hipótese, exemplo e proposta. Memória pessoal, voz assinada e fatos do negócio permanecem nas respectivas fontes.
