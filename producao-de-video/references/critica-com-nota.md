# Crítica com nota — o "checker" do vídeo, antes de mostrar ao responsável

Complementa a etapa 6 do `SKILL.md`: o `verificar_video.py` **mede**; a crítica **julga** o que a medida não vê.

## Quem critica
Um **agente que não fez o vídeo** (agente `verificador`, ou um subagente novo) — quem escreveu o código defende o código. Ele recebe: o MP4, `folha.jpg`, `folha-celular.jpg`, a saída do `verificar_video.py` (com `--html` e `--sfx`), o roteiro/plano e o diário das rodadas anteriores. Julga **só o que está na tela e no som**, nunca a intenção. Ambíguo? pede quadros (`npx hyperframes snapshot --at …`) em vez de adivinhar.

## As 8 notas (1–10; 8 = dá para mostrar ao responsável)

| Critério | 10 é… | Teto automático |
| --- | --- | --- |
| **Gancho (2 s)** | o 1º quadro já tem âncora (rosto em zoom, texto, objeto em voo); a promessa lê até 1,5 s | 1º quadro vazio/preto → máx. 6 · reels sem narração cuja mensagem não fecha só com o texto da tela (assista sem som) → máx. 7 |
| **Leitura no celular** | tudo que precisa ser lido lê na `folha-celular.jpg` (360 px); o CTA é o texto mais legível do vídeo | CTA ilegível a 360 px → máx. 6 · exceção: o recuo final do dialeto `processo-montado` (mapa inteiro, ≤ 2 s, nós já lidos antes) não conta para o teto de leitura · no 9:16, texto-chave dentro dos contornos vermelhos → máx. 7 |
| **Movimento** | peso e assentamento; nada pula nem estala; título sem rebote; saída que não é fade puro | transição feita só de fade → máx. 6 · salto visível entre dois quadros → máx. 7 |
| **Ritmo e variedade** | algo novo a cada 2–4 s (`Ritmo:` do verificador); tamanhos de plano e transições variam | intervalo > 4 s ou parado > 2 s fora do cartão final → máx. 7 · **aula gravada**: basta um destaque, empurrão ou troca a cada 20–30 s, puxado pela fala; intervalo > 30 s → máx. 7 |
| **Marca** | `marca.json` e regras visuais do projeto respeitados: logo oficial, título na cor da marca, cor de apoio só em botão/pill/marcador, fonte da marca, capitalização | logo/cor/fonte errada, segunda faixa no quadro → máx. 6 |
| **Som** | cada golpe com a imagem a ±45 ms (`Efeitos × imagem:`); −14 LUFS; voz na frente; nenhum efeito tonal em entrada de item | golpe > 80 ms fora, ou loudness fora do alvo → máx. 6 |
| **Composição** | cada formato recomposto (não recortado); nada sobreposto; sem área morta | 1/3 do quadro vazio por > 1 s no 9:16 → máx. 7 |
| **Acabamento** | sem quadro chapado/preto no meio, sem legenda dupla na troca, sem elemento que aparece antes da hora, fala sem corte | quadro preto/chapado no meio ou legenda dupla → máx. 7 |

**Nota exige prova** (tempo do quadro, número do verificador). Defeito apontado na rodada anterior e ainda visível não pode subir de nota.

## Defeitos conhecidos — confira um a um
Os do kit que também já aconteceram aqui, mais os nossos:
1. 1º quadro vazio; a primeira palavra só lê no 3º quadro.
2. Golpe de som antes da imagem legível (a animação precisa de 3–4 quadros para "ler").
3. Cartão final parado > 1,5 s sem nada respirar.
4. CTA ou @ com ~10 px a 360 px de largura.
5. Elemento que aparece no lugar por um quadro e depois entra animado (o cartão claro da vitrine: o tween começava depois do clipe).
6. Legenda/título dupla na troca (o que sai ainda visível quando o novo pousa).
7. Texto de outra cena vazando fora da janela dela.
8. Área vazia no 9:16 (terço de baixo vazio, contêiner vazio por uma batida).
9. Fala cortada antes da hora; texto que entra antes da palavra.
10. Componente sobre componente (rótulo no logo, pill no rosto, título sob o rosto).
11. Duas faixas no mesmo quadro (barra de transição sobre a faixa da cena).
12. Cor de tema no título (o título é roxo; tema só em botão/pill/marcador).
13. Número do negócio fora da regra: cifra, quantidade ou prova que não está no contexto do projeto com fonte (ex.: contagem de aulas, clientes, módulos) nunca aparece; use "+ de N" só com N verificado.
14. Peça de kit recortada usada como forma isolada (um grafismo que é o pedaço de um símbolo cortado pela moldura).
15. Vídeo que só se entende com som: no mudo, a legenda ou o texto da tela não carregam a mensagem (teto em Gancho).
16. Loop que casa no quadro e tropeça na velocidade: o último movimento freia e o primeiro arranca. Toque a emenda duas vezes seguidas antes de aprovar.
17. Faixa ou elemento de borda solto no meio do quadro, sem continuar até as extremidades nem se prender a um canto (ex.: faixa listrada no meio da altura do 9:16) → teto 7 em Composição. Reparo: esticar de ponta a ponta ou ancorar num canto (regra de composição de borda).

