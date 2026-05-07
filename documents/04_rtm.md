# 04. Matriz de Rastreabilidade de Requisitos (RTM)

Este documento mapeia os requisitos funcionais e não funcionais aos componentes da arquitetura e aos casos de teste correspondentes, garantindo a cobertura total do sistema.

## 1. Tabela RTM

| Req | Tipo | Origem | Componente | Caso de teste | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **RF-01** | Funcional | Time de Dados | ETL Controller / S3 / RDS | TC-01 | Coberto |
| **RF-02** | Funcional | Sistema | ETL Controller / RDS | TC-02 | Coberto |
| **RF-03** | Funcional | Time de Dados / SRE | ETL Controller / RDS | TC-03 | Coberto |
| **RF-04** | Funcional | SRE / Operação | Health Checker / SNS | TC-04 | Coberto |
| **RF-05** | Funcional | Operação / Clientes Internos | Visualizer (Grafana) | TC-05 | Coberto |
| **RNF-01** | Não Funcional | Time de Dados (Qualidade) | ETL Controller (Loop 2) | TC-06 | Coberto |
| **RNF-02** | Não Funcional | SRE (Performance) | EC2 / ETL Controller | TC-07 | Coberto |
| **RNF-03** | Não Funcional | Operação (UX) | Grafana / RDS | TC-08 | Coberto |
| **RNF-04** | Não Funcional | Time de Dados (Padrão) | ETL Controller (Parser) | TC-09 | Coberto |
| **RNF-05** | Não Funcional | Negócio (Disponibilidade) | Grafana / EC2 | TC-10 | Coberto |
| **RNF-06** | Não Funcional | Sistema (Consistência) | RDS (Unique Constraints) | TC-11 | Coberto |
| **RNF-07** | Não Funcional | SRE (Recuperação) | Scripts Bash / SNS | TC-12 | Coberto |
| **RNF-08** | Não Funcional | Segurança | SSM Parameter Store | TC-13 | Coberto |
| **RNF-09** | Não Funcional | SRE (Monitoramento) | Health Checker / SNS | TC-14 | Coberto |
| **RNF-10** | Não Funcional | DevOps / SRE | AWS CLI / Deploy Scripts | TC-15 | Coberto |

---

## 2. Resumo de Cobertura

- **Total de Requisitos:** 15
- **Requisitos Cobertos:** 15
- **Requisitos Abertos:** 0

---

## 3. Análise de Riscos e Ambiguidades

### Riscos
1.  **Escalabilidade na t2.micro:** O uso de uma instância com recursos limitados (CPU/RAM) para rodar simultaneamente o ETL (Python) e o Servidor de Visualização (Grafana) pode causar degradação de performance ou falhas por OOM (*Out Of Memory*).
2.  **Cota de Créditos do Learner Lab:** A manutenção de instâncias RDS e EC2 ligadas para garantir a disponibilidade (RNF-05) pode exaurir os créditos de laboratório antes do fim do projeto.
3.  **Single Point of Failure (SPOF):** A ausência de suporte a Multi-AZ no ambiente de laboratório para o RDS e a EC2 torna o sistema vulnerável a falhas de infraestrutura da AWS na zona de disponibilidade.

### Ambiguidades
1.  **Critérios de Validação de Dados:** Não há uma definição técnica exata do que constitui um "registro válido" (ex: faixas de valores para preços, campos obrigatórios nulos, etc.), o que impacta a implementação do RNF-01.
2.  **Integração do Canal de Alerta:** O requisito de notificação (RF-04/RNF-09) não especifica se o SNS deve entregar mensagens via E-mail, SMS ou integração com ferramentas de chat, o que altera a complexidade da configuração.
