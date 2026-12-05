#!/usr/bin/env python3
"""Roteiro aprovado → insumos da produção: valida a tabela de cenas e gera o esqueleto do plano de edição.

  python3 roteiro_para_brief.py roteiro.md --saida pasta [--duracao 40] [--so-validar]

Entrada: um .md com a tabela de cenas completa (references/tabela-de-cenas.md §1) OU fichas por cena
(§5.1: linha `C01 · ~0:00–0:04 · gancho · camera-espaco` seguida de `- Campo: valor`). O cabeçalho de uma
linha antes da cena/tabela (`Tema · objetivo · …`) é copiado para o plano, se existir.

Saída (em --saida):
  cenas.json               as cenas normalizadas (fonte para os próximos scripts)
  plano-de-edicao.md       esqueleto dos 9 itens de references/direcao-editorial.md §9, com timeline preenchida
  assets.md                tabela cena → asset → status → caminho B, para a etapa 3 (acervo-de-midia)
  SFX_MAP.rascunho.json    golpes pedidos na coluna Som, com instante provisório; vira SFX_MAP.json na etapa 4,
                           depois de escolher o arquivo de cada som e medir o instante na fala gravada

Validação (portão automático da tabela, §7): erro = tempo ilegível, buraco/sobreposição, tipo ou função fora do
vocabulário, ID repetido, cena com pessoa sem `Humano`; aviso = soma ≠ --duracao (±10%), texto na tela sem
fala, asset sem status reconhecido, dependência incerta sem caminho B, [sfx: …] sem evento visual.
Linhas opcionais de camada (`Câmera`, `Luz`, `Cenário`, `Efeito`; references/camadas-de-direcao.md §3), na
ficha ou dentro de Visual, vão para a seção 3.1 do plano. Saída 1 se houver erro.
O que o script não vê: se a função faz sentido, se o tom passa (references/tom-audiovisual.md), se a piada sobra.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

sys.dont_write_bytecode = True

TIPOS = {"camera", "camera-enfase", "camera-motion", "camera-espaco", "aula", "demo", "cena", "broll",
         "transformacao", "ilustracao", "motion-humano"}
COM_PESSOA = {"camera", "camera-enfase", "camera-motion", "camera-espaco", "aula", "demo", "motion-humano"}
FUNCOES = {"gancho", "contexto", "tensao", "mecanismo", "exemplo", "virada", "prova", "quebra", "regancho",
           "sintese", "cta"}
STATUS = ("tenho", "gravar", "print", "gerar", "banco", "pendente")
INCERTO = ("pendente", "gerar", "banco", "print")
CAMPOS = {"id": "id", "tempo": "tempo", "funcao": "funcao", "tipo": "tipo", "fala": "fala",
          "texto na tela": "tela", "tela": "tela", "visual": "visual", "humano": "humano", "som": "som",
          "caminho b": "caminho_b", "asset": "asset",
          "camera": "camera", "luz": "luz", "cenario": "cenario", "efeito": "efeito"}
CAMADAS = ("camera", "luz", "cenario", "efeito")  # references/camadas-de-direcao.md §3


def chave(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[`*_]", "", s).strip()


def vazio(v):
    return not v or v.strip() in ("—", "-", "–", "")


def segundos(t):
    p = t.strip().split(":")
    return float(p[0]) * 60 + float(p[1].replace(",", ".")) if len(p) == 2 else float(p[0].replace(",", "."))


def intervalo(tempo):
    t = tempo.strip().replace("`", "")
    prov = t.startswith("~")
    m = re.match(r"~?\s*([\d:.,]+)\s*[–—-]\s*([\d:.,]+)$", t)
    if not m:
        return None
    return segundos(m.group(1)), segundos(m.group(2)), prov


def ler_tabela(linhas):
    for i, l in enumerate(linhas):
        if l.strip().startswith("|") and i + 1 < len(linhas) and re.match(r"^\s*\|[\s:|-]+\|\s*$", linhas[i + 1]):
            cab = [chave(c) for c in l.strip().strip("|").split("|")]
            if "id" in cab and "funcao" in cab and "tipo" in cab:
                cenas = []
                for r in linhas[i + 2:]:
                    if not r.strip().startswith("|"):
                        break
                    cel = [c.strip() for c in r.strip().strip("|").split("|")]
                    cenas.append({CAMPOS[c]: cel[j] if j < len(cel) else "" for j, c in enumerate(cab) if c in CAMPOS})
                return cenas
    return None


def ler_fichas(linhas):
    cenas, atual = [], None
    for l in linhas:
        m = re.match(r"^\s*(C\d+[a-z]?)\s*·\s*([^·]+)·\s*([^·]+)·\s*(.+?)\s*$", l)
        if m:
            atual = {"id": m.group(1), "tempo": m.group(2).strip(), "funcao": m.group(3).strip(), "tipo": m.group(4).strip()}
            cenas.append(atual)
            continue
        if atual is None:
            continue
        if not l.strip().startswith("-"):
            continue
        campo = None
        for parte in re.split(r"\s+·\s+", re.sub(r"^\s*-\s*", "", l)):
            k, _, v = parte.partition(":")
            if v and chave(k) in CAMPOS:
                campo = CAMPOS[chave(k)]
                atual[campo] = v.strip()
            elif campo:
                atual[campo] += " · " + parte.strip()
    return cenas or None


def camadas_do_visual(c):
    """Na tabela completa, `Câmera: … · Luz: …` vêm dentro de Visual; copia para o campo próprio se faltar."""
    for parte in re.split(r"\s+·\s+", c.get("visual", "") or ""):
        k, _, v = parte.partition(":")
        k = CAMPOS.get(chave(k))
        if v.strip() and k in CAMADAS and vazio(c.get(k)):
            c[k] = v.strip()


def validar(cenas, duracao):
    erros, avisos, fim_ant, ids = [], [], 0.0, set()
    for c in cenas:
        camadas_do_visual(c)
        cid = c.get("id", "?")
        if cid in ids:
            erros.append(f"{cid}: ID repetido")
        ids.add(cid)
        iv = intervalo(c.get("tempo", ""))
        if not iv:
            erros.append(f"{cid}: tempo ilegível '{c.get('tempo')}'")
        else:
            ini, fim, prov = iv
            c["inicio"], c["fim"], c["provisorio"] = ini, fim, prov
            if fim <= ini:
                erros.append(f"{cid}: fim antes do início")
            if abs(ini - fim_ant) > 0.05:
                erros.append(f"{cid}: {'buraco' if ini > fim_ant else 'sobreposição'} de {abs(ini - fim_ant):.2f} s antes da cena")
            fim_ant = fim
        tipo = chave(c.get("tipo", ""))
        c["tipo"] = tipo
        if tipo.split(":")[0] not in TIPOS:
            erros.append(f"{cid}: tipo '{tipo}' fora do vocabulário")
        func = chave(c.get("funcao", ""))
        c["funcao"] = func
        if func not in FUNCOES:
            erros.append(f"{cid}: função '{func}' fora da lista")
        if tipo.split(":")[0] in COM_PESSOA and vazio(c.get("humano")):
            erros.append(f"{cid}: cena com pessoa sem 'Humano'")
        if not vazio(c.get("tela")) and vazio(c.get("fala")):
            avisos.append(f"{cid}: texto na tela sem fala que o dispare")
        if re.search(r"\[\s*sfx\s*:", c.get("som", "") or "", re.I) and vazio(c.get("visual")) and vazio(c.get("efeito")):
            avisos.append(f"{cid}: efeito sonoro sem evento visual descrito (camadas-de-direcao.md §6)")
        asset = chave(c.get("asset", ""))
        if not any(s in asset for s in STATUS):
            avisos.append(f"{cid}: asset sem status reconhecido ({', '.join(STATUS)})")
        if any(s in asset for s in INCERTO) and vazio(c.get("caminho_b")):
            avisos.append(f"{cid}: asset incerto ('{c.get('asset')}') sem caminho B")
    if duracao and cenas and abs(fim_ant - duracao) > duracao * 0.10:
        avisos.append(f"soma {fim_ant:.1f} s ≠ duração alvo {duracao:.0f} s (±10%)")
    return erros, avisos


def fmt(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def gerar(cenas, cabecalho, origem, saida, biblia=""):
    os.makedirs(saida, exist_ok=True)
    json.dump({"origem": os.path.abspath(origem), "cabecalho": cabecalho, "biblia": biblia, "cenas": cenas},
              open(os.path.join(saida, "cenas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    prov = any(c.get("provisorio") for c in cenas)
    usados = sorted({c["tipo"] for c in cenas})
    tl = ["| # | início–fim | cena | entrada | gatilho (palavra @ tempo) | visual | asset |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for c in cenas:
        gat = f"\"{c['tela'].strip(chr(34))}\" @ medir" if not vazio(c.get("tela")) else "medir na transcrição"
        tl.append(f"| {c['id']} | {fmt(c['inicio'])}–{fmt(c['fim'])}{' ~' if c.get('provisorio') else ''} | {c['tipo']} | "
                  f"{c['funcao']} | {gat} | {c.get('visual', '—') or '—'} | {c.get('asset', '—') or '—'} |")
    blocos = "\n".join(f"- {c['id']} {fmt(c['inicio'])}–{fmt(c['fim'])} · {c['funcao']} · {c['tipo']} · {c.get('fala', '') or '—'}" for c in cenas)
    cam = [f"| {c['id']} | " + " | ".join(c.get(k) or "herda" for k in CAMADAS) + " |"
           for c in cenas if any(not vazio(c.get(k)) for k in CAMADAS)]
    camadas = ("| Cena | Câmera | Luz | Cenário | Efeito |\n| --- | --- | --- | --- | --- |\n" + "\n".join(cam)) if cam else \
        "Nenhuma cena muda câmera, luz, cenário ou efeito: tudo herda a bíblia do vídeo (ou [PENDENTE] se não houver bíblia)."
    plano = f"""# Plano de edição — rascunho gerado de {os.path.basename(origem)}

