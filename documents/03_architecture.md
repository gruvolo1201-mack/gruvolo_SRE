# 03. Arquitetura do Sistema (RM-ODP) - ClickHouse & Streamlit Edition

Este documento descreve a arquitetura do pipeline de dados Olist utilizando o framework RM-ODP (ISO/IEC 10746), adaptado para o uso de ClickHouse e Streamlit no AWS Academy Learner Lab.

## 1. Enterprise Viewpoint
**Propósito:** Automatizar a ingestão de arquivos (CSV/Excel) para um banco analítico de alta performance e disponibilizar dashboards interativos via Streamlit.

*   **Atores:** Time de Dados (Ingestão), SRE (Monitoramento), Analistas de Negócio (Consumo via Streamlit).
*   **Processo de Negócio:** Upload para S3 -> Ingestão Diária (Cron) -> Transformação OLAP -> Visualização Dash-as-Code.
*   **Componentes de Negócio:**
    *   **Pipeline de Ingestão Diária:** Atende **RF-01**, **RF-02** e **RNF-01**, **RNF-02**.
    *   **Plataforma de Analytics (ClickHouse):** Atende **RF-03** (Idempotência) e **RNF-03** (Performance).
    *   **Portal de Dashboards (Streamlit):** Atende **RF-05** e **RNF-05** (Usabilidade).

## 2. Information Viewpoint
**Foco:** Semântica dos dados e fluxos de informação colunar.

*   **Modelo de Dados:**
    *   **Landing Zone (S3):** Arquivos brutos em CSV ou Excel (.xlsx) (**RNF-04**).
    *   **ClickHouse Raw Table:** Tabela `MergeTree` para armazenamento colunar de alta compressão.
    *   **ClickHouse Refined (Materialized Views):** Transformações em tempo de inserção para limpeza e agregações.
*   **Estado e Consistência:**
    *   **Idempotência:** Garantida pelo motor `ReplacingMergeTree` do ClickHouse ou lógica de `INSERT` baseada em hashes de linha.

## 3. Computational Viewpoint
**Foco:** Decomposição funcional e interfaces.

*   **Cron Ingestor (Python App):**
    *   Interface S3: Busca arquivos diários.
    *   Interface ClickHouse: Executa `INSERT INTO` via protocolo nativo ou HTTP.
*   **OLAP Engine (ClickHouse):**
    *   Executa transformações SQL in-database.
    *   Interface de Consulta: Porta 8123 (HTTP) ou 9000 (Native).
*   **Streamlit UI:**
    *   Consome tabelas refinadas via driver `clickhouse-connect`.
    *   Renderiza visualizações interativas em tempo real.

## 4. Engineering Viewpoint
**Foco:** Infraestrutura e distribuição no Learner Lab.

*   **ETL Node (EC2 t2.micro):** Hospeda o `cron` e o script Python de ingestão.
*   **Analytics Node (EC2 t2.medium/small):** Hospeda o servidor ClickHouse autogerenciado.
*   **Frontend Node (EC2 t2.micro):** Hospeda a aplicação Streamlit.
*   **Storage Node (S3):** Armazenamento persistente dos arquivos de origem.
*   **Secret Manager (SSM Parameter Store):** Armazena credenciais do ClickHouse.

## 5. Technology Viewpoint
**Foco:** Tecnologias específicas.

*   **Banco de Dados:** ClickHouse (Open Source, instalado via binário ou Docker na EC2).
*   **Dashboard:** Streamlit (Python Library).
*   **Linguagem:** Python 3.9+ (Bibliotecas: `clickhouse-connect`, `pandas`, `openpyxl`).
*   **Orquestração:** Linux Cron Job.
*   **Nuvem:** AWS Academy Learner Lab.

---

## Closed Loops (Observabilidade e Auto-Recuperação)

### Loop 1: Auto-Recovery do ClickHouse
*   **Sensor:** Script de Health Check tentando conexão na porta 8123.
*   **Controlador:** Lógica em Bash que detecta "Connection Refused".
*   **Atuador:** Comando `systemctl restart clickhouse-server` e notificação SNS.

### Loop 2: Validação de Carga
*   **Sensor:** Comparação entre `count(*)` do S3 vs `count(*)` da tabela Raw do ClickHouse.
*   **Controlador:** Se houver discrepância, o controlador de ingestão marca o log como "Incompleto".
*   **Atuador:** Disparo de alerta para o CloudWatch para intervenção manual.

---

## Architecture Decision Records (ADRs)

### ADR 01: Uso de ClickHouse em vez de RDS Postgres
*   **Contexto:** Necessidade de queries analíticas ultra-rápidas e compressão de dados eficiente.
*   **Decisão:** Utilizar ClickHouse instalado em EC2.
*   **Consequência:** Ganho massivo em performance de leitura, mas exige gestão manual do servidor (updates, backups) já que não é um serviço gerenciado no Lab.

### ADR 02: Streamlit para Visualização
*   **Contexto:** Necessidade de dashboards flexíveis e integrados com a lógica Python.
*   **Decisão:** Substituir Grafana por Streamlit.
*   **Consequência:** Permite criar filtros complexos e manipulações de dados em Python diretamente na UI, mas exige maior consumo de CPU na EC2 de Frontend.

### ADR 03: Ingestão via Cron Diário
*   **Contexto:** O volume de dados é diário e não justifica um streaming constante (Kafka/Kinesis).
*   **Decisão:** Usar `cron` para disparar o script Python.
*   **Consequência:** Simplicidade operacional e custo zero de orquestração, mas cria uma dependência da disponibilidade da EC2 no momento exato do agendamento.

---

## Riscos e Ambiguidades

### Riscos
1.  **Memória do ClickHouse:** ClickHouse pode consumir toda a RAM da instância durante grandes merges de dados, causando travamento da EC2.
2.  **Persistência EBS:** Diferente do RDS, se a EC2 do ClickHouse for excluída acidentalmente, os dados no volume EBS podem ser perdidos se não houver snapshots.
3.  **Segurança do Streamlit:** O Streamlit roda por padrão na porta 8501; sem HTTPS/Auth, os dados do dashboard podem ficar expostos.

### Ambiguidades
1.  **Formato Excel:** O script deve suportar múltiplas abas ou apenas a primeira?
2.  **Limpeza de Dados:** As alterações solicitadas serão feitas via SQL (Views) ou via código Python antes da inserção?
