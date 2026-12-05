# Tabela de cenas — contrato único do roteiro audiovisual

Formato canônico de **toda** decupagem por cena: vídeo com apresentador, motion, short, YouTube
longo, gravação externa. As tabelas que as skills de roteiro já entregam continuam valendo; elas
são **projeções** desta (§5) e convertem para ela sem perder nada. A tabela completa é o que
passa do roteiro para a produção (etapa 1 → 2 de `producao-de-video`), para o storyboard e para
o plano de gravação.

Formato e objetivo vêm antes, da [`matriz-formato-objetivo.md`](matriz-formato-objetivo.md).

Abra quando: for decupar um roteiro em cenas, montar storyboard, passar roteiro à produção,
converter uma tabela de outra skill, ou quando o pedido for "passo a passo de cena".

## 1. As colunas

| # | Coluna | O que vai | Regra |
| --- | --- | --- | --- |
| 1 | `ID` | `C01`, `C02`… | estável do roteiro ao mapa de corte; dividir cena vira `C04a`/`C04b`, nunca renumera |
| 2 | `Tempo` | `0:00–0:04` | contínuo desde zero, sem buraco nem sobreposição; `~0:30–1:10` = provisório (guia antes do ensaio) |
| 3 | `Função` | papel da cena no raciocínio (§3) | obrigatória; cena sem função sai |
| 4 | `Tipo` | um tipo do vocabulário (§2) | um tipo por linha; mudou o que o olho vê, nova linha |
| 5 | `Fala` | tópico (guia) **ou** texto exato (fechado) | marque o modo no cabeçalho; nunca misture os dois na mesma tabela |
| 6 | `Texto na tela` | lettering exato, entre aspas | entra na palavra falada, nunca antes; `—` se não houver |
| 7 | `Visual` | o que se vê + como entra e sai | elemento → posição → movimento → saída; ilustração, print, b-roll e motion são descritos aqui |
| 8 | `Humano` | o que a pessoa faz em quadro | enquadramento, olhar, gesto, ação, figurino só se mudar; `—` em cena sem pessoa |
| 9 | `Som` | voz, trilha, efeito, pausa | `[pausa 0,5 s]`, `[sfx: …]`, `[trilha: sobe]`; distinguir diálogo, música e efeito |
| 10 | `Caminho B` | alternativa real para a mesma função | obrigatório quando a cena depende de asset incerto, gravação externa ou teste A/B; senão `—` |
| 11 | `Asset` | arquivo, origem e status | `tenho` · `gravar` · `print` · `gerar` · `banco (licença)` · `pendente`; nunca prometa asset que não existe |

Cabeçalho de uma linha antes da tabela: `Tema · objetivo · canal e proporção · duração alvo ·
modo (guia | fechado) · dialeto visual · pendências`. O canal decide gancho, primeira tela, som, zonas e
CTA: [`roteiro-por-canal.md`](roteiro-por-canal.md). Logo abaixo, a linha **`Bíblia:`** com o que vale para o
vídeo inteiro (cenário-base, plano e luz-base, dialeto de motion, trilha, família de sons, legenda):
[`camadas-de-direcao.md`](camadas-de-direcao.md) §2.

## 2. Vocabulário de tipos

Os nove tipos de câmera e conteúdo vêm do repertório em `direcao-editorial.md` §3 (o que cada
um é e quando usar está lá). Este contrato acrescenta o recorte por **o que deve conter**, para
a cena sair completa da primeira vez.

