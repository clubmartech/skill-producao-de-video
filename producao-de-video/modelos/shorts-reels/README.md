# Modelo `shorts-reels` — um corte vertical de aula, feito para parar o polegar

Pedido de origem: ganchos visuais, de frase e de movimento, efeitos visuais, legendas dinâmicas, efeitos sonoros e áudio correlacionado. Funciona para trecho de aula, palestra, entrevista ou webinar. Identidade (cor, fonte, logo) vem do `marca.json` via `scripts/aplicar_marca.py` (chamado pelo `montar_short.py` no fim); regras visuais do projeto (`video.registro_visual`) vencem este README.

## A estrutura (1080×1920)

| Momento | O que acontece |
| --- | --- |
| 1º quadro | **gancho visual**: rosto bem de perto, zoom out até o cartão (regra da skill) |
| 0,35 s | **gancho de frase** no topo: uma pergunta que o fim do short responde ("Por que o resultado não vem?") |
| a fala | **legenda dinâmica**: 1–3 palavras por vez, cada palavra entra quando é dita; palavra-chave na cor de destaque (arquivo `destaques_por_tema` opcional e `destaques` do config) com pop |
| cada corte | **punch-in alternado** (1,0 ↔ 1,07) no rosto: esconde o pulo do corte |
| na palavra | **pills** (temas) entram inclinadas na palavra dita; **carimbos** de frase de impacto (pill escura de contorno na cor da marca, girada −3°) com tremida do rosto |
| prova visual | **painel do slide** desce do topo; caixas marcam no slide o que está sendo dito (ex.: o nível "Inicial" e depois o "Otimizado" de uma pirâmide de maturidade) |
| com painel | três faixas sem sobreposição: slide no alto · legenda logo abaixo · rosto menor embaixo |
| último carimbo | riser antes, impacto + clarão curto |
| fim (3,8 s) | CTA com a assinatura do **logo que abre** (ver "CTA"), depois o texto de chamada (`cta` do config), o botão (`cta_botao`) e o @/URL (`cta_usuario`) |

- **Som:** o mixer usa o padrão de sons do tipo `reels` (`SFX Padrão/`). Depois do render: `sincronizar_efeitos.py short.mp4 plano.json --aplicar` grava `SFX_AJUSTES.json` na pasta de saída; rode o montador de novo (só o áudio muda) e remonte o MP4.

## CTA
- **CTA com logo (3,8 s).** 0,1 s a linha de acento corre; 0,25–0,95 s o logo abre da esquerda (clip-path, `power3.out`, sem rebote); 1,9 s o logo assenta (som `pouso`); 1,95 s texto, 2,1 s botão, 2,25 s @usuário. Texto legível ~1,7 s; o logo respira 1,00 → 1,04 até o fim. **Por que 3,8 s:** em 3,2 s o texto só entraria em 1,5 s. `CTA = 3.8` no `montar_short.py`. Tudo dentro das zonas seguras do 9:16 (x 130–950, y 269–1536). A alternativa `"assinatura": "tipografica"` troca o logo por texto (`cta-tipografico.html`), nos mesmos instantes.
- Som do CTA: `brilho` −18 dB na linha (CTA + 0,1 s) e `pouso` −11 dB quando o logo assenta (CTA + 1,9 s).
- **Pills menores e mais juntas:** 48 px, passo de 100 px, topo 290 px — 3 pills cabem acima do rosto (a 3ª termina em y ≈ 560, o rosto começa em 620).

**Som:** voz −16 LUFS; trilha `trilha_sintetizada.py cidade|prompt` ~−12 LU sob a voz e mais alta no CTA; efeitos no grupo que abaixa sob a fala — pop em palavra destacada (no máx. 1 a cada 0,6 s), swish nas pills, whoosh no painel, impacto nos carimbos, riser no último, "pouso" no CTA (sem efeito tonal). Final −14 LUFS.

