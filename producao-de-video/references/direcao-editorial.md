# Direção editorial — como decidir o que entra na tela, trecho a trecho

Abra na etapa 2 do fluxo (dialeto e plano) e quando um vídeo tiver um apresentador falando. É **repertório, não regulamento**: o plano de cada vídeo escolhe o que usar a partir da fala e do pedido; quando o usuário pedir outra coisa, siga e registre no plano.

## 1. Sensibilidade

- **Dinâmica com intenção.** O ritmo muda com a fala: respiro só com a câmera, momentos de conteúdo denso, momentos de imersão total. O problema não é ter muita coisa, é ter coisa **sem função**.
- **Movimento suave, acabamento limpo.** Sem efeito gratuito, sem zoom rápido em excesso, sem elemento que só enfeita.
- **Regra de ouro:** cada inserção nasce de uma **palavra falada**, no tempo exato em que ela é dita. Conteúdo nunca aparece antes de ser dito.

## 2. Contrato da gravação (`locked-final-cut`)

Vídeo gravado que já chega cortado e finalizado **não se mexe**: não cortar, reordenar, acelerar, trocar áudio, recomprimir nem sobrescrever o original. A edição é **composição por cima** (enquadramento, texto, animação, print, tela dividida, B-roll). O áudio original aparece **uma vez**, contínuo, inclusive sob tela cheia. A duração final é a da gravação (±1 quadro). Dois arquivos = duas edições independentes, salvo pedido.
*Exceção do nosso uso:* quando o vídeo é uma **vinheta construída** (como a de 30 s) e usa só um **trecho** da gravação, o trecho entra **inteiro e cortado numa pausa natural**, nunca no meio da frase (ver `sonoplastia.md`).

## 3. Repertório de cenas

Na decupagem, cada linha da tabela usa um destes tipos; o contrato de colunas, os tipos `ilustracao` e `motion-humano`, as funções de cena e o checklist por tipo estão em [`tabela-de-cenas.md`](tabela-de-cenas.md).

| Cena | O que é | Quando usar |
| --- | --- | --- |
| `camera` | câmera cheia, limpa | gancho, opinião, tese, respiro |
| `camera-enfase` | push-in lento ou punch-in numa frase | frase-chave, pergunta retórica |
| `camera-motion` | câmera cheia com **um** elemento por cima (chip, número, palavra) | reforçar um termo ou dado breve |
| `camera-espaco` | câmera deslocada (escala 1,15–1,25) abrindo espaço para texto grande | pergunta ou frase em tipografia grande |
| `aula` | tela dividida: conteúdo ~70% e câmera ~30% | conceito em etapas, fluxo, lista, comparação |
| `demo` | print/interface dominante, câmera em card que muda de canto | tutorial, demonstração de ferramenta |
| `cena` | conteúdo em tela cheia, sem câmera | fluxo complexo, print que precisa ser lido, clímax |
| `broll` | vídeo ou ilustração em tela cheia, fala segue por baixo | metáfora, virada, abertura de bloco |
| `transformacao` | um elemento cresce até virar tela cheia, ou a câmera encolhe até virar card | mudanças que carregam significado |

**Lado da câmera:** conteúdo à esquerda, câmera à direita (inverta só por enquadramento, legibilidade ou pedido, e registre).

| O que está sendo falado | Primeira opção |
| --- | --- |
| opinião, experiência, conclusão | `camera` |
| dado ou termo breve | `camera-motion` |
| contraste, relação, fluxo | `aula` ou `cena` |
| passo a passo de software | `demo` |
| lista, framework, aula longa | `aula` |
| conceito abstrato de alto impacto | `broll` ou `cena` |
| notícia, pesquisa, documento | `demo` com o print e marca-texto |

Perguntas úteis: a atenção deve estar **em mim**, **no conteúdo** ou **dividida**? A ideia se entende melhor com **metáfora**, **fluxo** ou **a ferramenta**? A última mudança foi há quanto tempo? Isso ajuda a entender ou só enfeita?

## 4. Movimento e transições (números)

