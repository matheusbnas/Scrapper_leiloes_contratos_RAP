"""Gera o rascunho e a lista de revisão do lote 2 (CNPJs de T0658-T0677) a partir de polimero_extrato_ultimo_periodo.csv.
Só leitura do extrato (derivado do parquet oficial, SHA256 a9eb9431…108a24). NÃO decide grupo/controle: gera PROPOSTA e FLAGS para revisão humana.
Saídas: rascunho_lote2_T0658-T0677.md e revisao_lote2.csv (UTF-8 BOM, ';', aspas, CRLF)."""
import csv, collections


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter=';'))


fila = rd('fila_por_cnpj.csv')
res = {r['titular_cnpj']: r for r in rd('polimero_resumo_por_cnpj.csv')}
ext = collections.defaultdict(list)
for r in rd('polimero_extrato_ultimo_periodo.csv'):
    ext[r['titular_cnpj']].append(r)
alvo = [f for f in fila if any('T0658' <= t <= 'T0677' for t in f['tarefas_D'].split())]
alvo.sort(key=lambda f: f['tarefas_D'].split()[0])
assert len(alvo) == 20, len(alvo)


def fmt(x):
    try:
        return float(x)
    except ValueError:
        return None


def arvore(rows):
    """Cada linha de nível L liga-se à linha anterior de nível L-1 (ordem do arquivo)."""
    raiz = None
    ult = {}
    for r in rows:
        n = {'r': r, 'filhos': [], 'nivel': int(r['NumNivelCadeiaSocietaria'])}
        if n['nivel'] == 0:
            raiz = n
        elif (n['nivel'] - 1) in ult:
            ult[n['nivel'] - 1]['filhos'].append(n)
        ult[n['nivel']] = n
    return raiz


def pct(n):
    return fmt(n['r']['PctParticipacaoNivelAcima'])


def nome(n):
    s = n['r']['socio']
    return f"{n['r']['NomRazaoSocialSocio']} ({'sem CNPJ no dado' if s == 'nan' else s})"


def lin(n):
    r = n['r']
    tipo = r['DscTipoCadeiaSocietaria']
    tag = 'raiz' if n['nivel'] == 0 else ('CONTROLADOR' if tipo == 'Controlador' else 'não controlador')
    return f"{tag} {r['PctParticipacaoNivelAcima']}% · {nome(n)} [{r['IdcPerfilSocietario']}]"


def imprime(n, nivel, out):
    out.append('    ' * nivel + '- ' + lin(n))
    for f in n['filhos']:
        imprime(f, nivel + 1, out)


def sobe(n, escolhe):
    caminho = [n]
    while n['filhos']:
        c, motivo = escolhe(n)
        if c is None:
            return caminho, motivo
        n = c
        caminho.append(n)
    return caminho, 'cadeia termina (sem sócios acima)'


def por_maioria(n):
    mj = [f for f in n['filhos'] if (pct(f) or 0) > 50]
    if len(mj) == 1:
        return mj[0], ''
    return None, ('sem sócio com >50% no nível acima' if not mj else 'mais de um sócio com >50%')


def por_rotulo(n):
    c = [f for f in n['filhos'] if f['r']['DscTipoCadeiaSocietaria'] == 'Controlador']
    if len(c) == 1:
        return c[0], ''
    return None, ('nenhum sócio rotulado Controlador' if not c else f'{len(c)} sócios rotulados Controlador')


def todos_nos(n, acc=None):
    acc = [] if acc is None else acc
    acc.append(n)
    for f in n['filhos']:
        todos_nos(f, acc)
    return acc


md = ['# Rascunho do lote 2 (T0658–T0677) — PROPOSTA, sem decisão registrada', '',
      'Gerado por `scripts/gera_lote2.py` a partir de `polimero_extrato_ultimo_periodo.csv` (derivado do parquet oficial do Polímero, '
      'SHA256 `a9eb9431…108a24`; link, arquivo e localizador por tarefa em `evidencias.csv`). A árvore liga cada linha ao pai imediato. '
      'Tipo = rótulo da ANEEL; % = participação sobre o nível acima (não multiplicado). **Quem decide grupo, papel e controle final é a '
      'Cláudia; as FLAGS indicam o que precisa de revisão.**', '']
