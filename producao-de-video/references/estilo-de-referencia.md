# Estilo de um vídeo de referência → cartão de estilo → exemplo original

Abra quando o pedido for **"copia o estilo desse vídeo"**, "quero que meus vídeos fiquem com essa cara", "faz no estilo desse reels", "o que esse editor faz que eu não faço". O resultado são duas coisas: um **cartão de estilo** de uma página, com números medidos, e um **exemplo original de 10 a 20 s** que prova que o estilo foi entendido. O cartão aprovado vira o **molde** da série (regra "Aprovou, vira molde" da `SKILL.md`).

| O pedido é… | Caminho |
| --- | --- |
| o mesmo vídeo refeito, editável, quadro a quadro | `reverse-any-video` (HyperFrames Pro) |
| um episódio num estilo de série pronto (colagem, finanças, ciência, 3D) | `style-sampling` (HyperFrames Pro) |
| a mesma animação de interface (hover, scroll, entrada de hero) | `reanimate` |
| **o estilo de edição aplicado a outro assunto** | este método |
| só o ritmo de uma referência para o roteiro | este método até o cartão; a seção "Ritmo" vai para `roteiro-motion-design` |

## O que se copia e o que não se copia

Copia-se o **estilo**: montagem, ritmo, como as coisas entram e saem, onde ficam, as assinaturas. Nunca o conteúdo: nenhum quadro, filmagem, print, logo, pessoa, voz, frase do roteiro, número ou tema do original entra no exemplo nem na peça final. O material baixado fica em `descarte/estudo-referencia/` e não vai para `aprovado/`.

Em qualquer marca, **a estrutura manda e cor e fonte são o de menos**: o cartão registra a paleta e a fonte da referência, mas o exemplo usa a identidade da marca, salvo pedido explícito para testar a paleta original. Quando o vídeo for de outra marca ou de um perfil pessoal, aplique a identidade daquele universo.

## 1. Entrada

- **Arquivo local** é o melhor caminho. Link do YouTube sem baixar: `scripts/analisar_referencia.py` (mosaico de 1 quadro/s, sem som e sem movimento fino) serve para a primeira leitura.
- Link baixado só com pedido do usuário e com `yt-dlp` instalado. Instagram e TikTok costumam bloquear: peça o arquivo (a gravação de tela do celular serve).
- **Até 60 s.** Padrão: o primeiro minuto, onde costuma estar o gancho e a edição mais densa. Se o usuário apontar outro trecho ("a parte em 2:10"), comece nele.
- **Assunto do exemplo**, numa pergunta curta: um tema do nicho, uma frase que a pessoa diria, ou "escolho eu?". Nunca o tema da referência.

```bash
python3 scripts/estudar_referencia.py preparar "<arquivo ou link>" --pasta descarte/estudo-referencia [--de 2:10]
```

Todo tempo que o script imprime é **dentro do trecho**. Com `--de`, some o início antes de citar um momento ao usuário ("em 2:34 do vídeo").

## 2. Leitura larga

```bash
python3 scripts/estudar_referencia.py cortes  --pasta descarte/estudo-referencia
python3 scripts/estudar_referencia.py mosaico --pasta descarte/estudo-referencia          # 1 quadro/s
python3 scripts/estudar_referencia.py cores   --pasta descarte/estudo-referencia
```

Leia **todas as folhas e todos os quadros**, da esquerda para a direita e de cima para baixo. Anote em palavras simples o que está na tela, quando muda e o que se repete. `cortes` dá o ritmo: cortes por minuto, plano médio, mais longo e mais curto. Se ele achar poucos cortes e as folhas mostrarem trocas, elas são suaves (deslize, fusão sobre um plano): confie nas folhas e rode `--limiar 0.15`. Se o começo é preto, estude a partir de um ponto posterior com `--de`.

## 3. No máximo três assinaturas, de perto

Uma assinatura é o que um espectador reconheceria desse editor: um zoom que bate, número que sobe num cartão azul, legenda que estoura palavra por palavra, textura de papel, flash entre planos. **Três no máximo**. Uma lista longa mostra que você não escolheu.

```bash
python3 scripts/estudar_referencia.py mosaico --pasta descarte/estudo-referencia --de 3 --ate 4.5 --fps 12
python3 scripts/estudar_referencia.py quadros --pasta descarte/estudo-referencia --em 3.9
```

- **Pelo mosaico de 12 quadros/s**, conte as células: cada uma vale 1/12 s, então 10 células equivalem a 0,83 s. Registre quanto a entrada demora, se desacelera, quica, desliza ou estoura, e como sai. **Daqui em diante, todo tempo é em segundos.**
- **Pelo quadro cheio**, registre o peso do tipo, as formas retas ou arredondadas, a caixa alta e o espaçamento. Anote também os tamanhos como **fração da altura do quadro**, as margens, o raio, a sombra, o brilho e a textura.
- Para o vocabulário de movimento e as curvas, use [`regras-de-movimento.md`](regras-de-movimento.md) e [`direcao-por-termo-e-numero.md`](direcao-por-termo-e-numero.md).