> Gerado por `roteiro_para_brief.py`. Preencha o que está `[PENDENTE]` antes de pedir aprovação (direcao-editorial.md §9).
> {'Tempos provisórios (modo guia): a timeline se refaz com a transcrição da gravação; a gravação vence o roteiro.' if prov else 'Tempos do roteiro fechado; confira com a locução gravada.'}

**Cabeçalho do roteiro:** {cabecalho or '[PENDENTE]'}

## 1. Fonte
[PENDENTE: arquivo, duração, resolução, fps; `locked-final-cut` se houver gravação]

## 2. Leitura e orientações
{blocos}

O que ficou de fora e por quê: [PENDENTE]

## 3. Dialeto e intensidade
[PENDENTE: dialeto dominante, tempero, sutil | equilibrada | dominante]

### 3.1 Camadas que mudam por cena (camadas-de-direcao.md)
**Bíblia do vídeo (o que "herda" quer dizer):** {biblia or '[PENDENTE: linha `Bíblia:` ausente no roteiro; sem ela, toda cena com pessoa precisa dizer cenário e luz]'}

{camadas}

## 4. Recursos do repertório
Usados: {', '.join(f'`{t}`' for t in usados)} · Fora: [PENDENTE, com motivo]

## 5. Curva de energia
[PENDENTE: onde é seco, onde respira, onde é denso]