| Tipo | Deve conter (checklist mínimo) | Caminhos comuns |
| --- | --- | --- |
| `camera` | enquadramento, olhar (lente ou fora), ação ou gesto, por que não há nada por cima | plano médio → close na frase-chave |
| `camera-enfase` | a frase exata do punch-in, escala alvo, duração | punch-in seco · push-in lento |
| `camera-motion` | **o único** elemento por cima, posição livre do rosto, palavra que o dispara | chip · número · palavra · ícone |
| `camera-espaco` | lado da câmera, texto grande exato, escala | pergunta retórica · frase-tese |
| `aula` | divisão (conteúdo ~70 / câmera ~30), lado, cada elemento ligado ao passo falado | lista · fluxo · comparação dois lados |
| `demo` | tela/ferramenta real, região de prova, canto do card da câmera, marca-texto | print estático com zoom · gravação de tela |
| `cena` | conteúdo em tela cheia sem pessoa, subtipo (`diagrama`, `tipografia`, `print`, `dado`) | fluxo que se monta · contador · documento |
| `broll` | origem (`filmado`, `banco`, `gerado`), o que a imagem significa, fala que segue por baixo | metáfora · virada · abertura de bloco |
| `transformacao` | estado inicial → final, o que a mudança significa | elemento vira tela cheia · câmera vira card |
| `ilustracao` | estilo (traço, colagem, isométrico, personagem/mascote), o que a figura explica, estado inicial → ação → final | figura que se transforma · personagem que reage à fala |
| `motion-humano` | gravação da pessoa **integrada** à animação: recorte, colagem, pessoa interagindo com elemento, foto da pessoa em cena | recorte sobre fundo · pessoa "segura" o elemento · foto em colagem |

`ilustracao` e `motion-humano` são acréscimos deste contrato; os demais são os do repertório.
Variações por custo, o que a pessoa faz, erros comuns, mecanismos de `quebra` e sequências
prontas por formato: [`biblioteca-de-cenas.md`](biblioteca-de-cenas.md).
Gravação externa (locação, cenário, objetos) usa `camera`/`broll` e detalha cenário em `Visual`.

## 3. Funções de cena

Escolha uma por linha. A sequência de funções é o esqueleto do vídeo; leia-a sozinha antes de
detalhar visuais.

| Função | Faz o espectador… |
| --- | --- |
| `gancho` | parar e ter uma pergunta concreta |
| `contexto` | entender o cenário antes da ferramenta |
| `tensao` | ver o problema, o custo ou a crença em xeque |
| `mecanismo` | entender como a coisa funciona por dentro |
| `exemplo` | ver o caso, a tela, o dado |
| `virada` | mudar de leitura sobre o que viu |
| `prova` | conferir evidência com origem |
| `quebra` | respirar com humor ou contraste (§4) |
| `regancho` | ganhar uma nova pergunta para continuar (vídeo longo: a cada capítulo) |
| `sintese` | sair com a decisão ou critério |
| `cta` | executar uma única ação |

### 3.1 Prova visual antes do render

Nas cenas de mecanismo, exemplo, prova e virada, pergunte: **o que este quadro permite verificar ou entender que a fala sozinha não entrega?** Não abra outra tabela: em `Visual`, descreva a ação ou estado que o olho precisa perceber; em `Asset`, registre origem e status; em `Caminho B`, escreva a substituição e seu limite.

| Se a fala… | O visual que sustenta | Não substitui |
| --- | --- | --- |
| Afirma que algo aconteceu ou teve determinado resultado | Captura, documento ou dado autorizado, com contexto suficiente para conferir a ação ou o resultado | Logo, stock, interface inventada ou gráfico sem fonte |
| Mostra como um mecanismo funciona | Tela de teste ou diagrama que revela a ação e o estado seguinte; rotule quando for simulação | Simulação não prova operação real, desempenho ou impacto |
| Expressa opinião, hipótese ou transição | Apresentador ou ênfase simples; deixe a natureza da fala clara | Não invente captura, depoimento ou número só para preencher a cena |

Quando só houver material ilustrativo para uma afirmação factual, troque a afirmação por uma explicação, peça a prova ou deixe o trecho pendente. Capture em ambiente de teste ou use material autorizado, sem expor dados pessoais ou de cliente. Na amostra (~10 s), priorize a cena de prova ou mecanismo mais difícil e confira no celular: ação legível, origem clara, visual que acrescenta à fala e som funcional que não encobre a voz. Use o mix e os sons por evento já aprovados.

## 4. Humor e provocação na tabela

