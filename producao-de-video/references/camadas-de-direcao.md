# Camadas de direção — texto, cenário, fotografia, luz, motion, efeitos e som

Um roteiro que prende atenção não é só a fala: é a fala combinada com o que o olho vê e o que o ouvido
percebe, cena a cena. Este arquivo dá nome a cada camada, diz o que o roteiro decide em cada uma e como
anotar isso na [tabela de cenas](tabela-de-cenas.md) sem criar outra tabela. O detalhe técnico de cada
camada continua na skill própria (coluna "Detalhe em").

Abra quando: o roteiro for para gravação ou produção, o pedido citar cenário, luz, fotografia, efeitos ou
som, ou a revisão apontar "vídeo parado", "visual genérico" ou "efeito sem motivo".

## 1. As camadas

| Camada | O roteiro decide | Onde mora na tabela | Detalhe em | Erro comum |
| --- | --- | --- | --- | --- |
| **Fala** | o argumento, a ordem e as pontes | `Fala` | `roteiro-video`, `ganchos-de-video` | narrar o que a imagem já mostra |
| **Texto na tela** | a palavra ou o dado que a pessoa precisa ler | `Texto na tela` | `embedded-captions`, `kinetic-typography` | parágrafo competindo com a voz |
| **Cenário** | onde a cena acontece e que objeto carrega o tema | linha `Cenário` (§3) ou `Visual` | `gravacao-e-cenario.md` §1, `direcao-filmes-elaborados.md` | fundo que disputa com o rosto |
| **Fotografia** | plano, ângulo, lente, movimento e composição | linha `Câmera` (§3) | `fotografia`, `acao`, `direcao-filmes-elaborados.md` | todo o vídeo no mesmo plano sem motivo |
| **Luz** | qualidade (suave/dura), direção, contraste e temperatura | linha `Luz` (§3) | `iluminacao`, `grade-de-cor.md` | luz que muda entre cenas da mesma sequência |
| **Motion** | gráfico, diagrama, tipografia que explica | `Visual` (elemento → posição → movimento → saída) | `motion-design`, `roteiro-motion-design`, o registro visual de vídeo do projeto | movimento decorativo, cara de slide |
| **Efeitos visuais** | transição, reenquadramento, máscara, velocidade, grade | linha `Efeito` (§3) | `catalogo-efeitos-editoriais.md`, `portao-anti-slop.md` | efeito para "dar ritmo" sem significado |
| **Som** | voz, trilha, efeito sonoro, ambiente e silêncio | `Som` (`[trilha: …]`, `[sfx: …]`, `[ambiente: …]`, `[pausa N s]`) | `acervo-de-midia/references/sonoplastia.md`, `sound-effects`, `scripts/padronizar_sons.py` | efeito sonoro de desenho como piada |

## 2. A bíblia do vídeo (uma linha antes das cenas)

O que vale para o vídeo inteiro é decidido uma vez, no cabeçalho, e a cena só registra o que **muda**.
Isso tira decisões do dia da gravação e mantém continuidade.

```
Bíblia: cenário-base escritório com estante e planta, objeto do tema na mesa · plano-base médio, câmera
na altura dos olhos, 50 mm equivalente · luz-base suave a 45°, 5600 K, contraste baixo · motion dialeto
apresentador-mista, cores do frame de vídeo · trilha eletrônica calma ~90 BPM, sobe só nas viradas ·
sfx família "papel e clique" · legenda queimada, 1–3 palavras destacadas
```

Sem bíblia, cada cena com pessoa precisa dizer cenário e luz. Com bíblia, cena que não muda nada herda.

## 3. Linhas opcionais por cena

Na ficha por cena (`tabela-de-cenas.md` §5.1), acrescente só as linhas que mudam em relação à bíblia:

```
C05 · ~0:42–0:50 · virada · camera-enfase
- Fala: "E foi aí que o relatório mentiu."
- Tela: —
- Visual: punch-in 1,00 → 1,15 no "mentiu"
- Humano: pausa, olhar na lente
- Câmera: close, mesmo eixo · Luz: recorte lateral sobe, fundo escurece um ponto
- Cenário: herda · Efeito: corte seco na palavra, sem transição
- Som: [trilha: corta] [pausa 0,6 s] [sfx: impacto grave baixo]
- Caminho B: —  ·  Asset: gravar
```

`Câmera`, `Luz`, `Cenário` e `Efeito` são lidos pelo `scripts/roteiro_para_brief.py` e vão para o plano de
edição. Na tabela completa, entram dentro de `Visual` com o mesmo rótulo (`Câmera: … · Luz: …`).

## 4. Fala e imagem dividem o trabalho

- **A imagem mostra, a fala explica o porquê.** Se a tela mostra a troca de responsável, a voz não diz
  "aqui troca o responsável"; diz por que isso importa.
- **Informação essencial nunca só num detalhe pequeno.** Se o sentido depende de um número ou campo,
  ele vira `Texto na tela` ou zoom.
- **Janela de leitura.** Marque onde a imagem precisa ficar parada para ser lida ou observada:
  `[segura 2 s]` em `Visual`. Ritmo nasce da explicação, não de uma regra de trocar a cada X segundos.
