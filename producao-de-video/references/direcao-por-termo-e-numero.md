# Direção por termo e número: do pedido vago ao ajuste medido

Texto nosso. Complementa [regras de movimento](regras-de-movimento.md), [guia de prompt §3–4](guia-de-prompt-hyperframes.md) e [crítica com nota](critica-com-nota.md). **Em conflito, essas três vencem**: elas saíram de testes próprios com o responsável pelo projeto.

A ideia central: um adjetivo ("mais suave", "mais vida") faz o modelo devolver a média de tudo que já viu. Um termo de animação com número dá um ajuste localizado, que se confere quadro a quadro. Números pensados em **30 fps** (1 quadro ≈ 33 ms).

## 1. Tradutor de pedido vago

Vale para o pedido do responsável, para a nota do verificador e para o pedido que você mesmo escreve para a HyperFrames. **Traduza, mostre a tradução e confirme antes de mexer** quando vier do responsável; vindo do verificador, aplique e registre.

| O que chega | O que normalmente significa | Pedido com termo e número |
| --- | --- | --- |
| "faz uma animação bonita" | falta estilo, referência e paleta | dialeto pelo nome (`estilos-de-referencia.md`) + `frame.md` + o que **não** pode |
| "deixa mais suave" | curva linear ou entrada curta demais | trocar linear por ease-out forte (`cubic-bezier(0.16, 1, 0.3, 1)` / `expo.out`) e alongar a entrada de 8 para 12–14 quadros |
| "deixa mais dinâmico" | falta preparação e peso | antecipação de 3–5 quadros antes do momento-herói; rebote só onde a regra permite (pill, selo, mascote) |
| "faz os textos aparecerem" | ordem e ênfase indefinidas | palavra por palavra, 3 quadros entre elas, a palavra-chave segura 6 quadros a mais antes de entrar |
| "tá rápido demais" | quase sempre falta **permanência**, não velocidade | manter as entradas e alongar o assentamento com idle vivo (≥ 1 s de leitura; `guia-de-prompt` §4.1) |
| "tá sem vida" | câmera parada, cena sem profundidade | push-in contínuo de 4% na cena + 3 planos de profundidade (frente 100%, meio 40%, fundo 10%) |
| "coloca um efeito" | enfeite sem função | uma **ação secundária** com função: o marca-texto se desenha em 10 quadros depois que a palavra pousa |
| "tá estranho" | defeito sem endereço | o quadro (ou segundo), o elemento e o reparo: "aos 0,6 s o selo cruza o título; sobe 20 px e entra 4 quadros depois" |
| "pode animar" (sem quadro aprovado) | atalho que gera retrabalho | voltar ao portão de variantes paradas (`direcao-editorial.md` §10) |
| "não gostei, refaz" | refazer do zero joga fora o que estava certo | devolutiva manter / descartar / refinar (`critica-com-nota.md`) |

Diagnóstico de "cara de IA" segue a mesma lógica: para cada problema, **momento → termo técnico → por que denuncia → frase com número para corrigir**. Os termos que mais aparecem: movimento linear, falta de antecipação, stagger uniforme ("metralhadora"), sem hierarquia (tudo se mexe junto), câmera parada, mudança em 1 quadro, feixe de luz com borda dura.

## 2. Princípios com número (o que as regras atuais ainda não fixavam)

| Princípio | Regra para pedir e conferir | Onde **não** usar |
| --- | --- | --- |
| **Hierarquia** | o herói entra sozinho; nada mais se mexe nos primeiros ~15 quadros dele | — |
| **Duração mínima** | nenhum movimento abaixo de 4 quadros; título ~12, selo ~8 | — |
| **Spacing** | no último terço do movimento os quadros ficam juntos (o objeto quase para antes de assentar); é o que a curva ease-out controla | — |
| **Antecipação** | recuo ou encolhimento de 6–8% por 3–5 quadros antes da ação principal | título e logo (entram por máscara, sem quique: `regras-de-movimento.md`) |
| **Preparação do momento-herói** | a cena escurece ~20% por 8 quadros e abre na hora H | aula gravada (mexe no tom de pele) |
| **Squash and stretch** | achata na batida e estica na velocidade **preservando volume** (achata 15% na altura → alarga 15% na largura); assenta em ~9 quadros | texto de leitura, interface real |
| **Follow-through** | as partes soltas (sombra, selo, segunda linha) seguem 1–3 quadros depois que a principal para | — |
| **Stagger variado** | 2–4 quadros entre itens parecidos e um respiro maior (≈ 6 quadros) antes do item importante; intervalo igual em tudo é "metralhadora" | — |
| **Arco** | caminho curvo separando os eixos: X em ease-out, Y em ease-in (coisa caindo) | movimento de interface (cursor, card) |
| **Smear / motion blur** | só durante o deslocamento rápido: esticar até 20% no sentido do movimento e borrar ~2 px; volta a nítido ao pousar | texto parado; nunca `will-change` em elemento que a câmera escala |
| **Nada muda em 1 quadro** | flash, troca de cor e corte de luz sobem em ≥ 6 quadros e descem em ≥ 8 | corte seco entre cenas (é decisão, não defeito) |
| **On twos** | personagem e ilustração a 12 poses/s; câmera e texto a 30 (quantizar pelo índice do quadro: `guia-de-prompt` §4.8) | texto de leitura |
| **Luz que reage** | tudo que a luz toca muda junto (sombra, cor, brilho); feixe volumétrico mais forte na fonte, some com a distância, borda suave, só onde há névoa | — |
| **Bloom** | só nas luzes mais fortes, raio ~12 px | texto (nunca) |
| **Paleta com função** | 3–5 cores, cada uma com um trabalho (fundo, texto, destaque); o destaque só no que importa | as cores vêm do `marca.json` e do `frame.md`, nunca do pedido avulso |

## 3. Personagem desenhado em código (SVG)

Quando o vídeo tiver personagem ilustrado (mascote, desenho de cena), o que evita personagem que "muda de cara" entre cenas:

1. **Ficha do elenco antes do código:** nome, silhueta, 3–5 cores em hexadecimal, um traço marcante presente em toda cena, expressões que a história pede.
2. **Cores e proporções em constantes no topo do arquivo**; cada personagem é **uma função** que devolve o grupo SVG, usada por todas as cenas. Cabeça, tronco, braços e pernas em grupos separados que giram nas articulações.
3. Vida mínima: piscada a cada 3–4 s, respiração, boca que mexe quando a fala é dele.
4. Corrigir personagem diferente numa cena = voltar às constantes e fazer a cena chamar a mesma função, sem mexer no resto.

A família visual do mascote da marca (se houver) continua valendo; isto é técnica de construção, não estilo.

## 4. Conflitos com os guias de origem (decididos)

| O guia pede | Aqui vale | Por quê |
| --- | --- | --- |
| overshoot de 10–12% no título | **título e logo sem rebote** | `regras-de-movimento.md`, testes |
| hold de 1 s com tudo parado | **permanência com idle vivo** (1–2% de respiração, deriva) | `guia-de-prompt-hyperframes.md` §4.1; exceção única do `fala-construida` |
| punch-in a cada 2–3 cortes | **punch-in na mudança de ideia** | `edicao-youtube-longo.md` |
| cortar toda pausa acima de 0,3 s | **corte pelo silêncio medido, preservando a respiração** | `reels-com-apresentador.md` |
| estilos "no espírito de" estúdios conhecidos | dialetos da skill + `marca.json` | marca própria; referência externa não é pedido |