Tom completo (controles por formato, o que infantiliza, timing, storytelling, provocação):
[`tom-audiovisual.md`](tom-audiovisual.md). O resumo para a tabela:

Humor é **função**, não enfeite: a cena de `quebra` precisa reforçar o argumento da cena anterior
ou seguinte. Regras:

- O alvo é a **prática, a crença ou o processo**, nunca a pessoa que assiste.
- O mecanismo de humor fica nomeado em `Visual` ou `Fala`: contraste (expectativa × realidade),
  exagero técnico, literalização de jargão, timing (pausa antes da revelação), reação do humano.
- **Anti-infantil:** sem onomatopeia escrita, sem personagem explicando o óbvio, sem voz fofa,
  sem efeito sonoro de desenho como piada principal, sem ensinar o que o público já executa.
- Uma `quebra` a cada ~45–60 s de vídeo longo basta; em short, no máximo uma.
- Provocação factual segue a mesma régua da fala: sem número, prova ou urgência inventados.

## 5. Projeções — as tabelas que já existem

Cada skill continua entregando o próprio formato. Para passar à produção ou ao storyboard,
expanda para a tabela completa pela correspondência abaixo; para devolver ao formato da skill,
junte as colunas.

| Entrega | Colunas emitidas | Correspondência com a tabela completa |
| --- | --- | --- |
| Guia por tópicos (`ganchos-de-video/references/roteiro-guia.md`) | cartão de gravação + notas; anexo opcional em ficha por cena (§5.1) | Tópico = `Fala` (modo guia) · Apoio visual = `Visual` · tempo provisório |
| Texto fechado com apresentador (`roteiro-video`) | `IMAGEM \| LOCUÇÃO \| LETTERING` (demo: + `Tempo`) | IMAGEM = `Tipo` + `Visual` + `Humano` · LOCUÇÃO = `Fala` · LETTERING = `Texto na tela` |
| Motion (`roteiro-motion-design`) | `Tempo estimado \| Áudio / Narração \| Direção de arte / Motion` | Áudio = `Fala` + `Som` · Direção = `Tipo` + `Visual` + `Texto na tela` (entre aspas). Mantém as 3 colunas: o `validar_roteiro.py` exige |
| Roteiro técnico (`ganchos-de-video/references/modelo-de-entrega.md`) | `Cena / tempo \| Imagem, câmera e ação \| Fala / voz \| Texto na tela \| Som / pausa \| Função e transição` | Imagem… = `Tipo` + `Visual` + `Humano` · as demais têm coluna própria |
| Produção (`producao-de-video`, etapa 1 → 2) | **tabela completa** | — |
| Leitura de quem apresenta (padrão para entregar a quem grava) | **ficha por cena** em lista (§5.1) | mesmas 11 colunas, uma cena por bloco |

Ao expandir, preencha `Tipo`, `Humano`, `Caminho B` e `Asset`, que as projeções não carregam.
O que não se sabe fica `pendente`, nunca inventado.

### 5.1 Ficha por cena — o formato de leitura

A tabela de 11 colunas é contrato e passagem para a produção; para ler, ensaiar e gravar, ela
fica ilegível no chat e no celular. Entregue a quem apresenta **a ficha por cena** (lista) e anexe
a tabela só quando houver produção. As duas carregam o mesmo conteúdo; mudou uma, mude a outra.

```
C03 · ~0:10–0:13 · quebra · camera-enfase
- Fala: "Parabéns, a gente vendeu três vezes." [pausa] "O caixa recebeu uma."
- Tela: —
- Visual: punch-in 1,00 → 1,12 no "uma"
- Humano: meio sorriso, olhar na lente
- Som: [pausa 0,6 s]
- Caminho B: —  ·  Asset: gravar
```

Linhas opcionais de camada, só quando mudam em relação à bíblia: `- Câmera:` (plano, ângulo, lente,
movimento), `- Luz:`, `- Cenário:` e `- Efeito:` (transição, reenquadramento, velocidade). Na tabela
completa, entram dentro de `Visual` com o mesmo rótulo. O `roteiro_para_brief.py` leva as quatro para o
plano de edição ([`camadas-de-direcao.md`](camadas-de-direcao.md) §3).

