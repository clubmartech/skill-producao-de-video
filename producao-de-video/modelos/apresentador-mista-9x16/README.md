# Modelo `apresentador-mista-9x16`: o apresentador falando, composto para o vertical

Composição própria do vertical (1080×1920). O 16:9 do irmão `apresentador-mista`, escalado, deixava o terço de baixo vazio, cartões vazios esperando a fala e o rosto pequeno.

- Identidade, texto, cores e efeitos aprovados continuam os do [`apresentador-mista`](../apresentador-mista/README.md). Este README trata só do que muda no vertical.
- Em divergência, vencem as regras visuais do seu projeto (campo `video.registro_visual` do contexto), se houver.

## Arquivos

| Arquivo | O que é |
| --- | --- |
| `index.html` | composição (HyperFrames + GSAP), preenchida com um exemplo (40,2 s) a ser trocado pelo seu roteiro |
| `mix.json` | eventos de som (`EV`), duração, tipo de som (`reels`) e envelope da música. Quem lê é o mixer do irmão |
| `hyperframes.json`, `package.json` | CLI fixada (0.8.106) |

**Mídia em `assets/` (a pasta do modelo não traz mídia):**
- `cam.mp4` e `mix.wav`: saem dos scripts abaixo.
- fonte, `logo-escuro.svg` e `simbolo.svg`: vêm do `marca.json` por `python3 <skill>/scripts/aplicar_marca.py <pasta-do-projeto>` (cores e fontes do HTML são variáveis `--marca-*` e `--fonte-*`).
- As faixas não usam arquivo: são CSS (regra 5).

**Scripts reaproveitados do irmão (não copie):**
- **Mídia:** `../apresentador-mista/montar_midia.py`. Gera `cam.mp4` (650×864, tom de pele de referência) e a voz a −16 LUFS.
- **Mix:** rode `python3 <skill>/modelos/apresentador-mista/mixar.py` de dentro da pasta do projeto.
  - Ele lê o `mix.json` e completa a voz com silêncio até `DUR`.
  - A pasta de áudio vem de `AUDIO_DIR` (padrão `$ATIVOS_DIR/audio`).

## Grade

Base: o registro visual de vídeo do projeto (se houver) + a zona da interface do Instagram/Reels (14% do topo, 20% da base, 12% da direita, marcados na folha do celular).

| Faixa | y (px) | O que vai |
| --- | --- | --- |
| topo | 0–269 | nada que precise ser lido |
| logo | 290–350 | logo 218×60 no canto oposto à faixa (x 140 ou 722) |
| **conteúdo** | 380–880 | título ou rótulo (y ~390), pills, cartões, diagrama, lista (y 600–882) |
| **título 2 / legenda** | 890–1100 | segunda linha do argumento: título de 2 linhas, pill de estado, chips |
| **rosto** | 1040–1900 | rosto em cartão grande ou em círculo; pode entrar na zona da base, porque é imagem e não texto |
| margem lateral | x 140–940 | faixa de 104 px numa borda; à direita de 950 fica a interface |

**Tamanhos mínimos no vídeo nativo** (precisam ler na folha do celular a 360 px):

| Elemento | Mínimo | No modelo |
| --- | --- | --- |
| rótulo e pill | 42 px | rótulo 42, pill 56, item de lista 64 |
| chip | 48 px | 50 |
| título | 96 px | 96–100 |
| CTA | 64 px | 70 |
| url e @ | 52 px | 52, em duas linhas |

- **Rótulo sobre preto:** texto branco com contorno `#9B8AFF`.
- **Cartão final:**
  - O CTA é o texto mais legível e fica logo abaixo do logo, acima de "Evolução sem limites" (56 px).
  - O CTA entra em F + 1,0 s, a tagline em F + 1,3 s e a url/@ em F + 1,6 s.

## Planos do rosto (constante `PLANO`, escala sobre o vídeo de 650×864)

