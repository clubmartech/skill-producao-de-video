# Dublagem e legenda em outro idioma

Referência da skill `producao-de-video`. Abra quando o pedido for levar um vídeo que já existe para outro idioma: "legenda em inglês", "versão em espanhol", "dubla essa aula", "faz a versão internacional do vídeo".

O princípio: **o texto vem antes da voz.** Quase todo erro caro de dublagem nasce de gerar áudio a partir de uma transcrição ou tradução que ninguém revisou. Legenda é a entrega mais barata e a que sobra quando a voz ou a sincronia labial falham, por isso ela vem primeiro.

## As etapas, cada uma com portão

| Etapa | Produz | Portão (quem aprova) |
| --- | --- | --- |
| 1. Escopo | idioma de origem, idiomas de destino, modo de entrega por idioma, glossário | pessoa aprova |
| 2. Texto | transcrição corrigida da origem + tradução revisável por idioma | pessoa aprova **antes de qualquer voz** |
| 3. Plano por cena | modo de cada trecho, riscos de tempo, texto na tela a trocar | pessoa aprova |
| 4. Legendas e amostra de voz | arquivos de legenda por idioma; **uma** amostra dublada da cena principal | pessoa aprova a amostra antes do lote |
| 5. Áudio e montagem | dublagem completa, mixagem, um arquivo por idioma | conferência técnica |
| 6. Pacote | vídeo, legenda e metadados por idioma, nomeados pelo código do idioma | pessoa aprova antes de publicar |

## 1. Escopo

Para cada idioma, escolha um modo:

| Modo | Quando |
| --- | --- |
| **só legenda** | padrão; aula, tutorial, vídeo com tela; o público lê |
| **só dublagem** | vídeo de narração sem rosto falando em close; animação, explicador |
| **dublagem com cobertura** | há rosto falando, mas o trecho pode ser coberto por tela, B-roll ou gráfico onde a boca não bate |
| **sincronia labial** | só nos planos de frente, boca nítida, poucos segundos; caro e frágil, nunca no vídeo inteiro |

Escreva o idioma com o código regional (`es-MX`, `es-ES`, `pt-PT`, `en-US`): "espanhol" sozinho é ambíguo.

O **glossário** lista o que não se traduz: nome da marca, nome de produto, nome de ferramenta, sigla técnica consagrada, nome de pessoa. Liste também a pronúncia de cada termo que a voz sintética costuma errar.

## 2. Texto

1. **Transcrição da origem com tempos.** Corrija nomes, termos, números, quem fala e a chamada para ação antes de traduzir: erro na origem se multiplica por idioma.
2. **Tradução revisável.** Um documento por idioma, alinhado aos trechos da origem, com os termos protegidos marcados. A tradução de máquina é rascunho; quem aprova é uma pessoa que lê o idioma.
3. **Meça a expansão.** Espanhol e alemão costumam sair 20 a 30% mais longos que o inglês, e o português também ocupa mais tempo que o inglês. Marque os trechos que não vão caber no tempo original.

## 3. Plano por cena

Mapeie os trechos de risco:

- fala rápida, texto jurídico denso, vários falantes, cortes rápidos, boca em close;
- **texto embutido no vídeo**: interface, cartela, nome na tela, legenda queimada, gráfico com rótulo. Decida para cada um: trocar, cobrir ou manter com legenda. Descobrir isso só na montagem obriga a refazer.

Onde o texto traduzido não couber: resuma a fala, estique a pausa, cubra com imagem ou aceite o deslocamento dentro de uma tolerância combinada (meio segundo é um bom teto por trecho).

## 4. Legendas primeiro, depois uma amostra

- Gere a legenda de todos os idiomas antes de qualquer voz. Se a dublagem travar, a legenda já é uma entrega.
- Antes do lote, gere a dublagem de **uma** cena, a mais importante, e peça aprovação da voz, do ritmo e da pronúncia. Gerar dez arquivos numa direção que a pessoa não queria é o erro mais caro do fluxo.
- Registre qual voz e qual configuração foram usadas em cada idioma; a próxima peça repete a mesma.

## 5. Áudio e montagem

- Dublagem a partir da tradução **aprovada**, nunca da saída bruta.
- Preserve a estrutura e a qualidade do vídeo de origem; não reduza resolução ao gerar cada idioma.
- A chamada para ação, o texto legal e o nome da marca precisam sobreviver à tradução: confira um por um.
- Sincronia labial é opcional e marcada como tal; se a ferramenta falhar, o idioma segue com dublagem e cobertura.

## 6. Conferência e pacote

Por idioma, antes de entregar:

- ouça o arquivo inteiro: voz inteligível, sem palavra cortada, volume igual ao dos outros idiomas;
- legenda sincronizada com a fala daquele idioma;
- termos do glossário intactos;
- nome do arquivo com o código do idioma (`aula-03.es-MX.mp4`, `aula-03.es-MX.srt`).

## Erros comuns

- Gerar voz antes de revisar o texto.
- Deixar o nome do produto mudar de idioma para idioma.
- Tratar a tradução como se coubesse no tempo original.
- Aplicar sincronia labial em todo plano, inclusive de lado ou de longe.
- Esquecer o texto embutido até a montagem.
- Clonar a voz de uma pessoa sem a autorização dela para aquele uso e aquele idioma.