## 6. Zona do rosto a preservar
[PENDENTE: coordenadas medidas nos quadros]

## 7. Timeline
{chr(10).join(tl)}

## 8. Correções de nome na tela
[PENDENTE]

## 9. Animatic
{'Obrigatório (45 s ou mais).' if cenas and cenas[-1]['fim'] >= 45 else 'Dispensado (menos de 45 s); vale a amostra de 10 s da etapa 5.5.'}
"""
    open(os.path.join(saida, "plano-de-edicao.md"), "w", encoding="utf-8").write(plano)

    am = ["# Assets por cena (etapa 3)", "", "| Cena | Tipo | Asset | Status | Caminho B |", "| --- | --- | --- | --- | --- |"]
    for c in cenas:
        a = c.get("asset", "") or "—"
        st = next((s for s in STATUS if s in chave(a)), "?")
        am.append(f"| {c['id']} | {c['tipo']} | {a} | {st} | {c.get('caminho_b', '—') or '—'} |")
    open(os.path.join(saida, "assets.md"), "w", encoding="utf-8").write("\n".join(am) + "\n")

    sfx = []
    for c in cenas:
        for m in re.finditer(r"\[\s*sfx\s*:\s*([^\]]+)\]", c.get("som", "") or "", re.I):
            sfx.append({"cena": c["id"], "descricao": m.group(1).strip(), "arquivo": None,
                        "instante": round(c["inicio"], 2), "instante_original": round(c["inicio"], 2), "provisorio": True})
    json.dump(sfx, open(os.path.join(saida, "SFX_MAP.rascunho.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return len(sfx)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro")
    ap.add_argument("--saida")
    ap.add_argument("--duracao", type=float)
    ap.add_argument("--so-validar", action="store_true")
    a = ap.parse_args()
    if not a.so_validar and not a.saida:
        sys.exit("informe --saida ou use --so-validar")
    linhas = open(a.roteiro, encoding="utf-8").read().splitlines()
    cenas = ler_tabela(linhas) or ler_fichas(linhas)
    if not cenas:
        sys.exit("nenhuma tabela de cenas (colunas ID, Função, Tipo) nem ficha por cena (C01 · tempo · função · tipo) encontrada")
    eh_biblia = lambda l: chave(l.lstrip()).startswith("biblia:")
    biblia = next((l.split(":", 1)[1].strip().strip("`") for l in linhas if eh_biblia(l)), "")
    cab = next((l.strip().strip("`") for l in linhas
                if l.count("·") >= 3 and not eh_biblia(l) and not l.lstrip().startswith(("|", "C", "-"))), "")
    erros, avisos = validar(cenas, a.duracao)
    for e in erros:
        print(f"ERRO   {e}")
    for w in avisos:
        print(f"AVISO  {w}")
    print(f"{len(cenas)} cena(s) · {fmt(cenas[-1].get('fim', 0))} · {len(erros)} erro(s), {len(avisos)} aviso(s)")
    if erros:
        sys.exit(1)
    if not a.so_validar:
        n = gerar(cenas, cab, a.roteiro, a.saida, biblia)
        print(f"→ {a.saida}/cenas.json · plano-de-edicao.md · assets.md · SFX_MAP.rascunho.json ({n} golpe(s))")


if __name__ == "__main__":
    main()
