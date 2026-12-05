#!/usr/bin/env python3
"""Som padrão por uso e por tipo de vídeo, para os mixers dos modelos (edicao-de-aula · apresentador-mista · shorts-reels).

    import sons_padrao
    P = sons_padrao.Padrao("video")            # "aula" | "video" | "reels"
    s = P.resolver("pop")                       # nome antigo do mapa de efeitos OU o nome do uso ("item-surge")
    s["caminho"], s["pico"], s["uso"]           # wav tratado, instante do pico (s), uso a que pertence
    inicio = max(0.0, t_visual - s["pico"])     # o PICO do som cai no instante visual
    ev = P.aplicar_ajustes(ev, "SFX_AJUSTES.json")   # correção medida no vídeo renderizado (sincronizar_efeitos.py)

Os sons e o mapa ficam na pasta `SFX Padrão/` dentro da pasta de áudio de `ATIVOS_DIR` (padrão `$ATIVOS_DIR/audio`; troque com
`AUDIO_DIR`), gerados por padronizar_sons.py. Nome antigo sem uso escolhido → cai no som de sempre em `SFX Sintetizados/`, com o
pico da tabela PICO_ANTIGO. O mesmo uso aparece várias vezes → rodízio
entre os sons do tipo (o 1º é o principal), para nunca soarem duas iguais seguidas.
"""
import json
import os
import sys

sys.dont_write_bytecode = True

PICO_ANTIGO = {"boom-espacial": 0.42, "brilho": 0.02, "click": 0, "conexao": 0.07, "drone-cosmico": 4.61, "encaixe": 0.05,
               "entrada-whoosh": 0.29, "impacto": 0.02, "impacto-curto": 0.02, "pop": 0, "pouso": 0, "pouso-leve": 0,
               "riser": 1.55, "riser-curto": 0.76, "swish-agudo": 0.07, "tick": 0, "varredura-reversa": 1.15, "whoosh-curto": 0.12,
               "whoosh-longo": 0.36, "sucesso": 0.12, "zap": 0.04, "pad-swell": 1.32, "sub-drop": 0, "glitch": 0.10}


def pasta_de_audio():
    """Pasta de áudio do projeto: AUDIO_DIR, ou $ATIVOS_DIR/audio (ATIVOS_DIR padrão: $PROJETO_RAIZ/ativos; sem PROJETO_RAIZ, o diretório atual)."""
    if os.environ.get("AUDIO_DIR"):
        return os.environ["AUDIO_DIR"]
    raiz = os.environ.get("PROJETO_RAIZ") or os.getcwd()
    return os.path.join(os.environ.get("ATIVOS_DIR") or os.path.join(raiz, "ativos"), "audio")


class Padrao:
    def __init__(self, tipo, raiz=None):
        assert tipo in ("aula", "video", "reels", "aula-v2"), tipo
        self.tipo = tipo
        self.reserva = {"aula-v2": "aula"}.get(tipo)   # aula-v2 (pacote alternativo): uso sem som próprio cai no tipo "aula"
        # `raiz` (opcional) é a pasta de áudio; sem ela, a do projeto (pasta_de_audio)
        self.audio = raiz or pasta_de_audio()
        self.pasta = None
        # Pasta do projeto primeiro; SFX_COPIA_LOCAL aponta uma cópia fora da nuvem (útil enquanto a sincronização não termina)
        copia = os.environ.get("SFX_COPIA_LOCAL")
        for p in (os.path.join(self.audio, "SFX Padrão"),) + ((os.path.join(copia, "SFX Padrão"),) if copia else ()):
            if os.path.exists(os.path.join(p, "sons-por-uso.json")):
                self.pasta = p
                break
        self.dados = json.load(open(os.path.join(self.pasta, "sons-por-uso.json"), encoding="utf-8")) if self.pasta else {}
        self.kit = os.path.join(self.audio, "SFX Sintetizados")
        self.cont = {}
        self._orig = {}

    def _uso(self, nome):
        usos = self.dados.get("usos", {})
        if nome in usos and usos[nome]["selecionados"]:
            return nome
        return self.dados.get("substitui_uso", {}).get(nome)

    def resolver(self, nome):
        """nome antigo (ex.: "pop") ou nome do uso ("item-surge") → dict(nome, caminho, pico, uso)."""
        uso = self._uso(nome)
        pt = self.dados["usos"][uso]["por_tipo"] if uso else {}
        ids = pt.get(self.tipo) or (pt.get(self.reserva) if self.reserva else None)
        if uso and ids:
            i = self.cont.get(uso, 0)
            self.cont[uso] = i + 1
            n = ids[i % len(ids)]
            return {"nome": n, "caminho": os.path.join(self.pasta, n + ".wav"), "pico": self.dados["pico"].get(n, 0.0), "uso": uso}
        return {"nome": nome, "caminho": os.path.join(self.kit, nome + ".wav"), "pico": PICO_ANTIGO.get(nome, 0.0), "uso": None}

    def ganho_extra_db(self, s):
        """Sons de impacto grande (assinatura, espaço) pedem menos ganho que os de interface (convenção dos mixers)."""
        return -1 if s["uso"] in ("assinatura", "espaco", "antes") else 2

    def aplicar_ajustes(self, ev, arq):
        """ev = lista de tuplas cujo 1º item é o nome antigo e o 2º o instante (s). arq = JSON {"nome@instante": delta_s}
        medido no vídeo renderizado por sincronizar_efeitos.py. Devolve a lista com os instantes corrigidos."""
        if not arq or not os.path.exists(arq):
            for e in ev:
                self._orig[(e[0], round(e[1], 3))] = e[1]
            return ev
        aj = json.load(open(arq, encoding="utf-8"))
        out = []
        for e in ev:
            d = aj.get(f"{e[0]}@{e[1]:.2f}", 0.0)
            novo = (e[0], round(e[1] + d, 3)) + tuple(e[2:])
            self._orig[(novo[0], novo[1])] = e[1]
            out.append(novo)
        return out

    def original(self, nome, t):
        """Instante original (antes do ajuste) de um evento já ajustado — o mapa de efeitos grava este valor."""
        return self._orig.get((nome, round(t, 3)), t)
