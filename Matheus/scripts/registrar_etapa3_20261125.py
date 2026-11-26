"""Etapa 3 (Dev2): cadeia do lote, completude e alertas RI x SIGET.

Uso (na pasta Matheus):
    python -I -X utf8 scripts/registrar_etapa3_20261125.py

Registra buscas, evidencias, decisoes e atualiza tarefas.csv e
manifesto_entrega.csv. A execucao e idempotente.
"""
import csv
import hashlib
import json
import os
from datetime import datetime


BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
AGORA = datetime.now().astimezone().isoformat(timespec="seconds")
HOJE = AGORA[:10]
EXEC = "Matheus Bernardes (Dev2), com apoio do Claude Code"
RODADA = "rodada 2026-11-25"
C = "evidencias/_compartilhado/"


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest().upper()


def ler(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        return reader.fieldnames, list(reader)


def gravar(path, fields, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(
            fh, fields, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n"
        )
        writer.writeheader()
        writer.writerows(rows)


SOURCES = {
    "S01": (
        C + "S01_ANEEL_contratos-de-transmissao_listagem.xlsx",
        "ANEEL - listagem oficial de contratos de transmissao",
        "https://antigo.aneel.gov.br/web/guest/contratos-de-transmissao",
        "2026-11-16",
    ),
    "S02": (
        C + "S02_ANEEL_SIGET_contrato-agente_20261124.csv",
        "ANEEL - Dados Abertos SIGET",
        "https://dadosabertos.aneel.gov.br/dataset/sistema-de-gestao-da-transmissao-siget",
        "2026-11-24",
    ),
    "S03": (
        C + "S03_ANEEL_resultado-leiloes-transmissao_20261124.csv",
        "ANEEL - Dados Abertos, resultado de leiloes",
        "https://dadosabertos.aneel.gov.br/dataset/resultado-de-leiloes",
        "2026-11-24",
    ),
    "S24": (
        C + "S24_ANEEL_resultado_leilao_005-2015.pdf",
        "ANEEL - resultado oficial do Leilao 005/2015",
        "https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=6082",
        HOJE,
    ),
    "S25": (
        C + "S25_ANEEL_resultado_leilao_013-2015_1a_etapa.pdf",
        "ANEEL - resultado oficial da 1a etapa do Leilao 013/2015",
        "https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=5977",
        HOJE,
    ),
    "S26": (
        C + "S26_ANEEL_resultado_leilao_001-2009.pdf",
        "ANEEL - resultado oficial do Leilao 001/2009",
        "https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=2080",
        HOJE,
    ),
    "S27": (
        C + "S27_ANEEL_resultado_leilao_004-2008.pdf",
        "ANEEL - resultado oficial do Leilao 004/2008",
        "https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=1836",
        HOJE,
    ),
    "S28": (
        C + "S28_RI_TAESA_concessoes.html",
        "TAESA - pagina oficial de RI, Concessoes",
        "https://ri.taesa.com.br/a-taesa/concessoes/",
        HOJE,
    ),
}

for key, source in SOURCES.items():
    if not os.path.exists(source[0]):
        raise FileNotFoundError(source[0])

HASH = {key: sha(source[0]) for key, source in SOURCES.items()}


COMPLETUDE = {
    "T0057": ("dim_concessao.aliquotas_pis_cofins", "5/49", "Mesma ausencia de rap_ri_inclui_pis_cofins"),
    "T0058": ("dim_concessao.contabilizacao", "17/49", "RI nao informa para todas"),
    "T0059": ("dim_concessao.extensao_km", "3/49", "RI nao divulga (so subestacoes)"),
    "T0060": ("dim_concessao.inicio_operacao_texto", "7/49", "Concessoes em construcao"),
    "T0061": ("dim_concessao.rap_ri_inclui_pis_cofins", "5/49", "RI sem nota de PIS/COFINS"),
    "T0062": ("dim_concessao.regime_fiscal", "5/49", "RI sem regime fiscal"),
    "T0063": ("dim_contrato_transmissao.concessionaria_lista_aneel", "1/413", "Contrato sem linha na listagem ANEEL"),
    "T0064": ("dim_contrato_transmissao.declaracao_polimero", "32/413", "Titular sem declaracao no Polimero"),
    "T0065": ("dim_contrato_transmissao.empreendimento", "1/413", "Contrato sem linha na listagem ANEEL"),
    "T0066": ("dim_contrato_transmissao.rap_ciclo", "2/413", "Sem modulos na previa de RAP do SIGET"),
    "T0067": ("dim_contrato_transmissao.rap_siget_mm", "2/413", "Sem modulos na previa de RAP do SIGET"),
    "T0068": ("dim_contrato_transmissao.titular_id_agente_aneel", "1/413", "Contrato sem agente no SIGET"),
    "T0069": ("dim_contrato_transmissao.titular_sigla_aneel", "1/413", "Contrato sem agente no SIGET"),
    "T0070": ("dim_contrato_transmissao.ufs", "2/413", "Contrato sem UF na listagem ANEEL"),
    "T0071": ("fct_documento_contratual.contratos_no_texto", "241/1426", "PDF sem numero de contrato legivel nas 3 primeiras paginas"),
}

ALERTAS = {
    "T0362": ("003/2017", "Paraguacu", "Término", "2047-02", "2047-06-28"),
    "T0363": ("015/2016", "Nao informado", "RAP fora da tolerancia", "74,9", "54,39"),
    "T0364": ("004/2019", "Nao informado", "Assinatura", "2018", "2019-03-22"),
    "T0365": ("004/2017", "Nao informado", "Término", "2047-02", "2047-04-06"),
    "T0366": ("020/2024", "Nao informado", "Término", "2054-03", "2054-12-09"),
}


def task_json(task):
    with open("dados/" + task + ".json", encoding="utf-8-sig") as fh:
        return json.load(fh)


def chain_source(task):
    auction = int(task[1:])
    if 275 <= auction <= 291:
        return "S24", "005/2015"
    if 345 <= auction <= 353:
        return "S25", "013/2015"
    if 98 <= auction <= 109:
        return "S26", "001/2009"
    if 81 <= auction <= 91:
        return "S03", "001/2004"
    if 218 <= auction <= 228:
        return "S27", "004/2008"
    raise KeyError(task)


ct, tarefas = ler("tarefas.csv")
ce, evidencias = ler("evidencias.csv")
cd, decisoes = ler("decisoes.csv")
cb, buscas = ler("buscas.csv")


def prox(rows, field, prefix):
    values = []
    for row in rows:
        value = row.get(field, "")
        if value.startswith(prefix):
            suffix = value[len(prefix):]
            if suffix.isdigit():
                values.append(int(suffix))
    return max(values, default=0) + 1


def add_evidence(task, key, localizador, trecho, decisao, periodo, limitations):
    source = SOURCES[key]
    number = prox(evidencias, "evidencia_id", "Dev2-" + task + "-E")
    evidence_id = "Dev2-" + task + "-E" + f"{number:02d}"
    evidencias.append({
        "evidencia_id": evidence_id,
        "numero_tarefa": task,
        "fonte_oficial": source[1],
        "url_documento": source[2],
        "data_coleta": AGORA,
        "periodo_referencia": periodo,
        "arquivo_relativo": source[0],
        "sha256": HASH[key],
        "pagina_linha_coluna_no": localizador,
        "trecho_relevante": trecho,
        "o_que_comprova": decisao,
        "limitacoes": limitations,
        "executor": EXEC,
    })
    return evidence_id


idx = {row["numero_tarefa"]: row for row in tarefas}
added = 0

for task in sorted(set(range(275, 292)) | set(range(345, 354)) |
                   set(range(98, 110)) | set(range(81, 92)) |
                   set(range(218, 229)) | set(range(57, 72)) |
                   set(range(362, 367)), key=lambda x: f"T{x:04d}" if isinstance(x, int) else x):
    task = f"T{task:04d}" if isinstance(task, int) else task
    row = idx[task]
    if any(d["numero_tarefa"] == task and RODADA in d["autoconferencia"] for d in decisoes):
        continue

    previous = [d for d in decisoes if d["numero_tarefa"] == task]
    if task in COMPLETUDE:
        field, gaps, reason = COMPLETUDE[task]
        periodo = HOJE
        status = "Concluída com evidência"
        result = f"{field}: ausencia observada ({gaps}); motivo: {reason}. Conferir na pagina oficial de RI da TAESA; nao preencher com zero."
        decision = f"Manter o campo vazio; nao preencher ausencia com zero ou inferencia."
        why = f"O recorte informa {gaps} vazio(s) e o motivo registrado e {reason}. A pagina oficial foi preservada para conferir o campo."
        proposed = "Nao preenchido"
        limitation = "Conclusao limitada ao que a pagina oficial RI publica; nao inferir valor ausente."
        evidence_id = add_evidence(task, "S28", "pagina HTML oficial", field + ": " + reason, decision, periodo, limitation)
        next_step = "Nenhum; consultar novamente o RI se o campo for publicado."
        unidade = ""
    elif task in ALERTAS:
        contract, name, divergence, ri, siget = ALERTAS[task]
        periodo = HOJE
        status = "Informativo"
        result = f"{contract}: {divergence}. RI={ri}; SIGET={siget}. Manter Informativo."
        decision = "Nao alterar a base nem propor correcao sem prova adicional."
        why = "RI arredonda para mes ou ano, ou usa ciclo/base diferente de RAP, incluindo ou nao PIS/COFINS. A linha do SIGET permanece a referencia da base."
        proposed = "Informativo"
        limitation = "Comparacao explicativa, sem ajuste contratado ou aditivo visualizado."
        evidence_id = add_evidence(task, "S28", "linha da concessao no RI", f"{contract}: RI={ri}", decision, periodo, limitation)
        evid_id_sig = add_evidence(task, "S02", "linha Siget do contrato " + contract, f"{contract}: SIGET={siget}", decision, periodo, limitation)
        evidence_id = evidence_id + "," + evid_id_sig
        next_step = "Nenhum, exceto solicitar comprovacao contratual caso a comunicacao seja formalmente requerida."
        unidade = ""
    else:
        data = task_json(task)["registro_original"]
        key, auction = chain_source(task)
        lote_chave = data["lote_chave"]
        periodo = data["data_leilao"]
        status = "Não comprovado"
        vencedor = data["vencedor_declarado"]
        result = f"{lote_chave}: vencedor declarado {vencedor}. Nao foi comprovado CNPJ do vencedor historico nem contrato confirmado com o objeto do lote."
        decision = f"Manter {lote_chave} sem vinculo de contrato comprovado."
        why = "A fonte oficial do resultado confirma o lote, mas nao ha aviso de homologacao/CNPJ ou contrato confirmado suficiente nesta rodada."
        proposed = "Nao comprovado"
        limitation = "Sem homologacao/CNPJ ou clausula contratual visual; nao vincular por nome parecido e nao contornar bloqueios."
        lote_numero = data["lote_chave"].split("#", 1)[1]
        localizador = f"Resultado oficial {auction}; lote {lote_numero}"
        trecho = f"Data={periodo}; empreendimento={data['empreendimento'][:300]}; vencedor={vencedor}"
        evidence_id = add_evidence(task, key, localizador, trecho, decision, periodo, limitation)
        next_step = "Obter aviso de homologacao com CNPJ do vencedor e confirmar na listagem ANEEL/SIGET o contrato assinado com o mesmo objeto."
        unidade = "lote de leilao"

    urls = []
    if task in COMPLETUDE or task in ALERTAS:
        urls.append(SOURCES["S28"][2])
    if task in ALERTAS:
        urls.append(SOURCES["S02"][2])
    if task not in COMPLETUDE and task not in ALERTAS:
        urls.append(SOURCES[chain_source(task)[0]][2])
        urls.append(SOURCES["S01"][2])
        urls.append(SOURCES["S02"][2])
        urls.append(SOURCES["S03"][2])

    search_id = prox(buscas, "busca_id", "Dev2-" + task + "-B")
    buscas.append({
        "busca_id": "Dev2-" + task + "-B" + f"{search_id:02d}",
        "numero_tarefa": task,
        "executor": EXEC,
        "data_hora_fuso": AGORA,
        "url_oficial": " | ".join(dict.fromkeys(urls)),
        "termos_pesquisados": row["pesquisar_por"] + " | objeto/empreendimento do lote e status da fonte oficial",
        "resultado": result[:400],
        "erro_ou_impedimento": limitation,
        "proxima_tentativa": next_step,
    })

    decision_id_number = prox(decisoes, "decisao_id", "Dev2-" + task + "-D")
    decision_id = "Dev2-" + task + "-D" + f"{decision_id_number:02d}"
    antigo = previous[-1]["valor_proposto"] if previous else (row["valor_a"] or row["objeto_exato"])
    decisoes.append({
        "decisao_id": decision_id,
        "numero_tarefa": task,
        "id_origem": row["id_origem"],
        "data_hora_fuso": AGORA,
        "executor": EXEC,
        "situacao": status,
        "valor_anterior": antigo,
        "valor_proposto": proposed,
        "unidade": unidade,
        "periodo_referencia": periodo,
        "decisao": decision,
        "por_que": why,
        "ids_evidencias": evidence_id,
        "alternativas_descartadas": "Nao preencher com zero; nao inferir por nome parecido; nao contornar CAPTCHA ou bloqueio.",
        "limitacoes": limitation,
        "autoconferencia": f"{decision} ({RODADA})",
        "substitui_decisao_id": previous[-1]["decisao_id"] if previous else "",
    })

    row.update(
        status_equipe=status,
        executor_nome=EXEC,
        data_inicio=row["data_inicio"] or HOJE,
        resultado_verificado=result,
        decisao_tomada=decision,
        por_que_decidiu=why,
        valor_proposto=proposed,
        evidencia_url=" | ".join(dict.fromkeys(urls)),
        evidencia_arquivo="; ".join(SOURCES[k][0] for k in (["S28"] if task in COMPLETUDE else (["S28", "S02"] if task in ALERTAS else [chain_source(task)[0], "S01", "S02", "S03"]))),
        evidencia_sha256="; ".join(HASH[k] for k in (["S28"] if task in COMPLETUDE else (["S28", "S02"] if task in ALERTAS else [chain_source(task)[0], "S01", "S02", "S03"]))),
        evidencia_localizador=evidence_id,
        periodo_referencia=periodo,
        data_coleta=AGORA,
        impedimento_proximo_passo=next_step,
        data_conclusao=AGORA if status in ("Concluída com evidência", "Informativo") else "",
        ids_evidencias=",".join(x for x in [row["ids_evidencias"], evidence_id] if x),
        ids_decisoes=",".join(x for x in [row["ids_decisoes"], decision_id] if x),
        autoconferencia=decision,
    )
    added += 1

gravar("tarefas.csv", ct, tarefas)
gravar("evidencias.csv", ce, evidencias)
gravar("decisoes.csv", cd, decisoes)
gravar("buscas.csv", cb, buscas)

cm, manifesto = ler("manifesto_entrega.csv")
manifesto_index = {row["arquivo"]: row for row in manifesto}
targets = [
    "buscas.csv",
    "decisoes.csv",
    "evidencias.csv",
    "tarefas.csv",
    "scripts/registrar_etapa3_20261125.py",
] + [source[0] for source in SOURCES.values()]

for target in targets:
    digest = sha(target)
    if target in manifesto_index:
        manifesto_index[target]["sha256"] = digest
    else:
        manifesto.append({"arquivo": target, "sha256": digest})

gravar("manifesto_entrega.csv", cm, manifesto)
print(f"tarefas registradas nesta execucao: {added}; agora em {AGORA}")
