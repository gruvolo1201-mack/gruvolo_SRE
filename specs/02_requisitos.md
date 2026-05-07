# Documentação de Requisitos - Projeto Olist

Este documento segue o padrão da Aula 03 (EARS, Gherkin, MoSCoW, ISO 25010 e Utility Tree).

## 1. Requisitos Funcionais (RF)

### RF-01: Ingestão Diária de Pedidos
- **Descrição (EARS):** Quando o agendador (EventBridge) disparar, o sistema deve ingerir o arquivo CSV diário do Olist localizado no S3 Raw.
- **Atores:** Agendador, Script de ETL.
- **Pré-condição:** Arquivo CSV disponível no bucket S3.
- **Pós-condição:** Dados brutos carregados na tabela de staging do Postgres.
- **Critério de Aceitação (Gherkin):**
  ```gherkin
  Given que o EventBridge disparou o gatilho de execução
  When o script de ETL localiza o arquivo do dia no S3
  Then o sistema deve processar todas as linhas do arquivo e inserir no Postgres
  ```
- **Prioridade MoSCoW:** Must
- **Origem:** Stakeholder (Time de Dados)
- **Vinculado a:** EC2 ETL, S3 Bucket

### RF-02: Garantia de Idempotência
- **Descrição (EARS):** Onde houver re-execução do pipeline para o mesmo arquivo, o sistema deve garantir a idempotência sem duplicar linhas no banco analítico.
- **Atores:** Script de ETL.
- **Pós-condição:** Registros atualizados ou ignorados (UPSERT) sem duplicidade.
- **Critério de Aceitação (Gherkin):**
  ```gherkin
  Given que o arquivo 'pedidos_v1.csv' já foi processado
  When o pipeline processa o mesmo arquivo novamente
  Then o número total de registros no banco não deve aumentar
  ```
- **Prioridade MoSCoW:** Must
- **Origem:** Canvas de Modelagem (Riscos Sistêmicos)
- **Vinculado a:** Lógica SQL (ON CONFLICT)

### RF-03: Tratamento de Falhas (Fluxo Indesejado)
- **Descrição (EARS):** Se ocorrer uma falha de conexão com o banco de dados, o sistema deve capturar o erro e enviar uma notificação para o CloudWatch Logs.
- **Atores:** Script de ETL, CloudWatch.
- **Pós-condição:** Log de erro registrado para auditoria.
- **Critério de Aceitação (Gherkin):**
  ```gherkin
  Given que o banco Postgres está fora do ar
  When o ETL tenta abrir uma conexão
  Then o sistema deve registrar o erro detalhado nos logs do CloudWatch
  ```
- **Prioridade MoSCoW:** Must
- **Origem:** SRE (Observabilidade Ativa)
- **Vinculado a:** CloudWatch Alarms

---

## 2. Requisitos Não Funcionais (RNF)

Os RNFs seguem a estrutura de métrica mensurável (Valor, Unidade, Janela e Fonte).

### Tabela de Atributos de Qualidade (ISO 25010)

| Atributo | SLI (O que medir) | SLO (Meta Mensurável) | Fonte de Medição |
| :--- | :--- | :--- | :--- |
| **Performance** | Tempo de carga | p95 < 15 minutos para 100k linhas | CloudWatch Logs |
| **Reliability** | Disponibilidade | 99.5% de execuções com sucesso/mês | CloudWatch Metrics |
| **Reliability** | Frescor (Freshness) | Dados D-1 disponíveis até 08:00 AM | Dashboard Grafana |
| **Security** | Proteção de Dados | 0 chaves de acesso expostas no código | AWS SSM Audit |

### Utility Tree (Priorização de RNF)

| Atributo | Cenário Concreto | (Impacto Negócio, Dificuldade Técnica) |
| :--- | :--- | :--- |
| **Reliability** | Falha parcial no arquivo; pipeline isola erro e segue sem parar. | (Alto, Alto) |
| **Integrity** | Reprocessamento total de um mês sem gerar um centavo de duplicidade. | (Alto, Médio) |
| **Cost** | Infraestrutura rodando dentro do orçamento do Learner Lab. | (Médio, Baixo) |

---

## 3. Matriz de Rastreabilidade (RTM)

| Req | Tipo | Componente | Caso de Teste | Status |
| :--- | :--- | :--- | :--- | :--- |
| RF-01 | Funcional | EC2 · Python · S3 | TC-LOAD-01 | Planejado |
| RF-02 | Funcional | Postgres (UPSERT) | TC-IDEMPOTENCY | Planejado |
| RNF-01 | Não-Func. | EC2 Sizing | TC-PERF-01 | Planejado |