- **Câmera base:** push-in 1,00 → 1,04 ao longo de um trecho; pull-out 1,06 → 1,00 ao voltar de inserção. **Ênfase:** punch-in até ~1,12 em 2–3 s. Limite do pan: `|deslocamento| ≤ largura × (escala − 1) / 2`, senão aparece borda preta (mesma regra do clamp do zoom nas receitas).
- **Mudança de layout** (entrar em `aula`, card trocando de canto): **0,9–1,2 s**, curva suave **sem quique** (`bezier(0.65, 0, 0.35, 1)`, `power2.inOut`/`cubic`). Câmera e painel se movem **juntos**, mesma curva, mesma janela.
- **Vozes de transição** (misture): **corte seco** para mudar de assunto ou frase de impacto; **fade curto de 10–14 quadros** entre cenas de mesma atmosfera; **transformação animada** só para mudança com significado.
- **Nunca** tela vazia ou preta entre cenas.
- **Elementos:** painéis e cards sobem com mola suave; texto entra palavra por palavra; B-roll e destaques entram com wipe; em `aula`/`cena`, cada elemento entra **acompanhando a explicação** (um passo do fluxo por vez, a seta quando a relação é dita).

## 5. Fala → visual

Ferramenta citada → `demo` com o print real · notícia/pesquisa → print íntegro com zoom lento e marca-texto **exatamente** sobre a frase citada · processo → `aula` com fluxo que se monta · conceito abstrato → `broll` metafórico ou ilustração que se transforma · número central → contador, barra ou comparação · pergunta retórica → tipografia grande sobre câmera deslocada · comparação → `aula` com dois lados que se revelam · "já gravei um vídeo sobre…" → card com a miniatura real, levemente girado.

## 6. Prints e marca-texto

Print é a matéria-prima mais valiosa: **tirar print do que será animado** e salvar no projeto. Preserve inteira a região que prova a fala (título, frase, número); corte só deliberado, mantendo a evidência. Marca-texto é semântico: cobre **exatamente** a frase citada, entra na palavra-gatilho e acompanha o zoom do print (mesmo contêiner). Confira um quadro com o print assentado e outro com cada marca-texto completo. **Não recrie logo nem interface sem o asset real.**

## 7. Formatos

| Formato | Tamanho | Cuidados |
| --- | --- | --- |
| 16:9 | 1920×1080 | padrão; herda o fps da gravação |
| 9:16 | 1080×1920 | livres ~250 px no topo e ~420 px embaixo (interface do app); legenda grande abaixo do queixo; tela dividida vira **em cima / embaixo** (nosso palco 1920×1080 escalado já faz isso) |
| 4:5 / 1:1 | 1080×1350 / 1080×1080 | textos maiores, menos elementos por vez |

## 8. Cuidados fixos

1. **Tempo por palavra:** todo gatilho no início exato da palavra, medido com `scripts/transcrever.py` (Whisper local, sem envio para fora). Palavra com confiança < 0,5 volta para o usuário com as hipóteses, nunca é "corrigida" no chute.
2. **Rosto livre:** nada cobre olhos, boca ou contorno do rosto; a zona do rosto vem dos **quadros reais**, nunca de palpite.
3. **Legibilidade no celular.**
4. **Sem texto dentro de imagem gerada por IA:** todo texto entra na montagem.
5. **Números como foram falados**, sem "correção" na tela.
6. **Prints íntegros.**

7. **Corte de fala** : silêncio acima de ~550 ms é *candidato* a corte, não corte automático; entre 250 e 550 ms, só com motivo. Preserve a pausa antes da revelação, a reação e a respiração que evita corte artificial. Corte de pulo nunca faz a pessoa parecer dizer o que não disse nem apaga uma ressalva.
8. **Vertical a partir de gravação horizontal:** nunca divida a tela. Feche em quem fala (zoom 1,3–1,6) e, se o rosto não lê, cubra com cena de motion. Mude o enquadramento só onde já existe corte de câmera ou troca de quem fala, nunca no meio de uma palavra.
9. **Legenda:** 2–6 palavras por bloco, no máximo 2 linhas, sem separar artigo do substantivo nem preposição do complemento, bloco de 0,55 s no mínimo (alvo 0,8–2,2 s). Blocos nunca se sobrepõem no tempo e nunca atravessam um corte. Zona segura em 1080×1920: margens de 90 px à esquerda, 170 px à direita, 160 px no topo, 310 px na base.
10. **Frase de impacto só em janela sem motion:** duas tipografias por cima uma da outra brigam. A posição livre se mede no **pior** quadro da janela (a pessoa se mexe), e fica abaixo do queixo, nunca na pele lisa do rosto.
11. **Escolher o trecho de um vídeo longo pelo texto, não pelo vídeo**: primeiro a transcrição com tempo por palavra, depois a escolha, só então o vídeo é aberto, e só nas janelas escolhidas. Quem escolhe lê o texto corrido **sem** os tempos de cada palavra (eles são para os scripts, não para o julgamento) e, em live ou aula de horas, um trecho de cada vez. Um trecho só vira candidato quando responde três perguntas: **gancho** (a frase que prende sem contexto), **desenvolvimento** (o mecanismo, a prova ou a virada que sustenta) e **fechamento** (o que cumpre a promessa do gancho). Faltou uma, volta para o texto. Dois candidatos que dizem a mesma coisa: fica o melhor, nunca os dois para fazer volume.
12. **Borda confirmada pela fala, em janela curta:** a energia do áudio só sugere onde cortar. A borda que fica é a que a transcrição de uma janela curta confirma: de 3 a 4 s a partir da entrada começam na palavra certa; os 3 a 4 s antes da saída terminam na palavra certa, inteira. Transcrever o arquivo montado inteiro inventa palavra na emenda; a prova é por trecho (complementa o item 4 de "Fala montada de trechos" na SKILL).
13. **Arte da transmissão fora do vertical:** em live, QR code, selo de patrocínio ou placar fixos no canto de uma câmera não podem entrar no recorte 9:16. Confira 2–3 quadros por trecho; se entrou, desloque o recorte (o rosto ainda com folga) naquele trecho.

