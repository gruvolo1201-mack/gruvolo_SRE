# 02. Requisitos Não Funcionais (RNF)

Este documento define as metas de nível de serviço (SLO) e as restrições técnicas do pipeline de dados Olist, estruturado conforme os 8 atributos da norma ISO 25010.

## 1. Adequação Funcional
**Foco:** Completude e correção dos dados processados.

*   **RNF-01: Integridade de Dados (Zero Loss)**
    *   **Descrição:** O sistema deve garantir que nenhum registro válido seja perdido durante a transição do CSV para o Postgres.
    *   **SLI:** Razão entre (registros no Postgres) e (registros no CSV original) para uma carga.
    *   **SLO:** 100% de registros válidos carregados por execução.
    *   **Fonte:** Logs de Auditoria e Count SQL.
    *   **Prioridade:** Must-have.

## 2. Eficiência de Desempenho
**Foco:** Tempo de resposta e utilização de recursos na AWS.

*   **RNF-02: Janela de Processamento ETL**
    *   **Descrição:** O pipeline deve processar o volume diário dentro de um tempo que não atrase o dashboard matinal.
    *   **SLI:** Tempo decorrido do início ao fim da execução do script Python na EC2.
    *   **SLO:** < 20 minutos para o volume de 100.000 registros diários.
    *   **Fonte:** CloudWatch Logs.
    *   **Prioridade:** Must-have.

*   **RNF-03: Latência de Consulta no Dashboard**
    *   **Descrição:** As visualizações no Grafana devem carregar rapidamente para garantir a fluidez da operação.
    *   **SLI:** Tempo de resposta médio das queries SQL disparadas pelo Grafana.
    *   **SLO:** < 3 segundos por painel (dashboard panel).
    *   **Fonte:** Grafana Query Inspector / RDS Performance Insights.
    *   **Prioridade:** Should-have.

## 3. Compatibilidade
**Foco:** Interoperabilidade entre os componentes da arquitetura.

*   **RNF-04: Conformidade de Ingestão (CSV/RFC 4180)**
    *   **Descrição:** O sistema deve ser capaz de interpretar arquivos CSV seguindo o padrão RFC 4180 e codificação UTF-8.
    *   **SLI:** Percentual de arquivos processados com sucesso sem erro de encoding ou delimiter.
    *   **SLO:** 100% de conformidade com o formato acordado.
    *   **Fonte:** Logs do Parser Python.
    *   **Prioridade:** Must-have.

## 4. Usabilidade
**Foco:** Facilidade de uso e disponibilidade da informação para os stakeholders.

*   **RNF-05: Disponibilidade do Dashboard (Business Hours)**
    *   **Descrição:** O dashboard de operação deve estar disponível durante o horário comercial.
    *   **SLI:** Uptime do serviço Grafana.
    *   **SLO:** 99.5% de disponibilidade entre 08:00 e 18:00 (Dias úteis).
    *   **Fonte:** Health check sintético (Route53 ou CloudWatch Synthetics).
    *   **Prioridade:** Must-have.

## 5. Confiabilidade
**Foco:** Maturidade, tolerância a falhas e recuperabilidade.

*   **RNF-06: Idempotência de Carga**
    *   **Descrição:** O reprocessamento de um mesmo arquivo não deve causar duplicação de dados financeiros.
    *   **SLI:** Número de registros duplicados detectados após um re-run do mesmo batch.
    *   **SLO:** 0 (zero) duplicatas inseridas.
    *   **Fonte:** Constraint de Unique Key no Postgres / Logs de Upsert.
    *   **Prioridade:** Must-have.

*   **RNF-07: Tempo de Recuperação (RTO)**
    *   **Descrição:** Em caso de falha da instância EC2 ou banco, o pipeline deve ser restabelecido rapidamente.
    *   **SLI:** Tempo entre a detecção da falha e o reinício bem-sucedido do processamento.
    *   **SLO:** < 30 minutos.
    *   **Fonte:** Incident Management Logs.
    *   **Prioridade:** Should-have.

## 6. Segurança
**Foco:** Proteção de dados e conformidade com o Learner Lab.

