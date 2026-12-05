# Referências de motion — padrões e experimentos

Gramática de motion observada em peças de referência e o que os experimentos próprios ensinaram. Vale a técnica, nunca o conteúdo, a marca ou o personagem de quem fez.

## Padrões que se repetem (e que valem para nós)
1. **Um acento, campo liso** — quase todas usam preto/creme + uma cor. Para nós: preto + roxo; cor de tema só como campo chapado num golpe ou como contorno.
2. **Um elemento que não corta** (morph, câmera macro, partículas): dá sensação de "caro" sem trocar de cena.
3. **Interface como cenário**: real, em perspectiva, com desfoque de profundidade e cursor clicando.
4. **Tipografia como imagem**: palavra gigante cortada, palavra-textura, texto com vídeo dentro, golpe de uma palavra.
5. **Gancho fora do comum**: post real, conversa, um ponto que vira logo.
6. **Fim curto e vivo**: logo + URL em ≤ 2 s, com luz ou partícula ainda se mexendo.

## Experimentos feitos 
Cada experimento tem LEIA-ME, folha de contato e folha do celular. Ninguém ouviu ainda.

| Experimento | Formato | Resultado medido |
| --- | --- | --- |
| E1 morph de interface | 16:9 · 18 s · loop | verificador ok; efeitos 7/12 a ±45 ms depois de adiantar o pouso |
| E2 showreel de técnicas | 16:9 · 16 s · 12 planos de 1,07 s | 9/12 a ±45 ms; crítica independente ≥ 8 (ressalvas: orbes com brilho 3D, "Universo." escuro) |
| E3 reels conversa + prompt | 9:16 · 20 s | 2ª rodada de crítica corrigiu escala (balões 64 px, pílulas 100 px), quadro vazio e gancho |

**O que os experimentos ensinaram (vale para os próximos):**
- **Morph: o som de pouso vai junto do início da forma** (≈ +0,07 s), não depois — o contêiner já se mexe no 1º quadro.
- **9:16 pede ~1,4× a escala do 16:9**: balão ≥ 60 px, pílula ≥ 90 px, frase ≥ 80 px; a 1ª crítica do E3 deu 6 em leitura e composição por isso.
- **Texto recortando vídeo escuro** (galáxia dentro da palavra) precisa de um gradiente da marca por baixo, senão a palavra some.
- **Toda cena começa com algo visível** — o ponto que vira barra nasce já com brilho; a conversa abre com o 1º balão no quadro 0.
- **Crítica por quem não fez**: a autoavaliação deu 7–8; a independente achou 6 em leitura e composição.

## Segunda rodada: catálogo de efeitos tecnológicos com peças do kit de marca
Três vitrines de ~27 s com 6 efeitos cada, cada um com etiqueta "nome — onde usar". Todas usam peças do kit de marca do projeto (ícones, símbolo, grafismos, faixas). Antes de construir à mão, cada efeito foi procurado no registry da HyperFrames.

| Vitrine | Efeitos (onde usar) | Do registry |
| --- | --- | --- |
| Interface do futuro · 26 s | decodificação com semente (gancho) · HUD que mede e trava (destacar um dado) · holograma do símbolo (abertura de módulo) · vidro em profundidade (apresentar ferramenta) · terminal (aula de integração) · varredura a laser (cartão final) | scramble-reveal, rgb-glitch-text, shimmer-sweep, code-terminal-run (adaptados) |
| Dados em movimento · 29 s | rede de nós (mapa das áreas) · fluxo entre sistemas (aula de integrações) · piso 3D (vinheta de capítulo) · painel vivo (aula de métricas) · túnel warp → contagem (lançamento) · mosaico que monta o símbolo (assinatura) | dynamic-grid, number-wheel |
| Luz e matéria · 27 s | aurora dentro da espiral (fundo de abertura) · orbe com bloom + símbolo (lançamento) · glitch que corrige uma palavra (antes/depois de um dado) · pontilhado que desfaz uma peça e remonta outra (troca de tema) · palavra grande com estampa dentro (manifesto) · feixes com dispersão (cartão final) | ordered-dither-pass, rgb-glitch-text |

**O que esta rodada ensinou:**
- **Peça real do kit de marca no lugar de forma genérica** muda o vídeo de "demo de efeito" para "é a nossa marca": ícone como nó, símbolo como hub, símbolo no holograma e no mosaico.
- **Glitch só com história** (falha → correção do dado); nunca enfeite. ≤ 3 clarões por segundo.
- **Elemento-alvo grande e no centro**: HUD sobre cartão pequeno no canto não tem peso (a crítica deu 6 em composição).
- **Peça do kit de marca inteira no quadro** antes de qualquer efeito sobre ela (a colagem cortada na borda e a trama gigante foram reprovadas).
- **Fim ≤ 2,5 s e vivo** (brilho correndo no logo); uma vitrine segurava 5 s parado.
- **Etiqueta de 24 px não lê a 360 px** — em vitrine tudo bem; em peça publicada, texto ≥ 28 px a 1080p.
- Fotos de IA, mascote em 3D e animações Lottie de licença não confirmada ficaram de fora.
- **Grafismo de kit pode ser recorte:** vários grafismos de um kit mostram o símbolo ou outra forma **ampliada e cortada pela moldura**. Antes de usar um grafismo como forma isolada, abra o SVG e confira se ela é fechada e inteira; se for recorte, tente corrigir (tirar clip-path/escala e usar a forma completa) e, se não der, troque por uma peça inteira (símbolo do logo, ícones do kit). Confira com snapshot ampliado.