- **Ilustração não é prova.** Imagem genérica de equipe não demonstra função; gráfico crescente não
  substitui dado (`tabela-de-cenas.md` §3.1).
- **Transição responde "por que agora?".** A ponte entre cenas é a próxima dúvida do espectador
  ("e quem acompanha isso depois?"), não um efeito.

## 5. Atenção por camada: mudar com motivo

Retenção vem de novidade com sentido. Cada vez que o raciocínio avança, **uma ou duas camadas mudam**;
o resto segura a continuidade.

| Momento do raciocínio | Camada que muda | Exemplo |
| --- | --- | --- |
| gancho | fotografia + texto | close com a frase-tese escrita |
| contexto | cenário ou motion | b-roll do lugar; diagrama que monta |
| tensão | luz ou som | contraste sobe; trilha some |
| mecanismo | motion | fluxo que se constrói com a fala |
| prova | fotografia + texto | detalhe da tela real, número com fonte |
| virada | som + efeito | pausa, corte seco, impacto discreto |
| quebra | fotografia | punch-in na reação |
| síntese | fotografia | volta ao plano médio, olhar na lente |
| cta | texto | uma ação escrita, câmera limpa |

Regras:

- Mudar todas as camadas ao mesmo tempo é um **corte de sequência**: use só em mudança de capítulo.
- Nenhuma camada muda durante uma janela de leitura.
- Se uma cena não muda nenhuma camada e a fala não avança, o problema é a fala: corte, não cubra com efeito.

## 6. Som é roteiro

- **Trilha por ato:** a emoção de cada parte (curiosidade, tensão, alívio) escolhe a trilha já no roteiro;
  ela abaixa sob a voz e sobe só em transição e respiro.
- **Efeito sonoro só em evento visual:** whoosh na transição, tique na contagem, clique na interface,
  impacto na revelação. Efeito sem evento vira ruído; família de sons única por vídeo (bíblia).
- **Silêncio é ênfase:** `[pausa 0,5 s]` antes da revelação vale mais que um efeito.
- **Ambiente** dá realidade a cenário filmado; em motion, um ambiente discreto evita o vácuo.
- **Licença:** só acervo próprio, biblioteca licenciada ou a permitida pela plataforma de destino
  (`roteiro-por-canal.md`).
- Anti-infantil e humor: `tabela-de-cenas.md` §4.

## 7. Fotografia e luz decididas pela intenção

O roteiro decide a **intenção**; equipamento e medida ficam nas skills `fotografia` e `iluminacao`.

| Intenção | Fotografia | Luz |
| --- | --- | --- |
| autoridade, explicação | plano médio estático, altura dos olhos, olhar na lente | suave, frontal a 45°, contraste baixo |
| proximidade, confissão | close, câmera um pouco mais perto | suave lateral, fundo mais escuro |
| tensão, revelação | push-in lento ou punch-in seco | recorte lateral, contraste sobe |
| bastidor, autenticidade | câmera na mão estável, plano aberto | luz do lugar, sem correção pesada |
| prova, detalhe | plano detalhe ou zoom digital na tela | sem reflexo na tela; exposição pela informação |

Continuidade: mesma luz e mesma temperatura dentro de uma sequência; mudança de luz é decisão de roteiro,
não acidente de horário.

## 8. Cenário como argumento

- O cenário diz onde a ideia vive: mesa de trabalho para rotina, tela para ferramenta, rua para comportamento.
- Um objeto do tema no quadro vale mais que decoração; no máximo 1–2 elementos de contexto.
- Série tem cenário reconhecível; mudar de cenário é recurso para marcar capítulo ou virada.
- Cenário gerado por IA ou chroma é rotulado quando puder ser tomado por real e passa por
  `portao-anti-slop.md`.

## 9. Efeitos visuais com significado

Escolha pelo que o efeito explica (catálogo em `catalogo-efeitos-editoriais.md`): zoom digital para
detalhe, revelação para pagar uma pergunta, rabisco para ligar dois pontos, corte no zoom para manter o
foco. Velocidade, glitch, morph e transições de pacote só quando o significado pedir. Grade de cor é da
bíblia, não da cena (`grade-de-cor.md`).

## 10. Portão das camadas

- [ ] Bíblia do vídeo escrita (ou cada cena com pessoa diz cenário e luz).
- [ ] Toda mudança de camada tem motivo no raciocínio; nenhuma muda durante janela de leitura.
- [ ] Fala não narra o que a imagem mostra; o essencial não fica escondido em detalhe pequeno.
- [ ] Cada `[sfx: …]` tem evento visual; trilha muda por ato; há pelo menos um silêncio de ênfase no vídeo
      longo.
- [ ] Plano e luz seguem a intenção da cena; continuidade dentro da sequência.
- [ ] Efeito, cenário gerado e chroma passaram pelo portão anti-slop.
- [ ] Ensaio de compreensão feito: alguém do público explica, depois do animatic ou da leitura guiada, o
      que entendeu. Repetir só a frase de impacto e não a ideia central = roteiro a ajustar.

