# Portão anti-slop: o vídeo não pode parecer um slide que se mexe

O defeito mais comum de vídeo feito por IA não é estar quebrado. É estar **indeciso**: um rótulo fixo no canto, um contador "02 / 05", um título parado à esquerda ao lado de um card, uma barra de progresso, um fade em toda troca. Cada uma dessas coisas é o padrão de uma página web, não uma decisão de filme. Este portão é um **checklist manual**: o agente o aplica olhando os quadros renderizados (a folha de contato e o quadro parado de cada cena), sem ferramenta automática para o cromo de página. Quem decide se o vídeo está bom continua sendo o olho.

Ele soma ao que o `verificar_video.py` já mede (ritmo, imagem congelada, sincronia, som, "cara de slideshow" com `--html`) e complementa a [crítica com nota](critica-com-nota.md) e as [regras de movimento](regras-de-movimento.md).

## Medida automática que continua valendo

| Checagem | Como roda | O que avisa |
| --- | --- | --- |
| **Fim do vídeo** (`verificar_video.py`, sempre) | junto com o resto da etapa 6 | **AVISA** quando a imagem fica parada mais de 1,4 s no final (cartão final resolvido = 0,6–1,4 s) e quando o último plano passa de 25 % do vídeo |

A medida de fim compara quadros vizinhos (variação de luma abaixo de 0,35 = parado). Dois limites conhecidos: um salto de compressão num quadro-chave, invisível a olho, zera a contagem e faz um fim parado parecer vivo (já aconteceu: "0,27 s" num cartão parado havia 4 s); e uma respiração de brilho suave (0,1–0,2 por quadro) é viva para o olho, mas não para o detector. Nos dois casos, confirme na folha de contato e escreva no laudo o número medido e o que se vê. Para o brilho passar no detector sem virar pisca-pisca, ele precisa ocupar área: disco da largura do quadro, opacidade de 15 % a 100 % a cada ~2 s e um segundo elemento (o logo) se mexendo defasado, para cobrir os instantes em que o brilho para no pico.

## Checklist de cromo de página (aplicado a olho)

Para cada quadro da folha de contato, e para o quadro parado de cada cena, responda sim ou não. Cada **sim** reprova o quadro, salvo elemento aprovado da marca (seção seguinte). Altura do quadro = H.

| # | Pergunta | Critério objetivo | Exemplo que já apareceu |
| --- | --- | --- | --- |
| 1 | Há texto pequeno preso num canto ou numa borda? | texto com altura de até 4 % de H, na mesma posição em vários quadros | "NOME DA MARCA · COMO FUNCIONA" no topo do vertical |
| 2 | Há rótulo em caixa alta com letras espaçadas? | caixa alta, espaçamento visível entre letras, altura até 4,5 % de H | "EP 01 · JEITO 4" |
| 3 | Há contador de capítulo ou de cena? | "02 / 05", "01 – A ESPERA", "Capítulo 3", "Cena 2", "Parte 1", "EP 01" | |
| 4 | Há dado técnico de produção na tela? | taxa de quadros, BPM, resolução, timecode, versão, símbolo de direitos | |
| 5 | Há microrrótulo em fonte monoespaçada fora de uma interface real? | texto pequeno em fonte de código sem terminal ou editor em volta (aviso, não reprova sozinho) | |
| 6 | Há fio ou barra de largura inteira no alto ou na base? | linha que cruza o quadro nas faixas de cima ou de baixo; ou rodapé com texto à esquerda e à direita | fio na base do vertical |
| 7 | Há uma linha pequena logo acima de um título? | o "chapéu" do título | |
| 8 | O título está preso à esquerda com mídia à direita, subtítulo ou duas linhas? | bloco de título com borda esquerda a menos de 20 % da largura, com algo ao lado: é o layout de apresentação de slides | |
| 9 | Há uma barra de progresso? | elemento fino que cresce com o tempo (compare o primeiro e o último quadro da cena) | barra na base do vertical, de 1 % a 77 % da largura |
| 10 | O título é digitado letra a letra com cursor piscando, fora de um campo de digitação real? | | |
| 11 | Há saudação de aplicativo? | "Bom dia", "Olá, Ana!", "Bem-vindo de volta", "Good morning" | |
| 12 | Há linha "rótulo · valor"? | uma palavra, um ponto separador e um valor, tipo ficha de painel | "Orçamento restante · 1.498,20" |
| 13 | Há bolinha de status antes de um texto, ou texto no cinza azulado típico de kits de interface? | aviso: só reprova junto com outro sim | |
| 14 | Há um card que junta duas ou mais das coisas acima? | é a interface genérica de app: cartão arredondado com bolinha, rótulo e valor | |

O checklist **não** vê o que não está legível nos quadros: se o texto dentro de uma imagem ou de um vídeo é pequeno demais para ler na folha, amplie o quadro (zoom no recorte) antes de responder.

### Elemento de marca não é cromo

A marca tem elementos aprovados que, por posição, parecem cromo: o logo no canto oposto à faixa, a faixa lateral, o rótulo-pill. Esses ficam, **se estiverem no registro visual aprovado ou numa decisão escrita do responsável** (caminho e decisões em `contexto-do-projeto.md`). Por padrão, um HUD que repete o nome da série em todo quadro, um contador de episódio ou uma barra de progresso **não** são elementos de marca. Viram elemento de marca quando o responsável os aprova como estilo de uma série. Aprovar só para o checklist passar é o mesmo erro de mudar o limiar do verificador para apagar um aviso. Todo elemento de marca mantido entra no laudo com o motivo; as perguntas 11 a 14 valem sempre, mesmo para a marca.

