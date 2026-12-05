# Edição de YouTube longo (gravação do apresentador, 15–25 min, 16:9)

Vídeo longo com apresentador não é um short esticado. O movimento acompanha a mudança de
raciocínio: entra quando há algo a revelar, comparar ou explicar, e some quando a tese precisa de
rosto e voz. Corte frenético num vídeo de 20 min cansa e tira autoridade; quadro parado sem motivo
perde a audiência no meio.

Sequência de cenas de partida: [biblioteca de cenas](biblioteca-de-cenas.md) §"YouTube longo".
Roteiro e capítulos chegam de `ganchos-de-video/references/youtube-longo.md`. Composição base:
[`modelos/apresentador-mista/`](../modelos/apresentador-mista/README.md); limpeza da gravação
(pausa, hesitação, repetição, tom de pele) reaproveita [`modelos/edicao-de-aula/`](../modelos/edicao-de-aula/README.md).

## Recurso pela função

| Recurso | Quando usar | Cuidado |
| --- | --- | --- |
| Apresentador em quadro | tese, opinião, ligação com quem assiste, síntese | mantém enquanto a fala carrega o sentido; não cobrir por hábito |
| Reenquadramento (punch-in) | mudança de raciocínio, frase-chave, virada | na mudança de ideia, não a cada frase; mesmo eixo, sem pulo de tom de pele |
| Fonte com apresentador em janela | analisar documento, notícia, gráfico de terceiro | trecho legível, data e origem visíveis; apresentador volta para interpretar |
| Split-screen com dado | número central, comparação, resultado | um número por vez, com fonte em quadro; sem número, sem split |
| Linha do tempo | contexto histórico, "como chegamos aqui" | marcos com data; constrói marco a marco com a fala |
| Diagrama que cresce | ecossistema, arquitetura, dependências | o mesmo diagrama volta e ganha uma relação por capítulo |
| Captura de tela | demonstração real de ferramenta ou integração | ambiente preparado, dado autorizado, cursor legível, espera necessária preservada |
| B-roll | contextualizar empresa, lugar, situação | ligado à fala do momento; nunca decorativo |
| Gráfico animado | tendência, comparação quantitativa | escolha pelo objetivo (seção de gráficos da skill) |
| Tipografia na tela | frase-tese, pergunta do capítulo | três níveis de texto no máximo; nunca parágrafo |

## Estrutura de edição

1. **Abertura fria.** O vídeo começa na frase de conflito, sem vinheta longa nem saudação. Marca
   do canal, se houver, depois da promessa e curta.
2. **Cartela de capítulo.** Cada bloco abre com a pergunta do capítulo na tela (re-gancho visual). O
   texto da cartela é o mesmo dos capítulos da descrição.
3. **Ciclo do capítulo.** Apresentador faz a pergunta → recurso explica (diagrama, fonte, tela,
   dado) → apresentador sintetiza. A volta ao rosto é o respiro.
4. **Fechamento.** Síntese no rosto, CTA falado apontando o próximo vídeo e tela final.
5. **Tela final.** Reserve os últimos 5 a 20 s (limite da plataforma) com área livre para os
   elementos de fim; a fala do CTA casa com o vídeo sugerido.

## Ritmo

- Aviso de "quadro sem novidade" do verificador em trecho de apresentador é lido no contexto: se a
  fala está desenvolvendo a tese, registrar e manter; se repete ou enrola, cortar a fala, não
  cobrir com efeito.
- Recurso visual novo a cada mudança de unidade de sentido, não por cronômetro.
- Pausa de respiração entre blocos fica; hesitação e repetição saem.
- Cada avanço de raciocínio muda uma ou duas camadas (plano, cenário/B-roll, motion, luz, som), nunca
  todas; trecho de leitura (documento, número, tela) fica parado o tempo de ler
  ([camadas de direção](camadas-de-direcao.md) §4–5).
- Trilha por ato, abaixada sob a voz; efeito sonoro só em evento visual; um silêncio antes da revelação
  principal vale mais que um impacto.
- Vinheta, se houver, entra depois do gancho e da promessa e dura até ~3 s (fixa) ou ~5 s (com prévia);
  integração paga, se houver, na primeira metade, com reentrada logo depois
  ([roteiro por canal](roteiro-por-canal.md) § YouTube longo).

## Entregas para publicação

| Item | Regra |
| --- | --- |
| MP4 | 16:9, 1920×1080 ou maior; conferir com `scripts/conferir_exportacao.py video.mp4 --duracao N --fps 30 --resolucao 1920x1080` |
| Capítulos | timecodes medidos no vídeo editado (nunca do roteiro); 0:00 primeiro, mínimo três, cada um com 10 s ou mais |
| Legenda | arquivo SRT da fala real enviado à plataforma; legenda queimada só nos cortes verticais |
| Thumbnail | `thumbnails-youtube`, confirmando a promessa da abertura |
| Cortes verticais | `cortes-de-video` / modelo `shorts-reels`, depois do longo aprovado |

## Checklist

- [ ] Abertura começa no conflito, sem vinheta longa?
- [ ] Cada recurso visual tem função na tabela acima?
- [ ] Cartelas de capítulo iguais aos capítulos da descrição?
- [ ] Fonte, data e origem legíveis sempre que um documento ou dado aparece?
- [ ] Tela final com área livre e CTA falado coerente (canal em crescimento: um vídeo específico; público fiel: várias opções)?
- [ ] Mudanças de câmera, luz, cenário, efeito e som têm motivo, e nenhuma acontece durante leitura?
- [ ] Verificador da etapa 6 rodado, avisos de ritmo lidos e decididos um a um?
