# 06. Plano de Testes de Segurança (Security Test Plan)

Este documento detalha a estratégia de testes de segurança para o pipeline de dados Olist, aplicando o modelo STRIDE e definindo os casos de teste automatizados e manuais necessários para garantir a integridade, confidencialidade e disponibilidade do sistema.

## 1. Análise de Ameaças (STRIDE)

A aplicação do modelo STRIDE sobre os componentes identificados na `03_architecture.md`:

| Componente | S (Spoofing) | T (Tampering) | R (Repudiation) | I (Info Disclosure) | D (DoS) | E (Elevation of Privilege) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ETL Controller (Python)** | Falsificação da origem dos arquivos S3. | Modificação do script de transformação. | Falta de logs de execução do job. | Vazamento de credenciais do RDS em logs. | Exaustão de memória via CSVs gigantes. | Script rodando com permissões administrativas. |
| **RDS Postgres** | Acesso não autorizado via força bruta. | SQL Injection via script de ingestão. | Desativação de logs de auditoria (pgaudit). | Leitura direta de dados sensíveis. | Exaustão de conexões ao banco. | Escalada de privilégios de usuário `readonly`. |
| **Grafana (Visualizer)** | Roubo de sessão de usuário. | Alteração de dashboards por usuários comuns. | Falta de logs de login/acesso. | Exposição de metadados do banco. | Consultas SQL pesadas travando o banco. | Bypass de autenticação local. |
| **S3 (Landing Zone)** | Acesso ao bucket por identidades externas. | Substituição de dados legítimos por maliciosos. | Deleção de arquivos sem rastro (Versioning off). | Bucket configurado como público. | Deleção em massa de dados brutos. | Permissões de escrita excessivas para a EC2. |
| **SSM Parameter Store** | Acesso indevido aos parâmetros de segredo. | Modificação de credenciais de produção. | Ausência de logs de acesso aos segredos. | Exposição de segredos em variáveis de ambiente. | Deleção de parâmetros críticos. | IAM Role da EC2 com `ssm:*`. |
| **EC2 (Compute Node)** | Acesso SSH por chaves comprometidas. | Alteração de arquivos de configuração do OS. | Limpeza de `syslog` / `auth.log`. | Acesso ao IMDS (Instance Metadata Service). | Esgotamento de CPU/RAM (t2.micro). | Exploração de vulnerabilidades de Kernel. |

## 2. OWASP Top 10 Aplicáveis

Baseado na arquitetura, os riscos mais críticos do OWASP Top 10 (2021) são:

1.  **A01:2021-Broken Access Control:** Permissões excessivas em Buckets S3 e IAM Roles na EC2.
2.  **A03:2021-Injection:** Risco de SQL Injection no script Python ou via queries customizadas no Grafana.
3.  **A05:2021-Security Misconfiguration:** Configurações padrão de fábrica no Grafana ou instâncias RDS sem criptografia em repouso.
4.  **A06:2021-Vulnerable and Outdated Components:** Uso de bibliotecas Python (Pandas/SQLAlchemy) ou versão do Grafana com CVEs conhecidas.
5.  **A09:2021-Security Logging and Monitoring Failures:** Falha em detectar e alertar sobre tentativas de acesso falhas no RDS ou EC2.

## 3. Casos de Teste de Segurança (TC-SEC-NN)

| ID | Ferramenta | Tipo | Descrição | Resultado Esperado |
| :--- | :--- | :--- | :--- | :--- |
| **TC-SEC-01** | **Bandit** | SAST | Varredura estática do código Python (`etl_controller.py`). | Zero vulnerabilidades de severidade "High" (ex: `exec()`, `yaml.load()`). |
| **TC-SEC-02** | **Trivy** | SCA | Escaneamento de dependências Python (`requirements.txt`) e SO da EC2. | Identificação de CVEs e recomendação de patches para versões vulneráveis. |
| **TC-SEC-03** | **OWASP ZAP** | DAST | Ataque de segurança contra a interface web do Grafana. | Verificação de ausência de XSS, CSRF e Broken Auth na porta 3000. |
| **TC-SEC-04** | **Gitleaks** | Secret Scan | Varredura do repositório Git em busca de segredos expostos. | Bloqueio de commits contendo `AWS_SECRET_ACCESS_KEY` ou senhas RDS. |
| **TC-SEC-05** | **Prowler** | Cloud Posture | Auditoria de conformidade AWS (S3, IAM, RDS, EC2). | Garantia de que o bucket S3 não é público e RDS possui `StorageEncrypted`. |

## 4. Riscos e Ambiguidades

### Riscos
1.  **Privilégios Excessivos no Lab:** Como o AWS Academy Learner Lab utiliza a role `LabRole`, há o risco de o script ter permissões muito amplas (Princípio do Menor Privilégio violado).
2.  **Exposição do Grafana:** Caso a EC2 esteja em uma sub-rede pública com Security Group aberto (0.0.0.0/0) na porta 3000, o painel fica vulnerável a ataques de força bruta globais.
3.  **Vazamento de Dados em Logs:** O script Python pode acidentalmente imprimir a string de conexão (contendo a senha do SSM) no CloudWatch Logs em caso de exceção (Stack Trace).

### Ambiguidades
1.  **Criptografia em Trânsito (TLS):** Não está claro se o Grafana será configurado com HTTPS (certificado auto-assinado ou ACM) ou se trafegará em HTTP puro.
2.  **Retenção de Logs de Auditoria:** Não foi definido por quanto tempo os logs do CloudWatch e do CloudTrail (se disponíveis) devem ser mantidos para fins de conformidade forense.