linhas = []
for f in alvo:
    c = f['titular_cnpj']
    r = res[c]
    ts = ' '.join(sorted(set(f['tarefas_A'].split() + f['tarefas_C'].split() + f['tarefas_D'].split())))
    flags = []
    raiz = None
    texto_arvore = []
    if r['no_polimero'] != 'SIM':
        flags.append('AUSENTE no Polímero')
    else:
        blocos = []
        for x in ext[c]:
            if x['NumNivelCadeiaSocietaria'] == '0':
                blocos.append([])
            blocos[-1].append(x)
        sig = [tuple((x['NumNivelCadeiaSocietaria'], x['socio'], x['PctParticipacaoNivelAcima'], x['DscTipoCadeiaSocietaria'])
                     for x in b) for b in blocos]
        iguais = len(set(sig)) == 1
        if len(blocos) > 1:
            flags.append(f'{len(blocos)} blocos no último período (' + ('idênticos/duplicados' if iguais else 'DIFERENTES: decidir qual vale') + ')')
        if r['ultimo_periodo'] != '2026T3':
            flags.append(f"declaração antiga (último período {r['ultimo_periodo']})")
        for k, b in enumerate(blocos):
            arv = arvore(b)
            if k == 0:
                raiz = arv
            if k == 0 or not iguais:
                if len(blocos) > 1 and not iguais:
                    texto_arvore.append(f'**Bloco {k + 1}**')
                imprime(arv, 0, texto_arvore)
        todos = todos_nos(raiz)
        nomes = collections.defaultdict(set)
        for n in todos:
            nomes[n['r']['socio']].add(n['r']['NomRazaoSocialSocio'])
        div = [f"{k}: {' / '.join(sorted(v))}" for k, v in nomes.items() if len(v) > 1 and k not in ('nan', '') and not k.startswith('*')]
        if div:
            flags.append('mesmo CNPJ com nomes diferentes: ' + '; '.join(div))
        if any(n['r']['socio'] == raiz['r']['socio'] for n in todos if n['nivel'] > 0):
            flags.append('o CNPJ do próprio titular reaparece na cadeia')
        for n in todos:
            rep = [x for x in n['filhos'] if x['r']['socio'] == n['r']['socio'] and x['r']['socio'] not in ('nan', '')]
            if rep:
                flags.append(f'cadeia circular/duplicada: {nome(rep[0])} repetido em níveis seguidos')
                break
        for n in todos[1:]:
            p = pct(n)
            if n['r']['DscTipoCadeiaSocietaria'] == 'Controlador' and p is not None and p <= 50:
                flags.append(f'rótulo Controlador com {p}%: {nome(n)}')
                break
        for n in todos[1:]:
            p = pct(n)
            if n['r']['DscTipoCadeiaSocietaria'] != 'Controlador' and p is not None and p > 50:
                flags.append(f'rótulo não controlador com {p}% (>50%): {nome(n)}')
                break
        for n in todos:
            if sum(1 for x in n['filhos'] if abs((pct(x) or 0) - 50) < 0.5) >= 2:
                flags.append(f'possível controle 50/50 sob {nome(n)}')
                break
        if any(n['r']['socio'] in ('nan', '') for n in todos[1:]):
            flags.append('sócio(s) sem CNPJ no dado (pulverizados ou estrangeiros)')
        if any(n['r']['IdcPerfilSocietario'] == 'PF' for n in todos):
            flags.append('inclui pessoas físicas (CPF mascarado)')
        if len(todos) > 30:
            flags.append(f'cadeia longa ({len(todos)} nós)')
        cm, mm = sobe(raiz, por_maioria)
        cr, mr = sobe(raiz, por_rotulo)
        topo_m = f"{nome(cm[-1])} (nível {cm[-1]['nivel']}); parou: {mm}"
        topo_r = f"{nome(cr[-1])} (nível {cr[-1]['nivel']}); parou: {mr}"
        direto = ' | '.join(f"{nome(x)} {x['r']['PctParticipacaoNivelAcima']}% [{x['r']['DscTipoCadeiaSocietaria']}]"
                            for x in raiz['filhos']) or '(sem sócios no nível 1)'
        if cm[-1] is not cr[-1]:
            flags.append('topo por maioria ≠ topo por rótulo ANEEL')
    if raiz is None:
        topo_m = topo_r = direto = ''
    md += [f"## {f['titular_nome']} — {c} (tarefas {ts})", '',
           '- **Flags:** ' + ('; '.join(flags) if flags else 'nenhuma automática')]
    if raiz is not None:
        md += [f'- **Controlador direto (nível 1):** {direto}', f'- **Topo por maioria (>50% a cada nível):** {topo_m}',
               f'- **Topo por rótulo ANEEL:** {topo_r}', '']
        md += texto_arvore
    md += ['']
    linhas.append([c, f['titular_nome'], ts, r['no_polimero'], r['ultimo_periodo'], r['blocos_no_ultimo'], direto, topo_m, topo_r,
                   ' || '.join(flags), 'Decidir grupo, papel e controlador final (ou Não comprovado) e preencher a autoconferência.'])
open('rascunho_lote2_T0658-T0677.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')
with open('revisao_lote2.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo, delimiter=';', quoting=csv.QUOTE_ALL, lineterminator='\r\n')
    w.writerow(['titular_cnpj', 'titular_nome', 'tarefas', 'no_polimero', 'ultimo_periodo', 'blocos_no_ultimo', 'controlador_direto_nivel1',
                'topo_por_maioria', 'topo_por_rotulo_aneel', 'flags_para_revisao', 'acao_humana'])
    w.writerows(linhas)
print(len(linhas), 'cnpjs;', sum(1 for l in linhas if l[9]), 'com flags')
