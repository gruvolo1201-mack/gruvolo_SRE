# 00 - Problema

## Contexto do problema

O negócio Olist precisa processar ~100 mil pedidos do marketplace, carregar em um banco analítico e gerar dashboards diários. O ETL deve ser confiável: idempotente, observável e resiliente a falhas parciais. Não podemos perder dados, nem duplicá-los, nem sofrer silenciosamente.

## Pergunta orientadora

O que o sistema precisa garantir para que o negócio confie nos números do dashboard?

### Garantias e Requisitos de Confiabilidade

Para que o negócio confie nos números, o sistema deve assegurar:

1.  **Integridade (Zero Perda):** 100% dos pedidos presentes nos arquivos CSV de origem devem ser refletidos no banco de dados analítico.
2.  **Idempotência (Zero Duplicação):** O reprocessamento de um mesmo arquivo ou período não deve gerar registros duplicados ou distorcer os totais financeiros.
3.  **Observabilidade Ativa:** Qualquer falha no fluxo (arquivo corrompido, queda de conexão, erro de schema) deve ser notificada imediatamente, eliminando "falhas silenciosas".
4.  **Frescor (Freshness):** Os dashboards devem refletir os dados do dia anterior (D-1) até um horário limite acordado (ex: 08:00 AM).
5.  **Auditabilidade:** Deve ser possível rastrear a origem de um dado no dashboard até o arquivo CSV original através de metadados de ingestão.

---

## Canvas de modelagem do problema

### 1. Stakeholders

- Operação Olist (negócio)
- Time de dados
- Clientes internos do dashboard
- Plataforma / SRE

### 2. Fluxos críticos

- Ingestão diária CSV → Postgres
- Consulta de dashboards Grafana
- Observação de SLA

### 3. Modos de falha

- Arquivo corrompido ou parcial
- Reprocesso duplicando linhas
- Queda de EC2 durante o run
- Banco indisponível

### 4. Riscos sistêmicos

- Perda silenciosa de linhas
- Dashboard mostrando dado stale
- Custo AWS explodindo
- Dívida técnica de IA mal revisada