*   **RNF-08: Proteção de Segredos**
    *   **Descrição:** Nenhuma credencial de banco de dados (host, user, pass) deve estar em texto claro no código.
    *   **SLI:** Número de segredos encontrados em arquivos .py ou .sh no repositório.
    *   **SLO:** 0 (zero). Todas as chaves via SSM Parameter Store.
    *   **Fonte:** Static Analysis (git-secrets) / Auditoria Manual.
    *   **Prioridade:** Must-have.

## 7. Manutenibilidade
**Foco:** Observabilidade e facilidade de evolução do código.

*   **RNF-09: Observabilidade de Falhas (MTTR de Alerta)**
    *   **Descrição:** Falhas críticas no pipeline devem ser notificadas proativamente ao time de SRE.
    *   **SLI:** Tempo entre o erro na EC2 e o disparo da notificação SNS.
    *   **SLO:** < 5 minutos.
    *   **Fonte:** CloudWatch Alarm History.
    *   **Prioridade:** Must-have.

## 8. Portabilidade
**Foco:** Facilidade de deploy no ambiente AWS Academy.

*   **RNF-10: Automação de Infraestrutura**
    *   **Descrição:** O ambiente (EC2, RDS, Tabelas) deve ser provisionável via scripts para garantir consistência.
    *   **SLI:** Percentual de recursos criados manualmente via Console AWS.
    *   **SLO:** 0% (Tudo via scripts de automação/CLI).
    *   **Fonte:** README de deploy e scripts/deploy.sh.
    *   **Prioridade:** Should-have.

---

## 3. Tabela Resumo (RTM-Ready)

| ID | Atributo ISO 25010 | SLI (Indicador) | SLO (Meta) | Fonte de Medição | Prioridade |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RNF-01 | Adequação Funcional | Razão de linhas Postgres/CSV | 100% de linhas válidas | Log de Auditoria | Must |
| RNF-02 | Performance | Tempo de execução do script | < 20 minutos / 100k linhas | CloudWatch Logs | Must |
| RNF-03 | Performance | Tempo de resposta SQL | < 3s por query | Grafana Stats | Should |
| RNF-04 | Compatibilidade | Sucesso de parsing RFC 4180 | 100% dos arquivos | Python Logs | Must |
| RNF-05 | Usabilidade | Uptime do Dashboard (08h-18h) | 99.5% de disponibilidade | Synthetic Checks | Must |
| RNF-06 | Confiabilidade | Contagem de registros duplicados | 0 duplicatas (idempotência) | SQL / Constraints | Must |
| RNF-07 | Confiabilidade | Tempo de recuperação (RTO) | < 30 minutos | Incident Logs | Should |
| RNF-08 | Segurança | Segredos em texto claro no Git | 0 segredos | SSM / Scan Tools | Must |
| RNF-09 | Manutenibilidade | Latência de notificação de erro | < 5 minutos | Alertas SNS | Must |
| RNF-10 | Portabilidade | Setup automatizado | 0% de passos manuais | Deploy Scripts | Should |

---

## 4. Riscos e Ambiguidades

### Riscos
1.  **Gargalo de I/O na t2.micro:** As instâncias do Learner Lab possuem performance de disco e rede limitadas (burstable), o que pode impedir o cumprimento do RNF-02 se o volume de dados exceder significativamente os 100k registros.
2.  **Custo de Retenção de Logs:** A geração excessiva de logs detalhados para auditoria (RNF-01) pode consumir rapidamente a cota de crédito do Learner Lab se não houver política de expiração no CloudWatch Logs.
3.  **Indisponibilidade do RDS Single-AZ:** Como o Learner Lab pode restringir instâncias Multi-AZ, falhas no RDS podem estourar o RTO de 30 min (RNF-07) dependendo do tempo de restauração manual.

### Ambiguidades
1.  **Definição de "Registro Válido":** O RNF-01 fala em "100% de registros válidos", mas os critérios de validação (ex: campos obrigatórios, tipos, ranges) ainda não foram detalhados tecnicamente.
2.  **Origem do Timestamp de D-1:** Para o RNF-02, não está claro se o "dia anterior" é baseado na data de criação do pedido no Olist ou na data de geração/recebimento do arquivo CSV no S3.
