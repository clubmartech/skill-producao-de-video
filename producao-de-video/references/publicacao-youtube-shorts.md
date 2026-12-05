# Publicar no YouTube Shorts: o que a plataforma exige

Regras de plataforma que mudam o que se produz, não só o que se clica na hora de enviar. Conferidas na Ajuda do YouTube (versão em português) na época da escrita; a fonte de cada uma está na linha. Regra de plataforma envelhece: reconfira a página oficial, no idioma e no país do seu canal, antes de decidir com base nela. Publicar continua sendo ação do responsável, nunca da IA (regras do projeto, se houver).

Nenhum número entrou sem conferência na fonte oficial.

## 1. O que vira Short

| Regra | Consequência na produção | Fonte |
| --- | --- | --- |
| Vídeo **vertical ou quadrado** de **até 3 minutos** enviado pelo app ou pelo Studio desde 15/10/2024 é classificado como Short, sem hashtag nem ajuste | 16:9 nunca vira Short; acima de 3:00 vira vídeo longo. Entregue 1080×1920 (o Short aceita no máximo 1080p) | [answer/15424877](https://support.google.com/youtube/answer/15424877?hl=pt-BR) · [answer/12779649](https://support.google.com/youtube/answer/12779649?hl=pt-BR) · [answer/10059070](https://support.google.com/youtube/answer/10059070?hl=pt-BR) |
| Título de até 100 caracteres | o título não é a capa: siga `yt-package` | answer/10059070 |

## 2. Música e Content ID: a regra que decide a duração

- **Short com mais de 1 minuto e qualquer reivindicação ativa do Content ID (inclusive manual) é bloqueado no mundo todo**: ninguém assiste, não é recomendado e não monetiza até a reivindicação ser resolvida. O canal não recebe penalidade. Abaixo de 1 minuto as limitações continuam as de antes. ([answer/15424877](https://support.google.com/youtube/answer/15424877?hl=pt-BR))
- Músicas da **Biblioteca de Áudio dos Shorts** (a do app): a maioria vale por até 90 s num Short de 3 min; algumas param em 60 ou 30 s.
- Músicas da **Biblioteca de áudio do YouTube Studio** são livres de royalties e **não recebem reivindicação do Content ID**.

**Decisão de produção:**

| Trilha | Duração permitida sem risco |
| --- | --- |
| própria (`acervo-de-midia/scripts/trilha_sintetizada.py`) ou da Biblioteca de áudio do Studio | até 3:00 |
| qualquer outra (banco com licença, faixa de terceiro) | **até 0:59**; acima disso, troque a trilha ou corte |
| da biblioteca do app dos Shorts | o limite da própria faixa (90, 60 ou 30 s) |

Registre a origem da trilha no `README.md` da pasta `aprovado/` (já exigido na etapa 7 do `SKILL.md`).

## 3. Miniatura do Short

- Sobe-se **depois do envio**, no computador: YouTube Studio → Conteúdo → aba **Shorts** → o Short → Miniatura → **Fazer upload de arquivo** → Salvar. ([answer/72431](https://support.google.com/youtube/answer/72431?hl=pt-BR))
- Proporção **9:16**, idealmente **2160×3840**, altura mínima 640 px; até 50 MB. (mesma página)
- Upload de miniatura personalizada exige **conta verificada por telefone** (recursos intermediários). Sem o botão de upload, é isso que falta. ([answer/9890437](https://support.google.com/youtube/answer/9890437?hl=pt-BR))
- Composição da capa de Short: `ganchos-de-video` (auditor de tédio, seção capa). Do próprio vídeo, um quadro sai com `ffmpeg -ss <segundo> -i video.mp4 -frames:v 1 -q:v 2 capa.jpg`; para 2160×3840, renderize o quadro da capa em 2× na HyperFrames em vez de ampliar o JPG.

## 4. Declaração de uso de IA (Atributos → "Uso de IA")

([answer/14328491](https://support.google.com/youtube/answer/14328491?hl=pt-BR))

- **Marque Sim** quando o conteúdo **parece realista** e foi gerado ou alterado de forma significativa com IA: pessoa real dizendo ou fazendo o que não fez, cena realista que não existiu, **música gerada por IA como foco** do vídeo.
- **Não precisa declarar:** conteúdo **irrealista** (animação, desenho, motion gráfico), edição pequena e estética, e assistência de produção (roteiro, tópicos, título, **miniatura**, infográfico, legendas).
- Para conteúdo animado, o YouTube **pode pôr um rótulo sozinho** na descrição expandida; vem aviso no Studio.

Aplicado aqui: motion e desenho em código → Não. Rosto de uma pessoa real gerado ou alterado por IA em cena realista → **Sim** (e a regra de rosto do acervo continua valendo). Voz clonada narrando como se fosse gravação real → Sim.

## 5. Monetização: conteúdo inautêntico

Desde **15/07/2025** a política de "conteúdo repetitivo" se chama **conteúdo inautêntico** e cobre o que é **produzido em massa ou repetitivo**. ([answer/1311392](https://support.google.com/youtube/answer/1311392?hl=pt-BR))

- Não monetiza: conteúdo genérico, de modelo pronto, muito parecido de um vídeo para outro do mesmo canal, com baixo valor educativo, analítico ou narrativo; e **conteúdo de IA feito com modelos genéricos que parece produção em massa, sem perspectiva ou ideia original do criador**.
- A avaliação é do **canal inteiro**: vídeos que violam podem tirar a monetização de todos.
- Usar ferramenta automatizada é permitido; o resultado precisa mostrar a visão criativa do criador.

Para série (ex.: histórias reais animadas): mantenha o que é da marca (elenco, voz, comentário de martech no fim) e **varie o tipo de história e a estrutura** de um episódio para o outro. Lote de episódios idênticos trocando só o nome é exatamente o que a política descreve.

## 6. Checklist antes de entregar para publicar

- [ ] 1080×1920, vertical, ≤ 3:00, primeiro quadro já é o vídeo (sem preto de gravação)
- [ ] trilha com origem registrada; se não for própria nem da Biblioteca de áudio do Studio, duração ≤ 0:59
- [ ] capa 9:16 (ideal 2160×3840) separada, sem legenda nem interface por cima
- [ ] resposta do "Uso de IA" decidida pela §4, com o motivo no `README.md`
- [ ] título (≤ 100 caracteres) e descrição com as fontes, quando houver fato (`yt-package`)
- [ ] episódio de série diferente do anterior em tipo ou estrutura (§5)