## 4. Cores e fonte

- `cores.json` traz as **dominantes** e os **acentos** saturados. A filmagem também entra na contagem: pele, parede e sala aparecem como cor. Dê um papel a cada hex olhando as folhas: fundo, texto ou acento. **O acento costuma ser pequeno e saturado**, então pode ter pouca área e ainda ser a cor que aponta.
- **A fonte não se descobre por um quadro parado.** Descreva como ela é e indique a mais parecida disponível, dizendo que é uma **aproximação**.

## 5. O cartão de estilo

Escreva uma página. Use números onde houve medição (hex, segundos, fração do quadro, cortes por minuto) e palavras simples no resto. Seção sem nada real recebe uma linha dizendo isso, sem enchimento. Mostre as linhas principais ao usuário ("Encontrei isto: …") e **siga sem esperar**.

```markdown
# Cartão de estilo: <nome curto>

**Referência:** <título ou arquivo> · trecho estudado <0:00–1:00>
**Em uma frase:** <o estilo como um editor diria>

## Aparência
- **Fundo:** <filmagem, cor chapada, degradê, papel, textura>
- **Paleta:** <fundo #hex · texto #hex · acento #hex; qual delas aponta>
- **Tipo:** <peso, forma, caixa, espaçamento; fonte aproximada usada>
- **Formas e superfícies:** <cartões, pílulas, caixas: raio, sombra, brilho, borda, textura; ou nenhuma>

## Movimento
- **Entrada:** <desliza, estoura, escala, digita, máscara; X s; curva>
- **Saída:** <corta, some, desliza; X s>
- **Câmera:** <punch-in, aproximação lenta, chicote, tremor, parada>
- **Entre planos:** <corte seco, flash, chicote, zoom através>

## Ritmo  (de `cortes.json`)
- **Andamento:** <cortes/min · plano médio · plano mais longo>
- **Tempo de um gráfico na tela:** <s>
- **Densidade:** <uma coisa por vez ou camadas empilhadas>

## Layout
- **Posição:** <em fração do quadro: centro, terço inferior, 40 % à esquerda; margens>
- **Tamanho do texto principal:** <fração da altura>
- **A pessoa:** <quadro cheio, no canto, recortada sobre fundo, ao lado dos gráficos; ou ninguém>

## Assinaturas (até três)
1. **<nome>:** <como é, quando dispara (número, lista, nome…), como se move>

## O que esse editor nunca faz
<o que o estilo evita no trecho inteiro>

## O que não entrou no exemplo
<filmagem real, plano 3D, fonte exata… e por quê>
```

## 6. Prova: um exemplo original

O exemplo é um vídeo curto pelo fluxo normal desta skill (etapas 5 a 6), no formato da referência (1920×1080, 1080×1920 ou quadrado):

- **10 a 20 s, duas ou três peças gráficas, cada uma usando uma assinatura**, com palavras novas sobre o assunto do passo 1. Use números diferentes e outra quantidade de itens, para o layout provar que funciona.
- Onde a referência mostra pessoa ou filmagem, use um **painel substituto** ("VOCÊ FALANDO AQUI") no estilo. O exemplo demonstra os gráficos e a edição, sem a filmagem de ninguém.
- Leve os tempos medidos do cartão para a composição. A paleta e a fonte seguem a regra da marca descrita acima.
- **Olhe antes de renderizar.** Use `npx hyperframes snapshot --at <entradas>` e ponha os quadros ao lado do mosaico da referência. Compare paleta, sensação do tipo, respiro e tipo de movimento, e procure corte, sobreposição ou texto ilegível. Quem conhece a referência deve achar que é o mesmo editor, sem confundir com uma cópia dos gráficos.
- **Até três renders:** o primeiro mostra o problema, o segundo corrige e o terceiro é o que vale. Um quarto render exige um motivo escrito no laudo.

## 7. Entrega

Em poucas linhas, informe:

- o caminho do render mais novo e o do cartão;
- o estilo em uma frase e as assinaturas refeitas;
- o que não foi possível copiar e por quê: filmagem, 3D ou fonte apenas aproximada.

Quando o usuário aprovar, o cartão vira o **molde** da série. Junte a ele os sons por uso e o tempo médio entre cortes medidos na produção.

## O que este método não vê

O **som** fica de fora: trilha, efeitos sonoros e nível só se avaliam ouvindo, com `media-use` e o mapa de sons do projeto. Também não aparece o que acontece **entre dois quadros** abaixo de 1/12 s: para flash de um quadro, abra o trecho no fps nativo com `quadros`. A **fonte exata** e o **3D real** também escapam. Declare essas limitações no cartão, na seção "O que não entrou no exemplo".