| Plano | Onde | Uso |
| --- | --- | --- |
| **P1 rosto grande** | 780×1037, y 660–1697 · `P1b`: 683×907 em y 800, sob título de 3 linhas | gancho e fecho |
| **P2 rosto em cartão** | 507×674, y 1040–1714 · `P2d`: 559×743 em y 1100, sob título de 2 linhas | conteúdo em cima; estado na faixa de título 2 |
| **P3 conteúdo em cima, rosto em círculo na base** | círculo de 720 px centrado, x 180–900, y 1180–1900 (`[180, 1061, 1.108]`) | lista ou definição; preenche o terço de baixo por construção |

**Abertura:** o vídeo abre com zoom out de 2,6× até o P1 em 0,9 s. O rótulo-gancho fica legível do 1º quadro à troca de plano.

**Forma do rosto (cartão ↔ círculo):**
- A forma é **uma variável CSS só**, `--k` no `#cam` (0 = cartão 3:4 com cantos de 30 px, 1 = círculo).
- O `clip-path` do `.cam` é calculado dela, com o mesmo centro, e o vídeo fica em escala uniforme (`object-fit: cover`).
- Anime só `forma(k, t, duração)`.
  - **Não** interpole a string do `clip-path`: no v2 isso deu um retângulo achatado no meio da troca.
  - **Não** use `onUpdate`: o seek do render pode suprimir callbacks.
- Cartão → círculo: `forma(1)` parado e depois mova.
- Círculo → cartão: mova em círculo e depois `forma(0)` no lugar.

**Empurrões:** 0,16–0,2 s, `power4.out`, no meio de cena longa. O verificador só conta mudança brusca como evento.

## Regras (cada uma vem de uma crítica)

1. **O quadro inteiro trabalha.** O terço de baixo é do rosto (P1, P2 ou P3) e o meio é da segunda linha do argumento.
2. **Toda cena abre com título ou rótulo NA palavra que a abre.** Exemplos: "Seja um" em 7,72 s e "Tecnologia" em 15,70 s.
   - Do rótulo ao 1º conteúdo, no máximo 0,3 s. Se a fala demora, entra um elemento sem texto: o trilho sob "Seja um" em 7,98 s, onde as pills vão pousar, ou a órbita tracejada em 24,4 s.
   - Cartão entra junto com a 1ª palavra que vai nele.
   - Lista: o cartão mede uma linha e cresce a cada item.
3. **Colisões.** Título ou cartão novo só entra quando o anterior, na mesma área, já está abaixo de 30% de opacidade ou fora dela.
   - Use `sai0(seletor, início, {…}, duração)` com `início + duração ≤ t_novo − 0,05`.
   - A saída vai para o lado, para cima pela máscara do topo, ou em empurrão com desfoque.
   - Varie a saída entre as cenas: o verificador acusa "uma transição só".
4. **Sem quadro vazio na troca.** O plano novo (rosto) começa a se mover antes de o conteúdo anterior terminar de sair.
   - Cada cena dura até o fim da própria saída: o `data-duration` cobre a sobreposição.
5. **Faixa inteira e ancorada** (regra de composição da skill):
   - A faixa chega inteira às duas bordas, sem degradê de máscara.
   - Listras em CSS (`.listras`: `repeating-linear-gradient(180deg, var(--marca-primaria) 0 26px, transparent 26px 40px)`, 104 px).
   - Uma faixa por cena, alternando o lado, com o logo no canto oposto.
   - O SVG do kit (que traz máscara) e a coluna geométrica (lida como "fragmentada") ficam fora.
6. **Ritmo de reels:** algo novo a cada 2–4 s. Em cena longa, mude o estado de um componente: lista que vira roxa, lista que recua, disco que "abraça" e se desfaz.
7. **Texto nunca antes da palavra.**
   - Os tempos vêm da transcrição da voz montada.
   - Título-golpe em 0,22 s, `expo.out`.
   - Efeito em palavra + 0,1 s.
8. **Código: uma instrução por linha.** Um comentário `//` no fim da linha engole o que vier depois dele na mesma linha. Já apagou a saída de uma pill, que ficou sobre o título seguinte. Antes de renderizar, rode `grep -nE '//.*(tl\.|sai0?\(|faixa\(|palavra\(|rotulo\(|forma\()' index.html`: tem de sair vazio.

