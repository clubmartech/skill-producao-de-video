# Grade de cor e looks de filme

Referência da skill `producao-de-video`. Use quando um vídeo ou uma foto real pedir um tratamento de cor
com intenção ("cara de cinema", "quente e nostálgico", "frio e tenso"), ou quando precisar casar planos
de câmeras diferentes. Não serve para prompt de imagem gerada: aí o tratamento entra como descrição, nas
skills de prompts de imagem do seu projeto.

## A ordem do colorista

1. **Ler antes de mexer.** Confira se os pretos chegam perto de 0 e os brancos perto de 1, sem cortar, e
   se há dominante de cor (quente ou fria, verde ou magenta) e em que zona ela está.
2. **Normalizar:** exposição e balanço de branco até ficar neutro. Na gravação de câmera, isso é o
   tom de pele de referência, com [`scripts/tom_de_pele.py`](../scripts/tom_de_pele.py).
3. **Primária:** pontos de preto e branco, contraste e saturação. Para realçar cor apagada sem estourar
   a pele, use vibração em vez de saturação.
4. **Casar planos:** trate primeiro o plano principal e aproxime os outros dele, conferindo a diferença
   medida, não a olho.
5. **Secundária:** ajuste só as cores que precisam, como pele, céu e folhagem.
6. **Look:** só agora entram o tom dividido entre sombras e altas, a curva de filme e o LUT.
7. **Conferir de novo:** pontos de preto e branco sem corte forte, neutro onde não houve intenção, pele
   na faixa do laranja.

**Nunca aplique look sobre dominante de cor sem corrigir.** O look só congela o erro.

Faixas de matiz: 0 vermelho · 30 laranja/pele · 60 amarelo · 120 verde · 180 ciano · 210 azul-céu ·
240 azul · 300 magenta.

## Como se faz um look de filme sem LUT

1. **Curva com pé e ombro.** Filme nunca chega ao preto puro nem corta o branco: levante um pouco o
   início da curva e arredonde o fim.
2. **Cruzamento por canal.** Levantar o início do azul e baixar o fim dele dá sombras azul-esverdeadas e
   altas quentes. É o que separa emulação de "curva em S com um filtro".
3. **Tom dividido:** sombras para o azul-esverdeado e altas para o âmbar.
4. **Saturação esculpida:** vibração em vez de saturação geral, e ajuste por cor quando precisar.
5. **Rotação de matiz pequena,** de no máximo 8°: Kodak esquenta os laranjas, Fuji puxa os verdes.

Os looks abaixo aproximam o **caráter** de cada filme, não a ciência dele. Se existir o `.cube` real do
filme, prefira o LUT com força em torno de 0,85.

## Os sete looks

Pontos de partida próprios, no vocabulário de colorista: ajuste a olho no quadro. A coluna "assinatura" diz o
que não pode sumir quando você reduzir a intensidade.

| Look | Caráter | Valores principais | Assinatura |
|---|---|---|---|
| `kodak-2383` | cópia de cinema: quente, contrastado, pretos densos | contraste 1,2 · saturação 1,1 · vibração 0,08 · temperatura 6750 · pretos −0,08 · brancos 0,04 · sombras 190°/0,10 · altas 42°/0,10 · curva 0/0,025 0,25/0,22 0,75/0,82 1/0,97 | sombra azul-esverdeada com alta âmbar |
| `kodak-2389` | cópia de baixo contraste: limpo e neutro | contraste 1,06 · saturação 1,02 · temperatura 6560 · pretos −0,03 · altas 44°/0,05 · curva 0/0,02 0,3/0,29 0,7/0,71 1/0,985 | saída suave das altas, quase sem tom |
| `fuji-eterna` | suave, verde pastel | contraste 1,04 · saturação 0,93 · vibração 0,1 · temperatura 6350 · pretos 0,07 · sombras 0,09 · altas −0,13 · brancos −0,03 · médios 125°/0,07 · sombras 180°/0,09 · curva 0/0,055 0,25/0,265 0,8/0,81 1/0,945 | preto leitoso levantado; não achate |
| `kodak-portra` | negativo quente, favorável à pele | contraste 1,04 · vibração 0,13 · temperatura 6850 · tinta −2 · pretos 0,05 · altas −0,09 · altas 36°/0,07 · laranja (30°) saturação ×1,07 e −3° | o laranja da pele cresce, o vermelho não |
| `bleach-bypass` | dessaturado, contraste alto, metálico | contraste 1,3 · saturação 0,6 (0,4 a 0,7) · temperatura 6350 · tinta 4 · pretos −0,12 · brancos 0,08 · curva 0/0 0,2/0,14 0,8/0,89 1/1 | pouca cor com muito contraste |
| `teal-orange` | sombras frias, pele quente | contraste 1,15 · saturação 1,08 · vibração 0,12 · sombras 205°/0,18 · altas 32°/0,13 · laranja (30°) saturação ×1,12 | laranja contido, para o rosto não estourar |
| `vintage` | desbotado, amarelado de tempo | contraste 0,96 · saturação 0,82 · temperatura 6650 · tinta 3 · pretos 0,11 · altas −0,09 · curva 0/0,09 0,5/0,51 1/0,93 | o preto nunca chega a 0 |

Temperatura no sentido do colorista: maior é mais quente, e 6500 é neutro.

## Aplicar com o script

[`scripts/look_filme.py`](../scripts/look_filme.py) traduz cada look para filtros do ffmpeg (`curves`,
`eq`, `vibrance`, `colortemperature`, `colorbalance` e `huesaturation`):

```bash
python3 scripts/look_filme.py --listar
python3 scripts/look_filme.py --filtro fuji-eterna --intensidade 0.6     # cadeia para o -vf
python3 scripts/look_filme.py kodak-portra quadro.png saida.png
python3 scripts/look_filme.py --folha quadro.png folha.jpg              # os sete lado a lado
```

No vídeo, encaixe a cadeia depois da correção de tom de pele, no mesmo `-vf`. A tradução é **nossa e
aproximada**. Foi conferida a olho em folhas de três fotos: uma histórica em sépia, uma cena
noturna com pele escura e uma cena clara de escritório. A primeira versão, com o `eq=contrast` do ffmpeg,
apagava a pele escura na cena noturna. O contraste virou curva em S com as pontas fixas. Nenhum scope foi
medido: confira o resultado no quadro.

## Cuidados medidos na folha de teste

- **Cena escura e pele escura:** `kodak-2383`, `bleach-bypass` e `teal-orange` ainda escurecem o rosto.
  Comece com `--intensidade 0.5` e só suba se o rosto continuar legível no celular.
- **Cor da marca:** os looks mudam o roxo de parede e de roupa (o 2383 puxa para magenta, o bleach bypass
  apaga). Aplique o look só na camada de filmagem ou foto, nunca nos grafismos, nos cards e no logo da
  composição. Cor de marca segue os hex exatos da identidade.
- **Cortes do mesmo vídeo usam o mesmo look e a mesma intensidade.** Trocar de look entre planos parece
  erro, não estilo.
- **Foto "de celular":** para imagem que deve parecer foto real de celular, não aplique look de cinema.
  Ver a fórmula de anti-polimento nas skills de prompt de imagem do seu projeto.