## 9. Plano de edição (aprovação antes de construir)

Pontos de aprovação obrigatórios: **o plano antes de programar ou gerar qualquer coisa** e **os quadros de revisão antes do render final**. O plano é um arquivo do projeto com:

1. **Fonte:** arquivo, duração, resolução, fps; contrato `locked-final-cut` quando houver gravação.
2. **Leitura e orientações:** blocos da fala (tempo, conteúdo, cena dominante) e o que o usuário pediu. Liste **o que ficou de fora e por quê**.
3. **Dialeto e intensidade** (`roteiro-motion-design/references/estilos-de-referencia.md`): qual domina, qual tempera, `sutil`, `equilibrada` ou `dominante`.
4. **Recursos do repertório usados** e os **fora** (com o motivo, p. ex. custo).
5. **Curva de energia:** onde é seco, onde respira, onde é denso.
6. **Zona do rosto a preservar** (coordenadas medidas nos quadros).
7. **Timeline:** `# | início–fim | cena | entrada | gatilho (palavra @ tempo) | visual | asset`.
8. **Correções de nome na tela** (grafias da transcrição que erram termos).
9. **Animatic (vídeo de 45 s ou mais):** depois do plano aprovado e antes do acabamento, a timeline inteira em baixa resolução, com blocos provisórios (caixas com o nome da cena) e áudio provisório, para acertar ritmo e duração de cada bloco. A amostra de 10 s (etapa 5.5 da skill) prova o acabamento de um trecho; o animatic prova o ritmo do filme inteiro. Quando os capítulos forem para subagentes, mande junto um **guia de animação comum** (molas, durações, entrada e saída padrão) para os capítulos não parecerem de autores diferentes.

## 10. Variantes em paralelo, antes de construir (ideia do MagicPath)

Gerar **uma variante por vez e torcer** é caro. Gere **três direções lado a lado** e deixe o usuário escolher:

1. Escolha **três dialetos** compatíveis com o tema (ex.: `luz-cosmica`, `objeto-monocromatico`, `tipografia-cena`).
2. Para cada um, monte **um quadro de abertura e um quadro de pico** com o `index.html` (isso é barato: `npx hyperframes snapshot`), no mesmo tema da marca (`frame.md`).
3. Junte numa **folha única** (3 colunas × 2 linhas) e mostre. O usuário aponta uma ou **mistura** ("o 1 com a tipografia do 3").
4. Só então escreva o plano e construa. O tema da marca **atravessa as variantes**: cor e fonte não mudam, só o dialeto.

Isso troca "refazer o vídeo inteiro" por "refazer dois quadros".

**Variantes que divergem de verdade.** Três versões da mesma ideia não são escolha. Quando o dialeto já estiver decidido, varie por eixo: **A** fiel ao briefing · **B** outra luz e outro tratamento de fundo dentro do `frame.md` · **C** outra composição e outro enquadramento. Embaixo de cada uma, 2 linhas: a decisão de estilo e **o que ela sacrifica**. Nenhuma serve? Não peça mais três iguais: diga o que funcionou em cada uma e peça a mistura. Nada se anima antes da escolha; o quadro escolhido é salvo como versão numerada (`v1`) antes de qualquer ajuste. Pedido vago sobre o quadro segue o [tradutor de termo e número](direcao-por-termo-e-numero.md) (§1).
