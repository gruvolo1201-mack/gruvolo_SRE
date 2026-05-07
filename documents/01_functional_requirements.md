# 01. Requisitos Funcionais (RF)

Este documento detalha as funcionalidades do sistema de pipeline de dados Olist, seguindo a sintaxe EARS e critérios de aceitação Gherkin.

## 1. Tabela Resumo

| ID | Requisito Funcional | Ator | Prioridade |
| :--- | :--- | :--- | :--- |
| RF-01 | Ingestão de Pedidos via CSV | Time de Dados | Must |
| RF-02 | Garantia de Idempotência | Sistema | Must |
| RF-03 | Rastreabilidade de Origem (Auditoria) | Time de Dados / SRE | Should |
| RF-04 | Notificação de Falhas de Processamento | SRE / Operação | Must |
| RF-05 | Visualização de Dashboards Diários | Operação / Clientes Internos | Must |

---

## 2. Detalhamento dos Requisitos

### RF-01: Ingestão de Pedidos via CSV
**Descrição (EARS):** When a new batch of order CSV files is provided, the System shall load 100% of the valid records into the analytical Postgres database.
- **Ator:** Time de Dados.
- **Pré-condição:** Arquivos CSV disponíveis no diretório de entrada (ou S3 Bucket).
- **Pós-condição:** Dados persistidos na tabela de staging/produção do Postgres.

**Critérios de Aceitação (Gherkin):**
```gherkin
Feature: Ingestão de Pedidos
  Scenario: Carga bem-sucedida de arquivo válido
    Given que um arquivo "orders_batch_01.csv" com 10.000 linhas está disponível
    When o processo de ETL é executado
    Then o banco de dados Postgres deve conter as 10.000 novas linhas do arquivo
    And o status da carga deve ser registrado como "Success"
```

---

### RF-02: Garantia de Idempotência
**Descrição (EARS):** The System shall prevent the creation of duplicate records if the same CSV file or period is re-processed.
- **Ator:** Sistema.
- **Pré-condição:** Dados já existentes no banco de dados provenientes de uma carga anterior.
- **Pós-condição:** O estado do banco de dados permanece consistente sem duplicatas.

**Critérios de Aceitação (Gherkin):**
```gherkin
Feature: Idempotência
  Scenario: Reprocessamento de arquivo já carregado
    Given que o arquivo "orders_batch_01.csv" já foi processado anteriormente
    When o processo de ETL é executado novamente para o mesmo arquivo
    Then o número total de registros no Postgres não deve aumentar
    And nenhum erro de chave duplicada deve interromper o fluxo
```

---

### RF-03: Rastreabilidade de Origem (Auditoria)
**Descrição (EARS):** The System shall store metadata including filename and ingestion timestamp for every record loaded into the database.
- **Ator:** Time de Dados / SRE.
- **Pré-condição:** Execução de um fluxo de ingestão.
- **Pós-condição:** Cada linha no banco analítico possui um vínculo com seu arquivo de origem.

**Critérios de Aceitação (Gherkin):**
```gherkin
Feature: Auditabilidade
  Scenario: Consulta de origem de um dado
    Given um pedido com ID "12345" carregado no Postgres
    When um analista consulta os metadados do registro
    Then o sistema deve retornar o nome do arquivo CSV original e a data/hora da carga
```

---

### RF-04: Notificação de Falhas de Processamento
**Descrição (EARS):** If an error occurs during the ETL process (e.g., corrupted file or connection loss), the System shall notify the SRE team immediately.
- **Ator:** SRE / Operação.
- **Pré-condição:** Ocorrer uma falha crítica (ex: schema inválido).
- **Pós-condição:** Alerta enviado para o canal de monitoramento configurado.

**Critérios de Aceitação (Gherkin):**
```gherkin
Feature: Observabilidade Ativa
  Scenario: Falha por arquivo corrompido
    Given um arquivo CSV com cabeçalhos inválidos
    When o ETL tenta processar o arquivo
    Then o sistema deve interromper a carga
    And um alerta de "Critical Failure" deve ser gerado nos logs/notificações
```

---

### RF-05: Visualização de Dashboards Diários
**Descrição (EARS):** While the analytical database contains up-to-date data, the System shall display the marketplace metrics in Grafana dashboards.
- **Ator:** Operação / Clientes Internos.
- **Pré-condição:** Carga de dados D-1 concluída com sucesso.
- **Pós-condição:** Dashboard reflete os dados agregados do dia anterior.

**Critérios de Aceitação (Gherkin):**
```gherkin
Feature: Dashboard de Negócio
  Scenario: Atualização do dashboard matinal
    Given que é 08:00 AM
    And a carga dos pedidos do dia anterior foi finalizada
    When o gestor acessa o dashboard no Grafana
    Then os números totais de vendas devem estar atualizados com os dados de D-1
```

---

## 3. Riscos e Ambiguidades

### Riscos
1. **Estouro de Memória na EC2:** O processamento de ~100 mil linhas simultâneas em Python pode exceder os recursos da instância EC2 t2.micro do Learner Lab se não for feito via streaming/chunking.
2. **Indisponibilidade do RDS:** Quedas de conexão ou manutenção do Postgres podem causar falhas parciais na ingestão se não houver lógica de retry robusta.
3. **Inconsistência de Schema:** Mudanças inesperadas nas colunas dos arquivos CSV do marketplace podem quebrar o pipeline silenciosamente se a validação de schema não for rígida.

### Ambiguidades
1. **Canal de Notificação:** O requisito menciona "notificar imediatamente", mas não especifica o meio (SNS, E-mail, Slack ou apenas logs no CloudWatch).
2. **Definição de "Dados do Dia Anterior":** Não está claro se o corte de D-1 é baseado na data de criação do pedido ou na data de fechamento do arquivo CSV recebido.

---
**Restrições de Ambiente:** Este projeto opera sob o AWS Academy Learner Lab, sem acesso a AWS Glue ou Redshift. O ETL é baseado em Python rodando em EC2 e Postgres em RDS.
