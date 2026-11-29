# Dev2 — Leilões, contratos, RAP e documentos

366 registros: 361 investigações e 5 informativos.

# Manual de execução independente

## O que você precisa

Computador com navegador, Excel ou LibreOffice, acesso à internet e este pacote descompactado. Não precisa de PostgreSQL, DuckDB, Python, painel local ou acesso à máquina de outro integrante. Trabalhe somente no pacote recebido. Não espere entrega nem revisão de outro dev.

## Comece aqui

1. Abra `tarefas.csv` pelo Excel: Dados → De Texto/CSV → UTF-8 → delimitador ponto e vírgula. Importe identificadores/valores originais como texto para preservar CNPJs, zeros e códigos de contratos.
2. Filtre `prioridade`, depois `tipo_trabalho`. Alertas informativos não precisam ser corrigidos.
3. Escolha uma tarefa e abra o arquivo `dados/Txxxx.html` indicado. Ele mostra o objeto, os valores e os registros pertinentes, sem precisar consultar banco. O JSON do mesmo nome guarda os dados completos.
4. Leia `o_que_verificar`, `por_que_verificar` e os passos numerados. Use os links oficiais e a expressão de busca daquela tarefa. O recorte é ponto de partida, não substitui a fonte oficial.

## Fluxo de cada tarefa

ESCOLHER TAREFA → LER RECORTE → BUSCAR FONTE OFICIAL → CONFERIR CHAVE, PERÍODO E UNIDADE

- Se houver evidência suficiente: salvar documento → registrar evidência → explicar conclusão → conferir sua própria conclusão → registrar decisão → preparar entrega.
- Se houver ambiguidade ou falta de documento: registrar buscas e bloqueios → marcar “Não comprovado” → indicar próximo documento necessário → preparar entrega. Não esperar outro dev e não inventar dado.
- Se for alerta CVM × Polímero: manter Polímero como base e registrar “Informativo”; FRE não autoriza atribuir grupo. Informação diferente não prova erro quando períodos divergem.

## Como buscar e conferir

Abra primeiro o link específico da ficha; se indisponível, entre pelo portal oficial do domínio listado em `fontes_oficiais.csv` e pesquise pelos identificadores da tarefa. Buscadores externos podem ajudar a localizar, mas a evidência final deve apontar ao documento oficial. Não resolver CAPTCHA automaticamente nem contornar bloqueio. Registre URL tentada, data e mensagem de erro em `buscas.csv`.

Sempre confira identidade exata, data de referência, unidade e natureza do valor. Não vincule por nome parecido. Não trate cálculo como fonte independente. Guarde a página/linha/coluna ou nó JSON exato. Se o documento for digitalização, confira a imagem; resultado de OCR isolado não confirma identidade.

## Como registrar sem perder rastreabilidade

- `tarefas.csv`: uma linha por tarefa, status e conclusão resumida. Não alterar ID nem dados iniciais.
- `buscas.csv`: uma linha por tentativa, inclusive sem resultado.
- `evidencias.csv`: uma linha por arquivo/documento/trecho usado, com tarefa, URL, data, arquivo local, SHA256, página/linha e período. Nomeie arquivos `evidencias/Txxxx/E001_nome.pdf` e não sobrescreva originais.
- `decisoes.csv`: uma linha por decisão, com ID próprio (por exemplo `Dev1-T0001-D01`), valor anterior/proposto, fundamento, alternativas descartadas e IDs das evidências. Correção posterior gera nova linha com `substitui_decisao_id`; não apagar a anterior.
- Para SHA256 no Windows, abrir PowerShell na pasta do pacote e executar `Get-FileHash -Algorithm SHA256 -LiteralPath '.\evidencias\Txxxx\E001_nome.pdf'`. Copiar somente o hash para o registro. Arquivo não disponível: registrar a limitação, não inventar hash.
- Preencher nome real do executor e datas ISO (`AAAA-MM-DD` ou com hora/fuso). Uma conclusão deve informar **o que mudou, com base em quê e por quê**.

## Quando a tarefa pode ser entregue

Estados: A iniciar, Em pesquisa, Concluída com evidência, Não comprovado, Informativo. “Concluída com evidência” significa pesquisa finalizada, não alteração aplicada na base.

Antes de concluir, verificar: objeto correto; fonte oficial salva; período/unidade; localizador; fundamento; IDs das evidências; limites da conclusão. Sem prova suficiente, entregar como Não comprovado com tentativas e próxima fonte necessária. Alertas podem continuar Informativo. Não preencher ausência com zero ou grupo presumido.

## Entrega e integração posterior

Enviar a pasta inteira compactada: CSVs preenchidos, arquivos em evidencias e dados de referência. Os pacotes são independentes; cada pessoa recebe tudo que precisa para investigar sua frente. Assuntos correlatos podem aparecer em tarefas distintas, mas ninguém precisa esperar o outro.

O coordenador validará as conclusões e fará a integração centralizada posteriormente. Nenhum integrante executa SQL, altera tabelas, chama funções do banco ou reprocessa pipeline. A revisão e a aplicação final não são requisitos para terminar a sua pesquisa.

Os arquivos são uma fotografia da distribuição anterior, não uma coleta atualizada dos portais. Links registrados podem mudar; sua verificação faz parte das tarefas. Não há credenciais neste pacote.