## Por vídeo: o que trocar e o que não mexer

| Trocar | Onde |
| --- | --- |
| textos das cenas | HTML de `#sA` … `#sE` (crie ou remova cenas mantendo o padrão `scene clip` + `data-start`/`data-duration`) |
| tempos | no script: as listas de `palavra(el, [...])`, `rotulo(sel, t)` e `tl.fromTo(..., t)` de cada cena, vindas de `fala.palavras.json` |
| plano de cada cena | chamadas `tl.to("#cam", { ...at("P1"/"P2"/"P2d"/"P3"/"P1b") }, t)` e `forma(k, t)` |
| saídas | `sai0(seletor, início, {…}, duração)`, respeitando a regra 3 |
| faixa e logo | `faixa("#fLisE"/"#fLisD", t0, t1, lado)` e `logoEm(x, t)`, no lado oposto |
| durações | `data-duration` do root, de `#mix`, do `#desk` e do `#cam` · `F` (início do cartão final) |
| som | `mix.json`: `EV` (nome antigo ou uso, instante, ganho, motivo), `DUR`, `env` |

| Não mexer | Por quê |
| --- | --- |
| valores de `PLANO` (P1, P2, P2d, P3, P1b) | são a grade aprovada |
| `.cam` (`--k` e `clip-path` calculado) e `forma()` | é a troca sem rosto achatado |
| `.listras`, `.lab.cl` e os tamanhos mínimos do CSS | regras de leitura no celular |
| cartão final (`#fim`, feixes, ordem logo → CTA → tagline → url) | aprovado |
| ordem do script: `sai`/`sai0` declaradas antes de usar | chamar antes de definir quebra a página |

## Checklist por vídeo migrado (olhe na folha e nas tiras, não no código)

- [ ] **Grade:** nada a ler fora de y 290–1100 nem à direita de x 950; rosto na faixa dele.
- [ ] **Planos:** cada cena num plano; terço de baixo ocupado o vídeo todo (folha do celular, 1 quadro/s).
- [ ] **Tamanhos:** rótulo e pill ≥ 42, chip ≥ 48, título ≥ 96, CTA ≥ 64, url ≥ 52; tudo lê na folha do celular.
- [ ] **Faixa:** inteira de 0 a 1920, uma por cena, logo no canto oposto.
- [ ] **Título na palavra:** cada cena abre com título ou rótulo na palavra; rótulo → conteúdo ≤ 0,3 s; nenhum texto antes da palavra.
- [ ] **Colisões:** tira a 10 quadros/s de 1,2 s em cada troca de cena. Nenhum título sobre título ou cartão, nenhum quadro com 3/4 vazio, nenhum rosto achatado, nenhum quadro sem faixa. Cada elemento de cena tem um `sai`/`sai0` (confira cena a cena).
- [ ] **Sons:** `sincronizar_efeitos.py --aplicar`, uma passada só (na segunda, o ajuste persegue a imagem) → mixer → remontar o áudio.
- [ ] **Medidas:** `verificar_video.py --formato 1080x1920 --html index.html --sfx proj/SFX_MAP.json --folha folha.jpg` sem BLOQUEIA e sem aviso de RITMO, ANTI-SLIDES ou EFEITOS (> 80 ms). Meça no MP4 final comprimido. Um golpe que a sincronização persegue (o ajuste cresce a cada passada) sai do `mix.json`.
- [ ] **Entrega:** `-crf 22` → `conferir_exportacao.py`. Prova final: transcrever o MP4 e ler.
- [ ] **Crítica:** crítica com nota por um agente `verificador`.
- [ ] **Pendência humana (não bloqueia o modelo):** o responsável ouve a mix, os efeitos e a cama.

## Histórico

O modelo nasceu de três rodadas de crítica com nota (rosto pequeno, cartão vazio, faixa fragmentada, texto antes da palavra, saída engolida por comentário); cada correção virou uma regra acima. Ao corrigir algo que nasceu num projeto, suba a regra para este README antes do próximo vídeo.