Regras: a primeira linha é `ID · tempo · função · tipo`; linha vazia (`—`) pode sair, exceto
`Humano` em cena com pessoa; no modo guia, `Fala` traz o tópico, e a frase exata só quando ela
for fixada (punchline, CTA, termo).

## 6. Exemplo curto (modo fechado, 9:16, ~30 s)

`Tema: UTM bagunçada · objetivo: ensinar um critério · Reels 9:16 · 30 s · fechado · dialeto:
apresentador-mista · pendências: print real do relatório`

| ID | Tempo | Função | Tipo | Fala | Texto na tela | Visual | Humano | Som | Caminho B | Asset |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C01 | 0:00–0:03 | gancho | camera-espaco | "Seu relatório tem cinco jeitos de escrever Instagram." | "instagram · Instagram · IG · insta · ig" | lista empilha palavra a palavra à esquerda | close, olhar na lente, sobrancelha sobe no "cinco" | [sfx: tique por item] | `demo` com o print real | print: pendente |
| C02 | 0:03–0:07 | quebra | camera-enfase | "E nenhum deles é o que deu venda." | — | punch-in 1,00 → 1,12 | pausa de meio segundo antes de "venda" | [pausa 0,5 s] | — | gravar |
| C03 | 0:07–0:18 | mecanismo | aula | "Cada grafia vira uma origem diferente. O dado se divide e a decisão fica cega." | "1 canal → 5 linhas" | uma barra se parte em cinco, em sincronia com "divide" | card à direita, aponta para o painel | [trilha: entra baixa] | `cena:diagrama` sem câmera | gerar |
| C04 | 0:18–0:26 | sintese | camera-motion | "Critério: uma grafia, minúscula, num documento que todo mundo usa." | "utm_source=instagram" | chip entra na palavra "critério" | plano médio, gesto de "um" com a mão | — | — | gravar |
| C05 | 0:26–0:30 | cta | camera | "Salva para a próxima campanha." | — | câmera limpa | olhar na lente | [trilha: fecha] | — | gravar |

Fato a conferir antes de publicar: nenhum; o exemplo é ilustrativo e não cita dado.

## 7. Portão da tabela

Em demonstração, optar por captura e locução separadas quando falar e executar juntas prejudicar a clareza. Nas notas da cena, marcar o estado real de tela esperado, o evento que sincroniza a fala (clique, mudança ou resultado) e a janela de inspeção; se a janela não puder coincidir com locução, reservar esse tempo na linha. Se o fluxo não estiver confirmado, marcar a dependência e o caminho B; nunca inventar a interface para fechar o tempo.

Os itens mecânicos (tempo, vocabulário, ID, humano, asset, caminho B, duração) são conferidos por
`scripts/roteiro_para_brief.py --so-validar`; os de julgamento (função, tom, piada) continuam no olho.

- [ ] Funções lidas em sequência contam o raciocínio inteiro sem as outras colunas.
- [ ] Tempo contínuo; a soma bate com a duração alvo (ou está marcado `~`).
- [ ] Nenhuma linha com dois tipos; toda mudança visual tem linha própria.
- [ ] Todo `Texto na tela` tem a palavra falada que o dispara.
- [ ] Toda cena com pessoa tem `Humano` preenchido; nenhuma cena cobre rosto com elemento.
- [ ] Toda dependência incerta tem `Caminho B` e `Asset` com status.
- [ ] `quebra` passa no §4 (alvo, mecanismo nomeado, anti-infantil).
- [ ] Nenhum número, print ou fala atribuída sem origem.
- [ ] Canal declarado e C01 compreensível na chegada desse canal (`roteiro-por-canal.md` §5).
- [ ] Bíblia do vídeo escrita; mudanças de câmera, luz, cenário, efeito e som com motivo (`camadas-de-direcao.md` §10).
