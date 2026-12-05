# Reel 9:16 a partir de gravação bruta

Use o [catálogo de 12 receitas](estilos-reels-apresentador.json) para selecionar o estilo conforme a intenção editorial, o material autorizado e o tempo de leitura. Cada receita define composição, gatilho de movimento e limite. São instruções de composição para o modelo 9:16 existente, não templates de render independentes. Use a identidade da marca, o acervo autorizado e o HyperFrames. Trate a gravação localmente; não envie frames, áudio ou transcrições para terceiros sem autorização aplicável.

1. **Escolha:** execute `python3 scripts/reels_apresentador.py estilos` para listar todas as opções, ou `python3 scripts/reels_apresentador.py estilos --objetivo tutorial --midia captura-de-tela`. Se faltar material, não invente uma demonstração. Peça a mídia ou adote, justificadamente, uma receita que não dependa dela.
2. **Monte a fala:** use `scripts/transcrever.py` e liste todas as tentativas por frase no mapa de corte (trecho original, motivo de escolha, falso começo, risco de emenda). Escolha por clareza, sentido e continuidade da voz e do olhar. Use a palavra para localizar a borda e o silêncio medido para cortar; preserve respiração natural e auditivamente valide cada emenda. Não altere a ordem se isso mudar a tese.
3. **Audite antes de animar:** escute e retranscreva o corte bruto; compare com a fala original. Corrija siglas, marcas e termos de martech nos textos, sem reescrever o que foi dito. Sincronize legendas e efeitos pela fala montada. Em cada troca, registre timecode, frase, estilo, legenda, card ou B-roll e origem da mídia. Prefira captura real em tutorial, fonte visível em dado e mídia própria/licenciada em B-roll.
4. **Confira rosto e zona segura:** amostre a composição 9:16 já enquadrada no início, durante e ao final de entradas, zooms e reenquadramentos; confira também estados de pico do movimento. Use caixas no mesmo espaço do frame. Verifique a área segura do canal, legibilidade no celular e áudio separadamente. Com overlay e rosto em cena, detecção ausente é inconclusiva; não marque rosto fora de quadro sem revisão.
5. **Aprove:** mostre a prancha de escolhas e a prévia com o trecho mais denso antes do master. Mantenha os portões de amostra, revisão, exportação e autorização de publicação da skill principal. Em piloto compare: minutos até aprovação, erros nos termos PT-BR, emendas audíveis e colisões detectadas.

## Entrada da checagem de quadros

Para montar os beats, consulte também os [quatro componentes reutilizáveis](componentes-edicao-reels.md): prompt, repositório, replay e comparação antes/depois.

`python3 scripts/reels_apresentador.py conferir quadros.json`. Coordenadas normalizadas `[x,y,largura,altura]` no frame final; `rosto: null` significa não medido. Use `rosto: []` apenas em amostras com ausência revisada (corte de tela cheia, por exemplo). Inclua cada legenda/card sobreposto com ID e caixa. O script detecta interseção de área positiva; ele não detecta o rosto, não mede entre amostras e não substitui a prancha nem a revisão humana.

```json
[{"tempo":0.6,"rosto":[0.35,0.15,0.30,0.35],"overlays":[{"id":"legenda","caixa":[0.10,0.62,0.80,0.12]}]}]
```

Saída: 0 sem colisão nas amostras (ou estilo elegível), 1 colisão, evidência insuficiente ou falta de mídia, 2 entrada inválida.