## Como apertar a rodada
- **Tempo em cada defeito:** os 3 piores vêm com o segundo exato (`12,4 s`) e o reparo correspondente; confira o reparo primeiro nos quadros afetados (`npx hyperframes snapshot --at <tempos>`) e só depois faça o render completo da rodada seguinte. A CLI não documenta render parcial; para ver movimento, copie o trecho para um projeto de amostra.
- **Tira densa nas janelas críticas:** além da folha normal, extraia quadros a 4 por segundo em ±1 s de cada corte de fala, transição e movimento rápido — é onde moram o quadro vazio, o estalo de um quadro e a legenda dupla.
- **Tira de movimento a 10 quadros/s:** a folha a 1 quadro/s, e mesmo a tira de 4, não mostra **como** a peça chegou. O passo da mola além do ponto, o tremor no fim da curva e o clarão de 2 quadros cabem entre duas amostras, e a crítica dá "Movimento: 9" a um pouso que estala. Para cada pouso, impacto, mola e entrada de título (os instantes de `--em`, do `SFX_MAP.json` e do arquivo de tempos, `regras-de-movimento.md` § Tempos num arquivo só), monte uma tira de 1 s centrada no instante:
  `ffmpeg -v error -ss <t−0,5> -t 1 -i video.mp4 -vf "fps=10,scale=360:-2,tile=10x1" -frames:v 1 tira-<t>.jpg`
  Leia a tira da esquerda para a direita: a peça acelera, freia e **para**? Passou do ponto onde a curva não pede rebote (título, logo, cartão)? Algum quadro destoa dos vizinhos? A nota de **Movimento** só passa de 7 com as tiras olhadas, e o laudo cita a tira de cada defeito (`tira-12.4.jpg, 6º quadro`). Se a revisão for feita por um modelo que recebe o vídeo inteiro, **declare a taxa de amostragem**: o padrão costuma ser 1 quadro/s, e o modelo então só vê o que a folha já mostra.
- **Determinismo:** dois renders seguidos da mesma versão precisam dar o mesmo resultado (compare o hash de 3 quadros fixos). Diferença = aleatoriedade sem semente, fonte carregando tarde ou dado buscado no render.
- **Defeito ↔ reparo:** ao corrigir um defeito novo, acrescente na lista acima a linha "defeito → como reparar → como conferir"; a lista vira o manual de reparos do projeto.

## Devolutiva: manter, descartar, refinar
"Não gostei, refaz" joga fora o que estava certo. Toda correção, do responsável ou do verificador, sai nesta forma, e a rodada seguinte só mexe no que está listado:
- **Manter:** o que já está certo e não pode mudar (ex.: fundo, paleta, herói no terço direito).
- **Descartar:** o que sai, com o motivo (ex.: brilho em volta do título, porque compete com o número).
- **Refinar:** o que fica mas precisa de ajuste, **com número** — quadros, %, px, hex, segundo do vídeo (ex.: "título de 72 para 60 px"; "aos 0,6 s o selo cruza o título: sobe 20 px e entra 4 quadros depois").
- Ao fim: "não mexa em mais nada; mostre o quadro de novo". Antes de aplicar, a versão aprovada é copiada com número (`cena-v1.html`) para voltar se o ajuste piorar.

Pedido vago do responsável é traduzido antes pelo [tradutor de termo e número](direcao-por-termo-e-numero.md) e a tradução é confirmada com ele.

## Passe de polimento (estrutura aprovada, ainda com "cara de IA")
Um princípio por vez, dizendo o que mudou em cada um ou por que não se aplica; mude só o que melhora:
1. **Easing:** algum trecho linear ou mudança em 1 quadro?
2. **Antecipação:** o momento-herói é preparado?
3. **Overshoot e follow-through:** as entradas que podem quicar passam e assentam? As partes soltas seguem depois da principal? (título e logo continuam sem rebote)
4. **Squash and stretch:** o que bate achata preservando volume?
5. **Stagger:** algum grupo entra com intervalo igual, em "metralhadora"?
6. **Arco:** algo anda reto e deveria fazer curva?
7. **Ação secundária:** existe uma, e não rouba a cena?
8. **Permanência:** dá tempo de ler tudo, com o hold vivo?

Números de referência para cada princípio: [direção por termo e número](direcao-por-termo-e-numero.md), §2.

## Saída (anexe ao LEIA-ME do projeto)
```
## Rodada N — <o que foi visto>
| Critério | Nota | Prova (tempo, quadro, número) |
| --- | --- | --- |
| … 8 linhas … |
**3 piores problemas** (por dano ao vídeo, com tempo e causa)
**Correções da rodada N+1** (uma por problema: o que muda, onde, como conferir)
**Veredito:** MOSTRAR (todas ≥ 8) | OUTRA RODADA
```
**Corrija os 3 piores por rodada.** Até 3 rodadas; se depois da 3ª ainda há nota < 8, o problema é de roteiro ou de direção: volte à etapa 1 ou 2 do `SKILL.md`. Mostrar ao responsável não dispensa a revisão humana antes de publicar.
