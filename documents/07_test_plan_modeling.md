# 07. Plano de Testes e Modelagem (ATAM & Chaos)

Este documento apresenta a análise ATAM (Architecture Tradeoff Analysis Method) e a modelagem de testes de resiliência (Chaos Engineering) para o pipeline de dados Olist, correlacionando os requisitos não funcionais (02_non_functional_requirements.md) com a arquitetura proposta (03_architecture.md).

## 1. Análise ATAM Enxuta

Abaixo, os cenários de utilidade são classificados em relação aos seus impactos arquiteturais.

| ID | Cenário (RNF) | Classificação | Justificativa Arquitetural |
| :--- | :--- | :--- | :--- |
| **RNF-01** | Integridade (Zero Loss) | **Sensibilidade** | O sucesso depende da precisão da lógica de `row_count` no ETL Controller e do gerenciamento de transações no RDS. |
| **RNF-02** | Janela ETL (< 20 min) | **Trade-off** | **Performance vs. Custo:** O uso de Pandas em `chunks` protege a memória da t2.micro (Custo), mas aumenta o tempo de I/O (Performance). |
| **RNF-03** | Latência Dashboard (< 3s) | **Sensibilidade** | Depende diretamente da estratégia de indexação no RDS e da contenção de recursos na EC2 (onde reside o Grafana). |
| **RNF-04** | Conformidade CSV | **Risco** | A ausência de um validador de schema formal (ex: Great Expectations) pode causar falhas silenciosas em arquivos malformados. |
| **RNF-05** | Uptime Dashboard (99.5%) | **Risco** | Rodar Grafana e ETL na mesma t2.micro cria um ponto único de falha por exaustão de recursos. |
| **RNF-06** | Idempotência | **Sensibilidade** | Baseia-se exclusivamente na restrição de `Unique Key` no Postgres; falhas na constraint comprometem o dado financeiro. |
| **RNF-07** | Recuperação RTO (< 30 min) | **Trade-off** | **Automação vs. Simplicidade:** O uso de Bash Scripts é simples, mas pode falhar se a EC2 for terminada (exigindo reprovisionamento manual). |
| **RNF-08** | Proteção de Segredos | **Trade-off** | **Segurança vs. Operação:** O uso de SSM Parameter Store elimina secrets no Git, mas introduz dependência da disponibilidade da API da AWS. |
| **RNF-09** | Observabilidade (< 5 min) | **Sensibilidade** | Sensível à latência de ingestão de logs do CloudWatch Agent e configuração do Metric Filter. |
| **RNF-10** | Automação 100% | **Risco** | As restrições de IAM do Learner Lab podem impedir a automação total de certos recursos (ex: Roles complexas). |

---

## 2. Modelagem de Testes de Caos (TC-CHAOS)

Para garantir a resiliência dos loops fechados, são definidos os seguintes casos de teste de modelagem.

### TC-CHAOS-01: Backpressure Loop
*   **Cenário:** Volume de arquivos no S3 excede a taxa de processamento da EC2 t2.micro.
*   **Mecanismo:** O ETL Controller deve detectar carga alta de CPU/RAM e reduzir o tamanho dos `chunks` ou pausar a leitura do próximo arquivo (throttle).
*   **Monitoramento:** CloudWatch Alarm (CPUUtilization > 80%).

### TC-CHAOS-02: Circuit Breaker Loop
*   **Cenário:** RDS Postgres torna-se inacessível ou atinge limite de conexões.
*   **Mecanismo:** O script Python deve "abrir o circuito" após 3 tentativas de conexão, abortando a execução e disparando alerta SNS, evitando o empilhamento de processos zumbis na EC2.
*   **Monitoramento:** Log "ConnectionTimeout" -> CloudWatch Metric Filter.

### TC-CHAOS-03: Freeze por Error Budget
*   **Cenário:** Taxa de falha de integridade (RNF-01) excede 5% no acumulado de 24h.
*   **Mecanismo:** Bloqueio automático de novos deploys ou novas cargas via script de orquestração até que o "budget" de erro seja restabelecido.
*   **Monitoramento:** Dashboard de Error Budget no Grafana.

### TC-CHAOS-04: Quarentena Auto-reentrante
*   **Cenário:** Ingestão de um "Poison Pill" (registro corrompido que trava o parser).
*   **Mecanismo:** O loop de exceção captura o erro, move a linha para uma tabela de `dead_letter_queue` no Postgres e continua o processamento das linhas subsequentes.
*   **Monitoramento:** SQL Count na tabela `stg_errors`.

### TC-CHAOS-05: Drift de Dados
*   **Cenário:** O arquivo CSV de origem sofre alteração de schema (nova coluna ou mudança de tipo).
*   **Mecanismo:** O parser valida o header contra um schema esperado no SSM; se houver drift, a carga é abortada e o SRE é notificado para ajuste do modelo.
*   **Monitoramento:** Alerta SNS "Schema Drift Detected".

---

## 3. Premissas e Questões em Aberto

### Riscos
1.  **Contenção de Recursos:** O teste de Backpressure (TC-CHAOS-01) pode causar a queda total da instância t2.micro antes que o mecanismo de controle atue, devido ao baixo limite de créditos de CPU.
2.  **Falsos Positivos no Drift:** Mudanças estéticas no CSV (espaços extras) podem disparar o TC-CHAOS-05 desnecessariamente se o parser não for resiliente.
3.  **Dependência de Scripts Bash:** A recuperação (RTO) baseada em scripts locais não protege contra a perda total do volume EBS da instância.

### Ambiguidades
1.  **Limiar de Congelamento:** Qual o valor exato do "Error Budget" (em termos de registros ou tempo) que deve disparar o Freeze (TC-CHAOS-03)?
2.  **Política de Retry:** No Circuit Breaker (TC-CHAOS-02), o tempo de "wait and retry" deve ser fixo ou exponencial (Exponential Backoff)?
