# 05. Plano de Testes de Carga (Load Test Plan)

Este documento descreve a estratégia de testes de performance para o pipeline de dados Olist, visando validar os SLOs definidos nos requisitos não funcionais sob diferentes condições de estresse na infraestrutura AWS Academy (t2.micro).

## 1. Cenários de Teste

### 1.1. Load Test (Teste de Carga)
*   **Objetivo:** Validar o comportamento do sistema sob carga nominal esperada.
*   **Hipótese:** A instância t2.micro processa 100k registros em < 20 min mantendo o dashboard responsivo.
*   **Ferramenta:** k6 (simulação de acessos ao Grafana) + Script ETL Python.
*   **Volume:** Carga de 100.000 registros no ETL + 5 usuários simultâneos no Grafana.
*   **Duração:** 20 minutos.
*   **Métrica de Sucesso:**
    *   Tempo total de execução do ETL < 20 min (RNF-02).
    *   P95 de latência das queries no Grafana < 3s (RNF-03).
*   **RNF Coberto:** RNF-02, RNF-03.

### 1.2. Soak Test (Teste de Resistência)
*   **Objetivo:** Identificar vazamentos de memória (Memory Leaks) ou exaustão de disco em execuções prolongadas.
*   **Hipótese:** O sistema permanece estável durante todo o horário comercial sem degradação de performance.
*   **Ferramenta:** k6 (cron job para disparar ETL e requisições Grafana).
*   **Volume:** Ingestão de 10k registros/hora + 2 usuários consultando o dashboard continuamente.
*   **Duração:** 10 horas (08:00 às 18:00).
*   **Métrica de Sucesso:**
    *   Disponibilidade do Grafana > 99.5% (RNF-05).
    *   Uso de RAM estável na EC2 (sem acionamento de OOM Killer).
*   **RNF Coberto:** RNF-05, RNF-02.

### 1.3. Spike Test (Teste de Pico)
*   **Objetivo:** Avaliar a resiliência do sistema em aumentos repentinos de demanda.
*   **Hipótese:** O sistema absorve picos de usuários no Grafana durante reuniões operacionais sem queda do serviço.
*   **Ferramenta:** k6.
*   **Volume:** Salto de 1 para 30 usuários simultâneos no Grafana em 2 minutos.
*   **Duração:** 10 minutos.
*   **Métrica de Sucesso:**
    *   Recuperação automática de serviços via scripts de auto-recovery se houver crash (RNF-07).
    *   Ausência de erros 5xx no Grafana após estabilização do pico.
*   **RNF Coberto:** RNF-03, RNF-07.

### 1.4. Stress Test (Teste de Estresse)
*   **Objetivo:** Determinar o ponto de ruptura (breaking point) da infraestrutura t2.micro.
*   **Hipótese:** Identificar em qual volume o script Python estoura a RAM disponível ou o RDS atinge 100% de CPU.
*   **Ferramenta:** k6 + Script ETL.
*   **Volume:** Carga incremental de 100k a 1M de registros + 50 usuários simultâneos.
*   **Duração:** 30 minutos.
*   **Métrica de Sucesso:**
    *   Disparo de alertas críticos via SNS em < 5 minutos após falha (RNF-09).
    *   Identificação clara do limite técnico para documentação de capacidade.
*   **RNF Coberto:** RNF-02, RNF-09.

---

## 2. Riscos e Ambiguidades

### Riscos
1.  **Overhead do k6 na t2.micro:** Executar o k6 na mesma instância que o ETL e Grafana pode distorcer os resultados por consumo de CPU da própria ferramenta de teste.
2.  **Limitação de IOPS do RDS:** Em instâncias pequenas do Learner Lab, o gargalo pode ser a escrita em disco (IOPS), mascarando ineficiências do código Python.
3.  **Custo de Dados de Teste:** O armazenamento de grandes volumes de dados de teste (Stress Test) pode consumir rapidamente o espaço em disco do RDS (20GB padrão), causando falhas não relacionadas ao código.

### Ambiguidades
1.  **Simulação de Usuários Grafana:** Não está definido se o k6 deve simular cliques na UI (Browser-level) ou apenas requisições diretas à API de Data Source do Grafana.
2.  **Concorrência de Redes:** Como o ambiente AWS Academy é compartilhado, a variabilidade na latência de rede entre instâncias pode gerar falsos positivos/negativos nos testes de performance.