Reprovou: corrija o elemento, ou mantenha-o como elemento de marca com o motivo escrito no laudo. Não existe "justificado sem mudar nada".

## Nunca sai no vídeo

Delete o elemento. Não escreva uma justificativa para mantê-lo.

1. **Cromo de página:** nome do filme num canto, rótulo em caixa alta espaçada, contador de capítulo, timecode, taxa de quadros ou resolução na tela, barra de progresso, cantoneira, rótulo de cena por cima do plano.
2. **Layout de deck:** título fixo à esquerda, chapéu acima do título, "título à esquerda e aparelho à direita", sequência cabeçalho, corpo e rodapé.
3. **Interface genérica de app:** card arredondado com bolinha de status e "rótulo · valor", saudação "Bom dia", cinzas neutros. Nome ou número inventado onde a captura tem o real.
4. **A primeira associação do nome:** foguete para "lançamento", estrela para um nome que lembra estrela.
5. **Prova inventada:** número sem fonte, parede de estatísticas, o slide de número grande centralizado sobre um rótulo pequeno.
6. **Frase de slogan:** trio de frases de uma palavra, "Não é só X. É Y.", "Desbloqueie", "Conheça o X", "o futuro de". A revisão anti-IA do texto vale para o que aparece na tela.
7. **Fundo chapado diferente a cada cena**, ou um card pequeno num vazio (objeto de 0,3 da largura lido por 1 s num fundo vazio).
8. **Objeto pregado:** a mesma pill ou doca nas mesmas coordenadas por três planos ou mais.
9. **Final de rodapé de site:** logo, slogan, botão e URL juntos, parados mais de 1,4 s. A exceção aprovada (cartão final centralizado com brilho de marca) continua valendo, desde que o brilho viva: o que conta é a imagem parada, não o cartão.
10. **Vídeo que ninguém olhou.** Já aconteceu um render todo preto de 15 s sair "verificado".

## Pontos de partida de movimento

São referências aproximadas. As [regras de movimento](regras-de-movimento.md) vencem quando os dois divergirem.

| O que | Ponto de partida |
| --- | --- |
| Movimento típico | cerca de **10 quadros** (0,33 s a 30 fps); entradas 11–12 q, opacidade 6 q, desfoque 7–8 q |
| Chegar × sair | **chegada desacelera**; **saída acelera**. A mesma curva nos dois lados parece flutuar ou parece arremessada |
| Rebote | raro e tardio: um leve passar do ponto, não uma mola rápida. **Uma mola visível por filme** fora as pills |
| Chegada | de **maior que o tamanho final** desacelerando, ou entrando pela borda. **Nada nasce do zero** |
| Fade | elementos chegam **se movendo**, não só por opacidade |
| Corte | **no movimento, não no repouso**: a cena já começa andando e o plano termina no meio do gesto |
| Palavras | inteiras, de 2 a 12 quadros de intervalo (2–4 no gancho rápido, 4–6 no título, 8–12 quando segue a voz). Letra a letra só dentro do campo de digitação do próprio produto |
| Clique | o cursor para antes de agir; o botão afunda 2–3 q e o alvo responde um quadro depois |
| Fim | parado de 0,6 a 1,4 s; o final costuma ficar **menor**, não maior |

Num filme inteiro, mais calmo, "movimento em 99 % dos quadros" não é meta.

## Capturar a marca de um terceiro (vídeo sobre ferramenta, produto ou parceiro)

Procedimento manual, em poucos minutos:

1. Abra o site da marca no navegador e deixe a página carregar por inteiro. Feche pop-ups e banners antes de olhar.
2. Anote a **paleta**: cor de fundo, cor do texto e cor de destaque. O destaque vem do botão principal ou da imagem de capa, não da cor do link. Confira com um conta-gotas ou com o inspetor do navegador (valor hexadecimal exato).
3. Anote as **fontes** do título e do texto (inspetor do navegador, aba de fontes). Se a fonte for paga, escolha uma parecida de licença livre e registre a troca.
4. Salve o **logo** oficial. Marca de terceiro conhecida só pelo nome: use o `baixar_logo.py` da skill `imagens-de-destaque`. Nunca redesenhe nem recolora um logo.
5. Capture **3 telas** representativas (página inicial, uma tela do produto, uma página de preço ou de recurso), em tamanho cheio.
6. Escreva num arquivo `marca/BRAND.md` os papéis das cores (fundo, tinta, destaque), as fontes e duas ou três frases do site que mostram o tom.

Páginas com login ou bloqueio a navegador automatizado não entram: use imagem pública de divulgação da própria marca. Para a marca do próprio projeto, o registro visual aprovado vence a captura.

## O que entra no laudo da etapa 6

- Os números impressos pelos scripts, copiados da saída: linha "Fim:" e linha "Ritmo:" do verificador. Nunca um número estimado.
- **Uma frase por quadro da folha de contato**, escrita antes de julgar: o que está na tela, qual é o herói e se passaria por slide.
- O resultado do checklist de cromo: quais perguntas deram sim, em que cena, e a correção.
- O que é real (interface e texto capturados) e o que é ilustrativo ou gerado.
- Cada elemento de marca mantido, com o motivo.
- O que ainda melhoraria. Descreva o que foi conferido; não certifique o vídeo como bom.