**Corte:** mais agressivo que a aula — pausa > 0,30 s fica com 0,12 s de cauda e 0,05 s de cabeça; repetição e "né", "tipo", "beleza?" soltos no começo ou fim de frase saem. **Toda borda é conferida no áudio** (nenhum corte em cima de voz) e todo trecho tem número inteiro de quadros (rosto, painel e voz do mesmo tamanho: sem dessincronia). As **janelas podem ser reordenadas**: o gancho pode ser a frase mais forte do trecho, mesmo que ela venha depois na aula (um short pode abrir na frase mais forte, que na aula vem no meio).

## Escolher o momento (o que dá short)
- Uma **afirmação contraintuitiva ou dor concreta** nos primeiros 3 s ("contratar essa vaga é quase uma missão impossível").
- Um **arco fechado** em 30–50 s: gancho → contexto → consequência/virada → pergunta ou payoff.
- Um **slide visual** (pirâmide, funil, fluxo) vira painel; slide só de texto **não** entra (repetiria a legenda).
- Corte frase que só repete a anterior (cortar uma frase redundante levou um short de 51 para 44 s).

- Vídeo longo (live, podcast, aula inteira): a escolha vem da skill `cortes-de-video` . O candidato aprovado vira config com `python3 de_cortes.py candidatos.json c01 --fonte video.mp4 --saida pasta --palavras video.palavras.json [--rosto x,y,w,h]`; siga do passo 2.

## Como rodar
1. Transcreva (`../../scripts/transcrever.py`) e leia a transcrição com tempos; escolha as janelas (gancho, desenvolvimento e fechamento: `references/direcao-editorial.md` §8, item 11).
2. `config.json` (formato no topo de `montar_short.py`): janelas, título-gancho, cartões e pills por palavra-âncora, painel com recorte do slide e caixas em coordenadas do recorte (meça com um quadro e uma grade), destaques, trilha.
3. `python3 montar_short.py config.json` → `plano.json`, `assets/rosto.mp4`, `assets/painel.mp4`, `assets/mix.wav`, `index.html`.
4. `npx hyperframes check` (**sem sobreposição**) · `snapshot` · `render . -q high -o short.mp4`.
5. O montador já imprime `sincronia: rosto × voz` (tem de ficar em ±34 ms).
6. **Remonte o áudio a partir do `mix.wav`** (o render por captura de tela perdeu 3 dB no teste) e rode `verificar_video.py --formato 1080x1920 --fim-parado 3.8 --folha --html index.html --sfx plano.json`.

## Identidade
O `config.json` aceita um bloco opcional `identidade` (formato no topo de `montar_short.py`): `assinatura` (`logo` ou `tipografica`), `cor`, `destaques_por_tema`, fontes (`fonte`, `fonte_marca`), `fundo` (`listras-logo`, `marca-texto` ou `vazio`), `layout` (`cartao` ou `aberto`, com os estilos `aberto`, `demo`, `cinetico`, `duelo`, `bastidor` do `modelo-aberto.html`), botão e linha final do CTA, entrelinha da legenda, ganho dos efeitos (`sfx_ganho_db`, padrão 0) e `assets` extras. Sem o bloco, valem o `marca.json` e os padrões.

## Armadilhas que já aconteceram
- Legenda na altura da boca: fica em y 1450 (peito) e sobe para a faixa entre slide e rosto quando há painel.
- Carimbo que ainda está na tela quando o painel entra: o carimbo sai antes do painel.
- Cor da caixa de marcação: **preta com aro branco** — aparece sobre figuras coloridas e sobre o branco do slide (caixa branca sumia onde passava para o fundo branco e parecia cortada).
- Caixa de marcação no slide cortava o texto: o slide ampliava e a camada das caixas não. Agora as caixas têm 14 px de folga e crescem junto com o slide.
- Painel é clipe de vídeo: não anime a opacidade dele; ele existe só na sua janela (`data-media-start`) e entra/sai deslizando.
- A legenda desce enquanto o painel sobe = sobreposição de passagem: a legenda espera o painel sair.
