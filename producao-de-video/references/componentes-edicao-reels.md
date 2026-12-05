# Quatro componentes para Reels

Monte sobre o modelo 9:16 existente. Copie `efeitos-editoriais.mjs` com o projeto e chame `anexarEfeito` na mesma timeline pausada do HyperFrames. Defina a janela de visibilidade do container nessa timeline e posicione fora de rosto, legenda e áreas reservadas do canal. Use uma instância por beat. O módulo não instala dependências, busca dados nem baixa mídia.

| Componente | Estilo e gatilho | Leitura e mídia | Alternativa |
| --- | --- | --- | --- |
| Barra de prompt | Tutorial em Tela; começar no verbo que introduz o comando | Mostre só o trecho útil, mantenha o texto completo até dar tempo de lê-lo no celular; rotule como ilustração se não for a tela real | Card estático com o comando |
| Cartão de repositório | Produto em Foco ou Boletim Martech; entrar ao citar o projeto | Nome, origem e descrição conferidos; mantenha até a próxima ideia e informe data se mostrar contagens | Nome e domínio em uma linha |
| Replay com relógio | Replay Anotado; congelar no evento explicado, retomar no mesmo ponto | Use evidência autorizada, frame congelado da própria captura e FPS de origem; reserve a pausa para a explicação | Still anotado, sem simular vídeo correndo |
| Slider antes/depois | Grade Tipográfica ou Replay Anotado; varrer quando a diferença for introduzida | Dois frames alinhados com o mesmo enquadramento e rótulos persistentes; mantenha o resultado final para leitura | Dois cards lado a lado |

## Contrato de HTML e tempo

- `prompt`: coloque um filho `[data-prompt]`; passe `texto` e use `duracao` para a digitação, não para o tempo de leitura. O módulo escreve texto, não HTML.
- `repositorio`: monte o conteúdo no próprio container; o módulo faz a entrada. Use um wrapper se o layout exigir outro transform.
- `slider`: empilhe antes e depois no mesmo retângulo; use `[data-depois]` no plano superior e `[data-divisor]` na linha com posição absoluta. Os rótulos ficam fora das camadas recortadas.
- `replay`: coloque `[data-timecode]`. Em segundos, passe `origem` (início do recorte na mídia), `rodar` (tempo até congelar), `pausa` e `duracao` total. Na composição, alinhe três segmentos: vídeo até `origem + rodar`, imagem parada neste mesmo frame pela pausa, vídeo retomado a partir de `origem + rodar`. Use os segmentos e o frame preparados previamente no fluxo de mídia; o módulo anima **o relógio**, não o vídeo. Silencie ou trate o áudio da captura quando necessário.

```js
import { anexarEfeito } from "./efeitos-editoriais.mjs";
anexarEfeito(tl, document.querySelector("#prompt-demo"), {
  tipo: "prompt", inicio: 4.2, duracao: 0.8, texto: "Resuma os gargalos por etapa.",
});
```

Confira quadros no início, meio e fim do efeito, incluindo busca para trás na timeline. No replay, relógio e imagem devem parar e retomar juntos. No slider, confira alinhamento e contraste. Antes do master, aprove o trecho no celular. Nenhum efeito substitui a auditoria da montagem e as verificações do Reel.
