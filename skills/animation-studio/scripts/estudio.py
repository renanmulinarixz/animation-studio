"""Planejamento local do Animation Studio. Python 3.11+, só biblioteca padrão."""
import argparse
import csv
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = {
    "tema": ("O que vai aparecer no vídeo?", "Assunto, produto ou situação"),
    "objetivo": ("O que deve mudar para quem assistir?", "Resultado, sensação ou ação desejada"),
    "publico": ("Quem vai assistir?", "Público e familiaridade com o tema"),
    "destino": ("Onde será exibido?", "Canal, tela ou evento"),
    "formato": ("Qual formato e duração?", "Orientação, duração, quantidade de versões"),
    "estilo": ("Que linguagem visual você quer?", "Escolha abaixo ou descreva uma direção nova"),
    "referencias": ("Há referências ou materiais obrigatórios?", "Arquivos, links, trechos ou nenhum"),
    "som": ("Como deve soar?", "Idioma, música, locução, áudio original ou silêncio"),
    "entrega": ("O que precisa receber?", "Ideias, roteiro, prova, edição ou filme final"),
    "limites": ("O que devemos preservar ou evitar?", "Prazo, verba, privacidade, restrições e aprovações"),
}
PROFILES = {
    "planejamento": ["pesquisa", "roteiro"],
    "filmagem": ["pesquisa", "roteiro", "arte", "montagem"],
    "edicao": ["montagem"],
    "animacao": ["pesquisa", "roteiro", "arte", "animacao", "montagem"],
    "hibrido": ["pesquisa", "roteiro", "arte", "geracao", "animacao", "montagem"],
    "geracao": ["roteiro", "arte", "geracao", "montagem"],
    "som": ["som", "montagem"],
}


def catalog():
    with (ROOT / "assets/estilos.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def norm(s):
    return unicodedata.normalize("NFKD", s.strip().casefold()).encode("ascii", "ignore").decode()


def speech(data, sound):
    """Preferência explícita, restrições e indícios de fala no briefing."""
    choice = data.get("voz", "avaliar")
    if choice not in ("avaliar", "dialogo", "narracao", "original", "sem_fala"):
        raise ValueError("Escolha uma opção de voz válida.")
    text = norm(sound)
    if re.search(r"\b(silencio|mudo|sem (?:som|voz(?:es)?|fala[s]?|locucao|dialogos?|narracao|audio)|(?:so|apenas) (?:trilha|musica|efeitos))\b", text):
        return "sem_fala"
    if re.search(r"\b(?:manter|preservar|conservar) (?:a |o |as |os )?(?:voz|audio|gravacao|fala)", text):
        return "original"
    if choice != "avaliar":
        return choice
    if re.search(r"\b(dialogos?|vozes|falas?|criancas?|conversa|dublagem)\b", text):
        return "dialogo"
    if re.search(r"\b(narrador[ae]?|narracao|locucao|voz)\b", text):
        return "narracao"
    return "avaliar"


def plan(data):
    """Gera uma proposta, sem atribuir agentes reais nem enviar pedidos."""
    if not isinstance(data, dict):
        raise ValueError("A ficha deve ser um objeto JSON")
    route = data.get("rota") or ""
    if route and route not in PROFILES:
        raise ValueError("Rota desconhecida. Escolha uma das rotas documentadas ou deixe em branco.")
    values, pending = {}, []
    for k, (question, _) in QUESTIONS.items():
        value = data.get(k, "")
        if not isinstance(value, str):
            raise ValueError(f"Preencha {k} com texto")
        values[k] = value.strip()
        if not values[k]:
            pending.append(question)
    choice = norm(values["estilo"])
    found = next((e for e in catalog() if choice in [norm(e["id"]), norm(e["nome"])]), None)
    roles = ["direcao", "recursos", *PROFILES.get(route, [])]
    focus = data.get("aproveitar", "")
    if not isinstance(focus, str):
        raise ValueError("Descreva em texto o que aproveitar da referência")
    focus = focus.strip()
    if focus and "pesquisa" not in roles:
        roles.insert(2, "pesquisa")
    mode = speech(data, values["som"])
    spoken = mode in ("dialogo", "narracao")
    if route and route != "planejamento" and (data.get("trabalho_sonoro") is True or spoken) and "som" not in roles:
        roles.insert(roles.index("montagem"), "som")
    if route:
        roles.append("qualidade")
    result = ["# Briefing de vídeo", "", "## Próxima conversa", ""]
    result += (["- " + q for q in pending[:3]] if pending else
               ["Confira se as decisões registradas atendem ao escopo e trate as dependências reais."])
    result += ["", "Perguntas restantes conforme a necessidade da entrega · " + str(max(0, len(pending)-3)),
               "", "## Decisões", ""]
    for k, value in values.items():
        result += ["### " + QUESTIONS[k][0], "", value or "Em aberto", ""]
    if focus:
        result += ["## Adaptação por referência", "", focus, ""]
        if not values["referencias"]:
            result.append("Falta a fonte. Peça o arquivo, link ou trecho antes de atribuir escolhas ao vídeo.")
        result += ["Consulte references/referencia.md. Preencha somente com evidências disponíveis.", "",
                   "| Fonte e tempo | Observação | Hipótese | Nova ação | Teste e tempo na prova |",
                   "| --- | --- | --- | --- | --- |", "| | | | | |", ""]
    result += ["## Direção de arte", ""]
    if found:
        result += [found["nome"], "", found["aparencia"], "", found["movimento"], "", "Teste — "+found["prova"]]
    elif choice:
        result.append("Pesquisar a linguagem descrita. Se a escolha foi delegada, propor opções e registrar a decisão.")
    else:
        result.append("Identificar referências e intenção antes de definir a aparência.")
    if spoken:
        title = "Diálogo" if mode == "dialogo" else "Narração"
        result += ["", "## Elenco por idade", "",
                   f"{title} · Recomende no roteiro uma voz por papel com idioma, idade em cena, intenção e frase de teste.",
                   "Priorize o elenco aprovado. Para um papel novo, proponha uma voz por descrição e explique a escolha.",
                   "Consulte references/vozes.md. O plano não gera áudio."]
    elif mode == "original":
        result += ["", "Mantenha a gravação original e marque os tempos sem sintetizar outra voz."]
    elif mode == "sem_fala":
        result += ["", "Respeite a ausência de fala. Planeje a duração pela ação e pelo som autorizado."]
    elif "roteiro" in roles:
        result += ["", "Avalie no roteiro se a cena ganha clareza com fala ou só com ação. Justifique a escolha."]
    if ("roteiro" in roles or "som" in roles) and not re.search(
        r"\b(silencio|mudo|sem (som|audio|efeitos)|apenas (voz|dialogo)|so voz)\b", norm(values["som"])
    ) and mode != "original":
        result += ["", "## Efeitos de cena", "",
                   "Marque a ação, o instante, o material e a distância. Preserve o espaço da fala.",
                   "Use references/sonoplastia.md para comparar a cena com e sem efeitos."]
    result += ["", "## Equipe sugerida", "", " → ".join("dot_"+r for r in roles), "",
               "Confirme os recursos disponíveis e adapte os papéis antes de delegar. "
               "A ficha não aciona ferramentas, pagamentos ou publicação.", ""]
    return "\n".join(result)


def panel():
    page = (ROOT / "assets/painel.in").read_text("utf8")
    page = page.replace("__MINIATURAS__", (ROOT / "assets/miniaturas.js").read_text("utf8"))
    return page.replace("__PERGUNTAS__", json.dumps(QUESTIONS, ensure_ascii=False)).replace(
        "__CATALOGO__", json.dumps(catalog(), ensure_ascii=False)).replace(
        "__ROTAS__", json.dumps(PROFILES, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--painel", action="store_true", help="Gerar página HTML offline")
    group.add_argument("--ficha", type=Path, help="Ler as respostas do solicitante em JSON")
    group.add_argument("--buscar", help="Procurar estilo por termo ou família")
    p.add_argument("--saida", type=Path)
    a = p.parse_args()
    if a.painel:
        text = panel()
    elif a.ficha:
        text = plan(json.loads(a.ficha.read_text("utf-8-sig")))
    else:
        text = "\n".join(r["nome"]+" · "+r["quando"] for r in catalog()
                         if norm(a.buscar) in norm(" ".join(r.values()))) or "Pesquise uma referência nova."
    if a.saida:
        with a.saida.open("x", encoding="utf8") as f:
            f.write(text)
        print(a.saida)
    else:
        print(text)


if __name__ == "__main__":
    main()
